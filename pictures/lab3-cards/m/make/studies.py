"""Three small ones. After two seconds a stranger understands / the hardest thing said about it / what answers that.
THERE   "It is my turn at a blackjack table." / Any casino game: baize, gold letters, a black void. / One lamp on this one hand; the dealer's dark waistcoat asks the question; his five plastic lammers are the moves; your own book and calendar lie on the cloth.
ABOVE   "A whole table, and two of us at it." / A plan with toys on it: nobody can play so small. / The table turned upright, its rail sweeping down the page like a coast, so the seats, the shoe and the way of the deal are seen at once.
IN THE HAND   "Somebody learns this from a little book, at home." / A mock-up hand holding a product. / The practice cloth on the kitchen table by day, the book's cloth cover carrying the words, the real hand of cards beneath it."""
import sys, numpy as np; sys.path[:0] = [sys.argv[1] + '/hands', sys.path[0]]
from crayon import *; from geo import *
from PIL import Image
INK = {'poster': ['#f2b632', '#d5262c', '#3aa6a0', '#1f4f7c', '#a08c78', '#201a2a']}['poster']
SUIT = '♠♥♦'
def card(s, q, t, c, back=False):
    q = np.float32(q); s.shadow(q, 4, .6); s.area(q, '#c22f33' if back else '#fbf3e0', rough=.04)
    if not back: s.words(t.strip(SUIT), ('Bitter', 700), np.hypot(*(q[1] - q[0])) * .5, *(q.mean(0) + [0, 10]), c, 'middle')
def pic(s, path, x, y, w, turn, flip=False): s.after(path, x, y, w, turn=turn, flip=flip)
def there():
    s = Sheet(390, 844, 1, 3, inks=INK); e = Eye(); P = e.p
    s.area(box(0, 0, 390, 844), lambda x, y: mix(rgb('#1f8a63'), rgb('#0b3d3a'), np.clip(((x - 195) / 330) ** 2 + ((y - 440) / 420) ** 2, 0, 1)), rough=.1)
    s.area(box(0, 0, 390, 158), '#2a2033'); s.words('Sixteen against a king.', ('Bitter', 700), 28, 195, 84, '#fbeccb', 'middle'); s.words('What does the book say?', ('Bitter', 700), 28, 195, 118, '#fbeccb', 'middle')
    s.area(P([(-22, 66), (22, 66), (22, 74), (-22, 74)]), '#3a2720')
    for i in range(9): s.area(P(rect((-17 + i * 4.2, 70), 3.6, 7)), ['#c9362b', '#efe6d0', '#23528c', '#2c2a3d'][i % 4])
    pic(s, 'ref/hand1.png', 40, 120, 70, 130); pic(s, 'ref/hand1.png', 270, 120, 70, -130, True)
    card(s, P(rect(e.g(165, 262), 6.35, 8.9)), 'K♦', '#c22f33'); card(s, P(rect(e.g(232, 262), 6.35, 8.9)), '', '', True)
    s.words('By the Book', ('Bitter', 700), 38, 195, 352, '#f3cf73', 'middle')
    for r, c in ((40, '#f7ead0'), (43, '#f3cf73'), (46.5, '#f7ead0')): s.line(P(ring((0, 72), r, 40, 215, 325)), 5, c)
    card(s, P(rect(e.g(170, 505), 6.35, 8.9, 5)), '10♠', '#1b1f33'); card(s, P(rect(e.g(222, 512), 6.35, 8.9, -4)), '6♥', '#c22f33')
    s.area(P([(12, 57), (22, 60), (22, 73), (15, 73)]), '#b3282e'); s.area(P([(-21, 58), (-13, 58), (-13, 64), (-21, 64)]), '#bfe0da')
    s.area(np.concatenate([P(ring((0, 74), 73, 60, 215, 325)), [(390, 900), (0, 900)]]), '#a4572f')
    for i in range(5): s.area(P(ring(e.g(41 + i * 77, [628, 645, 650, 645, 628][i]), 2.5)), '#f6ecd2', edge=1)
    s.area(P(rect(e.g(50, 530), 7.5, 10, 8)), '#23528c'); pic(s, 'ref/hand2.png', 300, 480, 90, -50); s.area(P(ring(e.g(340, 745), 3)), '#e8c98a')
    return s
