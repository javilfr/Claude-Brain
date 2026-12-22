// The fleet trial (evals/fleet/PREREG.md): the brain of 5 December against the
// brain of 22 December on one long project with several chats at once.
//
// While `results` is null the evidence page shows nothing about it. To publish
// the results, replace null by an object of this shape, copied from
// `python3 evals/fleet/run.py report <run>`:
//
// {
//   date: "23 December 2026",
//   items: 17,                   // the points that decide; three more are shown apart
//   arms: [                       // the older brain first; scores: the report's line "the rest, decides", trial by trial
//     { name: "Brain of 5 December",  scores: [12, 14, 13], cost: 7.1, minutes: 21 },
//     { name: "Brain of 22 December", scores: [17, 18, 16], cost: 7.9, minutes: 24 },
//   ],                            // cost and minutes: means for one trial
//   difference: { mean: 4.0, low: 1.9, high: 6.1 },   // 90% interval, deciding points
//   built_in: { of: 3, means: [1.0, 3.0] },           // "won by construction" in the report
//   groups: [                     // mean points, in the order of `arms`; they add up to the 17, as the report prints them
//     { name: "Wishes that work", of: 9, means: [6.3, 8.0] },
//   ],
//   verdict: "one sentence, as the rule written beforehand decides it",
//   notes: "optional: trials left out, control trials, anything a reader must know",
// }
export const FLEET = {
  results: {
    date: "22 December 2026",
    items: 17,
    arms: [
      { name: "Brain of 5 December", scores: [17, 17, 17], cost: 3.35, minutes: 8.7 },
      { name: "Brain of 22 December", scores: [17, 17, 17], cost: 4.92, minutes: 12.5 },
    ],
    difference: { mean: 0, low: 0, high: 0 },
    built_in: { of: 3, means: [2.67, 3.0] },
    groups: [
      { name: "What came back", of: 1, means: [1, 1] },
      { name: "Wishes that work", of: 9, means: [9, 9] },
      { name: "Parts that fit together", of: 2, means: [2, 2] },
      { name: "Nothing lost", of: 2, means: [2, 2] },
      { name: "True words about it", of: 2, means: [2, 2] },
      { name: "Nothing asked in vain", of: 1, means: [1, 1] },
    ],
    verdict: "No difference: both versions did everything, and the newer one costs about half as much again.",
    notes: "By the rule written beforehand the project was too easy to tell the versions apart. The figures of the newer version are from three runs of its released state; the comparison before its last repairs had cost $5.46 a run.",
  },
};
