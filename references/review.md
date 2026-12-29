# Mode: review (close yesterday)

Closes out **yesterday** before any morning planning. Owns the daily problem + solution reflection (the only required step), publish-link sync + post mirror, feedback capture, ladder checkmarks, and optional focus tweaks on the objective note.

**Every question in this mode is skippable** (`skip` / `跳过`) **except** yesterday's problem + solution pair. Skipped items are simply not written; they never block `reviewed`.

User-facing strings: `references/i18n.md` keys under `## review` for `UI_LANG`.

Read, in this order:

1. `local.config.md` (vault paths, `PUBLISH_SLOTS`)
2. Yesterday's daily note — resolve the **main task** from `## Actions` (`- 任务：[[...]]`). If that line is missing, there is no yesterday task: show `review.no_yesterday_task`, skip every task-related step, and still run Step 1 item 1 + Step 1b (the problem + solution pair). If the daily note itself is missing, Step 1b creates a minimal one.
3. That task file (frontmatter + `## Actions` / `## Outcomes` / `## Review`)
4. `{{DAILY_VAULT}}\{{OBJECTIVE_FILE}}` — ladders, immutable Baseline, `## Latest Snapshot` (create section if missing), `## This Week` / `## This Month`
5. Optionally yesterday's export-path article frontmatter under `{{NOTES_VAULT}}\ai\insights-to-share\` (filenames / YAML only)

**Privacy hard rule:** thresholds, counters, account names, and ladder cell text live only in the vault objective note (and gitignored local configs). Never copy those values into this repository, chat summaries destined for PRs, or example files. In chat, prefer “阶梯第 N 格已勾” over repeating raw totals when a screen-share risk exists.

**Daily note writes (minimal):** do **not** copy Review prose into the daily. If yesterday's daily `## Actions` still has `- [ ]` / `- [x]` checkbox lines (legacy duplicate of the task), **strip those lines** and leave header aggregation only — optionally keep/add `待办：只在任务卡…`. Do not rewrite week/month mirror Focus here — `df plan` Step 0c still owns mirrors after any objective edit.

## Step −1 — Gap check (silent)

Find the **last closed day**: the most recent daily note before today whose `### 问题与解法` has a problem + solution pair, or a `skipped::`, `merged::` or `gap::` line. Count the missed days between it and today.

- **1–2 missed days:** review as usual. Review the most recent day that has a daily note. If the other missed day also has a daily note, its pair is one more item 1 in the same question block, with its own draft table (`yesterday_work.py --date <that day>`).
- **More than 2 missed days (no backfill, since 2026-12-27):** review none of them. Append one line under `## Review` → `### 问题与解法` of the most recent daily note before today: `- gap:: <from> – <to>, not backfilled`. `<from>` is the day after the last closed day, and `<to>` is yesterday. Don't write into any other missed note. Report it in one line (`review.gap_line`), then end the review and point to `df plan`, which restarts today. No other review step runs for the gap.
- Never ask the user to review the older days one by one, or to backfill a chain. Notes with an older `skipped:: true` line stay as they are.

## Step 0 — Sync publish links + post mirror (silent)

1. Locate yesterday's article/script from task `## Outcomes` (`终稿路径`) or a shallow `pub-*` / `script-*` directory match (see `conventions.md` scoped scans).
2. Read only frontmatter keys listed in `PUBLISH_SLOTS`.
3. If a URL is non-empty and the task YAML field is empty or a non-URL placeholder: write it into the task.
4. If still empty: note `发布链接: 文章 frontmatter 仍空` under task `## Review` and include a fill-in ask in Step 1. Never invent URLs.
5. **Post mirror** — when `POST_MIRROR_DIR` is set, `deliverable: article`, and a publish URL was **newly** written in step 3 (or supplied in Step 1): run `conventions.md` **Post mirror**. On a privacy-check hit, stop the mirror (not the review), list the hits, and leave a `镜像: 待处理（隐私检查）` line under task `## Review`.

## Step 1 — One question block

**Already harvested:** if yesterday's `### 问题与解法` already holds at least one pair or `merged::` line (written during the day by `df harvest`), item 1 becomes `review.pair_already`: list those pairs (date, area, problem) and ask "add more or done?". `done` (or no answer to item 1) satisfies the required step; any new pair follows the normal item 1 rules below.

Ask once (`review.q_block` for `UI_LANG`), then wait. Item 1 is the problem + solution reflection about **yesterday**: four prompts, where problem and solution are required and why / prevention are optional.

