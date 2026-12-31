#!/usr/bin/env python3
"""Fundamental problems and areas for `df roots` (references/roots.md).

Usage:
  python3 -I scripts/problem_map.py map
  python3 -I scripts/problem_map.py new --statement TEXT --areas a,b [--who TEXT] [--slug S] [--active]
  python3 -I scripts/problem_map.py status <problem> candidate|active|parked
  python3 -I scripts/problem_map.py areas <problem> [--add a,b] [--remove c]
  python3 -I scripts/problem_map.py add <problem> evidence|question TEXT
  python3 -I scripts/problem_map.py outline <problem>
  python3 -I scripts/problem_map.py opportunities
  python3 -I scripts/problem_map.py focus <problem>|none
  python3 -I scripts/problem_map.py gate <problem> 1-4 go|park|kill --reason TEXT [--kill-if TEXT]
                                         [--recheck D] [--override]
  python3 -I scripts/problem_map.py area add NAME | rename OLD NEW | merge FROM INTO | retire NAME  [--apply]
  python3 -I scripts/problem_map.py move <pair> AREA [--apply]

`map` is read-only: every area with its number, pairs (level, why records) and problems, so the agent can
propose shared root problems. The script never decides; the user accepts each change first.
A problem note is {{DAILY_VAULT}}/{{PROBLEMS_DIR}}/fp-NNNN-<slug>.md (default Projects/Scope/Problems).
Numbers are never reused, file names never change, and at most PROBLEMS_MAX_ACTIVE (default 3) are active.
Area commands print the files they would change and write only with --apply. Every applied change is a
dated line in the registry's `history:` and in each problem note it touches. Pairs are linked by note
name, never by area, so renaming or merging an area breaks no link.
`opportunities`, `focus` and `gate` are the product track (references/opportunity.md); its live twin in the
vault is views/df-scores.js. OPPORTUNITIES_DIR (default Projects/Scope/Opportunities) holds the handbooks.
Optional config: AREA_MAP_FILE (JSON whose areas[].area and defaults values follow renames),
AREA_NOTES_DIR (folder of <area>.md notes, relative to DAILY_VAULT, renamed with the area),
AREA_EXTRA_DIRS (comma list of extra folders whose notes' `area:` follows renames; relative to NOTES_VAULT).
"""
import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_depth as pd  # noqa: E402
import pair_store as ps  # noqa: E402
from check_pair import fm_values, frontmatter, read_config_key  # noqa: E402

NAME = re.compile(r"^fp-(\d{4,})-[a-z0-9-]+$")
STATUSES = ("candidate", "active", "parked")
AREA = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

G1_TIMEBOX_DAYS, MARKET_RECHECK_DAYS, VIEWS_RECHECK_DAYS, USE_WEEKS = 14, 90, 14, 4
G1_DOCS = ("01-evaluation", "02-market", "03-narrow-products", "04-economics", "05-channels", "06-plan")
G4_DOCS = ("07-pricing", "08-launch")
STAGES = ("G1 Investigate", "G2 First user", "G3 Others", "G4 Launch", "Earning")
GATE = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*[：:]\s*G([1-4]) (go|park|kill)\b(.*)$")
RECHECK = re.compile(r"recheck (\d{4}-\d{2}-\d{2})")
FOCUS_ON = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*[：:]\s*focus on$")

DECISIONS = '''## Decisions

Product-track gates, written by `df plan` with your answer. Stage, score, next step and re-check are computed.

```dataviewjs
await dv.view("Templates/views/df-scores", { show: "opportunities", only: dv.current().file.name });
```
'''

DOCS = '''## Docs

Every note in this vault named `{prefix}…` (handbook docs, interviews, trials) and every note that links here. Computed live.

```dataviewjs
await dv.view("Templates/views/df-scores", { show: "docs", only: dv.current().file.name });
```
'''

