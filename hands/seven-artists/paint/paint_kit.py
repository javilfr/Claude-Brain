import sys, os, json
sys.path.insert(0, 'WORK/wt-studio/kits/look/hands')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from paint import *
from people import figure, people
def only(parts, thing=False): return [p for p in parts if bool(p.get('thing')) == thing]