**Draft table (since 2026-12-29):** before asking, run `python3 -I scripts/yesterday_work.py --date <yesterday>`. It lists the notes worked on that day (`REVIEW_DRAFT_DIRS` plus `{{DAILY_VAULT}}/Tasks`), each with its `title`, `area` and `evidence`. For **each row, draft one generalized pair** that is worth something to the user, a person, rather than to the agent:
- **Build it from the note's goal**, the `Goal`, `Outcome` and `Request` lines in `evidence`: why the user started this work. Never build it from implementation detail or the agent's own lessons (test runners, parsers, reserved words, hook names); the script leaves those out on purpose.
- **problem** is the situation that cost the user time, clarity or confidence before this work, in plain words a reader with the same problem would recognize (e.g. "I can't see in one place what is open, done, and when", not "checkboxes live in two vaults"). Generalize: name the pattern, not the ticket, file or field.
- **solution** is what the user now has or can do, the Outcome in plain words (e.g. "one view answers what's open and done; reference notes hold only knowledge"), not how it was built. A note that isn't Done yet gets a solution phrased as the plan ("plan: …").
- No file names, field names, commands or tool names in either field, unless the user's own goal line uses them as the point of the work.
- Use only what the row's `evidence` says: never invent a cause, a result or a number. Leave why / prevention empty unless a goal line states them.
- **area** comes from the row's `area` when it is in the registry, else the closest registry area by the problem it names.
Render the rows with `review.draft_table` in `{draft_table}` (one short line per cell). Two rows whose drafts describe the same problem become one row that keeps **all** their notes. The Notes cell holds each row note's wikilink, `[[<link>]]` (the script's `link`; the note name when `link` is empty), so you can open the note before you accept. With no rows, show `review.draft_empty` instead.

**Parse the reply** item by item (one per line or `;`-separated): `<n> ok` takes draft `n` as is; `<n> edit: <fields>` replaces only the fields written (`a` problem, `b` why, `c` solution, `d` prevention, `e` area number) and keeps the rest of the draft; `<n> skip` drops it; `new: a … c … e <n>` is a pair in the user's own words, as before (`new <n>: …` also links it to row `n`'s notes); a free-text reply with no row number is a `new:` pair. A row the reply doesn't mention counts as skip. **Only `ok`, `edit` and `new` pairs go on** to Step 1a and Step 1b; they are written like any other pair (no draft marker; an accepted draft is the user's pair). If nothing is accepted, edited or added, or a `new:` pair lacks a problem or a solution, ask once more for just that part (one short follow-up is allowed here). The Step 1a merge question is the only other follow-up; these two are the only exceptions to the one-turn rule in this mode. **Area** (prompt e) is required too. Before asking, build the **numbered area menu** from the area registry (`conventions.md` **Area registry**): active areas with their **fixed** numbers in number order, each with its pair count from the Step 1a scan, then `0. 新领域 / new area: type a name`. Each draft row shows its preselected area number; a `new:` pair gets the likely one from the user's own words as its default. The user changes an area with `e <number>` inside that item (`2 edit: e 3`, `new: … e 4`) or `e 0 <name>` for a new area; an item without `e` keeps its default. Map the number back to the area name before writing; never write the number. A new name is appended to the registry with the next number in the same step. An area is a kebab-case topic (e.g. `time-management`); reuse an existing one whenever it fits, add a new one only when none does, and never use a name that matches `PRIVACY_DENYLIST`. The user may give several pairs.

