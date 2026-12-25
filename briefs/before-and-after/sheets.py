"""The two sheets an illustrator opens first: hands.jpg (every hand with its pictures and its name) and level.jpg (the best of all, large)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
S = Path('WORK')
K = S / 'wt-studio/kits/look'
SHOW = K / 'hands/show'
if not SHOW.is_dir():
    SHOW = S / 'spike/show'
font = lambda size: ImageFont.truetype(str(next((Path.home() / '.cache').rglob('Inter*.ttf'), '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')), size)
HANDS = [(n, w) for n, w in (('thread', 'thread.py  embroidery'), ('crayon', 'crayon.py  chalk lithograph'), ('paint', 'paint.py  gouache'), ('card', 'card.py  cut paper, town plans'), ('lino', 'lino.py  linocut in few inks'), ('stage', 'stage.py  things in real light'))
         if (SHOW / f'{n}-1.jpg').is_file()]
# ---- hands.jpg: one column of three for each hand
w, h, g, top = 420, 909, 22, 64
W, H = len(HANDS) * (w + g) + g, top + 3 * (h + g)
s = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(s)
for c, (n, words) in enumerate(HANDS):
    x = g + c * (w + g)
    d.text((x, 20), words, font=font(24), fill='black')
    for r in (1, 2, 3):
        f = SHOW / f'{n}-{r}.jpg'
        if f.is_file():
            s.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, top + (r - 1) * (h + g)))
k = min(1, 2576 / max(W, H))
s = s.resize((round(W * k), round(H * k)), Image.LANCZOS)
s.save(K / 'hands.jpg', quality=74, optimize=True, progressive=True)
print('hands.jpg', s.size, (K / 'hands.jpg').stat().st_size // 1024, 'KB', [n for n, _ in HANDS])
# ---- level.jpg: six of the best, three to a row
best = [Path(p) for p in sys.argv[1:]] or [S / 'spike/crayon/phone.png', SHOW / 'thread-1.jpg', SHOW / 'card-2.jpg', SHOW / 'lino-2.jpg', SHOW / 'thread-3.jpg', SHOW / 'card-1.jpg']
w, h, g = 585, 1266, 24
s = Image.new('RGB', (3 * w + 4 * g, 2 * h + 3 * g), 'white')
for i, f in enumerate(best[:6]):
    s.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (g + i % 3 * (w + g), g + i // 3 * (h + g)))
s.save(K / 'level.jpg', quality=74, optimize=True, progressive=True)
print('level.jpg', s.size, (K / 'level.jpg').stat().st_size // 1024, 'KB')
