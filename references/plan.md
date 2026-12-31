# Mode: plan (morning)

Decides today. Does **not** close yesterday — that is `df review`. Job: hand the user a finishable deliverable sized to today's budget, aligned to the **latest** objective note.

**Time mode** (`TIME_MODE` in `local.config.md`; details in `references/mode.md`): `full-time` (default when missing) sizes the day to hours entered this morning; `part-time` reads today's blocks from `WEEKLY_CAPACITY`, and the **week** owns the main deliverable.

User-facing strings: `references/i18n.md` keys under `## plan` for `UI_LANG`. Article-candidate craft: `references/article-craft.md`.

Read the north-star objective first: `{{DAILY_VAULT}}\{{OBJECTIVE_FILE}}` — Purpose, `## 维度字典`, ladders, `## Latest Snapshot`, `## This Year` / `## This Month` / `## This Week`, Baseline. Then capability sub-project `{{CAPABILITY_FILE}}` for Skill Profile, Open Questions, Covered Topics. If the north-star file is missing, run `init` instead. Read today's daily note if it exists. On ISO Sunday also skim this week's daily `## Actions` / task Outcomes (scoped). On calendar month-end skim this month's week Review headers if they exist.

**Privacy:** never copy objective thresholds, counters, or account details into this repository.

## Step 0 — Yesterday-reviewed hard gate

Before any candidate work. The gate checks **one thing**: yesterday's problem + solution pair (`review.md` Step 1b). Every other review step is skippable.

1. Open **yesterday's** daily note (find it by name, `conventions.md` **Daily note**). Look under `## Review` → `{{PAIRS_HEADING}}` (or an alias, `conventions.md` **Pairs heading**) for a `pair::` line, an old list item with both `problem::` and `solution::`, a `skipped:: true` line, a `merged::` line, or a `gap::` line.
2. **Day one** (no earlier daily note exists at all): skip gate; continue.
3. **Pair, `skipped::`, `merged::` or `gap::` present**: continue. If the pair has no `area::`, add `plan.q_pair_area` to the Step 1 question block, with the same fixed-number area menu as `review.md` Step 1 (answer by number, or `0` / a new name, which is appended to the registry), and write the area name back onto that pair; a missing area never blocks.
4. **Otherwise: STOP.** Do not write today's Actions, do not present candidates. Show `plan.gate_need_review` for `UI_LANG` and offer to switch to `df review` now. The pair has no skip escape; everything else in review does.
5. **After a gap** (yesterday has no daily note, or several days have no pair): use `review.md` Step −1. A gap of 1–2 days is reviewed as usual. A longer one gets one `gap::` line in the latest daily note, and today restarts with no backfill. Never ask the user to backfill a chain.

## Step 0b — Weekly / monthly review gates

Same as before; runs after Step 0. Weekly first, then monthly when both fire.

### When today is an ISO Sunday — weekly review + next-week plan

1. Path: `Daily\YYYY\YYYY-Qn\YYYY-MM\YYYY-Www\YYYY-Www.md`  
   Template: `{{WEEKLY_TEMPLATE}}` — fully rendered, no Templater markers.
2. Draft from this week's daily Actions, task Outcomes / Reviews, objective ladders + Latest Snapshot + This Month/Year, capability progress. Fill 成就 / 离大目标 / Next Week plan; fill 分项快照 from Latest Snapshot (not invented numbers).
3. One confirmation block (max 3, plus the capacity nudge when it fires): use `plan.week_confirm` for `UI_LANG`, then wait. **Part-time capacity nudge:** compare each `WEEKLY_CAPACITY` block with this week's actual time (`耗时` in task Reviews, plus one-day overrides noted on dailies). If a block was off by ≥30% on ≥3 of its days, append `mode.nudge` with a proposed table. Write `WEEKLY_CAPACITY` only on an explicit yes (`references/mode.md`).
4. Write/update week note; **overwrite** objective `## This Week` with the agreed focus.
5. Continue to Step 0c, then Step 1.

### When today is a calendar month-end — monthly review + next-month plan