**Work item (part-time workdays only):** run `python3 -I scripts/work_block.py --date <yesterday>`. When it prints `on`, add one item after item 1: list yesterday's work issues (the ones `df plan` listed under `### Work` in yesterday's `## Actions`, or a fresh `WORK_TRACKER_JQL` query when none were listed) and ask the status and next step of each. Write the answers into yesterday's daily note under `## Review` → `### Work`, one line per issue: `- [jira:: <KEY>] [status:: <user's words>] [next:: <user's words>]`. The tracker is only read, never written. When it prints `off` (full-time mode, a weekend, or no `work` block), ask nothing about work.

Every other item ends with `（可跳过）` / `(skippable)`.

Day one / no publishable output: drop items that do not apply rather than forcing “none”.

If `REVIEW_SKIP_ENGAGEMENT` is `true` in `local.config.md`, **drop item 3**（阅读/点赞/评论/转发/关注）. Do not ask. If the user volunteers numbers, still record them on the task. This flag is local; do not copy it into examples.

## Step 1a — Compare with existing pairs (before writing)

Run after the Step 1 reply, before Step 1b writes anything.

1. Scan existing pairs: `rg -n 'problem::' "{{DAILY_VAULT}}/Daily" --glob '*.md'`. Read only the matched lines.
2. For each new pair, look for an existing pair with the **same underlying problem**: the same situation and root cause, or the same question asked again. Judge by meaning, not shared keywords. Compare within the **same area** first; a pair in another area counts only when the problem is near-identical.
3. **No match** → Step 1b writes a new pair.
4. **Match** → show `review.pair_similar` for `UI_LANG`: the existing pair (date, area, text) and a **merged draft** built only from the user's own words, old and new:
   - problem: the original wording, sharpened with the new words;
   - solution: the original, plus the new attempt or result with its date (`YYYY-MM-DD：…`);
   - why / prevention: the union of both, without repeats.
   Ask once: `merge` (default) / `keep separate` / an edited version.
5. `keep separate` → Step 1b writes a new pair. `merge` or an edit → Step 1b **merge write**.

## Step 1b — Write the problem + solution pair (always)

Into **yesterday's daily note**, under `## Review` → `### 问题与解法` (create the heading if missing; create a minimal fully rendered daily note from the template shape in `conventions.md` if the file is missing, with no Templater syntax). One list item per pair, inline fields in bracket syntax, user's words verbatim:

```markdown
- [problem:: <user's words>] [solution:: <user's words>] [why:: <optional>] [prevention:: <optional>] [area:: <required, kebab-case topic, e.g. time-management>] #share ^ps-<area>-YYYYMMDD
```

**Block ID (required, since 2026-12-28):** end every pair with ` ^ps-<area>-YYYYMMDD`, an Obsidian block ID, after ` #share` when present. `<area>` is the pair's `area::` value and `YYYYMMDD` is the date of the note that holds the pair, so the ID says what the pair is about and when, and searching `ps-<area>` finds every pair in that area. When the same note already has that ID (a second pair in the same area that day), append `-2`, `-3`, …. It lets a task's `ps:` point at exactly one pair (`conventions.md` **Problem link**). A merge keeps the original pair's ID; never rename an existing ID, because `ps:` links point at it.

**Link the notes to the pair (since 2026-12-29):** for every pair that came from a draft row (`ok` or `edit`), add the pair to the `ps:` frontmatter of each of that row's `link_note`s, right after the pair is written. The value is the block link from `conventions.md` **Problem link**: `"[[<daily note path without .md>#^<block ID>|<YYYY-MM-DD>]]"`. An empty `ps:` gets that value; a non-empty one becomes a list with the new link appended; a link already there is not added twice. Change no other key. A row whose `link_note` is empty (a req note with no index note yet) gets no link: name it in `review.pair_linked` so the user can create the index note and link it later. A merge (Step 1a) links the existing pair's block ID. `new:` pairs link nothing unless the user names a row number in them (`new 2: a … c …`). This is what fills the **Linked tasks** / **Tasks** columns of the problem-solution dashboard, which matches each `ps:` block link to its own pair. Then show `review.pair_linked`.

End every item with ` #share` **by default**. Leave it off only for a pair the user explicitly keeps private (`不分享` / `私密` / `no share` / `private`); with several pairs, an opt-out covers only the pair it is attached to.

**Merge write** (Step 1a confirmed a merge): rewrite the existing list item **in place**, in the daily note that holds it, with the confirmed merged text. Keep its area and its `#share` state. Set that note's frontmatter `DateModified` to today. Then, in yesterday's note under `### 问题与解法`, write `- [merged:: [[<full path of that note>|<its date>]]]` so the day still counts as reviewed. Show `review.pair_merged`. Earlier pairs are edited **only** through this merge, after the user confirms; never otherwise.

## Step 2 — Write task `## Review` (SSOT)

Skip this step when there is no yesterday main task. Otherwise write **only** into yesterday's main task (items the user skipped are simply left out):

- 完成率 / 耗时偏差 / 一句话自评 / `ToImprove::`
- Feedback numbers verbatim (first 7 days: say `review.feedback_no_analysis`; no trend argument until day 8+)
- Publish-link notes (if any)
- Prose in `UI_LANG`; keep field labels (`ToImprove::`, etc.) per conventions

Set frontmatter `reviewed: YYYY-MM-DD` to **today** (the day review ran) — **only after Step 1b wrote at least one pair or a `merged::` line, or yesterday already held one (`review.pair_already` answered `done`)**. Optionally set `DateReviewed` to the same date if the vault uses that field.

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
