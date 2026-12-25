import sys; sys.path.insert(0,'WORK/wt-studio/kits/look/hands')
import lino,re
src=lino.__doc__.split('Masters:')[0]; code='\n'.join(l[4:] for l in src.split('\n')[2:] if l.startswith('    '))
code=code.replace("'heron.png', 60","'WORK/spike/print/cut/goos.png', 60").replace("s.save('heron.png')","s.save('WORK/spike/print/lino/art/ex.png')")
exec(code)
im=Sheet(100,100,2,inks=LAKE).piece(lambda t:t.stone('banded',50,80,80,shadow=False),100,100); print(im.size,im.mode,im.getpixel((2,2)),im.getpixel((100,110)))
