// Runs views/df-scores.js outside Obsidian with a tiny stand-in for Dataview's `dv`, and prints its numbers as
// JSON. Usage: node dataview_stub.js <view.js> <vault> <today> [pairs dir] [problems dir] [handbooks dir]
const fs = require("fs"), path = require("path");
const [view, vault, today, pairsDir = "Pairs", problems, handbooks] = process.argv.slice(2);
const load = file => {
  const text = fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n"), page = {};
  let key = null;
  for (const line of (text.match(/^---\n([\s\S]*?)\n---/)?.[1] ?? "").split("\n")) {
    const kv = line.match(/^([\w-]+):\s*(.*)$/), item = line.match(/^\s+-\s+(.*)$/);
    const val = s => { const v = s.trim().replace(/^["']|["']$/g, ""); const l = v.match(/^\[\[([^\]|]+)/); return l ? { path: `${l[1]}.md` } : v === "true" ? true : v; };
    if (kv) { key = kv[1]; page[key] = kv[2] && kv[2] !== "[]" ? val(kv[2]) : null; }
    else if (item && key) page[key] = [...(Array.isArray(page[key]) ? page[key] : []), val(item[1])];
  }
  const name = path.basename(file, ".md");
  page.file = { name, path: file, link: name, outlinks: [...text.matchAll(/\[\[([^\]|#]+)/g)].map(m => ({ path: `${m[1]}.md` })), lists: text.split("\n").filter(l => /^\s*- /.test(l)).map(l => ({ text: l.replace(/^\s*- /, "") })) };
  return page;
};
const walk = d => !fs.existsSync(d) ? [] : fs.readdirSync(d, { withFileTypes: true })
  .flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : e.name.endsWith(".md") ? [path.join(d, e.name)] : []);
const tables = [];
const dv = { pages: (q = "") => walk(path.join(vault, q.replace(/"/g, ""))).sort().map(load), table: (h, r) => tables.push(r), paragraph: () => {} };
const calc = {};
new Function("dv", "input", fs.readFileSync(view, "utf8"))(dv, { into: calc, show: "opportunities", today, pairs: pairsDir, problems, handbooks });
const pairs = Object.fromEntries(dv.pages(`"${pairsDir}"`).filter(p => p.problem).map(p => [p.file.name, calc.pair(p)]));
const rows = calc.opportunities().map(({ link, ...r }) => r);
if (tables[0]?.length !== rows.length && rows.length) throw new Error("table rows differ from computed rows");
const docs = Object.fromEntries(rows.map(r => [r.id, calc.docs(r.id).map(d => [d.id, d.how])]));
console.log(JSON.stringify({ pairs, opportunities: rows, docs }));
