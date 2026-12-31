#!/usr/bin/env python3
"""Read and write pair notes: one note per problem + solution pair (references/pairs.md).

Usage:
  python3 -I scripts/pair_store.py new --problem TEXT --area AREA [--plan TEXT] [--tried TEXT]
                                       [--evidence TEXT] [--private] [--slug SLUG] [--date D]
  python3 -I scripts/pair_store.py add <pair> <record> TEXT [--date D]
  python3 -I scripts/pair_store.py solve <pair> TEXT [--date D]
  python3 -I scripts/pair_store.py views <pair> N [--piece TEXT] [--date D]
  python3 -I scripts/pair_store.py list

<pair> is a note name (ps-0001-slug), a [[wikilink]] or a path. Every write prints JSON.
A note lives in {{DAILY_VAULT}}/{{PAIRS_DIR}} (default `Pairs`) as ps-NNNN-<slug>.md. The number is
never reused and the name never changes, so links survive area and wording changes.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_pair import frontmatter, read_config_key  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^ps-(\d{4,})-[a-z0-9-]+$")
# record -> heading it is written under (None: directly under the "## Solution" heading)
RECORDS = {
    "sharper": "### Sharper", "evidence": "### Evidence", "why": "### Why",
    "solved": None, "plan": "### Plan", "tried": "### Tried", "prevention": "### Prevention",
    "explained": "### Explained", "shared": "### Shared", "proven": "### Proven",
}
ENTRY = re.compile(r"^\s*-\s+\[(%s)::\s*(.*)\]\s*$" % "|".join(RECORDS))
DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*[：:]\s*(.*)$")

LINKED_TASKS = '''## Linked tasks

```dataview
TABLE WITHOUT ID file.link AS Task, status AS Status, DateStarted AS Started, DateDone AS Finished,
  choice(source, elink(source, "full note"), "") AS "Problem, outcome, impact"
FROM "Tasks"
WHERE contains(flat(list(ps)), this.file.link)
SORT DateStarted DESC
```
'''


def read(p):
    return Path(p).read_text(encoding="utf-8").replace("\r\n", "\n")


def one_line(s):
    return re.sub(r"\s+", " ", s).strip()


def scalar(fm, key):
    m = re.search(rf"^{key}:[ \t]*(.*)$", fm, re.M)
    val = m.group(1).strip() if m else ""
    if val.startswith('"'):
        try:
            return json.loads(val)
        except ValueError:
            return val.strip('"')
    return val.strip("'")


def load(path):
    text = read(path)
    fm = frontmatter(text)
    records = {k: [] for k in RECORDS}
    for line in text.split("\n"):
        m = ENTRY.match(line)
        if m:
            d = DATED.match(m.group(2).strip())
            records[m.group(1)].append((d.group(1), d.group(2)) if d else ("", m.group(2).strip()))
    stem = Path(path).stem
    return {
        "id": stem, "path": str(path), "problem": scalar(fm, "problem"), "solution": scalar(fm, "solution"),
        "area": scalar(fm, "area"), "share": bool(re.search(r"^tags:.*\bshare\b", fm, re.M)),
        "started": scalar(fm, "DateStarted"), "records": records,
    }


def pairs_dir(vault, config=SKILL_DIR / "local.config.md"):
    return Path(vault) / (read_config_key("PAIRS_DIR", config) or "Pairs")


def all_pairs(folder):
    folder = Path(folder)
    if not folder.is_dir():
        return []
    return [load(p) for p in sorted(folder.glob("ps-*.md")) if NAME.match(p.stem)]


def resolve(folder, ref):
    name = ref.strip().strip("[]").split("|")[0].split("#")[0]
    path = Path(folder) / (Path(name).name.removesuffix(".md") + ".md")
    if not path.is_file():
        raise FileNotFoundError(f"no pair note: {ref}")
    return path


def slugify(problem):
    words = re.findall(r"[a-z0-9]+", problem.lower())[:6]
    return "-".join(words) or "pair"


def next_number(folder):
    nums = [int(m.group(1)) for p in Path(folder).glob("ps-*.md") if (m := NAME.match(p.stem))]
    return max(nums, default=0) + 1


def add_entry(path, record, text, day):
    if record not in RECORDS:
        raise ValueError(f"unknown record: {record}")
    lines = read(path).split("\n")
    heading = RECORDS[record] or "## Solution"
    if heading not in lines:
        raise ValueError(f"{Path(path).name} has no '{heading}' heading")
    i = lines.index(heading) + 1
    end = i
    while end < len(lines) and not lines[end].startswith("#"):
        end += 1
    last = max((k + 1 for k in range(i, end) if lines[k].startswith("- ")), default=i)
    lines.insert(last, f"- [{record}:: {day}：{one_line(text)}]")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def solve(path, text, day):
    """Set the current solution and keep a dated history entry."""
    new, n = re.subn(r"^solution:.*$", lambda _: f"solution: {json.dumps(one_line(text), ensure_ascii=False)}",
                     read(path), count=1, flags=re.M)
    if not n:
        raise ValueError(f"{Path(path).name} has no solution: key")
    Path(path).write_text(new, encoding="utf-8")
    add_entry(path, "solved", text, day)


def add_views(path, count, day, piece=""):
    """Append ` · views N @day` to one shared record; earlier counts stay on the line as history."""
    lines = read(path).split("\n")
    hits = [i for i, line in enumerate(lines)
            if (m := ENTRY.match(line)) and m.group(1) == "shared" and piece in line]
    if len(hits) != 1:
        raise ValueError(f"{Path(path).name}: {len(hits)} shared records match; name one with --piece")
    line = lines[hits[0]].rstrip()
    lines[hits[0]] = f"{line[:-1]} · views {count} @{day}]"
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def create(folder, problem, area, day, share=True, slug=None, number=None, entries=(), solution=""):
    """entries: (record, date, text) tuples."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    num = number or next_number(folder)
    stem = f"ps-{num:04d}-{slugify(slug or problem)}"
    tags = "tags: [share]\n" if share else ""
    q = lambda s: json.dumps(one_line(s), ensure_ascii=False)
    body = (f"---\nproblem: {q(problem)}\nsolution: {q(solution) if solution else ''}\narea: {area}\n{tags}"
            f"DateStarted: {day}\n---\n# {stem}\n\n## Problem\n\n### Sharper\n\n### Evidence\n\n### Why\n\n"
            "## Solution\n\n### Plan\n\n### Tried\n\n### Prevention\n\n## Impact\n\n### Explained\n\n"
            "### Shared\n\n### Proven\n\n### Career\n\n### Content\n\n" + LINKED_TASKS)
    path = folder / f"{stem}.md"
    with open(path, "x", encoding="utf-8") as f:
        f.write(body)
    for record, when, text in entries:
        add_entry(path, record, text, when)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--daily-vault")
    ap.add_argument("--config", default=str(SKILL_DIR / "local.config.md"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("--problem", required=True)
    n.add_argument("--area", required=True)
    for k in ("plan", "tried", "evidence", "slug"):
        n.add_argument(f"--{k}")
    n.add_argument("--private", action="store_true")
    a1 = sub.add_parser("add")
    a1.add_argument("pair")
    a1.add_argument("record", choices=[r for r in RECORDS if r != "solved"])
    a1.add_argument("text")
    s = sub.add_parser("solve")
    s.add_argument("pair")
    s.add_argument("text")
    v = sub.add_parser("views")
    v.add_argument("pair")
    v.add_argument("count", type=int)
    v.add_argument("--piece", default="", help="text that picks one shared record, e.g. part of its URL")
    for p in (n, a1, s, v):
        p.add_argument("--date", default=date.today().isoformat())
    sub.add_parser("list")
    a = ap.parse_args(argv)
    vault = a.daily_vault or read_config_key("DAILY_VAULT", a.config)
    if not vault:
        print(json.dumps({"error": "DAILY_VAULT not set"}))
        return 2
    folder = pairs_dir(vault, a.config)
    try:
        if a.cmd == "list":
            out = all_pairs(folder)
        elif a.cmd == "new":
            entries = [(k, a.date, getattr(a, k)) for k in ("plan", "tried", "evidence") if getattr(a, k)]
            path = create(folder, a.problem, a.area, a.date, not a.private, a.slug, entries=entries)
            out = {"pair": path.stem, "link": f"[[{path.stem}]]", "path": str(path)}
        else:
            path = resolve(folder, a.pair)
            if a.cmd == "solve":
                solve(path, a.text, a.date)
            elif a.cmd == "views":
                add_views(path, a.count, a.date, a.piece)
            else:
                add_entry(path, a.record, a.text, a.date)
            out = {"pair": path.stem, "path": str(path)}
    except (OSError, ValueError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
