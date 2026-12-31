# Product track: gates for one opportunity

Read by `df plan` and `df roots` only. An **opportunity** is a fundamental problem (`fp-NNNN`, `roots.md`) seen as something people might pay to have solved. Building a product costs weeks, so research and dated decisions come first. **Articles and scripts never pass through here:** a ready pair (`pairs.md` **Ready**) can always be a content candidate, whatever its opportunity's stage.

Only **one** opportunity is worked on at a time: the **focus** (`focus: true` on one problem note).

## Gates

A **gate** is a checkpoint where the user decides whether the opportunity has earned the next, costlier kind of work.

| Gate | Question | Work before it | Passes when |
|---|---|---|---|
| G1 Investigate | Is this a real problem people already pay to solve, and can I win a small piece? | handbook docs 01–06 | 6 docs exist and the user says go; time box `G1_TIMEBOX_DAYS: 14` from the day it became the focus |
| G2 First user | Do I use my own solution, and does it work for me? | the smallest usable version, used by the author; one content piece about it | linked tasks in at least 4 different weeks since G1, and 1 shared piece |
| G3 Others | Do strangers ask, join or pay? | the minimum validation written in `06-plan` | the threshold written at G1 is met within its time box. **Views never count:** interest is not payment |
| G4 Launch | Can a stranger pay without help? | docs 07–08, a payment path tested by a stranger | the first payment. After it, "pays without new work" = one month of income that needed no new work |

When the work is done, or the time box ends, `df plan` shows "Gate N decision" with the evidence and asks for one answer (`plan.gate_decision`):

- **go**: passed. The user writes the next phase's **kill criterion** (the result that would make them stop) and its recheck date (the time box end) before it starts.
- **park**: not now. The user sets a **recheck date**; `df plan` stays silent about it until then. The focus is cleared and the next-ranked opportunity is offered.
- **kill**: stop for good. The reason is recorded, the lesson is offered to `df harvest` as a pair, and the focus is cleared. Its pairs can still become articles.

The user always decides. Never answer a gate for them, and never invent a market fact to pass one.

## Handbook

`{{OPPORTUNITIES_DIR}}/<fp-NNNN-slug>/` (default `Projects/Scope/Opportunities`). Create a doc only on the day it is worked on, since a file that exists counts as written. Copy its shape from `Templates/opportunity-handbook/` in the daily vault when present.

**File name:** always `fp-NNNN-<doc>.md`, e.g. `fp-0001-02-market.md`, with the same name as its H1, so a search for the ID finds everything about that problem. This holds for **every** note made for one problem, not only these docs (interview notes, a competitor trial, a prototype log: `fp-0001-interviews.md`). A handbook doc without the prefix is not counted. The table below and `next` use the short names. Start each one with `Opportunity: [[fp-NNNN-<slug>]]` under the H1; the problem note's `## Docs` lists them all live. Work about a problem kept in another vault shows there only when a note in the daily vault (its index note) links to `[[fp-NNNN-<slug>]]`.

| Doc | Questions it answers |
|---|---|
| `01-evaluation` | Who has it, and when? At least 3 pieces of evidence from others, each with a link. How often do I meet it myself? What could be offered? |
| `02-market` | At least 3 competitors people pay: what they sell, price, link, what they miss. Frontmatter `checked: YYYY-MM-DD` is the day the prices were last opened |
| `03-narrow-products` | Which small slice could one person win? 3 options, one pick, and why not the others |
| `04-economics` | Cost to build and run vs price. Does each sale need my hours? |
| `05-channels` | Where do these people already look? Which channel do I already have? |
| `06-plan` | The questions a sceptic would ask, with answers; the smallest version; the validation and its threshold for G3; kill criterion; time box |
| `07-pricing` | Price, what is free, what is paid, refund rule |
| `08-launch` | Payment path tested by a stranger, launch channels, what to measure |

One doc is one day's unit. Every fact carries a link opened that day; a fact with no source is `unverified` / `未验证`, a search with no result is `not found` / `未取到`.

## Stored and computed

Stored, because nothing else can tell: `focus: true`; `[gate:: date：G1 go · reason · kill if … · recheck YYYY-MM-DD]` under the problem note's `## Decisions`; `views N @date` inside a pair's `shared` record; handbook docs.

Computed and never written anywhere: score, rank, stage, docs done, next step, re-check due. `problem_map.py opportunities` computes them for the agent and `views/df-scores.js` for Dataview, by the same rule.

| Fact | Due for a re-check after |
|---|---|
| gate | its recheck date (G1: 14 days from the start of focus) |
| `02-market` | `MARKET_RECHECK_DAYS: 90` from `checked` |
| views of a shared piece | `VIEWS_RECHECK_DAYS: 14` |

**Rank:** open before parked before killed, then the furthest stage, then the summed score (`pairs.md` **Score**) of its pairs.

## Commands

| Change | Command |
|---|---|
| see all | `python3 -I scripts/problem_map.py opportunities` |
| choose or clear the focus | `problem_map.py focus <fp-NNNN>` / `focus none` (needs status `active`; a killed one is refused; a parked one is resumed) |
| record a gate decision | `problem_map.py gate <fp-NNNN> <1-4> go --reason "…" --kill-if "…" --recheck <date>`; `park --reason "…" --recheck <date>`; `kill --reason "…"` |
| go although something is missing | add `--override` only when the user says so; what was missing is written into the line |
| record views | `pair_store.py views <ps-NNNN…> <N> [--piece "<part of its URL>"]` |

## Dataview setup

Copy this repository's `views/df-scores.js` to `Templates/views/df-scores.js` in the daily vault, and copy it again whenever it changes. A dashboard or note then shows the table with:

`await dv.view("Templates/views/df-scores", { show: "opportunities" })` (add `only: "focus"` for the focus alone, or `only: "<note name>"`); `{ show: "docs", only: "<note name>" }` lists the notes about one problem. Vaults that move `PAIRS_DIR`, `PROBLEMS_DIR` or `OPPORTUNITIES_DIR` pass `pairs`, `problems`, `handbooks`.
