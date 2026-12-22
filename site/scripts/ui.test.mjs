import test from "node:test";
import assert from "node:assert/strict";
import { esc, squares, table } from "../src/ui.js";
import { flow, CHATS, TOTAL, UNIT, features } from "../src/flow.js";
import { fleetSection } from "../src/pages/fleet.js";
import { FLEET } from "../src/data/fleet.js";

test("esc escapes html", () => assert.equal(esc('<a href="x">&'), "&lt;a href=&quot;x&quot;&gt;&amp;"));

test("one square for each unit", () => {
  const s = squares(3, 5);
  assert.equal((s.match(/<i/g) || []).length, 5);
  assert.equal((s.match(/class="on"/g) || []).length, 3);
});

test("a table names its rows and columns for a screen reader", () => {
  const t = table(["", "A"], [["x", 1]]);
  assert.match(t, /<th scope="row">x<\/th>/);
  assert.match(t, /<th scope="col">A<\/th>/);
});

test("the drawing is to scale: the last number is the sum of the parts, and bands are as wide as they say", () => {
  const svg = flow();
  const main = [...svg.matchAll(/class="num"[^>]*>(\d+)</g)].map((m) => +m[1]);
  assert.equal(main.at(-1), TOTAL);
  const turns = [...svg.matchAll(/class="aux-turn" stroke-width="(\d+)"/g)].map((m) => +m[1]);
  assert.deepEqual(turns, CHATS.map((c) => features(c) * UNIT));
  assert.match(svg, new RegExp(`all ${TOTAL} features`));
});

const SAMPLE = {
  date: "1 January 2027", items: 17,
  arms: [{ name: "Older", scores: [10, 12, 11], cost: 7, minutes: 21 }, { name: "Newer", scores: [15, 17, 13], cost: 8.4, minutes: 24 }],
  difference: { mean: 4, low: 1.9, high: 6.1 },
  built_in: { of: 3, means: [1, 3] },
  groups: [{ name: "Wishes <that> work", of: 9, means: [6.3, 8] }],
  verdict: "The newer one is better.", notes: "",
};
test("the trial with several chats shows nothing without results", () => assert.equal(fleetSection({ results: null }), ""));
test("the trial with several chats shows what the data file holds", () => {
  const html = fleetSection({ results: SAMPLE });
  assert.match(html, /The newer one is better\./);
  assert.match(html, /left:100%/);
  assert.match(html, /3 more points .* 1\.0 against 3\.0\./s);
  assert.match(html, /1\.20 times as much/);
  assert.match(html, /Wishes &lt;that&gt; work/);
  assert.equal((html.match(/<i style/g) || []).length, 6);
});
test("the results in the data file are complete", () => {
  const r = FLEET.results;
  if (!r) return;
  assert.equal(r.arms.length, 2);
  assert.equal(r.items, 17, "the difference on the page is the one the rule decided on");
  assert.equal(r.groups.reduce((n, g) => n + g.of, 0), r.items);
  const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
  assert.ok(Math.abs(mean(r.arms[1].scores) - mean(r.arms[0].scores) - r.difference.mean) < 0.06);
  r.arms.forEach((a, i) => assert.ok(Math.abs(r.groups.reduce((n, g) => n + g.means[i], 0) - mean(a.scores)) < 0.4, a.name));
});
