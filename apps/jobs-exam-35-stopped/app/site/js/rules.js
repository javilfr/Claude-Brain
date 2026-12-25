// What a morning asks of Nora, as plain functions without a page. Everything comes out of data/jobs.json (her list, in her words)
// and data/judged.json (what was thought about each job). What happens later is written into jobs.json beside the job: state, and where known
// "sent": "2026-12-26", "asked": the day she asked how it stands, "messaged": the day Mette was asked, "handed": the day the sketch went out, "talk": {"at": "2026-12-29T10:00", "line": "by video"}. Dates are days in Bremen, written 2026-12-25.
export const ZONE = 'Europe/Berlin';
export const slug = (s) => s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/ø/g, 'oe').replace(/æ/g, 'ae').replace(/å/g, 'aa').replace(/ë/g, 'e').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const bremen = (now = new Date()) => new Intl.DateTimeFormat('en-CA', { timeZone: ZONE, year: 'numeric', month: '2-digit', day: '2-digit' }).format(now);
const stamp = (d) => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));
export const days = (from, to) => Math.round((stamp(to) - stamp(from)) / 864e5);
export const clock = (now = new Date()) => new Intl.DateTimeFormat('en-GB', { timeZone: ZONE, hour: '2-digit', minute: '2-digit' }).format(now); // the hour in Bremen
export const plus = (d, n) => new Date(stamp(d) + n * 864e5).toISOString().slice(0, 10);
export const weekday = (d) => ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][new Date(stamp(d)).getUTCDay()];
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
export const date = (d) => `${+d.slice(8, 10)} ${MONTHS[+d.slice(5, 7) - 1]}`;
export const when = (today, d) => { const n = days(today, d); return n === 0 ? 'today' : n === 1 ? 'tomorrow' : n > 1 && n < 7 ? `on ${weekday(d)}` : `on ${date(d)}`; };
export const closes = (today, d) => { const n = days(today, d); return n > 1 ? `closes ${weekday(d).slice(0, 3)} ${date(d).replace(/ (...).*/, ' $1')}, in ${n} days` : left(today, d); };
export const left = (today, d) => { const n = days(today, d); return n < 0 ? 'closed' : n === 0 ? 'closes today' : n === 1 ? 'closes tomorrow' : `closes in ${n} days`; };

const LEVEL = { A1: 1, A2: 2, B1: 3, B2: 4, C1: 5, C2: 6, native: 7 };
const RANGE = /(\S+)\/(month|year)/;
export function euros(job, rates) { // a year, before tax
  const [, coin, per] = job.pay_in.match(RANGE), rate = coin === 'EUR' ? 1 : rates[coin], times = per === 'month' ? 12 : 1;
  if (!rate) throw new Error(`no exchange rate for ${coin}`);
  return [job.pay_from, job.pay_to].map((n) => Math.round(n * times * rate));
}
export function home(job) { const m = job.work.match(/(\d) days? home/); return m ? +m[1] : 0; }

// What they ask in languages, held against what she speaks. "Danish or German": one of them is enough. No level named: B2 is taken as working level.
export function language(job, speaks) {
  const names = 'German|English|Danish|Dutch|Swedish|Norwegian';
  const part = job.asks.split(',').map((s) => s.trim()).find((s) => new RegExp(names).test(s));
  if (!part) return { ok: true, asks: '', has: '' };
  const later = /within a year/.test(part), level = (part.match(/\b([ABC][12])\b/) || [])[1] || (/is fine/.test(part) ? 'B1' : 'B2');
  const all = part.match(new RegExp(names, 'g')).map((n) => ({ n, has: speaks[n] || 'none', ok: (LEVEL[speaks[n]] || 0) >= LEVEL[level] }));
  const best = all.find((l) => l.ok) || all.sort((a, b) => (LEVEL[b.has] || 0) - (LEVEL[a.has] || 0))[0];
  return { ok: best.ok || later, later: later && !best.ok, asks: part, name: best.n, has: best.has };
}
const YEARS = /(\d+)(?: to (\d+))? years/;

