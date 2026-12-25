p='site/js/rules.js'; t=open(p).read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
r("// and data/judged.json (what was thought about each job).","// and data/judged.json (what was thought about each job). What happens later is written into jobs.json beside the job: state, and where known\n// \"sent\": \"2026-12-26\", \"asked\": the day she asked how it stands, \"messaged\": the day Mette was asked, \"handed\": the day the sketch went out, \"talk\": {\"at\": \"2026-12-29T10:00\", \"line\": \"by video\"}.")
r("return { ...job, ...j, company: job.company, id,","return { showFrom: 2, ...j, ...job, id, known: !!judged[id],")
a=t.index("const workday ="); b=t.index("// Everything that has a day of its own")
t=t[:a]+'''const workday = (d) => { while (['Saturday', 'Sunday'].includes(weekday(d)) || d.slice(5) === '01-01') d = plus(d, 1); return d; };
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
  return n <= 6 ? `${name(a)} closes ${when(today, a.job.deadline)}. That one first.` : `Nothing is burning. Write to ${name(a)} today.`;
}

// What a job's page says on a day, in every state it can come into. What was thought about it holds as long as it stands where it stood then.
const LANGS = { DE: 'de', DK: 'da', NO: 'da' };
export const langOf = (job) => job.lang || LANGS[job.country] || 'en';
function asking(job) {
  const d = job.sent, m = d ? +d.slice(5, 7) - 1 : 0, n = d ? +d.slice(8) : 0, l = langOf(job);
  const MDE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'], MDA = ['januar', 'februar', 'marts', 'april', 'maj', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'december'];
  if (l === 'de') return `Guten Tag,\\n\\n${d ? `am ${n}. ${MDE[m]} habe ich mich` : 'vor einiger Zeit habe ich mich'} bei Ihnen beworben (${job.role}). Die Stelle interessiert mich weiterhin sehr. Können Sie mir sagen, wann Sie entscheiden?\\n\\nMit freundlichen Grüßen\\nNora`;
  if (l === 'da') return `Kære ${job.company}\\n\\n${d ? `Den ${n}. ${MDA[m]} sendte jeg` : 'For nogen tid siden sendte jeg'} min ansøgning (${job.role}). Jeg er stadig meget interesseret. Kan I sige, hvornår I regner med at beslutte jer?\\n\\nVenlig hilsen\\nNora`;
  return `Dear ${job.company},\\n\\n${d ? `On ${date(d)}` : 'Some time ago'} I applied for the position (${job.role}). I am still very interested. Could you tell me when you expect to decide?\\n\\nKind regards,\\nNora`;
}
export function page(job, today, time = '00:00') {
  const s = standing(job, today), was = job.worth > 0 ? 'open' : job.fit ? 'sent' : job.talk || job.sketch ? 'talking' : 'over', is = ['worth', 'perhaps', 'no'].includes(s) ? 'open' : s, same = job.known && was === is;
  const o = { state: s, days: left(today, job.deadline), head: same ? job.head : null, step: same ? job.step : null, do: 'For now', drafts: [] };
  if (is === 'open') {
    if (!job.known) { o.head = 'New on the list'; o.step = 'Read the advertisement, then say whether it is worth a letter.'; }
    if (s === 'worth') {
      const askFirst = mette(job, today); o.do = askFirst ? `A line to ${job.message.to}` : job.forms ? 'The forms' : 'The letter';
      if (job.message && !askFirst) o.step = job.later || job.step;
      if (askFirst) o.drafts.push({ open: 'Read the message', to: job.message.to, text: job.message.text, subject: job.role, lang: 'en' });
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

'''+t[b:]
r("if (s === 'sent' && askOn(job) >= today)","if (s === 'sent' && !job.asked && askOn(job) >= today)")
r("    if (s === 'talking' && job.sketch && job.sketch.by >= today) out.push({ on: job.sketch.by, kind: 'sketch', job });\n","    if (s === 'talking' && job.sketch && !job.sketch.done && !job.handed) out.push({ on: today, kind: 'sketch', job });\n")
r("export const plus =","export const clock = (now = new Date()) => new Intl.DateTimeFormat('en-GB', { timeZone: ZONE, hour: '2-digit', minute: '2-digit' }).format(now); // the hour in Bremen\nexport const plus =")
open(p,'w').write(t)
s=open('/tmp/nora/mk.py').read(); s=s.replace("""j('stadt-luebeck-gruenflaechen','Stadt Lübeck, Grünflächen',6,"Safe, near, and nearly closed\"""","""j('stadt-luebeck-gruenflaechen','Stadt Lübeck, Grünflächen',6,"Safe, near, 30 days off\""""); s=s.replace(''' "The forms take longer than the letter. Begin with them.","Fill in the forms first, the letter is the short part.",''',''' "The forms take longer than the letter. Begin with them.","Fill in the forms first, the letter is the short part.",forms=True,'''); s=s.replace("talk=dict(at=\"2026-12-29T10:00\",line=\"by video, three people\",showFrom=2)","talk=dict(at=\"2026-12-29T10:00\",line=\"by video, three people\")"); open('/tmp/nora/mk.py','w').write(s)
