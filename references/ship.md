# Mode: ship (evening — draft only)

Marks what got done and writes the **v1 draft snapshot** plus the editable working copy. Does **not** critique, illustrate, calibrate, or hand off publish slots — those are `df comment` / `df final`.

**Manual only:** this mode runs only on explicit user request (`df ship` / 写出来 / 收工 / 生成文章). No other mode auto-triggers article generation — `study`, `plan`, and `review` never call ship.

User-facing strings: `references/i18n.md` keys under `## ship`, in `UI_LANG`. Draft body language: the article `lang`, resolved in Step −1 (`conventions.md` **Article language**).

Task parts (`## Outcomes`, `## Review`, frontmatter, …) are named by their single-file place; when `scripts/task_paths.py` says `two-file`, use the map in `conventions.md` **Task layout**.

## Step −1 — Resolve target day + article language

Per `conventions.md` **Target day**: parse optional date from the trigger (`df ship`, `df ship yesterday`, `df ship 2026-08-07`). Default = calendar today. Announce `shared.target_announce`. Stop with `shared.target_missing` if that daily note / main task is absent.

**Article language:** always Chinese (`lang: zh`) for articles and scripts; write it to the task frontmatter now and announce it with the target day (`ship.lang_announce`). If the task already has a frozen v1 in another language, the **Existing v1 gate** below applies.

Read, in this order:

1. `local.config.md`
2. **Target day's** daily note and its main task file — need `deliverable` **before** any style load

### Deliverable YAML gate

`deliverable` must be exactly `article` | `script` | `other` (`research` is a handbook doc from the product track: say there is nothing to ship, and stop). If it is empty or any other string: **STOP**. Show `ship.gate_deliverable` for `UI_LANG`. Do **not** infer from folder names, filenames, or chat. Do **not** accept a verbal override — the user edits the task YAML and re-runs.

### Load by `deliverable`

**`article`** — same files as before, then Step 0:

1. `local.article.config.md` — required (see Step 0). Also read `positioning` / `personas` / `taboos` / `term_map` when present.
2. **House style by `lang`.**
   - `lang: zh` — `local.article.style.md` (or `style_path` if it already points at a **short** distilled file). **Do not** open long sample essays on every ship. If the style file is missing, use inline `style:`. If `style_path` resolves to a full sample post (long narrative, many screenshots), ignore it and use `local.article.style.md` or inline `style:`.
   - `lang: en` — `local.article.style.en.md` if it exists (copy `local.article.style.en.example.md`). If it does not: take **voice, taboos, persona, and structure** from the zh style file, and replace its language-specific rules with English conventions — no Chinese title formulas or internet-slang idioms, plain English, sentence-case headings, ASCII punctuation, `term_map` used to pick the English term rather than to gloss it. Say `ship.no_en_style` once in chat.
3. `references/article-craft.md` — **comment/scorecard rules** (funnel, Why≥3, title formula, 3-second open, chunks). These are the same bars `df comment` scores.
4. `local.article.memory.md` if it exists — active rules for this `lang`: rules tagged `[all]` plus rules tagged with the draft's `lang` (`[zh]` / `[en]`). An **untagged** rule counts as `[zh]`. Incremental; no 7-rule cap. Skip a rule that duplicates or contradicts a higher-priority source.

**Draft priority (article, high → low, on conflict):** house style → `df comment` / article-craft bars → calibration memory. Memory never overrides style or comment bars.

**`script`** — do **not** read `local.article.style.md`, `references/article-craft.md`, or `local.article.memory.md`. Skip Step 0 required article keys.

1. `SCRIPT_STYLE_PATH` from `local.config.md` (distilled video style, e.g. a vault `style-summary.md`). If missing/empty, **STOP** and tell the user to fill the key. **Do not** open long sample transcripts on every ship.
2. `SCRIPT_CRAFT_PATH` from `local.config.md` (default `script-craft.md` in this skill directory). If missing, tell the user to copy `script-craft.example.md` → `script-craft.md`. **Never** fall back to `article-craft.md`.

