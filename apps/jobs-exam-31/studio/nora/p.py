p='app/main.js';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b)
r("alt[id] || `${j.city} from above`","`${j.city} from above, stitched after its real plan, by ${j.by}`")
r("  ${words ? `<a class=\"do\" href=\"#letter\">","  ${j.ask && alive ? `<a class=\"do\" href=\"#asks\">${j.talk ? 'Questions to take with you' : 'Four thoughts for the sketch'}</a>` : ''}\n  ${words ? `<a class=\"do\" href=\"#letter\">")
r("alive ? `<section><h2>${j.talk","alive ? `<section id=\"asks\"><h2>${j.talk")
r("page.querySelector('a[href=\"#letter\"]')?.addEventListener('click', (e) => { e.preventDefault(); document.getElementById('letter').scrollIntoView({ behavior: 'smooth' }); });","page.querySelectorAll('a[href=\"#letter\"], a[href=\"#asks\"]').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); document.getElementById(a.hash.slice(1)).scrollIntoView({ behavior: 'smooth' }); }));")
open(p,'w').write(s)
