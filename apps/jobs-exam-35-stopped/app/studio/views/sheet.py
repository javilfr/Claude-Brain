import sys; from PIL import Image
six='marsk blau-gruen-partner stadt-luebeck-gruenflaechen kystnaer fjord-falk bygd'.split(); D='/tmp/nora/views/job/'; suf=sys.argv[1]; which=sys.argv[2]; out=sys.argv[3]; w=int(sys.argv[4])
im=[Image.open(f'{D}{i}/{which}{suf}.png').convert('RGB') for i in (sys.argv[5].split(',') if len(sys.argv)>5 else six)]
im=[a.resize((w,round(a.height*w/a.width)),3) for a in im]; n=len(im) if which=='phone' else min(2,len(im)); r=-(-len(im)//n); h=im[0].height
S=Image.new('RGB',(n*(w+10)-10,r*(h+10)-10),'#777')
for i,a in enumerate(im): S.paste(a,(i%n*(w+10),i//n*(h+10)))
S.save(out,quality=88)
