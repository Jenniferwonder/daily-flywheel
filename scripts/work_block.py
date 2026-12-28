#!/usr/bin/env python3
"""Decide whether a day's df plan / df review includes day-job work items.

Usage:
  python3 -I scripts/work_block.py [--config local.config.md] [--date YYYY-MM-DD] [--json]

Prints `on` only when all three hold, else `off`:
  1. TIME_MODE is part-time (full-time, or the key missing, is always off, so
     `df mode full-time` turns work planning off on any day);
  2. a WEEKLY_CAPACITY block with `role: work` covers the date's weekday;
  3. WORK_TRACKER_JQL is set (empty = feature off).
--json prints {"state", "reason", "blocks"} instead, where blocks are the work blocks for that day.
Exit code is always 0 unless the config file is unreadable (2).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def scalar(text, key):
    m = re.search(rf"^{re.escape(key)}:[ \t]*(.*)$", text, re.M)
    if not m:
        return None
    val = re.split(r"\s+#", m.group(1), maxsplit=1)[0].strip().strip('"').strip("'")
    return val or None


def capacity(text):
    """Parse the WEEKLY_CAPACITY block list into dicts."""
    m = re.search(r"^WEEKLY_CAPACITY:[ \t]*\n((?:[ \t]+.*\n?)*)", text, re.M)
    if not m:
        return []
    blocks, cur = [], None
    for line in m.group(1).split("\n"):
        line = re.split(r"\s+#", line, maxsplit=1)[0].rstrip()
        if not line.strip():
            continue
        item = re.match(r"^\s*-\s+(\w+):\s*(.*)$", line)
        field = re.match(r"^\s+(\w+):\s*(.*)$", line)
        if item:
            cur = {item.group(1): item.group(2).strip()}
            blocks.append(cur)
        elif field and cur is not None:
            cur[field.group(1)] = field.group(2).strip()
    return blocks


def covers(spec, weekday):
    """'Mon-Fri', 'Sat', 'Mon,Wed', 'Sat-Sun' -> does it include weekday (0=Mon)?"""
    for part in (spec or "").lower().replace(" ", "").split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            if a[:3] in DAYS and b[:3] in DAYS:
                i, j = DAYS.index(a[:3]), DAYS.index(b[:3])
                rng = range(i, j + 1) if i <= j else list(range(i, 7)) + list(range(0, j + 1))
                if weekday in rng:
                    return True
        elif part[:3] in DAYS and DAYS.index(part[:3]) == weekday:
            return True
    return False


def decide(text, day):
    mode = (scalar(text, "TIME_MODE") or "full-time").lower()
    if mode != "part-time":
        return {"state": "off", "reason": f"TIME_MODE is {mode}", "blocks": []}
    work = [b for b in capacity(text) if b.get("role") == "work" and covers(b.get("days"), day.weekday())]
    if not work:
        return {"state": "off", "reason": "no work block on this day", "blocks": []}
    if not scalar(text, "WORK_TRACKER_JQL"):
        return {"state": "off", "reason": "WORK_TRACKER_JQL is empty", "blocks": work}
    return {"state": "on", "reason": "part-time work block", "blocks": work}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default=str(SKILL_DIR / "local.config.md"))
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        text = Path(a.config).read_text(encoding="utf-8")
    except OSError as e:
        print(f"cannot read config: {e}", file=sys.stderr)
        return 2
    res = decide(text, date.fromisoformat(a.date))
    print(json.dumps(res, ensure_ascii=False) if a.json else res["state"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