**Draft priority (script):** video style file only. Outline/gate bars come from `script-craft.md`, not article-craft.

**`other`** — skip style / craft / memory loads. Skip Step 0.

Do not read further back than needed for that day.

**Hot topics:** do **not** scrape platform trending during `df ship`. If the draft needs a heat hook, read `HOT_TOPICS_FILE` as filled by `df plan` (AI-themed rows only). No AI row → skip the hook; never substitute music/gaming/celebrity trending.

### Existing v1 gate

If the target task already has a frozen v1 (`## Outcomes` prose; in the tracking note in the two-file layout): **stop** unless the user explicitly said overwrite / 重写 v1. Show `ship.v1_exists` and point them to `df comment <same date>` / `df final <same date>`. On explicit overwrite: replace Outcomes v1, append one Review line that prior v1 was discarded, then continue.

## Step 0 — Load article config (articles only)

Skip when `deliverable: script` or `other` with no companion article.

If `local.article.config.md` is missing, or any of `audience` / `export_dir` /
`export_slug_pattern` is empty:

1. Stop. Do not draft.
2. Tell the user to copy `local.article.config.example.md` → `local.article.config.md`
   and fill the required keys.
3. Exit ship.

Resolve:

| Key | Role |
|-----|------|
| `ship_policy` | `quality` \| `time` \| `hybrid` (default `hybrid`) |
| `style_path` / `style` | Distilled house style (`local.article.style.md`); not a full sample essay |
| `positioning` / `personas` / `taboos` / `term_map` | Voice + bans + jargon glosses |
| `audience` | Reader brief |
| `export_dir` + `export_slug_pattern` | Working markdown path |
| `images_dir_pattern` | Noted for later `df final`; unused here |

Confirm `{slug}` if ambiguous (default: task filename minus `cpe-` / `te-` / `pm-`).

### `ship_policy` when time is short

- **hybrid** (default): shorten before shipping; if still below bar, use Step 2 branches. Never pad.
- **quality**: if a short piece still fails the bar, mark unfinished and do not draft a fake complete article.
- **time**: must produce something linkable; enforce only the minimum bar from config/memory.

Principle: **do not sacrifice quality to fill time — compress length instead.**

## Step 1 — Collect status

One question: `ship.q_status` for `UI_LANG`. Map answers via `ship.branch_*` (accept either language).

Mark checkboxes in the **target day's task file only** with `✅` = **calendar today**. Leave unfinished items. Do **not** add or sync checkbox lines on the daily note (daily `## Actions` stays header-only). Record actual elapsed time under task `## Review` (short; full retro is `df review`).

## Step 2 — Decide what is draftable

- **done** — draft as planned (`article` / `script`).
- **half-done** — offer: smaller honest slice, or a “stuck where” post/script; do not pretend completion.
- **changed direction** — draft about what was abandoned and why (still prefer pub-/script-).
- **did nothing** — do not generate. Ask `ship.ask_why_idle` → `ToImprove::` on the task → stop. **Skip** comment/final for this run.

Never draft a deliverable not backed by the **target day's** work.

## Source is the pair note

Draft **Chinese** only (`lang: zh`); English is made by `df final`. The piece kind comes from what the pair is ready for (`pairs.md` **Ready**), written on the task as `piece: problem | solution | re-share`.

- **Problem piece:** pain, evidence, why it matters, what people try today (`tried`, failures included), the open question to readers. No solution is claimed.
- **Solution piece:** symptom and cost from `problem` / `sharper`, solution from `solution`, what was tried and failed from `plan` / `tried`, cause from `why`, takeaway from `prevention`.
- **Re-share:** lead with what is newer than the last `shared`, recap briefly, link earlier pieces.

