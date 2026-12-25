"""blindall.py: every brain build of an app since Tuesday under a letter, three readers with letters of their own; sheets: 1 opening on the phone, 2 the phone's other views, 3 pages, 4 dark, 5 computer."""
import json, random, sys
from pathlib import Path
from PIL import Image
S = Path('WORK'); SH = S / 'looks/shots2'; O = S / 'foren/blind'; K = Path('TRIALS/keys')
APPS = {
 'stones': {'tue': 'ex8m-stones-newest', 'lean13': 'ex13-stones-lean', 'mk14': 'ex14-stones-maker', 'mk19': 'ex19-stones-maker', 'mk21': 'ex21-stones-maker', 'mk22': 'ex22-stones-maker'},
 'jobs': {'tue': 'ex8-jobs-newest', 'lean13': 'ex13-jobs-lean', 'mk14': 'ex14-jobs-maker', 'mk16': 'ex16-jobs-maker', 'mk17': 'ex17-jobs-maker', 'mk21': 'ex21-jobs-maker', 'mk22': 'ex22-jobs-maker'},
 'cards': {'tue': 'ex8-cards-newest', 'lean13': 'ex13-cards-lean', 'mk14': 'ex14-cards-maker', 'mk17': 'ex17-cards-maker', 'mk21': 'ex21-cards-maker', 'mk22': 'ex22-cards-maker'},
 'photos': {'tue': 'ex8-photos-newest', 'lean13': 'ex13-photos-lean', 'mk14': 'ex14-photos-maker', 'mk15': 'ex15-photos-maker', 'mk18': 'ex18-photos-maker', 'mk21': 'ex21-photos-maker', 'mk22': 'ex22-photos-maker'},
 'closed': {'tue': 'ex8-closed-newest', 'lean13': 'ex13-closed-lean', 'mk18': 'ex18-closed-maker', 'mk21': 'ex21-closed-maker'},
}
SHEETS = [[f'phone-{i}' for i in range(1, 5)], [f'more-{i}' for i in range(1, 5)] + ['then-1', 'then-2'], ['page1-1', 'page1-2', 'page1-3', 'page2-1', 'page2-2'], ['dark-1', 'dark-2'], ['desk-1', 'desk-2']]
def row(d, names, out, h=900):
    ims = [Image.open(d / f'{n}.png').convert('RGB') for n in names if (d / f'{n}.png').exists()]
    if not ims: return 0
    ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
    s = Image.new('RGB', (sum(i.width for i in ims) + 12 * (len(ims) - 1), h), (120, 120, 120)); x = 0
    for i in ims: s.paste(i, (x, 0)); x += i.width + 12
    s.save(out, quality=88); return len(ims)
keys = {}; have = {}
for app, b in APPS.items():
    if sys.argv[1:] and app not in sys.argv[1:]: continue
    for r in (1, 2, 3):
        names = [n for n in b if (SH / b[n] / 'phone-1.png').exists()]; random.Random(f'{app}{r}x').shuffle(names)
        o = O / f'{app}-r{r}'; o.mkdir(parents=True, exist_ok=True); [f.unlink() for f in o.glob('*.jpg')]
        keys[f'{app}-r{r}'] = {}; have[f'{app}-r{r}'] = []
        for l, n in zip('ABCDEFGH', names):
            keys[f'{app}-r{r}'][l] = n
            for i, s in enumerate(SHEETS, 1):
                if row(SH / b[n], s, o / f'{l}-{i}.jpg'): have[f'{app}-r{r}'].append(f'{l}-{i}')
K.mkdir(exist_ok=True); (K / 'blindall.json').write_text(json.dumps(keys)); (S / 'foren/have.json').write_text(json.dumps(have))
print({k: len(v) for k, v in have.items()}); print({k: ''.join(v) for k, v in keys.items()})
