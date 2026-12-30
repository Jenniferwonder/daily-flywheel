# Mode: ls (list available commands)

Triggers: `df ls`, `df help`, `df 命令`. Prints the command list below and stops. **Read nothing else**: no `conventions.md`, no vault files, no other mode reference. The only exception is `local.config.md`, read for the `LANGUAGE` fallback. Reply in `UI_LANG` (`conventions.md` **Reply language**; the rule is: current message language → last natural-language message → `LANGUAGE`, default `zh`). Write nothing.

User-facing strings: `references/i18n.md` (`ls.heading`, `ls.headers`, `ls.rows`, `ls.typical_day`, `ls.backfill`).

**Keep in sync:** this list repeats the `SKILL.md` routing table. Adding, renaming, or changing the arguments of a mode means updating this file and `ls.rows` in `i18n.md` too.

## Output

1. `ls.heading`
2. A table with columns `ls.headers` and one row per entry in `ls.rows`, in that order
3. `ls.typical_day`
4. `ls.backfill`

No extra prose, no state-based suggestion (bare `df` already infers the next mode from today's note).

## Commands (agent reference, English)

| Command | Arguments | Purpose |
|---------|-----------|---------|
| `df init` | — | Bootstrap the north-star objective + capability sub-project (first run, or objective file missing) |
| `df review` | — | Close out yesterday: required problem + solution pair (everything else skippable), publish links + post mirror, feedback, task Review + `reviewed`, Latest Snapshot, ladder ticks |
| `df plan` | — | Pick today's deliverable sized to today's budget: hours entered (full-time) or weekly blocks (part-time). Requires yesterday's problem + solution |
| `df ship` | `[date]` | Manual only: write the Chinese v1 draft for the target day (topic + outline gated) |
| `df comment` | `[date]` | Optional: advisory scorecard + critique of the hand-edited final |
| `df final` | `[date]` | Optional: illustrate / upload / calibrate / publish handoff |
| `df deepen` | `[problem \| area \| resource]` | Deepen an existing pair one question at a time; reading loop + Anki cards for a resource; never creates a pair (alias `df study`) |
| `df roots` | — | Across pairs: propose fundamental problems, area changes and book outlines; applies only what you accept; never creates a pair |
| `df harvest` | `["<thought>"] [--since <date\|Nd>]` | Any time: save problem + solution pairs into today's daily note; bare form suggests them from this session's goal, to accept, edit or write your own (alias `df ps`) |
| `df done` | `"<what I finished>"` | Any time: tick finished work in its task note (new task note if none fits), linked to a suggested problem + solution pair and area; shows in today's Done list (alias `df progress`) |
| `df mode` | `[switch \| full-time \| part-time \| capacity]` | Show or switch time mode; edit part-time weekly capacity. Config only |
| `df ls` | — | This list (aliases `df help`, `df 命令`) |

`[date]` = `YYYY-MM-DD`, `today` / `今天`, `yesterday` / `昨天`; omitted = calendar today.
