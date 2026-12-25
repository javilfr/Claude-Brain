import sys; from PIL import Image
f=sys.argv[1]; K=('sand','marsh','quay','meadow','snow'); T=dict(sand='aarhus',marsh='ribe',quay='bergen',meadow='bremen',snow='trondheim'); g=lambda p:Image.open(p).convert('RGBA')
S=Image.new('RGB',(1580,1230),'white')
for i,k in enumerate(K):
    for n,s in enumerate(('','-night')):
        try: ft=g(f'/tmp/nora/views/town/{T[k]}/foot-phone{s}.webp'); ft=ft.resize((780,int(ft.height*780/ft.width)))
        except Exception: ft=Image.new('RGBA',(780,900),'#eedfb0' if not s else '#33406b')
        for j in (1,2):
            q=ft.crop((0,0 if j==1 else 160,780,200 if j==1 else 360)) if ft.height>360 else ft.crop((0,0,780,200)); 
            st=g(f'{f}/strips/{k}-{j}{s}.webp').resize((780,168),1); q.alpha_composite(st,(0,16))
            if n==0: S.paste(q.convert('RGB'),((j-1)*790,i*205))
            else: S.paste(q.convert('RGB').resize((390,100),1),((j-1)*395+0*790,1030+0)) if i==1 else None
    ft=g(f'/tmp/nora/views/town/{T[k]}/foot-phone-night.webp') if i in (2,4) else None
    if ft: 
        ft=ft.resize((390,int(ft.height*390/ft.width))).crop((0,0,390,100)); ft.alpha_composite(g(f'{f}/strips/{k}-1-night.webp').resize((390,84),1),(0,8)); S.paste(ft.convert('RGB'),(790 if i==2 else 1185,1030))
x=0
for s,c in (('','#ecd9a4'),('-night','#33406b')):
    for n in ('plant-yes','plant-nearly','plant-no','sign-today','sign-all'):
        q=g(f'{f}/things/{n}{s}.webp'); w=q.width*(2 if '3' in sys.argv[2:] else 2); h=int(q.height*w/q.width); 
        z=(w,h) if q.height<100 else (int(q.width*.6667),int(q.height*.6667)); q=q.resize(z,1); b=Image.new('RGBA',z,c); b.alpha_composite(q); S.paste(b.convert('RGB'),(x,1134 if 0 else 1132)); x+=z[0]+4
S.save('/tmp/nora/fix/tmp/ss.png')
