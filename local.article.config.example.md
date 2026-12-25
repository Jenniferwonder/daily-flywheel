# local.article.config

Copy this file to `local.article.config.md` in the same directory and fill it in.
`local.article.config.md` is gitignored and never committed.

`df ship` and `df final` read this file for articles. If it is missing, or required
keys below are empty, ship refuses to draft and asks you to finish setup first.

Required keys: `audience`, `export_dir`, `export_slug_pattern`.

```yaml
# quality | time | hybrid
# hybrid (default): shorten before shipping; if still below bar, ship a slice
# or "stuck" post — never pad a long weak draft just to fill time.
ship_policy: hybrid

# Distilled house style for df ship (preferred). Copy local.article.style.example.md
# → local.article.style.md. Do not point this at a long sample essay.
style_path: local.article.style.md

# Voice (df ship). Fill locally; never commit real bans/audience into the open repo.
positioning: |
personas: |
taboos: |
term_map: |

# Inline style notes. Used when style_path is empty.
style: |

# Fallback draft body language for articles/scripts: zh | en.
# Per draft, `df ship --lang zh|en` (or 中文 / 英文 / "in English" in the prompt)
# wins, then the task's `lang` frontmatter, then this key, then the chat language.
# English drafts read local.article.style.en.md when it exists.
draft_language: 

# Who reads this, what they already know, what they should leave with. Required.
audience: 

# Absolute directory where article folders are created. Required.
export_dir: D:\YourFolder\Notes\ai\insights-to-share

# Relative to export_dir. `{slug}` comes from today's task slug
# (e.g. cpe-example-flow → example-flow or a shorter slug you confirm).
export_slug_pattern: "pub-{slug}/{slug}.md"

# Relative to export_dir. Cover + inline images land here.
images_dir_pattern: "pub-{slug}/imgs"

# Illustration budget
cover: true
max_inline_images: 4
illustrate_confirm: false          # ship passes skip-confirm to the illustrator skills when false
illustrate_timebox_min: 45         # on timeout: drop inline images first, keep cover

# Illustration visual defaults (optional but recommended)
# illustrate_style: sketch-notes
# illustrate_palette: warm
# illustrate_rendering: hand-drawn
# illustrate_cover_title: centered   # cover title must be horizontally centered
# illustrate_visual_ref:             # path to a short visual style note
# illustrate_style_refs: |           # optional PNG refs for style matching
#   path\to\ref1.png

# Per-slot export / handoff for df final.
# Keys must match PUBLISH_SLOTS in local.config.md.
# Put converter commands and paste targets here — not in the open references.
publish_export: |
  # Optional per entry: `lang: zh` / `lang: en` lists that slot only for drafts in that language.
  pub_a: paste the export-path markdown (or run your converter, then paste)   lang: zh
  pub_b: paste the export-path markdown
  pub_c: skip unless you have a converter
```

## Notes

- First draft is written to **both** the task file `## Outcomes` (frozen as v1 for
  calibration) and the resolved export path (the only file you edit afterward).
- After publish, put platform URLs into the task frontmatter keys listed in
  `PUBLISH_SLOTS` (`local.config.md`) so the next morning's `df plan` can collect
  feedback in one place.
- Edit patterns learned from v1→final diffs live in `local.article.memory.md`
  (also gitignored), not in this file.
