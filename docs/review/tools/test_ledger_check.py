"""Tests for ledger_check.py (stdlib unittest). Run: python -X utf8 docs/review/tools/test_ledger_check.py"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger_check as lc  # noqa: E402


class ClaimStatusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "a.tex").write_text("C3 & 30 (10.0\\%) & 26 \\\\\nбусад мөр +1.3 хувь\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def st(self, old, new):
        return lc.claim_status({"id": "x", "task": "T03", "file": "a.tex", "old": old, "new": new}, self.root)

    def test_open_when_old_present_and_new_unknown(self):
        self.assertEqual(self.st("30 (10.0\\%) & 26", None), "open")

    def test_pending_when_old_absent_and_new_unknown(self):
        self.assertEqual(self.st("+1.4 хувь", None), "pending")

    def test_fixed_when_old_gone_and_new_present(self):
        self.assertEqual(self.st("+1.4 хувь", "+1.3 хувь"), "fixed")

    def test_open_when_old_present_and_new_absent(self):
        self.assertEqual(self.st("30 (10.0\\%) & 26", "29 (9.7\\%) & 24"), "open")

    def test_conflict_when_old_and_new_both_present(self):
        (self.root / "a.tex").write_text("30 (10.0\\%) & 26 ба 29 (9.7\\%) & 24\n", encoding="utf-8")
        self.assertEqual(self.st("30 (10.0\\%) & 26", "29 (9.7\\%) & 24"), "conflict")

    def test_conflict_when_neither_present(self):
        self.assertEqual(self.st("ямар нэг хуучин", "ямар нэг шинэ"), "conflict")

    def test_old_inside_new_counts_as_fixed(self):
        (self.root / "a.tex").write_text("28 view бүхий text2sql давхарга\n", encoding="utf-8")
        self.assertEqual(self.st("28 view", "28 view бүхий text2sql давхарга"), "fixed")

    def test_deleted_text_counts_as_fixed_when_new_is_empty(self):
        self.assertEqual(self.st("+1.4 хувь", ""), "fixed")
        self.assertEqual(self.st("30 (10.0\\%) & 26", ""), "open")

    def test_missing_file_is_conflict(self):
        self.assertEqual(lc.claim_status({"id": "x", "task": "T03", "file": "nope.tex", "old": "a", "new": "b"},
                                         self.root), "conflict")

    def rst(self, old, new):
        c = {"id": "x", "task": "T03", "file": "a.tex", "old": old, "new": new, "restyled": "S1"}
        return lc.claim_status(c, self.root)

    def test_restyled_claim_passes_when_its_numbers_survive_the_rewording(self):
        # file holds 30, 10.0, 26, 1.3: the reworded fix "+1.3 хувийн ахиц" is gone but its number is there
        self.assertEqual(self.rst("+1.4 хувь", "ахиц +1.3 хувь байв"), "restyled")

    def test_restyled_claim_fails_when_a_number_of_the_fix_is_lost(self):
        self.assertEqual(self.rst("+1.4 хувь", "ахиц +1.7 хувь байв"), "conflict")

    def test_restyled_claim_fails_when_the_old_text_is_back(self):
        self.assertEqual(self.rst("+1.3 хувь", "ахиц +1.3 хувь байв"), "open")

    def test_retired_wording_split_by_a_line_break_is_still_found(self):
        text = "эхний мөр\nолон домэйн\nхолилдсон асуулт\n"
        self.assertEqual(lc.retired_in_text(["олон домэйн холилдсон"], text), [(2, "олон домэйн холилдсон")])

    def test_numbers_skip_comments_and_reference_arguments(self):
        self.assertEqual(lc.numbers("H3 \\ref{sec:ch7} 57.6\\% \\cite{li_2023_bird} 5 010 % 99"),
                         ["3", "57.6", "5", "010"])


class SnapshotTest(unittest.TestCase):
    ROWS = [{"split": "dev", "config": "M1a", "stem": "s", "n": 300, "ans_ok": 127, "unans_ok": 17,
             "amb_ok": 16, "overall_ok": 160, "ex": 56.7, "lat_p95_s": 1.0}]

    def test_core_fields_only(self):
        core = lc.snapshot_rows(self.ROWS)
        self.assertEqual(set(core[0]), set(lc.SNAPSHOT_FIELDS))

    def test_unchanged_and_changed(self):
        stored = lc.snapshot_rows(self.ROWS)
        self.assertTrue(lc.snapshot_equal(lc.snapshot_rows(self.ROWS), stored))
        changed = [dict(self.ROWS[0], overall_ok=161)]
        self.assertFalse(lc.snapshot_equal(lc.snapshot_rows(changed), stored))


class MainExitCodeTest(unittest.TestCase):
    def test_task_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.tex").write_text("+1.3 хувь\n30 (10.0\\%)\n", encoding="utf-8")
            claims = [{"id": "L1", "task": "T04", "file": "a.tex", "old": "+1.4 хувь", "new": "+1.3 хувь"},
                      {"id": "L2", "task": "T03", "file": "a.tex", "old": "30 (10.0\\%)", "new": "29 (9.7\\%)"}]
            cp = root / "claims.json"
            cp.write_text(json.dumps(claims, ensure_ascii=False), encoding="utf-8")
            base = ["--claims", str(cp), "--root", str(root), "--no-snapshot"]
            self.assertEqual(lc.main(base + ["--task", "T04"]), 0)
            self.assertEqual(lc.main(base + ["--task", "T03"]), 1)
            self.assertEqual(lc.main(base), 0)  # no --task: report only, conflicts would fail


class RetiredTest(unittest.TestCase):
    """Retired wording must not survive anywhere in the thesis, whatever its case or file."""

    def _tree(self, d: str) -> Path:
        rep = Path(d) / "report_diplom"
        (rep / "Chapters").mkdir(parents=True)
        (rep / "Chapters" / "a.tex").write_text("ok line\nУрьдчилан Зарласан M1ens\n", encoding="utf-8")
        (rep / "b.tex").write_text("урьдчилан бүртгэсэн\n", encoding="utf-8")
        (rep / "notes.txt").write_text("зарласан\n", encoding="utf-8")  # not a .tex file
        return rep

    def test_retired_hits_are_case_insensitive_in_any_tex_file(self):
        with tempfile.TemporaryDirectory() as d:
            hits = lc.retired_hits(["зарласан", "131 нэрлэсэн"], self._tree(d))
            self.assertEqual(hits, [("Chapters/a.tex", 2, "зарласан")])

    def test_main_fails_when_retired_wording_remains(self):
        with tempfile.TemporaryDirectory() as d:
            rep = self._tree(d)
            claims, retired = Path(d) / "claims.json", Path(d) / "retired.json"
            claims.write_text("[]", encoding="utf-8")
            retired.write_text(json.dumps(["зарласан"], ensure_ascii=False), encoding="utf-8")
            base = ["--claims", str(claims), "--root", d, "--retired", str(retired), "--no-snapshot"]
            self.assertEqual(lc.main(base), 1)
            (rep / "Chapters" / "a.tex").write_text("урьдчилан бүртгэсэн\n", encoding="utf-8")
            self.assertEqual(lc.main(base), 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
