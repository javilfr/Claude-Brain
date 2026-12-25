"""Only the phone's ground again: /tmp/bv/bin/python ground_only.py"""
import sys,os; sys.path.insert(0,'/tmp/cards/one/make')
import things as t; from things import *; import phone as V
px=float(sys.argv[1]); t.reset(); t.KEEP=True; V.E.put(px); V.base(); V.lights(); V.shoe_(0); g=sys.argv[2]; shoot(g,samples=48 if px>2 else 16); grade(g); print('GROUND',flush=True)
