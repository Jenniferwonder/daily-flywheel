# Mode: roots (fundamental problems, areas, book outline)

Triggers: `df roots`, "根问题", "fundamental problems". Also offered once a month: `df plan`'s month-end gate (Step 0b) adds one line, "Run `df roots`?", and runs it only on yes.

`df harvest` records one pair from your work. `df roots` looks **across** pairs: it proposes the few fundamental problems many pairs share, keeps areas pointing at them, and shows each problem's book outline. **It never creates a pair** and writes nothing the user did not accept.

A **fundamental problem** is one many people share, not only you: a cause under several of your pairs, worded so a stranger would recognise it. **An area** is one problem you meet in your own work; several areas can sit under one fundamental problem.

## Config (`local.config.md`)

| Key | Meaning |
|-----|---------|
| `PROBLEMS_DIR` | Folder of fundamental-problem notes, relative to `DAILY_VAULT`. Default `Projects/Scope/Problems` |
| `PROBLEMS_MAX_ACTIVE` | How many problems may be `active` at once. Default 3 |
| `AREA_MAP_FILE` | Optional JSON whose `areas[].area` and `defaults` values name areas (a work-index map); follows renames and merges |
| `AREA_NOTES_DIR` | Optional folder of `<area>.md` notes, relative to `DAILY_VAULT`; renamed with the area |
| `AREA_EXTRA_DIRS` | Optional comma list of folders, relative to `NOTES_VAULT`, whose notes' `area:` follows renames and merges |
| `OPPORTUNITIES_DIR` | Folder of product handbooks, relative to `DAILY_VAULT`. Default `Projects/Scope/Opportunities` (`opportunity.md`) |

## Step 1: read the map

`python3 -I scripts/problem_map.py map` gives every area (fixed number, retired or not, its pairs with level and `why` records, the problems it belongs to), every problem note, the active count and `unplaced` areas (pairs but no problem). Read the pair notes behind any area you are about to propose a change for; read nothing else.

## Step 2: propose, one question turn

Also run `problem_map.py opportunities` (rank, stage, score, next, re-check due; `references/opportunity.md`).

Show at most these five parts, each only when it has something, as numbered rows the user answers with `ok`, an edit, or `skip`:

| Part | Propose | Based on |
|---|---|---|
| Problems | up to 3 new candidate problems: statement, who has it, which areas | `why` records and problems that repeat across areas; quote the pair IDs that show it |
| Status | which problems to make `active`, `parked` or keep as `candidate` (at most `PROBLEMS_MAX_ACTIVE` active) | how many pairs and how much outside evidence each has |
| Areas | add, rename, merge, retire an area, or move a pair to another area | two areas holding the same problem; an area name that names a tool, not a problem; a pair filed under the wrong problem |
| Focus | keep the focus, switch it, or choose a first one, with the current ranking; and a home for each `unplaced` area | rank and score; what is already known about who pays, with links |
| Outline | for each active problem, its gaps: areas with no pair, pairs with no solution, under 3 pieces of evidence from others, open questions | `problem_map.py outline <problem>` |

Rules for proposals:

- Word a problem by who it hurts and what it costs, never by a tool or a fix. One problem, no "and".
- Each proposal names its evidence (pair IDs, or a link the user accepted). With fewer than 2 pairs behind it, say it is a guess.
- Never propose a problem or area name that matches `PRIVACY_DENYLIST`.
- Never invent a market fact. With no link opened, write `not found` / `未取到`.
- You propose; the user decides. Saying nothing is fine when the map shows no shared cause.

## Step 3: apply what was accepted

Run each accepted change, then show the one-line result of each:

| Change | Command |
|---|---|
| new problem | `problem_map.py new --statement "<text>" --areas a,b [--who "<text>"] [--slug <kebab>] [--active]` |
| status | `problem_map.py status <fp-NNNN…> candidate\|active\|parked` |
| problem areas | `problem_map.py areas <fp-NNNN…> --add a --remove b` |
| evidence or open question | `problem_map.py add <fp-NNNN…> evidence\|question "<text>"`; evidence from others is `(others)` with a link, your own `(own)` |
| focus | `problem_map.py focus <fp-NNNN…>` or `focus none` |
| new area | `problem_map.py area add <name> --apply` |
| rename area | `problem_map.py area rename <old> <new>`: show the dry run, then `--apply` |
| merge areas | `problem_map.py area merge <from> <into>`: dry run, then `--apply` |
| retire area | `problem_map.py area retire <name> --apply` (refused while pairs still name it) |
| move a pair | `problem_map.py move <ps-NNNN…> <area> --apply` |

For rename and merge, always show the dry run's file list first and apply only after the user says yes. After any area change, run `WORK_INDEX_CMD` when it is set, so generated dashboards follow.

**History is never lost:** an area keeps its number when renamed; a merged or retired area stays in `retired:`; every applied change is a dated line in the registry's `history:` and in each problem note it touches; problem numbers are never reused and their files never renamed. Pairs are linked by note name, so no link breaks.

## The problem note

`{{PROBLEMS_DIR}}/fp-NNNN-<slug>.md`, created only by `problem_map.py new`:

- any other note made for this problem starts with its number too, `fp-NNNN-<name>.md` (`opportunity.md` **Handbook**)
- frontmatter `statement`, `who`, `status` (`candidate` / `active` / `parked`), `areas`, `DateStarted`
- `## Statement`, `## Who has it`, `## Evidence` (`[evidence:: date：fact · source]`, mostly `(others)`), `## Open questions` (`[question:: …]`)
- `## Decisions`: gate decisions (`[gate:: …]`) and a live view of this problem's row; `focus: true` in the frontmatter of the one focus
- `## Docs`: a live list of every note named `fp-NNNN-…` for this problem, plus notes that link to it
- `## Book outline`: a live view, chapters = areas, sections = their pairs, a pair with no solution marked as a gap
- `## History` (`[history:: …]`)

The vault's fundamental-problems dashboard reads these notes. A book needs no other writing system: the outline plus the pair notes and their published pieces are the draft.

## Closer

One line: how many problems are active, which gap to fill next (a pair to deepen with `df deepen`, or evidence to collect), and that nothing else changed.