For a missing record ask once and write the answer to the pair; skipped means left out, never invented. Generalise work evidence before it goes public.

## Step 2b — Problem gate (public deliverables)

Runs for `article`, `script`, and `other` when it ships a public repository or project (SKILL.md rule 13b, `conventions.md` **Problem link**). Check, in order:

0. Run `python3 -I scripts/check_pair.py <task file> --public` (drop `--public` for `other`). A non-zero exit is a failure; show its `reasons`.
1. Task `ps:` is set and each linked pair passes `check_pair.py`: a pair note has a problem and a plan, tried, solution or evidence (an old block-ID pair holds both `problem::` and `solution::`).
2. Task `## Problem` (two-file: `### Goal` in the content note) has all six fields filled (reader, symptom, cost, why, solution, reader gain).
3. The `待确认` / `to confirm` marker is gone, so the user has confirmed the definition.

Any failure: **stop**. Show `ship.gate_problem` for `UI_LANG` with the failing items. Offer to draft the missing fields from the linked pair; the user still confirms them. Never draft around a missing problem, and never fill the review pair itself.

The topic gate (Step 3) then builds on the confirmed fields: the topic sentence restates 读者收获 / Reader gain, and the outline's Why comes from symptom + cost.

## Step 2c — Depth brief (articles and scripts)

Show the task's `## Depth brief` (`article-craft.md`) with the topic gate, in the same turn. Fill lines still open one question at a time, most important first: reader, the one new thing, own evidence. **Never draft while any of those three is empty.** The other lines may stay open if the user says so; say which scorecard rows will then fail. A task with no brief gets one drafted now, including the prior-art scan. Show nothing about gates: a piece's opportunity never holds it back.

**Proof gate (hard).** Once the outline is confirmed and before v1, list each main claim with the proof it will show (`article-craft.md` **Proof, in three steps**). Any claim without one: **stop** and show `ship.gate_proof`. The user adds the proof, drops the claim, or says "publish anyway", which is recorded in the brief. Never invent a proof or count a task total as one. A script passes the same gate.

## Step 3 — Write the draft (dual-write)

**Privacy check first** (`conventions.md` **Privacy check**), when `PRIVACY_DENYLIST` is set: check the confirmed topic, the outline, and any `#share` source text the draft will draw on. Any hit stops here and lists `line: match`; the user rewrites or drops that material before v1 is written.

### `deliverable: other` (rare)

`## Outcomes` records repo/commit link, what was built, one design decision. No export article required. Stop after write-back; no comment/final expected.

### `deliverable: script`

**Packaging + outline gates (scripts, hard — never auto-draft):** After status is `done` / `half-done` / `changed direction`, do **not** write spoken lines yet. Run these gates in order, waiting for confirmation at each. Bars come **only** from `SCRIPT_CRAFT_PATH` (`script-craft.md`). Do **not** open `article-craft.md`. Do **not** use the writing-assistant article outline bars.

1. **包装 (titles/hooks).** Topic is **locked** to the artifact named in today's task `## Purpose` (the published article, demo, or event), and the hook names the reader's symptom from `## Problem` (Step 2b). Brainstorm 3–5 video titles / 3-second hooks only — packaging, not a new topic. Use the `brainstorming` skill when available. User confirms or revises. Show `ship.gate_script_packaging`.
2. **大纲 (outline).** After packaging is confirmed, build the outline per `script-craft.md` (article-shaped Why / scenes / chapters, **and** a shot-type on every chapter: 口播画面 / 录屏或动画 / 字幕图标). User confirms or revises. Show `ship.gate_script_outline`.
3. **Draft.** Only after packaging AND outline are both confirmed and the proof gate (Step 2c) has passed, write the
   pack under `SCRIPT_PACK_DIR` (required in `local.config.md`; stop if blank).
   Create `YYMMDD-<slug>/` using today's date + a short slug. Copy the
   **filename set** of `SCRIPT_PACK_SAMPLE` (folder name only). `df ship`
   writes `{id}-project.md` + `{id}-script.md` (v1 spoken lines / shot types /
   CTA). Stub shot-list / editing / publishing checklists if the sample has
   them; do not invent a second schema. Dual-write the **script** bytes to
   task `## Outcomes` (two-file: in the tracking note, last section) as frozen v1. Task Purpose / chat may name
   `SCRIPT_PACK_DIR/<folder>` or the pack folder — **never** an OS path.

