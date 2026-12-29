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

Folders scanned:
  - every folder in REVIEW_DRAFT_DIRS (comma-separated; relative to NOTES_VAULT, or absolute);
  - {{DAILY_VAULT}}/Tasks (recursive).

Evidence: the plan's Request (or first Context paragraph), `## Actions` items done that day
(`✅ <date>`), `## Outcomes`, the `## Actual result` heading + bullets, the last
`## Findings & rejected` bullets and `### Claude` lessons; each clipped to 300 chars.

Prints a JSON list, one row per note:
  {"n", "note", "path", "title", "area", "evidence": [str, ...]}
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


def worked_on(fm, day, task_note):
    d = day.isoformat()
    if scalar(fm, "DateStarted") == d:
        return True
    if task_note and scalar(fm, "DateModified") == d:
        return True
    m = re.search(r"^claude_sessions:[ \t]*\n((?:[ \t]+.*\n?)*)", fm + "\n", re.M)
    return bool(m and re.search(rf"^\s+-?\s*date:\s*['\"]?{d}\b", m.group(1), re.M))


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


def evidence(body, day):
    out = []
    _, text = section(body, r"Actions\b")
    out += ["Done: " + b for b in bullets(text, 50) if f"✅ {day.isoformat()}" in b][:3]
    _, text = section(body, r"Outcomes\b")
    out += ["Outcome: " + b for b in bullets(text, 2)]
    m = re.search(r"^\s*-?\s*\**Request:?\**:?\s*(.+)$", body, re.M)
    if m:
        out.append("Request: " + clip(m.group(1)))
    else:
        _, ctx = section(body, r"(Context|Goal)\b")
        para = next((p for p in ctx.split("\n\n") if p.strip() and not p.strip().startswith("#")), "")
        if para:
            out.append("Context: " + clip(para))
    head, text = section(body, r"Actual result")
    if head:
        out.append(head + ": " + " / ".join(bullets(text, 3)))
    _, text = section(body, r"Findings & rejected")
    out += ["Finding: " + b for b in bullets(text, 2)]
    _, text = section(body, r"Claude\b")
    out += ["Lesson: " + b for b in bullets(text, 2)]
    return [e for e in out if e.split(": ", 1)[-1]]


def title_of(fm, body, stem):
    for key in ("task_title", "ticket_title", "title"):
        v = scalar(fm, key)
        if v and v != stem:
            return v
    m = re.search(r"^#[ \t]+(.+)$", body, re.M)
    return m.group(1).strip() if m else stem


def idx_area(tasks_dir, stem):
    for p in tasks_dir.rglob(f"{stem}-idx.md"):
        try:
            return scalar(split_note(p.read_text(encoding="utf-8"))[0], "area")
        except OSError:
            return None
    return None


def collect(day, notes_vault, daily_vault, dirs):
    tasks_dir = daily_vault / "Tasks"
    sources = [(Path(d) if Path(d).is_absolute() else notes_vault / d, False) for d in dirs]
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
            if not fm or not worked_on(fm, day, task_note):
                continue
            ev = evidence(body, day)
            if not ev:  # nothing to draft from, e.g. a linter-only DateModified bump
                continue
            seen.add(p.resolve())
            area = scalar(fm, "area") or idx_area(tasks_dir, stem) or scalar(fm, "epic_title") or ""
            rows.append({"note": stem, "path": str(p), "title": title_of(fm, body, stem),
                         "area": area, "evidence": ev})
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
    print(json.dumps(collect(day, notes_vault, daily_vault, dirs), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