1. Path: `Daily\YYYY\YYYY-Qn\YYYY-MM\YYYY-MM.md` — template `{{MONTHLY_TEMPLATE}}`, fully rendered.
2. Draft from week Reviews, Outcomes, objective ladders + This Year + prior This Month; 月末分项快照 from Latest Snapshot vs Baseline.
3. One confirmation block (max 3): use `plan.month_confirm` for `UI_LANG`, then wait.
4. Write/update month note; **overwrite** objective `## This Month`.
5. Add one line to the same block: "Run `df roots`?" (`references/roots.md`). On yes, run it after the month note is written; on no, skip.
6. Continue to Step 0c, then Step 1. Merge W/M questions into one turn when both fire.

If neither gate applies, skip Step 0b.

## Step 0c — Focus cascade sync (silent, every morning)

1. Compare objective `DateModified` to today's month note and week note.
2. Create a missing note if needed (Focus mirror + snapshot skeleton; leave Review/Plan for review day).
3. Refresh a stale Focus mirror from `## This Month` / `## This Week` (objective wins; never merge).
4. Leave Baseline immutable; net growth uses Baseline + Latest Snapshot.
5. Report in one line only when a mirror actually changed.
6. When `WORK_INDEX_CMD` is set in `local.config.md`, run it (it rebuilds the work index note). Silent unless it fails; a failure is one line and never stops the plan.

## Pairs in the plan

Read `python3 -I scripts/pair_depth.py`. Show one line per pair not shared or new since last share (level, next step), changed first. Candidates show the pair's level and the record the day should fill; include one deepen candidate (`--suggest`) and every ready problem, solution or re-share piece. A task's `ps:` is the pair note link. Monthly pair and post counts are a direction, not pass/fail. **Scope:** part-time workdays include Jira sprint and backlog tickets (mine or unassigned) and related pairs; full-time plans only career, content and their pairs, with no Jira call. The backlog can hold hundreds of tickets: list at most the 10 most relevant (in the open sprint first, then those tied to a pair or career goal) and say how many are left. **Sunday:** also list the week's new records (`--since`), pairs ready to share, and pick one pair to deepen next week.

The yesterday gate accepts a `pair::` line as well as `skipped::`, `merged::`, `gap::` and old pair lines.

## Two tracks

Offer **one content candidate and one product candidate** every day, inside the table of Step 4; the hours decide which one, or both.

| | Content track | Product track |
|---|---|---|
| Comes from | any ready pair (`pair_depth.py`, highest `score` first) | the focus only (`problem_map.py opportunities`, `references/opportunity.md`) |
| Gated | never by product gates | G1 → G2 → G3 → G4 |
| Today's unit | the next slice of a piece | the focus's `next`: a handbook doc, a build slice, a validation step |

- **Continue before start:** when an `article` / `script` task is open (`In Progress`, unticked slices in `## Actions`), its next slice is the content candidate. Offer a new piece only beside it, or when the user asks.
- **Gate or re-check due:** when the focus's `next` is a gate decision, show `plan.gate_decision` under the table with the evidence, and record the answer with `problem_map.py gate`. A parked opportunity shows only once its recheck date has passed. Other `recheck_due` facts appear as "re-check it" in the product row. None of this ever removes or delays the content candidate.
- After **park** or **kill**, offer the next-ranked opportunity as focus; after **kill**, also offer the lesson to `df harvest`.
- **No focus:** no product candidate; show `plan.no_focus`.
- A product-track day may have `deliverable: research` (a handbook doc) or `other` (a build or validation step). Both count as a finished day.
- **Sunday views ask:** with the weekly questions, `plan.q_views` lists each shared piece whose views are due, once, skippable. Write answers with `pair_store.py views`. This is the only engagement question while `REVIEW_SKIP_ENGAGEMENT` is `true`.

## Step 1 — One question block

Ask once (`plan.q_block` for `UI_LANG`), then wait. On Sunday/month-end, finish Step 0b confirmations **before** this block.

Item 1 branches on `TIME_MODE`:

- **`full-time`**: `plan.q_hours_full` — hours today (hard ceiling).
- **`part-time`**: `plan.q_hours_part` — show today's blocks and roles from `WEEKLY_CAPACITY`; ask only keep / change **today**. A change is a one-day override: note it on today's daily `## Actions` (`时间预算`) and never write it to config. Permanent changes go through `df mode capacity`.
- **Key missing** (existing users): prepend `plan.q_mode_once` — pick full-time / part-time (default full-time). Write the answer to `local.config.md` once (only the `TIME_MODE` key, plus capacity if part-time), then never ask again. A skip writes `full-time`.

