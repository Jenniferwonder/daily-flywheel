"""Tests for scripts/done_targets.py. Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import done_targets as dt  # noqa: E402

DAY1 = ("# 2030-01-01\n## Review\n### 问题与解法\n"
        "- [problem:: slow builds] [solution:: cache deps] [area:: tooling] #share ^ps-tooling-20300101\n"
        "- [problem:: no id here] [solution:: x] [area:: tooling]\n")
DAY2 = ("# 2030-01-02\n- task:: [alpha](../../Tasks/New/Backlog/alpha.md)\n## Review\n### 问题与解法\n"
        "- [problem:: flaky test] [solution:: pin clock] [area:: testing] ^ps-testing-20300102\n")
REGISTRY = "---\nareas:\n  - tooling\n  - testing\n  - old-area\nretired:\n  - old-area\n---\n# reg\n"


def task(status, actions="", ps="", extra=""):
    return (f"---\ntitle: t\nstatus: {status}\ntags:\n  - AI\nps: {ps}\n{extra}---\n# t\n"
            f"## Actions\n{actions}\n## Outcomes\n- [ ] not an action\n")


class DoneTargetsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        v = self.vault = Path(self.tmp.name)
        (v / "Daily" / "2030" / "W1").mkdir(parents=True)
        (v / "Daily" / "2030" / "W1" / "2030-01-01.md").write_text(DAY1)
        (v / "Daily" / "2030" / "W1" / "2030-01-02.md").write_text(DAY2)
        (v / "Daily" / "ref-ps-pair-areas.md").write_text(REGISTRY)
        b = v / "Tasks" / "New" / "Backlog"
        b.mkdir(parents=True)
        (v / "Tasks" / "New" / "Completed").mkdir()
        (b / "alpha.md").write_text(task("To Do", "- [ ] write tests\n- [x] done one ✅ 2030-01-01\n"))
        (b / "beta.md").write_text(task("In Progress", ps='"[[Daily/2030/W1/2030-01-01#^ps-tooling-20300101|2030-01-01]]"',
                                        extra="area: tooling\n"))
        (b / "gamma.md").write_text(task("Done"))
        (v / "Tasks" / "New" / "Completed" / "delta.md").write_text(task("To Do"))

    def tearDown(self):
        self.tmp.cleanup()

    def run_collect(self, date="2030-01-02"):
        return dt.collect(self.vault, date)

    def test_today_note_found(self):
        self.assertEqual(self.run_collect()["today"]["note"], "Daily/2030/W1/2030-01-02")

    def test_today_note_missing(self):
        self.assertIsNone(self.run_collect("2030-02-01")["today"]["note"])

    def test_tasks_open_only_and_ordered(self):
        names = [t["path"].rsplit("/", 1)[1] for t in self.run_collect()["tasks"]]
        self.assertEqual(names, ["alpha", "beta"])  # linked today first; done and Completed left out

    def test_legacy_emoji_statuses_still_read(self):
        b = self.vault / "Tasks" / "New" / "Backlog"
        (b / "old-done.md").write_text(task("🟢Done"))
        (b / "old-doing.md").write_text(task("🟡Doing"))
        ts = {t["path"].rsplit("/", 1)[1]: t["status"] for t in self.run_collect()["tasks"]}
        self.assertNotIn("old-done", ts)
        self.assertEqual(ts["old-doing"], "In Progress")

    def test_task_fields(self):
        ts = {t["path"].rsplit("/", 1)[1]: t for t in self.run_collect()["tasks"]}
        self.assertTrue(ts["alpha"]["linked_today"])
        self.assertEqual(ts["alpha"]["open_actions"], ["write tests"])
        self.assertEqual(ts["beta"]["area"], ["tooling"])
        self.assertEqual(ts["beta"]["tags"], ["AI"])
        self.assertTrue(ts["beta"]["ps"][0].endswith("#^ps-tooling-20300101|2030-01-01]]"))

    def test_doing_before_todo_when_not_linked(self):
        names = [t["path"].rsplit("/", 1)[1] for t in self.run_collect("2030-02-01")["tasks"]]
        self.assertEqual(names, ["beta", "alpha"])

    def test_pairs_need_block_id_newest_first(self):
        ps = self.run_collect()["pairs"]
        self.assertEqual([p["block"] for p in ps], ["ps-testing-20300102", "ps-tooling-20300101"])
        self.assertEqual(ps[1]["ref"], "[[Daily/2030/W1/2030-01-01#^ps-tooling-20300101|2030-01-01]]")
        self.assertEqual(ps[1]["problem"], "slow builds")
        self.assertTrue(ps[1]["share"])
        self.assertFalse(ps[0]["share"])
        self.assertTrue(ps[0]["has_solution"])

    def test_areas_hide_retired_keep_numbers(self):
        self.assertEqual(self.run_collect()["areas"],
                         [{"n": 1, "area": "tooling", "pairs": 1}, {"n": 2, "area": "testing", "pairs": 1}])

    def test_missing_registry(self):
        (self.vault / "Daily" / "ref-ps-pair-areas.md").unlink()
        self.assertEqual(self.run_collect()["areas"], [])

    def test_wikilink_task_line(self):
        self.assertEqual(dt.linked_task_names("- task:: [[alpha]]\n- task:: [b](x/beta.md)\n"), {"alpha", "beta"})


if __name__ == "__main__":
    unittest.main()
