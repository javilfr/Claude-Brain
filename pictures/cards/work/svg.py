import skia,sys
src,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3])
s=skia.Stream.MakeFromFile(src); d=skia.SVGDOM.MakeFromStream(s)
cs=d.containerSize(); print(cs)
k=w/max(1,cs.width()); sf=skia.Surface(w,int(cs.height()*k)); c=sf.getCanvas(); c.clear(0xffffffff); c.scale(k,k); d.render(c)
sf.makeImageSnapshot().save(out)
