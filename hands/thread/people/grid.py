import sys;sys.path.insert(0,'.')
from people import *
im=np.full((1500,1900,3),(238,232,220),np.uint8)
for j,p in enumerate(('stand','walk','rail','walk_away')):
    for i,k in enumerate(KINDS): preview(figure(p,90+i*205,150+j*165+330,430,hair=k,things=False,build='woman' if i%2 else 'man',clothes={'jumper':'#7d95a8','jeans':'#46597a'}),im[:150+(j+1)*165+0] if 0 else im,1,1.2) if 0 else None
    for i,k in enumerate(KINDS):
        t=np.full((480,200,3),(238,232,220),np.uint8);preview(figure(p,90,470,430,hair=k,things=False,build='woman' if i%2 else 'man',clothes={'jumper':'#7d95a8','jeans':'#46597a'}),t,1,1.2);im[j*170:j*170+165,i*205:i*205+200]=t[20:185]
C=[{'coat':'#8a4b3a','trousers':'#333','length':.6},{'dress':'#5d7a5a','length':.7},{'blouse':'#e6dcc8','skirt':'#a5533c','length':.85},{'shirt':'#c9d3cf','waistcoat':'#5a4030','trousers':'#46465a','tie':1},{'tshirt':'#d8b45a','shorts':'#4f6b62','cap':'#a8492f'},{'cardigan':'#a0566a','leggings':'#333844','bag':'#6b4a35','scarf':'#d9b45f'},{'jacket':'#40506b','jeans':'#5a6a85','rucksack':'#b5482f','beanie':'#d9a03c'},{'jumper':'#35606b','skirt':'#38405a','tights':'#a5433f','boots':'#3b2a25','glasses':True},{'shirt':'#a9bccb','trousers':'#6a5a45','apron':'#e0d3b8','beard':True,'hat':'#6b5a48'}]
C=[{k:('#333333' if v=='#333' else v) for k,v in c.items()} for c in C]
for j,p in enumerate(('stand','walk','walk_away')):
    for i,c in enumerate(C): preview(moved(figure(p,0,0,245,clothes=c,hair=KINDS[(i*2+j)%9],things=False,build=('woman','heavy','woman','man','slim')[(i+j)%5],age=(35,8,72)[(i//2+j)%3]),95+i*205,690+j*272+250),im,1,1)
cv2.imwrite('grid.png',im[...,::-1])
