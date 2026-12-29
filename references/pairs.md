# Shared: problem + solution pairs (draft, ask, write)

The one definition of how a pair is drafted, shown, answered, compared, written and linked. `df review` (`review.md`) and `df harvest` (`harvest.md`) both follow it and supply only what differs:

| Input | `df review` | `df harvest` |
|---|---|---|
| Draft source | the `evidence` of each note worked on yesterday (`scripts/yesterday_work.py`) | the user's goal, corrections and decisions in the current session |
| `From` | those notes' wikilinks | the task note this session is filed under, else `this session` / `本次会话` |
| Drafts | up to one per note | 0–3 |
| Target note | yesterday's daily note | today's daily note |
| Required | at least one pair | no; `skip` writes nothing |

User-facing strings: `references/i18n.md` keys under `## pair` for `UI_LANG`.

**The user decides, always.** Nothing is written unless the user accepts, edits or adds it. An accepted draft is the user's pair and carries no draft marker.

## 1. Scan existing pairs (before drafting)

`rg -n 'problem::' "{{DAILY_VAULT}}/Daily" --glob '*.md'`. Read only the matched lines. The same scan gives the pair counts of the area menu and the comparisons in 2 and 4.

**Same underlying problem** means the same situation and root cause, or the same question asked again. Judge by meaning, not shared keywords. Compare within the **same area** first; a pair in another area counts only when the problem is near-identical.

## 2. Draft

Each draft is one generalized pair that is worth something to the user, a person, rather than to the agent.

**Build it from the user's goal:** why they started this work and what they asked for, corrected or decided. Never build it from implementation detail or the agent's own lessons (test runners, parsers, reserved words, hook names).

- **problem** is the situation that cost the user time, clarity or confidence, in plain words a reader with the same problem would recognize (e.g. "I can't see in one place what is open, done, and when", not "checkboxes live in two vaults"). Generalize: name the pattern, not the ticket, file or field.
- **solution** is what the user now has or can do, in plain words (e.g. "one view answers what's open and done; reference notes hold only knowledge"), not how it was built. Work that isn't done yet gets a solution phrased as the plan ("plan: …"); never present something untested as proven.
- No file names, field names, commands or tool names in either field, unless the user's own goal uses them as the point of the work.
- Use only what the source says: never invent a cause, a result or a number. Leave why / prevention empty unless the source states them.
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

- **From:** each source note as a wikilink `[[<link>]]` (the note name when it has no link), so the user can open it before accepting.
- **Adds to row:** `a` shows `pair.adds_to` with the existing pair's date and its problem, unchanged; `c` shows only the addition, `+ YYYY-MM-DD：…`; `e` keeps the existing area.
- **b / d:** when a draft has a why or a prevention, add a line `<n> b. …` / `<n> d. …` under the table. Never write a field the user wasn't shown.
- **No drafts:** the mode's own empty line (`review.draft_empty`, `harvest.draft_empty`) replaces the table; the rest of the block stays, so the user can still write their own pair.

**Area menu** (`{area_menu}`): active areas from the area registry (`conventions.md` **Area registry**) with their **fixed** numbers in number order, each with its pair count from 1, then `0. 新领域 / new area: type a name`.

### Parse the reply

Item by item, one per line or `;` / `；`-separated:

| Reply | Effect |
|---|---|
| `<n> ok` | Take the row as shown |
| `<n> edit: <fields>` | Replace only the fields written (`a` problem, `b` why, `c` solution, `d` prevention, `e` area number); keep the rest of the draft. On an Adds to row, a written `b`, `c` or `d` replaces the suggested addition to that field, and a written `a` is added after the original problem; the original text is never replaced |
| `<n> separate` | Adds to row only: write a new pair with the problem as shown and the addition as its solution. Combine with fields to change them: `2 separate: a …` |
| `<n> skip`, or not mentioned | Drop the row |
| `new: a … c … e <n>` | A pair in the user's own words. `new <n>: …` also links it to row `n`'s notes. Free text with no row number is a `new:` pair |

