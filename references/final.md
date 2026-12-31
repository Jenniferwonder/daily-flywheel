# Mode: final (illustrate, calibrate, hand off)

Locks the working copy as final, then (for articles) illustrates + uploads images, calibrates v1→final rules, and hands off publish slots. Run after human edits (and optionally after `df comment`).

User-facing strings: `references/i18n.md` keys under `## comment / final`.

Task parts (`## Outcomes`, `## Review`, frontmatter, …) are named by their single-file place; when `scripts/task_paths.py` says `two-file`, use the map in `conventions.md` **Task layout**.

## Step −1 — Resolve target day

Same rule as `df ship` (`conventions.md` **Target day**): `df final [date]`; default calendar today. Announce `shared.target_announce`. Stop on `shared.target_missing`.

Read:

1. `local.config.md` (including optional `OSS_*`)
2. `local.article.config.md` — **required** when `deliverable: article` (or path is `pub-*`)
3. `local.article.memory.md` if present (active rules for the draft's `lang`: `[all]` + `[zh]`/`[en]`; untagged = `[zh]`; incremental)

The article language is the task's `lang` frontmatter set by `df ship`; never re-resolve it here.
4. **Target day's** daily note + main task file
5. Export-path working file and frozen task `## Outcomes` v1

## Step 0 — Resolve deliverable type

1. Prefer task frontmatter `deliverable`: `article` | `script` | `other`
2. Else infer from export path / slug: `pub-` → article, `script-` → script
3. If still unclear, ask one line and write `deliverable` onto the task before continuing

If type is `other` (or no pub/script artifact exists): **stop**. No illustrate, no calibrate-as-article. Point them to tomorrow's `df review`.

If type is `script`: the working file is `{id}-script.md` inside the pack under `SCRIPT_PACK_DIR`. On **yes** in Step 1, copy/lock it to `{id}-script-final.md` in the **same** pack (do not move the pack into the notes vault). Fill shot-list / editing / publishing if they are still stubs. In chat name the pack folder only — no OS paths.

## Step 1 — Final-draft gate (always)

Ask `final.q_is_final` for `UI_LANG`, then wait.

- **no** → stop everything (no images, no OSS, no memory write). Write `final.pending_marker` under task `## Review`. Show `final.not_final_stop`. Re-run after edits. If `df comment` earlier said yes, **this answer wins**.
- **yes** → re-run the **problem gate** (`ship.md` Step 2b, including `scripts/check_pair.py`) first. For a solution piece, 解法 / Solution must also report a real result; a `pending` result stops here (`final.gate_problem_result`). A problem piece states what is still open instead. Then run the **privacy check** (`conventions.md`) on the final working file when `PRIVACY_DENYLIST` is set. Any hit stops here (no images, no calibrate) and lists `line: match`; re-run after the user fixes them. No hit → continue.

## Step 1b — Quality bar (before any image or upload)

For `article` / `script`, a score of 80% or more is required, value rows included. Score the current file now with the scorecard (`article-craft.md`), even when `df comment` left a percent, because the draft may have changed since. 80% or more → continue. Lower → list the failed rows, value rows first, and stop. The user may override by saying so; record the override.

**Proof must still be there.** Whatever the score, a failed Proof row stops here, because hand edits can cut a proof or add a claim. Name the claims with none. Skip this stop when the brief already records "publish anyway"; if the user says it now, record it there.

## Step 2 — Illustrate + OSS (articles only)

Skip this entire step when `deliverable: script`.

Skip if config sets `cover: false` and `max_inline_images: 0`.

Budget: `illustrate_timebox_min` (default 45). Say the budget out loud.

### Visual defaults (from `local.article.config.md`)

If present, treat these as **hard constraints** for every cover/inline image in this run (do not auto-pick a conflicting palette/rendering):

| Key | Meaning |
|-----|---------|
| `illustrate_style` | e.g. `sketch-notes` |
| `illustrate_palette` | e.g. `warm` |
| `illustrate_rendering` | e.g. `hand-drawn` |
| `illustrate_cover_title` | `centered` → cover title block must be horizontally centered (upper-middle); never corner/side |
| `illustrate_visual_ref` | optional style note path — read before prompting |
| `illustrate_style_refs` | optional PNG paths — pass as style reference images when the backend allows |

Also honor baoyu `EXTEND.md` under the notes vault `.baoyu-skills/` when it agrees with the above.

State the assumed style/palette/rendering/cover-title rule in one line before generating.

Order:

1. **Cover** via `baoyu-cover-image` when `cover: true` → `images_dir_pattern` (enforce `illustrate_cover_title` in the prompt)
2. **Inline images** via `baoyu-article-illustrator`, capped at `max_inline_images`
3. When `illustrate_confirm: false`, invoke baoyu skills with skip-confirm wording so their confirmation gate does not burn the timebox
4. On timebox breach: drop remaining inline images first, **keep the cover**, link what exists into the export-path markdown

### Step 2b — OSS upload + rewrite

If `local.config.md` has non-empty `OSS_BUCKET` and `OSS_ACCESS_KEY_ID`:

```bash
python "{{SKILL_DIR}}/scripts/oss_upload_images.py" "{{export-path-article.md}}"
```

`{{SKILL_DIR}}` is this skill's directory. Script must leave no local `imgs/` refs in the export-path body/cover.

If OSS keys are missing: one line that hosting was skipped; do not invent credentials; do not commit secrets.

## Step 3 — Calibrate (article and script)

1. Diff frozen `## Outcomes` v1 (two-file: the tracking note's `## Outcomes`, to the end of that file) against the export-path file (script: same if v1 exists; if Outcomes has no prose body, skip with one line).
2. Derive **at most 5** executable rewrite rules (not an essay). Rules must stay abstract — **no private goal totals, account names, or ladder thresholds** in `local.article.memory.md`.
3. Append to `local.article.memory.md` with today's date, each rule prefixed with a language tag: `[zh]` or `[en]` when the rule depends on that language (title idioms, punctuation, word choice), `[all]` when it is about structure, evidence, or voice. **Incremental:** add a rule only if it does not duplicate or contradict an existing rule, house style, or comment/scorecard bars. Do **not** drop older rules to keep a count of 7. User may still hand-edit or delete.
4. Tell the user they may edit or delete rules in that gitignored file.

## Step 3b — English version, pair record

1. **English counterpart:** after the Chinese final is locked, write `<final name>.en.md` beside it: same claims and evidence, idiomatic English, not word for word. The user checks it. Run the privacy check on it too. The post mirror publishes both.
2. **Pair:** `pair_store.py add <pair> explained "<title> · zh + en · <link to the final note, or its URL>"` for each pair in `ps:`. The link is what makes it count in the pair's score. Its share state is then "final, not published" until `df review` finds a link. Draft one `### Content` line and show it.

## Step 4 — Publish handoff

Phase 0 does not auto-publish.

- Point at the export-path working markdown (post-OSS links for articles; scripts: pack `{id}-script-final.md`)
- For each key in `PUBLISH_SLOTS`, follow `publish_export` in `local.article.config.md`; skip missing entries in one line. If an entry carries a `lang:` note (e.g. `lang: zh`), list it only when it matches the draft's `lang`; entries without a note are always listed
- Do not demand publish URLs tonight; tomorrow `df review` syncs YAML → task, and (when `POST_MIRROR_DIR` is set) mirrors the published article to the public post repo (`conventions.md` **Post mirror**)

Append under task `## Outcomes` (do not overwrite v1 body):

- `终稿路径:` pack folder + filename (vault-relative / `SCRIPT_PACK_DIR/<folder>`). **No OS path.**
- `配图目录:` when relevant (articles only)

In the tracking note, set `status: Done` / `DateDone` when the deliverable path exists; else leave `In Progress`.

Close with `final.closer` for `UI_LANG`.
