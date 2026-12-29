# scripts

## `trendradar_hot_topics.py`

Query a local [TrendRadar](https://github.com/sansan0/TrendRadar) clone for AI-themed
hot items and optionally write `HOT_TOPICS_FILE`. Does not copy the crawler.

```bash
python scripts/trendradar_hot_topics.py --write
python scripts/trendradar_hot_topics.py --crawl --write
```

`TRENDRADAR_DIR` / `CODESPACE_DIR` come from `local.config.md`. Clone only under `CODESPACE_DIR`.
Requires `uv` on PATH. Windows consoles need `PYTHONUTF8=1`.

## `oss_upload_images.py`

Upload local images referenced by an article markdown file to Aliyun OSS, rewrite
those links to public HTTPS URLs, and fail if any local `imgs/` refs remain.

### Config (gitignored)

Add these keys to `local.config.md` (never commit real values):

| Key | Meaning |
|-----|---------|
| `OSS_ENDPOINT` | e.g. `oss-cn-shanghai.aliyuncs.com` |
| `OSS_BUCKET` | bucket name |
| `OSS_PREFIX` | object key prefix, e.g. `articles/` |
| `OSS_ACCESS_KEY_ID` | RAM AccessKey id |
| `OSS_ACCESS_KEY_SECRET` | RAM AccessKey secret |
| `OSS_PUBLIC_BASE` | public base URL, e.g. `https://my-bucket.oss-cn-shanghai.aliyuncs.com` |

Environment variables with the same names override the file.

### Usage

```bash
python scripts/oss_upload_images.py path/to/pub-slug/pub-slug.md --dry-run
python scripts/oss_upload_images.py path/to/pub-slug/pub-slug.md
```

Stdlib only. Invoked by `df final` after illustrations and before publish handoff.

## `harvest_moments.py`

List "moments" from Claude Code transcripts for `df harvest`: the user's own corrections,
decisions (answers to multiple-choice questions) and questions, newest first. Evidence only:
it never writes to a vault and never drafts a problem + solution pair (`df harvest` drafts from the
current session itself, `references/pairs.md`).

```bash
python3 -I scripts/harvest_moments.py                # since the last harvest (first run: 1 day)
python3 -I scripts/harvest_moments.py --since 7d --max 10
python3 -I scripts/harvest_moments.py --count        # number of unseen moments (used by reminders)
python3 -I scripts/harvest_moments.py --mark-seen <uuid> [<uuid> ...]
python3 -I scripts/harvest_moments.py --mark-session <session id>   # one session, last run unchanged
```

`TRANSCRIPTS_DIR` / `HARVEST_STATE_FILE` (env vars or `--dir` / `--state`) override the defaults
`~/.claude/projects` and `~/.claude/state/df-harvest.json`. Stdlib only. Tests:
`python3 -I -m unittest discover -s tests`.

## `task_paths.py`

Print where a task's parts live: its tracking note, content note and frozen v1 draft, for the single-file
layout (default) or the two-file one (`TASK_NOTES_DIR` + `TASK_INDEX_DIR` set). Accepts a task name, a
wikilink or the path of any of its files. `check_pair.py`, `done_targets.py` and `yesterday_work.py` use it.

```bash
python3 -I scripts/task_paths.py cpe-demo
```

## `check_pair.py`

Check that a task note's `ps:` links one valid problem + solution pair (block ID
`^ps-<area>-YYYYMMDD` on a list item with `problem::` and `solution::`). `--public` also checks
the six `## Problem` fields and the confirm marker. One JSON line per note; exit 0 only
when every note passes. `df ship` Step 2b and `df final` Step 1 run it.

```bash
python3 -I scripts/check_pair.py "$DAILY_VAULT/Tasks/New/Backlog/cpe-demo.md" --public
```

**Hard gate (optional):** a Claude Code `PreToolUse` hook on `Edit|Write|MultiEdit` can run
it on the edited text whenever an edit changes a task's `## Outcomes` or writes its `drafts/<slug>-v1.md`, and deny the edit on a
non-zero exit. That turns the prose gate into a hook the agent cannot skip.

## `done_targets.py`

Read-only. List what `df done` can link a finished piece of work to, as one JSON object:
today's daily note, open task notes in `Tasks/New/{Backlog,Todo}` (linked from today first,
then `In Progress`), every pair with a block ID (newest first, with the exact `ps:` value), and the
area registry minus retired areas. Ranking by meaning is left to the agent (`references/done.md`).

```bash
python3 -I scripts/done_targets.py --today 2030-01-02
```

## `work_block.py`

Print `on` when today (or `--date`) has a part-time `work` block and `WORK_TRACKER_JQL` is
set; otherwise `off`. Full-time mode is always `off`. `df plan` Step 4 and `df review` Step 1
read it before planning or asking about day-job items.

```bash
python3 -I scripts/work_block.py --date 2030-01-02 --json
```

## `yesterday_work.py`

List the notes worked on yesterday (or `--date`): notes under `REVIEW_DRAFT_DIRS` and
`{{DAILY_VAULT}}/Tasks` whose `DateStarted`, `claude_sessions` date or (task notes only)
`DateModified` matches, with title, area and short evidence. `df review` Step 1 drafts one
problem + solution pair per row from it. Read-only; prints a JSON list (`[]` for a quiet day).

```bash
python3 -I scripts/yesterday_work.py --date 2030-01-02
```
