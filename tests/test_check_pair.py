"""Tests for scripts/check_pair.py. Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_pair as cp  # noqa: E402

ONE = "- [problem:: slow builds] [solution:: cache deps] [area:: tooling] ^ps-tooling-20300102\n"
TWO = ONE + "- [problem:: flaky test] [solution:: pin clock] [area:: testing] ^ps-testing-20300102\n"
NO_SOLUTION = "- [problem:: slow builds] [area:: tooling] ^ps-tooling-20300103\n"

SIX = """## Problem

- 读者: a dev on a slow laptop
- 症状: builds take 9 minutes
- 代价: lost focus every build
- 根因: deps re-downloaded
- 解法: cached deps, now 2 minutes
- 读者收获: cut build time with one cache step

## Purpose
"""


class CheckPairTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name)
        d = self.vault / "Daily" / "2030"
        d.mkdir(parents=True)
        (d / "2030-01-01.md").write_text("# day\n" + ONE)
        (d / "2030-01-02.md").write_text("# day\n" + TWO)
        (d / "2030-01-03.md").write_text("# day\n" + NO_SOLUTION)
        (self.vault / "Tasks").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def task(self, ps, body=""):
        p = self.vault / "Tasks" / "t.md"
        p.write_text(f"---\ntitle: t\nps: {ps}\n---\n# t\n{body}")
        return p

    def run_check(self, ps, body="", public=False):
        return cp.check(self.task(ps, body), self.vault, public)

    def test_valid_anchor(self):
        r = self.run_check('"[[Daily/2030/2030-01-02#^ps-testing-20300102|2030-01-02]]"')
        self.assertTrue(r["ok"])
        self.assertEqual(r["status"], "ok")

    def test_plain_ref_from_other_vault(self):
        self.assertTrue(self.run_check("Daily/2030/2030-01-02#^ps-tooling-20300102")["ok"])

    def test_missing_anchor(self):
        r = self.run_check('"[[Daily/2030/2030-01-02#^ps-nope]]"')
        self.assertFalse(r["ok"])
        self.assertEqual(r["status"], "broken")

    def test_pair_without_solution(self):
        r = self.run_check('"[[Daily/2030/2030-01-03#^ps-tooling-20300103]]"')
        self.assertEqual(r["status"], "incomplete")

    def test_day_level_one_pair_passes(self):
        r = self.run_check('"[[2030-01-01]]"')
        self.assertTrue(r["ok"])
        self.assertEqual(r["status"], "day-level")

    def test_day_level_two_pairs_fails(self):
        r = self.run_check('"[[Daily/2030/2030-01-02|2030-01-02]]"')
        self.assertFalse(r["ok"])
        self.assertEqual(r["status"], "ambiguous")

    def test_empty_ps(self):
        r = self.run_check("")
        self.assertEqual(r["status"], "none")

    def test_missing_note(self):
        self.assertEqual(self.run_check('"[[Daily/2030/2030-09-09]]"')["status"], "broken")

    def test_list_value(self):
        p = self.vault / "Tasks" / "t.md"
        p.write_text("---\nps:\n  - \"[[2030-01-01]]\"\n  - \"[[Daily/2030/2030-01-02#^ps-tooling-20300102]]\"\n---\n")
        self.assertTrue(cp.check(p, self.vault)["ok"])

    def test_public_needs_six_fields(self):
        ps = '"[[Daily/2030/2030-01-02#^ps-tooling-20300102]]"'
        self.assertTrue(self.run_check(ps, SIX, public=True)["ok"])
        r = self.run_check(ps, SIX.replace("- 代价: lost focus every build\n", ""), public=True)
        self.assertEqual(r["status"], "problem-fields")
        r = self.run_check(ps, SIX.replace("## Problem\n", "## Problem\n\n待确认\n"), public=True)
        self.assertFalse(r["ok"])

    def test_cli_exit_codes(self):
        self.task('"[[2030-01-01]]"')
        self.assertEqual(cp.main([str(self.vault / "Tasks" / "t.md"), "--daily-vault", str(self.vault)]), 0)
        self.task("")
        self.assertEqual(cp.main([str(self.vault / "Tasks" / "t.md"), "--daily-vault", str(self.vault)]), 1)


if __name__ == "__main__":
    unittest.main()
