const fs = require('fs'); let s = fs.readFileSync('WORK/looks/steak.js', 'utf8');
s = s.replace(/  await run\('phone'[^\n]*\n/, '').replace(/  await run\('dark'[^\n]*\n/, '').replace(/  await run\('desk'[^\n]*\n/, ''); fs.writeFileSync('WORK/looks/steak-turn.js', s);
