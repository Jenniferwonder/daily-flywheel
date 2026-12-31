# Mode: comment (optional first-reader pass)

One round of first-reader critique on the **hand-edited working copy**. Optional: `df final` does **not** require this mode. When this mode completes successfully, stamp the task.

User-facing strings: `references/i18n.md` (`final.q_is_final`, `comment.labels`, `comment.score_advisory`, `comment.scorecard`, `final.not_final_stop`). Craft checklist: `references/article-craft.md`.

Task parts (`## Outcomes`, `## Review`, frontmatter, …) are named by their single-file place; when `scripts/task_paths.py` says `two-file`, use the map in `conventions.md` **Task layout**.

## Step −1 — Resolve target day

Same rule as `df ship` (`conventions.md` **Target day**): `df comment [date]`; default calendar today. Announce `shared.target_announce`. Stop on `shared.target_missing`.

Read:

1. `local.config.md`
2. **Target day's** daily note → main task link
3. That task file (`deliverable`, `## Depth brief`, `## Outcomes` v1, export path notes)
4. The **export-path** working markdown (body — required for critique)

Skip entirely when `deliverable` is not `article` or `script` (and path is not `pub-*` / `script-*`). Tell the user `df ship` was enough for that day.

## Step 1 — Final-draft gate

Ask `final.q_is_final` for `UI_LANG`, then wait.

- **no** → stop. Do **not** set `commented`. Show `final.not_final_stop`. Re-run after edits (or go to `df final`, which asks again).
- **yes** → continue.

## Step 2 — Scorecard + four-line critique

Score the **hand-edited** export file with the comment table in `article-craft.md` (labels: `comment.scorecard` for `UI_LANG`). Show `comment.score_advisory` with the percent and list failed boxes. `df final` requires 80% or more unless the user overrides. Judge the five value rows against the brief; a task with no brief (older pieces) fails Increment, so offer to add the prior-art scan. Judge every bar in the draft's own `lang` (task frontmatter, set by `df ship`): an English draft is not penalized for missing Chinese title formulas, and the reverse.

Also check that every claim traces to a record in the linked pair note; list any that doesn't. For a problem piece, check that each claim has a source and a reader can tell it is their problem.

Then four lines (`comment.labels`). No empty praise.

Offer to apply **only that single improvement** to the export-path file. Never edit frozen `## Outcomes` v1. Critique prose in `UI_LANG`; quote the draft as written.

Append a short pointer under task `## Review` (`comment: 已评 YYYY-MM-DD` + score percent) without pasting the whole critique essay if the Review section is already long — chat holds the scorecard and four lines.

## Step 3 — Stamp

Set task frontmatter:

```yaml
commented: YYYY-MM-DD
```

Use **calendar today** (execution day), not the target day. This field is a record only; it does not unlock `df final`.
