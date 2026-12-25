"""Everything that lives, each by itself, for LOOK/scene.py. make(folder, px, forms): seven prints of a form, and what differs between two of them is the piece."""
import gc
from first import *
SAYS=dict(name=("Nora's search, written large into the sand",2),first=('the large tree of today, raked into the sand; the sea is already at it',1),second=('the second tree of today',1),third=('the third tree of today',1),
 water=('a sprig of sea lavender: water, coast or wetlands',3),home=('a front-door key with a small wooden house: a day at home each week',3),money=('her folding rule, open at 52: it pays what she needs',3),ticket=('a train ticket from Bremen: a city with a train',3),
 sheet=('the clipboard with what to do today, its box still open and ringed in red',5),all=('her planting plan, half unrolled: the way to all 34',5),nora=('Nora kneels in the sand and draws with a birch twig',4),gull=('a black-headed gull flies over the sand',7),sanderlings=('three sanderlings run along the foam',4))
FIRST=dict(water=None,sheet='form',home='yes',money='yes',ticket='yes',gull='fly',sanderlings='run',nora='rest')
def places(D):
    """-> where each piece may lie, as boxes in points; what is in none of them is Nora's or the first tree's"""
    k=1 if D['w']<500 else 1.62; S,R,(gx,gy,gz)=D['sheet'],D['roll'],D['gull']; B={}
    l,t,r,b=S[0]-S[2]/2,S[1]-S[3]/2,S[0]+S[2]/2,S[1]+S[3]/2
    B['sheet']=[(l-19*k,t-1.5*k,r+13*k,b+5*k if k==1 else b+16*k),(S[0]-24*k,t-13*k,S[0]+24*k,t)]
    B['all']=[(R[0]-R[2]/2-27*k,R[1]-R[3]/2-3*k,R[0]+R[2]/2+9*k,R[1]+R[3]/2+(9 if k==1 else 28))]
    B['gull']=[(gx-gz*.62-42*k,gy-gz*.62,gx+gz*.62,gy+gz*.62+22*k)]
    xs,ys=[q[0] for q in D['run']],[q[1] for q in D['run']]; B['sanderlings']=[(min(xs)-50*k,min(ys)-26*k,max(xs)+30*k,max(ys)+30*k)]
    x,y,z=D['name']; B['name']=[(0,y-z*1.0,D['w'],y+z*.30)] if k==1 else [(0,y-z*1.0,D['second'][0]-D['second'][2]-14,y+z*.30)]
    for n in ('second','third'): x,y,r=D[n]; B[n]=[(x-r-7*k,y-r-7*k,x+r+7*k,y+r+7*k)]
    row=D['row']; e=[row[0][0]-36*row[0][2]]+[(row[i][0]+row[i+1][0])/2-(3 if i<2 else 5)*k for i in range(3)]+[row[3][0]+33*row[3][2]]
    for i,n in enumerate(FIND): B[n]=[(e[i],row[i][1]-32*row[i][2],e[i+1],row[i][1]+34*row[i][2])]
    return B
def make(folder,px=1,forms=('phone','desk','phone-night','desk-night')):
    os.makedirs(os.path.join(folder,'ground'),exist_ok=True); os.makedirs(os.path.join(folder,'pieces'),exist_ok=True)
    png=lambda p,a: (os.makedirs(os.path.dirname(p),exist_ok=True),cv2.imwrite(p,a[...,[2,1,0]+([3] if a.shape[2]==4 else [])],[cv2.IMWRITE_PNG_COMPRESSION,4]))
    write_json(folder)
    for form in forms:
        t=time.time(); f,night=form.split('-')[0],form.endswith('night'); D=PHONE if f=='phone' else DESK; B=places(D); P=lambda show,mv=(0,0,0),w=False: np.uint8(picture(f,night,px,show,w,mv)*255+.5)
        png(os.path.join(folder,form+'.png'),P(ALL,w=True)); G=P({}); png(os.path.join(folder,'ground',form+'.png'),G)
        h,w=G.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32)/px
        def where(n): m=np.zeros((h,w),bool); [np.logical_or(m,(X>=a)&(X<c)&(Y>=b_)&(Y<d),out=m) for a,b_,c,d in B[n]]; return m
        rest=np.ones((h,w),bool)
        for n in B: rest&=~where(n)
        def cut(name,a,ref,m,least=18):
            d=np.abs(a.astype(np.int16)-ref).max(2)>5; r=max(1,int(round(1.3*px))); d=cv2.dilate(np.uint8(d&m),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
            d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((2*r+1,2*r+1),np.uint8)); n_,lab,st,_=cv2.connectedComponentsWithStats(d,connectivity=8); d=np.isin(lab,[i for i in range(1,n_) if st[i,4]>least*px*px]) if n_>1 else d>0
            al=np.maximum(np.float32(d)*0,cv2.GaussianBlur(np.float32(d),(0,0),.5*px)); al=np.clip(al*1.6-.3,0,1)*np.float32(m); png(os.path.join(folder,'pieces',form,name+'.png'),np.dstack([a,np.uint8(al*255+.5)])); 
        S5=P({n:ALL[n] for n in ('name','first','second','third')}); not_first=~(where('name')|where('second')|where('third'))
        for n in ('name','second','third'): cut(n+'.there',S5,G,where(n))
        cut('first.there',S5,G,not_first)
        for i,st in enumerate(('form','sketch','letter')):
            A=P(dict(ALL,water='yes',sheet=st),(i,i,i)); tail='' if i==0 else f'.{i+1}'
            cut('sheet.'+st,A,G,where('sheet')); cut('nora.rest'+tail,A,S5,rest,500); cut('gull.fly'+tail,A,S5,where('gull')&~where('all'),300); cut('sanderlings.run'+tail,A,S5,where('sanderlings'))
            if i==0:
                cut('all.there',A,S5,where('all'))
                for n in FIND: cut(n+'.yes',A,S5,where(n)&~where('sheet'))
        cut('sheet.talk',P(dict(sheet='talk')),G,where('sheet')); Beach.KEPT.clear(); gc.collect(); print(form,round(time.time()-t),'s',flush=True)
def write_json(folder):
    J={'keep':{'phone':PHONE['keep'],'desk':DESK['keep']}}
    for n,(a,o) in SAYS.items(): J[n]={'says':a,'over':o,'first':FIRST.get(n,'there')}
    J['words']={}
    for n in PHONE['words']:
        wt,al=STYLE[n]; dark=n in DARKWORDS; x,y,w,z=DESK['words'][n]
        J['words'][n]={'phone':list(PHONE['words'][n]),'desk':[x,y,w,z],'font':'Josefin Sans','weight':wt,'size':PHONE['words'][n][3],'colour':INK,'night':'#14133a' if dark else NIGHTINK,'align':'center' if al=='middle' else 'left','lead':1.12 if n=='task' else 1.25}
    json.dump(J,open(os.path.join(folder,'pieces','pieces.json'),'w'),ensure_ascii=False,indent=1)
