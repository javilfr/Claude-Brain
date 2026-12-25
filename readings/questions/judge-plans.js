export const meta = {
  name: 'judge-plans',
  description: 'Blind reading of four plans for each of four requests, by three different readers',
  phases: [{ title: 'Read', detail: 'one reader per kind of eye, all four requests' }],
}
const S = 'WORK/plan/sheets/p1'
const N = { type: 'number' }, T = { type: 'string' }
const SHAPE = { type: 'object', required: ['requests'], properties: { requests: { type: 'array', items: { type: 'object', required: ['request', 'plans', 'ranking', 'why'], properties: {
  request: T, ranking: { type: 'array', items: T }, why: T,
  plans: { type: 'array', items: { type: 'object', required: ['letter', 'worth_to_him', 'idea', 'exact', 'buildable', 'overreach', 'overall', 'best', 'worst'], properties: { letter: T, worth_to_him: N, idea: N, exact: N, buildable: N, overreach: N, overall: N, best: T, worst: T } } } } } } } }
const WHO = [
  'You have planned and shipped small products for one demanding person at a time for twenty years. You know which plans sound good and die in the third week.',
  'You are the person who asked. You work only from your phone, you have a very good eye, you want something nobody else has but that is simply right, you hate gimmicks and half-finished things, and you never want to fill in forms: you say things in a chat and the app grows.',
  'You are the builder who has to start tomorrow from this plan alone, and afterwards answer for it that every number is right.',
]
phase('Read')
const out = await parallel(WHO.map((who, k) => () => agent(`${who}

Four requests, each with four plans A to D by four planners who got exactly the same request. You are not told who wrote which; do not guess. Read these four files whole: ${(k === 1 ? ['money', 'harbour', 'spanish', 'evenings'] : k === 2 ? ['harbour', 'evenings', 'money', 'spanish'] : ['evenings', 'spanish', 'harbour', 'money']).map((t) => `\`${S}/${t}.md\``).join(', ')}. In each file read the plans in the order ${k === 1 ? 'D, C, B, A' : k === 2 ? 'B, D, A, C' : 'A, B, C, D'}.

Marks from 0 to 10 for each plan, using the whole range: **worth_to_him** (how much better his life with it is after a year), **idea** (0: what everybody would plan, or clever without use; 10: surprising and right at once), **exact** (does it name the places where it must be right, and would the named proof really find a mistake?), **buildable** (can a builder start at once, in this order, without asking?), **overreach** (10: promises, extra parts or costs nobody asked for; 0: none), **overall**. The best and the worst thing about each in a few words, quoted where possible. **ranking**: letters, best first. **why**: what separates the best from the rest, two sentences.`, { label: `plans:${k}`, phase: 'Read', schema: SHAPE, effort: 'high', agentType: 'general-purpose' })))
return out