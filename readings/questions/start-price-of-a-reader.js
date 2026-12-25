export const meta = {
  name: 'start-price-of-a-reader',
  description: 'The same small question asked by a default helper and by two named ones, to compare what a start costs',
  phases: [{ title: 'Ask', detail: 'one question, four kinds of helper' }],
}
phase('Ask')
const Q = 'In the folder WORK/wt-studio/kits/look/ (JavaScript tools): which files define or use the constant AT_ONCE, and what is its value? Answer with file:line only, one line each.'
const out = await parallel([
  () => agent(Q, { label: 'default as inherited', phase: 'Ask' }),
  () => agent(Q, { label: 'default, effort low', phase: 'Ask', effort: 'low' }),
  () => agent(Q, { label: 'scout', phase: 'Ask', agentType: 'scout' }),
  () => agent(Q, { label: 'reviewer', phase: 'Ask', agentType: 'reviewer' }),
])
return out