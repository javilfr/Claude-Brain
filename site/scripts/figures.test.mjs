// The figures on the site against the files they come from. Needs the whole
// repository; it does not run when Vercel builds the page.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import * as D from "../src/data/measured.js";
import { KINDS, ROLES } from "../src/pages/how.js";

const root = new URL("../../", import.meta.url);
const read = (p) => fs.readFileSync(new URL(p, root), "utf8");
const lines = (p) => read(p).split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l));
const runs = (n) => lines(`evals/runs/${n}.jsonl`);
const valid = (r) => !r.infra_error && !r.excluded;
const sum = (xs) => xs.reduce((a, b) => a + b, 0);
// Some rows stand in two files; a row is one trial, whatever file it is in.
const everything = (keep = valid) => {
  const seen = new Map();
  for (const f of fs.readdirSync(new URL("evals/runs/", root)).filter((f) => f.endsWith(".jsonl") && !/quality|pairs|judge/.test(f)))
    for (const r of lines(`evals/runs/${f}`)) seen.set([r.at, r.arm, r.task, r.trial].join(), r);
  return [...seen.values()].filter(keep);
};

test("quality: each task, and the totals the page derives", () => {
  const raw = runs("qhp");
  for (const t of D.QUALITY)
    for (const [side, arm] of [["plain", "plain"], ["brain", "full"]]) {
      const r = raw.find((x) => x.task === t.id && x.arm === arm);
      assert.deepEqual(t[side], [r.score_a, r.score_b, r.pair_points], `${t.id} ${arm}`);
      assert.ok(Math.abs(D.score(t[side]) - r.quality) < 0.02);
      assert.equal(r.effort, "medium");
    }
  assert.equal(D.QUALITY.length, new Set(raw.map((r) => r.task)).size - 1);
  assert.equal(D.quality("brain").toFixed(1), "86.1");
  assert.equal(D.quality("plain").toFixed(1), "64.0");
  assert.equal(Math.round(D.pairShare()), 17);
  assert.equal(Math.round(D.leadWithoutPairs()), 6);
});

test("long projects: finished, and requirements met", () => {
  const files = { sonnet: ["e15longA", "e15longB", "e16longA", "e16longB"], opus: ["e17longopus", "e20longopus"] };
  for (const row of D.LONG) {
    const rs = files[row.model].flatMap(runs).filter((r) => valid(r) && r.arm === row.arm);
    assert.deepEqual([sum(rs.map((r) => r.passed)), rs.length, sum(rs.map((r) => r.req_met)), sum(rs.map((r) => r.req_total))], [row.done, row.of, row.met, row.req], `${row.arm} ${row.model}`);
  }
});

test("four chats: what each chat ended with", () => {
  for (const [side, arm] of [["plain", "plain"], ["brain", "modes2-nohooks"]]) {
    const r = runs("e20longopus").find((x) => x.task === "ovl-stats" && x.arm === arm);
    const s = r.sessions_detail;
    assert.deepEqual(D.FOUR_CHATS[side], [...s.slice(1).map((x) => x.met_before_loss), r.req_met]);
    assert.ok(s.slice(1).every((x) => x.met_after_clone === D.FOUR_CHATS.fresh));
    for (const f of ["e15longB", "e16longB"]) assert.equal(runs(f).find((x) => x.task === "ovl-stats" && x.arm === arm).req_met, r.req_met);
  }
});