OUTLINE = '''## Book outline

Chapters are this problem's areas, sections are their pairs. A section with no solution yet is a gap.

```dataviewjs
const me = dv.current();
const areas = [me.areas ?? []].flat();
const pairs = dv.pages('"{pairs}"').where(p => p.problem);
for (const [i, a] of areas.entries()) {
  const mine = pairs.where(p => p.area === a).sort(p => p.DateStarted);
  dv.header(3, `${i + 1}. ${a} (${mine.length} pairs, ${mine.where(p => !p.solution).length} gaps)`);
  if (!mine.length) { dv.paragraph("Gap: no pair yet."); continue; }
  dv.list(mine.map(p => `${p.file.link}: ${p.problem}${p.solution ? "" : " (gap: no solution yet)"}`));
}
```
'''


# --- small frontmatter list helpers -------------------------------------------------------------

def fm_span(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.start(1), m.end(1)) if m else None


def key_span(fm, key):
    """(start, end) of a top-level key and its block-list lines inside the frontmatter text."""
    m = re.search(rf"^{re.escape(key)}:[^\n]*(\n[ \t]+-[^\n]*)*", fm, re.M)
    return (m.start(), m.end()) if m else None


def render_key(key, values, scalar=False):
    q = lambda v: json.dumps(v, ensure_ascii=False) if re.search(r"[:#\[\]{},\"'→]", v) else v
    if scalar and len(values) == 1:
        return f"{key}: {q(values[0])}"
    if not values:
        return f"{key}: []"
    return f"{key}:\n" + "\n".join(f"  - {q(v)}" for v in values)


def set_key(text, key, values, scalar=False):
    span = fm_span(text)
    if not span:
        raise ValueError("note has no frontmatter")
    fm = text[span[0]:span[1]]
    ks = key_span(fm, key)
    line = render_key(key, values, scalar)
    fm = fm[:ks[0]] + line + fm[ks[1]:] if ks else fm + "\n" + line
    return text[:span[0]] + fm + text[span[1]:]


def get_list(text, key):
    return fm_values(frontmatter(text), key)


def is_scalar(text, key):
    m = re.search(rf"^{re.escape(key)}:[ \t]*(\S.*)?$", frontmatter(text), re.M)
    return bool(m and m.group(1) and not m.group(1).startswith("["))


def replace_area(text, old, new):
    """Rename one area value in a note's `area:` / `areas:` frontmatter. Returns the new text or None."""
    out = text
    for key in ("area", "areas"):
        vals = get_list(out, key)
        if old not in vals:
            continue
        repl = []
        for v in vals:
            v = new if v == old else v
            if v not in repl:
                repl.append(v)
        out = set_key(out, key, repl, scalar=is_scalar(out, key))
    return out if out != text else None


# --- config and loading -------------------------------------------------------------------------

class Ctx:
    def __init__(self, vault, config):
        self.vault = Path(vault)
        self.config = config
        key = lambda k, d="": read_config_key(k, config) or d
        self.pairs = ps.pairs_dir(vault, config)
        self.problems = self.vault / key("PROBLEMS_DIR", "Projects/Scope/Problems")
        self.registry = self.vault / key("PAIR_AREAS_FILE", "Daily/ref-ps-pair-areas.md").replace("\\", "/")
        self.opportunities = self.vault / key("OPPORTUNITIES_DIR", "Projects/Scope/Opportunities")
        self.max_active = int(key("PROBLEMS_MAX_ACTIVE", "3"))
        self.area_map = Path(key("AREA_MAP_FILE")).expanduser() if key("AREA_MAP_FILE") else None
        self.area_notes = self.vault / key("AREA_NOTES_DIR") if key("AREA_NOTES_DIR") else None
        notes_vault = Path(key("NOTES_VAULT", "")).expanduser() if key("NOTES_VAULT") else None
        self.extra = []
        for d in filter(None, (x.strip() for x in key("AREA_EXTRA_DIRS").split(","))):
            p = Path(d).expanduser()
            self.extra.append(p if p.is_absolute() or not notes_vault else notes_vault / p)


def registry(ctx):
    text = ps.read(ctx.registry) if ctx.registry.is_file() else ""
    return {"areas": get_list(text, "areas"), "retired": get_list(text, "retired"), "text": text}


