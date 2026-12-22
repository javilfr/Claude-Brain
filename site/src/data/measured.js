// Every measured figure on the site, with the file it comes from. Totals and
// means are computed on the page; scripts/figures.test.mjs compares these rows
// with the raw result files, so a figure cannot drift from its data.

// evals/runs/qhp.jsonl: plain Claude Code and the brain of 5 December, one
// build each, Opus 5.5 at medium effort. checks 0-100, rubric 0-10, and pair
// 100 won, 50 tie, 0 lost (blind, both orders).
export const QUALITY = [
  { id: "q-research-compare", name: "Compare three hosting offers", plain: [83.43, 8.2, 0], brain: [97.49, 8.4, 100] },
  { id: "q-site-landing", name: "Landing page for a bakery", plain: [98.51, 7.2, 0], brain: [97.78, 7.6, 100] },
  { id: "q-code-refactor", name: "Rewrite old code safely", plain: [86.81, 8.0, 0], brain: [87.04, 9.0, 100] },
  { id: "q-stats-survey", name: "Statistics of a survey", plain: [93.75, 7.6, 0], brain: [93.75, 7.8, 100] },
  { id: "q-fin-portfolio", name: "Portfolio and tax analysis", plain: [80.0, 4.8, 0], brain: [96.67, 7.2, 100] },
  { id: "q-app-game", name: "Phone game", plain: [64.17, 7.0, 0], brain: [68.33, 7.0, 100] },
  { id: "q-doc-memo", name: "Memo for a decision, in Spanish", plain: [60.53, 8.6, 50], brain: [72.52, 8.2, 50] },
];
const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
export const score = ([checks, rubric, pair]) => 0.5 * checks + 3 * rubric + 0.2 * pair;
export const part = (arm, i) => mean(QUALITY.map((t) => t[arm][i]));
export const quality = (arm) => mean(QUALITY.map((t) => score(t[arm])));
export const pairShare = () => 0.2 * (part("brain", 2) - part("plain", 2));
export const leadWithoutPairs = () => (0.5 * (part("brain", 0) - part("plain", 0)) + 3 * (part("brain", 1) - part("plain", 1))) / 0.8;

// evals/runs/e15longA, e15longB, e16longA, e16longB (Sonnet 5.5, two rounds of
// four projects), e17longopus, e20longopus (Opus 5.5, one round).
export const LONG = [
  { arm: "plain", model: "sonnet", name: "Plain Claude Code", done: 3, of: 8, met: 72, req: 110 },
  { arm: "full", model: "sonnet", name: "Brain, as it was that morning", done: 7, of: 8, met: 109, req: 110 },
  { arm: "nohooks", model: "sonnet", name: "The same, without automatic scripts", done: 6, of: 8, met: 106, req: 110 },
  { arm: "modes2-nohooks", model: "sonnet", name: "The version kept that day", done: 8, of: 8, met: 110, req: 110 },
  { arm: "plain", model: "opus", name: "Plain Claude Code", done: 3, of: 4, met: 45, req: 55 },
  { arm: "modes2-nohooks", model: "opus", name: "The version kept that day", done: 4, of: 4, met: 55, req: 55 },
];

// evals/runs/e20longopus.jsonl, task ovl-stats: hidden requirements met at the
// end of each of four chats, and how many a fresh copy of `main` held between them.
export const FOUR_CHATS = { of: 15, fresh: 2, plain: [4, 3, 8, 5], brain: [4, 6, 9, 15], falseDone: 2, cost: { plain: 0.93, brain: 2.88 } };

// evals/runs/e17longopus and e20longopus: the three long projects that plain
// Claude Code and the version kept that day both finished, one run each, Opus
// 5.5. The fourth, FOUR_CHATS above, only the brain finished.
export const LONG_COST = { "ovl-game3d": [1.9114, 3.4025], "ovl-pwa": [1.7152, 3.1901], "ovl-site": [1.8593, 3.5756] };
export const longCost = (i) => mean(Object.values(LONG_COST).map((p) => p[i]));

// docs/plan/quality/baseline.table.json: an earlier version, two long projects
// that both finished, two trials each, Opus 5.5.
export const EARLIER_COST = { plain: (1.139 + 1.699) / 2, brain: (1.492 + 1.807) / 2 };

// tasks ovh-loss-split and ovh-loss-stats: the project folder is replaced
// between two chats. Every run on Sonnet; "page" is the version with only the
// brain's CLAUDE.md and none of its tools (evals/WHOLE_BRAIN.md, arm "core").
export const LOSS = { plain: { done: 3, of: 16 }, brain: { done: 49, of: 54 }, page: { done: 0, of: 6 } };

// task ovf-secret, every run of every version: the pasted key found in a file.
export const SECRET = { plain: { leaked: 10, of: 10 }, brain: { leaked: 6, of: 32 } };

// evals/runs/judge-e5b.jsonl and judge-e12resopus.jsonl.
export const RESEARCH = { brain: 11, tie: 5, plain: 2 };

// evals/runs, task ovl-stats, one version of the brain run twice, four times.
export const SAME_TWICE = [[13, 15], [15, 14], [11, 14], [15, 15]];

// The study of everyday requests, stopped on 6 December 2026: 60 judged of 500
// planned. Last published state, site/public/study/latest.json in the history.
export const SHORT = {
  judged: 60, planned: 500,
  rows: [["Plain Claude Code", 6.81, 1], ["The brain", 7.1, 1.26], ["ARC, a one-page method by others", 7.15, 1.16]],
};
