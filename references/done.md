# Mode: done (log finished work any time, linked to a pair and an area)

Triggers: `df done "<what I finished>"`, `df progress`, `记进度`, `做完了`, "log progress". Runs at any time of day, as often as wanted.

The done item goes into the related **task note**, never into the daily note: checkboxes live only on the task file `## Actions` (`conventions.md` **Daily note**), and each daily note's `### Done` Tasks query (`done` / `(done on <date>)`) already lists every item ticked that day, from any note. The task is tied to the problem it answers through its frontmatter `ps:` (a pair's block ID, `conventions.md` **Problem link**) and `area:`.

The agent suggests the task, the pair and the area: that is metadata, so it may preselect them. It never writes a pair's problem or solution text; a new pair is written by the user through the `df harvest` flow (SKILL.md rules 7b, 7d).

Task parts are named by their single-file place; when `scripts/task_paths.py` says `two-file`, use the map in `conventions.md` **Task layout** (actions, `ps:`, `status` and `DateDone` are in the tracking note).

## Step 1 — Gather (read-only)

```bash
python3 -I "<skill dir>/scripts/done_targets.py" [--today YYYY-MM-DD]
```

`DAILY_VAULT` and `PAIR_AREAS_FILE` come from `local.config.md` (or `--daily-vault` / `--areas-file`). The JSON holds:

- `today`: the date and today's daily note path (null when missing).
- `tasks`: open task notes (status not `Done`) in `Tasks/New/Backlog` and `Tasks/New/Todo`, plus every open tracking note in `TASK_INDEX_DIR` in the two-file layout, with `title`, `status`, `tags`, `ps`, `area`, `open_actions` (unchecked `## Actions` items) and `linked_today`. Already ordered: linked from today first, then `In Progress`, then by name.
- `pairs`: every pair with a block ID: `ref` (the exact `ps:` value), `date`, `area`, `problem`, `has_solution`, `share`. Newest first.
- `areas`: the registry menu, `n` = fixed number, retired areas left out, with pair counts.

Read no note bodies beyond this output, the chosen task note, today's daily note and the objective's `## 维度字典` (only when a new task is needed).

## Step 2 — One question block

Rank by meaning, not shared keywords, and show `done.q_block` (`i18n.md`) once, then wait:

- **(a) Task:** the 3–5 most related tasks, numbered, then `0. new task note`. Keep the script's order as the tie-break. When the user's text matches one of a task's `open_actions`, say so on that row: picking it ticks that checkbox instead of adding a line.
- **(b) Pair:** the 3 most related pairs (`problem` text and area per row), then `0. new pair (df harvest)` and `-. no pair yet`. Rank pairs in the chosen task's current `area` first. Preselect the pair already in the task's `ps:` when it fits.
- **(c) Area:** asked only when (b) is `0` or `-`: the registry menu (`conventions.md` **Area registry**), with a preselect. With an existing pair the area is that pair's `area::`.
- **(d) New task** (only when (a) is `0`): a file name `<prefix>-<kebab-slug>` (suggest one), and `goalDim` / `goalStep` from the objective's `## 维度字典`, preselected. `goalDim` is a hard gate (`conventions.md` field notes); never create a task without it.
- **(e) Finish the task?** "Mark the whole task Done too?" Default **no**.

**Nothing related:** when no task or pair is clearly about the same work, say `done.no_match`, still show the closest ones (so the user can pick one that fits better than it looked), and keep `0` / `-` as the default. Never pick for the user silently.

A reply of defaults (`ok`, `好`) takes every preselect. `skip` / `跳过` ends the mode with nothing written.

## Step 3 — Write

Run the privacy check first when `PRIVACY_DENYLIST` is set: test the done text (and a new task name) case-insensitively; on a hit, show `pair.privacy_hit` and wait. Then:

1. **New pair** ((b) = `0`): run `harvest.md` Step 2 as a free capture (no drafts; the done text is context, not the pair) and Step 3. Use the block ID it writes as the pair `ref`.
2. **New task** ((a) = `0`): create `Tasks/New/Backlog/<name>.md` from the task template (`conventions.md` **Task file**; two-file: the **New task** steps in **Task layout**), with `DateStarted: <today>`, `status: In Progress`, `deliverable:` empty (not a publish piece), and the chosen `goalDim` / `goalStep`.
2b. **Try record:** when a pair is linked, ask in the same block whether it worked, and `pair_store.py add <pair> tried "<done text> → worked|partly|didn't"`.
3. **Done item**, in the task's `## Actions` (create the heading when missing):
   - matched open checkbox → change `- [ ]` to `- [x]` and append ` ✅ <today>` (keep its `🛫` date);
   - otherwise append `- [x] <the user's text, verbatim> 🛫 <today> ✅ <today>` below the last item.
   The `✅ YYYY-MM-DD` date is what the daily note's Done query reads; always calendar today (`conventions.md` **Tasks plugin syntax**).
4. **Links**, in the task's frontmatter:
   - `ps:`: add the pair `ref` when it is not there. One value stays a string; a second turns `ps:` into a YAML list. Never remove or reorder an existing value.
   - `area:` (two-file: in the content note when `WORK_INDEX_CMD` syncs it): add the pair's area (or the (c) choice) when not there; a list when several.
   - (b) = `-` writes `area:` only.
5. **Finish** ((e) = yes): `status: Done`, `DateDone: <today>`.
6. **Daily note**: find today's note by name; when missing, create it fully rendered (`conventions.md` **Daily note** shape). If no `- task::` line links this task, write `- task:: [<file name>](<relative path>)`: fill an empty `- task::` placeholder when there is one, else add the line after the last `- task::` line (or after `- Prev::`). Never add a second line for the same task.

New areas follow the registry rules (append with the next number, in the same write).

## Step 4 — Check + closer

When a pair was linked, run `python3 -I "<skill dir>/scripts/check_pair.py" <task.md>`; a non-zero exit is reported with its `reasons` and left for the user to fix (never rewrite a pair to make it pass). Then show `done.written`. No other prose.

## Rules

- One question turn (SKILL.md rule 1). The only allowed follow-ups are the `df harvest` pair prompts for a new pair, the privacy-hit choice, and a goalDim re-ask when the reply gave none.
- The done text is written verbatim, in the user's language.
- Never set `reviewed` on any task: that stays with `df review`.
- Never write a checkbox into the daily note.
