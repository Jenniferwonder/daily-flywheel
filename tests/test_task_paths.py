"""Tests for scripts/task_paths.py and the two-file layout in check_pair / done_targets /
yesterday_work. Fixtures are invented; run with `python3 -I -m unittest discover -s tests`."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_pair as cp  # noqa: E402
import done_targets as dt  # noqa: E402
import task_paths as tp  # noqa: E402
import yesterday_work as yw  # noqa: E402

PS = '"[[Daily/2030-01-02#^ps-tooling-20300102|2030-01-02]]"'
SIX = ("- Reader: a dev\n- Symptom: 9 min builds\n- Cost: lost focus\n- Why: no cache\n"
       "- Solution: cached, now 2 min\n- Reader gain: one cache step\n")
INDEX = f"""---
title: "post-demo-idx"
status: "In Progress"
source_title: "Demo post"
area: "tooling"
ps: {PS}
---
# post-demo-idx

## Actions

- [ ] write the outline
- [x] pick the topic ✅ 2030-01-02

## Progress
"""
CONTENT = f"""---
DateStarted: 2030-01-01
---
# post-demo

## Ref

## Problem & goal

### Goal

Cut the demo build so that readers can copy one step.

{SIX}
### Facts
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.daily, self.notes = root / "daily", root / "notes"
        self.w(self.daily / "Daily" / "2030-01-02.md",
               "# day\n- [problem:: slow builds] [solution:: cache deps] [area:: tooling] ^ps-tooling-20300102\n")
        self.idx = self.w(self.daily / "Tasks" / "Idx" / "post-demo-idx.md", INDEX)
        self.content = self.w(self.notes / "work" / "post-demo.md", CONTENT)
        self.old = self.w(self.daily / "Tasks" / "New" / "Backlog" / "old.md",
                          f"---\ntitle: old\nstatus: To Do\nps: {PS}\n---\n# old\n\n## Problem\n\n{SIX}\n## Actions\n- [ ] x\n")
        self.cfg_text = f"DAILY_VAULT: {self.daily}\nNOTES_VAULT: {self.notes}\n"
        self.single = tp.Layout(self.cfg_text)
        self.two = tp.Layout(self.cfg_text + "TASK_INDEX_DIR: Tasks/Idx\nTASK_NOTES_DIR: work  # content\nTASK_NOTE_PREFIX: post-\nTASK_NOTE_TEMPLATE: tpl/note.md\n")

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def w(p, text):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p


class ResolveTest(Base):
    def test_single_is_the_default_and_needs_both_keys(self):
        self.assertFalse(self.single.two_file)
        self.assertFalse(tp.Layout(self.cfg_text + "TASK_INDEX_DIR: Tasks/Idx\nTASK_NOTES_DIR:\n").two_file)
        r = self.single.resolve("old")
        self.assertEqual((r["layout"], r["tracking"], r["content"]), ("single", self.old, self.old))
        self.assertEqual(self.single.resolve("new-one")["tracking"].name, "new-one.md")

    def test_any_file_of_a_two_file_task_resolves_to_the_same_paths(self):
        for ref in ("demo", "post-demo", "post-demo-idx", "[[post-demo-idx|demo]]", self.idx, self.content):
            r = self.two.resolve(ref)
            self.assertEqual((r["layout"], r["name"], r["tracking"], r["content"]),
                             ("two-file", "post-demo", self.idx, self.content), ref)

    def test_new_task_gets_the_prefix_once(self):
        for ref in ("fresh", "post-fresh"):
            self.assertEqual(self.two.resolve(ref)["content"], self.notes / "work" / "post-fresh.md")

    def test_old_single_file_task_still_resolves_beside_two_file_ones(self):
        for ref in ("old", self.old):
            self.assertEqual(self.two.resolve(ref)["layout"], "single")

    def test_index_note_of_another_folder_follows_source_path(self):
        self.w(self.daily / "Tasks" / "Idx" / "req-x-idx.md", "---\nsource_path: \"other/req-x.md\"\n---\n")
        self.assertEqual(self.two.resolve("req-x")["content"], self.notes / "other" / "req-x.md")

    def test_template_only_in_two_file(self):
        self.assertEqual(self.two.template, self.notes / "tpl" / "note.md")
        self.assertIsNone(self.single.template)


