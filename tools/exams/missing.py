"""missing.py <run> <task> ...: the sheets that do not exist, as judge6/7 want them"""
import sys,json
from pathlib import Path
H=Path(__file__).parent/'judge'; run=sys.argv[1]; out=[]
for r in (1,2,3):
    for t in sys.argv[2:]:
        k=json.loads(Path(f'TRIALS/keys/looks-{run}-r{r}.json').read_text())[t]
        out+=[f'{run}-r{r}/{t}-{l}-{i}.jpg' for l in sorted(k) for i in range(1,6) if not (H/f'{run}-r{r}'/f'{t}-{l}-{i}.jpg').exists()]
print(json.dumps(out))