def above():
    s = Sheet(390, 844, 1, 4, inks=INK); s.area(box(0, 0, 390, 844), '#6d2c3a')
    s.area(oval(-20, 440, 372, 390), '#5b3324'); s.area(oval(-20, 440, 346, 364), '#a4283a'); s.area(box(0, 200, 74, 480), '#3a2720')
    for i in range(12): s.area(box(8, 214 + i * 38, 56, 30), ['#f7ead0', '#23528c', '#2c2a3d'][i % 3])
    for i in range(7):
        a = math.radians(-66 + i * 22); x, y = -20 + 300 * math.cos(a), 440 + 316 * math.sin(a); s.line(np.float32(turned([(-17, -24), (17, -24), (17, 24), (-17, 24), (-17, -24)], (x, y), math.degrees(a))), 2.5, '#f3cf73', smooth=False)
    card(s, turned([(-25, -35), (25, -35), (25, 35), (-25, 35)], (215, 420), 0), '10♠', '#1b1f33'); card(s, turned([(-25, -35), (25, -35), (25, 35), (-25, 35)], (246, 446), 6), '6♥', '#c22f33')
    card(s, box(98, 380, 46, 64), 'K♦', '#c22f33'); card(s, box(98, 456, 46, 64), '', '', True); s.area(box(84, 170, 60, 110), '#2a2033')
    s.words('By the Book', ('Bitter', 700), 46, 195, 92, '#fbeccb', 'middle'); s.words('Sixteen against a king. What does the book say?', ('Bitter', 600), 15, 195, 120, '#fbeccb', 'middle')
    pic(s, 'ref/hand2.png', 285, 380, 80, -80); pic(s, 'ref/hand2.png', 270, 590, 80, -50); return s
def held():
    s = Sheet(390, 844, 1, 5, inks=INK); s.area(box(0, 0, 390, 844), '#e2a765', along=88)
    s.area([(0, 330), (390, 270), (390, 844), (0, 844)], '#2b68a4'); s.area([(150, 0), (390, 0), (390, 210)], '#f6d490')
    q = turned([(-118, -165), (118, -165), (118, 165), (-118, 165)], (190, 235), -4); s.shadow(np.float32(q), 12); s.area(np.float32(q), '#b52b36', edge=1)
    s.words('By the Book', ('Bitter', 700), 38, 190, 170, '#f6d490', 'middle', turn=-4); s.words('Sixteen against a king.', ('Bitter', 600), 17, 192, 215, '#fbeccb', 'middle', turn=-4); s.words('What does the book say?', ('Bitter', 600), 17, 194, 240, '#fbeccb', 'middle', turn=-4)
    pic(s, 'ref/hand2.png', 200, 330, 190, -20)
    for x, t, c, a in ((95, '10♠', '#1b1f33', -5), (180, '6♥', '#c22f33', 4)): card(s, turned([(-50, -70), (50, -70), (50, 70), (-50, 70)], (x, 560), a), t, c)
    for i in range(5): s.area(oval(41 + i * 77, 715, 33), '#f6ecd2', edge=1)
    card(s, box(20, 425, 45, 63), 'K♦', '#c22f33'); return s
if __name__ == '__main__':
    im = []
    for f in (there, above, held): s = f(); im.append((np.clip(s.pull(), 0, 1) * 255).astype(np.uint8))
    g = np.full((844, 14, 3), 255, np.uint8); Image.fromarray(np.hstack([im[0], g, im[1], g, im[2]])).save('studies.jpg', quality=90)
