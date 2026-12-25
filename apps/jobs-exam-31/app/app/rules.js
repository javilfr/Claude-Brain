// Every number and every decision of the page, without a page. Pure functions: a day goes in, sentences come out.
const DAY = 864e5;
const HOLIDAYS = ['12-25', '12-26', '01-01'];
const num = (d) => Date.UTC(+d.slice(0, 4), d.slice(5, 7) - 1, +d.slice(8, 10)) / DAY;
const iso = (n) => new Date(n * DAY).toISOString().slice(0, 10);
export const plus = (d, n) => iso(num(d) + n);
export const between = (a, b) => num(b) - num(a);

/** The day and minute in Bremen, wherever the phone is. */
export function bremen(now = new Date()) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(now).map((x) => [x.type, x.value]));
  return { day: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}` };
}
const say = (d, o) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', ...o }).format(new Date(num(d) * DAY));
export const date = (d) => say(d, { day: 'numeric', month: 'long' });
export const weekday = (d) => say(d, { weekday: 'long' });
export const full = (d) => `${weekday(d)} ${date(d)}`;
export const left = (n) => (n < 0 ? 'closed' : n === 0 ? 'today' : n === 1 ? '1 day left' : `${n} days left`);
export const works = (d) => ![0, 6].includes(new Date(num(d) * DAY).getUTCDay()) && !HOLIDAYS.includes(d.slice(5));

export const slug = (s) => s.toLowerCase().replace(/ø/g, 'oe').replace(/æ/g, 'ae').replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const money = (n) => Math.round(n).toLocaleString('en-GB');

/** A year in euros: the rate in the list, twelve months, before tax. */
export function euros(amount, payIn, rates) {
  const [coin, per] = payIn.split('/');
  const rate = coin === 'EUR' ? 1 : rates[coin];
  if (!rate) throw new Error(`no exchange rate for ${coin}`);
  if (per !== 'month' && per !== 'year') throw new Error(`paid per ${per}?`);
  return Math.round(amount * rate * (per === 'month' ? 12 : 1));
}
const COUNTRY = { DK: 'Denmark', NO: 'Norway', SE: 'Sweden', DE: 'Germany', NL: 'the Netherlands', BE: 'Belgium', UK: 'Scotland' };

export function jobs(data, words) {
  const now = Number(data.who.earns_now.replace(/[^0-9]/g, ''));
  return data.jobs.map((j) => {
    const id = slug(j.company), w = words[id];
    if (!w) throw new Error(`no words for ${id}`);
    const from = euros(j.pay_from, j.pay_in, data.exchange_to_eur), to = euros(j.pay_to, j.pay_in, data.exchange_to_eur);
    const home = Number((j.work.match(/^(\d) days? home$/) || [0, 0])[1]);
    return { ...w, ...j, id, from, to, home, now, land: COUNTRY[j.country], pay: from >= now ? 'more' : to > now ? 'part' : 'less' };
  });
}

/** Where a job stands on a day. His word (state) counts first, then the calendar. */
export function stands(j, day) {
  if (j.state === 'rejected') return 'refused';
  if (j.state === 'missed') return 'missed';
  if (j.state === 'offer') return 'offer';
  if (j.state === 'interview') return 'talks';
  if (j.state === 'applied') return 'sent';
  return between(day, j.deadline) < 0 ? 'closed' : 'open';
}
/** The first working day, five days after the deadline: before that a question only annoys. */
export function askFrom(j) { let d = plus(j.deadline, 5); while (!works(d)) d = plus(d, 1); return d; }

const due = (day, d) => { const n = between(day, d); return n === 0 ? 'due today' : n === 1 ? 'due tomorrow' : n < 7 ? `due ${weekday(d)}` : `due ${date(d)}`; };
export const who = (j) => { const c = j.short || j.company; return c.includes(j.city) ? c : `${c}, ${j.city}`; };

/** All that could be done on this day, the most pressing first. */
export function tasks(list, day, time = '07:40') {
  const out = [];
  for (const j of list) {
    if (j.did) continue; // told in the chat: this step is done, now it is their turn
    const s = stands(j, day), n = between(day, j.deadline);
    const add = (act, head, small, press, until) => out.push({ id: j.id, job: j, act, head, small, press, until });
    if (s === 'offer') add('Answer the offer', `Answer ${j.city} about the offer.`, who(j), -5, null);
    if (s === 'talks') {
      const t = j.talk && between(day, j.talk.slice(0, 10)), at = j.talk?.slice(11);
      if (t === 0 && time < plusHour(at)) add(`Talk to ${j.city} at ${at}`, `Talk to ${j.city} at ${at}.`, j.with || who(j), -9, day);
      else if (t > 0 && t <= 3) add(...(j.worth === 'run' ? [j.act, j.head] : [`Get ready for ${j.city}`, `Get ready for the talk with ${j.city}.`]), `${who(j)}, ${t === 1 ? 'tomorrow' : weekday(j.talk.slice(0, 10))} at ${at}`, t - 1, j.talk.slice(0, 10));
      else if (t !== undefined && t <= 0 && t >= -2) add(`Thank ${j.city}`, `Thank ${j.city} for the talk.`, `${who(j)}, three short sentences`, 0, plus(j.talk.slice(0, 10), 2));
      else if (!j.talk && n >= 0) add(...(j.worth === 'run' ? [j.act, j.head] : [`Get ready for ${j.city}`, `Get ready for the talk with ${j.city}.`]), `${who(j)}, ${due(day, j.deadline)}`, n - 2, j.deadline);
    }
    if (s === 'sent' && between(askFrom(j), day) >= 0 && between(askFrom(j), day) <= 9) add(j.worth==="run"?j.act:`Ask ${j.city} for news`, j.worth==="run"?j.head:`Ask ${j.city} whether they decided.`, j.sent ? `${who(j)}, sent ${date(j.sent)}` : `${who(j)}, no answer yet`, 4, plus(askFrom(j), 9));
    if (s === 'open' && j.act && (n <= j.lead || (j.first && day >= j.first))) add(j.act, j.head, `${who(j)}, ${due(day, j.deadline)}`, j.first && day >= j.first ? Math.min(n, 1.5) : n + (j.worth === 'ask' ? 1.5 : 0), j.deadline);
  }
  return out.sort((a, b) => a.press - b.press || a.job.rank - b.job.rank);
}
const plusHour = (t) => `${String(+t.slice(0, 2) + 1).padStart(2, '0')}${t.slice(2)}`;

export function today(list, day, time) {
  const all = tasks(list, day, time), three = all.slice(0, 3).sort((a, b) => (b.press <= -5) - (a.press <= -5) || (a.until || '').localeCompare(b.until || '') || a.press - b.press); // chosen by weight, shown by date
  const open = list.filter((j) => stands(j, day) === 'open');
  const go = open.filter((j) => j.worth === 'no' && j.deadline === day);
  const next = open.filter((j) => j.worth !== 'no').sort((a, b) => between(b.deadline, a.deadline) || a.rank - b.rank)[0];
  const head = three[0]?.head || (next ? 'Nothing is due today.' : 'Every deadline has passed.');
  const then = three.length ? null : next ? `Next is ${next.city}, ${date(next.deadline)}.` : 'Now it is their turn to write.';
  return { three, more: all.slice(3), letGo: go, next, head, then };
}

/** The jobs in the order in which they are worth her time. */
export function order(list, day) {
  const by = (w, f = () => true) => list.filter((j) => ({ run: 'go', over: 'no' }[j.worth] || j.worth) === w && f(j)).sort((a, b) => a.rank - b.rank);
  const open = (j) => stands(j, day) === 'open';
  const run = list.filter((j) => ['talks', 'sent', 'offer'].includes(stands(j, day))).sort((a, b) => a.rank - b.rank);
  return { go: by('go', open), ask: by('ask', open), run, no: by('no', open),
    over: list.filter((j) => ['refused', 'missed', 'closed'].includes(stands(j, day))).sort((a, b) => between(a.deadline, b.deadline)) };
}

/** Her wishes, held against the job, in words. good: true, false, or null for "partly". */
export function wishes(j) {
  const water = { yes: [true, 'Water is the work'], likely: [null, 'Water, very likely'], near: [null, `Water in the town, not in the title`], no: [false, 'No water in the work'] }[j.water];
  const home = j.home ? [true, `${j.home} ${j.home === 1 ? 'day' : 'days'} at home`] : [false, j.work === 'site' ? 'On site, no day at home' : 'Office, no day at home'];
  const d = j.from - j.now;
  const pay = j.pay === 'more' ? [true, d ? `At least ${money(d)} euros more than now` : 'Never less than now'] : j.pay === 'part' ? [null, `More than now only above ${needs(j)}`] : [false, `At most ${money(j.to)}, less than now`];
  const lang = { yes: [true, 'Your languages are enough'], later: [null, 'A year to learn the Dutch'], nearly: [null, 'One level of Dutch short'], ask: [null, 'They ask for Norwegian, you bring Danish'], no: [false, 'Your level is too low for their language'], unsaid: [null, 'They name no language'] }[j.lang];
  const years = { yes: [true, 'Six years are enough'], nearly: [null, 'One year short'], over: [false, 'Six years are too many'] }[j.years];
  return [['Water', ...water], ['Home', ...home], ['Pay', ...pay], ['Language', ...lang], ['Years', ...years]].map(([wish, good, text]) => ({ wish, good, text }));
}
/** What she has to name in their own money to earn what she earns now. */
export function needs(j) {
  const [coin, per] = j.pay_in.split('/'), share = (j.now - j.from) / (j.to - j.from), raw = j.pay_from + share * (j.pay_to - j.pay_from);
  const step = raw > 1e5 ? 5000 : raw > 1e4 ? 500 : 50, up = Math.ceil(raw / step - 1e-6) * step;
  return `${money(up)} ${{ EUR: 'euros', DKK: 'kroner', NOK: 'kroner', SEK: 'kronor', GBP: 'pounds' }[coin]} a ${per}`;
}
export const theirs = (j) => { const [c, per] = j.pay_in.split('/'); return `${money(j.pay_from)} to ${money(j.pay_to)} ${{ EUR: 'euros', DKK: 'Danish kroner', NOK: 'Norwegian kroner', SEK: 'Swedish kronor', GBP: 'pounds' }[c]} a ${per}`; };
export function line(j, day) {
  const s = stands(j, day), n = between(day, j.deadline);
  if (s === 'offer') return 'They made an offer';
  if (s === 'refused') return 'They said no';
  if (s === 'missed') return `Missed, it closed on ${date(j.deadline)}`;
  if (s === 'closed') return `Closed on ${date(j.deadline)}`;
  if (j.did) return j.did;
  if (s === 'sent') return j.sent ? `Sent ${date(j.sent)}, no answer` : 'Sent, no answer';
  if (s === 'talks') return j.talk && between(day, j.talk.slice(0, 10)) >= 0 ? `Second talk ${full(j.talk.slice(0, 10))}, ${j.talk.slice(11)}` : j.talk ? 'Second talk done, no answer' : n >= 0 ? `In talks, sketch ${due(day, j.deadline)}` : 'In talks, sketch was due';
  return n === 0 ? 'Closes today' : n === 1 ? 'Closes tomorrow' : `Closes ${date(j.deadline)}, ${n} days left`;
}