Generating several full drafts to “see which one lands” is forbidden. Voice from `SCRIPT_STYLE_PATH` only.

### `deliverable: article`

**Topic gate (articles, hard — never auto-draft):** After status is `done` / `half-done` / `changed direction`, do **not** write the article body yet. Run these gates in order, waiting for confirmation at each:

1. **定题 (brainstorm).** Use the `brainstorming` skill when available to sharpen the topic: propose today's one topic sentence + why it is the highest-value finishable piece from **today's Actions**. The sentence must restate the confirmed reader gain from `## Problem` (Step 2b) and carry the brief's one new thing (Step 2c). User confirms or revises.
2. **大纲 (outline).** After the topic is confirmed, build a short outline (spine + chapter list). Use the `writing-assistant` skill when available (its outline bars: a “why” section with ≥3 reasons, 3–5 scenarios covering ≥3 personas, a specific/credible/attractive promise, ≤15 chapters). User confirms or revises.
3. **Draft.** Only after topic AND outline are both confirmed and the proof gate (Step 2c) has passed, write the v1.

Generating several full drafts to “see which one lands” is forbidden. If the `brainstorming` / `writing-assistant` skills are unavailable, run the same gates with the built-in bars (`article-craft.md`).

Write markdown in the draft's `lang`, first person, sized under `ship_policy`. Export frontmatter gets `lang: zh|en`. **流程短文** prefer 1500–2500 characters of substance when time allows (`lang: en`: roughly 900–1500 words). **深度长文**（house style「何时用哪一套」）不压这个字数；长度 = 跳过共识后仍能指到文件的机制。

Inject: config voice (`taboos`, `term_map`), then house style, then comment/scorecard bars, then memory (style wins on conflict).

v1 skeleton (`article-craft.md` — pick 流程短文 or 深度长文; do not drop that skeleton's required slots under hybrid):

- 流程短文：Title → 3-second open → Why≥3 / Fit / How / Next → 5–7 line chunks
- 深度长文：对象+跳过共识+切口 → 一句脊柱 → 一章一机制（动机/源码/差异/所以呢）→ 机制映射回产品问题。Do not force the funnel.

Hard rules: no 随着…的发展 / 在当今…时代 / 众所周知; every claim has evidence from **today's Actions / Outcomes** (hot-topic URLs may illustrate a pull, not stand in for work); no news recap of `HOT_TOPICS_FILE` with no lived step; no empty heading scaffolding; keep the user's voice; honor `taboos`.

**Dual-write (same bytes, once):**

1. Task `## Outcomes` (two-file: in the tracking note, last section) — **v1 frozen**. Do not edit the prose again (later modes may only append 终稿路径 / 配图目录 / 发布链接).
2. Export path — **only working copy** for human edits, `df comment`, and `df final`.

Show the draft in chat. State the export path as the edit target.

## Step 4 — Write-back + handoff

Task:

- `status: In Progress` until `df final` (or `Done` for `other` with Outcomes only)
- `DateModified` / `DateDone` (when setting Done) = **calendar today**
- Ensure `deliverable` and `lang` are set

Target-day daily: leave `## Actions` headers alone (no checkbox writes). Leave `## Review` for Dataview / `df review`.

Close with `ship.closer` for `UI_LANG` (mention same target date for follow-up `comment` / `final` when not today).

Do not critique, illustrate, upload OSS, calibrate, or collect publish URLs in this mode.
