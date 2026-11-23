"""F6 (transpile_fix, 2026-11-03): загвар SQLite-д байдаггүй огнооны modifier («end of year», «start/end of quarter»,
«end of month»), SQLite-ийн «weekday N», strftime('%w'/'%u') — PG руу. fix=False үед гаралт өмнөхтэй байт-байтаар ижил."""
import sqlglot

from mn_text2sql.pipeline.dialect import sqlite_to_postgres as t


def _pg_ok(sql: str) -> None:
    sqlglot.parse_one(sql, read="postgres")
    assert "DATE('" not in sql and "%w" not in sql and "STRFTIME" not in sql.upper()


def test_end_of_year_and_month():
    out = t("SELECT COUNT(*) FROM p WHERE d BETWEEN DATE('now','start of year') AND DATE('now','end of year')", fix=True)
    _pg_ok(out)
    assert "INTERVAL '1 YEAR' - INTERVAL '1 DAY'" in out.upper()
    out = t("SELECT DATE('2026-06-30','+1 month','end of month')", fix=True)
    _pg_ok(out)
    assert "INTERVAL '1 MONTH' - INTERVAL '1 DAY'" in out.upper()


def test_quarter_modifiers():
    out = t("SELECT DATE('now','start of quarter','-3 months')", fix=True)
    _pg_ok(out)
    assert "DATE_TRUNC('QUARTER'" in out.upper()
    out = t("SELECT DATE('now','end of quarter')", fix=True)
    _pg_ok(out)
    assert "INTERVAL '3 MONTH' - INTERVAL '1 DAY'" in out.upper()


def test_weekday_formats():
    out = t("SELECT CAST(strftime('%w', posting_date) AS INTEGER) + 1 AS wd FROM g", fix=True)
    _pg_ok(out)
    assert "EXTRACT(DOW FROM" in out.upper()
    out = t("SELECT strftime('%u', d) FROM g", fix=True)
    assert "EXTRACT(ISODOW FROM" in out.upper()


def test_weekday_modifier_in_strftime():
    out = t("SELECT strftime('%Y-%m', closed_date, 'start of month', 'weekday 0', '-3 month') FROM c", fix=True)
    _pg_ok(out)
    assert "MAKE_INTERVAL" in out.upper()


def test_no_fix_unchanged():
    # fix=False — хуучин зан төлөв (SQLite-д хүчингүй modifier-ийг хөндөхгүй)
    assert "DATE('now', 'end of year')" in t("SELECT DATE('now','end of year')")
    assert "'%w'" in t("SELECT strftime('%w', d) FROM g")
