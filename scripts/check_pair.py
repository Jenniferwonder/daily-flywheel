#!/usr/bin/env python3
"""Check that a task (or any note) links one valid problem + solution pair.

Usage:
  python3 -I scripts/check_pair.py <note.md> [<note.md> ...] [--daily-vault DIR] [--public]

Exit 0 when every note's frontmatter `ps:` resolves to a pair, else 1. Prints one JSON result
per note ({"note": path, "ok": bool, "status": ..., "reasons": [...], "pairs": [...]}), one per line.

Accepted `ps:` values (a string or a YAML list of strings):
  [[<daily path>#^<block id>|alias]]   one pair, by its block ID (preferred)
  <daily path>#^<block id>             the same without brackets (used from other vaults)
  [[<daily path>|alias]]               legacy day-level link; passes only when that day
                                       holds exactly one pair (status "day-level")

In the two-file layout (task_paths.py), <note.md> may be any file of the task: `ps:` is read from its
tracking note and the six fields from the content note's `## Problem & goal`.

A pair is a pair note ([[ps-NNNN-slug]], pair_store.py) with a problem and a plan, tried, solution
or evidence; or, in a daily note, a list item holding both `problem::` and `solution::` (inline fields).
`--public` also requires the six `## Problem` fields and no `待确认` / `to confirm` marker
(SKILL.md rule 13b, conventions.md **Problem link**).

Statuses: ok, day-level, none (no ps:), broken (target or anchor missing), incomplete
(pair lacks problem:: or solution::), ambiguous (day link to a day with several pairs),
problem-fields (public check failed).
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_paths  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent

SIX_FIELDS = [
    ("读者", "Reader"),
    ("症状", "Symptom"),
    ("代价", "Cost"),
    ("根因", "Why"),
    ("解法", "Solution"),
    ("读者收获", "Reader gain"),
]
CONFIRM_MARKERS = ("待确认", "to confirm")


def read_config_key(key, config=SKILL_DIR / "local.config.md"):
    try:
        text = Path(config).read_text(encoding="utf-8").replace("\r\n", "\n")
    except OSError:
        return None
    m = re.search(rf"^{re.escape(key)}:[ \t]*(.*)$", text, re.M)
    if not m:
        return None
    val = m.group(1).split(" #")[0].strip().strip('"').strip("'")
    return val or None


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


def fm_values(fm, key):
    """Return the string value(s) of a top-level key: scalar or block list."""
    lines = fm.split("\n")
    out = []
    for i, line in enumerate(lines):
        m = re.match(rf"^{re.escape(key)}:[ \t]*(.*)$", line)
        if not m:
            continue
        rest = m.group(1).strip()
        if rest.startswith("[") and not rest.startswith("[["):
            out += [v.strip().strip('"').strip("'") for v in rest.strip("[]").split(",")]
        elif rest:
            out.append(rest.strip('"').strip("'"))
        else:
            for nxt in lines[i + 1:]:
                lm = re.match(r"^\s+-\s+(.*)$", nxt)
                if not lm:
                    break
                out.append(lm.group(1).strip().strip('"').strip("'"))
        break
    return [v for v in out if v]


def parse_ref(raw):
    """'[[path#^id|alias]]' or 'path#^id' -> (path, block_id or None)."""
    s = raw.strip()
    m = re.match(r"^\[\[(.*?)\]\]$", s)
    if m:
        s = m.group(1)
    s = s.split("|", 1)[0].strip()
    block = None
    if "#^" in s:
        s, block = s.split("#^", 1)
        block = block.strip()
    elif "#" in s:
        s = s.split("#", 1)[0]
    s = s.strip()
    if s.endswith(".md"):
        s = s[:-3]
    return s, block


def resolve_note(vault, path):
    p = Path(vault) / (path + ".md")
    if p.is_file():
        return p
    name = Path(path).name + ".md"
    hits = [h for h in Path(vault).rglob(name) if ".obsidian" not in h.parts]
    return hits[0] if len(hits) == 1 else None


def is_pair(line):
    return "problem::" in line and "solution::" in line


def pair_lines(text):
    return [ln for ln in text.split("\n") if re.match(r"^\s*-\s", ln) and "problem::" in ln]


def note_pair_status(note, raw):
    """A pair note (pair_store.py) is complete with a problem and something on it to act on."""
    import pair_store
    pair = pair_store.load(note)
    acted = pair["solution"] or any(pair["records"][k] for k in ("plan", "tried", "evidence"))
    if pair["problem"] and acted:
        return {"ref": raw, "status": "ok"}
    return {"ref": raw, "status": "incomplete", "reason": f"{note.stem} lacks a problem, or any plan / tried / solution / evidence"}


def check_ref(vault, raw):
    path, block = parse_ref(raw)
    note = resolve_note(vault, path)
    if not note:
        return {"ref": raw, "status": "broken", "reason": f"note not found: {path}"}
    if not block and re.match(r"^ps-\d{4,}-", note.stem):
        return note_pair_status(note, raw)
    text = note.read_text(encoding="utf-8").replace("\r\n", "\n")
    if block:
        hit = [ln for ln in text.split("\n") if re.search(rf"\s\^{re.escape(block)}\s*$", ln)]
        if not hit:
            return {"ref": raw, "status": "broken", "reason": f"block ^{block} not found in {path}"}
        if not is_pair(hit[0]):
            return {"ref": raw, "status": "incomplete", "reason": f"^{block} lacks problem:: or solution::"}
        return {"ref": raw, "status": "ok"}
    pairs = pair_lines(text)
    full = [p for p in pairs if is_pair(p)]
    if not pairs:
        return {"ref": raw, "status": "broken", "reason": f"no pair in {path}"}
    if len(pairs) > 1:
        return {"ref": raw, "status": "ambiguous",
                "reason": f"{path} holds {len(pairs)} pairs; link one with #^<block id>"}
    if not full:
        return {"ref": raw, "status": "incomplete", "reason": f"the pair in {path} lacks solution::"}
    return {"ref": raw, "status": "day-level"}


def problem_fields(text, heading="Problem"):
    m = re.search(rf"^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return [f"## {heading} section missing"]
    sec = m.group(1)
    missing = []
    for zh, en in SIX_FIELDS:
        rx = rf"^\s*-\s*(?:{re.escape(zh)}|{re.escape(en)})\s*[:：]\s*(\S.*)$"
        if not re.search(rx, sec, re.M | re.I):
            missing.append(f"field empty or missing: {zh} / {en}")
    if any(mk in sec for mk in CONFIRM_MARKERS):
        missing.append("confirm marker still present (待确认 / to confirm)")
    return missing


def check(note_path, vault, public=False, layout=None):
    task = layout.resolve(note_path) if layout and layout.two_file else None
    two = bool(task) and task["layout"] == "two-file"
    # An index note given by path is read from there: a hook passes a temp copy of the edited text.
    given = Path(note_path)
    own = not two or (given.name == task["tracking"].name and given.is_file())
    text = (given if own else task["tracking"]).read_text(encoding="utf-8").replace("\r\n", "\n")
    refs = fm_values(frontmatter(text), "ps")
    if not refs:
        res = {"ok": False, "status": "none", "reasons": ["ps: is empty"], "pairs": []}
    else:
        pairs = [check_ref(vault, r) for r in refs]
        good = [p for p in pairs if p["status"] in ("ok", "day-level")]
        bad = [p for p in pairs if p not in good]
        status = "ok" if good and not bad and all(p["status"] == "ok" for p in good) else (
            "day-level" if good and not bad else bad[0]["status"])
        res = {"ok": bool(good) and not bad, "status": status,
               "reasons": [p["reason"] for p in bad], "pairs": pairs}
    if public and res["ok"]:
        if two:
            content = Path(task["content"]).read_text(encoding="utf-8").replace("\r\n", "\n")
            missing = problem_fields(content, "Problem & goal")
        else:
            missing = problem_fields(text)
        if missing:
            res.update(ok=False, status="problem-fields", reasons=missing)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("notes", nargs="+")
    ap.add_argument("--daily-vault")
    ap.add_argument("--public", action="store_true")
    ap.add_argument("--config", default=str(SKILL_DIR / "local.config.md"))
    a = ap.parse_args(argv)
    vault = a.daily_vault or read_config_key("DAILY_VAULT", a.config)
    if not vault:
        print(json.dumps({"ok": False, "status": "config", "reasons": ["DAILY_VAULT not set"]}))
        return 2
    layout = task_paths.load(a.config, vault)
    ok = True
    for note in a.notes:
        try:
            res = check(note, vault, a.public, layout)
        except OSError as e:
            res = {"ok": False, "status": "broken", "reasons": [str(e)], "pairs": []}
        ok = ok and res["ok"]
        print(json.dumps({"note": note, **res}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
