"""Tests for pair_store.py, pair_depth.py and migrate_pairs.py. Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_pair as cp  # noqa: E402
import migrate_pairs as mg  # noqa: E402
import pair_depth as pd  # noqa: E402
import pair_store as ps  # noqa: E402

D1, D2, D3 = "2030-01-01", "2030-01-02", "2030-01-03"


class PairNoteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name)
        self.dir = self.vault / "Pairs"
        (self.vault / "Tasks").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def new(self, **kw):
        return ps.create(self.dir, "slow builds", "tooling", D1, **kw)

    def task(self, name, stem, status="In Progress"):
        (self.vault / "Tasks" / f"{name}.md").write_text(f'---\nstatus: {status}\nps: "[[{stem}]]"\n---\n')

    def test_numbers_and_linked_task_table(self):
        a, b = self.new(), self.new()
        self.assertEqual((a.stem, b.stem), ("ps-0001-slow-builds", "ps-0002-slow-builds"))
        self.assertIn('WHERE contains(flat(list(ps)), this.file.link)', a.read_text())

    def test_levels_climb_and_share_state(self):
        p = self.new()
        steps = [("plan", "cache deps"), ("tried", "cached deps → worked")]
        for n, (record, text) in enumerate(steps, 1):
            ps.add_entry(p, record, text, D1)
            self.assertEqual(pd.level(ps.load(p)), n)
        ps.solve(p, 'cache "deps"', D1)
        self.assertEqual(pd.level(ps.load(p)), 3)
        self.assertEqual(ps.load(p)["solution"], 'cache "deps"')
        self.assertEqual(pd.ready(ps.load(p)), ["solution piece"])
        ps.add_entry(p, "explained", "post", D2)
        self.assertEqual((pd.level(ps.load(p)), pd.share_state(ps.load(p))), (4, "final, not published"))
        ps.add_entry(p, "shared", "solution piece · http://x", D2)
        self.assertEqual(pd.share_state(ps.load(p)), "shared (1)")
        ps.add_entry(p, "why", "no lockfile [[note]]", D3)
        self.assertEqual(pd.ready(ps.load(p)), ["re-share"])
        ps.add_entry(p, "proven", "a reader · http://y", D3)
        self.assertEqual(pd.level(ps.load(p)), 5)

    def test_failed_try_is_not_solved_and_gap_blocks_later_levels(self):
        p = self.new()
        ps.add_entry(p, "tried", "rebooted → didn't", D1)
        ps.add_entry(p, "explained", "talk", D1)
        self.assertEqual(pd.level(ps.load(p)), 2)
        ps.solve(p, "cache", D1)
        self.assertEqual(pd.level(ps.load(p)), 2)

    def test_done_task_try_sets_level_2_without_counting(self):
        p = self.new()
        ps.add_entry(p, "plan", "cache deps", D1)
        ps.add_entry(p, "tried", "cache task (task Done) → ?", D2)
        pair = ps.load(p)
        self.assertEqual(pd.level(pair), 2)
        self.assertTrue(pd.result_pending(pair))
        self.assertEqual(pd.last(pair, pd.COUNTING), "")
        self.assertEqual(pd.describe(pair)["last_record"], D1)
        ps.solve(p, "cache", D2)
        self.assertEqual(pd.level(ps.load(p)), 2)
        ps.add_entry(p, "tried", "cache task → didn't", D3)
        pair = ps.load(p)
        self.assertFalse(pd.result_pending(pair))
        self.assertEqual((pd.level(pair), pd.last(pair, ("tried",))), (2, D3))
        ps.add_entry(p, "tried", "cache task again → worked", D3)
        self.assertEqual(pd.level(ps.load(p)), 3)

    def test_problem_piece_needs_own_and_outside_evidence(self):
        p = self.new()
        for text in ("9 min build (own)", "14 posts · http://a (others)"):
            ps.add_entry(p, "evidence", text, D1)
        self.assertEqual(pd.ready(ps.load(p)), [])
        ps.add_entry(p, "evidence", "2 h lost a week (own)", D1)
        self.assertEqual(pd.ready(ps.load(p)), ["problem piece"])

    def test_check_pair_suggest_and_check(self):
        p = self.new()
        self.task("t", p.stem, "Done")
        self.assertEqual(cp.check(self.vault / "Tasks" / "t.md", self.vault)["status"], "incomplete")
        ps.add_entry(p, "tried", "cached → worked", D1)
        self.assertTrue(cp.check(self.vault / "Tasks" / "t.md", self.vault)["ok"])
        tasks = pd.task_notes(self.vault)
        self.assertEqual(pd.suggest(ps.all_pairs(self.dir), tasks), p.stem)
        self.task("u", "ps-0009-gone")
        found = pd.check(self.vault, ps.all_pairs(self.dir), pd.task_notes(self.vault))
        self.assertEqual(len(found), 2, found)

    def test_migration_keeps_wording_and_repoints_links(self):
        day = self.vault / "Daily" / f"{D1}.md"
        day.parent.mkdir()
        lines = [f"- [problem:: flaky test] [solution:: plan: pin clock; {D2}：ran 50 times] [why:: time] "
                 "[area:: testing] #share ^ps-testing-20300101",
                 "- [problem:: slow ci] [solution:: cached deps] [area:: testing] ^ps-testing-20300101-2"]
        day.write_text("### x\n" + "\n".join(lines) + "\n")
        self.task("t", f"Daily/{D1}#^ps-testing-20300101-2|{D1}")
        rows = mg.propose(self.vault, self.dir)
        self.assertEqual(rows[0]["plan"], [[D1, "plan: pin clock"]])
        self.assertEqual(rows[0]["tried"], [[D2, "ran 50 times → worked"]])
        result = mg.apply(self.vault, self.dir, rows, self.vault / "bak")
        self.assertEqual(result["created"], 2)
        self.assertNotIn("problem::", day.read_text())
        self.assertIn(f"[[{rows[1]['number'] and 'ps-0002-slow-ci'}]]", (self.vault / "Tasks" / "t.md").read_text())
        self.assertEqual(result["still_linking_old_blocks"], [])
        self.assertIn("problem::", (self.vault / "bak" / "Daily" / f"{D1}.md").read_text())


if __name__ == "__main__":
    unittest.main()
