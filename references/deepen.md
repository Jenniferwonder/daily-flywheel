# Mode: deepen (make an existing pair deeper; includes study)

Triggers: `df deepen [problem | area | resource]`, `df study <resource>`, "深挖", "学习", "带问题读", "读某章".

**Never creates a pair.** Only `df harvest` (and the capture steps of `df review` / `df done`, which follow `pairs.md`) does.

## Pick the target

Run `python3 -I scripts/pair_store.py list` and `pair_depth.py`; match by meaning.

| Given | Do |
|---|---|
| nothing | suggest up to 3 pairs relevant to the current session; with no clue from it, the pairs longest without a new record |
| a problem or area that matches | open that pair, or list the area's pairs |
| a problem or area that matches nothing | suggest the closest pairs and areas, saying why each is close |
| a resource | suggest the pairs it could deepen, then run the reading cycle below on the pick |

The user picks before anything is written. With nothing close, or all declined, write no pair record and point to `df harvest`; reading cards can still be made.

## Question loop (pair)

Read the whole pair note. Ask **one** question at a time, chosen by what is missing, until the user stops:

| Missing | Ask | Record |
|---|---|---|
| plan | what will you try? | `plan` |
| result | what did you do, did it work? | `tried` |
| solution after a try worked | accept or edit the one-sentence draft | `solve` |
| cause | the last time it happened, what was missing or wrongly assumed at that moment? | `why` |
| proof | what shows this hurts you, and others? (offer a public search; write only linked items the user accepts) | `evidence` |
| lasting fix | what check, rule or habit now stops it? | `prevention` |
| outside proof | who else has used it, and did it work? | `proven` |
| all filled | where does it fail, does it hold elsewhere, what did readers ask? | `sharper` or a new `plan` |

Write accepted answers with `pair_store.py`, verbatim. Reading what others wrote never adds `explained`: that is only the user's own piece (`df final`).

# Reading cycle (resource)

The answers about a resource may add `why` or `evidence` (with its source) to the picked pair.

## Config (`local.config.md`)

| Key | Meaning |
|-----|---------|
| `STUDY_CARDS_DIR` | Directory holding theme note + cards. Write-allowed (an exception to read-only `NOTES_VAULT`). Blank disables study. |
| `STUDY_DECK_PREFIX` | Anki deck route prefix, e.g. `AI-Engineering` → cards route `AI-Engineering::Ch-02`. |
| `STUDY_TYPES` | Comma list of supported learning kinds: `book, tutorial, codebase, video`. Append new kinds here. |

## Resource routing (by type)

`df deepen <resource> [--type <kind>]`. Omit `--type` → infer from the resource:
`.pdf` / `.epub` → book · repo dir (has `.git`) → codebase · `.mp4` / `.mov` /
video URL → video · `.md` / `.html` / docs URL → tutorial · otherwise ask one
question (`study.type_prompt`).

| Type | Input | Extract | Unit (long → cycles) | Source tag | Question lean | Practice slice | Deck route |
|------|-------|---------|----------------------|------------|---------------|----------------|------------|
| book | PDF / ePub | `pdftotext` page range (verify page offset first) | chapter / section | section + print page | concepts + why + apply | run a book example or a small probe | `<PREFIX>::Ch-XX` |
| codebase | repo dir | scoped read (no recursive full scan) | module / feature / diff | file + line range | mechanism + trade-offs + fix | reproduce / modify / benchmark | `<PREFIX>::Module-XX` |
| video | file / URL | transcript; else chaptered manual skim with timestamps | segment (time range) | segment + timestamp | procedure + why + pitfalls | redo the steps | `<PREFIX>::Part-XX` |
| tutorial | docs dir / URL / html | read the section | lesson / section | section + line/URL | steps + when-to-use | follow steps, note deviations | `<PREFIX>::Lesson-XX` |

