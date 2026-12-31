# Article craft (abstract)

Generic writing slots used by `df plan` / `df ship` / `df comment`. **No private voice, audience, or hot-topic titles here.** Those live in gitignored local files.

Private files (never commit):

| File | Read by |
|------|---------|
| `local.article.config.md` | voice / 禁区 / 术语降维 / audience |
| `local.article.style.md` | distilled house style (`df ship` — do **not** re-read long sample articles) |
| `local.article.memory.md` | v1→final calibration rules (`df ship` + `df final`) |
| `{{HOT_TOPICS_FILE}}` | last-7-day sourced topics (`df plan`) |

Script days do **not** read this file, except **Depth brief** and the scorecard. Their outline bars live in gitignored `script-craft.md`.

## Plan — three-way filter (not per-candidate web counts)

A candidate is valid only if **all three** are non-zero:

1. **Who** — a reader already named in config `audience` / 人设
2. **Situation** — a named action from **today's task** (or work already done today) that this deliverable will report. `## This Week` / hours size it; a hot-topic row alone is **not** Situation.
3. **Information increment** — new vs Covered Topics / existing `pub-*` (vault dedup), and, once a piece is chosen, new vs the 3 pieces in its **Prior art** (below). Same topic + new angle is OK; slogan restatement is not.

Do **not** count how many posts exist on a platform per candidate, and do not search prior art per candidate: only for the chosen one. **Reject** a news recap whose spine is a hot-topic row the user did not work on today.

### Hot topics (`df plan`)

1. Include `plan.q_hot` in the one question block.
2. After the reply: if the user said **yes**, or the hot-topics file is **missing**, or `updated` is **older than 7 days** (user may still say **no** to skip): prefer **TrendRadar** (`TRENDRADAR_DIR` under `CODESPACE_DIR`; `scripts/trendradar_hot_topics.py` or MCP `search_news`) for zhihu / douyin / bilibili. Then apply the skill AI needle. WebSearch **AI-themed** topics for `x` / `youtube` / `google` (Google = News/Trends/search hits with a URL). If TrendRadar fails, also WebSearch douyin / zhihu. Every query must include `AI` / `人工智能` (or a named AI product). General trending (music, gaming, celebrity, sports) does **not** count — that source is `未取到` / `not found`. Write **only URL-backed AI rows**. Never invent a title or link. Clone TrendRadar only into `CODESPACE_DIR`.
3. Why-today must cite **goalStep** and **today's named action**. A URL-backed hot-topics row may season the angle; if none, say `无可用热点，只服务本周格子` / `no usable hot topic — week cell only`. Hot topics never replace today's action as the spine.
4. Never paste hot-topic titles into this repository.

## Depth brief (articles and scripts)

Depth comes from what goes into a piece, not from more days of writing. `df plan` drafts a `## Depth brief` in the task note when the piece is chosen (two-file: content note, `### Depth brief` under `## Problem & goal`); the user confirms it at `df ship`'s topic gate. Seven lines, labels from `brief.labels`:

| Line | Holds |
|---|---|
| Reader | who, and the moment they hit the problem |
| The one new thing | what this piece says that the top existing ones don't |
| Prior art | WebSearch for 3 top existing pieces on the same problem: a link and one line on what each misses. Fewer hits → `未取到` / `not found`; never fill the gap from memory. Add the date searched; a re-share reuses a scan under 90 days old |
| Own evidence | the pair's `tried` and `evidence (own)`: numbers, screenshots, code, paths |
| Others' evidence | at least 1 `evidence (others)` with a link |
| Takeaway | what the reader can use without the author: a checklist, template, script or decision table |
| Serves | the fundamental problem it belongs to and that opportunity's stage. From G2 on, also the free hook or waitlist it links to; before G2, nothing to link |

The first five come from the pair and its records. A line with no source stays open and is asked, never invented. **Serves** is information only: no stage, gate or missing focus ever blocks a piece.

**Proof, in three steps.** Proof is something from the author's own work that the reader can see: a number, a screenshot, code, or a before/after example. A count of linked tasks or a link to someone else's data is not proof.

| Step | Its job |
|---|---|
| `df plan` | plan it: missing proof becomes the first open slice, naming exactly what to collect. Never a stop, since the day's work is what produces it |
| `df ship` | require it: no draft until every main claim in the outline names its proof, or the user says "publish anyway" (e.g. an opinion piece) |
| `df final` | confirm it is still in the text after hand edits |

"Publish anyway" is recorded once, at the end of the brief's Own evidence line: `publish anyway (YYYY-MM-DD): <reason>`. Later steps honour it and don't ask again.

