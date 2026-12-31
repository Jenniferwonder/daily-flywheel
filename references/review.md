# Mode: review (close yesterday)

Closes out **yesterday** before any morning planning. Owns the daily problem + solution reflection (the only required step), publish-link sync + post mirror, feedback capture, ladder checkmarks, and optional focus tweaks on the objective note.

**Every question in this mode is skippable** (`skip` / `跳过`) **except** yesterday's problem + solution pair. Skipped items are simply not written; they never block `reviewed`.

User-facing strings: `references/i18n.md` keys under `## review` for `UI_LANG`.

Task parts (`## Outcomes`, `## Review`, frontmatter, …) are named by their single-file place; when `scripts/task_paths.py` says `two-file`, use the map in `conventions.md` **Task layout**.

Read, in this order:

1. `local.config.md` (vault paths, `PUBLISH_SLOTS`)
2. Yesterday's daily note — resolve the **main task** from `## Actions` (`- 任务：[[...]]`). If that line is missing, there is no yesterday task: show `review.no_yesterday_task`, skip every task-related step, and still run Step 1 item 1 + Step 1b (the problem + solution pair). If the daily note itself is missing, Step 1b creates a minimal one.
3. That task file (frontmatter + `## Actions` / `## Outcomes` / `## Review`)
4. `{{DAILY_VAULT}}\{{OBJECTIVE_FILE}}` — ladders, immutable Baseline, `## Latest Snapshot` (create section if missing), `## This Week` / `## This Month`
5. Optionally yesterday's export-path article frontmatter under `{{NOTES_VAULT}}\ai\insights-to-share\` (filenames / YAML only)

**Privacy hard rule:** thresholds, counters, account names, and ladder cell text live only in the vault objective note (and gitignored local configs). Never copy those values into this repository, chat summaries destined for PRs, or example files. In chat, prefer “阶梯第 N 格已勾” over repeating raw totals when a screen-share risk exists.

**Daily note writes (minimal):** do **not** copy Review prose into the daily. If yesterday's daily `## Actions` still has `- [ ]` / `- [x]` checkbox lines (legacy duplicate of the task), **strip those lines** and leave header aggregation only — optionally keep/add `待办：只在任务卡…`. Do not rewrite week/month mirror Focus here — `df plan` Step 0c still owns mirrors after any objective edit.

## Pair notes, status and sync (before Step 1)

1. `python3 -I scripts/pair_depth.py --check`; report only what it finds.
1b. **A Done task is a try.** For each `--check` line "`<pair>`: task `<task>` is Done but the pair has no tried record", run `python3 -I scripts/pair_store.py add <pair> tried "<task title> (task Done) → ?" --date <task DateDone, else yesterday>` without asking (the task title from its `title` / `source_title`, else the file name). Report it in one line: how many pairs got a try. The pair is now level 2; `→ ?` never reaches level 3 and is not "a record gained" for the close or `--since` (`pairs.md` Records).
2. **Task status** (`To Do`, `In Progress`, `Done`). When `scripts/work_block.py` prints `on` (part-time workday), first sync Jira status. Otherwise, for linked tasks with activity yesterday (ticked items, a `## Progress` line, a merged PR) or `In Progress` and idle 7 days, propose a status with the reason (`review.status`); change only what the user picks.
3. **Work scope:** part-time workdays include Jira sprint and backlog tickets (mine or unassigned) and their pairs. Full-time: only career, content and their pairs; no Jira.

The one question block also carries, after item 1, each skippable: `review.unshared` (one line per pair not shared or new since last share, changed first, with level and next step); `review.tried` (one line per pair with `result_pending` in `pair_depth.py`; an answer is a new `tried` line `<task title> → <result> [note]`, the `→ ?` line stays as history); `review.solution_draft` for a pair with a working try and no solution; one `review.deepen` (`pair_depth.py --suggest`, question from `deepen.md`); `review.replies` (a reply is `evidence` `(others)` or `proven`). Write answers with `pair_store.py`. The close lists the pairs that gained a record and whether the day counted.

