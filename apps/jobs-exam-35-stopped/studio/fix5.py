p='site/js/rules.js'; t=open(p).read()
def r(a,b,c=1):
    global t
    assert t.count(a)==c,(t.count(a),a[:100]); t=t.replace(a,b)
# a closing day is named, not only counted
r("export const left = (today, d) =>","export const closes = (today, d) => { const n = days(today, d); return n > 1 ? `closes ${weekday(d).slice(0, 3)} ${date(d)}, in ${n} days` : left(today, d); };\nexport const left = (today, d) =>")
r("const o = { state: s, days: left(today, job.deadline),","const o = { state: s, days: closes(today, job.deadline),")
r("      if (job.send) o.drafts.push(","      if (job.forms && !askFirst) o.drafts.push({ open: 'What to have ready', forms: true, to: job.company, list: job.forms, lang: langOf(job) });\n      if (job.send) o.drafts.push(")
# today says the same everywhere
r("  for (const { on, job } of letters(jobs, today)) out.push({ on, kind: 'letter', job });","  for (const { on, job } of letters(jobs, today)) out.push({ on, kind: 'letter', job });\n  for (const { job, ask } of tasks(jobs, today).filter((t) => t.kind === 'message' && !t.decide)) out.push({ on: today, kind: ask ? 'ask' : 'message', job });")
r("if (s === 'sent' && !job.asked && askOn(job) >= today)","if (s === 'sent' && !job.asked && askOn(job) >= today && !out.some((e) => e.kind === 'ask' && e.job === job))")
open(p,'w').write(t)

p='/tmp/nora/mk.py'; t=open(p).read(); i=t.index('forms'); print(t[max(0,i-200):i+200])

p='site/js/views.js'; t=open(p).read()
a=t.index("  const h = make('h2', draft.ask"); b=t.index("  copy.type = shut.type")
t=t[:a]+'''  const h = make('h2', draft.forms ? `${draft.to}: what to have ready` : draft.ask ? `Asking ${job.company} how it stands` : `To ${draft.to}`); h.id = 'sheet-h';
  const row = make('div', '', 'do'), shut = make('button', 'Put it back'); let rest;
  if (draft.forms) { // what the forms will want, from the list and from what is known of her; the forms themselves are with the office
    const ul = make('ul', ''); ul.append(...draft.list.map((x) => make('li', x))); const a = make('a', 'Look for the forms online'); a.href = w.R.seek(job); a.target = '_blank'; a.rel = 'noopener';
    row.append(a, shut); rest = [ul];
  } else {
    const p = make('p', `A first draft ${LANG[draft.lang]}. Change what does not sound like you.`, 'aside'), text = make('div', draft.text, 'text'), copy = make('button', 'Copy the words'), mail = make('a', 'Open in Mail'); text.lang = draft.lang; copy.type = 'button';
    mail.href = `mailto:?subject=${encodeURIComponent(draft.subject)}&body=${encodeURIComponent(draft.text)}`;
    copy.onclick = async () => {
      try { await navigator.clipboard.writeText(draft.text); copy.textContent = 'Copied'; } catch { const r = document.createRange(); r.selectNodeContents(text); getSelection().removeAllRanges(); getSelection().addRange(r); copy.textContent = 'Marked, now copy it'; }
      setTimeout(() => { copy.textContent = 'Copy the words'; }, 2500);
    };
    rest = [p, text]; row.append(copy, mail, shut);
  }
  shut.type = 'button'; d.append(h, ...rest, row); document.body.append(d);
'''+t[t.index("  const closed = w.layer(() => { d.close(); d.remove(); });\n  shut.onclick"):]
r("KIND = { letter: 'write', sketch: 'write',","KIND = { letter: 'write', message: 'write', sketch: 'write',")
r("TELL = { letter: 'write to',","TELL = { letter: 'write to', message: 'send the message to',")
r("rank = { talk: 0, letter: 1, sketch: 2, closes: 3, ask: 4 }","rank = { talk: 0, letter: 1, sketch: 2, message: 2, ask: 3, closes: 4 }")
# the map keeps what was chosen
r("const tell = (j) => {","const tell = (j) => { chosen = j.id;")
r("if (!desk) tell(R.tasks(jobs, today)[0]?.job || R.ranked(jobs, today)[0]);","if (!desk) tell(jobs.find((j) => j.id === chosen) || R.tasks(jobs, today, R.clock())[0]?.job || R.ranked(jobs, today)[0]);")
r("async function where(s, w) {","let chosen = null; // the post one had tapped, for the way back\nasync function where(s, w) {")
r("['34 jobs on the coast from Trondheim to Ghent, with the way by train from Bremen.']","[`${jobs.length} jobs, with the way by train from Bremen.`]")
r("b.setAttribute('aria-label', 'All 34 jobs')","b.setAttribute('aria-label', `All ${jobs.length} jobs`)")
r("all: 'All 34',","all: '-',")
# a real link opens in every browser
r("const find = () => window.open(R.seek(job), '_blank', 'noopener'); T['ad.role'] = link('Find it online', find, `Look for the advertisement of ${job.company} on the web`);","const ad = document.createElement('a'); ad.className = 'plain'; ad.textContent = job.link ? 'Open the ad' : 'Search for the ad'; ad.href = job.link || R.seek(job); ad.target = '_blank'; ad.rel = 'noopener'; ad.setAttribute('aria-label', `${ad.textContent}: ${job.company}, opens beside this page`); T['ad.role'] = ad; const find = () => ad.click();")
open(p,'w').write(t)
