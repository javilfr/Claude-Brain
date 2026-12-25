#!/usr/bin/env python3
"""python3 tests/test_site.py: the published site says what data/photos.json says, and nothing on the wall is out of place."""
import html, json, os, re, subprocess, sys
from urllib.parse import unquote
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = f'{R}/site'
sys.path.insert(0, f'{R}/tools')
import build
read = lambda f: open(f'{S}/{f}', encoding='utf-8').read()
before = {f: read(f) for f in os.listdir(S) if f.endswith('.html')}
subprocess.run([sys.executable, f'{R}/tools/build.py'], check=True, stdout=subprocess.DEVNULL)
assert before == {f: read(f) for f in os.listdir(S) if f.endswith('.html')}, 'site/ was older than the data: it is built now, commit it'
data, wall, photos = build.load(); home = read('index.html'); who = data['photographer']; esc = build.e
assert len(photos) == len(data['photos']) == len({p['slug'] for p in photos})
for p in photos:
    one = read(p['slug'] + '.html')
    for t in (p['title'], p['note'], p['place']): assert esc(t) in one and esc(t) in home, (p['title'], t)
    for t in (str(p['iso']), p['aperture'], p['shutter'], build.full(p['day']), who['camera'], f'{p["mm"]} mm'): assert esc(t) in one, (p['title'], t)
    for w, h, price in who['print_sizes_cm']:
        assert any(f'{w} × {h} cm' in m and f'€{price}' in m and p['title'] in m for m in map(lambda m: unquote(html.unescape(m)), re.findall(r'href="(mailto:[^"]+)"', one))), (p['title'], w)
    for size, top, words in ((p['size'], p['top'], .215), (p['SIZE'], p['TOP'], .155)):
        assert top >= 0 and top + size <= 1, (p['title'], 'hangs over the edge')
        assert (top if p['words'] == 'above' else 1 - top - size) >= words - .001, (p['title'], 'no room for the words')
        if p['on']['horizon'] is not None: assert abs(top + p['on']['horizon'] * size - build.LINE) < .001, (p['title'], 'off the horizon')
    assert home.count(f'<i data-p="{p["slug"]}"') == 2, (p['title'], 'missing on a map: draw the map larger (tools/README.md)')
for f in before:
    if f == '404.html': continue
    for link in re.findall(r'(?:src|href)="([^"#]+)', read(f)) + [x.split()[0] for m in re.findall(r'srcset="([^"]+)"', read(f)) for x in m.split(', ')]:
        if not re.match(r'https?:|mailto:', link): assert os.path.exists(f'{S}/{link.split("?")[0]}'), (f, link)
# a new photograph without any entry in wall.json, of any shape and horizon
for hz in (None, 0, .02, .3, .5, .7, .98, 1):
    for size in (.1, .58, 1.5):
        a, t, side = build.hang(size, hz, .19); assert a > 0 and t >= -.001 and t + a <= 1.001, (hz, size, a, t)
print(f'ok: {len(photos)} photographs, {len(before)} pages')