def load_problem(path):
    text = ps.read(path)
    fm = frontmatter(text)
    entries = lambda k: re.findall(rf"^\s*-\s+\[{k}::\s*(.*)\]\s*$", text, re.M)
    return {"id": Path(path).stem, "path": str(path), "statement": ps.scalar(fm, "statement"),
            "who": ps.scalar(fm, "who"), "status": ps.scalar(fm, "status"), "areas": fm_values(fm, "areas"),
            "evidence": entries("evidence"), "questions": entries("question"), "history": entries("history"),
            "focus": ps.scalar(fm, "focus") == "true", "gates": entries("gate")}


def all_problems(ctx):
    if not ctx.problems.is_dir():
        return []
    return [load_problem(p) for p in sorted(ctx.problems.glob("fp-*.md")) if NAME.match(p.stem)]


def resolve_problem(ctx, ref):
    name = Path(ref.strip().strip("[]").split("|")[0]).name.removesuffix(".md")
    path = ctx.problems / f"{name}.md"
    if not path.is_file():
        matches = [p for p in ctx.problems.glob(f"{name}-*.md")] if re.fullmatch(r"fp-\d{4,}", name) else []
        if len(matches) != 1:
            raise FileNotFoundError(f"no problem note: {ref}")
        path = matches[0]
    return path


# --- read-only views ----------------------------------------------------------------------------

def build_map(ctx):
    reg = registry(ctx)
    pairs = ps.all_pairs(ctx.pairs)
    problems = all_problems(ctx)
    names = list(reg["areas"]) + sorted({p["area"] for p in pairs} - set(reg["areas"]))
    areas = []
    for a in names:
        mine = [p for p in pairs if p["area"] == a]
        areas.append({
            "area": a, "number": reg["areas"].index(a) + 1 if a in reg["areas"] else None,
            "retired": a in reg["retired"], "registered": a in reg["areas"],
            "problems": [f["id"] for f in problems if a in f["areas"]],
            "pairs": [{"id": p["id"], "problem": p["problem"], "solution": p["solution"],
                       "level": pd.LEVELS[pd.level(p)], "why": [t for _, t in p["records"]["why"]]} for p in mine]})
    return {"areas": areas, "problems": problems,
            "active": sum(f["status"] == "active" for f in problems), "max_active": ctx.max_active,
            "unplaced": [a["area"] for a in areas if not a["problems"] and a["pairs"] and not a["retired"]]}


def outline(ctx, path):
    f = load_problem(path)
    pairs = ps.all_pairs(ctx.pairs)
    lines = [f"# {f['statement']}", ""]
    gaps = []
    for i, a in enumerate(f["areas"], 1):
        mine = sorted((p for p in pairs if p["area"] == a), key=lambda p: p["started"])
        lines.append(f"## {i}. {a}")
        if not mine:
            gaps.append(f"{a}: no pair yet")
        for p in mine:
            lvl = pd.LEVELS[pd.level(p)]
            lines.append(f"- {p['id']} ({lvl}): {p['problem']}")
            if not p["solution"]:
                gaps.append(f"{p['id']}: no solution yet")
        lines.append("")
    others = sum("(others)" in e for e in f["evidence"])
    if others < 3:
        gaps.append(f"evidence from others: {others} of 3")
    if f["questions"]:
        gaps += [f"open question: {q}" for q in f["questions"]]
    return "\n".join(lines + ["## Gaps", *[f"- {g}" for g in gaps or ["none"]]])


# --- problem notes ------------------------------------------------------------------------------

def next_problem_number(ctx):
    nums = [int(m.group(1)) for p in ctx.problems.glob("fp-*.md") if (m := NAME.match(p.stem))] \
        if ctx.problems.is_dir() else []
    return max(nums, default=0) + 1


def append_entry(path, heading, record, text, day):
    lines = ps.read(path).split("\n")
    if heading not in lines:
        raise ValueError(f"{Path(path).name} has no '{heading}' heading")
    i = lines.index(heading) + 1
    end = i
    while end < len(lines) and not lines[end].startswith("#"):
        end += 1
    last = max((k + 1 for k in range(i, end) if lines[k].startswith("- ")), default=i)
    lines.insert(last, f"- [{record}:: {day}：{ps.one_line(text)}]")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def check_active(ctx, exclude=None):
    active = [f["id"] for f in all_problems(ctx) if f["status"] == "active" and f["id"] != exclude]
    if len(active) >= ctx.max_active:
        raise ValueError(f"already {len(active)} active problems ({', '.join(active)}); park one first")


