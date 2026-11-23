from datetime import date

import pytest

from mn_text2sql.knowledge.sql_rules import sql_rules
from mn_text2sql.pipeline.selection import rule_decision_for


@pytest.mark.parametrize("q", ["Том дүнтэй AML сэрэмжлүүлэг хэд байна?", "Туршлагатай зээлийн мэргэжилтэн хэд байна?",
                               "Залуу зээлдэгчдийн PAR30 хэд вэ?", "Сүүлийн үед хэдэн зээлийг данснаас хассан бэ?",
                               "Энэ онд хадгаламж хэр өссөн бэ?"])
def test_vague_question_clarifies(q):
    assert rule_decision_for("v3", q, None, refuse=False, clarify=True) == ("clarify", "vague_threshold")


@pytest.mark.parametrize("q", ["Хамгийн их дүнтэй сэрэмжлүүлгийн дугаар болон дүнг хэлээч.",
                               "Хамгийн залуу харилцагч хэдэн онд төрсөн бэ?",
                               "2025 онд хэдэн шинэ харилцагч бүртгүүлсэн бэ?",
                               "50 сая төгрөгөөс дээш том дүнтэй гүйлгээ хэд вэ?",
                               "36 сараас урт хугацаатай зээл хэд вэ?"])
def test_clear_question_not_clarified(q):
    assert rule_decision_for("v3", q, None, refuse=False, clarify=True) is None


def test_v2_unchanged():
    assert rule_decision_for("v2", "Залуу зээлдэгчдийн PAR30 хэд вэ?", None, refuse=False, clarify=True) is None


def test_sql_rules_dates_follow_as_of():
    text = " ".join(sql_rules(date(2026, 6, 30)))
    assert "'this year' means 2026" in text and "calendar year 2025" in text and "June 2026" in text


def test_sql_rules_ongoing_case_only_when_asked():
    assert not any("ongoing" in x for x in sql_rules("2026-06-30", "Хэдэн зээл байна?"))
    assert any("ongoing" in x for x in sql_rules("2026-06-30", "Одоо үргэлжилж буй кейс хэд вэ?"))
