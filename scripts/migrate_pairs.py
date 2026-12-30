#!/usr/bin/env python3
"""Move daily-note pair lines into pair notes, in two steps the user controls.

Usage:
  python3 -I scripts/migrate_pairs.py plan  OUT.json          # write the proposal; changes nothing
  python3 -I scripts/migrate_pairs.py apply OUT.json BACKUP/  # after the user accepts or edits it

The proposal splits each old solution: a part starting `plan:` / `I'll` becomes a plan; any other
part is finished work, so it becomes a tried entry (and the first one the solution). The user must
check every "worked". apply backs up each file it changes, replaces the line with a `pair::` link
(keeping merged:: lines) and repoints `ps:` block links.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_store as ps  # noqa: E402
from check_pair import read_config_key  # noqa: E402
from done_targets import BLOCK, FIELD, daily_notes, rel  # noqa: E402

FOLLOW = re.compile(r"[;；]\s*(?=\d{4}-\d{2}-\d{2}\s*[：:])")
PLANNED = re.compile(r"^(plan\s*[:：]|I'll\b|I will\b|计划)", re.I)


def split(solution, day):
    plan, tried, current = [], [], ""
    for i, part in enumerate(FOLLOW.split(solution)):
        m = ps.DATED.match(part.strip())
        when, text = (m.group(1), m.group(2).strip()) if m else (day, part.strip())
        if not text or text in ("TBD", "待定"):
            continue
        if PLANNED.match(text):
            plan.append([when, text])
        else:
            tried.append([when, f"{text} → worked"])
            current = current or text
    return plan, tried, current


def propose(vault, folder):
    found = []
    for p in daily_notes(vault):
        for line in ps.read(p).split("\n"):
            if re.match(r"^\s*-\s", line) and "problem::" in line:
                found.append((p.stem, rel(vault, p), line))
    found.sort(key=lambda x: (x[0], x[1]))
    out = []
    for n, (day, note, line) in enumerate(found, ps.next_number(folder)):
        f = {k: v.strip() for k, v in FIELD.findall(line)}
        block = BLOCK.search(line)
        plan, tried, solution = split(f.get("solution", ""), day)
        out.append({"number": n, "slug": ps.slugify(f["problem"]), "note": note, "date": day,
                    "block": block.group(1) if block else "", "line": line, "problem": f["problem"],
                    "area": f.get("area", ""), "share": "#share" in line, "plan": plan, "tried": tried,
                    "solution": solution, "why": [[day, f["why"]]] if f.get("why") else [],
                    "prevention": [[day, f["prevention"]]] if f.get("prevention") else []})
    return out


def apply(vault, folder, rows, backup):
    backup = Path(backup)
    saved = set()

    def keep(p):
        if p not in saved:
            dest = backup / Path(p).relative_to(vault)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
            saved.add(p)

    for row in rows:
        note = Path(vault) / (row["note"] + ".md")
        if row["line"] not in ps.read(note).split("\n"):
            raise ValueError(f"{row['note']}: line changed since the proposal; run plan again")
    mapping = {}
    for row in rows:
        note = Path(vault) / (row["note"] + ".md")
        keep(note)
        entries = [(k, d, t) for k in ("plan", "tried", "why", "prevention") for d, t in row[k]]
        if row["solution"]:
            entries.append(("solved", row["date"], row["solution"]))
        path = ps.create(folder, row["problem"], row["area"], row["date"], row["share"], row["slug"],
                         row["number"], entries, row["solution"])
        text = ps.read(note).replace(row["line"], f"- [pair:: [[{path.stem}]]]", 1)
        note.write_text(text, encoding="utf-8")
        if row["block"]:
            mapping[(row["note"], row["block"])] = path.stem
    repointed, left = [], []
    for p in sorted(Path(vault).rglob("*.md")):
        if ".obsidian" in p.parts or (backup in p.parents) or p.parent == Path(folder):
            continue
        text = new = ps.read(p)
        for (note, block), stem in mapping.items():
            pat = r"\[\[(?:%s|%s)#\^%s(?:\|[^\]]*)?\]\]" % (re.escape(note), re.escape(Path(note).name), re.escape(block))
            new = re.sub(pat + r"(?![A-Za-z0-9-])", f"[[{stem}]]", new)
        if new != text:
            keep(p)
            p.write_text(new, encoding="utf-8")
            repointed.append(rel(vault, p))
        if any(f"#^{block}" in new and not re.search(rf"#\^{re.escape(block)}[-A-Za-z0-9]", new) for _, block in mapping):
            left.append(rel(vault, p))
    return {"created": len(rows), "repointed": repointed, "still_linking_old_blocks": left, "backup": str(backup)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=["plan", "apply"])
    ap.add_argument("file")
    ap.add_argument("backup", nargs="?")
    ap.add_argument("--daily-vault")
    ap.add_argument("--config", default=str(ps.SKILL_DIR / "local.config.md"))
    a = ap.parse_args(argv)
    vault = a.daily_vault or read_config_key("DAILY_VAULT", a.config)
    if not vault:
        ap.error("DAILY_VAULT not set")
    folder = ps.pairs_dir(vault, a.config)
    if a.step == "plan":
        rows = propose(vault, folder)
        Path(a.file).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"pairs": len(rows), "proposal": a.file}))
        return 0
    if not a.backup:
        ap.error("apply needs a backup folder")
    rows = json.loads(Path(a.file).read_text(encoding="utf-8"))
    print(json.dumps(apply(vault, folder, rows, a.backup), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
