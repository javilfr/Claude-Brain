"""plan.py: fetches the true ground plan of Kammerslusen near Ribe (west is up, 1500 m across the phone) into kammerslusen.pkl."""
import pickle
from model import *
p = town_map(55.3395, 8.672, 1500, h=1000, turn=90); p.pop('at'); pickle.dump(p, open('kammerslusen.pkl', 'wb'))
