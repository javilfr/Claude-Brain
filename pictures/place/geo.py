"""the true ground: OpenStreetMap by OpenFreeMap tiles, in points of a picture. tiles(z, box) -> {layer: [(kind, rings, tags)]} in mercator 0..1"""
import sys, math, json, os
LOOK='TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/Claude-Brain/kits/look'
sys.path.insert(0,LOOK)
import importlib.util
_s=importlib.util.spec_from_file_location('nmap',LOOK+'/map.py'); M=importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
import numpy as np
from concurrent.futures import ThreadPoolExecutor
LAYERS={b'water',b'waterway',b'landcover',b'landuse',b'park',b'building',b'transportation',b'aeroway'}
def merc(lat,lon): return (lon+180)/360, .5-math.log(math.tan(math.pi/4+math.radians(lat)/2))/(2*math.pi)
def tiles(z,x0,y0,x1,y1,want=LAYERS):
    n=2**z; T=[(x,y) for x in range(int(x0*n),int(x1*n)+1) for y in range(int(y0*n),int(y1*n)+1)]; url=M.vector_url()
    def one(t):
        b=M.get(url.format(z=z,x=t[0],y=t[1]),f'v/{z}-{t[0]}-{t[1]}.pbf'); return t,(M.decode(b,want) if b else {})
    with ThreadPoolExecutor(12) as p: return n,list(p.map(one,T))
