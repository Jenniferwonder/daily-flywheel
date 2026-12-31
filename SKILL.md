---
name: daily-flywheel
description: >-
  Daily output flywheel for an Obsidian vault: reviews yesterday against the
  north-star objective, plans a finishable content deliverable for today, ships
  a v1 draft, optionally critiques the hand-edited final, then illustrates /
  calibrates / hands off publish. Use when the user invokes daily-flywheel, df,
  df plan, df review, df ship, df comment, df final, df study, df deepen, df roots, df harvest, df ps, df done, df progress, df mode, df ls,
  df help, df 命令, 飞轮, 日更, 记一下, 捕捉想法, 记进度, 做完了, or
  asks what to produce today / to close out yesterday / to ship or finalize the
  day's output / to learn a book chapter or resource with questions (学习某章 /
  带问题读 / 读书笔记), to capture a problem + solution thought any time (df harvest, capture a
  thought), to log finished work any time linked to a problem + solution pair and area (df done,
  log progress), to switch time mode or edit weekly capacity (df mode,
  切换模式), or to list the available df commands.
---

# Daily Output Flywheel

This skill assumes the user already owns a working Obsidian setup: Templater daily notes, the Tasks plugin, Dataview rollups, a Kanban board, and a `type` based project tree. That kind of system is very good at recording and completely silent on deciding. It is common for one to be built carefully and then abandoned within months.

The stall it is built to fix has four symptoms: no way to slice a big goal into something finishable today, no way to size that to the hours actually available, no confidence about what a deliverable could even be, and no feedback after months of study. Three are decomposition problems and the fourth is a feedback problem. None is a recording problem.

So this skill supplies **decision** (what to produce today, sized to today), **feedback** (review + optional critique), and **finalize** (illustrate / calibrate / handoff). Everything else reuses what already exists.

## Configuration — read this before anything else

Every path, goal filename, and platform name in this skill is a placeholder. If gitignored `config.dir` exists in this skill directory, it holds one key, `config_dir` — an external folder of private local configs. This skill directory then holds **same-basename symlinks** to those files. Read the names below from this directory as usual (they resolve through the links). If a required local file is missing here but present in `config_dir`, create the symlink — do not copy `*.example.md`. Resolve remaining keys by reading `local.config.md` in this skill's own directory:

| Key | Meaning |
|-----|---------|
| `ROOT_DIR` | Parent directory shared by the vaults, used to expand the two below |
| `DAILY_VAULT` | Vault holding daily notes, tasks, and projects. Everything this skill writes goes here. Defaults to `{{ROOT_DIR}}/Daily` |
| `NOTES_VAULT` | Optional second vault of existing notes, read-only, used only for dedup (`STUDY_CARDS_DIR` and `TASK_NOTES_DIR` are the write-allowed exceptions). Defaults to `{{ROOT_DIR}}/Notes` |
| `OWNER` | Value written into the `owner` frontmatter field |
| `LANGUAGE` | Fallback reply language `zh` \| `en` (default `zh`), used only when the conversation gives no language signal. Replies follow the user's prompt language (`UI_LANG`, see `references/conventions.md` **Reply language**) |
| `OBJECTIVE_FILE` | Path, relative to `DAILY_VAULT`, of the north-star objective note holding the goal, its milestones, and the year/month/week focus |
| `CAPABILITY_FILE` | Optional path of the capability sub-project note (skill profile, engineering milestones). Blank keeps everything on `OBJECTIVE_FILE` |
| `PUBLISH_SLOTS` | Comma-separated frontmatter keys that store publish URLs on task / article notes |
| `EXTRA_ARCHETYPES` | Optional private rows for the `df plan` candidate table; leave blank to skip |
| `PAIR_AREAS_FILE` | Optional path, relative to `DAILY_VAULT`, of the area registry note: frontmatter `areas:` (number = position) and `retired:`. Defaults to `Daily/ref-ps-pair-areas.md`; created on first use (`references/conventions.md` **Area registry**) |
| `PAIRS_HEADING` | Optional. Heading in each daily note that holds the day's `pair::` lines. Defaults to `### Pairs`. Keep your real heading only in gitignored `local.config.md` (`references/conventions.md` **Pairs heading**) |
| `PAIRS_HEADING_ALIASES` | Optional. Comma list of older pairs headings still accepted when reading a daily note (after a rename). Never written |
| `DAILY_TEMPLATE` | Optional. Daily-note template, relative to `DAILY_VAULT`. Unset or missing: write the skeleton in `references/conventions.md` **Daily note** |
| `WEEKLY_TEMPLATE` | Optional. Weekly review template, relative to `DAILY_VAULT` |
| `MONTHLY_TEMPLATE` | Optional. Monthly review template, relative to `DAILY_VAULT` |
| `OPPORTUNITIES_DIR` | Optional folder of product handbooks, relative to `DAILY_VAULT`. Defaults to `Projects/Scope/Opportunities` (`references/opportunity.md`) |
| `HOT_TOPICS_FILE` | Optional gitignored markdown of last-7-day sourced topics for `df plan`. Defaults to `local.hot-topics.md` in this skill directory |
| `CODESPACE_DIR` | Local clone root for third-party repos. **Always** clone here (never elsewhere). |
| `TRENDRADAR_DIR` | Path of the [TrendRadar](https://github.com/sansan0/TrendRadar) clone. Defaults to `{{CODESPACE_DIR}}/TrendRadar`. Used by `df plan` hot-topic refresh. |
| `STUDY_CARDS_DIR` | Optional. Write-allowed dir for study cards + theme note (an exception to read-only `NOTES_VAULT`). Blank disables `df study`. |
| `STUDY_DECK_PREFIX` | Optional. Anki deck prefix for study cards, e.g. `AI-Engineering`. |
| `STUDY_TYPES` | Optional. Comma list of supported learning kinds: `book, tutorial, codebase, video`. Extend by editing this key. |
| `SCRIPT_STYLE_PATH` | Optional. Distilled **video** house style for `df ship` when `deliverable: script`. Absolute path. Blank → script ship refuses. Never read this on article days. |
| `SCRIPT_CRAFT_PATH` | Optional. Gitignored script outline bars (`script-craft.md` in this directory by default). Copy `script-craft.example.md`. Never commit the working file; never fall back to `article-craft.md`. |
| `SCRIPT_PACK_DIR` | Optional. Root folder for video packs when `deliverable: script`. Set only in gitignored `local.config.md`. Never write the resolved OS path into this repository, examples, or chat. |
| `TIME_MODE` | Optional. `full-time` (default when missing) sizes each day to hours entered that morning; `part-time` plans from `WEEKLY_CAPACITY`. Change with `df mode`. See `references/mode.md` |
| `WEEKLY_CAPACITY` | Optional. Part-time block table (days, slot, hours, role). Edit with `df mode capacity` |
| `WORK_TRACKER_JQL` | Optional. Query for the day job's open items (e.g. a Jira JQL for the current sprint). Empty = no work planning. Read only in part-time `work` blocks (`scripts/work_block.py`) |
| `WORK_TRACKER_TOOL` | Optional. Name of the tool that runs `WORK_TRACKER_JQL` (an issue-tracker MCP search tool) |
| `WORK_INDEX_CMD` | Optional. Shell command `df plan` Step 0c runs to rebuild a work index note |
| `TASK_NOTES_DIR` | Optional, with `TASK_INDEX_DIR`. Folder for task **content notes**, relative to `NOTES_VAULT` or absolute; write-allowed. Both set = two-file task layout; either blank = one file per task in `Tasks/New` (`references/conventions.md` **Task layout**) |
| `TASK_INDEX_DIR` | Optional. Folder for task **tracking notes** (`<name>-idx.md`: status, dates, actions, progress), relative to `DAILY_VAULT` |
| `TASK_NOTE_PREFIX` | Optional. File-name prefix of two-file tasks, e.g. `post-` |
| `TASK_NOTE_TEMPLATE` | Optional. Template copied for a new content note, relative to `NOTES_VAULT` |
| `PRIVACY_DENYLIST` | Optional. Regex list checked against drafts before `ship` / `final` / post mirror (employer, client, partner names, ticket keys, internal hosts). Real list only in gitignored config |
| `POST_MIRROR_DIR` | Optional. Local clone of a public repo that mirrors each published article (`posts/YYYY/YYYY-MM-DD-<slug>.md`). Blank disables mirroring |
| `CAREER_ROADMAP_FILE` | Optional. Read-only roadmap note whose unchecked items feed `goalDim: career` candidates |
| `SCRIPT_PACK_SAMPLE` | Optional. Folder name (not a path) of the sample pack to copy. Default layout: `YYMMDD-slug/` with `{id}-project.md`, `{id}-script.md`, later `{id}-script-final.md` / shot-list / editing / publishing checklists. |

If `local.config.md` does not exist: if `config.dir` is set and `config_dir/local.config.md` exists, symlink it here; otherwise stop and tell the user to copy `local.config.example.md` to `local.config.md` (or set `config.dir`) and fill it in. Do not guess a vault path, and do not proceed with placeholders unresolved — writing to a guessed path scatters files into the wrong vault.

If `NOTES_VAULT` is absent or points nowhere, skip dedup scanning rather than failing.

`local.config.md` holds **locations, publish-slot key names, optional private archetypes, and optional OSS keys**. The goal itself — dimensions, thresholds, baseline numbers, accounts, Latest Snapshot — lives **only** in the objective note inside the vault (plus other vault task/daily files). Per-channel export steps live in `local.article.config.md` under `publish_export`. **Never copy goal content, ladder numbers, account names, or channel-specific tactics into this repository**, not even into passing prose, commit messages, or examples. When a reference file needs an example, it uses a placeholder or an obviously invented value.

### Article config

Article drafts (`df ship`) and article finalize (`df final`) require `local.article.config.md` (gitignored). Copy from `local.article.config.example.md`. Distilled house style lives in `local.article.style.md` (copy `local.article.style.example.md`); English drafts (`lang: en`) use `local.article.style.en.md` when present (copy `local.article.style.en.example.md`); `df ship` reads that file instead of long sample essays. Learned edit rules from v1→final diffs live in `local.article.memory.md` (also gitignored; incremental, no 7-rule cap). `df ship` priority: house style → comment/scorecard bars → memory. Memory rules must stay abstract — never store private goal totals there. Plan-time hot topics live in `HOT_TOPICS_FILE` (gitignored).

If the article config is missing when an article deliverable needs it, refuse to draft/finalize — do not silently fall back to an unconfigured write.

Script drafts (`deliverable: script`) read `SCRIPT_STYLE_PATH` + `SCRIPT_CRAFT_PATH` only. They must **not** open `local.article.style.md`, `article-craft.md`, or `local.article.memory.md`. If either script path is missing, refuse to draft.

Script and related files always land in a new pack under `SCRIPT_PACK_DIR`, copying the filename set of `SCRIPT_PACK_SAMPLE`. Do **not** write scripts into the notes-vault `insights-to-share` tree. Do **not** paste absolute disk paths into committed skill files, examples, or user-facing chat — say `SCRIPT_PACK_DIR/<folder>` or the vault-relative pack name.

## Routing

Except for `df ls` (which reads only `references/ls.md` and `i18n.md`) and `df mode` (which reads only `references/mode.md`, `i18n.md`, and `local.config.md`), always read `references/conventions.md` first — it holds every path, schema, and hard constraint. Resolve the reply language `UI_LANG` (user's prompt language → last natural-language message → `LANGUAGE`, default `zh`) and skim `references/i18n.md` for that language's user-facing strings. Then read **exactly one** mode reference. Never read all mode refs. `df plan` / `df ship` / `df comment` may also read `references/article-craft.md` (abstract slots only), and `df plan` reads `references/opportunity.md`.

| Trigger | Mode | Reference |
|---------|------|-----------|
| `df init`, first ever run, or `{{OBJECTIVE_FILE}}` is missing | Bootstrap north-star + capability sub-project | `references/init.md` |
| `df review`, "复盘昨天", morning before plan when yesterday is open | Sync publish links; capture feedback; write task Review + `reviewed`; refresh Latest Snapshot; auto-check ladders; optional focus tweak | `references/review.md` |
| `df plan`, morning, "今天做什么" | Hard-gate on yesterday `reviewed`; ISO Sunday / month-end week/month gates; candidates from **latest** objective + URL-backed hot topics; prefer article/script | `references/plan.md` |
| `df ship` [`date`], evening, "写出来", "收工" | **Manual only**; target-day status + topic/outline-gated dual-write **Chinese** v1 (funnel skeleton; style abstract + memory) | `references/ship.md` |
| `df comment` [`date`], "点评" | Optional; same target-day rule; confirm 终稿; advisory scorecard + critique; set `commented` | `references/comment.md` |
| `df final` [`date`], "定稿", "配图", "校准" | Optional; same target-day rule; illustrate/OSS/calibrate/handoff | `references/final.md` |
| `df deepen [problem\|area\|resource]`, `df study`, "深挖", "学习", "带问题读" | Deepen an existing pair; reading loop for a resource. Never creates a pair | `references/deepen.md` |
| `df roots`, "根问题", "fundamental problems"; offered at month-end | Across pairs: propose fundamental problems, area changes and each problem's book outline; apply only what the user accepts. Never creates a pair | `references/roots.md`, `references/opportunity.md` |
| `df harvest` [`"<thought>"`] [`--since <date\|Nd>`], `df ps`, "记一下", "捕捉想法", "capture a thought" | Any time: save problem + solution pairs into **today's** daily note: suggested from the current session's goal (new, or an addition to an existing pair) to accept, edit or skip, or written freely | `references/harvest.md`, `references/pairs.md` |
| `df done "<what I finished>"`, `df progress`, "记进度", "做完了", "log progress" | Any time: tick the finished work in the related task note's `## Actions` (`✅` today; a new task note when none fits), link the task to a pair (`ps:`) and area (`area:`) picked from ranked suggestions, and add the task to today's `- task::` lines | `references/done.md` |
| `df mode` [`switch` \| `full-time` \| `part-time` \| `capacity`], "切换模式", "改时间块" | Show / switch time mode; edit part-time weekly capacity. Touches only `local.config.md` | `references/mode.md` |
| `df ls`, `df help`, `df 命令`, "有哪些命令" | List every `df` command with its arguments and purpose; reads no vault files | `references/ls.md` |

**Adding or changing a mode:** also update `references/ls.md` and the `ls.rows` strings in `references/i18n.md`, which repeat this table.

**Target day** (ship/comment/final only): `YYYY-MM-DD` / `today`/`昨天`/`yesterday`/`今天`; omit = calendar today. See `conventions.md`. Stamps (`✅`, `DateDone`, `commented`) use calendar today; files read/written are the target day's.

If the mode is ambiguous:

1. Explicit `df review` / `comment` / `final` / `plan` / `ship` / `ls` wins (parse any date arg for `ship` / `comment` / `final`).
2. Else if today's `## Actions` is empty → `plan` (after reminding about `review` if the gate would fail).
3. Else if today's task has no frozen v1 (`## Outcomes`; in the tracking note in the two-file layout) → `ship`.
4. Else ask whether they want `comment` or `final`.

Typical day (full-time): `review` → `plan` (task links its problem + solution pair) → confirm `## Problem` → work → `ship` → hand-edit → optional `comment` → `final` → publish → next morning `review`. Typical week (part-time): every morning `review` (problem + solution) → `plan` for today's block; weekday evenings build the week's piece; Saturday distribute; Sunday `ship` → `final` → publish + weekly review. Study day: `review` → `plan` → study (questions given upfront → read → answers) → confirm cards → next morning `review`. Backfill: `df ship yesterday` then `df comment yesterday` / `df final yesterday`. Any time: `df harvest` the moment a problem is solved, so the morning review is a one-word "done".

## Rules that apply to every mode

1. **One question turn.** Collect all inputs for a phase in a single numbered question block and wait for one reply. Ritual overhead is what kills daily systems; do not spread questions across turns.
1b. **Reply in the user's prompt language (`UI_LANG`).** Resolve it every turn: the language of the current message; for a bare command or a numbers-only reply, the language of the user's last natural-language message; otherwise `LANGUAGE` (default `zh`). All chat (questions, candidate tables, closers, gate messages) uses that `references/i18n.md` variant, and so does agent-written vault prose. Accept answers in either language. Vault **schema** keys stay as in `conventions.md` (not translated); the user's own words stay verbatim. `df ship` drafts articles and scripts in Chinese; `df final` writes the English counterpart.
2. **Never write Templater syntax** into agent-written daily/task notes. Templater does not render those. Do not write a bare template open-marker into a vault file even as prose or inside backticks. Describe it in words instead. Editing the vault's Templater *template* files is allowed when the user asked for template updates.
3. **A live Obsidian instance will rewrite what you write.** Linter strips trailing whitespace after empty YAML values and `update-time-on-edit` rewrites `DateModified`. Expect a diff larger than your edit, and never treat that as corruption.
4. **Never scan a vault recursively without a narrow path filter.** Use the exact scoped commands in `conventions.md`.
5. **Read filenames and frontmatter, never note bodies**, unless the mode requires a named file (export draft, task Outcomes, objective ladders, etc.).
6. **Never invent industry trends or news.** Hot-topic refresh (`df plan`; `df ship` must not open a second scrape) is **AI-themed only**. Prefer **TrendRadar** (MCP or `scripts/trendradar_hot_topics.py`) for zhihu / douyin / bilibili; WebSearch is fallback (and for x / youtube / google). Queries include `AI` / `人工智能` (or a named AI product); general trending tabs do not count. **Hot topics angle today's work; they are never the deliverable.** An article/script must be evidenced by a named action from today's task (or work already done today). A news recap of `HOT_TOPICS_FILE` with no lived step is invalid even if every row has a URL. Why-today cites the objective / profile / yesterday **and** today's action; a URL-backed AI row is optional seasoning. If a source was not fetched or had no AI hit, write `未取到` — do not fabricate titles or links. Clone TrendRadar only into `CODESPACE_DIR` from `local.config.md`.
7. **The time budget sizes today's slice, never the piece.** Full-time: the hours entered today. Part-time: today's blocks from `WEEKLY_CAPACITY` (or today's one-day override). A piece may span any number of days: never drop reasons, evidence or examples to fit.
7b. **Problem + solution is the one review step that cannot be skipped.** Every other `df review` question accepts `skip` / `跳过`. `references/pairs.md` is the one definition of a pair for `df review` and `df harvest`: drafts are built from the user's goal and must matter to the user as a person, never from implementation detail or the agent's own lessons; the user accepts (`ok`), edits or skips each one, and may add pairs in their own words. Nothing is written unless the user accepts, edits or adds it; an accepted draft is written like any other pair, with no marker. Each pair also needs an `area::` (a kebab-case topic), which the agent may preselect. A draft whose problem is already recorded is shown as an addition to that pair; an existing pair changes only when the user accepts that.
7c. **Privacy check before anything public.** If `PRIVACY_DENYLIST` is set, grep the draft before `ship` writes v1, before `final` locks, and before the post mirror copies. Any hit stops the step and lists each hit with its line.
7d. **Harvest suggests from the session's goal; moments stay evidence.** Bare `df harvest` drafts 0–3 pairs from what the user wanted, corrected and decided in the current session, under rule 7b's terms; suggesting nothing is a valid result. When the session has no usable work, or with `--since`, it shows the user's own past prompts verbatim with reflection questions, and never turns those into a draft: a cut-off quote is too thin to draft from. `df harvest "<thought>"` never drafts. Pairs land in **today's** daily note and count for that day; the next `df review` then only asks "add more or done?".
8. **Structured output only.** Candidate lists, plans, and reviews are tables or short bullets. Long prose is the article/script in `ship` (and image prompts inside `final`).
9. **Edit in place, additively.** Preserve existing content; fill empty sections rather than rewriting files.
10. **Feedback numbers are recorded, not trend-analyzed, for the first 7 days.** Auto-checking a ladder when a threshold is met is allowed. Optimization proposals in `df review` may use controllable process signals from day one; engagement *trends* unlock on day 8+.
11. **Privacy.** Goal text, ladder thresholds, baselines, Latest Snapshot totals, and account names stay in the vault / gitignored configs. Open-source skill files and public README examples use placeholders only.
12. **Deepen is optional and card-writing is gated.** `df deepen` (alias `df study`) runs only on request and never creates a pair. Cards are drafted, confirmed with the user, then written to `STUDY_CARDS_DIR` (a write exception to read-only `NOTES_VAULT`). Cards are internal review material — no goal numbers, no counters. Articles must rephrase card content; citation goes at the end, never inline pasted cards.
13. **Articles are manual-ship and topic-gated.** `df ship` runs only on explicit user request — no mode auto-triggers article generation. Before drafting an article body: brainstorm the topic (use the `brainstorming` skill when available) → confirm; build the outline (use the `writing-assistant` skill when available) → confirm; only then write v1. Both gates are hard; no multi-draft fishing.
13c. **Pairs are living notes.** `references/pairs.md` defines the pair note, levels, share state and readiness. Listings, plans and reviews show level and next step.
13d. **Two tracks, and the costly one is gated.** Content comes from any ready pair and is held only to its depth brief and the 80% scorecard. A product is built only on the one focus opportunity, after research, with a go / park / kill decision at each gate (`references/opportunity.md`). A product gate never blocks, delays or removes a content candidate. Scores, ranks and stages are computed, never stored.
13b. **Public output is problem-first.** Every public deliverable (`article`, `script`, and `other` when it is a public repository or project) links at least one problem + solution pair through task `ps:` (a problem piece may still have an open solution) and carries a confirmed `## Problem` section (six fields: reader, symptom, cost, why, solution, reader gain; `conventions.md` **Problem link**). `ship` does not draft and `final` does not lock until the problem is well defined: the purpose and the value to readers with the same problem must be clear. The agent may draft the six fields; only the user confirms them. The review pair is drafted only as rule 7b allows: written only after the user accepts or edits it.
