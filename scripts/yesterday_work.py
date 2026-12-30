#!/usr/bin/env python3
"""List the notes worked on a given day, with short evidence, for df review drafts.

Usage:
  python3 -I scripts/yesterday_work.py [--config local.config.md] [--date YYYY-MM-DD]

A note counts as worked on that day when its frontmatter has:
  - `DateStarted: <date>`, or
  - a `claude_sessions` item with `date: <date>`, or
  - (task notes under {{DAILY_VAULT}}/Tasks only) `DateModified: <date>`.
Skipped: index notes (`*-idx.md`), monthly ad-hoc notes (`*-adhoc-*`), anything under an
`Archive` folder, and notes with no evidence to draft from (e.g. a linter-only DateModified bump).

In the two-file layout (task_paths.py) a content note's index note also counts: a `claude_sessions`
item with that date, an item ticked that day (`✅ <date>`) or a `## Progress` line starting with that
date. Its ticked items are added to the
evidence and its `status` is used.

Folders scanned:
  - every folder in REVIEW_DRAFT_DIRS (comma-separated; relative to NOTES_VAULT, or absolute);
  - TASK_NOTES_DIR, in the two-file layout;
  - {{DAILY_VAULT}}/Tasks (recursive).

Evidence is the *why* of the work, in the owner's terms: the `**Goal:**`, `**Outcome:**` and
`**Request:**` lines (else the first Context / Goal / Purpose paragraph), plus a task note's
`## Actions` items done that day (`✅ <date>`) and `## Outcomes`; each clipped to 300 chars.
Findings, Actual result details and the agent's own lessons are left out on purpose.

Prints a JSON list, one row per note:
  {"n", "note", "path", "title", "link_note", "link", "area", "status", "evidence": [str, ...]}
`link_note` is the Daily-vault note that gets the pair's `ps:` link (a task note itself, or a req
note's `<stem>-idx.md` under Tasks; "" when none exists), and `link` its wikilink name.
`area` is the note's `area`, else the area of its `<stem>-idx.md` under Tasks, else its
`epic_title`, else "". The agent drafts one pair per row from `evidence` only.
No date -> yesterday. Read-only. Exit code 0, or 2 if the config file is unreadable.
"""
import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_paths  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
CAP = 300


def scalar(text, key):
    m = re.search(rf"^{re.escape(key)}:[ \t]*(.*)$", text, re.M)
    if not m:
        return None
    val = re.split(r"\s+#", m.group(1), maxsplit=1)[0].strip().strip('"').strip("'")
    return val or None


def split_note(text):
    """Return (frontmatter, body). No frontmatter -> ("", text)."""
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def session_on(fm, day):
    """True when a `claude_sessions` item has this date (block or one-line `{...}` items)."""
    m = re.search(r"^claude_sessions:[ \t]*\n((?:[ \t]+.*\n?)*)", fm + "\n", re.M)
    return bool(m and re.search(rf"(?:^\s+(?:-\s+)?|[{{,]\s*)date:\s*['\"]?{day.isoformat()}\b", m.group(1), re.M))


def worked_on(fm, day, task_note):
    d = day.isoformat()
    if scalar(fm, "DateStarted") == d:
        return True
    if task_note and scalar(fm, "DateModified") == d:
        return True
    return session_on(fm, day)


def clip(s):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= CAP else s[: CAP - 1] + "…"


def section(body, heading_re):
    """Text under the first heading matching heading_re, up to the next heading of the same or higher level."""
    m = re.search(rf"^(#+)[ \t]+{heading_re}.*$", body, re.M)
    if not m:
        return None, ""
    level = len(m.group(1))
    rest = body[m.end():]
    nxt = re.search(rf"^#{{1,{level}}}[ \t]", rest, re.M)
    return m.group(0).lstrip("#").strip(), rest[: nxt.start()] if nxt else rest


def bullets(text, limit):
    items = [l.strip()[2:] for l in text.split("\n") if re.match(r"^\s*[-*] ", l)]
    return [clip(i) for i in items if i and not i.startswith(">")][-limit:]


def field_line(body, name):
    """Value of a `**<name>:**` line (bold, list item or numbered item), or None."""
    m = re.search(rf"^\s*(?:[-*]|\d+\.)?\s*\*\*{name}:?\*\*:?\s*(.+)$", body, re.M)
    return clip(m.group(1)) if m else None


