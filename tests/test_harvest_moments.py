"""Tests for scripts/harvest_moments.py. Fixtures are invented; run with
`python3 -I -m unittest discover -s tests` from the skill directory."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import harvest_moments as hm  # noqa: E402

TS = "2030-01-02T10:00:00.000Z"


def user(uuid, content, **extra):
    rec = {"type": "user", "uuid": uuid, "timestamp": TS, "cwd": "/tmp/demo-project", "entrypoint": "cli",
           "message": {"role": "user", "content": content}}
    rec.update(extra)
    return rec


FIXTURE = [
    {"type": "custom-title", "customTitle": "demo_session"},
    user("u-correction", "no, don't add a new config file, reuse the existing one instead"),
    user("u-question", "why does the cache miss on every second request?"),
    user("u-answer", [{"type": "tool_result", "tool_use_id": "t1",
                       "content": 'Your questions have been answered: "Which store?"="Postgres"'}]),
    user("u-meta", "no, this is a meta line that should be ignored instead", isMeta=True),
    user("u-wrapper", "<command-name>/clear</command-name> instead of anything"),
    user("u-tool", [{"type": "tool_result", "tool_use_id": "t2", "content": "file contents, wrong value"}]),
    user("u-plain", "please update the readme with the install steps"),
    user("u-side", "no, a subagent prompt written by the model instead", isSidechain=True),
    user("u-sdk", "no, a scripted prompt instead", entrypoint="sdk-cli"),
]


class HarvestMomentsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        proj = root / "projects" / "-tmp-demo-project"
        proj.mkdir(parents=True)
        f = proj / "s1.jsonl"
        f.write_text("\n".join(json.dumps(r) for r in FIXTURE) + "\nnot json\n", encoding="utf-8")
        t = datetime(2030, 1, 3, tzinfo=timezone.utc).timestamp()  # fixture dates are in 2030
        os.utime(f, (t, t))
        self.dir = str(root / "projects")
        self.state = str(root / "state.json")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            hm.main(["--dir", self.dir, "--state", self.state, "--since", "2030-01-01", *args])
        return buf.getvalue()

    def test_keeps_only_correction_decision_question(self):
        rows = [json.loads(line) for line in self.run_cli("--max", "10").splitlines()]
        self.assertEqual([r["uuid"] for r in rows], ["u-correction", "u-answer", "u-question"])
        self.assertEqual([r["kind"] for r in rows], ["correction", "decision", "question"])
        self.assertTrue(all(r["session_title"] == "demo_session" for r in rows))
        self.assertTrue(rows[1]["quote"].startswith('"Which store?"'))

    def test_count_and_mark_seen(self):
        self.assertEqual(self.run_cli("--count").strip(), "3")
        hm.main(["--state", self.state, "--mark-seen", "u-correction"])
        self.assertEqual(self.run_cli("--count").strip(), "2")
        self.assertNotIn("u-correction", self.run_cli())

    def test_mark_session_hides_only_that_session(self):
        other = Path(self.dir) / "-tmp-demo-project" / "s2.jsonl"
        other.write_text(json.dumps(user("u-other", "no, use the other layout for this page instead")) + "\n", encoding="utf-8")
        t = datetime(2030, 1, 3, tzinfo=timezone.utc).timestamp()
        os.utime(other, (t, t))
        Path(self.state).write_text(json.dumps({"last_run": "2030-01-01T00:00:00+00:00", "seen": ["u-old"]}), encoding="utf-8")
        self.assertEqual(self.run_cli("--count").strip(), "4")
        self.assertEqual(hm.main(["--dir", self.dir, "--state", self.state, "--mark-session", "s1"]), 0)
        self.assertEqual([json.loads(line)["uuid"] for line in self.run_cli().splitlines()], ["u-other"])
        state = json.loads(Path(self.state).read_text(encoding="utf-8"))
        self.assertEqual(state["last_run"], "2030-01-01T00:00:00+00:00")
        self.assertIn("u-old", state["seen"])

    def test_mark_session_unknown_or_unsafe_id_changes_nothing(self):
        for sid in ("no-such-session", "", "*", "../s1"):
            self.assertEqual(hm.main(["--dir", self.dir, "--state", self.state, "--mark-session", sid]), 0)
        self.assertFalse(Path(self.state).exists())

    def test_since_filters_old_turns(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            hm.main(["--dir", self.dir, "--state", self.state, "--since", "2030-02-01", "--count"])
        self.assertEqual(buf.getvalue().strip(), "0")

    def test_quote_truncated(self):
        self.assertLessEqual(len(hm.clean_quote("x" * 500, False)), hm.QUOTE_MAX)


if __name__ == "__main__":
    unittest.main()