def new_problem(ctx, statement, areas, day, who="", slug=None, active=False):
    reg = registry(ctx)
    unknown = [a for a in areas if a not in reg["areas"]]
    if unknown:
        raise ValueError(f"not in the area registry: {', '.join(unknown)} (add them first)")
    if active:
        check_active(ctx)
    ctx.problems.mkdir(parents=True, exist_ok=True)
    stem = f"fp-{next_problem_number(ctx):04d}-{ps.slugify(slug or statement)}"
    q = lambda s: json.dumps(ps.one_line(s), ensure_ascii=False)
    status = "active" if active else "candidate"
    body = (f"---\nstatement: {q(statement)}\nwho: {q(who) if who else ''}\nstatus: {status}\n"
            f"{render_key('areas', areas)}\nDateStarted: {day}\n---\n# {stem}\n\n"
            f"## Statement\n\n{ps.one_line(statement)}\n\n## Who has it\n\n{ps.one_line(who) if who else ''}\n\n"
            "## Evidence\n\nMostly from others: `(others)` with a link; your own as `(own)`.\n\n"
            "## Open questions\n\n" + DECISIONS + "\n" + DOCS.replace("{prefix}", "-".join(stem.split("-")[:2]) + "-")
            + "\n" + OUTLINE.replace("{pairs}", ctx.pairs.name) + "\n## History\n\n")
    path = ctx.problems / f"{stem}.md"
    with open(path, "x", encoding="utf-8") as fh:
        fh.write(body)
    append_entry(path, "## History", "history", f"created as {status} from areas {', '.join(areas)}", day)
    return path


def set_status(ctx, path, status, day):
    if status not in STATUSES:
        raise ValueError(f"status must be one of {', '.join(STATUSES)}")
    f = load_problem(path)
    if status == f["status"]:
        return
    if status == "active":
        check_active(ctx, exclude=f["id"])
    Path(path).write_text(set_key(ps.read(path), "status", [status], scalar=True), encoding="utf-8")
    append_entry(path, "## History", "history", f"status {f['status']} → {status}", day)


def set_areas(ctx, path, add, remove, day):
    reg = registry(ctx)
    unknown = [a for a in add if a not in reg["areas"]]
    if unknown:
        raise ValueError(f"not in the area registry: {', '.join(unknown)}")
    cur = get_list(ps.read(path), "areas")
    new = [a for a in cur if a not in remove] + [a for a in add if a not in cur]
    Path(path).write_text(set_key(ps.read(path), "areas", new), encoding="utf-8")
    append_entry(path, "## History", "history", f"areas {', '.join(cur) or 'none'} → {', '.join(new) or 'none'}", day)


# --- product track (references/opportunity.md) ---------------------------------------------------

def plus(day, days):
    return (date.fromisoformat(day) + timedelta(days=days)).isoformat()


def week(day):
    """Monday-based week number, the same arithmetic as views/df-scores.js."""
    return ((date.fromisoformat(day) - date(1970, 1, 1)).days + 3) // 7


def handbook_doc(ctx, problem_id, doc):
    """Handbook files carry the problem's number (fp-0001-02-market.md), so a vault search by ID finds them."""
    return ctx.opportunities / problem_id / f"{'-'.join(problem_id.split('-')[:2])}-{doc}.md"