class CheckPairTest(Base):
    def test_both_layouts_pass_public(self):
        self.assertTrue(cp.check(self.old, self.daily, True, self.single)["ok"])
        for f in (self.idx, self.content):
            self.assertTrue(cp.check(f, self.daily, True, self.two)["ok"], f)

    def test_pair_comes_from_tracking_and_fields_from_content(self):
        self.w(self.content, CONTENT.replace("- Cost: lost focus\n", "").replace("---\nDate", f"---\nps: {PS}\nDate"))
        self.assertEqual(cp.check(self.idx, self.daily, True, self.two)["status"], "problem-fields")
        self.w(self.idx, INDEX.replace(PS, ""))
        self.assertEqual(cp.check(self.content, self.daily, False, self.two)["status"], "none")


    def test_an_edited_copy_of_the_index_note_is_checked_not_the_saved_one(self):
        self.w(self.idx, INDEX.replace(PS, ""))
        copy = self.w(Path(self.tmp.name) / "edit" / self.idx.name, INDEX)
        self.assertTrue(cp.check(copy, self.daily, True, self.two)["ok"])


class DoneTargetsTest(Base):
    def test_frozen_draft_headings_do_not_leak_into_actions(self):
        self.w(self.idx, INDEX + "\n## Outcomes\n\n# Demo\n\n## Actions\n\n- [ ] a box quoted in the article\n")
        t = dt.collect(self.daily, "2030-01-03", layout=self.two)["tasks"][0]
        self.assertEqual(t["open_actions"], ["write the outline"])

    def test_index_notes_listed_only_in_two_file(self):
        names = lambda lay: [t["title"] for t in dt.collect(self.daily, "2030-01-03", layout=lay)["tasks"]]
        self.assertEqual(names(self.single), ["old"])
        self.assertEqual(names(self.two), ["Demo post", "old"])
        t = dt.collect(self.daily, "2030-01-03", layout=self.two)["tasks"][0]
        self.assertEqual((t["path"], t["status"], t["open_actions"]), ("Tasks/Idx/post-demo-idx", "In Progress", ["write the outline"]))

    def test_done_index_note_left_out(self):
        self.w(self.idx, INDEX.replace("In Progress", "Done"))
        self.assertEqual([t["title"] for t in dt.collect(self.daily, "2030-01-03", layout=self.two)["tasks"]], ["old"])


class YesterdayWorkTest(Base):
    def rows(self, layout, day=date(2030, 1, 2)):
        return yw.collect(day, self.notes, self.daily, ["work"], layout)

    def test_ticked_item_counts_and_status_comes_from_the_index_note(self):
        self.assertEqual(self.rows(self.single), [])
        r, = self.rows(self.two)
        self.assertEqual((r["note"], r["status"], r["link"], r["area"]), ("post-demo", "In Progress", "post-demo-idx", "tooling"))
        self.assertIn("Done: [x] pick the topic ✅ 2030-01-02", r["evidence"])
        self.assertTrue(r["evidence"][0].startswith("Context: Cut the demo build"))

    def test_progress_line_counts(self):
        self.w(self.idx, INDEX + "\n- 2030-01-05: 1.5 h, outline done\n")
        self.assertEqual([r["note"] for r in self.rows(self.two, date(2030, 1, 5))], ["post-demo"])


class CliTest(Base):
    def test_cli(self):
        cfg = self.w(Path(self.tmp.name) / "c.md", self.cfg_text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(tp.main(["old", "--config", str(cfg)]), 0)
        r = json.loads(out.getvalue())
        self.assertEqual((r["layout"], r["exists"]["content"]), ("single", True))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(tp.main(["--config", "/nope.md"]), 2)


if __name__ == "__main__":
    unittest.main()
