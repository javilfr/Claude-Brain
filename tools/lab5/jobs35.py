from PIL import Image, ImageDraw
import glob, os
try:
    import pillow_avif
except Exception: pass
R='TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/jobs/site/img/job/'
N=sorted(os.listdir(R)); print(len(N), os.listdir(R+N[0])[:12])
w=230; cols=9; ims=[]
for n in N:
    p=R+n+'/phone.avif'
    if not os.path.exists(p): continue
    im=Image.open(p).convert('RGB'); im=im.resize((w, round(im.height*w/im.width)), Image.LANCZOS); ims.append((n, im))
h=max(i.height for _,i in ims); print(len(ims), h, {i.size for _,i in ims})
rows=(len(ims)+cols-1)//cols; h=min(h,520)
o=Image.new('RGB',(cols*(w+6),rows*(h+20)),'black'); d=ImageDraw.Draw(o)
for k,(n,im) in enumerate(ims):
    x=(k%cols)*(w+6); y=(k//cols)*(h+20); o.paste(im.crop((0,0,w,h)),(x,y)); d.text((x+4,y+h+4),n[:34],fill='white')
o.save('WORK/lab5/jobs35.jpg',quality=86); print(o.size)
