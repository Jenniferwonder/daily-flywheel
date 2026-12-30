"""Tests for problem_map.py (df roots). Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_pair as cp  # noqa: E402
import pair_store as ps  # noqa: E402
import problem_map as pm  # noqa: E402

D1, D2 = "2030-01-01", "2030-01-02"
REGISTRY = "---\ntitle: areas\nareas:\n  - tooling\n  - docs\n  - meetings\nretired: []\n---\n# areas\n"


class ProblemMapTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.vault = root / "vault"
        self.notes = root / "notes"
        (self.vault / "Daily").mkdir(parents=True)
        (self.vault / "Tasks").mkdir()
        (self.vault / "Areas").mkdir()
        (self.notes / "req").mkdir(parents=True)
        (self.vault / "Daily" / "ref-areas.md").write_text(REGISTRY)
        self.map = root / "area-index.json"
        self.map.write_text(json.dumps({"defaults": {"task": "tooling"},
                                        "areas": [{"area": "tooling", "notes": ["a"]},
                                                  {"area": "docs", "notes": ["b"]}]}))
        self.config = root / "local.config.md"
        self.config.write_text(
            f"DAILY_VAULT: {self.vault}\nNOTES_VAULT: {self.notes}\nPAIR_AREAS_FILE: Daily/ref-areas.md\n"
            f"PAIRS_DIR: Pairs\nPROBLEMS_DIR: Problems\nAREA_MAP_FILE: {self.map}\nAREA_NOTES_DIR: Areas\n"
            "AREA_EXTRA_DIRS: req\nPROBLEMS_MAX_ACTIVE: 2\n")
        self.ctx = pm.Ctx(self.vault, self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def pair(self, problem, area, solved=False):
        p = ps.create(self.ctx.pairs, problem, area, D1)
        ps.add_entry(p, "why", f"cause of {problem}", D1)
        if solved:
            ps.add_entry(p, "tried", "did it → worked", D1)
            ps.solve(p, "the fix", D1)
        return p

    def test_map_groups_pairs_by_area_with_why_and_unplaced(self):
        self.pair("slow builds", "tooling", solved=True)
        self.pair("stale docs", "docs")
        m = pm.build_map(self.ctx)
        tooling = next(a for a in m["areas"] if a["area"] == "tooling")
        self.assertEqual((tooling["number"], tooling["pairs"][0]["level"]), (1, "Solved"))
        self.assertEqual(tooling["pairs"][0]["why"], ["cause of slow builds"])
        self.assertEqual(m["unplaced"], ["tooling", "docs"])
        pm.new_problem(self.ctx, "Work gets lost between people", ["tooling"], D1, slug="work-gets-lost")
        self.assertEqual(pm.build_map(self.ctx)["unplaced"], ["docs"])

    def test_problem_numbers_never_reused_and_active_cap(self):
        a = pm.new_problem(self.ctx, "first", ["tooling"], D1, active=True)
        b = pm.new_problem(self.ctx, "second", ["docs"], D1, active=True)
        self.assertEqual((a.stem, b.stem), ("fp-0001-first", "fp-0002-second"))
        with self.assertRaises(ValueError):
            pm.new_problem(self.ctx, "third", ["docs"], D1, active=True)
        c = pm.new_problem(self.ctx, "third", ["docs"], D1)
        with self.assertRaises(ValueError):
            pm.set_status(self.ctx, c, "active", D2)
        pm.set_status(self.ctx, a, "parked", D2)
        pm.set_status(self.ctx, c, "active", D2)
        a.unlink()
        self.assertEqual(pm.new_problem(self.ctx, "fourth", ["docs"], D2).stem, "fp-0004-fourth")
        f = pm.load_problem(c)
        self.assertEqual((f["status"], f["history"][-1]), ("active", f"{D2}：status candidate → active"))
        with self.assertRaises(ValueError):
            pm.new_problem(self.ctx, "x", ["unknown-area"], D1)

    def test_evidence_questions_areas_and_outline_gaps(self):
        self.pair("slow builds", "tooling", solved=True)
        self.pair("flaky tests", "tooling")
        f = pm.new_problem(self.ctx, "Work gets lost", ["tooling"], D1)
        pm.append_entry(f, "## Evidence", "evidence", "a survey (others) http://x", D1)
        pm.append_entry(f, "## Open questions", "question", "is it the same for teams?", D1)
        pm.set_areas(self.ctx, f, ["docs"], [], D2)
        self.assertEqual(pm.load_problem(f)["areas"], ["tooling", "docs"])
        out = pm.outline(self.ctx, f)
        self.assertIn("## 1. tooling", out)
        self.assertIn("ps-0002-flaky-tests: no solution yet", out)
        self.assertIn("docs: no pair yet", out)
        self.assertIn("evidence from others: 1 of 3", out)
        self.assertIn("open question: 2030-01-01：is it the same for teams?", out)
        self.assertIn("```dataviewjs", f.read_text())

    def test_rename_keeps_number_links_and_history(self):
        p = self.pair("slow builds", "tooling", solved=True)
        (self.vault / "Tasks" / "t1.md").write_text(f'---\narea: tooling\nps: "[[{p.stem}]]"\n---\n')
        (self.vault / "Tasks" / "t2.md").write_text("---\narea:\n  - docs\n  - tooling\n---\n")
        (self.notes / "req" / "r1.md").write_text("---\narea: tooling\n---\n")
        (self.vault / "Areas" / "tooling.md").write_text("---\ntitle: tooling\narea: tooling\n---\n# tooling\n"
                                                          'WHERE area = "tooling"\n')
        f = pm.new_problem(self.ctx, "Work gets lost", ["tooling"], D1)
        dry = pm.area_change(self.ctx, "rename", ["tooling", "build-speed"], D2)
        self.assertFalse(dry["applied"])
        self.assertIn("area: tooling", (self.vault / "Tasks" / "t1.md").read_text())
        pm.area_change(self.ctx, "rename", ["tooling", "build-speed"], D2, apply=True)
        reg = (self.vault / "Daily" / "ref-areas.md").read_text()
        self.assertEqual(cp.fm_values(cp.frontmatter(reg), "areas"), ["build-speed", "docs", "meetings"])
        self.assertIn("rename tooling → build-speed (number 1 kept)", reg)
        self.assertEqual(ps.load(p)["area"], "build-speed")
        self.assertIn("area: build-speed", (self.vault / "Tasks" / "t1.md").read_text())
        self.assertIn("  - build-speed", (self.vault / "Tasks" / "t2.md").read_text())
        self.assertIn("area: build-speed", (self.notes / "req" / "r1.md").read_text())
        self.assertEqual(pm.load_problem(f)["areas"], ["build-speed"])
        self.assertIn("rename tooling", pm.load_problem(f)["history"][-1])
        data = json.loads(self.map.read_text())
        self.assertEqual((data["areas"][0]["area"], data["defaults"]["task"]), ("build-speed", "build-speed"))
        self.assertFalse((self.vault / "Areas" / "tooling.md").exists())
        moved = (self.vault / "Areas" / "build-speed.md").read_text()
        self.assertIn('WHERE area = "build-speed"', moved)
        self.assertIn("# build-speed", moved)
        # the task still links the same pair note
        res = cp.check(self.vault / "Tasks" / "t1.md", self.vault)
        self.assertTrue(res["ok"], res)
        with self.assertRaises(ValueError):
            pm.area_change(self.ctx, "rename", ["docs", "build-speed"], D2)

    def test_merge_retire_and_move(self):
        p = self.pair("stale docs", "docs")
        pm.area_change(self.ctx, "merge", ["docs", "tooling"], D2, apply=True)
        reg = (self.vault / "Daily" / "ref-areas.md").read_text()
        fm = cp.frontmatter(reg)
        self.assertEqual(cp.fm_values(fm, "areas"), ["tooling", "docs", "meetings"])
        self.assertEqual(cp.fm_values(fm, "retired"), ["docs"])
        self.assertEqual(ps.load(p)["area"], "tooling")
        data = json.loads(self.map.read_text())
        self.assertEqual([a["area"] for a in data["areas"]], ["tooling"])
        self.assertEqual(data["areas"][0]["notes"], ["a", "b"])
        with self.assertRaises(ValueError):
            pm.area_change(self.ctx, "add", ["docs"], D2)
        with self.assertRaises(ValueError):
            pm.area_change(self.ctx, "retire", ["tooling"], D2)
        pm.area_change(self.ctx, "add", ["focus"], D2, apply=True)
        pm.area_change(self.ctx, "move", [p.stem, "focus"], D2, apply=True)
        self.assertEqual(ps.load(p)["area"], "focus")
        pm.area_change(self.ctx, "retire", ["meetings"], D2, apply=True)
        fm = cp.frontmatter((self.vault / "Daily" / "ref-areas.md").read_text())
        self.assertEqual(cp.fm_values(fm, "retired"), ["docs", "meetings"])
        self.assertEqual(len(cp.fm_values(fm, "history")), 4)

    def test_cli_map_and_dry_run(self):
        self.pair("slow builds", "tooling")
        self.assertEqual(pm.main(["--config", str(self.config), "map"]), 0)
        self.assertEqual(pm.main(["--config", str(self.config), "area", "rename", "tooling", "Bad Name"]), 1)
        self.assertEqual(pm.main(["--config", str(self.config), "area", "rename", "tooling", "build"]), 0)
        self.assertEqual(ps.load(next(self.ctx.pairs.glob("ps-*.md")))["area"], "tooling")


if __name__ == "__main__":
    unittest.main()