**Minimum day** (since 2026-12-27): when the hours answer is `0`, "busy" or "minimum" (最低 / 忙), or today's part-time blocks total 0 hours, today is a minimum day. Write today's `## Actions` header with `今日产出: minimum day` (`最低日`), present no candidates and no task, and stop after one line: capture one problem today with `df harvest "<problem>"`. On a minimum day, a pair whose solution is `TBD` / `待定` counts as done for tomorrow's gate, and harvest doesn't ask for a solution (`harvest.md`). A routine that survives the busy week beats a perfect one that stops.

Include hot-topics refresh as item 3 (`plan.q_hot`). If `HOT_TOPICS_FILE` is missing or `updated` is older than 7 days, say so in the question (`plan.hot_stale`).

No yesterday-completion / feedback questions here — those belong to `df review`.

## Step 2 — Update the profile

Fold the reply to question 2 into the capability Skill Profile; move answered items out of Open Questions. Evidence must name a specific artifact, failure, or trade-off.

## Step 3 — Dedup scan + `#share` pool + hot topics

Scoped scans from `conventions.md`. Refresh Covered Topics when new notes appeared. Already-written topics are not candidates unless the angle is genuinely new.

**`#share` pool:** run the `#share` scan from `conventions.md` (**`#share` scan**: all of `NOTES_VAULT`, last 14 days of dailies). Collect tagged lines, tagged heading sections, and notes with `tags: [share]`, including problem + solution pairs tagged `#share` in recent dailies. Read only the matched line or section. Each hit is raw material: it still needs a named action from today's task or this week's work (rule 6) and must pass the three-way filter. Run the `PRIVACY_DENYLIST` check on any hit before using it in a candidate row. A matching hit stays in the pool, but the row never quotes the matched text: describe it in generic terms (`conventions.md` **Privacy check**).

**Career pool:** if `CAREER_ROADMAP_FILE` is set, read its unchecked task lines (`- [ ]`) only. Each may become a `goalDim: career` candidate whose `goalStep` names the roadmap item verbatim. Link the roadmap; never copy its text into the objective note.

**Hot topics** (after Step 1 reply), path from `HOT_TOPICS_FILE` (default `local.hot-topics.md` in the skill directory):

