"""Сургалтын MADLAD кэшийн хамралт (d8, 2026-11-18): own_d8_clean.jsonl-ийн мөр бүрт (id:mn|question_mn) хоосон биш орчуулга
байгаа эсэх → дутуу мөрийн тоог хэвлэнэ (асуултын текстгүй).

    python scripts/dev/mt_cache_cov.py build/translations/m1_madlad_train_q8.jsonl build/d8/own_d8_clean.jsonl
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from mn_text2sql.training.sampling import load_mt_cache  # noqa: E402


def missing(cache_path: str, items_path: str) -> int:
    c = load_mt_cache(cache_path)
    miss = 0
    for x in Path(items_path).read_text(encoding="utf-8").splitlines():
        if x.strip():
            d = json.loads(x)
            miss += f"{d['id']}:mn|{(d.get('question_mn') or '').strip()}" not in c
    return miss


if __name__ == "__main__":
    print(missing(sys.argv[1], sys.argv[2]))
