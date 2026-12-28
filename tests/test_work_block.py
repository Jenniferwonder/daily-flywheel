"""Tests for scripts/work_block.py. Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import work_block as wb  # noqa: E402

BASE = """OWNER: Demo
TIME_MODE: {mode}
WEEKLY_CAPACITY:
  - days: Mon-Fri
    slot: daytime
    hours: 1
    role: work           # day job: sprint items + capture
  - days: Mon-Fri
    slot: evening
    hours: 2
    role: build
  - days: Sun
    slot: any
    hours: 3
    role: ship+review

WORK_TRACKER_JQL: {jql}
WORK_TRACKER_TOOL: demo_search
"""
JQL = "project = DEMO AND sprint in openSprints()"
WED = date(2030, 1, 2)   # a Wednesday
SAT = date(2030, 1, 5)


def cfg(mode="part-time", jql=JQL):
    return BASE.format(mode=mode, jql=jql)


class WorkBlockTest(unittest.TestCase):
    def test_part_time_weekday_on(self):
        r = wb.decide(cfg(), WED)
        self.assertEqual(r["state"], "on")
        self.assertEqual(r["blocks"][0]["slot"], "daytime")

    def test_part_time_saturday_off(self):
        self.assertEqual(wb.decide(cfg(), SAT)["state"], "off")

    def test_full_time_weekday_off(self):
        r = wb.decide(cfg(mode="full-time"), WED)
        self.assertEqual(r["state"], "off")
        self.assertIn("full-time", r["reason"])

    def test_missing_mode_is_full_time(self):
        self.assertEqual(wb.decide(cfg().replace("TIME_MODE: part-time\n", ""), WED)["state"], "off")

    def test_empty_jql_off(self):
        self.assertEqual(wb.decide(cfg(jql=""), WED)["state"], "off")

    def test_no_work_role_off(self):
        self.assertEqual(wb.decide(cfg().replace("role: work", "role: capture"), WED)["state"], "off")

    def test_covers(self):
        self.assertTrue(wb.covers("Mon-Fri", 4))
        self.assertFalse(wb.covers("Mon-Fri", 5))
        self.assertTrue(wb.covers("Sat-Sun", 6))
        self.assertTrue(wb.covers("Mon,Wed", 2))
        self.assertTrue(wb.covers("Fri-Mon", 0))


if __name__ == "__main__":
    unittest.main()
