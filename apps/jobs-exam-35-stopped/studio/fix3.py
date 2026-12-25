s=open('/tmp/nora/mk.py').read(); s=s.replace("Go once in January before you say yes, on a grey day.","Go there once before you say yes, on a grey day."); open('/tmp/nora/mk.py','w').write(s)
p='site/js/rules.js'; t=open(p).read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
r("    if (s === 'worth') {\n      const askFirst","    o.head ||= 'Open again'; o.step ||= 'Read the advertisement once more, then decide.';\n    if (s === 'worth') {\n      const askFirst")
r("  return n <= 6 ? `${name(a)} closes","  const twin = n <= 6 && jobs.find((j) => j !== a.job && standing(j, today) === 'worth' && j.deadline === a.job.deadline);\n  if (twin) return `${name(a)} and ${twin.city} close ${when(today, twin.deadline)}. ${name(a)} first.`;\n  return n <= 6 ? `${name(a)} closes")
open(p,'w').write(t)
