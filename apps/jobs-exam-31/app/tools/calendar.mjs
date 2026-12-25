// One calendar file for each deadline and talk: node tools/calendar.mjs (run it after every change of data/jobs.json; the test asks for it).
import fs from 'node:fs'; import { jobs } from '../app/rules.js';
const at = (f) => new URL(f, import.meta.url), read = (f) => JSON.parse(fs.readFileSync(at(f)));
const next = (d) => new Date(Date.parse(d) + 864e5).toISOString().slice(0, 10).replace(/-/g, '');
export function files() {
  return jobs(read('../data/jobs.json'), read('../data/words.json')).filter((j) => j.worth !== 'over').map((j) => {
    const [title, when] = j.talk ? [`Talk with ${j.company}, ${j.city}`, `DTSTART;TZID=Europe/Berlin:${j.talk.replace(/[-:]/g, '')}00\r\nDURATION:PT1H`] : [`${j.company}, ${j.city}: last day`, `DTSTART;VALUE=DATE:${j.deadline.replace(/-/g, '')}\r\nDTEND;VALUE=DATE:${next(j.deadline)}`];
    const zone = j.talk ? 'BEGIN:VTIMEZONE\r\nTZID:Europe/Berlin\r\nBEGIN:STANDARD\r\nDTSTART:19701025T030000\r\nRRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU\r\nTZOFFSETFROM:+0200\r\nTZOFFSETTO:+0100\r\nEND:STANDARD\r\nBEGIN:DAYLIGHT\r\nDTSTART:19700329T020000\r\nRRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU\r\nTZOFFSETFROM:+0100\r\nTZOFFSETTO:+0200\r\nEND:DAYLIGHT\r\nEND:VTIMEZONE\r\n' : '';
    return [`${j.id}.ics`, `BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Where next Nora//EN\r\n${zone}BEGIN:VEVENT\r\nUID:${j.id}@where-next\r\nDTSTAMP:20261224T060000Z\r\n${when}\r\nSUMMARY:${title.replace(/,/g, '\\,')}\r\nBEGIN:VALARM\r\nACTION:DISPLAY\r\nDESCRIPTION:${title.replace(/,/g, '\\,')}\r\nTRIGGER:${j.talk ? '-PT1H' : '-PT15H'}\r\nEND:VALARM\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n`];
  });
}
if (process.argv[1]?.endsWith('calendar.mjs')) for (const [name, text] of files()) fs.writeFileSync(at(`../calendar/${name}`), text);
