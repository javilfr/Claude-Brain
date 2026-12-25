import skia,glob,os
fs=sorted(glob.glob('assets/fonts/*.ttf')); s=skia.Surface(1500,62*len(fs)//2+80); c=s.getCanvas(); c.clear(0xff0c5b4c)
p=skia.Paint(Color=0xfff3dca0,AntiAlias=True); q=skia.Paint(Color=0xffffffff); sm=skia.Font(skia.Typeface('DejaVu Sans'),11)
for i,f in enumerate(fs):
    t=skia.Typeface.MakeFromFile(f); x=10+750*(i%2); y=45+62*(i//2)
    c.drawString(os.path.basename(f)[:-4],x,y-32,sm,q); c.drawString('By the Book',x,y,skia.Font(t,34),p); c.drawString('PAYS 3 TO 2',x+230,y,skia.Font(t,28),p); c.drawString('Sixteen against a king.',x+430,y,skia.Font(t,26),p)
s.makeImageSnapshot().save('work/fs.png')
