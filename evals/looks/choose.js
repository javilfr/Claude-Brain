export const meta = {
  name: 'choose-looks-blind',
  description: 'Fresh readers see two openings side by side, as on a phone, and only choose; none knows who made which',
  phases: [{ title: 'Choose', detail: 'one reader for each pair' }],
}
// `looks.py pairs` prints the call with everything in it: {folder, two, asked: {<task>: request}, jobs: [[<sheet>, <task of A>, <task of B>]]}
// The words to the readers are those that were measured against the owner's own verdict: a change to them is a new measure.
const A = typeof args === 'string' ? JSON.parse(args) : args
const side = { type: 'object', required: ['which', 'by'], properties: { which: { type: 'string', enum: ['A', 'B', 'equal'] }, by: { type: 'integer', minimum: 0, maximum: 3, description: '0 equal, 1 a little, 2 clearly, 3 much' } } }
const form = (properties) => ({ type: 'object', required: Object.keys(properties), properties })
const TWO = form({ first_glance: side, detail: side, creativity: side, execution: side, wants: side,
  why: { type: 'string', description: 'one sentence, in the words of somebody who is no designer' }, worst_of_the_loser: { type: 'string' }, best_of_the_winner: { type: 'string' } })
const MANY = form({ detail: side, creativity: side, execution: side, whole: side, why: { type: 'string', description: 'one sentence' } })

// Two versions of one app: which of them would he want?
const two = (file, a) => `Somebody asked for this, word for word:

"${a}"

They got two versions. ${file} shows the first screen of each on the phone, A on the left, B on the right. They look at it on their own phone: first both together for two seconds, then they zoom into one and the other. They are no designer. They love things that look as if a very good, creative team had made them by hand, with attention to every detail, true to the real thing and calm as a whole; they reject what looks generated, thin, flat or empty.

Open the picture with Read. Choose first as they would after two seconds (first_glance). Then look closely, part by part, at what is really drawn on each, and choose for detail (how much there is to discover, and how true it is), for creativity, for execution (how well idea and detail are carried out), and at last which of the two they would want. Say "equal" only when you really cannot choose. You do not know who made them; nothing on either is a hint.`

// Many pictures, also of different apps: which is the better work?
const many = (file, a, b, same) => (same ? `Somebody asked for this and got two versions:

"${a}"

` : `Two people each asked for an app.
A was asked for with these words: "${a}"
B was asked for with these words: "${b}"

`) + `${file} shows the first screen on the phone, A on the left, B on the right. Open it with Read. You do not know who made them; nothing on either is a hint.

Judge as somebody who is no designer but loves things that look as if a very good, creative team had made them by hand, with attention to every detail, true to the real thing and calm as a whole, and who rejects what looks generated, thin, flat or empty. First two seconds for both, then look closely, part by part, at what is really drawn on each.
` + (same ? '' : `The subjects differ, and that does not count, nor does which app you would rather have: only how well each was made for what was asked.
`) + `Choose for detail (how much there is to discover, and how true), for creativity, for execution (how well idea and detail are carried out), and at last which of the two is the better work as a whole. "equal" only if you really cannot choose.`

phase('Choose')
const set = A.folder.split('/').pop()
const out = await parallel(A.jobs.map(([sheet, a, b], i) => () => {
  const file = `${A.folder}/${sheet}`
  return agent(A.two ? two(file, A.asked[a]) : many(file, A.asked[a], A.asked[b], a === b), { label: `pair ${i + 1}`, phase: 'Choose', schema: A.two ? TWO : MANY, effort: 'medium', agentType: 'reader' })
    .then((r) => (r ? { file: `${set}/${sheet}`, r } : null))
}))
return out.filter(Boolean)
