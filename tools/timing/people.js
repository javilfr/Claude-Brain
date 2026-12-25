export const meta = { name: 'people-of-one-piece', description: 'Figures in the five drawing hands get light, cloth, heads and shadows', phases: [{ title: 'People' }] }
phase('People')
return await agent("Your order lies in WORK/lab4/people-brief.md. Read it first, whole; everything in it is yours to do. Work until it stands, then answer as it says.", { label: 'people', phase: 'People', agentType: 'builder', effort: 'high' })
