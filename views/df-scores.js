// Pair scores and the opportunities table for Obsidian Dataview. Copy to {{DAILY_VAULT}}/Templates/views/.
// Same rules as scripts/pair_depth.py (score) and scripts/problem_map.py (opportunities); tests/test_scores.py
// compares them. Keep this file synchronous: Dataview wraps a view that uses async code and does not wait for it.
//   { show: "opportunities", only?: "<fp note name>", today?: "YYYY-MM-DD" }  renders the table
//   { show: "docs", only: "<fp note name>" }  lists every note named fp-NNNN-… for that problem, plus notes linking to it
//   { into: obj }  fills obj.pair(page) → { frequency, deliverables, reach, score }, obj.opportunities(), obj.docs(name)
const DAYS = { gate1: 14, market: 90, views: 14 }, USE_WEEKS = 4;
const G1_DOCS = ["01-evaluation", "02-market", "03-narrow-products", "04-economics", "05-channels", "06-plan"];
const G4_DOCS = ["07-pricing", "08-launch"];
const STAGES = ["G1 Investigate", "G2 First user", "G3 Others", "G4 Launch", "Earning"];
const PROBLEMS = input?.problems ?? "Projects/Scope/Problems";
const HANDBOOKS = input?.handbooks ?? "Projects/Scope/Opportunities";
const PAIRS = input?.pairs ?? "Pairs";
const LINK = /https?:\/\/|obsidian:\/\/|\[\[/;

const iso = d => d?.toISODate ? d.toISODate() : d ? String(d) : "";
const now = new Date();
const today = input?.today ?? [now.getFullYear(), String(now.getMonth() + 1).padStart(2, "0"), String(now.getDate()).padStart(2, "0")].join("-");
const dayNo = s => Math.round(Date.parse(`${s}T00:00:00Z`) / 864e5);
const plus = (s, n) => new Date((dayNo(s) + n) * 864e5).toISOString().slice(0, 10);
const week = s => Math.floor((dayNo(s) + 3) / 7);
const flat = v => [v ?? []].flat();
const stem = l => (l?.path ?? String(l ?? "").replace(/^\[\[|\]\]$/g, "").split("|")[0]).split("/").pop().replace(/\.md$/, "");
const arr = a => a?.array ? a.array() : [...(a ?? [])];
const list = q => arr(dv.pages(q));

const records = (page, key) => {
  const out = [], items = page.file.lists;
  for (const x of items.array ? items.array() : items) {
    const m = x.text.trim().match(/^\[(\w+)::\s*(.*)\]\s*$/);
    if (!m || m[1] !== key) continue;
    const d = m[2].trim().match(/^(\d{4}-\d{2}-\d{2})\s*[：:]\s*(.*)$/);
    out.push(d ? [d[1], d[2]] : ["", m[2].trim()]);
  }
  return out;
};
const views = t => [...t.matchAll(/views (\d+) @(\d{4}-\d{2}-\d{2})/g)].map(m => [m[2], +m[1]])
  .sort((a, b) => a[0].localeCompare(b[0]) || a[1] - b[1]).pop() ?? null;

const tasks = list('"Tasks"').filter(t => t.ps).map(t => ({ page: t, pairs: new Set(flat(t.ps).map(stem)) }));
const pair = p => {
  const frequency = tasks.filter(t => t.pairs.has(p.file.name)).length;
  const linked = k => records(p, k).filter(r => LINK.test(r[1])).length;
  const pieces = linked("explained") + linked("shared"), proven = linked("proven");
  const reach = records(p, "shared").reduce((n, r) => n + (views(r[1])?.[1] ?? 0), 0);
  const score = (frequency >= 5 ? 2 : frequency >= 2 ? 1 : 0) + Math.min(4, pieces + 2 * proven) + (reach >= 1000 ? 2 : reach ? 1 : 0);
  return { frequency, deliverables: pieces + proven, reach, score };
};

const opportunity = (f, pairs) => {
  const focus = f.focus === true;
  const raw = records(f, "gate");
  const gates = raw.map(([d, t]) => { const m = t.match(/^G([1-4]) (go|park|kill)\b(.*)$/); return d && m ? { d, n: +m[1], v: m[2], rest: m[3] } : null; }).filter(Boolean);
  let passed = 0;
  for (const g of gates) if (g.v === "go" && g.n === passed + 1) passed++;
  const final = gates[gates.length - 1];
  const state = final?.v === "kill" ? "killed" : final?.v === "park" && !focus ? "parked" : "";
  const recheck = final?.rest.match(/recheck (\d{4}-\d{2}-\d{2})/)?.[1] ?? "";
  const prefix = `${f.file.name.split("-").slice(0, 2).join("-")}-`;   // handbook files: fp-0001-02-market.md
  const docs = new Map(list(`"${HANDBOOKS}/${f.file.name}"`)
    .filter(d => d.file.name.startsWith(prefix)).map(d => [d.file.name.slice(prefix.length), d]));
  const mine = pairs.filter(p => flat(f.areas).includes(p.area));
  const ids = new Set(mine.map(p => p.file.name));
  const since = [...gates].reverse().find(g => g.v === "go" && g.n === passed)?.d ?? "";
  const weeks = new Set(tasks.filter(t => [...t.pairs].some(x => ids.has(x))).map(t => iso(t.page.DateStarted))
    .filter(d => since && /^\d{4}-\d{2}-\d{2}$/.test(d) && d >= since).map(week)).size;
  const shared = mine.flatMap(p => records(p, "shared"));
  const pieces = shared.filter(r => since && r[0] >= since).length;

  const start = records(f, "history").filter(r => r[0] && r[1] === "focus on").pop()?.[0];
  const gateDue = state === "killed" ? "" : state === "parked" ? recheck
    : passed === 0 ? (focus && start ? plus(start, DAYS.gate1) : "") : recheck;
  const missing = passed === 0 ? G1_DOCS.filter(d => !docs.has(d))
    : passed === 1 ? [...(weeks < USE_WEEKS ? [`use it in ${USE_WEEKS} weeks (${weeks} so far)`] : []), ...(pieces ? [] : ["share 1 piece about it"])]
    : passed === 3 ? G4_DOCS.filter(d => !docs.has(d)) : [];
  const late = gateDue && gateDue <= today;
  const next = state === "killed" ? "none (killed)"
    : state === "parked" ? (late ? "look again: focus or kill" : `wait until ${gateDue}`)
    : !focus ? "choose as focus to start"
    : late && passed < 4 ? `Gate ${passed + 1} decision (time box ended)`
    : missing.length ? missing[0]
    : passed === 2 ? "run the validation in 06-plan"
    : passed === 3 ? "get the first payment"
    : passed === 4 ? "check for a month of income with no new work"
    : `Gate ${passed + 1} decision`;

  const due = late ? [`gate ${gateDue}`] : [];
  if (docs.has("02-market") && state !== "killed") {
    const checked = iso(docs.get("02-market").checked);
    if (!checked || plus(checked, DAYS.market) <= today) due.push(`02-market (checked ${checked || "never"})`);
  }
  const stale = shared.map(([d, t]) => views(t)?.[0] ?? d).filter(d => !d || plus(d, DAYS.views) <= today).length;
  if (stale) due.push(`views of ${stale} piece(s)`);
  const last = raw[raw.length - 1];
  return { id: f.file.name, link: f.file.link, focus, state, passed, stage: state ? state[0].toUpperCase() + state.slice(1) : STAGES[passed],
    score: mine.reduce((n, p) => n + pair(p).score, 0), docs: G1_DOCS.filter(d => docs.has(d)).length,
    last_gate: last ? (last[0] ? `${last[0]}：${last[1]}` : last[1]) : "", next, recheck_due: due };
};

const opportunities = () => {
  const pairs = list(`"${PAIRS}"`).filter(p => p.problem);
  const order = { "": 0, parked: 1, killed: 2 };
  return list(`"${PROBLEMS}"`).filter(f => f.statement).map(f => opportunity(f, pairs))
    .sort((a, b) => order[a.state] - order[b.state] || b.passed - a.passed || b.score - a.score || (a.id < b.id ? -1 : 1))
    .map((r, i) => ({ rank: i + 1, ...r }));
};

const docs = name => {
  const prefix = `${name.split("-").slice(0, 2).join("-")}-`;
  const own = p => p.file.name.startsWith(prefix) || p.file.path.includes(`${HANDBOOKS}/${name}/`);
  return list().filter(p => p.file.name !== name && (own(p) || arr(p.file.outlinks).some(l => stem(l) === name)))
    .map(p => ({ page: p, id: p.file.name, how: own(p) ? "its own doc" : "links here" }))
    .sort((a, b) => a.how.localeCompare(b.how) || (a.id < b.id ? -1 : 1));
};

if (input?.into) Object.assign(input.into, { pair, opportunities, docs });
if (input?.show === "docs") {
  const rows = docs(input.only);
  if (!rows.length) dv.paragraph("No docs yet.");
  else dv.table(["Doc", "Relation", "Folder", "Started", "Modified"],
    rows.map(r => [r.page.file.link, r.how, r.page.file.folder, iso(r.page.DateStarted), iso(r.page.file.mtime)]));
}
if (input?.show === "opportunities") {
  const rows = opportunities().filter(r => input.only === "focus" ? r.focus : !input.only || r.id === input.only);
  if (!rows.length) dv.paragraph(input.only === "focus" ? "No focus chosen yet. `df roots` proposes one." : "No problem notes yet.");
  else dv.table(["Rank", "Opportunity", "Focus", "Stage", "Score", "Docs", "Last gate", "Next", "Re-check due"],
    rows.map(r => [r.rank, r.link, r.focus ? "✅" : "", r.stage, r.score, `${r.docs} / 6`, r.last_gate, r.next, r.recheck_due.join(", ")]));
}
