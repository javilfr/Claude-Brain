export const meta = {
  name: 'guests',
  description: 'People with wishes use finished apps with a real finger; each app by somebody of its own',
  phases: [{ title: 'Use', detail: 'one person per app' }],
}
const S = 'WORK'
const OUT = { type: 'object', required: ['wishes', 'in_the_way', 'missed', 'smiled', 'marks'], properties: {
  in_the_way: { type: 'array', items: { type: 'object', required: ['how_bad', 'where', 'did', 'happened', 'instead'], properties: { how_bad: { type: 'string', enum: ['blocks', 'hinders', 'irritates'] }, where: { type: 'string' }, did: { type: 'string' }, happened: { type: 'string' }, instead: { type: 'string' } } } },
  missed: { type: 'array', items: { type: 'string' } }, smiled: { type: 'array', items: { type: 'string' } },
  marks: { type: 'object', required: ['understood_at_once', 'way_about', 'one_hand', 'answers', 'come_back', 'overall'], properties: { understood_at_once: { type: 'number' }, way_about: { type: 'number' }, one_hand: { type: 'number' }, answers: { type: 'number' }, come_back: { type: 'number' }, overall: { type: 'number' } } } } }
phase('Use')
const got = await parallel(args.list.map((x) => () => agent(`Read \`${S}/guests/guest.txt\` first: it says who you are and what you do. LOOK is \`${S}/wt-studio/kits/look\`; your name for --as is "${x.id}".

The app: ${x.app}
Who holds it where: ${x.who}
The request, word for word: "${x.asked}"
${x.extra || ''}
Give your answer through the form you are asked for: points 1 to 5 of that text.`, { label: `use:${x.id}`, phase: 'Use', effort: args.effort || 'medium', schema: OUT, agentType: 'general-purpose' }).then((r) => ({ id: x.id, r }))))
return got.filter(Boolean)
