import sys; from PIL import Image
D='/tmp/nora/views/job/'; form,out,w,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); im=[Image.open(f'{D}{i}/{form}.png').convert('RGB') for i in sys.argv[5:]]; im=[a.resize((w,round(a.height*w/a.width)),3) for a in im]; h=max(a.height for a in im); r=-(-len(im)//n)
S=Image.new('RGB',(n*(w+8)-8,r*(h+8)-8),'#777'); [S.paste(a,(i%n*(w+8),i//n*(h+8))) for i,a in enumerate(im)]; S.save(out,quality=86)
