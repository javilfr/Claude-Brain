import json
from PIL import Image
ids=list(json.load(open('data/words.json')))
w=Image.new('RGB',(12*160,3*190),(20,38,58))
for n,i in enumerate(ids):
    for e in ('webp','avif'):
        for s in ('','-night'): a=Image.open(f'img/towns/{i}{s}.{e}'); a.load(); assert a.width==1520,(i,a.size)
    a=Image.open(f'img/towns/{i}-night.webp').convert('RGBA').resize((157,186)); w.paste(a,(n%12*160,n//12*190),a)
w.save('/tmp/nora/nights.png'); print('all 34 whole, day and night')
