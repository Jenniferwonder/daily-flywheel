#!/usr/bin/env python3
"""Work out each pair's level, share state and readiness from its records. Read-only.

Usage:
  python3 -I scripts/pair_depth.py [--since YYYY-MM-DD | --suggest | --check]

Default: every pair as JSON. --since: pairs with a counting record on or after that day.
--suggest: the pair to deepen next. --check: things out of sync (empty list = fine).
The same level rule is mirrored in the vault's problem-solution dashboard (pairs.md, Levels), and the
score parts (pairs.md, Score) in views/df-scores.js; tests/test_scores.py compares the two.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_store as ps  # noqa: E402
from check_pair import fm_values, frontmatter, read_config_key  # noqa: E402

LEVELS = ["Captured", "Planned", "Tried", "Solved", "Explained", "Proven"]
NEXT = ["plan what to try", "try it, record what happened", "if it worked, write the solution; else plan another",
        "explain it to readers or viewers", "get someone else to confirm it works for them",
        "find where it fails or what else it covers"]
WORKED = re.compile(r"→\s*(worked|partly|有效|部分有效)", re.I)
# A try written from a Done task before its result is known (review.md, Pair notes step).
# It sets level 2 but never counts as a new record, so it can't make a day count by itself.
PENDING = re.compile(r"→\s*\?\s*$")
COUNTING = ("sharper", "evidence", "tried", "solved", "why", "prevention", "explained", "shared", "proven")
NEW_SINCE_SHARE = ("sharper", "evidence", "tried", "solved", "why", "prevention")
DONE = {"Done", "🟢Done"}
LINK = re.compile(r"https?://|obsidian://|\[\[")
VIEWS = re.compile(r"views (\d+) @(\d{4}-\d{2}-\d{2})")


def level(pair):
    r = pair["records"]
    steps = [bool(r["plan"] or r["tried"]), bool(r["tried"]),
             bool(pair["solution"]) and any(WORKED.search(t) for _, t in r["tried"]),
             bool(r["explained"]), bool(r["proven"])]
    n = 0
    while n < len(steps) and steps[n]:
        n += 1
    return n


def evidence_counts(pair):
    texts = [t for _, t in pair["records"]["evidence"]]
    return {"total": len(texts), "own": sum("(own)" in t for t in texts),
            "others": sum("(others)" in t and "http" in t for t in texts)}


def last(pair, names):
    return max((d for n in names for d, t in pair["records"][n]
                if not (n == "tried" and PENDING.search(t))), default="")


def result_pending(pair):
    """The latest try came from a Done task and still has no result."""
    tried = pair["records"]["tried"]
    return bool(tried) and bool(PENDING.search(tried[-1][1]))


def share_state(pair):
    shared = pair["records"]["shared"]
    if not shared:
        return "final, not published" if pair["records"]["explained"] else "not shared"
    if last(pair, NEW_SINCE_SHARE) > last(pair, ("shared",)):
        return "new since last share"
    return f"shared ({len(shared)})"


def ready(pair, minimum=3):
    out = []
    ev = evidence_counts(pair)
    if not pair["records"]["shared"]:
        if ev["total"] >= minimum and ev["own"] and ev["others"]:
            out.append("problem piece")
        if level(pair) >= 3:
            out.append("solution piece")
    elif share_state(pair) == "new since last share":
        out.append("re-share")
    return out


def latest_views(text):
    """(count, date) of the newest `views N @date` in one shared record, or None."""
    found = [(d, int(n)) for n, d in VIEWS.findall(text)]
    return (max(found)[1], max(found)[0]) if found else None


def score(pair, frequency):
    """Score parts, never stored. Frequency 0-2, deliverables 0-4, reach 0-2 (pairs.md, Score)."""
    r = pair["records"]
    pieces = sum(bool(LINK.search(t)) for k in ("explained", "shared") for _, t in r[k])
    proven = sum(bool(LINK.search(t)) for _, t in r["proven"])
    reach = sum(v[0] for _, t in r["shared"] if (v := latest_views(t)))
    parts = {"frequency": 2 if frequency >= 5 else 1 if frequency >= 2 else 0,
             "deliverables": min(4, pieces + 2 * proven),
             "reach": 2 if reach >= 1000 else 1 if reach else 0}
    return {"frequency": frequency, "deliverables": pieces + proven, "reach": reach,
            "points": parts, "score": sum(parts.values())}


def describe(pair, minimum=3, tasks=()):
    n = level(pair)
    return {**score(pair, len(linked(pair["id"], tasks))),
            "id": pair["id"], "problem": pair["problem"], "solution": pair["solution"], "area": pair["area"],
            "level": n, "level_name": LEVELS[n], "next_step": NEXT[n], "share_state": share_state(pair),
            "evidence": evidence_counts(pair), "ready": ready(pair, minimum),
            "result_pending": result_pending(pair),
            "last_record": last(pair, COUNTING) or pair["started"]}


def task_notes(vault):
    root = Path(vault) / "Tasks"
    out = []
    for p in sorted(root.rglob("*.md")) if root.is_dir() else []:
        fm = frontmatter(ps.read(p))
        out.append({"name": p.stem, "ps": fm_values(fm, "ps"), "status": (fm_values(fm, "status") or [""])[0],
                    "started": ps.scalar(fm, "DateStarted"),
                    "deliverable": (fm_values(fm, "deliverable") or [""])[0]})
    return out


def names(ref):
    return ref.strip().strip("[]").split("|")[0]


def linked(pair_id, tasks):
    return [t for t in tasks if any(Path(names(r)).name == pair_id for r in t["ps"])]


def suggest(pairs, tasks):
    cands = [(describe(p)["last_record"], -len(linked(p["id"], tasks)), p["id"])
             for p in pairs if linked(p["id"], tasks)]
    return min(cands)[2] if cands else None


def check(vault, pairs, tasks):
    out = []
    ids = {p["id"] for p in pairs}
    for t in tasks:
        for r in t["ps"]:
            stem = Path(names(r)).name
            if stem.startswith("ps-") and "#" not in stem and stem not in ids:
                out.append(f"{t['name']}: ps: points at missing note {stem}")
    for p in pairs:
        mine = linked(p["id"], tasks)
        if not p["solution"] and any(WORKED.search(x) for _, x in p["records"]["tried"]):
            out.append(f"{p['id']}: a try worked but solution is empty")
        for t in mine:
            if t["status"] in DONE and not p["records"]["tried"]:
                out.append(f"{p['id']}: task {t['name']} is Done but the pair has no tried record")
            if t["status"] in DONE and t["deliverable"] in ("article", "script") and not p["records"]["explained"]:
                out.append(f"{p['id']}: piece {t['name']} is Done but the pair has no explained record")
    daily = Path(vault) / "Daily"
    for p in daily.rglob("*.md") if daily.is_dir() else []:
        for stem in re.findall(r"\[pair::\s*\[\[([^\]|#]+)", ps.read(p)):
            if Path(stem).name not in ids:
                out.append(f"{p.stem}: pair:: link to missing note {stem}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--daily-vault")
    ap.add_argument("--config", default=str(ps.SKILL_DIR / "local.config.md"))
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--since")
    g.add_argument("--suggest", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    vault = a.daily_vault or read_config_key("DAILY_VAULT", a.config)
    if not vault:
        print(json.dumps({"error": "DAILY_VAULT not set"}))
        return 2
    minimum = int(read_config_key("PROBLEM_EVIDENCE_MIN", a.config) or 3)
    pairs = ps.all_pairs(ps.pairs_dir(vault, a.config))
    if a.check:
        out = check(vault, pairs, task_notes(vault))
    elif a.suggest:
        out = suggest(pairs, task_notes(vault))
    else:
        if a.since:
            pairs = [p for p in pairs if last(p, COUNTING) >= a.since]
        tasks = task_notes(vault)
        out = [describe(p, minimum, tasks) for p in pairs]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