**Slices:** a piece takes as many days as it needs. Its `## Actions` holds the open slices (brief, research, outline, draft, edit, final) as checkboxes, and each day takes the next one or part of one.

## Ship — v1 skeleton (one status question, then draft)

**Topic gate first** (house style / memory): propose today's topic sentence + outline and wait for confirm before drafting. Then pick **one** skeleton from house style「何时用哪一套」.

**Language:** both skeletons apply to `lang: zh` and `lang: en`. Slots are structural; the Chinese labels below name the slot, not the output language. For `lang: en`, write every slot in English and use English title conventions (a concrete number, contrast, or before/after; no translated Chinese idioms).

### 流程短文（默认）

1. **Title** — number contrast × curiosity × low jargon (mom-test). Prefer a concrete before/after over a vague multiplier.
2. **Open (3 seconds)** — pain / contrast / counter-intuitive fact. No 随着…发展 / 在当今…时代 / 众所周知.
3. **Funnel**
   - 认知 / Why: a dedicated stretch with **≥3 reasons** (problem, payoff, why now)
   - 兴趣 / Fit: 2–4 scenes the reader might be in
   - 决策 / How: steps with evidence from **today's work** (named Actions / Outcomes). Do **not** draft a recap of `HOT_TOPICS_FILE` that the user did not do today.
   - 行动 / Next: one copyable next step
4. **Chunks** — one idea per block, about 5–7 lines; split if longer.
5. **Terms** — first paragraph has no unexplained jargon; later terms get a one-line gloss from config 术语降维.

### 深度长文（机制 / 拆解 / 源码）

House style「深度长文」节覆盖漏斗。Bake this instead:

1. **Title** — 拆解 / 从 0 到 1 / 真正不一样的几处 × 具体对象
2. **Open** — 对象 + 官方关键词；点名并跳过共识；列出本文只拆的 3–6 处；可选「只比差异」。不要「大家好 + 前几篇工作流」
3. **Spine** — one engineering question; every chapter answers it
4. **Chapters** — 一章一个机制：动机 → 源码/伪代码 → 和常见方案差在哪 → 所以呢。Evidence from **today's** clone / 本机实跑 / 文件路径
5. **Close** — 机制映射回 3–4 个产品问题 + 诚实边界；已发微信链接放文末

6. Honor config **禁区**. Draft priority (high → low): `local.article.style.md` → this file's comment/scorecard bars → `local.article.memory.md`. Memory is incremental (no 7-rule cap); skip duplicates or contradictions with a higher source. Do not draft until the topic gate is confirmed.

Hybrid timebox: 流程短文 shorten scenes and examples, **do not drop** Why-with-3-reasons or the open. 深度长文 shorten by dropping chapters that lack file-path evidence, **do not** compress back into a funnel tutorial.

## Comment — scorecard

Score the **hand-edited** export file. Show percent + failed rows: passed rows ÷ all rows. Every row applies to an article; for a script, judge Outline and Body by `script-craft.md` instead. `df comment` only reports; `df final` stops below 80% unless the user overrides.

| Area | Checks |
|------|--------|
| Problem | `ps` pair linked; reader + symptom stated in the open; the reader gain from `## Problem` is delivered by the end |
| Topic | three-way match readable; increment vs prior pubs |
| Outline | 流程短文：Why + ≥3 reasons + funnel。深度长文：一句脊柱 + 一章一机制，不套漏斗 |
| Body | 流程短文：3-second open；chunks；terms glossed；evidence from the author's own work。深度长文：跳过共识；代码/路径当证据；类比只定向 |
| Title | number or contrast; low jargon |
| Layout | H1–H3 only; lists paste-friendly; processes visualized (ASCII OK) |
| Increment | the brief's one new thing is delivered, and none of the prior-art pieces already says it |
| Proof | every main claim is backed by own data or an artifact the reader can see |
| Takeaway | the reader can apply it without the author |
| Can't be copied by AI | it rests on own data, a working tool or a real comparison, not a summary of known facts |
| Lasts | the title and angle name no date or version that will expire |

The last five are the **value rows**. Judge them on the draft; the brief only says what to look for. Increment, Proof, Takeaway and Can't be copied pass only when you can quote the line that passes them. With no brief or no `Prior art` in it, Increment fails; with no own evidence in the draft, Proof and Can't be copied both fail. A failed value row is fixed by adding evidence or a takeaway, not by rewording.

Judge each row in the draft's `lang`; the scorecard labels are shown in `UI_LANG`.

≥80% → recommend publish. 60–79% → list fixes. <60% → recommend rewrite. Always still run the four-line critique (`comment.labels`).
