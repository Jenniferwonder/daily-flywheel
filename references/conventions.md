# Conventions

Every path, schema, and constraint the flywheel depends on. Read this before any mode.

This file is the structural contract between the skill and the vault. It describes one concrete working layout rather than an abstract one, because a vague contract produces vague files. If your vault is organised differently, fork this file — that is the intended way to adapt the skill. The keys in `local.config.md` cover locations only, not layout.

Paths below use the placeholders resolved from `local.config.md`: `{{DAILY_VAULT}}`, `{{NOTES_VAULT}}`, `{{OWNER}}`.

## Language

| Key | Where | Role |
|-----|-------|------|
| `LANGUAGE` | `local.config.md` | `zh` \| `en` — **fallback** reply language when the conversation gives no signal (default `zh`) |

User-facing prompt catalog: `references/i18n.md`.

### Reply language (`UI_LANG`) — resolved every turn

Every mode reference that says "for `UI_LANG`" means this value:

1. The language of the user's **current message**, when it contains natural-language words (`df plan 今天想写点短的` → zh; `df plan, keep it short` → en).
2. A bare command (`df plan`, `df review`) or a reply that is only numbers / a choice / a date: the language of the user's **most recent natural-language message** in this conversation.
3. Neither: `LANGUAGE` from `local.config.md` (default `zh`).
4. Mixed text: the language with more words. Embedded terms (a Chinese term in English prose, or the reverse) do not switch it.

`UI_LANG` picks the `i18n.md` variant for every question, table header, gate message, and closer, and it is the language of **agent-written vault prose** (task Review lines, plan headers, objective Review, week/month notes). The user's own words — problem/solution pairs, quoted answers — are written verbatim in whatever language they used. Answers are accepted in either language regardless of `UI_LANG`.

### Article language (`lang`) — resolved by `df ship`

`df ship` always drafts in Chinese (`lang: zh` on the task and the export article). `df final` writes the English counterpart `<final name>.en.md` beside the Chinese final. `df comment` and the post mirror read both.

**Not localized** (schema stability / Dataview / Tasks): `## Actions`, `## Review`, `## Outcomes`, `ToImprove::`, `维度::`, `目标格::`, frontmatter key names, Tasks emoji dates, and fixed path footnotes like `终稿路径` / `配图目录` when already used in the vault. If `UI_LANG` is `en`, agents may add an English gloss in chat but must keep those keys in files.

## Target day (`df ship` / `comment` / `final`)

These three modes operate on a **target day** (the daily note whose `## Actions` to close out), which may differ from the **calendar today** (when the command runs).

**Resolve target day from the trigger phrase:**

| Input | Target day |
|-------|------------|
| omitted / bare `df ship` | calendar today |
| `YYYY-MM-DD` | that date |
| `today` / `今天` | calendar today |
| `yesterday` / `昨天` | calendar today − 1 day |


Examples: `df ship 2026-08-07`, `df ship yesterday`, `df comment yesterday`, `df final 昨天`. Ignore fuzzy weekday phrases; ask for an explicit date instead.

**Path:** find the **target** date's daily note by name (**Daily note** → *Find before create*). Main task = that note's `## Actions` line `- 任务：[[...]]`.

**If the target daily note is missing** (or has no main task link): **stop**. Show `shared.target_missing`. Do **not** create an empty daily note.

**Stamps vs reads:**

| Write | Which date |
|-------|------------|
| Read/edit daily + task files | **target day** |
| Tasks `✅`, task `DateDone` / `DateModified`, `commented` stamp | **calendar today** (honest execution day) |

Always say one line at start: `Target day: YYYY-MM-DD` (`shared.target_announce`).

## The two vaults

| Vault | Placeholder | Role |
|-------|-------------|------|
| Daily | `{{DAILY_VAULT}}` | All flywheel state: daily notes, tasks, projects, output. Everything this skill writes goes here, except the folders named in the next row. |
| Notes | `{{NOTES_VAULT}}` | An existing body of technical notes. **Read-only for this skill**, except `STUDY_CARDS_DIR` and `TASK_NOTES_DIR` when they are set. Used only to avoid recommending a topic already written. Optional — skip dedup if unset. |

## Study mode (optional)

- `df study` writes cards + theme note into `STUDY_CARDS_DIR` (from
  `local.config.md`). This is the **only** write exception to the read-only
  `NOTES_VAULT` rule; everything else about the Notes vault stays read-only.
- `df study` routes by resource type (`book` / `codebase` / `video` /
  `tutorial`): extraction, source tags, question lean, practice slice, and deck
  route follow the type table in `references/deepen.md`. Type omitted → inferred
  from the resource; unknown → ask.
- Card layout: `<STUDY_CARDS_DIR>/cards/<unit-slug>.md` (one file per unit, one
  `###` card per knowledge point) + `<STUDY_CARDS_DIR>/<theme>.md` (theme note
  with Dataview aggregation). See `references/deepen.md`.
- Deck route line at the top of each card file:
  `<STUDY_DECK_PREFIX>::Ch-XX`. Obsidian_to_Anki stamps `<!--ID-->` on sync;
  never hand-write IDs.
