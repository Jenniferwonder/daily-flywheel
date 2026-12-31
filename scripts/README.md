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

## `pair_store.py`

Read and write pair notes: one note per problem + solution pair in `{{DAILY_VAULT}}/{{PAIRS_DIR}}`
(default `Pairs`), named `ps-NNNN-<slug>.md`. The number is never reused and the name never changes,
so links survive wording and area changes. Every addition is a dated record (`plan`, `tried`,
`evidence`, `why`, `explained`, `shared`, `proven`, …; `references/pairs.md`); `solve` sets the
current solution and keeps its history. `<pair>` is a note name, a `[[wikilink]]` or a path. Every
write prints JSON.

```bash
python3 -I scripts/pair_store.py new --problem "..." --area time-management [--plan "..."] [--private]
python3 -I scripts/pair_store.py add ps-0001-slug tried "did X → worked"
python3 -I scripts/pair_store.py solve ps-0001-slug "what works now"
python3 -I scripts/pair_store.py views ps-0001-slug 320 --piece example.com/post   # append a view count to a shared piece
python3 -I scripts/pair_store.py list
```

## `pair_depth.py`

Read-only. Work out each pair's level (0 Captured → 5 Proven), share state and readiness (problem
piece, solution piece, re-share) from its records. Default prints every pair as JSON; `--since
YYYY-MM-DD` lists pairs with a counting record since that day; `--suggest` picks the pair to deepen
next; `--check` lists anything out of sync (empty list = fine). `df review`, `df plan` and
`df deepen` use it; the vault's problem-solution dashboard mirrors the same level rule.

```bash
python3 -I scripts/pair_depth.py --check
```

## `problem_map.py`

For `df roots`. `map` (read-only) lists every area with its number, pairs (level, `why` records) and
the fundamental problems it belongs to. `new` / `status` / `areas` / `add` manage problem notes in
`PROBLEMS_DIR` (numbers never reused, at most `PROBLEMS_MAX_ACTIVE` active); `outline` prints a
problem's book outline with its gaps. `area add|rename|merge|retire` and `move` change areas: they
print the files they would change and write only with `--apply`, keep each area's number, and log a
dated line in the registry's `history:` and in each problem note touched.

`opportunities` (read-only) ranks the problems as product opportunities with score, stage, next step and
what is due for a re-check; `focus` picks the one being worked on; `gate` appends a go / park / kill
decision (`references/opportunity.md`). `views/df-scores.js` is the Dataview twin of these numbers.

```bash
python3 -I scripts/problem_map.py map
python3 -I scripts/problem_map.py opportunities
python3 -I scripts/problem_map.py area rename old-name new-name          # dry run
python3 -I scripts/problem_map.py area rename old-name new-name --apply
```

## `migrate_pairs.py`

One-time move of old daily-note pair lines (`problem::` / `solution::`) into pair notes, in two
steps. `plan` writes a proposal and changes nothing: each old solution is split into plans (parts
starting `plan:` / `I'll` / `计划`) and tried entries marked `→ worked`, which you check. `apply`
backs up every file it changes, creates the notes, replaces each daily line with a `pair::` link
(keeping `merged::` lines) and repoints `ps:` block links. A `ps:` that links a whole daily note
rather than a block is not repointed: fix it by hand (`check_pair.py` reports it).

```bash
python3 -I scripts/migrate_pairs.py plan  /tmp/pair-migration.json
python3 -I scripts/migrate_pairs.py apply /tmp/pair-migration.json ~/backups/pair-migration/
```

## `check_pair.py`

Check that a task note's `ps:` links one valid problem + solution pair: a pair note
(`[[ps-NNNN-slug]]`) with a problem and at least one plan, tried, solution or evidence record, or an
old daily-note block ID (`^ps-<area>-YYYYMMDD` on a list item with `problem::` and `solution::`). `--public` also checks
the six `## Problem` fields and the confirm marker. One JSON line per note; exit 0 only
when every note passes. `df ship` Step 2b and `df final` Step 1 run it.

```bash
python3 -I scripts/check_pair.py "$DAILY_VAULT/Tasks/New/Backlog/cpe-demo.md" --public
```

**Hard gate (optional):** a Claude Code `PreToolUse` hook on `Edit|Write|MultiEdit` can run
it on the edited text whenever an edit changes a task's `## Outcomes`, and deny the edit on a
non-zero exit. That turns the prose gate into a hook the agent cannot skip.

## `done_targets.py`

Read-only. List what `df done` can link a finished piece of work to, as one JSON object:
today's daily note, open task notes in `Tasks/New/{Backlog,Todo}` (linked from today first,
then `In Progress`), every pair note and every old pair with a block ID (newest first, with the exact
`ps:` value), and the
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
`DateModified` matches (in the two-file layout, also a session date in the index note), with title, area and short evidence. `df review` Step 1 drafts one
problem + solution pair per row from it. Read-only; prints a JSON list (`[]` for a quiet day).

```bash
python3 -I scripts/yesterday_work.py --date 2030-01-02
```
