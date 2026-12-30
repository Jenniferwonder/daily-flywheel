"""Tests for scripts/yesterday_work.py. Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import yesterday_work as yw  # noqa: E402

DAY = date(2030, 1, 2)

REQ = """---
DateStarted: 2030-01-01
task_title: Speed up the demo build
area: recurring-friction
claude_sessions:
  - id: abc
    title: demo
    date: 2030-01-02
---
# req-demo-build

## Approved Plan

#### First principles
1. **Goal:** stop waiting on slow builds before every demo.

### Goal
- **Request:** make the demo build take under a minute.
- **Outcome:** so that I can rehearse a demo without a coffee break.

## Actual result (2030-01-02)

- Build takes 40 s.

## Findings & rejected

- Caching node_modules was rejected: stale installs.

## Lessons learned

### Claude
- I ran the wrong test runner. Prevention → hooks/check.js
"""

TASK = """---
title: write-demo-post
DateModified: 2030-01-02
---
# write-demo-post

## Actions
- [x] outline the post ✅ 2030-01-02
- [x] old item ✅ 2029-12-30

## Outcomes
- Draft v1 saved.
"""

LINTER_ONLY = """---
title: untouched
DateModified: 2030-01-02
---
# untouched

## Actions
"""

IDX = """---
area: time-management
---
"""


class YesterdayWorkTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.notes, self.daily = root / "notes", root / "daily"
        (self.notes / "req").mkdir(parents=True)
        (self.daily / "Tasks" / "New").mkdir(parents=True)
        (self.daily / "Tasks" / "Req").mkdir(parents=True)
        (self.daily / "Tasks" / "Archive").mkdir(parents=True)
        (self.notes / "req" / "req-demo-build.md").write_text(REQ, encoding="utf-8")
        (self.notes / "req" / "req-eb-adhoc-2030-01.md").write_text(REQ, encoding="utf-8")
        (self.notes / "req" / "req-old.md").write_text(
            REQ.replace("2030-01-02", "2029-12-01").replace("2030-01-01", "2029-12-01"), encoding="utf-8")
        (self.daily / "Tasks" / "New" / "write-demo-post.md").write_text(TASK, encoding="utf-8")
        (self.daily / "Tasks" / "New" / "untouched.md").write_text(LINTER_ONLY, encoding="utf-8")
        (self.daily / "Tasks" / "Archive" / "archived.md").write_text(TASK, encoding="utf-8")
        (self.daily / "Tasks" / "Req" / "write-demo-post-idx.md").write_text(IDX, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self, day=DAY):
        return yw.collect(day, self.notes, self.daily, ["req"])

    def test_picks_session_dated_req_and_done_task(self):
        self.assertEqual([r["note"] for r in self.rows()], ["req-demo-build", "write-demo-post"])
        self.assertEqual([r["n"] for r in self.rows()], [1, 2])

    def test_req_row_fields(self):
        r = self.rows()[0]
        self.assertEqual(r["title"], "Speed up the demo build")
        self.assertEqual(r["area"], "recurring-friction")
        self.assertEqual(r["evidence"], [
            "Goal: stop waiting on slow builds before every demo.",
            "Outcome: so that I can rehearse a demo without a coffee break.",
            "Request: make the demo build take under a minute.",
        ])

    def test_agent_lessons_and_findings_left_out(self):
        text = " ".join(self.rows()[0]["evidence"])
        for detail in ("Caching", "test runner", "40 s"):
            self.assertNotIn(detail, text)

    def test_task_row_only_that_days_done_items_and_idx_area(self):
        r = self.rows()[1]
        self.assertEqual(r["area"], "time-management")
        done = [e for e in r["evidence"] if e.startswith("Done:")]
        self.assertEqual(len(done), 1)
        self.assertIn("outline the post", done[0])

    def test_link_note_is_task_itself_or_req_idx(self):
        req, task = self.rows()
        self.assertEqual(task["link"], "write-demo-post")
        self.assertTrue(task["link_note"].endswith("Tasks/New/write-demo-post.md"))
        self.assertEqual(req["link"], "")  # no req-demo-build-idx.md in the fixture
        (self.daily / "Tasks" / "Req" / "req-demo-build-idx.md").write_text(IDX, encoding="utf-8")
        req = self.rows()[0]
        self.assertEqual(req["link"], "req-demo-build-idx")
        self.assertEqual(req["area"], "recurring-friction")  # the note's own area wins over the idx area

    def test_date_started_counts(self):
        self.assertEqual([r["note"] for r in self.rows(date(2030, 1, 1))], ["req-demo-build"])

    def test_two_file_layout_reads_session_dates_from_the_index_note(self):
        (self.notes / "req" / "req-moved.md").write_text(
            "---\nDateStarted: 2029-12-01\n---\n# x\n\n### Context\n\nSome context.\n", encoding="utf-8")
        idx = self.daily / "Tasks" / "Req" / "req-moved-idx.md"
        layout = SimpleNamespace(two_file=True, notes_dir=self.notes / "req")
        got = lambda: [r["note"] for r in yw.collect(DAY, self.notes, self.daily, ["req"], layout)]
        for item in ('  - {id: "a", title: "x", date: "2030-01-02", cost: 1}', "  - id: a\n    date: 2030-01-02"):
            idx.write_text(f"---\nstatus: To Do\nclaude_sessions:\n{item}\n---\n", encoding="utf-8")
            self.assertIn("req-moved", got())
        idx.write_text('---\nclaude_sessions:\n  - {id: "a", date: "2029-12-30"}\n---\n', encoding="utf-8")
        self.assertNotIn("req-moved", got())
        # Single-note layout: an index note's sessions are not looked at.
        idx.write_text("---\nclaude_sessions:\n  - id: a\n    date: 2030-01-02\n---\n", encoding="utf-8")
        self.assertNotIn("req-moved", [r["note"] for r in self.rows()])

    def test_empty_day(self):
        self.assertEqual(self.rows(date(2031, 5, 5)), [])

    def test_date_modified_ignored_for_req_notes(self):
        p = self.notes / "req" / "req-mod.md"
        p.write_text("---\nDateModified: 2030-01-02\n---\n# x\n\n### Context\n\nSome context.\n", encoding="utf-8")
        self.assertNotIn("req-mod", [r["note"] for r in self.rows()])

    def test_clip(self):
        self.assertEqual(len(yw.clip("x" * 500)), yw.CAP)


if __name__ == "__main__":
    unittest.main()