- The study day's `te-` task is the day SSOT: questions in Purpose, answers +
  reflection in Outcomes, evaluation in Review. Cards in `STUDY_CARDS_DIR` are
  the distilled output, written only after user confirmation.
- Long units split into multiple cycles; each cycle is its own `te-` task.

## Article gate (ship)

- Article generation is **manual `df ship` only**; no mode auto-triggers it
  (study feeds material, never a draft).
- Before drafting the body, both gates must be confirmed by the user:
  1. **Topic** — brainstormed first (use the `brainstorming` skill when
     available): one sentence + why it is the highest-value finishable piece
     from the day's Actions.
  2. **Outline** — built after topic confirmation (use the `writing-assistant`
     skill when available): spine + chapter list, Why + ≥3 reasons, 3–5
     scenarios, ≤15 chapters.
- Only after both are confirmed may `df ship` write v1. No multi-draft fishing.

## Script gate (ship)

- Script generation is **manual `df ship` only**, same as articles.
- Peek task `deliverable` **before** loading any style file. Empty / not one of
  `article` | `script` | `other` → stop; user edits YAML. No verbal override.
- `script` days read `SCRIPT_STYLE_PATH` + gitignored `script-craft.md` only.
  They must **not** open `local.article.style.md`, `article-craft.md`, or
  `local.article.memory.md`.
- Before drafting spoken lines, both gates must be confirmed:
  1. **Packaging** — 3–5 titles/hooks; topic locked to the task Purpose artifact.
  2. **Outline** — bars from `script-craft.md` (not article-craft): Why / scenes /
     chapters, **plus a shot-type on every chapter**.
- Copy `script-craft.example.md` → `script-craft.md` (gitignored). Never commit
  the working file; never place it under `references/`.
- **Pack export:** every script and its sibling files go in a new folder under
  `SCRIPT_PACK_DIR` (from gitignored `local.config.md`). Copy the **filename
  set** of `SCRIPT_PACK_SAMPLE` (a folder name, not a path):
  `{id}-project.md`, `{id}-script.md`, and later `{id}-script-final.md`,
  `{id}-shot-list.md`, `{id}-editing-checklist.md`,
  `{id}-publishing-checklist.md`, plus `imgs/prompts/` when needed.
  Folder name: `YYMMDD-<slug>`. File id: `YYMM.DD` (e.g. sample `2608.09`).
  `df ship` writes `project` + `script` (v1). `df final` writes `script-final`
  and fills the checklists if still stubs.
- Never put scripts in the notes-vault `insights-to-share` tree.
- Never write absolute disk paths into this repository, examples, or chat.
  Refer to `SCRIPT_PACK_DIR/<folder>` or the pack folder name only.

## Scoped scan commands

Never substitute a broader scan. On a cloud-synced or network drive a depth-2 recursive listing can take ~50 seconds.

```powershell
# Notes already written on the relevant subject (dedup source).
# Point this at the topic subtree you actually write about, not the vault root.
Get-ChildItem -LiteralPath "{{NOTES_VAULT}}\ai" -Recurse -Filter *.md -Name

# Yesterday's publishable articles / scripts (for df review link sync). Shallow.
Get-ChildItem -LiteralPath "{{NOTES_VAULT}}\ai\insights-to-share" -Directory -Filter "pub-*" -Name
Get-ChildItem -LiteralPath "{{NOTES_VAULT}}\ai\insights-to-share" -Directory -Filter "script-*" -Name
# Then read frontmatter of the matched */*.md — not the body.

# Existing and finished tasks (flat, fast)
Get-ChildItem -LiteralPath "{{DAILY_VAULT}}\Tasks\New\Backlog" -Filter *.md -Name
Get-ChildItem -LiteralPath "{{DAILY_VAULT}}\Tasks\New\Completed" -Filter *.md -Name

# Recent daily notes — year / quarter / month / ISO-week tree (on content only)
# Example current week: Daily\2026\2026-Q1\2026-03\2026-W10\
Get-ChildItem -LiteralPath "{{DAILY_VAULT}}\Daily\YYYY" -Directory -Filter "YYYY-Q*" -Name
Get-ChildItem -LiteralPath "{{DAILY_VAULT}}\Daily\YYYY\YYYY-Qn\YYYY-MM\YYYY-Www" -Filter *.md -Name
```

Week folder placement: the **weekly review note** hangs under the month that contains that week's **Monday**. **Daily notes** go under their own month (**Daily note** below), so a week that crosses a month boundary has daily notes in two month folders: to list a week's daily notes, find each date by name rather than listing one folder. Do not create empty month/week review stubs.

Weekly review note: `Daily\YYYY\YYYY-Qn\YYYY-MM\YYYY-Www\YYYY-Www.md`  
Monthly review note: `Daily\YYYY\YYYY-Qn\YYYY-MM\YYYY-MM.md`  
Templates: `Templates\Tp-Daily\tp-Weekly.md`, `Templates\Tp-Daily\tp-Monthly.md`  
`df plan` creates/fills these on ISO Sunday / calendar month-end (see `plan.md` Step 0b). Agent-written week/month notes must be fully rendered — no Templater markers. Daily close-out is `df review` (task SSOT), not `df plan`.

