# Mode: mode (time mode + weekly capacity)

Triggers: `df mode`, `df mode switch`, `df mode full-time`, `df mode part-time`, `df mode capacity`, "切换模式", "改时间块". Reads and writes **only** `local.config.md` (keys `TIME_MODE` and `WEEKLY_CAPACITY`). Never touches the vault, the objective note, or today's task.

User-facing strings: `references/i18n.md` keys under `## mode` for `UI_LANG`.

## The two time modes

| `TIME_MODE` | Who it fits | How `df plan` sizes the day |
|-------------|-------------|-----------------------------|
| `full-time` (default when the key is missing) | Free hours vary day to day; creating is the main job | Asks "how many hours today?" and sizes **one deliverable** to the hours entered |
| `part-time` | A day job, caregiving, or study takes most of the week | Reads today's blocks from `WEEKLY_CAPACITY`; each block has a role; the week, not the day, owns the main deliverable |

Both modes share everything else: the daily review gate with its required problem + solution pair, `#share` sourcing, the privacy check, the post mirror, and every `goalDim`.

A day with 0 hours, in either mode, is a **minimum day**: one problem line counts as done (`plan.md` Step 1, "Minimum day").

## `WEEKLY_CAPACITY` shape

A YAML block list in `local.config.md`. One row per block:

```yaml
WEEKLY_CAPACITY:
  - days: Mon-Fri
    slot: daytime
    hours: 0.5
    role: capture
  - days: Mon-Fri
    slot: evening
    hours: 1.5
    role: build
  - days: Sat
    slot: any
    hours: 1.5
    role: distribute
  - days: Sun
    slot: any
    hours: 3
    role: ship+review
```

Values above are invented placeholders. `days` accepts `Mon`…`Sun`, ranges (`Mon-Fri`), or comma lists (`Tue,Thu`). Roles:

| Role | What `df plan` schedules into it |
|------|----------------------------------|
| `work` | Day-job time. Only when `WORK_TRACKER_JQL` is set and the mode is `part-time`: `df plan` lists the tracker's open items (`plan.md` Step 4) plus one content-sharing and one career slice; `df review` asks their status (`review.md` Step 1). `scripts/work_block.py` decides. Full-time mode never plans work, so `df mode full-time` turns it off for any day |
| `capture` | Nothing to draft. A slot for noticing problems/solutions and tagging `#share` lines; may be inside work hours, so never public drafting |
| `build` | A slice of the week's main piece, or a product / career slice that feeds it |
| `distribute` | Cross-posts and short derivatives of the week's main piece; replies; no new topic |
| `ship+review` | Finish and publish the week's main piece; on ISO Sunday also the weekly review gate |

## Subcommands

### `df mode` (show)

Print the current `TIME_MODE` (`mode.current`). In part-time, also print the `WEEKLY_CAPACITY` table and the weekly total. If the key is missing, say it defaults to full-time and offer `df mode part-time`.

### `df mode switch` / `df mode full-time` / `df mode part-time`

1. `switch` flips the current value; the named forms set it explicitly.
2. Switching to `part-time` with an empty or missing `WEEKLY_CAPACITY`: ask `mode.q_capacity` once (one question block, rule 1), then write both keys.
3. Edit **only** the `TIME_MODE` line (and `WEEKLY_CAPACITY` block when just collected). Preserve every other line byte for byte.
4. Confirm in one line (`mode.switched`). The switch applies from the next `df plan`; today's task is not re-planned.

### `df mode capacity`

1. Show the current table (or "none yet").
2. Ask `mode.q_capacity_edit` once: change hours or role of any row, add a row, or remove one (e.g. "Sat 1h → 2h", "Wed evening off").
3. Write the new `WEEKLY_CAPACITY` block. Show a one-line before → after per changed row (`mode.capacity_saved`).
4. Allowed in full-time too: the table is stored for the next switch.

A **one-day** change never comes here: `df plan` Step 1 ("keep / change today") adjusts only today's budget and does not write config.

## Weekly capacity nudge (owned by `df plan` Step 0b)

On the ISO-Sunday weekly gate in part-time mode, compare each block's planned hours against the week's actual time (`耗时` in task `## Review`, plus any "change today" overrides noted on the daily). If one block was off by ≥30% on ≥3 of its days, add `mode.nudge` as one extra item in the weekly confirmation block, with a proposed table. Write `WEEKLY_CAPACITY` only on an explicit yes.

## Privacy

Real hours live only in the gitignored `local.config.md`. Examples in this repository use invented values.
