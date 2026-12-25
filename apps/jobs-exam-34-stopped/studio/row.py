import sys
from PIL import Image
H=int(sys.argv[2]);a=[Image.open(f'/tmp/nora/see/{n}.png').convert('RGB') for n in sys.argv[3:]];a=[x.resize((int(x.width*H/x.height),H)) for x in a]
o=Image.new('RGB',(sum(x.width+8 for x in a),H));X=0
for x in a:o.paste(x,(X,0));X+=x.width+8
o.save('/tmp/nora/see/'+sys.argv[1],quality=88)
