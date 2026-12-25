"""python3 picture.py out.png [px] : the first screen for the phone, 390 x 844 points."""
from things import *
TASKS = [('Draw the schoolyard', 'Studio Weide, Hamburg, due Monday'), ('Send the forms', 'Stadt Lübeck, due Sunday'), ('Finish the letter', 'Grün hoch Drei, Bremen, due Tuesday')]
# the creek: the lower edge of each bank (its cut side, over the water) and the near edge of each reach
BANK1 = [(395, 322), (300, 320), (200, 323), (90, 322), (30, 327), (-5, 334)]
TONGUE_A = ([(395, 377), (300, 380), (180, 379), (80, 380), (32, 386), (18, 392)], [(18, 392), (40, 399), (120, 402), (230, 400), (395, 403)])
TONGUE_B = ([(-5, 461), (90, 463), (200, 461), (290, 464), (326, 470), (338, 477)], [(338, 477), (318, 484), (230, 486), (120, 484), (-5, 488)])
NEAR = [(-5, 559), (60, 562), (130, 559), (210, 562), (290, 558), (395, 554)]
def phone(px=1, seed=4):
    s = Sheet(390, 844, px=px, seed=seed, inks=INKS, light=(1, -.6))
    dawn = sky(s); sun(s); ribe(s); flock(s); dike(s)
    sward(s, [(-5, HOR + 3), (395, HOR + 3), (395, 345), (-5, 345)], seed=2)
    creek(s, [(-5, 326), (395, 320), (395, 565), (-5, 565)], dawn); glitter(s, 322, ((328, 379), (408, 458)))
    bank(s, BANK1, 5)
    for t, h, sd in ((TONGUE_A, 7, 5), (TONGUE_B, 10, 7)):
        sward(s, ring(*t), seed=sd); tufts(s, [p for p in curve(t[0], 8) if p[0] < 306], h * .28, seed=sd); tufts(s, [p for p in curve(t[0], 8) if p[0] >= 306], h * .9, seed=sd); bank(s, curve(t[1], 8), h, sd)
    staff(s, 356, 432, 518)
    curlew(s, 350, 387, 50)
    sward(s, list(curve(NEAR, 8)) + [(395, 850), (-5, 850)], seed=9); tufts(s, curve(NEAR, 8), 9, seed=12)
    pan(s, 132, 680, 136, 34, dawn)
    for g in (('t3', 158, 598, 70, False), ('t1', 60, 618, 80, False), ('t2', 222, 640, 84, False), ('s1', 138, 660, 92, True), ('t5', 46, 690, 90, True)): goose(s, *g)
    shade(s, 700, 850); thicket(s, -8, 100, 742, 850); bag(s, 140, 792, .95); block(s, 268, 788, 116, 66); nora(s, 326, 786, 322); cup(s, 374, 724)
    for x, y, h, k in ((206, 850, 92, 3), (176, 856, 70, 5), (236, 856, 62, 8)): lavender(s, x, y, h, k)
    for i, (x, h, l) in enumerate(((-6, 128, .2), (8, 150, .17), (22, 118, .2), (34, 140, .12), (48, 92, .16), (62, 100, .10), (2, 96, .26))): reed(s, x, 852, h, l, i)
    words(s, TASKS)
    s.words('3 days', F1, 15, 350, 424, DARK, 'middle'); s.words('All 34', F1, 19, 376, 268, DARK, 'right'); s.words('Worth it', F1, 19.6, 138, 687, DARK, 'middle')
    return s
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q != '-v']; phone(float(a[1]) if len(a) > 1 else 1).save(a[0])
