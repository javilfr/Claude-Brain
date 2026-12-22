import { FLEET } from "../data/fleet.js";
import { sec, table, esc } from "../ui.js";

// The trial with several chats at once. Empty until src/data/fleet.js holds results.
const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
const f1 = (n) => n.toFixed(1);

export function fleetSection(data = FLEET) {
  const r = data.results;
  if (!r) return "";
  const [a, b] = r.arms;
  const strip = (arm) => `<div class="dots" role="img" aria-label="${esc(arm.name)}: ${arm.scores.join(", ")} of ${r.items}">
    <span class="name">${esc(arm.name)}</span>
    <span class="axis">${arm.scores.map((s) => `<i style="left:${(s / r.items) * 100}%"></i>`).join("")}<u style="left:${(mean(arm.scores) / r.items) * 100}%"></u></span>
    <b>${f1(mean(arm.scores))}</b></div>`;
  const ratio = b.cost / a.cost;
  return sec("fleet", "Several chats at once", `
<p class="big">${esc(r.verdict)}</p>
<p>One long project with a main chat, up to four auxiliary chats at the same time, two containers that disappear, one branch that is refused, and a new main chat that has to finish. What is in <code>main</code> at the end is graded on ${r.items} points that decide. Opus 5.6 at high effort, ${a.scores.length === b.scores.length ? `${a.scores.length} trials for each version` : `${a.scores.length} and ${b.scores.length} trials`}, ${esc(r.date)}. The rule for the verdict was written down before the first run.</p>
<div class="dotplot">${r.arms.map(strip).join("")}<p class="note">Each mark is one trial, from 0 to ${r.items} points; the tall line is the mean.</p></div>
<p>The difference is ${f1(r.difference.mean)} points, with a 90% interval from ${f1(r.difference.low)} to ${f1(r.difference.high)}. A trial cost $${a.cost.toFixed(2)} with the older version and $${b.cost.toFixed(2)} with the newer one, ${ratio.toFixed(2)} times as much, and took ${Math.round(a.minutes)} and ${Math.round(b.minutes)} minutes.</p>
<p>${r.built_in.of} more points test faults of the older version that the newer one was built to repair. They were left out of the verdict beforehand, because the newer version could hardly lose them: ${f1(r.built_in.means[0])} against ${f1(r.built_in.means[1])}.</p>
${table(["Points for", "Of", "Older", "Newer"], r.groups.map((g) => [esc(g.name), g.of, ...g.means.map(f1)]), { num: [1, 2, 3] })}
${r.notes ? `<p>${esc(r.notes)}</p>` : ""}`);
}