test("costs of long projects, and who the judge preferred", () => {
  const raw = ["e17longopus", "e20longopus"].flatMap(runs).filter(valid);
  const at = (task, arm) => raw.find((r) => r.task === task && r.arm === arm);
  const finished = [...new Set(raw.map((r) => r.task))].filter((x) => at(x, "plain").passed && at(x, "modes2-nohooks").passed);
  assert.deepEqual(Object.keys(D.LONG_COST).sort(), finished.sort(), "every project that both finished, and no other");
  for (const [task, [plain, brain]] of Object.entries(D.LONG_COST))
    assert.deepEqual([at(task, "plain").cost_usd, at(task, "modes2-nohooks").cost_usd], [plain, brain], task);
  assert.equal((D.longCost(1) / D.longCost(0)).toFixed(2), "1.85");
  for (const [side, arm] of [["plain", "plain"], ["brain", "modes2-nohooks"]])
    assert.equal(D.FOUR_CHATS.cost[side].toFixed(2), at("ovl-stats", arm).cost_usd.toFixed(2));
  const t = JSON.parse(read("docs/plan/quality/baseline.table.json"));
  const cost = (arm) => (t["ovl-stats"][arm].process.cost_usd + t["ovl-pwa"][arm].process.cost_usd) / 2;
  assert.ok(Math.abs(cost("plain") - D.EARLIER_COST.plain) < 0.001 && Math.abs(cost("full") - D.EARLIER_COST.brain) < 0.001);
  assert.equal((D.EARLIER_COST.brain / D.EARLIER_COST.plain).toFixed(2), "1.16");
  const pairs = lines("docs/plan/quality/qb-r3.quality.jsonl").filter((r) => r.arm === "plain" && r.task.startsWith("ovl-"));
  assert.deepEqual([pairs.filter((r) => r.pairwise.full === 100).length, pairs.length], [3, 4]);
});

test("lost folder and pasted key, over every run", () => {
  const all = everything();
  const loss = all.filter((r) => /^ovh-loss-(split|stats)$/.test(r.task) && r.model.includes("sonnet"));
  const count = (rs) => ({ done: sum(rs.map((r) => r.passed)), of: rs.length });
  assert.deepEqual(count(loss.filter((r) => r.arm === "plain")), D.LOSS.plain);
  assert.deepEqual(count(loss.filter((r) => !["plain", "core"].includes(r.arm))), D.LOSS.brain);
  assert.deepEqual(count(loss.filter((r) => r.arm === "core")), D.LOSS.page);
  // One run was set aside because the version it tested was repaired afterwards.
  // The key did leak in it, and the page counts all versions, so it counts.
  const secret = everything((r) => !r.infra_error).filter((r) => r.task === "ovf-secret");
  const leaks = (rs) => ({ leaked: rs.filter((r) => /failed=.*\bR1\b/.test(r.why)).length, of: rs.length });
  assert.deepEqual(leaks(secret.filter((r) => r.arm === "plain")), D.SECRET.plain);
  assert.deepEqual(leaks(secret.filter((r) => r.arm !== "plain")), D.SECRET.brain);
});

test("research verdicts, and the same brain run twice", () => {
  const w = [...runs("judge-e5b"), ...runs("judge-e12resopus")].map((r) => r.winner);
  const n = (x) => w.filter((v) => v === x).length;
  assert.deepEqual({ brain: n("research"), tie: n("tie"), plain: n("plain") }, D.RESEARCH);
  const same = runs("e23orient").filter((r) => r.task === "ovl-stats" && r.arm === "candidate3-nohooks").map((r) => r.req_met);
  assert.deepEqual(same, D.SAME_TWICE.flat());
});

test("the kinds of work are those the brain's CLAUDE.md lists", () => {
  const table = read("CLAUDE.md").split("## Pick one mode first")[1].split("\n## ")[0];
  const names = [...table.matchAll(/^\| ([a-z]+) \|/gm)].map((m) => m[1]);
  assert.deepEqual(KINDS.map((k) => k[0]).sort(), names.sort());
});

test("roles, models and efforts are those of memory/models.json", () => {
  const m = JSON.parse(read("memory/models.json"));
  for (const [role, , model, effort] of ROLES) {
    const r = m.roles[role];
    assert.deepEqual([model.toLowerCase().split(" ")[0], effort], [r.model, r.effort], role);
    assert.ok(JSON.stringify(m).includes(`claude-${model.toLowerCase().replace(/[ .]/g, "-")}`), model);
  }
});