export function read(data, judged, places = { places: {} }) {
  const now = +data.who.earns_now.replace(/\D/g, '');
  return data.jobs.map((job) => {
    const id = slug(job.company), j = judged[id] || {}, [from, to] = euros(job, data.exchange_to_eur), y = job.asks.match(YEARS);
    return { showFrom: 2, ...j, ...job, id, known: !!judged[id], from, to, now, homeDays: home(job), language: language(job, data.who.speaks), years: y ? +y[1] : null, yearsTop: y && y[2] ? +y[2] : null, where: places.places[job.city] || {} };
  });
}
// worth | perhaps | no | sent | talking | over
export function standing(job, today) {
  if (job.state === 'interview') return 'talking';
  if (job.state === 'applied') return 'sent';
  if (job.state === 'rejected' || job.state === 'missed' || job.deadline < today) return 'over';
  return !job.worth ? 'perhaps' : job.worth < 20 ? 'worth' : job.worth < 30 ? 'perhaps' : 'no';
}
export const ending = (job) => job.ended || ({ rejected: 'they said no', missed: 'missed' })[job.state] || 'closed';

export function wishes(job) {
  const k = (n) => n.toLocaleString('en-GB'), more = job.from - job.now;
  return {
    water: { ok: !!job.water, says: job.water ? `Yes: ${job.water}` : 'Not in the advertisement' },
    home: { ok: job.homeDays > 0, says: job.homeDays ? `${job.homeDays} day${job.homeDays > 1 ? 's' : ''} a week at home` : job.work === 'site' ? 'On site, none at home' : 'Every day in the office' },
    pay: { ok: more >= 0, half: more < 0 && job.to > job.now, says: more > 0 ? `Starts ${k(more)} euros above yours` : more === 0 ? 'Starts exactly at yours' : job.to > job.now ? `Starts ${k(-more)} euros below yours, can go above` : 'Below yours, even at the top' },
    train: { ok: true, says: job.city === 'Bremen' ? 'You are there already' : 'Has its own station' },
    language: { ok: job.language.ok, says: !job.language.asks ? 'No language named' : job.language.later ? `${job.language.name} may follow within a year` : job.language.ok ? `${job.language.name} asked, you have it` : `${job.language.asks} asked, yours is ${job.language.has}` },
  };
}

// The letters still to write, one a day: what closes within four days goes first, otherwise the best one while there is time.
export function letters(jobs, today) {
  const open = jobs.filter((j) => standing(j, today) === 'worth'), plan = [];
  for (let d = today, guard = 0; open.length && guard < 90; d = plus(d, 1), guard += 1) {
    for (let i = open.length - 1; i >= 0; i -= 1) if (open[i].deadline < d) open.splice(i, 1);
    if (!open.length) break;
    // so many letters may wait for the same few days that the nearest ones have to begin earlier
    const by = [...open].sort((a, b) => (a.deadline < b.deadline ? -1 : a.deadline > b.deadline ? 1 : a.worth - b.worth));
    const tight = by.some((j, i) => days(d, j.deadline) <= i + 1) || days(d, by[0].deadline) <= 4;
    const pick = tight ? by[0] : [...open].sort((a, b) => a.worth - b.worth)[0];
    plan.push({ on: d, job: pick }); open.splice(open.indexOf(pick), 1);
  }
  return plan;
}
const workday = (d) => { while (['Saturday', 'Sunday'].includes(weekday(d)) || d.slice(5) === '01-01') d = plus(d, 1); return d; };
// once it has closed and three weeks have gone; a letter whose day nobody noted waits for the closing day alone
export const askOn = (job) => workday(job.sent ? [plus(job.deadline, 1), plus(job.sent, 21)].sort()[1] : plus(job.deadline, 7));
const ASK_FOR = 21; // so long the page goes on proposing it
const toAsk = (job, today) => standing(job, today) === 'sent' && !job.asked && today >= askOn(job) && today <= plus(askOn(job), ASK_FOR);
const talkDay = (job) => (job.talk ? job.talk.at.slice(0, 10) : null), talkHour = (job) => job.talk.at.slice(11);
const later = (hour, n) => `${String(Math.min(23, +hour.slice(0, 2) + n)).padStart(2, '0')}${hour.slice(2)}`;
export const talkAhead = (job, today, time = '00:00') => !!job.talk && (talkDay(job) > today || (talkDay(job) === today && time < later(talkHour(job), 1)));
const mette = (job, today) => !!job.message && !job.messaged && today >= job.message.from && today <= job.message.by;

