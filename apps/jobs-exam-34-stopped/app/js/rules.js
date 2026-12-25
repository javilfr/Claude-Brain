// Every calculation, without a page. Dates are plain "2026-12-27", counted in whole days.
const IDS = { 'Fjord & Falk': 'fjord-falk', 'Grønn By': 'gronn-by', 'Studio Weide': 'studio-weide', 'Polder Office': 'polder-office', 'Stadt Lübeck, Grünflächen': 'stadt-luebeck', 'Kante Landskab': 'kante-landskab', 'Nordhavn Studio': 'nordhavn-studio', Broen: 'broen', 'Atelier Loop': 'atelier-loop', Ooststroom: 'ooststroom', 'Hav & Hede': 'hav-hede', 'Grün hoch Drei': 'gruen-hoch-drei', 'Municipality of Ghent': 'ghent', Parkwerk: 'parkwerk', 'Skov Studio': 'skov-studio', 'Tidewater Partners': 'tidewater', 'Lindholm & Ko': 'lindholm', 'Freie Fläche': 'freie-flaeche', Waterlinie: 'waterlinie', 'Bolig Nord': 'bolig-nord', 'Haus der Gärten': 'haus-der-gaerten', Fold: 'fold', 'Stadtgrün Kiel': 'stadtgruen-kiel', Marsk: 'marsk', 'Groenbedrijf Zuid': 'groenbedrijf-zuid', 'Alster Plan': 'alster-plan', Bygd: 'bygd', Rand: 'rand', 'Blau Grün Partner': 'blau-gruen', 'Kystnær': 'kystnaer', 'Tuin & Tijd': 'tuin-tijd', 'City of Vejle': 'vejle', 'Terra Nord': 'terra-nord', 'Studio Mol': 'studio-mol' };
export const idOf = (company) => IDS[company] || company.toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const NOW = 52000;
const DAY = 864e5, num = (d) => Date.parse(d + 'T00:00:00Z') / DAY;
export const days = (from, to) => Math.round(num(to) - num(from));
export const plus = (d, n) => new Date((num(d) + n) * DAY).toISOString().slice(0, 10);
const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
export const weekday = (d) => WEEK[new Date(d + 'T00:00:00Z').getUTCDay()];
export const day = (d) => `${Number(d.slice(8))} ${MONTH[Number(d.slice(5, 7)) - 1]}`;
export const local = (t = new Date()) => ({ date: `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`, hour: t.getHours() + t.getMinutes() / 60 });
// "today", "tomorrow", "Sunday" within six days, else "5 January"
export const when = (d, today) => { const n = days(today, d); return n === 0 ? 'today' : n === 1 ? 'tomorrow' : n > 1 && n < 7 ? weekday(d) : day(d); };
export const by = (d, today) => {
  if (!d) return 'this week';
  const w = when(d, today); return w === 'today' ? 'today' : w === 'tomorrow' ? 'by tomorrow' : `by ${w}`; };

export function pay(job, rates) {
  const [cur, per] = (job.pay_in || '').split('/'), k = (per === 'month' ? 12 : 1) * (cur === 'EUR' ? 1 : rates[cur]);
  if (!k || !job.pay_from || !job.pay_to) return null; // the ad names no pay, or in money without a rate
  const from = Math.round(job.pay_from * k), to = Math.round(job.pay_to * k);
  return { from, to, cur, per, more: from >= NOW ? 'yes' : to > NOW ? 'part' : 'no' };
}
export const homeDays = (job) => (/remote|^home/i.test(job.work) ? 5 : Number((/^(\d) days? home/.exec(job.work) || [0, 0])[1]));
export const closed = (job, today) => !!job.deadline && job.deadline < today;

