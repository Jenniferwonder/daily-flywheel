"""Every pair.* / review.* / harvest.* string a mode file names exists in references/i18n.md, in zh and en.
Run with `python3 -I -m unittest discover -s tests` from the skill directory."""
import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REFS = SKILL_DIR / "references"
KEY = re.compile(r"`((?:pair|review|harvest)\.[a-z_]+)`")
NOT_KEYS = {"review.md", "harvest.md"}


def defined_keys():
    text = (REFS / "i18n.md").read_text(encoding="utf-8")
    parts = re.split(r"^### ([a-z]+\.[a-z_]+)[ \t]*$", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


class I18nKeysTest(unittest.TestCase):
    def test_named_strings_exist(self):
        keys = defined_keys()
        for path in [SKILL_DIR / "SKILL.md", *sorted(REFS.glob("*.md"))]:
            for name in set(KEY.findall(path.read_text(encoding="utf-8"))) - NOT_KEYS:
                with self.subTest(file=path.name, key=name):
                    self.assertIn(name, keys)

    def test_both_languages(self):
        for name, body in defined_keys().items():
            if name.split(".")[0] not in ("pair", "review", "harvest"):
                continue
            with self.subTest(key=name):
                self.assertRegex(body, r"(?m)^- zh:")
                self.assertRegex(body, r"(?m)^- en:")

    def test_scorecard_brief_and_track_strings_match(self):
        keys = defined_keys()
        for name in ("comment.scorecard", "brief.labels", "plan.candidate_headers", "plan.gate_decision",
                     "plan.q_views", "plan.no_focus", "ship.gate_proof"):
            zh, en = re.split(r"(?m)^- en:", keys[name].split("- zh:", 1)[1])
            sep = "/" if name == "brief.labels" else "|"
            with self.subTest(key=name):
                self.assertEqual(zh.count(sep), en.count(sep))
        rows = lambda text: len(re.findall(r"(?m)^\s*\| (?!-)", text))
        craft = (REFS / "article-craft.md").read_text(encoding="utf-8").split("## Comment")[1]
        self.assertEqual(rows(keys["comment.scorecard"]), 2 * rows(craft))

    def test_both_modes_use_the_shared_block(self):
        keys = defined_keys()
        for name in ("review.q_block", "harvest.q_block"):
            self.assertEqual(keys[name].count("{pair_block}"), 2, name)


if __name__ == "__main__":
    unittest.main()
