# Mode: harvest (capture a problem + solution pair any time)

Triggers: `df harvest`, `df ps`, `记一下`, `捕捉想法`, "capture a thought". Runs at any time of day, as often as wanted. It writes problem + solution pairs into **today's** daily note, so the next morning's `df review` finds yesterday already has pairs and only asks "add more or done?".

The pair is the user's own thinking. **Moments are evidence, never drafts** (SKILL.md rule 7d): the agent shows what the user said and asks reflection questions; it never turns a moment into a problem, solution, why or prevention, and never offers a pair to accept.

## Forms

| Command | Behaviour |
|---|---|
| `df harvest "<thought>"` | Free capture. The quoted text is the problem, or problem + solution when the user wrote both (split on `→`, `->`, `；解法` / `; solution`, or a line break). No mining. Go to Step 2 |
| `df harvest` | Step 1 (moments) + Step 2 |
| `df harvest --since <YYYY-MM-DD\|Nd>` | Same, with a wider window than "since the last harvest" |

## Step 1 — Moments (bare `df harvest` only)

Run the miner (stdlib, read-only on transcripts; never writes to a vault):

```bash
python3 -I "<skill dir>/scripts/harvest_moments.py" --max 5 [--since <value>]
```

`TRANSCRIPTS_DIR` / `HARVEST_STATE_FILE` from `local.config.md` are passed as `--dir` / `--state` when set. Each output line is a JSON moment: `uuid`, `ts`, `session_title`, `cwd_tail`, `kind` (`correction` / `decision` / `question`), `quote` (the user's own words, ≤200 chars).

Show `harvest.moments_header`, then a table: `#` · date · session title · kind · quote (verbatim; do not paraphrase or summarise). Quotes are shown in chat only; they are never written to any vault file as-is. When the miner prints nothing or fails, say `harvest.no_moments` and go on to Step 2 (free capture still works).

## Step 2 — One question block

Ask once (`harvest.q_block` for `UI_LANG`), then wait:

- With moments: the three reflection prompts (`harvest.reflect`) come first, then the four pair prompts and the area menu, exactly as `review.md` Step 1 item 1 (problem and solution required; why / prevention optional; area required, numbered menu from the area registry, preselect allowed). The user may reference moments by number ("from 2: …") but writes the pair text themselves.
- Free capture (`df harvest "<thought>"`): show the parsed parts back in one line, then ask only for what is missing (usually the solution) plus the area. A thought with no solution yet may be written with `solution:: 待定` / `solution:: TBD` only when the user says so, or without asking on a minimum day (today's `## Actions` says `minimum day` / `最低日`, `plan.md` Step 1); never invent one.

`skip` / `跳过` ends the mode with nothing written; moments shown in Step 1 are still marked seen (Step 4).

## Step 3 — Compare, privacy check, write

1. **Compare and merge:** run `review.md` Step 1a on each pair (same area first; merge only with the user's confirmation; a merged draft recombines only the user's own old and new words).
2. **Privacy:** when `PRIVACY_DENYLIST` is set, test every field of every pair against each regex (case-insensitive). On a hit, show `harvest.privacy_hit` with the matched words and wait for the choice: the user rewrites the wording, keeps the pair private (no `#share`), or cancels that pair. Nothing is written until they choose.
3. **Write:** follow `review.md` Step 1b, with **today's** daily note as the target instead of yesterday's (find by name; create the minimal note when missing; create `## Review` → `### 问题与解法` when missing). Append below any existing items; never rewrite earlier items except through a confirmed merge. A merge writes the `merged::` line into today's note.
4. **Link back to the task note** (only when the pair came from work tracked in a task note that has a `### Mine` subsection under `## Lessons learned`: the note the user names, or the one the current session is filed under; ask in the Step 2 block when it is unclear, and skip when there is none). Append one line under `### Mine`, below any existing items:
   `- <the pair's problem text, verbatim> ([<YYYY-MM-DD> pair · <area>](obsidian://open?vault=<daily vault folder name>&file=<URL-encoded vault-relative path of today's note, without .md>))`
   This copies the user's own words; never shorten, paraphrase or add to them. A private pair (no `#share`) is linked the same way. One line per pair; a merged pair links the note that holds it.
5. Do not set `reviewed` on any task: that stays with `df review`.

## Step 4 — Mark seen + closer

After the write (or a skip), mark every moment shown in Step 1 as seen, so the next run shows only new ones:

```bash
python3 -I "<skill dir>/scripts/harvest_moments.py" --mark-seen <uuid> [<uuid> ...]
```

Show `harvest.written` (N pairs written / merged, today's note name, area per pair), then `harvest.mine_linked` when Step 3 item 4 ran. No other prose.

## Rules

- One question turn (SKILL.md rule 1); the only allowed follow-ups are the missing-part ask (`review.pair_missing`), the Step 1a merge question and the privacy-hit choice.
- Pair text is verbatim, in the language the user wrote it in.
- Never read note bodies beyond the `problem::` scan of Step 1a, the target daily note itself, and the `### Mine` subsection of the task note in Step 3 item 4.