// One to three things, of each kind one. What ends today comes before all that can wait.
export function tasks(jobs, today, time = '00:00') {
  const all = [], soft = (n) => plus(today, n);
  for (const job of jobs) {
    const s = standing(job, today);
    if (s === 'talking' && talkAhead(job, today, time)) { const n = days(today, talkDay(job)); if (n <= job.showFrom) all.push({ kind: 'talk', job, due: talkDay(job), short: n ? `the call, ${n === 1 ? 'tomorrow' : weekday(talkDay(job))} ${talkHour(job)}` : `the call, today ${talkHour(job)}` }); }
    if (s === 'talking' && job.sketch && !job.sketch.done && !job.handed) all.push({ kind: 'sketch', job, due: soft(3), short: 'draw the schoolyard' });
    if (s === 'worth' && mette(job, today)) all.push({ kind: 'message', job, due: soft(4), short: `ask ${job.message.to}` });
    if (s === 'perhaps' && days(today, job.deadline) <= 1) all.push({ kind: 'message', job, due: job.deadline, decide: true, short: `${left(today, job.deadline)}: yes or no?` });
  }
  // the best of those who have had time enough; the next one on the next day, as long as nobody has told that she asked
  const waiting = jobs.filter((j) => toAsk(j, today)).sort((a, b) => (a.fit || 9) - (b.fit || 9));
  if (waiting.length) { const job = waiting[days(waiting.map(askOn).sort()[0], today) % waiting.length]; all.push({ kind: 'message', job, due: soft(5), ask: true, short: 'ask how it stands' }); }
  const first = letters(jobs, today)[0], maybe = jobs.filter((j) => standing(j, today) === 'perhaps').sort((a, b) => a.worth - b.worth || 0);
  if (first) all.push({ kind: 'letter', job: first.job, due: days(today, first.job.deadline) <= 4 ? first.job.deadline : soft(4), short: short(today, first.job.deadline) });
  else if (maybe.length && !all.some((t) => t.decide)) all.push({ kind: 'letter', job: maybe[0], due: soft(6), maybe: true, short: 'if you like, write' });
  const out = [];
  for (const t of all.sort((a, b) => (a.due < b.due ? -1 : a.due > b.due ? 1 : 0))) if (!out.some((o) => o.kind === t.kind)) out.push(t);
  return out.slice(0, 3);
}
function short(today, d) { const n = days(today, d); return n === 0 ? 'write today' : n < 7 ? `write by ${weekday(d)}` : `write by ${date(d).replace(/ (...).*/, ' $1')}`; }

export function line(jobs, today, time = '00:00') {
  const t = tasks(jobs, today, time), [a, b] = t, name = (x) => x.job.city;
  if (!a) return jobs.some((j) => ['sent', 'talking'].includes(standing(j, today))) ? 'Nothing to send today. It is their turn.' : 'Nothing is open today. Have a walk.';
  if (a.kind === 'talk') return days(today, a.due) ? `${name(a)} calls ${when(today, a.due)}. Get ready.` : `${name(a)} calls at ${talkHour(a.job)}. ${b && b.due === today ? `Then ${name(b)}, by tonight.` : 'The rest can wait.'}`;
  if (a.kind === 'sketch') return `${name(a)} waits for the schoolyard.`;
  if (a.decide) return `${name(a)} ${left(today, a.due)}. Yes or no?`;
  if (a.ask) return `${name(a)} has had time enough. Ask them once.`;
  if (a.kind === 'message') return `Ask ${a.job.message.to} first.${b && b.kind === 'letter' ? ` Then write to ${name(b)}.` : ''}`;
  if (a.maybe) return `Only if you like: ${name(a)}.`;
  const n = days(today, a.job.deadline);
  const twin = n <= 6 && jobs.find((j) => j !== a.job && standing(j, today) === 'worth' && j.deadline === a.job.deadline);
  if (twin) return `${name(a)} and ${twin.city} close ${when(today, twin.deadline)}. ${name(a)} first.`;
  return n <= 6 ? `${name(a)} closes ${when(today, a.job.deadline)}. That one first.` : `Nothing is burning. Write to ${name(a)} today.`;
}

