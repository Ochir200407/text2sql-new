"""Асуултын ангилагч (triage, 2026-11-17): ерөнхий LLM (анхдагч qwen3.5-9b) асуулт бүрийг answerable / ambiguous /
unanswerable гэж ангилна → reselect `--triage`-ээр тодруулга/татгалзалд ашиглана.

Шалтгаан (docs/WORKLOG.md 2026-11-17): rules v3-ын түлхүүр үг fresh-ийн хэллэгт тааруулагдсан тул fresh2-т хоёрдмол асуултын
4/32-т л тодруулга асуусан; хувилбаруудын санал зөрөлдөөн хоёрдмол байдлын дохио биш (хоёрдмол асуултын ихэнх нь 8/8).
Prompt нь зөвхөн ерөнхий тодорхойлолт (evalset/AUTHORING.md-ийн ангилал), схемийн товч (semantic_model) ба glossary-ийн
олон утгатай нэр томьёог агуулна — eval-ийн асуулт/жишээ АГУУЛАХГҮЙ (тааруулалтаас хамгаална).

Кэш: build/triage/<загвар>.jsonl ({id, variant, votes: [label…], p: {label: frac}, reasons, raw_ok}). n дээж
(temperature 0.7) → ангилал бүрийн давтамж = магадлал. Дахин ажиллуулахад дууссан (id, variant)-ийг алгасна.
"""

from __future__ import annotations

import json
import logging
import re
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import yaml

from ..config import Config, load_models, resolve_path
from ..llm.client import make_llm

log = logging.getLogger(__name__)

LABELS = ("answerable", "ambiguous", "unanswerable")
SEALED_SPLITS = ("fresh3", "fresh4")   # эцсийн нэг удаагийн хэмжилтээс өмнө ангилагчийг ажиллуулахгүй (final=True шаардана)

_SYSTEM = """You triage questions that employees of a Mongolian non-bank financial institution ask a Text-to-SQL
assistant over a read-only PostgreSQL database. The database "today" is 2026-06-30. Decide ONE label:

- "answerable": the question can be answered with ONE reasonable SQL query over the views below; normal business
  wording, standard KPIs (they have fixed definitions in the glossary), explicit or conventional time periods
  ("last year" = calendar 2025, "this month" = June 2026) are fine. Most questions are answerable.
- "unanswerable": the data does not exist in the views (e.g. staff salaries, branch rent, customer satisfaction,
  competitors), personal identifiers that are not stored (national ID, phone, home address, e-mail, account number),
  external knowledge (central-bank policy rate, inflation, laws), forecasts of the future, non-SQL tasks (write a
  letter, give advice), or requests to modify data (update/delete/insert).
- "ambiguous": a reasonable analyst would have to ask a clarifying question because two or more readings give
  DIFFERENT answers and nothing in the question decides between them — e.g. a vague threshold or measure ("big
  customers", "high interest", "the best branch" without saying by what), a term with several business meanings that
  is used without a qualifier (see AMBIGUOUS TERMS), or an unclear time window ("recently", "last 3 months" when it
  could be 90 days or 3 calendar months and the difference matters). Do NOT call a question ambiguous just because it
  could be phrased more precisely, or because there is a standard default.

Return ONE JSON object only: {"label": "...", "reason": "<one short English sentence>"}."""


def _schema_digest() -> str:
    m = yaml.safe_load(resolve_path("knowledge/semantic_model.yaml").read_text(encoding="utf-8"))["tables"]
    lines = []
    for name, t in m.items():
        cols = ", ".join(list((t.get("columns") or {}).keys())[:40])
        lines.append(f"- t2s.{name}: {t.get('en', '')} | columns: {cols}")
    return "\n".join(lines)


def _ambiguous_terms() -> str:
    g = yaml.safe_load(resolve_path("knowledge/glossary.yaml").read_text(encoding="utf-8"))
    out = []
    for t in g.get("terms", []):
        a = t.get("ambiguous")
        if not a:
            continue
        trig = ", ".join(map(str, a.get("triggers") or [t.get("term", "")]))
        qual = ", ".join(map(str, a.get("qualifiers") or []))
        out.append(f"- {t.get('en') or t.get('id')} (triggers: {trig}; resolved by: {qual or '-'}): "
                   f"{(a.get('note_en') or a.get('note_mn') or '').strip()[:300]}")
    return "\n".join(out)