def describe_opportunity(ctx, f, pairs, tasks, today):
    gates = [m.groups() for g in f["gates"] if (m := GATE.match(g))]
    passed = 0
    for _, n, verdict, _ in gates:
        if verdict == "go" and int(n) == passed + 1:
            passed += 1
    final = gates[-1] if gates else None
    # Choosing a parked problem as focus again is what resumes it, so parked needs no stored state.
    state = "killed" if final and final[2] == "kill" else \
        "parked" if final and final[2] == "park" and not f["focus"] else ""
    recheck = m.group(1) if final and (m := RECHECK.search(final[3])) else ""
    has = {d for d in G1_DOCS + G4_DOCS if handbook_doc(ctx, f["id"], d).is_file()}
    docs = sum(d in has for d in G1_DOCS)
    mine = [p for p in pairs if p["area"] in f["areas"]]
    ids = {p["id"] for p in mine}
    since = next((d for d, n, v, _ in reversed(gates) if v == "go" and int(n) == passed), "")
    linked = [t for t in tasks if any(Path(pd.names(r)).name in ids for r in t["ps"])]
    weeks = len({week(t["started"]) for t in linked if since and re.fullmatch(r"\d{4}-\d{2}-\d{2}", t["started"])
                 and t["started"] >= since})
    shared = [(d, t) for p in mine for d, t in p["records"]["shared"]]
    pieces = sum(bool(since) and d >= since for d, _ in shared)

    starts = [m.group(1) for h in f["history"] if (m := FOCUS_ON.match(h))]
    gate_due = "" if state == "killed" else recheck if state == "parked" else \
        (plus(starts[-1], G1_TIMEBOX_DAYS) if f["focus"] and starts else "") if passed == 0 else recheck
    missing = []
    if passed == 0:
        missing = [d for d in G1_DOCS if d not in has]
    elif passed == 1:
        missing = ([f"use it in {USE_WEEKS} weeks ({weeks} so far)"] if weeks < USE_WEEKS else []) + \
            (["share 1 piece about it"] if not pieces else [])
    elif passed == 3:
        missing = [d for d in G4_DOCS if d not in has]

    if state == "killed":
        nxt = "none (killed)"
    elif state == "parked":
        nxt = "look again: focus or kill" if gate_due and gate_due <= today else f"wait until {gate_due}"
    elif not f["focus"]:
        nxt = "choose as focus to start"
    elif gate_due and gate_due <= today and passed < 4:
        nxt = f"Gate {passed + 1} decision (time box ended)"
    elif missing:
        nxt = missing[0]
    elif passed == 2:
        nxt = "run the validation in 06-plan"
    elif passed == 3:
        nxt = "get the first payment"
    elif passed == 4:
        nxt = "check for a month of income with no new work"
    else:
        nxt = f"Gate {passed + 1} decision"

    due = [f"gate {gate_due}"] if gate_due and gate_due <= today else []
    if "02-market" in has and state != "killed":
        checked = ps.scalar(frontmatter(ps.read(handbook_doc(ctx, f["id"], "02-market"))), "checked")
        if not checked or plus(checked, MARKET_RECHECK_DAYS) <= today:
            due.append(f"02-market (checked {checked or 'never'})")
    asked = [v[1] if (v := pd.latest_views(t)) else d for d, t in shared]
    stale = sum(not d or plus(d, VIEWS_RECHECK_DAYS) <= today for d in asked)
    if stale:
        due.append(f"views of {stale} piece(s)")
    return {"id": f["id"], "statement": f["statement"], "focus": f["focus"], "state": state, "passed": passed,
            "stage": state.capitalize() or STAGES[passed],
            "score": sum(pd.score(p, len(pd.linked(p["id"], tasks)))["score"] for p in mine),
            "docs": docs, "last_gate": f["gates"][-1] if f["gates"] else "", "missing": missing,
            "next": nxt, "recheck_due": due}


def opportunities(ctx, today):
    """Ranked: open before parked before killed, then furthest stage, then summed pair score."""
    pairs, tasks = ps.all_pairs(ctx.pairs), pd.task_notes(ctx.vault)
    rows = [describe_opportunity(ctx, f, pairs, tasks, today) for f in all_problems(ctx)]
    order = {"": 0, "parked": 1, "killed": 2}
    rows.sort(key=lambda r: (order[r["state"]], -r["passed"], -r["score"], r["id"]))
    return [{"rank": i, **r} for i, r in enumerate(rows, 1)]


