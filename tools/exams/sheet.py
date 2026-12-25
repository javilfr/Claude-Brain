"""sheet.py <out.png> <picture>... side by side, 390 px wide each"""
import sys
from PIL import Image
ims=[Image.open(p).convert('RGB') for p in sys.argv[2:]]
ims=[i.resize((390, round(i.height*390/i.width))) for i in ims]
h=max(i.height for i in ims); s=Image.new('RGB',(402*len(ims)-12,h),(120,120,120))
for k,i in enumerate(ims): s.paste(i,(402*k,0))
s.save(sys.argv[1])
