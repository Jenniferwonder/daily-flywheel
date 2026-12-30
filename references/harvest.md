# Mode: harvest (capture problem + solution pairs any time)

Triggers: `df harvest`, `df ps`, `记一下`, `捕捉想法`, "capture a thought". Runs at any time of day, as often as wanted, best at the end of a piece of work and in the same session. It writes problem + solution pairs into **today's** daily note, so the next morning's `df review` finds yesterday already has pairs and only asks "add more or done?".

How a pair is drafted, shown, answered, compared, written and linked is defined once, in `pairs.md`. This file holds only what is specific to harvest.

## Forms

| Command | Behaviour |
|---|---|
| `df harvest` | Suggest pairs from the current session (Step 1), then one question block (Step 2) |
| `df harvest "<thought>"` | Free capture, no drafts. The quoted text is the problem, or problem + solution when the user wrote both (split on `→`, `->`, `；解法` / `; solution`, or a line break). Go to Step 2 |
| `df harvest --since <YYYY-MM-DD\|Nd>` | No session drafts: show past prompts from that window as evidence (Step 1b), then Step 2 |

## Step 1 — Draft from the session (bare `df harvest`)

Source: the conversation already in context. Don't parse transcripts for it.

1. **Name the goal** in one line for yourself: what the user was trying to achieve and why, from their requests, corrections, choices and approvals. Tool output, code and debugging may support a solution (was it done, did it work); they are never where a problem comes from.
2. **Find the session's task note** (for `From`, `ps:` and `## Lessons learned`): the note whose frontmatter `claude_sessions` lists `$CLAUDE_CODE_SESSION_ID`; in the two-file layout the list may be in the index note, whose content note is then the task note (`rg -l "$CLAUDE_CODE_SESSION_ID"` in the `REVIEW_DRAFT_DIRS` folders and `{{DAILY_VAULT}}/Tasks`; skip monthly ad-hoc notes), else the note the user worked on by name in this session. None → `From` is `this session` / `本次会话`. Its link note is defined in `pairs.md` 6.
3. **Draft 0–3 pairs** with `pairs.md` 1 and 2. A session that served several goals may give one draft per goal; don't split one goal into several drafts to fill the table. With nothing that passes the value check, show `harvest.draft_empty` in place of the table.

A session with no usable work in it (just started, or only this command) goes to Step 1b instead.

## Step 1b — Past prompts as evidence (no usable work, or `--since`)

Run the miner (stdlib, read-only on transcripts; never writes to a vault):

```bash
python3 -I "<skill dir>/scripts/harvest_moments.py" --max 5 [--since <value>]
```

`TRANSCRIPTS_DIR` / `HARVEST_STATE_FILE` from `local.config.md` are passed as `--dir` / `--state` when set. Each output line is a JSON moment: `uuid`, `ts`, `session_title`, `cwd_tail`, `kind` (`correction` / `decision` / `question`), `quote` (the user's own words, ≤200 chars).

Show `harvest.moments_header`, then a table: `#` · date · session title · kind · quote (verbatim; do not paraphrase or summarise), then `harvest.reflect`. **Moments are evidence, never drafts:** don't turn one into a problem or a solution. The user may refer to one by number ("from 2: …"). Quotes are shown in chat only; they are never written to any vault file as-is. When the miner prints nothing or fails, say `harvest.no_moments` and go on.

## Step 2 — One question block

Ask once (`harvest.q_block` for `UI_LANG`, which holds the shared `pair.block`), then wait. Parse the reply with `pairs.md` 3.

- With moments or no drafts, leave out the table and the row replies (`ok`, `edit`, `skip`, `separate`).
- Free capture: show the parsed parts back in one line, then ask only for what is missing (usually the solution) plus the area. A problem alone is a complete capture; never ask for or invent a solution.

`skip` / `跳过`, or a reply that accepts nothing, ends the mode with nothing written; Step 4 still runs.

## Step 3 — Check, write, link

1. `pairs.md` 4 (compare, privacy) and 5 (write), with **today's** daily note as the target.
2. `pairs.md` 6: link accepted rows to the session's task note through `ps:`.
3. **Lessons learned line** (only when the pair came from work tracked in a note that has a `## Lessons learned` section: the note the user names, else the session's task note; skip when there is none). Append one line straight under `## Lessons learned` (no sub-heading since 2026-12-29; an old note that still has `### Mine` gets the line under it), below any existing items:
   `- <the pair's problem text, verbatim> ([<YYYY-MM-DD> pair · <area>](obsidian://open?vault=<daily vault folder name>&file=<URL-encoded vault-relative path of the daily note that holds the pair, without .md>))`
   This copies the pair as the user accepted or wrote it; never shorten, paraphrase or add to it. A private pair (no `#share`) is linked the same way. One line per pair; skip a pair that already has its line there.
4. Do not set `reviewed` on any task: that stays with `df review`.

After writing, show each pair's level and next step (`pair.level`); the user may add a record in the same reply. A repeat of an existing pair adds to that pair note, shared or not.

## Step 4 — Mark seen + closer

So the "unharvested moments" reminder counts only what is still open, after the write or a skip:

```bash
# after Step 1 (session drafts): this session's prompts only; other sessions stay unseen
python3 -I "<skill dir>/scripts/harvest_moments.py" --mark-session "$CLAUDE_CODE_SESSION_ID"
# after Step 1b: the moments shown
python3 -I "<skill dir>/scripts/harvest_moments.py" --mark-seen <uuid> [<uuid> ...]
```

Pass `--dir` / `--state` as in Step 1b. Skip `--mark-session` when the variable is empty.

When something was written, show `harvest.written` (N pairs written or added to, today's note name, area per pair), then `harvest.mine_linked` when Step 3 item 3 ran. No other prose.

## Rules

- One question turn (SKILL.md rule 1); the only allowed follow-ups are the missing-part ask (`pair.missing`), `pair.similar` and the privacy-hit choice.
- `new:` text and free captures are verbatim, in the language the user wrote them in. Drafts follow `UI_LANG`.
- Never read note bodies beyond the `problem::` scan, the target daily note itself, and the `## Lessons learned` section of the task note.