Filenames only. Do not read note bodies from the Notes vault; titles plus the dedup list are enough to tell whether a topic is already covered.

`draft: true` is the default in most templates and is therefore **not** a signal of an unfinished stub. To find real stubs, use `status` (empty or `In Progress`) and file size, not `draft`. Check this assumption against your own vault before relying on any frontmatter field as a signal — a field that is always the same value carries no information.

### `#share` scan (df plan Step 3)

On demand, nothing stored between runs. `NOTES_VAULT`: **all** notes (a tag is deliberate, old tags still count; a full `rg` over ~1.6k notes takes well under a second and returns only matching lines). Daily vault: last 14 days only (problem + solution pairs are recent by nature, and almost all carry `#share` by default). Read only the matched line or section, never whole bodies.

```bash
# POSIX (macOS / Linux)
# A real tag, not `#share` written inside backticks or quotes (documentation).
TAG='(?<![`\w/#"'"'"'])#share\b(?![`\w"'"'"'-])'
rg -n -P --no-heading --glob '*.md' --glob '!.obsidian/**' --glob '!node_modules/**' --glob '!dash-*.md' \
  -e "$TAG" -e '^\s*-\s*share\s*$' -e '^tags:.*\bshare\b' "{{NOTES_VAULT}}"
find "{{DAILY_VAULT}}/Daily" -name '*.md' -mtime -14 -print0 | xargs -0 rg -n -P --no-heading -e "$TAG"
```

```powershell
# Windows
$Tag = '(?<![`\w/#"''])#share\b(?![`\w"''-])'
Get-ChildItem -LiteralPath "{{NOTES_VAULT}}" -Recurse -Filter *.md |
  Where-Object { $_.Name -notlike 'dash-*' } |
  Select-String -Pattern $Tag,'^tags:.*\bshare\b'
Get-ChildItem -LiteralPath "{{DAILY_VAULT}}\Daily" -Recurse -Filter *.md |
  Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-14) } |
  Select-String -Pattern $Tag
```

The pattern skips `#share` inside backticks or quotes and skips dashboard notes. A hit that still sits inside a fenced code block or a long code span is documentation too: discard it when reading the span. Obsidian and Dataview don't count tags inside code either.

## Share tag

Pair notes carry it in frontmatter (`tags: [share]`): include `{{PAIRS_DIR}}` in the `#share` scan.

One manual tag, `#share`, marks material the user is willing to turn into public content. Three scopes:

| Scope | How the user tags it | How the skill reads it |
|-------|----------------------|------------------------|
| One line | `#share` anywhere on a list item or paragraph line | That line only (Dataview also exposes it as list-item `tags`) |
| A section | `#share` at the end of a heading line | From that heading down to the next heading of the same or higher level |
| A whole note | `share` in frontmatter `tags` | Frontmatter + headings first; body sections only when a candidate is chosen |

This is the only exception to "read filenames and frontmatter, never note bodies" (SKILL.md rule 5), and it covers only the tagged span. A tag is permission to consider, not permission to publish: every hit still goes through the privacy check and the evidence rule.

**Dashboards (live, no copy):** each vault shows its own tagged material with Dataview, so nothing is mirrored between vaults and nothing can drift out of sync. The notes vault holds a `dash-work-sharable` note (`FROM #share`: tagged notes at note level, plus tagged list items as rows; tagged headings and paragraph lines show as their note, because Dataview does not index them as rows). The daily vault's problem/solution dashboard links to it with an `obsidian://open?vault=<notes vault name>&file=dash-work-sharable` link. Dataview's docs do not state that a query can read another vault, so never rely on a cross-vault query.

## Privacy check

`PRIVACY_DENYLIST` (gitignored `local.config.md`) is a YAML list of case-insensitive regexes: employer, client and partner names, ticket-key patterns, internal hostnames, anything that must never appear in public text. Run it with `rg -n -i -f <tempfile of patterns> <draft>` (or the equivalent).

- **`df plan` candidates:** a `#share` hit that matches is **not dropped** (work-day pairs are the best raw material). Never quote the matched text; write the candidate in generic terms instead (e.g. "a travel-booking platform", "a ticket", "an internal service"), and say in the row that it was generalized.
- **`df ship` before v1, `df final` Step 1, post mirror:** any hit **stops** that step and lists `line: match` until the user rewrites it.

Never print the denylist itself in chat or commit it.

## Area registry

Every problem + solution pair has an `area::`, and each area has a **fixed number** so the user can pick it from memory. The registry is a note in the daily vault (`PAIR_AREAS_FILE`, default `Daily/ref-ps-pair-areas.md`):

```yaml
areas:            # number = position, 1-based
  - <area-1>
  - <area-2>
retired: []       # names hidden from the menu; they keep their number
```

- **Menu:** active areas in number order (`1. <area> (N pairs)`), then `0. new area: type a name`. `0` never moves.
- **New area:** append it to `areas:` (next number) in the same write as the pair. Never reorder, reuse a number, or delete a line; to retire an area, add its name to `retired:`.
- **First use:** if the note is missing, create it with the areas already found by the `problem::` scan, numbered by first use (oldest pair first), and say so in one line.
- **Write the name, not the number** into `area::`, so pairs stay readable if the registry is ever edited by hand.
- An area name is kebab-case and never matches `PRIVACY_DENYLIST`.