// What a job's page says on a day, in every state it can come into. What was thought about it holds as long as it stands where it stood then.
const LANGS = { DE: 'de', DK: 'da', NO: 'da' };
export const langOf = (job) => job.lang || LANGS[job.country] || 'en';
function asking(job) {
  const d = job.sent, m = d ? +d.slice(5, 7) - 1 : 0, n = d ? +d.slice(8) : 0, l = langOf(job);
  const MDE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'], MDA = ['januar', 'februar', 'marts', 'april', 'maj', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'december'];
  if (l === 'de') return `Guten Tag,\n\n${d ? `am ${n}. ${MDE[m]} habe ich mich` : 'vor einiger Zeit habe ich mich'} bei Ihnen beworben (${job.role}). Die Stelle interessiert mich weiterhin sehr. Können Sie mir sagen, wann Sie entscheiden?\n\nMit freundlichen Grüßen\nNora`;
  if (l === 'da') return `Kære ${job.company}\n\n${d ? `Den ${n}. ${MDA[m]} sendte jeg` : 'For nogen tid siden sendte jeg'} min ansøgning (${job.role}). Jeg er stadig meget interesseret. Kan I sige, hvornår I regner med at beslutte jer?\n\nVenlig hilsen\nNora`;
  return `Dear ${job.company},\n\n${d ? `On ${date(d)}` : 'Some time ago'} I applied for the position (${job.role}). I am still very interested. Could you tell me when you expect to decide?\n\nKind regards,\nNora`;
}
export function page(job, today, time = '00:00') {
  const s = standing(job, today), was = job.worth > 0 ? 'open' : job.fit ? 'sent' : job.talk || job.sketch ? 'talking' : 'over', is = ['worth', 'perhaps', 'no'].includes(s) ? 'open' : s, same = job.known && was === is;
  const o = { state: s, days: closes(today, job.deadline), head: same ? job.head : null, step: same ? job.step : null, do: 'For now', drafts: [] };
  if (is === 'open') {
    if (!job.known) { o.head = 'New on the list'; o.step = 'Read the advertisement, then say whether it is worth a letter.'; }
    o.head ||= 'Open again'; o.step ||= 'Read the advertisement once more, then decide.';
    if (s === 'worth') {
      const askFirst = mette(job, today); o.do = askFirst ? `A line to ${job.message.to}` : job.forms ? 'The forms' : 'The letter';
      if (job.message && !askFirst) o.step = job.later || job.step;
      if (askFirst) o.drafts.push({ open: 'Read the message', to: job.message.to, text: job.message.text, subject: job.role, lang: 'en' });
      if (job.forms && !askFirst) o.drafts.push({ open: 'What to have ready', forms: true, to: job.company, list: job.forms, lang: langOf(job) });
      if (job.send) o.drafts.push({ open: 'Read the letter', to: job.company, text: job.send, subject: { de: 'Bewerbung: ', da: 'Ansøgning: ', en: 'Application: ' }[langOf(job)] + job.role, lang: langOf(job) });
    } else if (s === 'perhaps' && days(today, job.deadline) <= 1) o.do = 'Yes or no?';
  } else if (is === 'sent') {
    const on = askOn(job), n = job.sent ? days(job.sent, today) : null;
    o.days = !job.sent ? 'waiting for an answer' : n <= 0 ? 'sent today' : `on ${date(job.sent)}, ${n} day${n === 1 ? '' : 's'} ago`; o.head ||= 'Sent. Now it is their turn';
    if (job.asked) { o.step = `You asked on ${date(job.asked)}. Now it is their turn.`; } else if (today < on) { o.step = `${same ? `${job.step} ` : ''}If nothing has come by ${date(on)}, ask.`; } else { o.do = 'Ask them'; o.step = 'They have had time enough. One short, kind question.'; }
    if (!job.asked) o.drafts.push({ open: 'Read the question', to: job.company, ask: true, text: job.ask || asking(job), subject: job.role, lang: langOf(job) });
  } else if (is === 'talking') {
    const ahead = talkAhead(job, today, time); o.head ||= 'They want to talk with you';
    if (ahead) { o.do = 'The call,'; o.when = `${weekday(talkDay(job))} ${talkHour(job)}`; o.days = `the call: ${days(today, talkDay(job)) < 7 ? weekday(talkDay(job)) : date(talkDay(job))}, ${talkHour(job)}`; o.step = same ? job.step : 'Read their page once more. One thing you admire, one drawing to share, one question.'; } else if (job.talk) { o.head = same ? 'You have talked. Now they decide' : o.head; o.days = `talked on ${date(talkDay(job))}`; o.step = 'Write down today what they asked and what you promised. Then it is their turn.'; } else if (job.sketch && !job.handed) { o.do = 'The sketch'; o.days = 'they wait for the schoolyard'; } else { o.days = job.handed ? `sketch sent on ${date(job.handed)}` : 'the talk has no day yet'; o.step = job.handed ? 'It is with them now. Leave it there.' : 'Agree on a day, then get ready: one drawing to share, one question to ask.'; if (job.handed) o.head = 'The schoolyard is with them'; }
  } else {
    o.days = job.state === 'new' ? `closed on ${date(job.deadline)}` : ending(job);
    if (!same) { o.head = job.state === 'rejected' ? 'They said no' : job.state === 'missed' ? 'Missed' : 'Closed without a letter'; o.step = 'Nothing to do here.'; }
  }
  o.why = job.known ? job.why.join(' ') : reasons(job); o.watch = job.known ? job.watch : doubts(job); return o;
}
const reasons = (job) => { const w = wishes(job), yes = Object.values(w).filter((x) => x.ok).map((x) => x.says); return `${yes.join('. ')}.`; };
const doubts = (job) => { const no = Object.values(wishes(job)).filter((x) => !x.ok).map((x) => x.says); return no.length ? `${no.join('. ')}.` : 'Nothing in the list speaks against it.'; };

