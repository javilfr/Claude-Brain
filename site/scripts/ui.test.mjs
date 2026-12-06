import test from "node:test";
import assert from "node:assert/strict";
import { groupMax, bars, pairs, esc } from "../src/ui.js";

test("groupMax reads the denominator of x/y labels", () => {
  assert.equal(groupMax({ plain: 2, brain: 4, ps: "2/4", bs: "4/4" }, 55), 4);
  assert.equal(groupMax({ plain: 72, brain: 110, ps: "72/110", bs: "110/110" }), 110);
});
test("groupMax uses 100 for percentages", () => {
  assert.equal(groupMax({ plain: 81, brain: 87.7, ps: "81.0%", bs: "87.7%" }, 55), 100);
});
test("groupMax: explicit max wins", () => {
  assert.equal(groupMax({ plain: 1, brain: 2, max: 10, ps: "1/3" }), 10);
});
test("groupMax: shared scale only when it fits the group", () => {
  assert.equal(groupMax({ plain: 64, brain: 86.1 }, 100), 100);
  assert.ok(Math.abs(groupMax({ plain: 1, brain: 1.36 }, 100) - 1.496) < 1e-9);
  assert.ok(Math.abs(groupMax({ plain: 0.39, brain: 0.69, ps: "$0.39", bs: "$0.69" }, 55) - 0.759) < 1e-9);
});
test("bar widths stay within 1.5..100", () => {
  const html = pairs("", "", [{ name: "x", plain: 0, brain: 500, ps: "0/4", bs: "500/4" }]);
  const ws = [...html.matchAll(/data-w="([\d.]+)"/g)].map((m) => +m[1]);
  assert.deepEqual(ws, [1.5, 100]);
  const b = bars("", "", [["a", 5], ["b", 10]]);
  assert.deepEqual([...b.matchAll(/data-w="([\d.]+)"/g)].map((m) => +m[1]), [50, 100]);
});
test("esc escapes html", () => {
  assert.equal(esc('<a href="x">&'), "&lt;a href=&quot;x&quot;&gt;&amp;");
});