New kinds: append to `STUDY_TYPES` in `local.config.md` and add a row here; the
rest of the cycle stays type-agnostic.

## Cycle (per learning unit)

Long units split into multiple cycles; each cycle covers a contiguous slice and
produces its own cards.

1. **Pick unit.** Chapter / section / module / segment. If the unit is long
   (roughly >30 min of work), split into 2+ cycles.
2. **Read the source before writing questions.** Dispatch by the resource's type
   (table above): extract the unit's content, map headings + source tags.
3. **Question set (all upfront).** Cover **all** key concepts of the unit; no
   fixed cap — quality and coverage decide the count. Mix: basic concept checks
   (as many as needed) + why/mechanism + connect to the user's practice +
   critique/apply. Every question must be answerable from this unit and tagged
   with that type's source-tag format (table above). Add reading hints (range /
   focus / skip). Give the whole set in one block before the user reads.
4. **User answers + reflection.** One block; user answers all questions and adds
   a 感悟 line.
5. **Evaluate.** Per question (2–3 lines): 对 / 偏差 / 补充. Overall: depth and
   what connects to existing practice. Next: 1–2 concrete suggestions (re-read a
   passage / run a small probe / fix a misconception / which points can feed an
   article). Update capability Open Questions when a new gap appears.
6. **Cards (after confirmation).** One file per unit under
   `STUDY_CARDS_DIR/cards`, one card per knowledge point, Obsidian_to_Anki
   compatible. Deck route per type (table above); book default
   `<PREFIX>::Ch-XX`. See template. Cards are internal review material — no goal
   numbers, no counters.
7. **Article handoff.** Cards + Q&A are the material for a later `df ship`.
   `df ship` is **manual-only** and topic/outline-gated (see
   `references/ship.md`) — study never auto-triggers an article. Article body
   must rephrase — never paste card content verbatim; the article may end with
   a note citing the card note it drew on.

## Card template (Obsidian_to_Anki)

File: `<STUDY_CARDS_DIR>/cards/<unit-slug>.md` — one file per unit, one
`### heading` card per knowledge point.

```markdown
---
title: <unit-slug>
type: D
tags:
  - <DECK_TAG>
DateStarted: YYYY-MM-DD
DateModified: YYYY-MM-DD
status: In Progress
draft: true
---

<STUDY_DECK_PREFIX>::Ch-XX

# <Unit title>

### <问题式知识点，如「为什么 RAG 能减少幻觉？」>
💡 提示：<可选一句话>
- 一句话答案
- 机制 / 例子（2–4 行）
- 我的理解 / 联系实践：
- 出处：<节> p.<页> · 关联：[[主题笔记]] · [[其他卡]]

### <下一张卡>
```

Rules:
- Deck route line at top: `<STUDY_DECK_PREFIX>::<type-suffix>` (book: `Ch-XX`;
  codebase: `Module-XX`; video: `Part-XX`; tutorial: `Lesson-XX`).
- `### heading` = card front (Basic regexp `^#{3}\s(.+)`); content below = back.
- Card front must be a question answerable from memory.
- One knowledge point per card (atomic); no compound cards.
- `<!--ID-->` is written by Obsidian_to_Anki on sync — never hand-write IDs.

## Theme note

`<STUDY_CARDS_DIR>/<theme>.md` — knowledge entry: resource info, unit map,
learning-progress table, Dataview aggregation of cards. Cards double-link back.

## Task + daily integration

- Study day = a `te-` task (`goalDim: capability`, `goalStep` = named unit),
  linked from that day's daily note by a `- task::` header line after `- Prev::` (`conventions.md` **Daily note**).
  Questions in task Purpose; answers + 感悟 in Outcomes; evaluation in Review;
  cards in `STUDY_CARDS_DIR` (after confirmation).
- Cards are written only after the user confirms the drafted set.
- Long unit: each cycle is its own `te-` task (e.g. `te-aie-ch02-1`, `te-aie-ch02-2`).
