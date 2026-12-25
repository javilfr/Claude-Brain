from PIL import Image, ImageDraw, ImageFont
import glob, os
R='TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/jobs/img/town/'
N=['trondheim','hamburg','luebeck','rotterdam','bergen','ribe','leipzig','aarhus','utrecht','apeldoorn','vejle','nijmegen']
S={'luebeck':'Lübeck'}
w,h=560,480; g=14; cols=2
rows=(len(N)+cols-1)//cols
o=Image.new('RGB',(cols*w+(cols+1)*g, rows*(h+44)+g),'#f3ead8'); d=ImageDraw.Draw(o)
f=ImageFont.truetype([p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSerif.ttf' in p or 'LiberationSerif-Regular' in p][0],27)
for i,n in enumerate(N):
    q=sorted(glob.glob(R+n+'/*'),key=os.path.getsize); q=[x for x in q if 'phone' in os.path.basename(x) and 'night' not in os.path.basename(x)] or q
    im=Image.open(q[-1]).convert('RGB'); k=im.width/390; im=im.crop((0,0,im.width,int(334*k))).resize((w,h),Image.LANCZOS)
    x=g+(i%cols)*(w+g); y=g+(i//cols)*(h+44); o.paste(im,(x,y)); d.text((x+4,y+h+4),S.get(n,n.capitalize()),font=f,fill='#2b2a33')
o.save('WORK/lab5/towns12.jpg',quality=88); print(o.size, os.path.getsize('WORK/lab5/towns12.jpg'))