1. User said **yes**, or file missing / `updated` >7 days **and** user did not say **no**:
   1. Resolve `TRENDRADAR_DIR` from `local.config.md` (default `{{CODESPACE_DIR}}/TrendRadar`). If the repo is missing, **clone** `https://github.com/sansan0/TrendRadar` **only into `CODESPACE_DIR`** (never another folder). If `github.com:443` times out, a git mirror is allowed; the destination path must still be under `CODESPACE_DIR`.
   2. Prefer TrendRadar for CN lists (`zhihu`, `douyin`, `bilibili-hot-search`): run `scripts/trendradar_hot_topics.py --write` (optional `--crawl` if today's db is missing). If an MCP server named `trendradar` is connected, `search_news` with `query=AI` / `人工智能`, `include_url=true`, same platforms is equivalent. Then apply the **skill AI needle** (drop non-AI titles even if TrendRadar returned them).
   3. `x` / `youtube` / `google`: WebSearch **AI-themed** only (Google = News/Trends/search hits with a URL, not the generic homepage). Or `未取到`. Do not block the day.
   4. If TrendRadar fails entirely: fall back to WebSearch **AI-themed** topics for the last ~7 days on douyin / zhihu / x / youtube / google. Every query must include `AI` / `人工智能` (or a named AI product). A platform's general trending tab (music, gaming, celebrity, sports) is **not** a hit even if it has a URL — write `未取到`.
   5. Write only URL-backed **AI** rows. Never invent titles or links. Set `updated` to calendar today.
2. User said **no**: read the existing file as-is. If missing or stale, candidates may still run but Why-today must say `无可用热点，只服务本周格子` (or the `en` equivalent).
3. Do not copy hot-topic titles into this repository.

## Step 4 — Build candidates

**Part-time day roles** (from today's `WEEKLY_CAPACITY` blocks): `work` → only when `python3 -I scripts/work_block.py` prints `on`: run `WORK_TRACKER_JQL` with the tool named in `WORK_TRACKER_TOOL` (read only), then write a `### Work` list in today's `## Actions`: one line per issue, `- [ ] <KEY> <summary> · <status> · <assignee or unassigned>`, linked to its note when the work index lists one. Add one content-sharing slice (a `#share` line or problem worth a post from that work) and one career slice (from `CAREER_ROADMAP_FILE`), each ≤ the block's hours. A query error is one line, then plan the block as `capture`. `capture` → no candidate table; remind the user to note problems / tag `#share`, then stop. `build` → a slice of the week's main piece, or a product / career slice that feeds it. `distribute` → cross-posts and short derivatives of the week's main piece only, no new topic. `ship+review` → finish the week's main piece; default archetype **本周构建日志**. Several blocks today → plan the highest-role block and note the others in one line.

Produce 3 to 5 candidates, with both tracks represented when a focus exists (**Two tracks**). **Re-read the objective note immediately before building** so Snapshot, ladder checks, and any `df review` edits to This Week are included. Apply the **three-way filter** in `article-craft.md` (who × situation × information increment vs Covered Topics). Drop slogan rows.

### Deliverable bias (hard preference)

Default every day toward a shippable **`article` (`pub-*`) or `script` (`script-*`)**. Pure engineering may appear only as a **slice inside** that content day, not as the sole daily outcome; the product candidate (**Two tracks**) is the exception. Open-source-only rows are allowed only when they clearly unblock a named `goalStep` **and** the user overrides after seeing content-first candidates.

When writing the task (Step 6), set frontmatter `deliverable: article | script | research | other`.

### Deliverable archetypes

**Article**

| Archetype | Typical time |
|-----------|--------------|
| 选型对比：两三个方案的取舍表 + 结论 | 60-90 min |
| 踩坑复盘：一个具体报错，从现象到根因到修法 | 60-90 min |
| 工作流拆解：把自己的一个 AI 用法写成可复制流程 | 60-90 min |
| 概念拆解：一个类比讲清一个抽象概念 | 60-90 min |
| 最小可运行示例：30 行代码讲透一个机制 | 90-120 min |
| 系列连载的下一集 | 视上一集而定 |
| 本周构建日志：这周做了什么、哪里坏了、测到了什么（build in public） | 2-3 h |
| 源码走读：一条调用链 | 2-3 h |

**Script (short video)**

| Archetype | Typical time |
|-----------|--------------|
| 文章 → 短视频成稿包：标题/口播/分镜/导流 | 60-90 min |
| 仿写样本脚本（先有风格总结） | 60-90 min |

**Open source** (secondary; see bias above)

| Archetype | Typical time |
|-----------|--------------|
| 一个 skill / prompt / 配置资产开源 | 60-90 min |
| 清单或 awesome 仓库 | 60-90 min |
| 给现有项目提一个有内容的 issue 或小 PR | 1-2 h |
| 最小 demo 仓库，README 可复现 | 2-3 h |
| 一个能自己天天用的小 CLI | 2-3 h |

**Extra archetypes** — if `EXTRA_ARCHETYPES` in `local.config.md` is non-empty, append those rows. Private; never commit into this repository.

### Candidate table

Use header row `plan.candidate_headers` and difficulty labels `plan.difficulty` for `UI_LANG`.

Rules:

- Today's slice ≤ today's budget from Step 1 (full-time hours, or part-time block hours); slice the work, never shrink the piece. Part-time: the week's main piece may span several `build` blocks, so state which block this slice is.
- Difficulty: at least one Comfort / 舒适区 row.
- **Problem source mandatory** for `article` / `script` / public-repo rows: name the problem + solution pair the piece answers (a recent `{{PAIRS_HEADING}}` pair or a `#share` pair, by date) in the Problem-source column. No pair → drop the row (`plan.no_pair_drop`). The row's why-today must say which reader shares that problem (`conventions.md` **Problem link**).
- **Opportunity · next** column: for a content row, the fundamental problem its pair's area belongs to and that opportunity's stage (`—` when none); for the product row, the focus and its `next`.
- `goalDim` + `goalStep` mandatory; `goalStep` copied verbatim from the objective (or, for `career`, from the roadmap item).
- Reject slogan candidates.
- Reject chase-the-news candidates: if the spine is a hot-topic row and today's Actions are not the evidence, drop it. Hot topics **angle** the day's work; they do not replace it.
- Why-today: `## This Week` + **today's named action**. Then one URL-backed hot-topics row as optional seasoning (or `无可用热点，只服务本周格子`). Then Month/Year, profile gaps, time ceiling. Never invent industry trends.
- At least one candidate advances `## This Week` when that section is non-empty.
- Candidate **cell text** (titles, why-today) in `UI_LANG`.

Present the table, wait for a choice (or user-named alternative with goalDim + goalStep).

## Step 5 — Resources and prior art

2–4 precise resources + 1–2 success cases for `## Reference`. Do not fabricate URLs.

For an `article` / `script`, draft the `## Depth brief` now (`article-craft.md`), including the prior-art scan of 3 top existing pieces. When its Own evidence line holds no proof (`article-craft.md` **Proof, in three steps**), say so in one line and make the research slice name exactly what to collect, e.g. "run one real example before and after the fix and record what changed". This never stops the plan.

## Step 6 — Write the plan

Create `Tasks\New\Backlog\<prefix>-<slug>.md`. In the two-file layout (`python3 -I scripts/task_paths.py` prints `"layout": "two-file"`), create the content note and the tracking note instead, and put each part below where the map in `conventions.md` **Task layout** says:

- `goalDim` + `goalStep` hard gate
- `deliverable: article | script | research | other` (`research`: a handbook doc on the product track; the doc is the outcome, so no `df ship`)
- `## Depth brief` for `article` / `script`, and its slices as `## Actions` boxes: brief, research (what proof to collect, when it is missing), outline, draft, edit, final
- `ps:` wikilink to the **one** source pair, by its block ID: `ps: "[[<daily note path>#^ps-<area>-YYYYMMDD|YYYY-MM-DD]]"` (`conventions.md` **Problem link**). Required for `article`, `script` and `other`, since `df ship` / `df final` are blocked without it
- `area:` the name of the problem area the task works on, from the area registry (`PAIR_AREAS_FILE`): the linked pair's `area::`, or the closest area when no pair is linked yet. Choose by the problem it solves, not the tool it touches.
- `reviewed` / `commented` left empty
- `## Problem` (six fields drafted from the pair and today's evidence, marked `待确认` / `to confirm`) / `## Purpose` (states the reader gain) / `## Reference` / `## Actions`
- First action: confirm `## Problem` (~10–15 min). `df ship` will not draft until it is confirmed
- `status: In Progress`, `DateStarted` today
- Budget writing (or script packaging) as its own checkbox (~¼ of time)

Action items need `🛫 YYYY-MM-DD`.

Add a `- task:: [<file>](<relative path>)` line for every task this step creates or reuses to today's daily note header list, right after `- Prev::` (`conventions.md` **Daily note**). Then write today's daily note `## Actions` as **aggregation headers only** (fully rendered): 今日产出, main-task link (`- 任务：[[...]]`), `维度::` / `目标格::`, objective / week / month links, time budget, optional 备注. Optionally one line: 待办只在任务卡. **Never** copy task `## Actions` checkboxes into the daily note — Tasks Todo/Done queries aggregate them. Do **not** write yesterday's Review.

Chat: deliverable, budget, ladder cell, first action. Nothing else.

## Day 7 checkpoint

On the seventh day since the capability note's `DateStarted`, run before Step 1. Read 7 dailies + 7 tasks.

Report: 闭环完成率 / 哪几步真用上了（include review/comment/final) / 手工痛点 / 估时准确度 / 反馈趋势（now unlocked）/ 阶梯移动（from objective, do not paste private totals into the skill repo).

Ask: 继续 Phase 0、砍步骤、还是 Phase 1 — recommend Phase 1 only if a manual pain appears on ≥4 of 7 days.