## Step −1 — Gap check (silent)

Find the **last closed day**: the most recent daily note before today whose `{{PAIRS_HEADING}}` (or an alias, `conventions.md` **Pairs heading**) has a `pair::` line (or an old problem + solution pair), or a `skipped::`, `merged::` or `gap::` line. Count the missed days between it and today.

- **1–2 missed days:** review as usual. Review the most recent day that has a daily note. If the other missed day also has a daily note, its pair is one more item 1 in the same question block, with its own draft table (`yesterday_work.py --date <that day>`).
- **More than 2 missed days (no backfill, since 2026-12-27):** review none of them. Append one line under `## Review` → `{{PAIRS_HEADING}}` of the most recent daily note before today: `- gap:: <from> – <to>, not backfilled`. `<from>` is the day after the last closed day, and `<to>` is yesterday. Don't write into any other missed note. Report it in one line (`review.gap_line`), then end the review and point to `df plan`, which restarts today. No other review step runs for the gap.
- Never ask the user to review the older days one by one, or to backfill a chain. Notes with an older `skipped:: true` line stay as they are.

## Step 0 — Sync publish links + post mirror (silent)

1. Locate yesterday's article/script from task `## Outcomes` (`终稿路径`) or a shallow `pub-*` / `script-*` directory match (see `conventions.md` scoped scans).
2. Read only frontmatter keys listed in `PUBLISH_SLOTS`.
3. If a URL is non-empty and the task YAML field is empty or a non-URL placeholder: write it into the task, and add `shared` (piece kind · URL) to each pair in its `ps:`.
4. If still empty: note `发布链接: 文章 frontmatter 仍空` under task `## Review` and include a fill-in ask in Step 1. Never invent URLs.
5. **Post mirror** — when `POST_MIRROR_DIR` is set, `deliverable: article`, and a publish URL was **newly** written in step 3 (or supplied in Step 1): run `conventions.md` **Post mirror**. On a privacy-check hit, stop the mirror (not the review), list the hits, and leave a `镜像: 待处理（隐私检查）` line under task `## Review`.

## Step 1 — One question block

**Already harvested:** if yesterday's `{{PAIRS_HEADING}}` (or an alias) already holds at least one `pair::` line, old pair or `merged::` line (written during the day by `df harvest`), item 1 becomes `review.pair_already`: list those pairs (date, area, problem) and ask "add more or done?". `done` (or no answer to item 1) satisfies the required step; any new pair follows the normal item 1 rules below.

Ask once (`review.q_block` for `UI_LANG`), then wait. Item 1 is the problem + solution reflection about **yesterday**, and its drafting, table, reply syntax and area menu all come from `pairs.md`.

**Drafts:** run `python3 -I scripts/yesterday_work.py --date <yesterday>`. It lists the notes worked on that day (`REVIEW_DRAFT_DIRS` plus `{{DAILY_VAULT}}/Tasks`), each with its `title`, `area`, `link`, `link_note` and `evidence` (the note's Goal, Outcome and Request lines). Follow `pairs.md` 1–3 with each row's `evidence` as the source: up to one draft per note. With no drafts, show `review.draft_empty` in place of the table.

**Required:** at least one pair accepted, edited or added. When the reply gives none, ask once more for just that. That ask, `pair.missing`, `pair.similar` and the privacy-hit choice are the only exceptions to the one-turn rule in this mode.

**Work item (part-time workdays only):** run `python3 -I scripts/work_block.py --date <yesterday>`. When it prints `on`, add one item after item 1: list yesterday's work issues (the ones `df plan` listed under `### Work` in yesterday's `## Actions`, or a fresh `WORK_TRACKER_JQL` query when none were listed) and ask the status and next step of each. Write the answers into yesterday's daily note under `## Review` → `### Work`, one line per issue: `- [jira:: <KEY>] [status:: <user's words>] [next:: <user's words>]`. The tracker is only read, never written. When it prints `off` (full-time mode, a weekend, or no `work` block), ask nothing about work.

Every other item ends with `（可跳过）` / `(skippable)`.

Day one / no publishable output: drop items that do not apply rather than forcing “none”.

If `REVIEW_SKIP_ENGAGEMENT` is `true` in `local.config.md`, **drop item 3**（阅读/点赞/评论/转发/关注）. Do not ask. If the user volunteers numbers, still record them on the task. This flag is local; do not copy it into examples. Views of shared pieces are asked only on Sunday, by `df plan` (`plan.q_views`).

## Step 1a — Compare with existing pairs (before writing)

`pairs.md` 1 and 2 compare every draft before it is shown; `pairs.md` 4 compares `new:` pairs and edited problems after the reply, and runs the privacy check.

## Step 1b — Write the problem + solution pair (always)

`pairs.md` 5 (write or merge write), with **yesterday's daily note** as the target, then `pairs.md` 6 (link each row's `link_note` through `ps:`).