def evidence(body, day):
    """Why the work was done, in the note owner's terms: goal, outcome, request, purpose.

    Deliberately leaves out Findings, Actual result details and the agent's lessons: those are
    implementation detail, and drafts built from them read as the agent's notes, not the human's
    problem.
    """
    out = []
    for name in ("Goal", "Outcome", "Request"):
        v = field_line(body, name)
        if v:
            out.append(f"{name}: {v}")
    if not out:
        _, ctx = section(body, r"(Context|Goal|Purpose)\b")
        para = next((p for p in ctx.split("\n\n") if p.strip() and not p.strip().startswith("#")), "")
        if para:
            out.append("Context: " + clip(para))
    out += done_items(body, day)
    _, text = section(body, r"Outcomes\b")
    out += ["Outcome: " + b for b in bullets(text, 2)]
    return [e for e in out if e.split(": ", 1)[-1]]


def title_of(fm, body, stem):
    for key in ("task_title", "ticket_title", "title"):
        v = scalar(fm, key)
        if v and v != stem:
            return v
    m = re.search(r"^#[ \t]+(.+)$", body, re.M)
    return m.group(1).strip() if m else stem


def idx_note(tasks_dir, stem):
    return next(iter(sorted(tasks_dir.rglob(f"{stem}-idx.md"))), None)


def done_items(body, day):
    _, text = section(body, r"Actions\b")
    return ["Done: " + b for b in bullets(text, 50) if f"✅ {day.isoformat()}" in b][:3]


def progressed(body, day):
    _, text = section(body, r"Progress\b")
    return bool(re.search(rf"^\s*[-*]\s+\**{day.isoformat()}\b", text, re.M))


def idx_area(idx):
    if not idx:
        return None
    try:
        return scalar(split_note(idx.read_text(encoding="utf-8"))[0], "area")
    except OSError:
        return None


def collect(day, notes_vault, daily_vault, dirs, layout=None):
    two = bool(layout and layout.two_file)
    tasks_dir = daily_vault / "Tasks"
    sources = [(Path(d) if Path(d).is_absolute() else notes_vault / d, False) for d in dirs]
    if two:
        sources.append((layout.notes_dir, False))
    sources.append((tasks_dir, True))
    rows, seen = [], set()
    for folder, task_note in sources:
        if not folder.is_dir():
            continue
        for p in sorted(folder.rglob("*.md")):
            stem = p.stem
            if (stem.endswith("-idx") or "-adhoc-" in stem or "Archive" in p.parts
                    or p.resolve() in seen):
                continue
            try:
                fm, body = split_note(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError):
                continue
            idx = idx_note(tasks_dir, stem) if two and not task_note else None
            ifm, ibody = split_note(idx.read_text(encoding="utf-8")) if idx else ("", "")
            ticked = done_items(ibody, day)
            if not fm or not (worked_on(fm, day, task_note) or session_on(ifm, day) or ticked
                              or progressed(ibody, day)):
                continue
            ev = evidence(body, day) + ticked
            if not ev:  # nothing to draft from, e.g. a linter-only DateModified bump
                continue
            seen.add(p.resolve())
            idx = idx or idx_note(tasks_dir, stem)
            area = scalar(fm, "area") or idx_area(idx) or scalar(fm, "epic_title") or ""
            # The Daily-vault note whose `ps:` links the pair: the task note itself, or a req
            # note's index note. "" when a req note has no index note yet.
            link_note = p if task_note else idx
            rows.append({"note": stem, "path": str(p), "title": title_of(fm, body, stem),
                         "link_note": str(link_note) if link_note else "",
                         "link": link_note.stem if link_note else "",
                         "area": area, "status": scalar(ifm, "status") or scalar(fm, "status") or scalar(fm, "ticket_status") or "",
                         "evidence": ev})
    for i, r in enumerate(rows, 1):
        r["n"] = i
    return [{"n": r["n"], **{k: v for k, v in r.items() if k != "n"}} for r in rows]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default=str(SKILL_DIR / "local.config.md"))
    ap.add_argument("--date", help="YYYY-MM-DD (default: yesterday)")
    a = ap.parse_args(argv)
    try:
        cfg = Path(a.config).read_text(encoding="utf-8")
    except OSError as e:
        print(f"cannot read config: {e}", file=sys.stderr)
        return 2
    day = date.fromisoformat(a.date) if a.date else date.today() - timedelta(days=1)
    notes_vault = Path(scalar(cfg, "NOTES_VAULT") or ".").expanduser()
    daily_vault = Path(scalar(cfg, "DAILY_VAULT") or ".").expanduser()
    dirs = [d.strip() for d in (scalar(cfg, "REVIEW_DRAFT_DIRS") or "").split(",") if d.strip()]
    layout = task_paths.Layout(cfg.replace("\r\n", "\n"))
    print(json.dumps(collect(day, notes_vault, daily_vault, dirs, layout), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