// where a job stands today: talks, sent, worth, perhaps, leave, over
export function groupOf(job, words, today) {
  if (job.state === 'interview' || job.state === 'offer') return 'talks';
  if (job.state === 'applied') return 'sent';
  if (job.state !== 'new' || closed(job, today)) return 'over';
  return words.group || 'perhaps';
}
export const wishes = (job, words, rates) => ({ water: words.water, home: homeDays(job) ? 'yes' : 'no', money: pay(job, rates)?.more || 'ask', train: job.place ? 'yes' : 'ask' });
export const met = (w) => Object.values(w).filter((v) => v === 'yes').length;

// what one job asks of her now, or null
export function stepOf(job, words, today, hour = 8) {
  if (job.state === 'new' && closed(job, today)) return null;
  const own = (words.steps || []).filter((s) => s.for === job.state);
  let s = own.filter((x) => x.from <= today && !(x.from === today && x.after && hour < x.after) && !(x.till && (today > x.by || hour >= x.till)))
    .filter((x) => job.state !== 'interview' || x.by >= today).filter((x) => job.state !== 'applied' || days(x.by, today) <= 14).pop();
  if (!s && !own.length) { // something changed and nobody has written words for it: the plain next thing
    const name = job.company;
    if (job.state === 'applied' && job.deadline) { // ask once, a good week after the closing date
      const from = plus(job.deadline, 8), end = plus(job.deadline, 22);
      if (from <= today && today <= end) s = { from, by: plus(from, 5), do: `Ask ${name} how it stands.`, how: 'Two lines, friendly, nothing attached.', line: `Ask ${name} how it stands.` };
    }
    if (job.state === 'interview') s = { from: today, by: today, free: true, do: `Get ready for ${name}.`, how: 'One project you can tell in two minutes, and three questions for them.', line: `${words.town}: get ready for the talk.` };
    if (job.state === 'offer') s = { from: today, by: today, free: true, do: `Answer ${name}.`, how: 'Thank them, ask for it in writing, and for a few days to think.', line: `${words.town} wants you. Answer them.` };
    if (job.state === 'new' && !words.say) s = { from: today, by: job.deadline || today, do: `Read the one from ${name}.`, how: 'Is it water, a day at home, more money, a town with a train?', line: `A new one: ${words.town}.` };
  }
  if (!s) return null;
  // the date shown is a true last day: the closing date, a talk, or null for a question that has none
  const last = s.free || job.state === 'applied' ? null : job.state === 'interview' ? s.by : job.deadline || null;
  return { ...s, last };
}
// today's things, at most three: a talk at its hour, then what ends within two days, then what is worth it, the perhaps last
const soon = (x, today) => x.step.last !== null && days(today, x.step.last) < 3;
export function todays(all, today, hour = 8) {
  const list = all.map((j) => ({ job: j, step: stepOf(j, j.words, today, hour), group: groupOf(j, j.words, today) })).filter((x) => x.step)
    .sort((a, b) => !!b.step.at - !!a.step.at || (a.group === 'perhaps') - (b.group === 'perhaps') || soon(b, today) - soon(a, today) || a.step.by.localeCompare(b.step.by) || (a.job.deadline || '9999').localeCompare(b.job.deadline || '9999'));
  const three = list.slice(0, 3), ends = list.slice(3).find((x) => x.step.last && days(today, x.step.last) < 2);
  if (ends && !three[2].step.at && !(three[2].step.last && days(today, three[2].step.last) < 2)) three[2] = ends; // what ends today or tomorrow is never kept back, a perhaps neither
  return three;
}
export function lineOf(list, today) {
  if (!list.length) return 'Nothing is due. Go and look at the water.';
  const { step } = list[0], w = step.last ? when(step.last, today) : '';
  return step.line.replace('It closes {when}', w === 'today' || w === 'tomorrow' ? `It closes ${w}` : `It closes on ${w}`).replace('By {when}', w === 'today' ? 'Today' : `By ${w}`);
}
// the best first: what is running, then by judgement, wishes met, and money
const ORDER = ['talks', 'worth', 'sent', 'perhaps', 'leave', 'over'];
export const ranked = (all, rates, today) => [...all].sort((a, b) => ORDER.indexOf(groupOf(a, a.words, today)) - ORDER.indexOf(groupOf(b, b.words, today))
  || met(wishes(b, b.words, rates)) - met(wishes(a, a.words, rates)) || (pay(b, rates)?.to || 0) - (pay(a, rates)?.to || 0));
