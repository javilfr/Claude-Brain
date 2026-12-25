import sys; sys.path.insert(0,'WORK/wt-studio/kits/look/hands')
from card import *
s = Sheet(390, 300, px=2, seed=3)                       # night=True: the same lines, by moon and lamps
s.sky(170); s.cloud(290, 80, 120)
s.hills([[(0, 120), (90, 60), (200, 130), (390, 90)], [(0, 150), (180, 120), (390, 160)]], 0, 390, 180, ('#b9cdd6', '#6f9a8a'))
s.woods(0, 200, 178, 40)
s.house(250, 180, 70, 32)
s.ground([(-9, 176), (200, 179), (399, 177)], '#8fae6a', up=1)
s.mirror(188, 300, tint=['#2f8f95', '#7cc4b8'])
s.boat(120, 235, 70, view='side'); s.bird('duck', 300, 250, 34)
s.words('Still water', ('Fraunces', 700), 40, 20, 60, '#23486a')
s.words('one evening at the lake', 'Inter', 13, 22, 82, '#23486a')
s.save('small.png')
