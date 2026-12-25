"""The first screen on the phone. python3 phone.py <LOOK> <out.png> [px]"""
import sys, os; sys.path[:0] = [sys.argv[1] + '/hands', os.path.dirname(os.path.abspath(__file__))]
from table import *; R = art.REF
def phone(px=3, line=('Sixteen against a king.', 'What does the book say?')):
    s = Sheet(390, 844, px, 7, inks=INKS, light=(-.55, -.85)); e = Eye(); SH = '#f3ecdd'
    his, yours, hers = model(R + '/hand1.png', .77, top=.62), model(R + '/hand2.png', .77, ('#863d30', '#e0a07c', '#f7d3b0')), model(R + '/hand2.png', .77, ('#6a3022', '#bf7a50', '#e6ae7c'), calm=3.2); his2 = model(R + '/hand1.png', .77, ring=False, top=.62)
    cloth(s, e); waistcoat(s, e)
    for i, t in enumerate(line): s.words(t, ('Besley', 700), 24, 195, 72 + i * 30, '#fdeecb', 'middle')
    tray(s, e); prints(s, e)
    hand(s, his2, 78, 128, 72, 144); hand(s, his, 219, 131, 71, -139, True)
    sleeve(s, [(-40, 142), (28, 138), (95, 146)], 54, 38, SH, 13, seed=3); sleeve(s, [(430, 142), (346, 138), (277, 147)], 54, 38, SH, 13, seed=5)
    shoe(s, e, (296, 224)); holder(s, e, (50, 232)); sign(s, e, (334, 289), turn=-3)
    card(s, e, (165, 265), 'Kd', 1); card(s, e, (229, 265), 'back', -1.5)
    card(s, e, (168, 474), '10s', 4); card(s, e, (222, 481), '6h', -4)
    book(s, e, (56, 506)); calendar(s, e, (347, 487))
    stack(s, e, (195, 577)); rail(s, e)
    for i, w in enumerate(('HIT', 'STAND', 'DOUBLE', 'SPLIT', 'SURRENDER')): lammer(s, e, (45 + 75 * i, (636, 649, 653, 649, 636)[i]), w, w == 'SPLIT')
    glass(s, e, (332, 790))
    hand(s, hers, 44, 668, 88, 60, detail=.6, line=.3, rough=.025, ground='#3a1512'); sleeve(s, [(-60, 842), (-5, 800), (53, 757)], 86, 54, '#e3a42c', seed=8, folds=0, ribs=9, ground='#3a1512')
    hand(s, yours, 299, 471, 98, -66, rough=.06, shadow=(-3, 18), soft=4.5); sleeve(s, [(480, 606), (430, 590), (384, 570)], 70, 52, '#f3ecdd', stripes=('#1f3f73', 9, 3.6), seed=11, folds=3)
    return s
if __name__ == '__main__':
    s = phone(float(sys.argv[3]) if len(sys.argv) > 3 else 3); s.save(sys.argv[2])
