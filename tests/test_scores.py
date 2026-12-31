"""Scores and the product track: pair_depth.score, pair_store.add_views, problem_map opportunities / focus /
gate, and parity with the Dataview twin views/df-scores.js (needs node; skipped without it). Fixtures are
invented; run with `python3 -I -m unittest discover -s tests` from the skill directory."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import pair_depth as pd  # noqa: E402
import pair_store as ps  # noqa: E402
import problem_map as pm  # noqa: E402

D1 = "2030-01-01"
KEYS = ("rank", "id", "focus", "state", "passed", "stage", "score", "docs", "last_gate", "next", "recheck_due")


class ScoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "vault"
        (self.vault / "Daily").mkdir(parents=True)
        (self.vault / "Tasks").mkdir()
        (self.vault / "Daily" / "ref-areas.md").write_text("---\nareas:\n  - tooling\n  - docs\nretired: []\n---\n")
        self.config = Path(self.tmp.name) / "local.config.md"
        self.config.write_text(f"DAILY_VAULT: {self.vault}\nPAIR_AREAS_FILE: Daily/ref-areas.md\n"
                               "PAIRS_DIR: Pairs\nPROBLEMS_DIR: Problems\nOPPORTUNITIES_DIR: Opportunities\n")
        self.ctx = pm.Ctx(self.vault, self.config)
        self.a = ps.create(self.ctx.pairs, "slow builds", "tooling", D1)
        self.b = ps.create(self.ctx.pairs, "stale docs", "docs", D1)
        self.f = pm.new_problem(self.ctx, "Work gets lost", ["tooling"], D1, slug="lost", active=True)
        self.g = pm.new_problem(self.ctx, "Nobody reads it", ["docs"], D1, slug="unread", active=True)

    def tearDown(self):
        self.tmp.cleanup()

    def task(self, name, stem, started=D1, ref="[[{}]]"):
        (self.vault / "Tasks" / f"{name}.md").write_text(
            f'---\nstatus: Done\nDateStarted: {started}\nps:\n  - "{ref.format(stem)}"\n---\n')

    def docs(self, names, checked=D1):
        d = self.ctx.opportunities / self.f.stem
        d.mkdir(parents=True, exist_ok=True)
        for n in names:
            pm.handbook_doc(self.ctx, self.f.stem, n).write_text(f"---\nchecked: {checked}\n---\n")

    def rows(self, today=D1):
        rows = pm.opportunities(self.ctx, today)
        self.parity(rows, today)
        return {r["id"]: r for r in rows}

    def parity(self, rows, today):
        node = shutil.which("node")
        if not node:
            return
        out = subprocess.run([node, str(ROOT / "tests" / "dataview_stub.js"), str(ROOT / "views" / "df-scores.js"),
                              str(self.vault), today, "Pairs", "Problems", "Opportunities"],
                             capture_output=True, text=True, check=True).stdout
        js = json.loads(out)
        self.assertEqual(js["opportunities"], [{k: r[k] for k in KEYS} for r in rows])
        tasks = pd.task_notes(self.vault)
        self.assertEqual(js["pairs"], {p["id"]: {k: v for k, v in pd.score(p, len(pd.linked(p["id"], tasks))).items()
                                                if k != "points"} for p in ps.all_pairs(self.ctx.pairs)})

    def test_linked_task_match_is_by_whole_note_name(self):
        self.task("t1", self.a.stem)
        self.task("t2", self.a.stem, ref="[[Pairs/{}|label]]")
        self.task("t3", self.a.stem + "-2")
        self.assertEqual(len(pd.linked(self.a.stem, pd.task_notes(self.vault))), 2)
        self.assertEqual(self.rows()[self.f.stem]["score"], 1)

    def test_score_parts_and_caps(self):
        for freq, pts in ((1, 0), (2, 1), (4, 1), (5, 2), (50, 2)):
            self.assertEqual(pd.score(ps.load(self.a), freq)["score"], pts)
        ps.add_entry(self.a, "explained", "a title with no link", D1)
        self.assertEqual(pd.score(ps.load(self.a), 0)["score"], 0)
        ps.add_entry(self.a, "shared", "problem piece · https://x.test/1", D1)
        ps.add_entry(self.a, "proven", "it worked for them https://x.test/2", D1)
        self.assertEqual(pd.score(ps.load(self.a), 0)["points"]["deliverables"], 3)
        ps.add_entry(self.a, "proven", "and them https://x.test/3", D1)
        self.assertEqual(pd.score(ps.load(self.a), 0)["points"]["deliverables"], 4)
        ps.add_views(self.a, 999, "2030-01-02")
        self.assertEqual(pd.score(ps.load(self.a), 0)["points"]["reach"], 1)
        ps.add_views(self.a, 1200, "2030-01-09")
        s = pd.score(ps.load(self.a), 5)
        self.assertEqual((s["reach"], s["score"]), (1200, 8))
        self.assertIn("views 999 @2030-01-02 · views 1200 @2030-01-09]", self.a.read_text())
        self.rows()

    def test_views_need_one_named_piece(self):
        for i in (1, 2):
            ps.add_entry(self.a, "shared", f"piece · https://x.test/{i}", D1)
        with self.assertRaises(ValueError):
            ps.add_views(self.a, 5, D1)
        ps.add_views(self.a, 5, D1, piece="x.test/2")
        self.assertEqual(pd.score(ps.load(self.a), 0)["reach"], 5)

    def test_focus_is_exclusive_and_gates_need_it(self):
        with self.assertRaises(ValueError):
            pm.decide_gate(self.ctx, self.f, 1, "park", "later", D1, recheck="2030-02-01")
        pm.set_focus(self.ctx, self.f, D1)
        pm.set_focus(self.ctx, self.g, "2030-01-02")
        self.assertEqual([p["id"] for p in pm.all_problems(self.ctx) if p["focus"]], [self.g.stem])
        self.assertNotIn("focus:", self.f.read_text().split("---")[1])
        self.rows()

    def test_stage_next_and_recheck_from_fixed_dates(self):
        self.assertEqual(self.rows()[self.f.stem]["next"], "choose as focus to start")
        pm.set_focus(self.ctx, self.f, D1)
        self.docs(["01-evaluation", "02-market"])
        r = self.rows("2030-01-14")[self.f.stem]
        self.assertEqual((r["docs"], r["next"], r["recheck_due"]), (2, "03-narrow-products", []))
        r = self.rows("2030-01-15")[self.f.stem]
        self.assertEqual((r["next"], r["recheck_due"]), ("Gate 1 decision (time box ended)", ["gate 2030-01-15"]))
        go = dict(kill_if="nobody uses it", recheck="2030-02-20")
        with self.assertRaises(ValueError):   # docs missing
            pm.decide_gate(self.ctx, self.f, 1, "go", "real", "2030-01-15", **go)
        self.docs(pm.G1_DOCS)
        with self.assertRaises(ValueError):   # no kill criterion
            pm.decide_gate(self.ctx, self.f, 1, "go", "real", "2030-01-15", recheck="2030-02-20")
        with self.assertRaises(ValueError):   # wrong gate
            pm.decide_gate(self.ctx, self.f, 2, "go", "real", "2030-01-15", **go)
        before = self.f.read_text()
        pm.decide_gate(self.ctx, self.f, 1, "go", "people pay", "2030-01-15", **go)
        line = "- [gate:: 2030-01-15：G1 go · people pay · kill if nobody uses it · recheck 2030-02-20]"
        added = set(self.f.read_text().split("\n")) - set(before.split("\n"))
        self.assertEqual(added, {line})
        r = self.rows("2030-01-16")[self.f.stem]
        self.assertEqual((r["stage"], r["next"]), ("G2 First user", "use it in 4 weeks (0 so far)"))
        for i, d in enumerate(("2030-01-16", "2030-01-21", "2030-01-28", "2030-02-04")):
            self.task(f"u{i}", self.a.stem, d)
        self.assertEqual(self.rows("2030-02-05")[self.f.stem]["next"], "share 1 piece about it")
        ps.add_entry(self.a, "shared", "piece · https://x.test/1", "2030-02-05")
        self.assertEqual(self.rows("2030-02-06")[self.f.stem]["next"], "Gate 2 decision")
        self.assertIn("views of 1 piece(s)", self.rows("2030-02-19")[self.f.stem]["recheck_due"])
        self.assertIn("02-market (checked 2030-01-01)", self.rows("2030-04-01")[self.f.stem]["recheck_due"])

    def test_handbook_docs_count_only_with_the_problem_number(self):
        self.docs(["01-evaluation"])
        d = self.ctx.opportunities / self.f.stem
        self.assertEqual([p.name for p in d.iterdir()], ["fp-0001-01-evaluation.md"])
        (d / "02-market.md").write_text("---\n---\n")
        self.assertEqual(self.rows()[self.f.stem]["docs"], 1)

    def test_problem_note_lists_its_docs_and_notes_linking_to_it(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("needs node")
        self.docs(["01-evaluation"])
        num = "-".join(self.f.stem.split("-")[:2])
        (self.vault / "Daily" / f"{num}-interviews.md").write_text("# anywhere in the vault\n")
        (self.vault / "Daily" / "trial.md").write_text(f"See [[{self.f.stem}|the problem]].\n")
        out = subprocess.run([node, str(ROOT / "tests" / "dataview_stub.js"), str(ROOT / "views" / "df-scores.js"),
                              str(self.vault), D1, "Pairs", "Problems", "Opportunities"],
                             capture_output=True, text=True, check=True).stdout
        docs = json.loads(out)["docs"]
        self.assertEqual(docs[self.f.stem], [[f"{num}-01-evaluation", "its own doc"], [f"{num}-interviews", "its own doc"],
                                             ["trial", "links here"]])
        self.assertEqual(docs[self.g.stem], [])
        self.assertIn(f"named `{num}-…`", self.f.read_text())

    def test_park_returns_on_recheck_and_kill_is_final(self):
        pm.set_focus(self.ctx, self.f, D1)
        pm.decide_gate(self.ctx, self.f, 1, "park", "no time", D1, recheck="2030-02-01")
        r = self.rows("2030-01-31")
        self.assertEqual((r[self.f.stem]["stage"], r[self.f.stem]["next"], r[self.f.stem]["rank"]),
                         ("Parked", "wait until 2030-02-01", 2))
        r = self.rows("2030-02-01")[self.f.stem]
        self.assertEqual((r["next"], r["recheck_due"]), ("look again: focus or kill", ["gate 2030-02-01"]))
        pm.set_focus(self.ctx, self.f, "2030-02-01")
        self.assertEqual(self.rows("2030-02-01")[self.f.stem]["stage"], "G1 Investigate")
        pm.decide_gate(self.ctx, self.f, 1, "kill", "nobody pays", "2030-02-02")
        self.assertEqual(self.rows("2030-02-03")[self.f.stem]["stage"], "Killed")
        with self.assertRaises(ValueError):
            pm.set_focus(self.ctx, self.f, "2030-02-03")

    def test_content_readiness_ignores_the_product_track(self):
        ps.add_entry(self.a, "tried", "did it → worked", D1)
        ps.solve(self.a, "the fix", D1)
        before = pd.ready(ps.load(self.a))
        pm.set_focus(self.ctx, self.f, D1)
        pm.decide_gate(self.ctx, self.f, 1, "kill", "nobody pays", D1)
        self.assertEqual((before, pd.ready(ps.load(self.a))), (["solution piece"], ["solution piece"]))


if __name__ == "__main__":
    unittest.main()
