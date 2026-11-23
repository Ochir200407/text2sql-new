"""Ерөнхий SQL дүрмийн evidence мөрүүд (sql_rules, M1sq; 2026-11-06).

Fresh-ийн хариулах боломжтой асуултын алдааны давтагддаг ангиуд (join-оор мөр олшрох, DISTINCT-гүй тоолох, харьцангуй огноо,
агшин зуурын хүснэгт) — тодорхой асуултад бус, асуудлын төрөлд зориулсан. docs/TRAIN_FAIL_ANALYSIS.md, docs/RESULTS_ADJUDICATED.md.
"""
from __future__ import annotations

from datetime import date

_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December")


def sql_rules(as_of: str | date, question_mn: str = "", question_en: str = "") -> list[str]:
    """Prompt-ын evidence-д нэмэх англи мөрүүд. as_of = бизнесийн өнөөдөр."""
    d = as_of if isinstance(as_of, date) else date.fromisoformat(str(as_of)[:10])
    lines = [
        "Rule: when the question counts entities (customers, borrowers, loans, cases), use COUNT(DISTINCT <entity id>) "
        "whenever the query joins a table that has several rows per entity.",
        "Rule: never SUM or AVG a parent column after joining a child table with several rows per parent; aggregate the "
        "child table in a subquery first. Never join two unrelated fact tables directly (for example loans with deposits, "
        "or loans with gl_entries): aggregate each one per the grouping key, then join the results.",
        "Rule: in a percentage, the numerator and denominator must count the same unit; 'what percent of customers' uses "
        "distinct customers in both.",
        "Rule: apply only the conditions the question states; do not add status or date filters it does not ask for.",
        f"Rule: 'this year' means {d.year}; 'last year' means calendar year {d.year - 1}, not the last 12 months; "
        f"'this month' means {_MONTHS[d.month - 1]} {d.year}. A date condition applies to the date of the event asked "
        "about (for example the action date, not the case opening date).",
        "Rule: for the state of a loan at a past month end, use loan_dpd_history with snapshot_date, not the current "
        "values in loans.",
    ]
    if "үргэлжилж буй" in (question_mn or "") or "ongoing" in (question_en or "").lower():
        lines.append("Rule: an ongoing collection case has status NOT IN ('RESOLVED', 'CLOSED', 'WRITTEN_OFF').")
    return lines
