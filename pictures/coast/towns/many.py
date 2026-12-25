"""many.py px night outpattern ids...: one after the other; one that fails is named, the rest go on"""
import sys, traceback; sys.path.insert(0, '/tmp/nora/towns/make'); from town import sew; from places import AT
px, night, out = float(sys.argv[1]), sys.argv[2] == '1', sys.argv[3]
for i in (sys.argv[4:] if sys.argv[4] != 'all' else AT):
    try: sew(i, px, night, out % i)
    except Exception: e = traceback.format_exc().strip().split('\n'); print('FAILED', i, [l.strip()[:90] for l in e if 'line' in l][-1], e[-1][:160], flush=True)
