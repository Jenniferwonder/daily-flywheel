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
it never writes to a vault and never drafts a problem + solution pair.

```bash
python3 -I scripts/harvest_moments.py                # since the last harvest (first run: 1 day)
python3 -I scripts/harvest_moments.py --since 7d --max 10
python3 -I scripts/harvest_moments.py --count        # number of unseen moments (used by reminders)
python3 -I scripts/harvest_moments.py --mark-seen <uuid> [<uuid> ...]
```

`TRANSCRIPTS_DIR` / `HARVEST_STATE_FILE` (env vars or `--dir` / `--state`) override the defaults
`~/.claude/projects` and `~/.claude/state/df-harvest.json`. Stdlib only. Tests:
`python3 -I -m unittest discover -s tests`.