// Everything that has a day of its own from today on
export function calendar(jobs, today) {
  const out = [];
  for (const { on, job } of letters(jobs, today)) out.push({ on, kind: 'letter', job });
  for (const { job, ask } of tasks(jobs, today).filter((t) => t.kind === 'message' && !t.decide)) out.push({ on: today, kind: ask ? 'ask' : 'message', job });
  for (const job of jobs) {
    const s = standing(job, today);
    if (['worth', 'perhaps', 'no'].includes(s)) out.push({ on: job.deadline, kind: 'closes', job });
    if (s === 'talking' && job.talk && job.talk.at.slice(0, 10) >= today) out.push({ on: job.talk.at.slice(0, 10), kind: 'talk', job });
    if (s === 'talking' && job.sketch && !job.sketch.done && !job.handed) out.push({ on: today, kind: 'sketch', job });
    if (s === 'sent' && !job.asked && askOn(job) >= today && !out.some((e) => e.kind === 'ask' && e.job === job)) out.push({ on: askOn(job), kind: 'ask', job });
  }
  return out.sort((a, b) => (a.on < b.on ? -1 : a.on > b.on ? 1 : 0));
}
const RANK = { talking: 0, worth: 1, sent: 2, perhaps: 3, no: 4, over: 5 };
export const ranked = (jobs, today) => [...jobs].sort((a, b) => RANK[standing(a, today)] - RANK[standing(b, today)] || (a.worth || 0) - (b.worth || 0) || (a.deadline < b.deadline ? -1 : 1));
export const seek = (job) => `https://duckduckgo.com/?q=${encodeURIComponent(`"${job.company}" ${job.role} ${job.city}`)}`;

// The sun of one day at one place, to about three minutes; hours in the zone given.
export function sun(lat, lon, day, zone = ZONE) {
  const r = Math.PI / 180, n = days(`${day.slice(0, 4)}-01-01`, day) + 1, B = (2 * Math.PI * (n - 81)) / 364;
  const eq = 9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B), dec = -23.44 * r * Math.cos((2 * Math.PI * (n + 10)) / 365);
  const h = Math.acos((Math.sin(-0.833 * r) - Math.sin(lat * r) * Math.sin(dec)) / (Math.cos(lat * r) * Math.cos(dec))) / r;
  const noon = stamp(day) + (12 - lon / 15 - eq / 60) * 36e5, at = (ms) => new Intl.DateTimeFormat('en-GB', { timeZone: zone, hour: 'numeric', minute: '2-digit' }).format(new Date(ms));
  return { up: at(noon - (h / 15) * 36e5), down: at(noon + (h / 15) * 36e5), hours: (2 * h) / 15 };
}
export function far(a, b) { const r = Math.PI / 180, h = Math.sin(((b.lat - a.lat) * r) / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(((b.lon - a.lon) * r) / 2) ** 2; return Math.round(12742 * Math.asin(Math.sqrt(h))); }
