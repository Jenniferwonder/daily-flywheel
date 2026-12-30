#!/usr/bin/env python3
"""List what `df done` can link a finished piece of work to: open task notes, pairs and areas.

Usage:
  python3 -I scripts/done_targets.py [--daily-vault DIR] [--today YYYY-MM-DD]
                                     [--tasks-dir Tasks/New] [--areas-file PATH]

Read-only. Prints one JSON object:
  today:  {"date", "note"}  vault-relative path of today's daily note (without .md), or null
  tasks:  open task notes (status not Done) under <tasks-dir>/Backlog and <tasks-dir>/Todo:
          {"path", "title", "status", "tags", "ps", "area", "open_actions", "linked_today"}
          In the two-file layout (task_paths.py), also every open index note in TASK_INDEX_DIR;
          `path` is then the tracking note, which holds status, ps, area and actions.
  pairs:  every problem + solution pair that has a block ID:
          {"ref", "date", "block", "area", "problem", "has_solution", "share"}
          `ref` is the value to put in a task's `ps:` ("[[<path>#^<block>|<date>]]")
  areas:  the area registry in number order, retired ones left out:
          {"n", "area", "pairs"}

Ranking by meaning is the agent's job (references/done.md); this script only lists, in a
fixed order: tasks linked from today's note first, then In Progress, then the rest by name;
pairs newest first.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_store  # noqa: E402
import task_paths  # noqa: E402
from check_pair import fm_values, frontmatter, read_config_key  # noqa: E402

DONE_STATUS = "Done"
DOING_STATUS = "In Progress"
# Values written before the plain-text statuses. Still read, never written.
LEGACY_STATUS = {"🟢Done": DONE_STATUS, "🟡Doing": DOING_STATUS, "⚪Todo": "To Do"}
TASK_SUBDIRS = ("Backlog", "Todo")
DATE_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}$")
BLOCK = re.compile(r"\s\^(ps-[A-Za-z0-9-]+)\s*$")
FIELD = re.compile(r"\[([A-Za-z_]+)::\s*(.*?)\](?=\s*(?:\[|#|\^|$))")


def read(p):
    return Path(p).read_text(encoding="utf-8").replace("\r\n", "\n")


def rel(vault, p):
    return Path(p).relative_to(vault).with_suffix("").as_posix()


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def daily_notes(vault):
    root = Path(vault) / "Daily"
    if not root.is_dir():
        return []
    return [p for p in root.rglob("*.md") if DATE_NAME.match(p.stem) and ".obsidian" not in p.parts]


def find_today(vault, date):
    hits = [p for p in daily_notes(vault) if p.stem == date]
    if not hits:
        return None
    hits.sort(key=lambda p: (-len(read(p)), str(p)))  # several layouts: the one with content wins
    return hits[0]


def linked_task_names(note_text):
    names = set()
    for line in note_text.split("\n"):
        m = re.match(r"^\s*-\s*task::\s*(.*)$", line)
        if not m:
            continue
        val = m.group(1)
        for target in re.findall(r"\]\(([^)]+)\)", val) + re.findall(r"\[\[([^\]|#]+)", val):
            names.add(Path(target.strip()).stem)
    return names


def tasks(vault, tasks_dir, today_links, index_notes=()):
    out = []
    folders = [Path(vault) / tasks_dir / sub for sub in TASK_SUBDIRS]
    for files in [sorted(d.glob("*.md")) for d in folders if d.is_dir()] + [index_notes]:
        for p in files:
            text = read(p)
            fm = frontmatter(text)
            status = (fm_values(fm, "status") or [""])[0]
            status = LEGACY_STATUS.get(status, status)
            if status == DONE_STATUS or fm_values(fm, "source_missing"):
                continue
            actions = section(text, "Actions")
            out.append({
                "path": rel(vault, p),
                "title": (fm_values(fm, "source_title") or fm_values(fm, "title") or [p.stem])[0],
                "status": status,
                "tags": fm_values(fm, "tags"),
                "ps": fm_values(fm, "ps"),
                "area": fm_values(fm, "area"),
                "open_actions": [m.group(1).strip() for m in
                                 re.finditer(r"^\s*-\s\[ \]\s+(.*)$", actions, re.M)],
                "linked_today": p.stem in today_links,
            })
    out.sort(key=lambda t: (not t["linked_today"], t["status"] != DOING_STATUS, t["title"]))
    return out


def pairs(vault):
    out = []
    for p in daily_notes(vault):
        for line in read(p).split("\n"):
            if not re.match(r"^\s*-\s", line) or "problem::" not in line:
                continue
            b = BLOCK.search(line)
            if not b:
                continue
            fields = dict(FIELD.findall(line))
            out.append({
                "ref": f"[[{rel(vault, p)}#^{b.group(1)}|{p.stem}]]",
                "date": p.stem,
                "block": b.group(1),
                "area": fields.get("area", "").strip(),
                "problem": fields.get("problem", "").strip(),
                "has_solution": bool(fields.get("solution", "").strip()),
                "share": "#share" in line,
            })
    for x in pair_store.all_pairs(pair_store.pairs_dir(vault)):
        out.append({
            "ref": f"[[{x['id']}]]",
            "date": x["started"],
            "block": x["id"],
            "area": x["area"],
            "problem": x["problem"],
            "has_solution": bool(x["solution"]),
            "share": x["share"],
        })
    out.sort(key=lambda x: (x["date"], x["block"]), reverse=True)
    return out


def areas(vault, areas_file, pair_list):
    p = Path(vault) / areas_file
    if not p.is_file():
        return []
    fm = frontmatter(read(p))
    retired = set(fm_values(fm, "retired"))
    counts = {}
    for x in pair_list:
        counts[x["area"]] = counts.get(x["area"], 0) + 1
    return [{"n": i, "area": a, "pairs": counts.get(a, 0)}
            for i, a in enumerate(fm_values(fm, "areas"), 1) if a not in retired]


def collect(vault, date, tasks_dir="Tasks/New", areas_file="Daily/ref-ps-pair-areas.md", layout=None):
    today = find_today(vault, date)
    links = linked_task_names(read(today)) if today else set()
    pair_list = pairs(vault)
    return {
        "today": {"date": date, "note": rel(vault, today) if today else None},
        "tasks": tasks(vault, tasks_dir, links, layout.index_notes() if layout else ()),
        "pairs": pair_list,
        "areas": areas(vault, areas_file, pair_list),
    }


def main(argv=None):
    from datetime import date as _date
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--daily-vault")
    ap.add_argument("--today", default=_date.today().isoformat())
    ap.add_argument("--tasks-dir", default="Tasks/New")
    ap.add_argument("--areas-file")
    ap.add_argument("--config", default=str(task_paths.SKILL_DIR / "local.config.md"))
    a = ap.parse_args(argv)
    vault = a.daily_vault or read_config_key("DAILY_VAULT", a.config)
    if not vault:
        print(json.dumps({"error": "DAILY_VAULT not set"}))
        return 2
    areas_file = a.areas_file or read_config_key("PAIR_AREAS_FILE", a.config) or "Daily/ref-ps-pair-areas.md"
    print(json.dumps(collect(vault, a.today, a.tasks_dir, areas_file, task_paths.load(a.config, vault)), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