export const search = (job) => 'https://duckduckgo.com/?q=' + encodeURIComponent(`${job.company} ${job.role} ${job.city} job`);
const SAYS = { applied: 'Sent. Now it is their turn.', interview: 'They want to talk to you.', offer: 'They want you.', rejected: 'Over. They said no.', missed: 'Gone. It closed before you wrote.', new: 'New. Nobody has judged it yet.' };
export function wordsFor(job, own) { // words are true for the state they were written in; after a change the plain ones stand in for them
  if (!own) return { town: job.city, water: 'ask', group: 'perhaps', steps: [] };
  if (own.written === undefined || own.written === job.state) return own;
  return { ...own, say: SAYS[job.state] || own.say, why: own.written === 'new' ? own.why : '', but: own.written === 'new' && job.state !== 'rejected' ? own.but : '', text: null, stale: true };
}
export function join(data, words, places = {}) {
  const seen = new Set();
  return data.jobs.map((j) => {
    let id = j.id || idOf(j.company); if (seen.has(id)) id += '-' + idOf(j.role || 'more');
    while (seen.has(id)) id += '-2';
    seen.add(id);
    const w = wordsFor(j, words[id]); return { ...j, id, words: { ...w, said: w.say || SAYS[j.state] || SAYS.new }, place: places[j.city] };
  });
}

// what the ad asks for, each point against what she has: 'yes', 'nearly', 'no'
const STEP = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'], TONGUE = /^(German|English|Danish|Dutch|Swedish|Norwegian)/;
export function asks(job, who, years = 6) {
  const speaks = (t) => (who.speaks[t] === 'native' ? 6 : STEP.indexOf(who.speaks[t]));
  return job.asks.split(', ').map((what) => {
    const n = /(\d+)\+?(?: to (\d+))? years/.exec(what);
    if (n) return n[2] ? { what, has: `you have ${years}, more than they want`, ok: 'no' } : Number(n[1]) <= years ? { what, has: `you have ${years}`, ok: 'yes' } : { what, has: `you have ${years}`, ok: 'nearly' };
    if (TONGUE.test(what)) {
      const level = STEP.indexOf((/[ABC][12]/.exec(what) || [])[0]), all = what.match(/German|English|Danish|Dutch|Swedish|Norwegian/g);
      const best = all.sort((a, b) => speaks(b) - speaks(a))[0], have = speaks(best);
      if (have < 0) return { what, has: `no ${best} on your list`, ok: 'no' };
      const has = who.speaks[best] === 'native' ? `native ${best}` : `you have ${best} ${who.speaks[best]}`;
      if (/within a year/.test(what)) return { what, has, ok: 'yes' };
      return { what, has, ok: have >= (level < 0 ? 3 : level) ? 'yes' : have >= (level < 0 ? 3 : level) - 1 ? 'nearly' : 'no' };
    }
    if (/degree/.test(what)) return { what, has: 'you have it', ok: 'yes' };
    if (/licence/.test(what)) return { what, has: 'you have it, only no car', ok: 'yes' };
    if (what.split(' or ').some((x) => who.knows.includes(x))) return { what, has: 'you know it', ok: 'yes' };
    return { what, has: 'not on your list', ok: 'no' };
  });
}