- The user may give several pairs. A `new:` pair needs a problem and a solution; when one is missing, ask once for just that part (`pair.missing`).
- **Area is required.** An item without `e` keeps its row's area; a `new:` pair defaults to the likely one from the user's words. `e 0 <name>` adds a new area: append it to the registry with the next number in the same step. Map the number back to the name before writing; never write the number. An area is a kebab-case topic (e.g. `time-management`); reuse an existing one whenever it fits, and never use a name that matches `PRIVACY_DENYLIST`.
- `不分享` / `私密` / `no share` / `private` covers only the pair it is attached to.

## 4. Check before writing

1. **Compare:** only for `new:` pairs and rows whose problem was edited, since the user has not seen a comparison for those. No match → write a new pair. Match → show `pair.similar` once: the existing pair (date, area, text) and a **merged draft** built only from the existing text and the user's new words (problem: the original wording, sharpened with the new words; solution: the original plus the new attempt or result with its date, `YYYY-MM-DD：…`; why / prevention: the union, without repeats). The answer is `merge` (default), `keep separate`, or an edited version. A row answered `separate` is never asked again.
2. **Privacy:** when `PRIVACY_DENYLIST` is set, test every field of every pair (case-insensitive). On a hit, show `pair.privacy_hit` with the matched words and wait: the user rewrites the wording, keeps the pair private (no `#share`), or cancels it. Nothing is written until they choose.

## 5. Write

**New pair.** In the target daily note, under `## Review` → `### 问题与解法` (create the heading if missing; create a minimal fully rendered daily note from the template shape in `conventions.md` if the file is missing, with no Templater syntax). Append below existing items, one list item per pair, inline fields in bracket syntax, exactly the text the user accepted or wrote:

```markdown
- [problem:: <text>] [solution:: <text>] [why:: <optional>] [prevention:: <optional>] [area:: <required, kebab-case topic, e.g. time-management>] #share ^ps-<area>-YYYYMMDD
```

- **` #share`** by default; leave it off only for a pair the user keeps private.
- **Block ID (required, since 2026-12-28):** end every pair with ` ^ps-<area>-YYYYMMDD`, an Obsidian block ID, after ` #share` when present. `<area>` is the pair's `area::` value and `YYYYMMDD` is the date of the note that holds the pair, so searching `ps-<area>` finds every pair in that area. When the same note already has that ID, append `-2`, `-3`, …. A task's `ps:` points at exactly one pair through it (`conventions.md` **Problem link**). Never rename an existing ID.

**Merge write** (an accepted Adds to row, or a confirmed `pair.similar`): rewrite the existing list item **in place**, in the daily note that holds it. An Adds to row keeps every original word and appends the addition to its field as `; YYYY-MM-DD：…` (the target note's date), adding the field when the pair doesn't have it. Keep the area, the `#share` state and the block ID. Set that note's frontmatter `DateModified` to today. Then write `- [merged:: [[<full path of that note>|<its date>]]]` in the target note under `### 问题与解法`, so the day still counts as reviewed; skip that line when the pair is already in the target note. Show `pair.merged`. Earlier pairs are edited **only** through this merge, after the user accepts it; never otherwise.

## 6. Link the notes to the pair

For every pair that came from a row (`ok`, `edit`, `separate`, `new <n>:`), add the pair to the `ps:` frontmatter of each of that row's link notes, right after the pair is written. A link note is the Daily-vault note that stands for the work: the task note itself, or a req note's `<stem>-idx.md` under `{{DAILY_VAULT}}/Tasks`.

- The value is the block link from `conventions.md` **Problem link**: `"[[<daily note path without .md>#^<block ID>|<YYYY-MM-DD>]]"`. A merge links the existing pair's block ID.
- An empty `ps:` gets that value; a non-empty one becomes a list with the new link appended; a link already there is not added twice. Change no other key.
- A source with no link note gets no link: name it in `pair.linked`, so the user can create the index note and link it later.

This fills the **Linked tasks** / **Tasks** columns of the problem-solution dashboard, which matches each `ps:` block link to its own pair. Then show `pair.linked`.
