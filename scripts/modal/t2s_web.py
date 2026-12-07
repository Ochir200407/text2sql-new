"""Вэб ба Text2SQL Studio-г Modal-ын GPU дээр БОДИТ загвартай гараар турших (үнэлгээ биш, тайлангийн тоонд нөлөөгүй).

  modal run --detach scripts/modal/t2s_web.py --minutes 120 --idle-min 20

Нэг контейнерт (2×L4, ≈ $1.6/цаг): PostgreSQL + DB (seed 42), build/index_web (bge-m3), vLLM d2 (GPU0, нэгтгэсэн fp16) ба
орчуулагч qwen3.5-9b (GPU1, FP8), `t2s serve --run WEB` (config/web.yaml) — Kaggle-ийн STAGE=web-тэй ижил тохиргоо.
Вэбийг Modal tunnel-ээр (https) гаргана; бүх endpoint-д түлхүүр (?k=) шаардана. Түлхүүр зөвхөн энэ терминалд гарна.
`idle_min` минут хүсэлтгүй эсвэл `minutes` минут болмогц бүгд зогсоно. Логийг `modal app logs <app id>`-ээр харна.

t2s_modal.py-аас тусдаа app: тэр нь бүх репог (≈34 MB) илгээдэг — удаан сүлжээнд (1.4 Mbit/s, 2026-12-03) upload нь
heartbeat-ийг тасалж «Connection lost» өгсөн. Энд зөвхөн вэбд хэрэгтэй хавтсууд (≈12 MB), битүүмжилсэн fresh2/3/4-гүй.
Volume-ууд t2s_modal.py-тай ижил (adapters/d2__arctic-r1-7b__merged16, HF кэш).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

import modal

_HERE = Path(__file__).resolve()
# Локал: <repo>/scripts/modal/t2s_web.py. Контейнер дотор Modal энэ файлыг /root/-д байрлуулдаг (parents[2] алга).
REPO = _HERE.parents[2] if len(_HERE.parents) > 2 else Path("/root/t2s")
ROOT = "/root/t2s"
VOL = "/vol"
HF = "/root/.cache/huggingface"
PG_BIN = "/usr/lib/postgresql/16/bin"
PG_DATA = "/tmp/pgdata"
PG_PASSWORD = "t2s_modal_admin"          # зөвхөн контейнер доторх localhost — гадагш нээгдэхгүй
PERSIST = ["results", "adapters", "build", "data/train", "data/train_raw"]
# t2s_modal.py-ийн ENV-тэй ижил (image-ийн давхарга кэшээс дахин ашиглагдана)
ENV = {"T2S_ROOT": ROOT, "PYTHONPATH": f"{ROOT}/src", "PYTHONIOENCODING": "utf-8", "HF_HOME": HF,
       "T2S_PG_PASSWORD": PG_PASSWORD, "T2S_PG_PORT": "5432",
       "TOKENIZERS_PARALLELISM": "false",
       "VLLM_USE_FLASHINFER_SAMPLER": "0",
       "T2S_LLM_TIMEOUT_S": "1200"}
CODE_DIRS = ["src", "config", "knowledge", "scripts", "db", "db_t2s", "evalset"]
SKIP = ["**/__pycache__", "**/*.pyc", "fresh2*", "fresh3*", "fresh4*", "**/*.zip"]
WEB_GPU = "L4:2"   # GPU0 = SQL загвар (d2), GPU1 = орчуулагч (qwen3.5-9b)
WEB_VLLM = {       # T2S_VLLM_ARGS__<нэр>: L4 24 GB тус бүрт. Орчуулагч FP8 (bf16 жин ≈19 GB — KV cache-д зай үлдэхгүй)
    "arctic_r1_7b": "--dtype half --max-model-len 24576 --gpu-memory-utilization 0.90 --enable-prefix-caching",
    "qwen3_5_9b": "--quantization fp8 --max-model-len 8192 --gpu-memory-utilization 0.90",
}

image = (   # t2s_modal.py-ийн суурь image-тэй ижил алхмууд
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
for _d in CODE_DIRS:
    image = image.add_local_dir(str(REPO / _d), remote_path=f"{ROOT}/{_d}", ignore=SKIP)
for _f in ("requirements.txt", "requirements-gpu.txt"):
    image = image.add_local_file(str(REPO / _f), remote_path=f"{ROOT}/{_f}")

app = modal.App("t2s-web", image=image)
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
    opts = "-p 5432 -c max_connections=200 -c shared_buffers=2GB -c work_mem=64MB -c listen_addresses=localhost"
    subprocess.run(["su", "postgres", "-c", f'{PG_BIN}/pg_ctl -D {PG_DATA} -o "{opts}" -l /tmp/pg.log -w -t 120 start'],
                   check=True)


def _web_requests(log: Path) -> int:
    """Вэбийн access log дахь хүсэлтийн тоо (/health-ээс бусад) — хоосон зогссон эсэхийг үүгээр хэмжинэ."""
    try:
        return sum(1 for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()
                   if 'HTTP/1.1"' in ln and '"GET /health' not in ln)
    except FileNotFoundError:
        return 0


@app.function(gpu=WEB_GPU, volumes={VOL: work, HF: hf_cache}, timeout=4 * 3600, cpu=8, memory=32768,
              max_containers=1)
def run_web(key: str, minutes: int = 120, idle_min: int = 20) -> None:
    t0 = time.time()
    os.chdir(ROOT)
    os.environ["T2S_LLM_TIMEOUT_S"] = "900"
    os.environ.update({f"T2S_VLLM_ARGS__{k}": v for k, v in WEB_VLLM.items()})
    _link_persistent()
    _start_postgres()
    _sh("t2s db-build")
    if not (Path(ROOT) / "build/index_web/.ok").exists():   # vLLM асахаас өмнө GPU-гаар (bge-m3)
        _sh("T2S_EMBED_DEVICE=auto t2s index-build --dev-examples --extra-examples knowledge/examples_plus_all.jsonl "
            "--out build/index_web > build/index_web.json && touch build/index_web/.ok")
        work.commit()
    log = Path(ROOT) / "build/logs/web_modal.log"
    web = None
    try:
        _sh("CUDA_VISIBLE_DEVICES=0 MODEL_PATH=adapters/d2__arctic-r1-7b__merged16 SERVED=d2 "
            "bash scripts/server/serve_model.sh arctic-r1-7b 8000")
        _sh("CUDA_VISIBLE_DEVICES=1 bash scripts/server/serve_model.sh qwen3.5-9b 8001")
        hf_cache.commit()   # Qwen3.5-9B-ийн татсан жинг дараагийн удаад хадгална
        log.parent.mkdir(parents=True, exist_ok=True)
        web = subprocess.Popen(
            ["bash", "-c", "source scripts/server/env.sh && exec python -m mn_text2sql serve --run WEB "
                           f"--host 0.0.0.0 --port 8090 > {log} 2>&1"],
            cwd=ROOT, env={**os.environ, "T2S_CONFIG": "config/web.yaml", "T2S_WEB_MODEL": "d2",
                           "T2S_WEB_TRANSLATOR": "qwen3.5-9b", "T2S_WEB_TRANSLATOR_URL": "http://localhost:8001/v1",
                           "T2S_WEB_KEY": key})
        for _ in range(120):
            try:
                urllib.request.urlopen("http://localhost:8090/health", timeout=3)
                break
            except Exception:  # noqa: BLE001 — асаж байна
                if web.poll() is not None:
                    raise RuntimeError("вэб унтарлаа:\n" + log.read_text(encoding="utf-8", errors="replace")[-3000:])
                time.sleep(5)
        with modal.forward(8090) as tunnel:
            print(f"TUNNEL: {tunnel.url}", flush=True)
            print(f"[web] бэлэн ({(time.time() - t0) / 60:.1f} мин асаав); хоосон {idle_min} мин эсвэл {minutes} мин "
                  "болоход зогсоно", flush=True)
            deadline = time.time() + minutes * 60
            last_n, last_t, beat = -1, time.time(), time.time()
            while time.time() < deadline and web.poll() is None:
                time.sleep(30)
                n = _web_requests(log)
                if n != last_n:
                    last_n, last_t = n, time.time()
                elif time.time() - last_t > idle_min * 60:
                    print(f"[web] {idle_min} мин хүсэлтгүй — зогсооно", flush=True)
                    break
                if time.time() - beat >= 300:
                    beat = time.time()
                    print(f"[web] ажиллаж байна: {n} хүсэлт; үлдсэн {(deadline - time.time()) / 60:.0f} мин", flush=True)
            else:
                print("[web] хугацаа дууслаа эсвэл вэб унтарсан — зогсооно", flush=True)
    finally:
        if web is not None and web.poll() is None:
            web.terminate()
        _sh("bash scripts/server/serve_model.sh stop", check=False)
        print(f"[web] нийт контейнерийн хугацаа {(time.time() - t0) / 60:.1f} мин", flush=True)
        work.commit()


@app.local_entrypoint()
def main(minutes: int = 120, idle_min: int = 20):
    import secrets
    key = secrets.token_urlsafe(12)
    print(f"WEB KEY: {key}\nХолбоос: <TUNNEL>/?k={key}  ·  Studio: <TUNNEL>/builder?k={key}", flush=True)
    run_web.remote(key, minutes=minutes, idle_min=idle_min)
