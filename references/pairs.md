# Shared: problem + solution pairs (draft, ask, write)

The one definition of how a pair is drafted, shown, answered, compared, written and linked. `df review` (`review.md`) and `df harvest` (`harvest.md`) both follow it and supply only what differs:

| Input | `df review` | `df harvest` |
|---|---|---|
| Draft source | the `evidence` of each note worked on yesterday (`scripts/yesterday_work.py`) | the user's goal, corrections and decisions in the current session |
| `From` | those notes' wikilinks | the task note this session is filed under, else `this session` / `本次会话` |
| Drafts | up to one per note | 0–3 |
| Daily link goes in | yesterday's daily note | today's daily note |
| Required | at least one pair | no; `skip` writes nothing |

User-facing strings: `references/i18n.md` keys under `## pair` for `UI_LANG`.

**The user decides, always.** Nothing is written unless the user accepts, edits or adds it. An accepted draft is the user's pair and carries no draft marker.

## The pair note

One note per pair, `{{PAIRS_DIR}}/ps-NNNN-<slug>.md` in the daily vault. All reads and writes go through `scripts/pair_store.py`; levels and readiness come from `scripts/pair_depth.py`. Frontmatter: `problem`, `solution` (one current summary of what works, empty until something does), `area`, `tags: [share]` (left out when private), `DateStarted`. Every addition is a dated entry, never a rewrite of an older one:

| Section | Record | Holds |
|---|---|---|
| Problem | `sharper` | a more precise restatement: who it hurts, when, what it costs |
| Problem | `evidence` | a checkable fact and its source, ending `(own)` or `(others)`; `(others)` needs a public link |
| Problem | `why` | a cause |
| Solution | `plan` | what you propose to do |
| Solution | `tried` | an action and its result: `→ worked`, `→ partly` or `→ didn't`; `→ ?` when `df review` wrote it from a Done task and the result is not known yet |
| Solution | `solved` | history of `solution`, written by `pair_store.py solve` |
| Solution | `prevention` | a check, rule or habit that has landed (a plan doesn't count) |
| Impact | `explained` | a piece that explains this pair to readers or viewers |
| Impact | `shared` | a published piece: kind and link |
| Impact | `proven` | someone else it worked for, with a link or quote |

`### Career` and `### Content` under Impact are plain bullets, each marked `(possible)` until a source the user can open confirms it (`confirmed`); a number with no source is `(unmeasured)`. Draft them with the first pair, show them, and write only what the user accepts. The `## Linked tasks` table at the end is live; never edit it.

## Levels

The highest step with every step up to it filled. Never typed by hand.

| Level | Reached when | Next step |
|---|---|---|
| 0 Captured | only the problem | plan what to try |
| 1 Planned | a `plan` (a `tried` implies it) | try it |
| 2 Tried | a `tried` | if it worked, write the solution; else plan another |
| 3 Solved | `solution` filled and a `tried` that worked or partly worked | explain it |
| 4 Explained | an `explained` | get someone else to confirm it works for them |
| 5 Proven | a `proven` | find where it fails or what else it covers |

A `tried` ending `→ ?` sets level 2 but never 3, and is not a new record for "a day counts", `--since` or "new since last share"; the result, when given, is a new `tried` line. `evidence`, `sharper`, `why` and `prevention` count as progress and set no level. A record written early counts once the gap closes.

- **Share state** (separate from level): not shared → final, not published → shared (n) → new since last share. A pair can be shared again and again, and at any level.
- **Ready:** problem piece = `PROBLEM_EVIDENCE_MIN` evidence (default 3), at least one `(own)` and one `(others)`; solution piece = level 3; re-share = anything newer than the last share.
- **A day counts** when a pair gains a record other than a plan, or a new pair arrives at Solved or ready as a problem piece.
- **Task status is separate:** `To Do`, `In Progress`, `Done`. A task can be done because a try failed.

## Score

Which pairs are worth more work. Computed from records, never stored or typed; `pair_depth.py` and the dashboard (`views/df-scores.js`) use the same rule.

| Part | Counts | Points |
|---|---|---|
| Frequency | tasks linked through `ps:` (how often I meet the problem) | 0–1 → 0, 2–4 → 1, 5+ → 2 |
| Deliverables | `explained`, `shared`, `proven` records that hold a link | 1 each, `proven` 2, at most 4 |
| Reach | newest `views N @date` of each `shared` piece, added up | 0 → 0, 1–999 → 1, 1000+ → 2 |

Views are written into the piece's `shared` record by `pair_store.py views`; earlier counts stay on the line. Reach shows interest, never willingness to pay (`opportunity.md`, G3). The score orders candidates; it never blocks one.

## 1. Scan existing pairs (before drafting)

`python3 -I scripts/pair_store.py list`, plus any old pair lines not yet migrated (`rg -n 'problem::' "{{DAILY_VAULT}}/Daily" --glob '*.md'`). The same list gives the area menu counts and the comparisons in 2 and 4.

**Same underlying problem** means the same situation and root cause, or the same question asked again. Judge by meaning, not shared keywords. Compare within the **same area** first; a pair in another area counts only when the problem is near-identical. A shared pair is compared like any other: a repeat deepens it.

## 2. Draft

Each draft is one generalized pair that is worth something to the user, a person, rather than to the agent.

**Build it from the user's goal:** why they started this work and what they asked for, corrected or decided. Never build it from implementation detail or the agent's own lessons (test runners, parsers, reserved words, hook names).

- **problem** is the situation that cost the user time, clarity or confidence, in plain words a reader with the same problem would recognize (e.g. "I can't see in one place what is open, done, and when", not "checkboxes live in two vaults"). Generalize: name the pattern, not the ticket, file or field.
- **plan** is what the user means to do; **tried** is what they did, with its result, only when the source shows one. **solution** is what the user now has or can do, in plain words, not how it was built; leave it empty until a try worked. Never present something untested as proven.
- No file names, field names, commands or tool names in either field, unless the user's own goal uses them as the point of the work.
- Use only what the source says: never invent a cause, a result, a number or evidence. Leave a record empty unless the source states it.
- **area** is the source note's `area` when it is in the registry, else the closest registry area by the problem it names.

**Value check.** Keep a draft only when all three are true; otherwise drop it silently. Zero drafts is a valid result.

- **Yours:** the user faced it or decided it. It isn't a mistake the agent made and fixed.
- **Recurring:** it could happen again in other work.
- **Usable:** the user could act differently next time.

| | Example (invented) |
|---|---|
| Keep | "I agree to a date before I know what the work involves, then rush" → "I ask for one day to look first, then give the date" |
| Drop | "The date parser rejected single-digit months" → "added zero-padding". True, but it is the agent's implementation detail |

**Compare each draft with the scan from 1:**

- No match → a normal row.
- Match, and the draft adds something new (another attempt, a result, a cause, a prevention) → an **Adds to** row that holds the existing pair and only the new part.
- Match, and nothing new → no row.

Two drafts with the same problem become one row that keeps all their sources. One source whose goal covers several distinct problems (e.g. a set of guards for a list of problems) becomes several rows, one per shared solution: problems one solution fixes share a row, and problems with different solutions don't (decided 2026-12-29). Test every draft against `PRIVACY_DENYLIST` (case-insensitive) before showing it, and reword on a hit.

## 3. Show and ask

Render `pair.draft_table` inside `pair.block`: one short line per cell, columns lettered like the reply fields.

- **From:** each source note as a wikilink, so the user can open it before accepting.
- **Adds to row:** `a` shows `pair.adds_to` with the existing pair and its level; the other cells show only the addition.
- **b / d / f / g / s:** when a draft has one, add a line `<n> f. …` under the table. Never write a field the user wasn't shown.
- **No drafts:** the mode's own empty line replaces the table; the rest of the block stays.

**Area menu** (`{area_menu}`): active areas from the area registry (`conventions.md` **Area registry**) with their **fixed** numbers, each with its pair count from 1, then `0. 新领域 / new area: type a name`.

### Parse the reply

Item by item, one per line or `;` / `；`-separated. Fields: `a` problem, `b` why, `c` plan, `d` prevention, `e` area number, `f` tried, `g` evidence, `s` solution.

| Reply | Effect |
|---|---|
| `<n> ok` | Take the row as shown |
| `<n> edit: <fields>` | Replace only the fields written. On an Adds to row, `a` adds a `sharper` entry; the original problem is never replaced |
| `<n> separate` | Adds to row only: write a new pair |
| `<n> skip`, or not mentioned | Drop the row |
| `new: a … c … e <n>` | A pair in the user's own words. `new <n>: …` also links it to row `n`'s notes. Free text with no row number is a `new:` pair |

- A `new:` pair needs only a problem (and an area); ask once for a missing problem (`pair.missing`). A plan, try or solution is never required.
- **Area is required.** An item without `e` keeps its row's area; a `new:` pair defaults to the likely one. `e 0 <name>` adds a new area to the registry. Reuse an existing one whenever it fits, and never use a name that matches `PRIVACY_DENYLIST`.
- `不分享` / `私密` / `no share` / `private` covers only the pair it is attached to.

## 4. Check before writing

1. **Compare:** only for `new:` pairs and edited problems. A match → show `pair.similar` once: add to that pair (default) or keep separate.
2. **Privacy:** when `PRIVACY_DENYLIST` is set, test every field. On a hit, show `pair.privacy_hit` and wait: reword, keep private, or cancel.

## 5. Write

- **New pair:** `pair_store.py new --problem … --area … [--plan …] [--tried …] [--evidence …] [--private] [--date D]`, exactly the accepted text. Then `add` / `solve` for other records. Add a readable ASCII `--slug` when the problem isn't English.
- **Existing pair:** `pair_store.py add <pair> <record> "<text>"`, or `solve <pair> "<text>"` for the solution.
- **Daily note:** under `## Review` → `{{PAIRS_HEADING}}` of the target note (an alias heading counts when reading; add `PAIRS_HEADING` if none is there, `conventions.md` **Pairs heading**), one line per pair touched that day, once: `- [pair:: [[ps-NNNN-slug]]]`.

Then show each written pair's level and next step (`pair.level`).

## 6. Link the notes to the pair

For every pair that came from a row, add `"[[ps-NNNN-slug]]"` to the `ps:` frontmatter of each of that row's link notes (the task note itself, or a req note's `-idx.md`). An empty `ps:` gets that value; a non-empty one becomes a list; never add it twice; change no other key. A source with no link note is named in `pair.linked`. Then show `pair.linked`.