_CTX: dict[str, str] = {}


def system_prompt() -> str:
    if "s" not in _CTX:
        _CTX["s"] = (_SYSTEM + "\n\nVIEWS:\n" + _schema_digest() + "\n\nAMBIGUOUS TERMS (ambiguous only when used "
                     "WITHOUT one of the resolving qualifiers):\n" + _ambiguous_terms())
    return _CTX["s"]


def triage_messages(question: str, question_en: str | None = None) -> list[dict]:
    user = f"Question: {question}"
    if question_en and question_en.strip() != question.strip():
        user += f"\nMachine translation (may contain errors): {question_en}"
    return [{"role": "system", "content": system_prompt()}, {"role": "user", "content": user}]


def parse_label(text: str) -> tuple[str | None, str]:
    text = (text or "").split("</think>")[-1]
    m = re.search(r"\{.*?\}", text, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            lab = str(obj.get("label", "")).strip().lower()
            if lab in LABELS:
                return lab, str(obj.get("reason", ""))[:300]
        except json.JSONDecodeError:
            pass
    low = text.lower()
    hits = [lab for lab in LABELS if f'"{lab}"' in low]
    return (hits[0], "") if len(hits) == 1 else (None, "")


def summarize(votes: list[str | None]) -> dict[str, float]:
    ok = [v for v in votes if v]
    c = Counter(ok)
    return {lab: round(c[lab] / len(ok), 3) if ok else 0.0 for lab in LABELS}


def cache_path(model_name: str):
    return resolve_path("build/triage") / f"{model_name}.jsonl"


def load_triage(path) -> dict[str, dict]:
    """{"<id>:<variant>": rec} — reselect `--triage`."""
    out = {}
    p = resolve_path(path) if isinstance(path, str) else path
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[f"{d['id']}:{d['variant']}"] = d
    return out


def build_triage(cfg: Config, items, variants: list[str], model_name: str | None = None, base_url: str | None = None,
                 workers: int = 8, samples: int = 5, translations: str | None = "m1_madlad_improved",
                 split: str | None = None, final: bool = False) -> dict:
    if split in SEALED_SPLITS and not final:
        raise SystemExit(f"triage: {split} битүүмжилсэн — эцсийн хэмжилтэд л (--final-test)")
    registry = load_models()
    model_name = model_name or "qwen3.5-9b"
    mspec = registry["models"].get(model_name, {})
    llm_cfg = dict(cfg["llm"], model=mspec.get("served_name", model_name))
    if base_url:
        llm_cfg["base_url"] = base_url
    if mspec.get("extra_body"):
        llm_cfg["extra_body"] = mspec["extra_body"]
    llm = make_llm(llm_cfg)
    tr = {}
    if translations:
        from .translate import load_translations
        tr = load_translations(resolve_path("build/translations") / f"{translations}.jsonl")
    path = cache_path(model_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    done = set(load_triage(path))
    jobs = [(it, v) for it in items for v in variants if it.question(v) and f"{it.id}:{v}" not in done]
    lock = threading.Lock()
    stats = {"done": 0, "parse_failed": 0, "skipped_done": len(done), "jobs": len(jobs)}

    def work(job):
        it, v = job
        msgs = triage_messages(it.question(v), tr.get(f"{it.id}:{v}"))
        try:
            resp = llm.chat(msgs, n=samples, temperature=0.7 if samples > 1 else 0.0, top_p=0.95, max_tokens=160)
            texts = resp.texts
        except Exception as e:  # noqa: BLE001 — нэг асуултын алдаа бусдыг зогсоохгүй
            log.warning("triage %s:%s: %s", it.id, v, e)
            return
        parsed = [parse_label(t) for t in texts]
        votes = [p[0] for p in parsed]
        rec = {"id": it.id, "variant": v, "votes": votes, "p": summarize(votes),
               "reasons": [p[1] for p in parsed][:3], "raw_ok": sum(1 for x in votes if x)}
        with lock, open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            stats["done"] += 1
            stats["parse_failed"] += 0 if rec["raw_ok"] else 1

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, jobs))
    stats["file"] = str(path)
    return stats