## Pair notes

Pairs live in `{{PAIRS_DIR}}` as `ps-NNNN-<slug>.md` (`pairs.md` **The pair note**). `ps: "[[ps-0001-slug]]"` is the preferred link; block links to old daily-note lines still resolve until migrated.

## Problem link

Every public deliverable answers a real problem someone else also has. The source is a problem + solution pair the user wrote in `df review` (`### 问题与解法` in a daily note), or a `#share` pair.

**Link:** task frontmatter `ps:` holds a wikilink to the **pair** the piece answers, by the pair's block ID (`ps: "[[Daily/…/YYYY-MM-DD#^ps-<area>-YYYYMMDD|YYYY-MM-DD]]"`; a list when several). After a merge, link the merged pair (same ID). A note outside the Daily vault uses the same target as plain text (`ps: "Daily/…/YYYY-MM-DD#^ps-<area>-YYYYMMDD"`). The linked item must hold both `problem::` and `solution::`. A legacy day-level link (`[[YYYY-MM-DD]]`) still passes when that day holds exactly one pair. `scripts/check_pair.py <task.md> [--public]` is the check; the `df-pair-gate` hook runs it before `df ship` / `df final` write `## Outcomes` (when installed; see README).

**Well-defined problem:** the task's `## Problem` section has all six fields, one line each:

