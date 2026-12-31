# local.config

Copy this file to `local.config.md` in the same directory and fill in your own
paths. `local.config.md` is gitignored and never committed.

The skill reads these keys at the start of every mode. It will refuse to run
rather than guess a vault path.

```yaml
# Parent directory shared by your vaults. Used to expand the two below.
# Only needed if DAILY_VAULT / NOTES_VAULT are left as defaults.
ROOT_DIR: D:\YourFolder

# Vault holding daily notes, tasks, and projects.
# Everything the skill writes goes here. Required.
# Defaults to {{ROOT_DIR}}\Daily
DAILY_VAULT: D:\YourFolder\Daily

# Optional second vault of existing notes. Read-only.
# Used only to avoid recommending a topic you have already written about.
# Leave blank to skip dedup scanning entirely.
NOTES_VAULT: D:\YourFolder\Notes

# Written into the `owner` frontmatter field of generated task files.
OWNER: YourName

# UI + vault prose language for agent chat and generated note prose: zh | en
# Default zh. Vault schema keys (## Actions, ## Review, frontmatter names) stay fixed.
# Article/script draft language can override via local.article.config `draft_language`.
LANGUAGE: zh

# North-star objective note: your goal, its checkable milestones, and the
# rolling This Year / This Month / This Week focus.
# Path relative to DAILY_VAULT. Created by `df init` if missing. Required.
OBJECTIVE_FILE: Projects\Scope\my-north-star.md

# Optional capability sub-project note: skill profile, engineering milestones,
# covered topics, open questions. Leave blank to keep all of it on OBJECTIVE_FILE.
CAPABILITY_FILE: Projects\Scope\Skills\my-capability-project.md

# Frontmatter keys on task / article notes that store publish URLs.
# Comma-separated, in the order you want to be asked. Required for link sync.
# Use whatever names match your vault schema — the skill never hardcodes them.
PUBLISH_SLOTS: pub_a, pub_b, pub_c

# Optional. Fixed area numbers for problem + solution pairs (a note in DAILY_VAULT).
# Frontmatter `areas:` list (number = position) + `retired:` list. Created on first use.
PAIR_AREAS_FILE: Daily\ref-ps-pair-areas.md

# Optional. Heading in each daily note that holds the day's pair:: lines (default ### Pairs).
# Renamed it? List the old heading(s) in PAIRS_HEADING_ALIASES (comma-separated) so older notes still count.
PAIRS_HEADING: ### Pairs
PAIRS_HEADING_ALIASES:

# Optional. Templates, relative to DAILY_VAULT. Unset daily template = minimal skeleton (conventions.md Daily note).
DAILY_TEMPLATE: Templates/daily.md
WEEKLY_TEMPLATE: Templates/weekly.md
MONTHLY_TEMPLATE: Templates/monthly.md

# Pair notes (one per problem + solution pair), relative to DAILY_VAULT.
PAIRS_DIR: Pairs
# Evidence entries a problem piece needs (at least one own and one from others).
PROBLEM_EVIDENCE_MIN: 3

# df roots (references/roots.md). Fundamental-problem notes, relative to DAILY_VAULT, and how many may be active.
PROBLEMS_DIR: Projects\Scope\Problems
PROBLEMS_MAX_ACTIVE: 3
# Product track (references/opportunity.md): one handbook folder per opportunity, relative to DAILY_VAULT.
OPPORTUNITIES_DIR: Projects\Scope\Opportunities
# Optional. Files that follow an area rename or merge: a JSON whose areas[].area / defaults values name areas,
# a folder of <area>.md notes (relative to DAILY_VAULT), extra folders whose notes carry `area:` (relative to NOTES_VAULT).
AREA_MAP_FILE:
AREA_NOTES_DIR:
AREA_EXTRA_DIRS:

# Optional. Last-7-day sourced topics for df plan (gitignored).
# Copy local.hot-topics.example.md → local.hot-topics.md
HOT_TOPICS_FILE: local.hot-topics.md

# Third-party clones. Always clone into CODESPACE_DIR; never another folder.
CODESPACE_DIR: D:\YourFolder\Codespace
TRENDRADAR_DIR: D:\YourFolder\Codespace\TrendRadar

# Optional. df study: question-driven reading-learning loop producing
# Anki-compatible knowledge cards. STUDY_CARDS_DIR is the only write-allowed
# exception to the read-only NOTES_VAULT rule. STUDY_TYPES is extensible
# (book / tutorial / codebase / video). Leave blank to disable study.
STUDY_CARDS_DIR:
STUDY_DECK_PREFIX:
STUDY_TYPES: book, tutorial, codebase, video

# Optional. df ship when deliverable is script. Never used on article days.
# SCRIPT_STYLE_PATH: distilled video style (not long sample transcripts).
# SCRIPT_CRAFT_PATH: gitignored outline bars; copy script-craft.example.md
# → script-craft.md (also gitignored). Do not commit. Do not fall back to
# article-craft.md.
SCRIPT_STYLE_PATH:
SCRIPT_CRAFT_PATH: script-craft.md
# Video pack root + sample folder name (not a full OS path in examples).
# Real SCRIPT_PACK_DIR lives only in local.config.md (gitignored).
SCRIPT_PACK_DIR:
SCRIPT_PACK_SAMPLE: YYMMDD-example-video-pack

# Optional. Extra rows for the df plan candidate table, beyond the generic
# article / open-source archetypes in references/plan.md.
# Leave blank (or omit) to skip. Put personal / channel-specific tactics here
# so they never enter the open repository.
EXTRA_ARCHETYPES: |

# Optional. Time mode for df plan. full-time (default when missing): enter
# today's free hours each morning. part-time: plan from the weekly blocks below.
# Change with `df mode switch` / `df mode capacity`. Values below are invented.
TIME_MODE: full-time
WEEKLY_CAPACITY:
  - days: Mon-Fri
    slot: evening
    hours: 1.5
    role: build          # work | capture | build | distribute | ship+review
  - days: Sun
    slot: any
    hours: 3
    role: ship+review

# Optional. Day-job items for `work` blocks (part-time only; scripts/work_block.py).
# Empty = df plan / df review never mention work. Values below are invented.
WORK_TRACKER_JQL:
# e.g. project = DEMO AND sprint in openSprints() AND (assignee = currentUser() OR assignee is EMPTY) AND statusCategory != Done
WORK_TRACKER_TOOL:
# Optional. Command df plan Step 0c runs to rebuild a work index note.
WORK_INDEX_CMD:

# Optional. Folders (comma-separated, relative to NOTES_VAULT or absolute) whose notes
# df review scans for yesterday's work, to draft problem + solution pairs
# (scripts/yesterday_work.py). {{DAILY_VAULT}}/Tasks is always scanned. Example is invented.
REVIEW_DRAFT_DIRS:
# e.g. projects/req, notes/req

# Optional. Two-file task layout: a tracking note (status, actions, progress) in the
# daily vault and a content note (sources, goal, outcomes, impact) elsewhere. Needs
# the first two; blank = one file per task in Tasks/New. See references/conventions.md
# "Task layout". Examples are invented.
TASK_NOTES_DIR:
# e.g. work/posts          (relative to NOTES_VAULT, or absolute)
TASK_INDEX_DIR:
# e.g. Tasks/Index         (relative to DAILY_VAULT)
TASK_NOTE_PREFIX:
# e.g. post-
TASK_NOTE_TEMPLATE:
# e.g. templates/post.md   (relative to NOTES_VAULT)

# Optional. Case-insensitive regexes that must never appear in public drafts
# (employer / client / partner names, ticket-key patterns, internal hosts).
# Checked before df ship v1, df final, and the post mirror. Keep the real list
# here only; never commit it.
PRIVACY_DENYLIST:
  - 'example-employer'
  - '\bPROJ-\d+\b'

# Optional. Local clone of a public repo that mirrors each published article
# (posts/YYYY/YYYY-MM-DD-<slug>.md + scripts/build_index.py). Blank = no mirror.
POST_MIRROR_DIR:

# Optional. Read-only roadmap note; its unchecked items feed goalDim: career.
CAREER_ROADMAP_FILE:

# df harvest: Claude Code transcript root and the miner's state file.
# Blank = defaults (~/.claude/projects, ~/.claude/state/df-harvest.json).
TRANSCRIPTS_DIR:
HARVEST_STATE_FILE:

# Optional. Aliyun OSS image upload for `scripts/oss_upload_images.py` and df final.
# Leave blank to skip automated image hosting. Never commit real secrets.
OSS_ENDPOINT: oss-cn-example.aliyuncs.com
OSS_BUCKET: your-bucket
OSS_PREFIX: articles/
OSS_ACCESS_KEY_ID: ""
OSS_ACCESS_KEY_SECRET: ""
OSS_PUBLIC_BASE: https://your-bucket.oss-cn-example.aliyuncs.com
```

## Notes

`DAILY_VAULT` and `NOTES_VAULT` accept absolute paths and do not have to share a
parent. `ROOT_DIR` exists only as a convenience for the common case where they do.

**This file holds locations, publish-slot key names, and optional private
archetypes — not goal content.** What you are aiming at, how you measure it,
thresholds, counters, and any figures live only in the objective note inside
your vault. Keeping them out of this file (and out of `references/`) means a
screen-share, a support paste, or an accidental `git add -f` cannot leak them.

Reference files use invented placeholders on purpose. Do not replace them with
your own values, or a fork or PR will carry them out.

If your vault layout differs from the one described in
`references/conventions.md` — different folder names, a different frontmatter
schema, different `type` values — edit `conventions.md` directly. It is the
structural contract, and it is meant to be forked.
