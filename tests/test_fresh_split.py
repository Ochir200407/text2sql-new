"""2026-11-02: шинэ «fresh» хуваалт (evalset/fresh.jsonl) — runner, reselect нь config-ийн fresh_file-ыг ашиглана; dev/test
хуучнаараа."""
from pathlib import Path

from mn_text2sql.config import load_config
from mn_text2sql.eval.reselect import _split_file
from mn_text2sql.eval.runner import split_files


def test_fresh_split_maps_to_config_file():
    cfg = load_config()
    assert cfg["eval"]["fresh_file"] == "evalset/fresh.jsonl"
    assert split_files(cfg, "fresh") == ["evalset/fresh.jsonl"]
    assert split_files(cfg, "dev") == [cfg["eval"]["dev_file"]]
    assert split_files(cfg, "test") == [cfg["eval"]["test_file"]]
    assert split_files(cfg, "evalset/other.jsonl") == ["evalset/other.jsonl"]   # шууд зам хэвээр
    assert _split_file(cfg, "fresh").name == "fresh.jsonl"
    assert _split_file(cfg, "test") == Path(_split_file(cfg, "test"))
    assert _split_file(cfg, "dev").name == "dev.jsonl" and _split_file(cfg, "test").name == "test.jsonl"


def test_fresh_jsonl_matches_parts_build():
    """fresh.jsonl = fresh_parts-ыг нэрийн (том/жижиг үсэг ялгах) дарааллаар нэгтгэсэн; Windows-ийн Path эрэмбэ NK08-ийн
    сүүлийн солих хувилбарыг (ZZ_review_fgold2) хуучнаар дарж байсан (2026-11-02)."""
    import importlib.util
    import json

    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("_build_fresh", root / "scripts/dev/build_fresh.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    built = mod.build()
    on_disk = [json.loads(x) for x in (root / "evalset/fresh.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    assert built == on_disk
    nk08 = next(d for d in built if d["id"] == "NK08")
    assert "segment_name" in nk08["gold_sql"]
