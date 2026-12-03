"""Харьцуулах загвар: sqrl-9b-ийг эцсийн системийн дамжлагаар (S1s8e = M1s8e, загвар нь sqrl-9b, adapter-гүй) Modal H100
дээр хэмжинэ. Эзэмшигчийн шийдвэр (2026-12-03): «одоогийн хамгийн сайн бүтцийг sqrl-9b дээр турш», сургалтгүй, сан нь
test + fresh + fresh2 + fresh3 (fresh4 нь V56-д), Kaggle T4 боломжгүй бол Modal (≤ $30). Тайлангийн тоонд нөлөөгүй —
Arctic-ийн үр дүнг хөндөхгүй, зөвхөн results/runs/<split>/S1s8e* шинээр үүснэ.

  # 1) богино шалгалт (~$2–3): vLLM асах эсэх, асуулт тутмын хугацаа, reselect-ийн зам
  modal run --detach scripts/modal/t2s_cmp.py --splits test --limit 16 --tag smoke --minutes 45
  # 2) бүтэн (тасарвал ижил командаар үргэлжилнэ — дууссан асуултыг алгасна)
  modal run --detach scripts/modal/t2s_cmp.py --splits "test fresh fresh2 fresh3" --minutes 300

Орчуулга: Kaggle-ийн d8 stage-тэй ижил журам — кодын KEEP_FILES-ийн m1_madlad_improved.jsonl (M1s8e test/fresh-ийн
sha1 00acb0a4e6e1) дээр зөвхөн хамралт дутуу split-ийн m1_madlad_improved_<split>.jsonl-ийг нэгтгэнэ (d8_merge). Битүүмжилсэн
сангийн текстийг хэвлэхгүй — зөвхөн тоо ба sha1 (M1s7e fresh2 67d2552dac4a, M1s8e fresh3 1a84d02050ba-тай тулгана).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

import modal

_HERE = Path(__file__).resolve()
REPO = _HERE.parents[2] if len(_HERE.parents) > 2 else Path("/root/t2s")
ROOT = "/root/t2s"
VOL = "/vol"
HF = "/root/.cache/huggingface"
IN = "/vol/cmp_in"                      # volume-д урьдчилан илгээсэн оролт (доор)
PG_BIN = "/usr/lib/postgresql/16/bin"
PG_DATA = "/tmp/pgdata"
PG_PASSWORD = "t2s_modal_admin"         # зөвхөн контейнер доторх localhost
PERSIST = ["results", "adapters", "build", "data/train", "data/train_raw"]
ENV = {"T2S_ROOT": ROOT, "PYTHONPATH": f"{ROOT}/src", "PYTHONIOENCODING": "utf-8", "HF_HOME": HF,
       "T2S_PG_PASSWORD": PG_PASSWORD, "T2S_PG_PORT": "5432",
       "TOKENIZERS_PARALLELISM": "false",
       "VLLM_USE_FLASHINFER_SAMPLER": "0",
       "T2S_LLM_TIMEOUT_S": "1200"}
CODE_DIRS = ["src", "config", "knowledge", "scripts", "db", "db_t2s", "evalset"]
SKIP = ["**/__pycache__", "**/*.pyc", "fresh2*", "fresh3*", "fresh4*", "**/*.zip"]   # t2s_web.py-тэй ижил (кэш)
GPU = "H100"
MODEL = "sqrl-9b"
RUN = "S1s8e"
VARS = "--var best_a=A7"                # M1s8e-ийн d8 stage-тэй ижил (BEST_A=A7)
# models.yaml-ийн vllm_args_80gb (BF16, 32k); --limit-mm-per-prompt-ийг хашилтгүй (serve_model.sh `read -a`-аар хуваана)
VLLM_ARGS = '--dtype bfloat16 --max-model-len 32768 --gpu-memory-utilization 0.90 --limit-mm-per-prompt {"image":0,"video":0}'
INDEX_CREATED = "2026-10-18T11:36:45"   # M1s8e-ийн meta.json-ийн index.meta.created
# Arctic-ийн хэмжилтийн meta.json-ийн caches.translation.sha1 (test/fresh: M1s8e, fresh2: M1s7e, fresh3: M1s8e)
TR_SHA = {"test": "00acb0a4e6e1", "fresh": "00acb0a4e6e1", "fresh2": "67d2552dac4a", "fresh3": "1a84d02050ba"}

image = (   # t2s_web.py / t2s_modal.py-ийн суурь image-тэй ижил алхмууд (давхарга кэшээс)
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("curl", "ca-certificates", "gnupg", "lsb-release", "procps", "build-essential", "git", "locales")
    .run_commands(
        "install -d /usr/share/postgresql-common/pgdg",
        "curl -fsSL -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc "
        "https://www.postgresql.org/media/keys/ACCC4CF8.asc",
        'echo "deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] '
        'https://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list',
        "apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y postgresql-16",
    )
    .pip_install_from_requirements(str(REPO / "requirements.txt"))
    .pip_install_from_requirements(str(REPO / "requirements-gpu.txt"))
    .env(ENV)
)
# CMP_CODE_TGZ=1 (шинэ workspace, 2026-12-03): кодын олон жижиг файлыг удаан uplink-ээр image-д илгээхэд deploy 25 мин
# heartbeat-гүй гацсан → кодыг нэг архив болгон volume-д (`/cmp_in/code.tgz`, `modal volume put`) илгээж, контейнер
# эхлэхэд задална. Утгыг image-ийн env-д бичдэг тул контейнер доторх import ч ижил салбараар явна.
CODE_TGZ = os.environ.get("CMP_CODE_TGZ") == "1"
if CODE_TGZ:
    image = image.env({"CMP_CODE_TGZ": "1"})
else:
    for _d in CODE_DIRS:
        image = image.add_local_dir(str(REPO / _d), remote_path=f"{ROOT}/{_d}", ignore=SKIP)
for _f in ("requirements.txt", "requirements-gpu.txt"):
    image = image.add_local_file(str(REPO / _f), remote_path=f"{ROOT}/{_f}")
# Битүүмжилсэн сан, орчуулгын кэш ба M1s8e-ийн индексийг image-д БИШ, volume-д урьдчилан илгээнэ (`modal volume put`,
# Git Bash-д MSYS_NO_PATHCONV=1): 2026-12-03-нд image-д нэмэхэд удаан uplink (1.4 Mbit/s) heartbeat-ийг тасалсан.
#   /cmp_in/translations/{m1_madlad_improved,m1_madlad_improved_fresh2,m1_madlad_improved_fresh3}.jsonl
#   /cmp_in/evalset/{fresh2,fresh3}.jsonl      /cmp_in/index_plus_dev/  (meta created 2026-10-18T11:36:45)

app = modal.App("t2s-cmp", image=image)
work = modal.Volume.from_name("t2s-work")
hf_cache = modal.Volume.from_name("t2s-hf-cache")


def _sh(cmd: str, check: bool = True) -> int:
    print(f"$ {cmd}", flush=True)
    r = subprocess.run(["bash", "-c", f"source scripts/server/env.sh && {cmd}"], cwd=ROOT)
    if check and r.returncode != 0:
        raise RuntimeError(f"команд амжилтгүй (exit {r.returncode}): {cmd}")
    return r.returncode


def _link_persistent() -> None:
    for rel in PERSIST:
        src, dst = Path(VOL) / rel, Path(ROOT) / rel
        src.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink():
            continue
        if dst.exists():
            shutil.rmtree(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.symlink_to(src)
    for pid in (Path(ROOT) / "build").glob("vllm_*.pid"):   # өмнөх контейнерийн PID
        pid.unlink()


def _start_postgres() -> None:
    Path(PG_DATA).mkdir(parents=True)
    Path("/tmp/pgpw").write_text(PG_PASSWORD)
    subprocess.run(["chown", "-R", "postgres:postgres", PG_DATA, "/tmp/pgpw"], check=True)
    subprocess.run(["su", "postgres", "-c", f"{PG_BIN}/initdb -D {PG_DATA} -E UTF8 --locale=C.UTF-8 -U postgres "
                    "--auth-local=trust --auth-host=scram-sha-256 --pwfile=/tmp/pgpw"], check=True)
    opts = "-p 5432 -c max_connections=300 -c shared_buffers=4GB -c work_mem=64MB -c listen_addresses=localhost"
    subprocess.run(["su", "postgres", "-c", f'{PG_BIN}/pg_ctl -D {PG_DATA} -o "{opts}" -l /tmp/pg.log -w -t 120 start'],
                   check=True)


def _lines(p: Path) -> list[str]:
    with open(p, encoding="utf-8") as f:   # d8_merge-тэй ижил (universal newline; splitlines нь U+2028-аар ч тасалдаг)
        return [x if x.endswith("\n") else x + "\n" for x in f if x.strip()]


def _merge(main: list[str], extra: list[str]) -> list[str]:
    """run_plan_l4.sh-ийн d8_merge-тэй ижил: extra-ийн (id, variant) текстэй мөр main-ийнхыг орлож төгсгөлд нэмэгдэнэ."""
    new = {}
    for x in extra:
        r = json.loads(x)
        if (r.get("text") or "").strip():
            new[(r["id"], r["variant"])] = x
    keep = [x for x in main if (json.loads(x)["id"], json.loads(x)["variant"]) not in new]
    return keep + list(new.values())


def _sha(lines: list[str]) -> str:
    return hashlib.sha1("".join(lines).encode("utf-8")).hexdigest()[:12]


def _ids(split: str) -> list[str]:
    p = Path(ROOT) / "evalset" / f"{split}.jsonl"
    return [json.loads(x)["id"] for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _prepare_translations(split: str) -> None:
    """Сан бүрийн өмнө: Arctic-ийн тухайн сангийн хэмжилтийн кэштэй БАЙТ ТӨВШИНД ижил файлыг бичнэ — KEEP_FILES-ийн
    үндсэн файл (test/fresh) эсвэл үндсэн + m1_madlad_improved_<split>.jsonl (d8_merge; fresh2/fresh3). sha1 нь
    TR_SHA-тай таарахгүй бол зогсоно (2026-12-03 smoke: base+fresh2 = 67d2552dac4a, base+fresh3 = 1a84d02050ba
    таарсан). Текст хэвлэхгүй."""
    cur = _lines(Path(IN) / "translations/m1_madlad_improved.jsonl")
    if split in ("fresh2", "fresh3"):
        cur = _merge(cur, _lines(Path(IN) / f"translations/m1_madlad_improved_{split}.jsonl"))
    sha = _sha(cur)
    have = {json.loads(x)["id"] for x in cur
            if json.loads(x)["variant"] == "mn" and (json.loads(x).get("text") or "").strip()}
    ids = _ids(split)
    miss = sum(1 for i in ids if i not in have)
    print(f"[tr] {split}: {len(ids)} асуулт, орчуулгагүй {miss}; кэш {len(cur)} мөр, sha1 {sha} "
          f"(Arctic: {TR_SHA[split]})", flush=True)
    if miss or sha != TR_SHA[split]:
        raise RuntimeError(f"{split}: орчуулгын кэш Arctic-ийн хэмжилтийнхтэй ижил биш — зогсоно (шинээр орчуулахгүй)")
    out = Path(ROOT) / "build/translations/m1_madlad_improved.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not out.with_suffix(".vol_bak.jsonl").exists():
        shutil.copyfile(out, out.with_suffix(".vol_bak.jsonl"))   # volume-ийн өмнөх хувилбар (нэг удаа)
    out.write_text("".join(cur), encoding="utf-8", newline="\n")


def _prepare_index() -> None:
    """build/index_plus_dev-ийг M1s8e-ийн ашигласан хувилбараар (created INDEX_CREATED) солино; volume-ийнхыг нөөцөлнө."""
    dst = Path(ROOT) / "build/index_plus_dev"
    src = Path(IN) / "index_plus_dev"
    if json.loads((src / "meta.json").read_text(encoding="utf-8"))["created"] != INDEX_CREATED:
        raise RuntimeError("илгээсэн индексийн created таарахгүй байна")
    cur = json.loads((dst / "meta.json").read_text(encoding="utf-8"))["created"] if (dst / "meta.json").exists() else None
    if cur != INDEX_CREATED:
        if dst.exists():
            bak = dst.with_name(f"index_plus_dev.vol_bak_{(cur or 'none')[:10]}")
            if bak.exists():
                shutil.rmtree(dst)
            else:
                dst.rename(bak)
            print(f"[idx] volume-ийн индекс (created {cur}) → {bak.name}", flush=True)
        shutil.copytree(src, dst)
    print(f"[idx] build/index_plus_dev created {INDEX_CREATED} (M1s8e-тэй ижил)", flush=True)


def _n_done(split: str, tag: str) -> int:
    suffix = f"__{tag}" if tag else ""
    p = Path(ROOT) / f"results/runs/{split}/{RUN}/{MODEL}__mn__s0{suffix}.jsonl"
    if not p.exists():
        return 0
    ids = set()
    for x in p.read_text(encoding="utf-8").splitlines():
        try:
            ids.add(json.loads(x)["question_id"])
        except (ValueError, KeyError):
            pass
    return len(ids)


@app.function(gpu=GPU, volumes={VOL: work, HF: hf_cache}, timeout=8 * 3600, cpu=8, memory=65536, max_containers=1)
def run_cmp(splits: str = "test", limit: int = 0, tag: str = "", minutes: int = 45, workers: int = 16,
            passes: int = 3) -> None:
    t0 = time.time()
    deadline = t0 + minutes * 60
    if CODE_TGZ and not (Path(ROOT) / "src").exists():
        Path(ROOT).mkdir(parents=True, exist_ok=True)
        subprocess.run(["tar", "xzf", f"{IN}/code.tgz", "-C", ROOT], check=True)
        print(f"[cmp] код {IN}/code.tgz-ээс задлав", flush=True)
    os.chdir(ROOT)
    os.environ[f"T2S_VLLM_ARGS__{MODEL.replace('-', '_').replace('.', '_')}"] = VLLM_ARGS
    _link_persistent()
    stop = threading.Event()

    def _commit_loop() -> None:   # контейнер унасан ч ахиц volume-д үлдэнэ
        while not stop.wait(600):
            try:
                work.commit()
                print(f"[cmp] volume commit ({(time.time() - t0) / 60:.0f} мин)", flush=True)
            except Exception as e:  # noqa: BLE001
                print("[cmp] commit алдаа:", e, flush=True)

    threading.Thread(target=_commit_loop, daemon=True).start()
    split_list = splits.split()
    for s in ("fresh2", "fresh3"):   # битүүмжилсэн сан image-д ороогүй (SKIP) — volume-ээс
        if s in split_list:
            shutil.copyfile(Path(IN) / "evalset" / f"{s}.jsonl", Path(ROOT) / "evalset" / f"{s}.jsonl")
    try:
        _start_postgres()
        _sh("t2s db-build")
        _prepare_index()
        for s in split_list:   # vLLM асаахаас өмнө бүх сангийн кэшийг шалгана (eval-ийн өмнө дахин бичнэ)
            _prepare_translations(s)
        print(f"[cmp] бэлтгэл {(time.time() - t0) / 60:.1f} мин; vLLM {MODEL} асааж байна", flush=True)
        _sh(f"bash scripts/server/serve_model.sh {MODEL}")
        hf_cache.commit()   # sqrl-9b-ийн жинг дараагийн удаад хадгална
        print(f"[cmp] vLLM бэлэн ({(time.time() - t0) / 60:.1f} мин)", flush=True)
        extra = (f" --limit {limit}" if limit else "") + (f" --tag {tag}" if tag else "")
        for s in split_list:
            rem = int((deadline - time.time()) / 60) - 3
            if rem < 5:
                print(f"[cmp] {s}: хугацаа дууссан — дараагийн ажиллуулалтаар үргэлжилнэ", flush=True)
                break
            _prepare_translations(s)
            n_all = limit or len(_ids(s))
            # Дэд бүтцийн алдаатай асуултыг (vLLM 400 г.м.) runner бичдэггүй — дараагийн eval дахин асууна; 3 дахь
            # session-ий дараа error_stage=infra (буруу) гэж бичнэ (runner L3, max_infra_attempts; Arctic-тэй ижил журам).
            # Тиймээс дутуу бол нэг контейнерт `passes` хүртэл eval давтана.
            rc = 0
            for p in range(passes):
                rem = int((deadline - time.time()) / 60) - 3
                if rem < 5:
                    rc = 124
                    break
                n0, ts = _n_done(s, tag), time.time()
                print(f"[cmp] {s}: eval {p + 1}/{passes} (өмнө {n0}/{n_all}; үлдсэн {rem} мин)", flush=True)
                rc = _sh(f"timeout {rem}m python -m mn_text2sql eval --run {RUN} --model {MODEL} --split {s} "
                         f"--variants mn --workers {workers} {VARS}{extra}", check=False)
                n1 = _n_done(s, tag)
                dt = time.time() - ts
                rate = f"{dt / (n1 - n0):.1f} с/асуулт (wall)" if n1 > n0 else "—"
                print(f"[cmp] {s}: exit {rc}, {n1} асуулт дууссан (+{n1 - n0}), {dt / 60:.1f} мин, {rate}", flush=True)
                work.commit()
                if rc != 0 or n1 >= n_all:
                    break
            n1 = _n_done(s, tag)
            if rc == 0 and n1 >= n_all:
                tagopt = f" --tag {tag}" if tag else ""
                _sh(f"python -m mn_text2sql reselect --from {RUN} --to {RUN}_v3f --split {s}{tagopt} "
                    f"--refix afx --kpi-fix --trunc-date --rules v3 > build/logs/cmp_reselect_{s}{tag}.log 2>&1",
                    check=False)
                _sh(f"tail -4 build/logs/cmp_reselect_{s}{tag}.log", check=False)
            if rc == 124:
                break
    finally:
        stop.set()
        _sh("bash scripts/server/serve_model.sh stop", check=False)
        print(f"[cmp] нийт контейнерийн хугацаа {(time.time() - t0) / 60:.1f} мин", flush=True)
        work.commit()


@app.local_entrypoint()
def main(splits: str = "test", limit: int = 0, tag: str = "", minutes: int = 45, workers: int = 16, passes: int = 3):
    for s in splits.split():
        if s not in ("test", "fresh", "fresh2", "fresh3"):
            raise SystemExit(f"{s}: зөвхөн test, fresh, fresh2, fresh3 (fresh4 нь V56-д)")
    print(f"[cmp] {RUN} × {MODEL} ({GPU}): {splits}, limit {limit or '—'}, tag {tag or '—'}, ≤ {minutes} мин", flush=True)
    run_cmp.remote(splits=splits, limit=limit, tag=tag, minutes=minutes, workers=workers, passes=passes)