// sunrise and sunset in Bremen as hours of its clock; good to a few minutes
export function sun(date, lat = 53.08, lon = 8.81) {
  const y = date.slice(0, 4), n = days(`${y}-01-01`, date) + 1, rad = Math.PI / 180, b = (2 * Math.PI * (n - 81)) / 364;
  const eq = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b), tilt = 23.45 * rad * Math.sin((2 * Math.PI * (284 + n)) / 365);
  const h = Math.acos((Math.sin(-0.833 * rad) - Math.sin(lat * rad) * Math.sin(tilt)) / (Math.cos(lat * rad) * Math.cos(tilt))) / rad / 15;
  const last = (m) => { for (let d = 31; ; d--) if (new Date(Date.UTC(y, m, d)).getUTCDay() === 0) return new Date(Date.UTC(y, m, d)).toISOString().slice(0, 10); };
  const noon = 12 + 1 - lon / 15 - eq / 60 + (date >= last(2) && date < last(9) ? 1 : 0);
  return [noon - h, noon + h];
}
// what comes later for a job that asks nothing today
export const later = (job, words, today) => ((job.state === 'new' && closed(job, today)) ? null : (words.steps || []).find((s) => s.for === job.state && s.from > today) || null);
const TENS = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve'];
export const count = (n) => TENS[n] || String(n);
export const euro = (n) => (Math.round(n / 100) * 100).toLocaleString('en-GB');
export function week(job) { // five days as they would be
  const h = homeDays(job), away = job.work === 'site' ? ['site', 'site', 'site', 'site', 'desk'] : Array(5 - h).fill('desk');
  return [...Array(h).fill('home'), ...away];
}
export function payWords(job, rates) {
  const p = pay(job, rates); if (!p) return null;
  const a = p.from - NOW, b = p.to - NOW, e = euro;
  const against = a >= 0 ? (a < 100 ? `From what you earn now to ${e(b)} more.` : `${e(a)} to ${e(b)} more than you earn now.`) : b > 0 ? `From ${e(-a)} less to ${e(b)} more than you earn now.` : `${e(-b)} to ${e(-a)} less than you earn now.`;
  const n = (x) => x.toLocaleString('en-GB'), cur = { EUR: 'euros', DKK: 'Danish kroner', NOK: 'Norwegian kroner', SEK: 'Swedish kronor', GBP: 'pounds' }[p.cur];
  const from = p.cur === 'EUR' && p.per === 'year' ? 'Before tax.' : `The ad says ${n(job.pay_from)} to ${n(job.pay_to)} ${cur} a ${p.per}${p.per === 'month' ? ', counted for twelve months' : ''}${p.cur === 'EUR' ? '' : ` at ${rates[p.cur]} euros each`}. Before tax${job.country === 'DE' ? '' : ', and tax and rent are not those of Bremen'}.${job.country === 'NL' ? ' Dutch holiday pay, 8 percent by law, usually comes on top.' : ''}`;
  return { sum: `${e(p.from)} to ${e(p.to)} euros a year`, against, from };
}

// what comes after today's three, in the order it begins
export const ahead = (all, today, hour = 8, n = 5) => {
  const now = new Set(todays(all, today, hour).map((x) => x.job.id));
  return all.filter((j) => !now.has(j.id) && groupOf(j, j.words, today) !== 'over').map((j) => { const s = stepOf(j, j.words, today, hour), l = s ? null : later(j, j.words, today); return s ? { job: j, step: s, from: today } : l ? { job: j, step: l, from: l.from } : null; })
    .filter(Boolean).sort((a, b) => a.from.localeCompare(b.from) || a.step.by.localeCompare(b.step.by)).slice(0, n);
};

// a talk that is still to come, for the top of its page
export const talk = (job, words, today, hour = 0) => (job.state === 'interview' && (words.steps || []).find((s) => s.at && (s.by > today || (s.by === today && hour < s.till)))) || null;
const R = Math.PI / 180;
export const far = (a, b) => Math.round((2 * 6371 * Math.asin(Math.sqrt(Math.sin(((b.lat - a.lat) * R) / 2) ** 2 + Math.cos(a.lat * R) * Math.cos(b.lat * R) * Math.sin(((b.lon - a.lon) * R) / 2) ** 2))) / 10) * 10; // kilometres, straight
