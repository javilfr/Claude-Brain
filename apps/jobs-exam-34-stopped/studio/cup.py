import sys
from PIL import Image
f=sys.argv[1];T='TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/jobs/img/things/'
p=f'/tmp/nora/first/pieces/{f}/home.yes.png';im=Image.open(p);b=im.getchannel('A').point(lambda a:255*(a>40)).getbbox()
cup=Image.open(T+('home-day-night.webp' if 'night' in f else 'home-day.webp')).convert('RGBA');cup=cup.crop(cup.getbbox())
h=int((b[3]-b[1])*.86);w=int(cup.width*h/cup.height);cup=cup.resize((w,h),Image.LANCZOS)
o=Image.new('RGBA',im.size);o.alpha_composite(cup,((b[0]+b[2])//2-w//2,(b[1]+b[3])//2-h//2));o.save(p,compress_level=1);print(f,b,w,h)