def set_focus(ctx, path, day):
    """Make one problem the focus, or none (path=None). At most one note ever holds `focus: true`."""
    if path:
        f = load_problem(path)
        if any((m := GATE.match(g)) and m.group(3) == "kill" for g in f["gates"]):
            raise ValueError(f"{f['id']} was killed; it can't be the focus again")
        if f["status"] != "active":
            raise ValueError(f"{f['id']} is {f['status']}; make it active first")
        if "## Decisions" not in ps.read(path).split("\n"):
            raise ValueError(f"{f['id']} has no '## Decisions' heading")
    for g in all_problems(ctx):
        want = bool(path) and g["id"] == Path(path).stem
        if g["focus"] == want:
            continue
        text = ps.read(g["path"])
        if want:
            text = set_key(text, "focus", ["true"], scalar=True)
        else:
            text = re.sub(r"^focus:.*\n", "", text, count=1, flags=re.M)
        Path(g["path"]).write_text(text, encoding="utf-8")
        append_entry(g["path"], "## History", "history", "focus on" if want else "focus off", day)


def decide_gate(ctx, path, n, verdict, reason, day, kill_if="", recheck="", override=False):
    f = load_problem(path)
    row = next(r for r in opportunities(ctx, day) if r["id"] == f["id"])
    if not f["focus"]:
        raise ValueError(f"gates apply only to the focus; {f['id']} is not it")
    if n != row["passed"] + 1:
        raise ValueError(f"next gate is G{row['passed'] + 1}, not G{n}")
    if not ps.one_line(reason):
        raise ValueError("a gate decision needs a reason")
    if verdict != "kill" and (not recheck or date.fromisoformat(recheck).isoformat() <= day):
        raise ValueError(f"{verdict} needs a recheck date after {day}")
    if verdict == "go":
        if not kill_if:
            raise ValueError("go needs a kill criterion for the next phase (--kill-if)")
        if row["missing"] and not override:
            raise ValueError(f"G{n} is missing: {'; '.join(row['missing'])} (--override records your exception)")
    parts = [f"G{n} {verdict}", ps.one_line(reason)]
    if verdict == "go" and row["missing"]:
        parts.append("override: " + "; ".join(row["missing"]))
    if kill_if and verdict == "go":
        parts.append(f"kill if {ps.one_line(kill_if)}")
    if verdict != "kill":
        parts.append(f"recheck {recheck}")
    append_entry(path, "## Decisions", "gate", " · ".join(parts), day)
    if verdict != "go":
        set_focus(ctx, None, day)


# --- area changes (dry run unless apply) --------------------------------------------------------

def frontmatter_notes(folder):
    folder = Path(folder)
    return sorted(folder.rglob("*.md")) if folder.is_dir() else []