| Field | Bar |
|-------|-----|
| 读者 / Reader | A person in a situation, not "everyone" |
| 症状 / Symptom | What they observe, with at least one piece of evidence from the author's own case |
| 代价 / Cost | Why it matters to that reader |
| 根因 / Why | At least one cause (from the pair's `why::`, or added) |
| 解法 / Solution | Solution piece: what the author actually did and the result (`result pending until <date>` only for a draft). Problem piece: what was tried and what is still open |
| 读者收获 / Reader gain | One sentence: what the reader can do after reading. This is the piece's purpose |

**Who writes it:** `df plan` drafts the six fields from the pair and the day's evidence and marks the section `待确认` / `to confirm`. Only the user confirms, by editing the fields and removing the marker. The pair in the daily note stays as the user accepted or wrote it (SKILL.md rule 7b).

For a pair note, `ps: "[[ps-NNNN-slug]]"` needs a problem and a plan, tried, solution or evidence.

**Gate (SKILL.md rule 13b):** `df ship` Step 2b and `df final` Step 1 stop when `ps` is missing, `check_pair.py` rejects the linked pair (a pair note with no problem, or no plan, tried, solution or evidence; an old block-ID pair without `problem::` or `solution::`), any field is empty, or the marker is still there. `df final` also stops while 解法 says the result is pending.

**Public repository:** a public personal project (deliverable `other`, or a repo the task ships) uses the same task fields. Its README opens with Problem (reader, symptom, cost) → Solution → who it is for, written from the six fields, before the repo is made public or tagged for release.

## Post mirror

When `POST_MIRROR_DIR` points at a local clone of a public repository, `df review` Step 0 mirrors each newly published article:

1. Privacy check on the final article (stop the mirror on any hit).
2. Copy to `{{POST_MIRROR_DIR}}/posts/YYYY/YYYY-MM-DD-<slug>.md` (publish date). Frontmatter: `title`, `date`, `lang` (from the task), the publish URL keys that are filled, `canonical: <primary publish URL>`. Body = the final article with local image links replaced by the hosted URLs `df final` already uploaded; drop vault-only syntax (wikilinks → plain text, Dataview blocks removed).
3. Run `python3 {{POST_MIRROR_DIR}}/scripts/build_index.py` to rebuild the README index.
4. `git -C {{POST_MIRROR_DIR}} add posts README.md && git commit -m "post: <slug>" && git push`.
5. One line in chat with the mirrored path. Never mirror a draft that is not final, and never mirror `script` packs.

## Note types

The `type` field classifies every note and drives the Dataview rollups:

| Type | Meaning |
|------|---------|
| `P` | Project — has deliverables and a finish line |
| `T` | Task — a single unit of work, lives under `Tasks/` |
| `O` | Topic hub note — a long-running area with no finish line, e.g. a language or a discipline |
| `S` | Learning resource / reference collection |
| `D` | Concept or specification note |
| `A` | Action or README-style note attached to a project |

The distinction that matters most here is `P` versus `O`: anything with milestones and a completion state is `P`, anything accumulated indefinitely is `O`. Area hub rollup queries typically accept both.

## Dates

- Daily note filename and all date fields: `YYYY-MM-DD`
- Week link: `YYYY-Www` using the **ISO** week number, e.g. 2026-03-05 falls in `[[2026-W10]]`

```powershell
# Resolve today's date and ISO week before writing any file
$d = Get-Date
$d.ToString('yyyy-MM-dd')
"{0}-W{1:D2}" -f $d.Year, [System.Globalization.ISOWeek]::GetWeekOfYear($d)
```

- Sprint field format in this layout is `YY-MM-A`, e.g. `26-03-A`. This is an example of one convention, not a requirement. If a task created this month already uses a different suffix, match it rather than inventing one.

## Daily note

Path for a **new** daily note:

`{{DAILY_VAULT}}\Daily\YYYY\YYYY-Qn\YYYY-MM\GGGG-Www\YYYY-MM-DD.md`

The day's **own** year, quarter and month, plus its ISO week (`GGGG` = ISO week-year). This is exactly the Obsidian Daily notes / Periodic Notes **Date format** `YYYY/YYYY-[Q]Q/YYYY-MM/GGGG-[W]WW/YYYY-MM-DD` with folder `Daily` (`init.md` Step 0b), so Obsidian and the skill open and create the same file. Create intermediate folders as needed. Weekly and monthly review notes keep their own placement (below). Year-level files (`YYYY.md`, `DB-Daily-YYYY.md`) stay in `Daily\YYYY\`.

**Find before create:** older vaults hold daily notes in several layouts (week under Monday's month, a flat `Daily\` root, older year layouts). Always locate a date's note by name first: `find "{{DAILY_VAULT}}/Daily" -name 'YYYY-MM-DD.md'`. One hit: use it. Several hits: use the one that has content (a filled `## Actions` or a `### 问题与解法` item), prefer a year folder, and report the other paths in one line; never write into both. Create a note only when there is no hit. Links to a daily note from frontmatter (`ps:`) use the full path when the name is not unique.

Source template: `{{DAILY_VAULT}}\Templates\Tp-Daily\tp-Daily Plan.md`

If the file already exists, fill its empty sections and leave everything else alone. If it does not, write it fully rendered — every template expression resolved to a literal, none surviving. Rendered shape for 2026-03-05, substituting the real date everywhere:

````markdown
---
title: Daily Plan
tags:
  - Daily
DateStarted: 2026-03-05
DateModified: 2026-03-05
---
# Daily Plan
- Week:: [[2026-W10]]
- Next:: 
- Prev:: [[2026-03-04]] 
- task:: [cpe-<slug>](../../../../../Tasks/New/Backlog/cpe-<slug>.md)
## Tasks
### Due
```tasks
not done
due before in 5 days
sort by due
```
### Todo
```tasks
not done
happens on 2026-03-05 
sort by due
```
### Done
```tasks
done
(done on 2026-03-05)
```

## Actions
_焦点头信息由 `df plan` 写入；待办 checkbox 只在任务卡 `## Actions`，本区不重复（上方 Todo / Done 查询聚合）。_
## Review
_复盘正文、反馈数字、ToImprove 写在当日主任务 `## Review`（`df review`）。本区只做聚合。_

### 问题与解法

```dataview
TABLE reviewed, commented, deliverable, status, goalDim, goalStep
FROM "Tasks/New"
WHERE DateStarted = date(2026-03-05) OR DateDone = date(2026-03-05)
SORT file.mday DESC
```

### ✍️New Notes

```dataview
TABLE title, DateStarted, status
WHERE DateStarted = date(2026-03-05)     
SORT file.mday DESC
```
### ✅ Tasks Done
```dataview
TABLE title, DateStarted, status
WHERE DateDone = date(2026-03-05)     
SORT file.mday DESC
```
### 📝Modified Notes

```dataview
TABLE title, DateStarted, status
WHERE file.cday != date(2026-03-05) AND DateModified = date(2026-03-05)
SORT modified ASC
```
````

In the two-file layout (**Task layout**), the `问题与解法` query reads `FROM "Tasks/New" OR "<TASK_INDEX_DIR>"`.

The flywheel writes into `## Actions` (**plan headers only**). Checkbox todos live **only** on the task file `## Actions` (its tracking note, **Task layout**); the daily note must not duplicate them (Tasks Todo/Done queries already aggregate by date). `## Review` is **Dataview-first**: `df review` does not copy prose into the daily note. **One exception:** `### 问题与解法` holds the day's problem + solution pairs, written by the next morning's `df review` (`review.md` Step 1b), or during the day by `df harvest` (`harvest.md`, which writes into **today's** note, so the pair's date is the day it was written), as the user accepted, edited or wrote them (`pairs.md`), one list item per pair with bracket inline fields (`[problem:: …] [solution:: …] [why:: …] [prevention:: …] [area:: …]`; problem, solution and area required), ending in ` #share` **by default** and then the pair's block ID ` ^ps-<area>-YYYYMMDD` (`pairs.md` 5) — omitted only for a pair the user explicitly kept private, or a single `- skipped:: true` line for a day closed by the old gap rule, or one `- gap:: <from> – <to>, not backfilled` line for a gap of more than 2 days (`review.md` Step −1), or a `- [merged:: [[…]]]` line when the day's pair was merged into an earlier one (`review.md` Step 1a). `df plan`'s gate reads only this subsection. Keep the Tasks query blocks; they populate themselves.

`## Actions` header lines are the day-level end of the focus cascade:

```markdown
- 今日产出：<one line>
- 任务：[[<task file>]]
- 维度:: `leverage`
- 目标格:: `<ladder cell>`（`{{OBJECTIVE_FILE}}` 本月焦点第 N 条）
- 目标文件：[[<objective note>]]（能力底座 [[<capability note>]]）
- 周/月：[[YYYY-Www]] · [[YYYY-MM]]
- 时间预算：2 小时（硬上限）  ← full-time；part-time 写「晚间 build 1.5h（WEEKLY_CAPACITY）」或「今日临时改为 1h」
- 待办：只在任务卡 `## Actions`；本区不重复 checkbox
```

**Every task is linked from its daily note (required).** Whenever a mode creates a task file for a day, or plans an existing one onto a day, it writes a `- task:: [<task file name>](<relative path>)` line into **that day's** daily note, in the top header list right after `- Prev::` and before `## Tasks` (see the shape above), in the same step. The link is a Markdown link whose path is relative to the daily note's folder: `../../../../../Tasks/New/Backlog/<file>.md` for the `Daily/YYYY/YYYY-Qn/YYYY-MM/YYYY-Www/` layout. One `- task::` line per task; several tasks on one day mean several lines (Dataview reads repeated keys as a list). If the daily note is missing, create it first (fully rendered, shape above). A task reused across days (the week's main piece over several `build` blocks) gets a `- task::` line on each day it is planned on. Never leave a task file with no daily note pointing at it; the task file itself needs no link back. Separately, `## Actions` keeps exactly one `- 任务：[[...]]` line for the day's **main** task, which `df review` / `ship` / `comment` / `final` read.

`维度::` and `目标格::` use Dataview inline-field syntax on purpose, so a day can be rolled up by dimension later. They must match the task file's `goalDim` / `goalStep` exactly.

**Files can be truncated by something outside this skill.** Observed once during development: a set of files across both the vault and the skill directory were touched in the same instant and several were left at 0 bytes, including two reference files and two task files. Tracked files were recovered with `git checkout --`; untracked ones were unrecoverable and had to be rewritten. Practical consequence: commit skill edits soon after making them, and treat a 0-byte read of a file you just wrote as external truncation rather than your own error.

**Writing about template syntax inside a vault file.** An article or note that needs to discuss template placeholders cannot contain a bare open-marker, even inside backticks. Observed twice during development: the sequence was silently deleted on one write and auto-closed into an empty pair on the next. The responsible plugin was not isolated — Linter and Templater are both plausible. Refer to it as 占位符 / placeholder in prose rather than reproducing the literal syntax.

**A live Obsidian instance rewrites agent edits.** Linter strips trailing whitespace after empty YAML values; `update-time-on-edit` rewrites `DateModified`. A one-line change can show up as a twenty-line diff. This is normal, not corruption.

## Task layout (one file or two)

A task has a **tracking note** (what is its state, what is next) and a **content note** (why, sources, outcomes, value). By default they are the same file, the task file below. When `TASK_NOTES_DIR` and `TASK_INDEX_DIR` are both set in `local.config.md`, they are two files, usually in two vaults, and no fact is kept in both.

**Resolve paths with the script; never build them by hand:**

```bash
python3 -I scripts/task_paths.py "<task name, wikilink, or path of any of its files>"
```

It prints `layout`, `tracking`, `content`, `template` and which of them exist. In the `single` layout `tracking` and `content` are the same path. A task file that still exists under `Tasks\New` resolves as `single` even when the keys are set, so old and new tasks work side by side.

Every mode names task parts by their single-file place (`task ## Outcomes`, `task ## Review`, "the task frontmatter"). In the `two-file` layout read and write them here instead:

| Single-file place | Two-file place |
|---|---|
| Frontmatter: `status`, `DateDone`, `reviewed`, `commented`, `ps`, `goalDim`, `goalStep`, `deliverable`, `lang`, sprint / points, `PUBLISH_SLOTS` keys | tracking note frontmatter. **Never** write a status or finish date into the content note |
| `## Problem` (six fields) and `## Purpose` | content note `## Problem & goal` → `### Goal` |
| `## Depth brief` | content note `## Problem & goal` → `### Depth brief` |
| `## Reference` | content note `## Ref` (table rows, or bullets under the table) |
| `## Actions` | tracking note `## Actions` |
| `## Outcomes`: frozen v1 of an article or script | tracking note `## Outcomes`, the only copy. It is always the **last** section and runs to the end of the file, because an article has its own `##` headings; insert `## Actions` and `## Progress` text above it. `df final` compares it with the final file, which the content note's `## Ref` links |
| `## Outcomes`: `终稿路径:` / `配图目录:` / repo link | content note `## Ref`, `shipped` row (with its state: working / final / published) |
| `## Outcomes`: any other result | content note `## Results`, under `### <date> <topic>` |
| `## Review`: feedback numbers | content note `## Impact`, `Content:` bullet |
| `## Review`: `ToImprove::` | tracking note `## Actions`, one open checkbox each, starting with `ToImprove::` |
| `## Review`: everything else (completion, elapsed time, self-rating, `comment:` score, pending markers) | tracking note `## Progress`, one line per entry: `- YYYY-MM-DD: <text>` |

Create a missing section in place. Links to a task (`- task::`, `- 任务：[[…]]`) point at its **tracking note**.

**New task in the two-file layout:** name it `<TASK_NOTE_PREFIX><prefix>-<slug>`. (1) Copy `template` to `content` (when it is empty, create the sections in the table) and fill it. (2) Run `WORK_INDEX_CMD` when set; it may create the tracking note. (3) If the tracking note still does not exist, create it with the frontmatter below and `## Actions` / `## Progress`. (4) Fill its frontmatter and actions. A key that `WORK_INDEX_CMD` syncs from the content note (such as `area`) is set in the content note only.

## Task file

The single-file layout. For two files, see **Task layout** above.

Path: `{{DAILY_VAULT}}\Tasks\New\Backlog\<prefix>-<slug>.md`
Source template: `{{DAILY_VAULT}}\Templates\tp-task.md`

Prefixes: `cpe-` for a content deliverable, `te-` for technical learning, `pm-` for workflow or meta work. One task file per day's deliverable.

Frontmatter, in this field order (this is the order Obsidian Linter normalizes to, so matching it avoids churn):

```yaml
---
category: AI
tags:
  - AI
  - Content-Making
DateReviewed: 
reviewed: 
commented: 
difficulty: 
comment: 
draft: true
# one empty key per name in PUBLISH_SLOTS (local.config.md), e.g.:
pub_a: 
pub_b: 
pub_c: 
title: cpe-<slug>
owner: {{OWNER}}
type: T
project: CPE
goalDim: <dimension from 维度字典>
goalStep: <ladder cell, copied verbatim>
deliverable: article
ps:                  # wikilink to the source pair by block ID, e.g. "[[Daily/…/2026-03-04#^ps-time-management-20260304|2026-03-04]]"
area:                # area(s) of the linked pair(s), kebab-case from the area registry; set by df done
kind: task
lang:                # zh | en — set by df ship (article / script body language)
blockedBy: 
sprint: 26-03-A
points: 
priority: 
DateStarted: 2026-03-05
DateDone: 
DateModified: 2026-03-05
status: In Progress
PointsDone: ""
---

# cpe-<slug>

## Problem
## Purpose
## Reference

## Actions

## Outcomes

## Review
```

Field notes:

- `status` is one of three plain-text values: `To Do`, `In Progress`, `Done`. Never add an emoji or another word.
- `tags` drives every Dataview rollup. Tag with the subject area to surface under that area's hub note; tag with the content-publishing area to surface under the publishing project. A daily deliverable usually wants both.
- `category` and `project` are matched by the same Dataview queries.
- `DateStarted` set to today makes the task appear in the daily note's "New Notes" table.
- `DateDone` set on completion makes it appear in "Tasks Done" and lets the weekly and monthly rollups count it.
- Publish URL keys are whatever `PUBLISH_SLOTS` lists in `local.config.md`. Leave each empty until published, then store the URL. Never hardcode slot names into this repository.
- **`goalDim` is a hard gate.** It must be one of the dimensions the user declared in the `## 维度字典` section of `{{OBJECTIVE_FILE}}` — typically one or two result dimensions plus `leverage` (makes results cheaper or faster) and `capability` (the skill base). This repository does not define the result dimensions; read them from the note. Refuse to create a task file without a valid value.
- **`goalStep` names the exact ladder cell or month-focus item** it advances, copied verbatim from the objective note. It must contain a number, a date, or a named artifact. A slogan or uncheckable phrase with no number/date/artifact is treated as missing: ask the user which cell, do not invent one.
- **`deliverable`**: `article` | `script` | `research` | `other`. Set by `df plan`. `research` is a product-track handbook doc (`opportunity.md`). Drives whether `df final` illustrates (`article`) or skips images (`script`). Prefer `article`/`script` every day.
- **`ps`**: required for every `deliverable` (`article`, `script`, `other`); see **Problem link**. Set by `df plan`; `df done` adds the pair a finished piece of work answers, and `df review` / `df harvest` add each accepted pair to the notes it was drafted from (a req note's link goes on its `-idx` note); a list when several.
- **`area`**: optional; the area name(s) of the pair(s) in `ps:` (or the area picked when no pair exists yet), so tasks can be counted by area. Set by `df done` (`references/done.md`); a list when several.
- **`kind`**: `task` for every task note (template default); lets one work index group task notes with other work notes.
- **`reviewed`**: date string set by `df review` when yesterday's close-out is written. Empty → `df plan` hard-stops. Value is the day review ran.
- **`commented`**: date string set by a successful `df comment`. Optional; does not gate `df final`.

Section usage: `## Problem` is the six-field problem definition (**Problem link**); `## Purpose` is why this deliverable is worth today; `## Reference` is the curated learning resources and prior art; `## Actions` is the checkbox plan; `## Outcomes` holds the frozen v1 draft (+ path footnotes); `## Review` is the **SSOT** for feedback numbers, completion retro, and `ToImprove::` (written by `df review`; critique pointer may be appended by `df comment`).

## Tasks plugin syntax

Checkboxes only mean something to the Tasks plugin with its emoji fields. The daily note's Todo block queries `happens on <date>`, which matches start, scheduled, or due — so every action item needs a start date to show up:

```markdown
- [ ] 拆解 RAG 分块策略并写成对比表 🛫 2026-03-05
- [x] 跑通最小 demo 🛫 2026-03-05 ✅ 2026-03-05
```

Use `🛫` for start date and `✅` for completion date. Add `📅` for a due date only when the item genuinely has a deadline.

## Article config (ship + final)

Private files in the skill directory (gitignored, never committed):

| File | Role |
|------|------|
| `local.article.config.md` | Voice, 禁区, 术语降维, audience, export paths, illustration budget |
| `local.article.style.md` | Distilled house style for `df ship` (not long sample essays) |
| `local.article.memory.md` | Incremental executable rewrite rules from v1→final (`df ship` + `df final`); no 7-rule cap; skip dup/contradict |
| `local.hot-topics.md` (or `HOT_TOPICS_FILE`) | URL-backed last-7-day topics for `df plan` |
| `script-craft.md` (`SCRIPT_CRAFT_PATH`) | Script outline bars (`df ship` when `deliverable: script`); gitignored |
| `SCRIPT_STYLE_PATH` (in `local.config.md`) | Distilled video style for script days only |
| `SCRIPT_PACK_DIR` / `SCRIPT_PACK_SAMPLE` | Video pack root + sample **folder name**; OS path stays in gitignored config only |

Copy `local.article.config.example.md` to create the real config. Article ship/final
refuse if the file or its required keys are missing. Publish URLs belong in the
task frontmatter keys listed by `PUBLISH_SLOTS`, synced by `df review` from article
YAML — never hardcode real URLs into this repository.

## Objective files (two layers)

### North-star objective (`type: O`)

The result ladders and the year→month→week focus live here:

`{{DAILY_VAULT}}\{{OBJECTIVE_FILE}}`

```yaml
---
title: <objective slug>
type: O
project: <Project-Name>
category: <Area>
tags:
  - <area tag>
  - <publishing tag>
DateStarted: YYYY-MM-DD
status: In Progress
---
```

Required body sections: `## Purpose`, `## 维度字典`, `## 验收口径`, `## Milestones` (one ladder per result dimension), `## This Year`, `## This Month`, `## This Week`, an immutable **Baseline** table, and a rolling **`## Latest Snapshot`** table (same shape as Baseline; overwritten by `df review`).

The dimensions, their ladder thresholds, the counters, and the accounts or sources behind them are all **defined by the user in this note** and read at runtime. This repository never hardcodes them. When a ladder sums several sources, the note's baseline table is the authoritative list — do not keep a second copy in the config or in skill reference files.

`df plan` overwrites `## This Week` on ISO Sunday and `## This Month` on calendar month-end. `df review` may also amend `## This Week` (and rarely `## This Month`) after an explicit user confirmation on an optimization candidate. `## This Year` is set at bootstrap / yearly review only. `df review` auto-checks ladder boxes when Latest Snapshot meets a cell's threshold as written in the note.

### Capability sub-project (`type: P`)

Engineering / flywheel milestones, Skill Profile, Covered Topics, Open Questions:

`{{DAILY_VAULT}}\{{CAPABILITY_FILE}}`

Parent link back to the objective note. No `This Year/Month/Week` here (single source on the O note). Day 7 checkpoint still uses this file's `DateStarted`. When `CAPABILITY_FILE` is blank, keep these sections on the objective note instead of inventing a second file.

These two files are the only project-scope state the flywheel maintains outside the daily and task rhythm.

### Focus cascade (year → month → week → day)

The objective note is the **single source** of focus. Month and week notes carry a mirror, never an independent plan:

| File | Mirror section | Written by |
|------|----------------|------------|
| `Daily\YYYY\YYYY-Qn\YYYY-MM\YYYY-MM.md` | `## Focus · 本月焦点` + `## 月末分项快照` | `df plan` from `## This Month` |
| `...\YYYY-Www\YYYY-Www.md` | `## Focus · 本周焦点` + `## 分项快照` | `df plan` from `## This Week` |
| today's daily note | `## Actions` header lines (`维度::` / `目标格::`) | `df plan` Step 7 |

Rules:

- Month and week notes are created **as soon as they are needed for the mirror**, not only on review day. A mid-month note has an empty `Review` and a filled `Focus`.
- The mirror table repeats `goalDim` + `goalStep` per row so a day's candidate can be traced upward without opening the objective.
- If a mirror disagrees with the objective note, the objective wins and the mirror is overwritten. Never edit focus in a mirror only.
- Counters appear in: immutable Baseline on the objective, rolling `## Latest Snapshot` on the objective (daily via `df review`), plus week/month snapshot mirrors. Net growth is always computed against Baseline. Never paste real totals into this repository.
- Mode map: `df mode` (time mode / capacity, config only) · `df review` (yesterday's problem + solution, task SSOT + Snapshot/ladders, post mirror) → `df plan` (today) → `df ship` (v1 draft) → optional `df comment` → `df final` (images/calibrate/handoff).

## Related existing structures

- Older project or publishing notes under `Projects/Scope/` may still exist; flywheel planning reads `{{OBJECTIVE_FILE}}` + `{{CAPABILITY_FILE}}` only.
- `Kanban/kb-tasks.md` — the board. Adding a task file does not add it to the board; the user drags it there, or the skill appends a link under the matching column when asked.
- Per-channel export converters and paste targets live in `local.article.config.md` under `publish_export` (gitignored). `df final` reads that block for handoff; this repository does not name any channel or converter.
