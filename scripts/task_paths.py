#!/usr/bin/env python3
"""Resolve where a task's parts live: one file (default) or two (tracking note + content note).

Usage:
  python3 -I scripts/task_paths.py [<task>] [--config local.config.md]

<task> is a task name, a wikilink, or a path to any of its files. With no <task>, only the layout is
printed. Prints one JSON object:
  {"layout": "single" | "two-file", "name", "tracking", "content", "template", "exists": {...}}

Layout (references/conventions.md **Task layout**):
  single    TASK_NOTES_DIR or TASK_INDEX_DIR is empty. One file in {{DAILY_VAULT}}/Tasks/New holds
            everything: tracking == content.
  two-file  Both are set. tracking = <TASK_INDEX_DIR>/<name>-idx.md, content = <TASK_NOTES_DIR>/<name>.md.
            <name> starts with TASK_NOTE_PREFIX (may be empty). The frozen v1 draft is the tracking
            note's last section, `## Outcomes`.
A task file that still exists under Tasks/New resolves as single in either layout, so both can be used
side by side. An index note whose content note lives in another folder is followed through its
`source_path` (relative to NOTES_VAULT). Read-only. Exit 0, or 2 when the config is unreadable.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
IDX = "-idx"
SINGLE_DIR = Path("Tasks") / "New"


def scalar(text, key):
    m = re.search(rf"^{re.escape(key)}:[ \t]*(.*)$", text, re.M)
    if not m:
        return None
    val = re.split(r"\s+#", m.group(1), maxsplit=1)[0].strip().strip('"').strip("'")
    return val or None


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---(?:\n|$)", text.replace("\r\n", "\n"), re.S)
    return m.group(1) if m else ""


class Layout:
    """The task layout described by a config text."""

    def __init__(self, cfg_text, daily_vault=None):
        def path(key):
            v = scalar(cfg_text, key)
            return Path(v).expanduser() if v else None

        self.daily = Path(daily_vault) if daily_vault else path("DAILY_VAULT")
        self.notes = path("NOTES_VAULT")
        index, content = path("TASK_INDEX_DIR"), path("TASK_NOTES_DIR")
        self.two_file = bool(index and content and self.daily)
        self.index_dir = self.daily / index if self.two_file else None
        self.notes_dir = (self.notes or Path(".")) / content if self.two_file else None
        self.prefix = (scalar(cfg_text, "TASK_NOTE_PREFIX") or "") if self.two_file else ""
        template = path("TASK_NOTE_TEMPLATE") if self.two_file else None
        self.template = (self.notes or Path(".")) / template if template else None

    def _single(self, stem):
        root = self.daily / SINGLE_DIR if self.daily else None
        hits = sorted(root.rglob(f"{stem}.md")) if root and root.is_dir() else []
        return hits[0] if hits else None

    def index_notes(self):
        return sorted(self.index_dir.glob(f"*{IDX}.md")) if self.two_file and self.index_dir.is_dir() else []

    def _content_for(self, name, tracking):
        own = self.notes_dir / f"{name}.md"
        if own.is_file() or not tracking.is_file():
            return own
        src = scalar(frontmatter(tracking.read_text(encoding="utf-8")), "source_path")
        return self.notes / src if src and self.notes else own

    def resolve(self, ref):
        s = re.sub(r"^\[\[(.*?)\]\]$", r"\1", str(ref).strip()).split("|", 1)[0].split("#", 1)[0].strip()
        given = Path(s).expanduser()
        stem = given.name[:-3] if given.name.endswith(".md") else given.name
        one = given if given.is_file() else None
        if self.two_file:
            base = stem[:-len(IDX)] if stem.endswith(IDX) else stem
            known = [n for n in (base, self.prefix + base)
                     if (self.index_dir / f"{n}{IDX}.md").is_file() or (self.notes_dir / f"{n}.md").is_file()]
            single = None if stem.endswith(IDX) else self._single(stem)
            outside = one and not stem.endswith(IDX) and one.resolve().parent != self.notes_dir.resolve()
            if known and not single:
                return self._two(known[0])
            if not single and not outside:
                return self._two(base if base.startswith(self.prefix) else self.prefix + base)
            one = single or one
        one = one or self._single(stem) or (self.daily or Path(".")) / SINGLE_DIR / "Backlog" / f"{stem}.md"
        return {"layout": "single", "name": stem, "tracking": one, "content": one}

    def _two(self, name):
        tracking = self.index_dir / f"{name}{IDX}.md"
        return {"layout": "two-file", "name": name, "tracking": tracking,
                "content": self._content_for(name, tracking)}


def load(config=SKILL_DIR / "local.config.md", daily_vault=None):
    """Layout from a config file; an unreadable one gives the single-file default."""
    try:
        text = Path(config).read_text(encoding="utf-8").replace("\r\n", "\n")
    except OSError:
        text = ""
    return Layout(text, daily_vault)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("task", nargs="?")
    ap.add_argument("--config", default=str(SKILL_DIR / "local.config.md"))
    a = ap.parse_args(argv)
    if not Path(a.config).is_file():
        print(f"cannot read config: {a.config}", file=sys.stderr)
        return 2
    lay = load(a.config)
    out = {"layout": "two-file" if lay.two_file else "single"}
    if a.task:
        r = lay.resolve(a.task)
        out = {k: (str(v) if v else "") for k, v in r.items()}
        out["exists"] = {k: bool(r[k] and Path(r[k]).is_file()) for k in ("tracking", "content")}
    out["template"] = str(lay.template) if lay.template else ""
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
