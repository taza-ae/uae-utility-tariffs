// The JavaScript library must give the same bills as the Python one (tests/vectors.json).
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const ut = createRequire(import.meta.url)(join(here, "..", "js", "index.js"));
const { cases } = JSON.parse(readFileSync(join(here, "vectors.json"), "utf8"));
let values = 0, refused = 0;
for (const c of cases) {
  if (c.error) {
    let threw = false;
    try { ut.bill(c.input); } catch (e) { threw = true; }
    if (!threw) throw new Error("should refuse: " + JSON.stringify(c.input));
    refused++;
    continue;
  }
  const b = ut.bill(c.input);
  for (const [k, v] of Object.entries(c.result)) {
    if (b[k] !== v) throw new Error(`${JSON.stringify(c.input)} ${k}: ${b[k]} != ${v}`);
    values++;
  }
  const lines = JSON.stringify(b.lines.map((l) => [l.record, l.amount]));
  if (lines !== JSON.stringify(c.lines)) throw new Error(`${JSON.stringify(c.input)} lines: ${lines}`);
  if (b.notes.length !== c.notes) throw new Error(`${JSON.stringify(c.input)} notes`);
}
if (ut.compare({ kwh: 1500, water_m3: 20, on: "2026-12-23" }).length !== 7) throw new Error("compare");
console.log(`ok: ${cases.length} cases, ${values} values equal to the Python library, ${refused} refused in both`);
