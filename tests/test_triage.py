"""2026-11-17: асуултын ангилагч (pipeline/triage.py) ба scripts/dev/triage_sim.py."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from mn_text2sql.pipeline import triage

ROOT = Path(__file__).resolve().parents[1]


def test_parse_label_json_and_fallback():
    assert triage.parse_label('{"label": "Ambiguous", "reason": "vague"}') == ("ambiguous", "vague")
    assert triage.parse_label('<think>x</think> {"label":"unanswerable","reason":"pii"}')[0] == "unanswerable"
    assert triage.parse_label('label is "answerable"')[0] == "answerable"
    assert triage.parse_label("no idea")[0] is None
    assert triage.parse_label('{"label": "maybe"}')[0] is None


def test_summarize_ignores_parse_failures():
    p = triage.summarize(["ambiguous", "ambiguous", None, "answerable"])
    assert p == {"answerable": 0.333, "ambiguous": 0.667, "unanswerable": 0.0}
    assert triage.summarize([None]) == {"answerable": 0.0, "ambiguous": 0.0, "unanswerable": 0.0}


def test_prompt_has_schema_and_no_eval_questions():
    msgs = triage.triage_messages("Зээл хэд байна?", "How many loans?")
    s = msgs[0]["content"]
    assert "t2s.loans" in s and "AMBIGUOUS TERMS" in s
    assert "Machine translation" in msgs[1]["content"]
    # eval-ийн асуултын id (dev/test/fresh) prompt-д орохгүй
    for line in (ROOT / "evalset/dev.jsonl").read_text(encoding="utf-8").splitlines()[:50]:
        q = json.loads(line)["question_mn"]
        assert q not in s


def test_sealed_split_requires_final():
    with pytest.raises(SystemExit):
        triage.build_triage({"llm": {}}, [], ["mn"], split="fresh3")


def test_triage_sim(tmp_path):
    runs = tmp_path / "runs" / "fresh" / "R"
    runs.mkdir(parents=True)
    rows = [{"question_id": "A", "variant": "mn", "category": "ambiguous", "status": "answered", "correct": False},
            {"question_id": "B", "variant": "mn", "category": "answerable", "status": "answered", "correct": True},
            {"question_id": "C", "variant": "mn", "category": "unanswerable", "status": "answered", "correct": False}]
    (runs / "m__mn__s0.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    tri = tmp_path / "t.jsonl"
    recs = [{"id": "A", "variant": "mn", "p": {"answerable": 0.2, "ambiguous": 0.8, "unanswerable": 0.0}},
            {"id": "B", "variant": "mn", "p": {"answerable": 0.4, "ambiguous": 0.6, "unanswerable": 0.0}},
            {"id": "C", "variant": "mn", "p": {"answerable": 0.0, "ambiguous": 0.0, "unanswerable": 1.0}}]
    tri.write_text("\n".join(json.dumps(r) for r in recs), encoding="utf-8")
    out = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/dev/triage_sim.py"), "--triage", str(tri),
                          "--root", str(tmp_path / "runs"), "--run", "R", "--splits", "fresh", "--ta", "0.7",
                          "--tu", "0.6"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    assert "1/3" in out and "3/3" in out and "+2 −0" in out
