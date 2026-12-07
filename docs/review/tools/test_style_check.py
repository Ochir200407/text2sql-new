"""Tests for style_check.py (stdlib unittest). Run: python -X utf8 docs/review/tools/test_style_check.py"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style_check as sc  # noqa: E402

BASE = ("Эцсийн систем (M1s8e\\_v3f) битүүмжилсэн fresh3 дээр 56.9\\% (132/232) авсан бөгөөд урьдчилан бүртгэсэн "
        "M1ens 59.6\\% \\cite{a, b}; H3 батлагдаагүй (§\\ref{sec:hyp}).\\label{sec:x}\n")


class CompareTest(unittest.TestCase):
    def fails(self, new):
        return sc.compare(BASE, new)[0]

    def test_reworded_text_with_same_facts_passes(self):
        new = ("Эцсийн системийг (M1s8e\\_v3f) битүүмжилсэн fresh3 дээр үнэлэв: 56.9\\% (132/232). Урьдчилан бүртгэсэн "
               "M1ens 59.6\\% авсан \\cite{a, b}. H3 батлагдаагүй (§\\ref{sec:hyp}).\\label{sec:x}\n")
        new = new.replace("Урьдчилан бүртгэсэн", "урьдчилан бүртгэсэн")
        self.assertEqual(self.fails(new), [])

    def test_changed_or_lost_number_fails(self):
        self.assertTrue(any("new numbers" in f for f in self.fails(BASE.replace("56.9", "57.9"))))
        self.assertTrue(any("numbers gone" in f for f in self.fails(BASE.replace(" (132/232)", ""))))

    def test_citation_label_and_ref_changes_fail(self):
        self.assertTrue(any("cite keys" in f for f in self.fails(BASE.replace("\\cite{a, b}", "\\cite{a}"))))
        self.assertTrue(any("labels" in f for f in self.fails(BASE.replace("\\label{sec:x}", ""))))
        self.assertTrue(any("refs" in f for f in self.fails(BASE.replace("\\ref{sec:hyp}", "\\ref{sec:y}"))))

    def test_calibrated_terms_must_stay_and_final_label_must_not_spread(self):
        self.assertTrue(any("calibrated" in f for f in self.fails(BASE.replace("батлагдаагүй", "няцаагдсан"))))
        self.assertTrue(any("эцсийн" in f for f in self.fails(BASE + "эцсийн дүн\n")))

    def test_new_table_fails_but_new_list_is_free(self):
        self.assertTrue(any("environments" in f for f in self.fails(BASE + "\\begin{table}\\end{table}\n")))
        self.assertEqual(self.fails(BASE + "\\begin{itemize}\\end{itemize}\n"), [])

    def test_metrics_count_long_sentences_and_brackets(self):
        m = sc.metrics(("үг " * 40).strip() + ". Богино (а) өгүүлбэр энд байна.\n")
        self.assertEqual(m[">35w"], 1)
        self.assertGreater(m["(/1k"], 0)


if __name__ == "__main__":
    unittest.main()
