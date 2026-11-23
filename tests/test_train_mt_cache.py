"""d8 (2026-11-18): сургалтын sample-ийн h4s prompt-д MADLAD орчуулга (T2S_TRAIN_EN_CACHE) ба m0_translate --in."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from mn_text2sql.training.sampling import load_mt_cache

ROOT = Path(__file__).resolve().parents[1]


def test_load_mt_cache_keys_and_staleness(tmp_path):
    p = tmp_path / "c.jsonl"
    rows = [{"id": "own_d8-T8X001", "variant": "mn", "source": "асуулт А", "text": "question A"},
            {"id": "own_d8-T8X002", "variant": "mn", "source": "асуулт Б", "text": "  "}]
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    c = load_mt_cache(str(p))
    assert c == {"own_d8-T8X001:mn|асуулт А": "question A"}      # хоосон орчуулга орохгүй
    assert "own_d8-T8X001:mn|асуулт өөр" not in c                 # эх асуулт өөрчлөгдвөл таарахгүй
    assert load_mt_cache("") == {}
    with pytest.raises(FileNotFoundError):
        load_mt_cache(str(tmp_path / "missing.jsonl"))


def _m0(*args):
    return subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/mt/m0_translate.py"), "--backend", "mock",
                           "--tag", "x_test_refuse", *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", cwd=ROOT)


def test_m0_translate_in_refuses_evalset(tmp_path):
    # битүүмжгүй dev-ээр шалгана (хамгаалалт алдагдсан ч fresh3-ийн орчуулга үүсэхгүй)
    r = _m0("--in", "evalset/dev.jsonl")
    assert r.returncode != 0 and "--split" in (r.stderr + r.stdout)
    # evalset-ийн асуултыг өөр хавтас руу хуулсан ч асуултын текстээр илэрнэ
    dev = (ROOT / "evalset/dev.jsonl").read_text(encoding="utf-8").splitlines()[:2]
    cp = tmp_path / "copy.jsonl"
    cp.write_text("\n".join(dev) + "\n", encoding="utf-8")
    r = _m0("--in", str(cp))
    assert r.returncode != 0 and "evalset" in (r.stderr + r.stdout)
    assert not (ROOT / "build/translations/x_test_refuse.jsonl").exists()


def test_mt_cache_cov_counts_missing(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts/dev"))
    from mt_cache_cov import missing
    cache = tmp_path / "c.jsonl"
    cache.write_text(json.dumps({"id": "own_d8-A", "variant": "mn", "source": "а", "text": "a"}) + "\n", encoding="utf-8")
    items = tmp_path / "i.jsonl"
    items.write_text(json.dumps({"id": "own_d8-A", "question_mn": "а"}) + "\n"
                     + json.dumps({"id": "own_d8-B", "question_mn": "б"}) + "\n", encoding="utf-8")
    assert missing(str(cache), str(items)) == 1


def test_pg_messages_prefers_mt_then_clean_english():
    from collections import Counter
    from types import SimpleNamespace

    from mn_text2sql.training.data import TrainItem
    from mn_text2sql.training.sampling import Sampler

    pipe = SimpleNamespace(translations={}, item_families={}, prompt_for=lambda q, v, i: ([{"role": "user"}], None))
    fake = SimpleNamespace(pipe=pipe, prompt_mode="h4s", render_stats=Counter(),
                           mt_cache={"own_d8-A:mn|асуулт": "MT text"}, item_family=lambda it: None)
    a = TrainItem(id="own_d8-A", source="own_d8", engine="postgres", gold_sql="SELECT 1", question_mn="асуулт",
                  question_en="clean A")
    b = TrainItem(id="own_d8-B", source="own_d8", engine="postgres", gold_sql="SELECT 1", question_mn="өөр",
                  question_en="clean B")
    Sampler._pg_messages(fake, a, "mn", a.question_mn)
    Sampler._pg_messages(fake, b, "mn", b.question_mn)
    assert pipe.translations == {"own_d8-A:mn": "MT text", "own_d8-B:mn": "clean B"}
    assert fake.render_stats["mt_question"] == 1 and fake.render_stats["english_question"] == 1