## Step 2 — Write task `## Review` (SSOT)

Skip this step when there is no yesterday main task. Otherwise write **only** into yesterday's main task (items the user skipped are simply left out):

- 完成率 / 耗时偏差 / 一句话自评 / `ToImprove::` (two-file: tracking note `## Progress`; each `ToImprove::` becomes an open box in its `## Actions`)
- Feedback numbers verbatim (two-file: content note `## Impact`; first 7 days: say `review.feedback_no_analysis`; no trend argument until day 8+)
- Publish-link notes (if any)
- Prose in `UI_LANG`; keep field labels (`ToImprove::`, etc.) per conventions

Set frontmatter `reviewed: YYYY-MM-DD` to **today** (the day review ran) — **only after Step 1b wrote at least one `pair::` or `merged::` line, or yesterday already held one (`review.pair_already` answered `done`)**. Optionally set `DateReviewed` to the same date if the vault uses that field.

Parent backlog files are **not** required to receive `reviewed`.

## Step 3 — Latest Snapshot + auto ladder

On `{{OBJECTIVE_FILE}}`:

1. Upsert `## Latest Snapshot` with today's date and the absolute counters from Step 1 (columns should match the note's own Baseline shape — do not invent a second schema in this repo).
2. Compute net change against the **immutable** Baseline row in that note.
3. For each unchecked ladder cell in `## Milestones`, if the Snapshot now meets that cell's threshold **as written in the note**, check it `[x]` and add a one-line dated note under the objective `## Review` (or Snapshot footnote). Do not invent new rungs.
4. Never edit Baseline historical rows.

If the user cannot provide counters today, skip Snapshot refresh and ladder checks; still write task Review + `reviewed` so `df plan` can proceed.

## Step 4 — Optional focus optimization (triggered, then confirmed)

**Trigger** (any one). Do not propose every day:

- A ladder cell was newly checked in Step 3
- Completion rate on yesterday's plan was low, or the declared `goalStep` did not move
- No `article` / `script` deliverable shipped yesterday when `## This Week` expected one
- (Only after ≥7 flywheel days with feedback) engagement trend suggests a focus change

**First 7 days** since capability (or objective) `DateStarted`: argue triggers using **controllable process only** (completion, time bias, goalStep movement, pub/script shipped). Do not use like/read/follower *trends* as justification. Auto-checking a ladder when a threshold is met is allowed — that is arithmetic, not trend analysis.

When triggered, present **1–3** direction candidates (lead with `review.opt_prompt`). Table in `UI_LANG` with `goalDim` + `goalStep` + one-line why. Wait for pick **0 / 1 / several**, or keep/none.

On confirmation only:

- Overwrite or amend `## This Week` with the chosen items (dates + deliverables + goalDim/goalStep)
- Amend `## This Month` only when the user explicitly agrees the month focus must change
- **Never** edit `## This Year` in this mode

Then say one line: morning `df plan` will read the updated objective before proposing today.

## Step 5 — Close

Chat summary only: reviewed task link, whether Snapshot/ladders moved, whether This Week changed. No essay.

If the user still needs today's plan, tell them to run `df plan` next (hard-gated on `reviewed`).