def area_change(ctx, op, args, day, apply=False):
    """Return {"changes": [...], "applied": bool}. op: add | rename | merge | retire | move."""
    reg = registry(ctx)
    areas, retired = list(reg["areas"]), list(reg["retired"])
    changes, writes = [], []   # writes: (path, new_text) or ("rename", old_path, new_path)
    history = ""

    def note_writes(old, new):
        for folder in [ctx.pairs, ctx.vault / "Tasks", ctx.problems, *ctx.extra]:
            for p in frontmatter_notes(folder):
                t = replace_area(ps.read(p), old, new)
                if t is not None:
                    writes.append((p, t))
                    changes.append(f"{p}: area {old} → {new}")

    def map_write(old, new, merge):
        if not (ctx.area_map and ctx.area_map.is_file()):
            return
        data = json.loads(ctx.area_map.read_text(encoding="utf-8"))
        entries = data.get("areas", [])
        src = next((e for e in entries if e.get("area") == old), None)
        dst = next((e for e in entries if e.get("area") == new), None)
        if src is None and old not in (data.get("defaults") or {}).values():
            return
        if src is not None and merge and dst is not None:
            for k, v in src.items():
                if isinstance(v, list):
                    dst[k] = dst.get(k, []) + [x for x in v if x not in dst.get(k, [])]
            entries.remove(src)
        elif src is not None:
            src["area"] = new
        for k, v in (data.get("defaults") or {}).items():
            if v == old:
                data["defaults"][k] = new
        writes.append((ctx.area_map, json.dumps(data, ensure_ascii=False, indent=2) + "\n"))
        changes.append(f"{ctx.area_map}: area {old} → {new}")

    def need(name, *, active=True):
        if name not in areas:
            raise ValueError(f"not in the area registry: {name}")
        if active and name in retired:
            raise ValueError(f"area is retired: {name}")

    def fresh(name):
        if not AREA.match(name):
            raise ValueError(f"area names are kebab-case: {name}")
        if name in areas:
            raise ValueError(f"area already exists: {name} (numbers are never reused)")

    if op == "add":
        (name,) = args
        fresh(name)
        areas.append(name)
        changes.append(f"registry: add {name} as number {len(areas)}")
        history = f"add {name} (number {len(areas)})"
    elif op == "rename":
        old, new = args
        need(old)
        fresh(new)
        areas[areas.index(old)] = new
        changes.append(f"registry: number {areas.index(new) + 1} {old} → {new}")
        note_writes(old, new)
        map_write(old, new, merge=False)
        if ctx.area_notes and (ctx.area_notes / f"{old}.md").is_file():
            src, dst = ctx.area_notes / f"{old}.md", ctx.area_notes / f"{new}.md"
            if dst.exists():
                raise ValueError(f"{dst} already exists")
            t = ps.read(src)
            t = re.sub(rf"^title: {re.escape(old)}$", f"title: {new}", t, count=1, flags=re.M)
            t = re.sub(rf"^# {re.escape(old)}$", f"# {new}", t, count=1, flags=re.M)
            t = t.replace(json.dumps(old), json.dumps(new))
            writes.append(("rename", src, dst, replace_area(t, old, new) or t))
            changes.append(f"{src} → {dst.name}")
        history = f"rename {old} → {new} (number {areas.index(new) + 1} kept)"
    elif op == "merge":
        old, new = args
        need(old)
        need(new)
        if old == new:
            raise ValueError("merge needs two different areas")
        retired.append(old)
        changes.append(f"registry: retire {old}, its pairs and tasks move to {new}")
        note_writes(old, new)
        map_write(old, new, merge=True)
        if ctx.area_notes and (ctx.area_notes / f"{old}.md").is_file():
            changes.append(f"{ctx.area_notes / f'{old}.md'}: kept for history; move its milestones by hand")
        history = f"merge {old} into {new} ({old} retired, number kept)"
    elif op == "retire":
        (name,) = args
        need(name)
        left = [p["id"] for p in ps.all_pairs(ctx.pairs) if p["area"] == name]
        if left:
            raise ValueError(f"{name} still has pairs ({', '.join(left)}): merge or move them first")
        retired.append(name)
        changes.append(f"registry: retire {name}")
        history = f"retire {name}"
    elif op == "move":
        pair, new = args
        need(new)
        path = ps.resolve(ctx.pairs, pair)
        old = ps.load(path)["area"]
        if old == new:
            raise ValueError(f"{path.stem} is already in {new}")
        t = replace_area(ps.read(path), old, new) if old else set_key(ps.read(path), "area", [new], scalar=True)
        writes.append((path, t))
        changes.append(f"{path}: area {old or 'none'} → {new}")
        history = f"move {path.stem} from {old or 'no area'} to {new}"
    else:
        raise ValueError(f"unknown area operation: {op}")

    if op != "move":
        text = reg["text"]
        if not text:
            raise ValueError(f"no area registry at {ctx.registry}")
        text = set_key(set_key(text, "areas", areas), "retired", retired)
        hist = get_list(text, "history") + [f"{day} {history}"]
        writes.insert(0, (ctx.registry, set_key(text, "history", hist)))
    else:
        text = reg["text"]
        if text:
            writes.insert(0, (ctx.registry, set_key(text, "history", get_list(text, "history") + [f"{day} {history}"])))
    if apply:
        for w in writes:
            if w[0] == "rename":
                _, src, dst, t = w
                dst.write_text(t, encoding="utf-8")
                src.unlink()
            else:
                Path(w[0]).write_text(w[1], encoding="utf-8")
        for f in all_problems(ctx):
            if op in ("rename", "merge") and (args[0] in f["areas"] or args[1] in f["areas"]) or \
                    op == "retire" and args[0] in f["areas"]:
                append_entry(f["path"], "## History", "history", history, day)
    return {"history": f"{day} {history}", "changes": changes, "applied": apply}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--daily-vault")
    ap.add_argument("--config", default=str(ps.SKILL_DIR / "local.config.md"))
    ap.add_argument("--date", default=date.today().isoformat())
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("map")
    n = sub.add_parser("new")
    n.add_argument("--statement", required=True)
    n.add_argument("--areas", required=True)
    n.add_argument("--who", default="")
    n.add_argument("--slug")
    n.add_argument("--active", action="store_true")
    s = sub.add_parser("status")
    s.add_argument("problem")
    s.add_argument("status", choices=STATUSES)
    a = sub.add_parser("areas")
    a.add_argument("problem")
    a.add_argument("--add", default="")
    a.add_argument("--remove", default="")
    e = sub.add_parser("add")
    e.add_argument("problem")
    e.add_argument("record", choices=("evidence", "question"))
    e.add_argument("text")
    o = sub.add_parser("outline")
    o.add_argument("problem")
    sub.add_parser("opportunities")
    fo = sub.add_parser("focus")
    fo.add_argument("problem")
    ga = sub.add_parser("gate")
    ga.add_argument("problem")
    ga.add_argument("gate", type=int, choices=(1, 2, 3, 4))
    ga.add_argument("verdict", choices=("go", "park", "kill"))
    ga.add_argument("--reason", required=True)
    ga.add_argument("--kill-if", default="")
    ga.add_argument("--recheck", default="")
    ga.add_argument("--override", action="store_true")
    ar = sub.add_parser("area")
    ar.add_argument("op", choices=("add", "rename", "merge", "retire"))
    ar.add_argument("names", nargs="+")
    ar.add_argument("--apply", action="store_true")
    mv = sub.add_parser("move")
    mv.add_argument("pair")
    mv.add_argument("area")
    mv.add_argument("--apply", action="store_true")
    a_ = ap.parse_args(argv)
    vault = a_.daily_vault or read_config_key("DAILY_VAULT", a_.config)
    if not vault:
        print(json.dumps({"error": "DAILY_VAULT not set"}))
        return 2
    ctx = Ctx(vault, a_.config)
    split = lambda s: [x.strip() for x in s.split(",") if x.strip()]
    try:
        if a_.cmd == "map":
            out = build_map(ctx)
        elif a_.cmd == "new":
            p = new_problem(ctx, a_.statement, split(a_.areas), a_.date, a_.who, a_.slug, a_.active)
            out = {"problem": p.stem, "link": f"[[{p.stem}]]", "path": str(p)}
        elif a_.cmd == "opportunities":
            out = opportunities(ctx, a_.date)
        elif a_.cmd == "focus":
            set_focus(ctx, None if a_.problem == "none" else resolve_problem(ctx, a_.problem), a_.date)
            out = opportunities(ctx, a_.date)
        elif a_.cmd == "gate":
            decide_gate(ctx, resolve_problem(ctx, a_.problem), a_.gate, a_.verdict, a_.reason, a_.date,
                        a_.kill_if, a_.recheck, a_.override)
            out = opportunities(ctx, a_.date)
        elif a_.cmd == "outline":
            print(outline(ctx, resolve_problem(ctx, a_.problem)))
            return 0
        elif a_.cmd == "area":
            want = {"add": 1, "rename": 2, "merge": 2, "retire": 1}[a_.op]
            if len(a_.names) != want:
                raise ValueError(f"area {a_.op} takes {want} name(s)")
            out = area_change(ctx, a_.op, a_.names, a_.date, a_.apply)
        elif a_.cmd == "move":
            out = area_change(ctx, "move", [a_.pair, a_.area], a_.date, a_.apply)
        else:
            p = resolve_problem(ctx, a_.problem)
            if a_.cmd == "status":
                set_status(ctx, p, a_.status, a_.date)
            elif a_.cmd == "areas":
                set_areas(ctx, p, split(a_.add), split(a_.remove), a_.date)
            else:
                heading = "## Evidence" if a_.record == "evidence" else "## Open questions"
                append_entry(p, heading, a_.record, a_.text, a_.date)
            out = load_problem(p)
    except (OSError, ValueError) as err:
        print(json.dumps({"error": str(err)}, ensure_ascii=False))
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
