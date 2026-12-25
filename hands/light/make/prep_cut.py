"""prep_cut.py: the cut-outs in their own true colours (cut.py whitens; here only its outline is used). Writes cut/p_*.png"""
import numpy as np,cv2,json
from PIL import Image,ImageDraw
def true_colour(photo,cutfile,at,out,f=None,flip=False,erode=1):
    """photo + the alpha of a cut (found again by matching) -> RGBA with the colours of the photo"""
    P=np.asarray(Image.open(photo).convert('RGB'));C=np.asarray(Image.open(cutfile).convert('RGBA'))
    a=C[...,3];h,w=a.shape
    g=cv2.cvtColor(P,cv2.COLOR_RGB2GRAY);cg=cv2.cvtColor(C[...,:3],cv2.COLOR_RGB2GRAY)
    r=cv2.matchTemplate(cv2.equalizeHist(g),cv2.equalizeHist(cg),cv2.TM_CCORR_NORMED,mask=(a>200).astype(np.uint8));_,s,_,(x,y)=cv2.minMaxLoc(r);print(out,s,x,y)
    o=np.dstack([P[y:y+h,x:x+w],cv2.erode(a,np.ones((2,2))) if erode else a]).astype(np.uint8)
    if f:o=f(o)
    if flip:o=o[:,::-1]
    Image.fromarray(o).save(out)
def person(o):
    c=o[...,:3].astype(np.float32)/255;h,w=c.shape[:2]
    yy,xx=np.mgrid[0:h,0:w]
    l=c.mean(2)
    logo=((yy>62)&(yy<168)&(xx>25)&(xx<112)&(l>.13)).astype(np.uint8);logo=cv2.dilate(logo,np.ones((5,5)))
    c=cv2.inpaint((c*255).astype(np.uint8),logo,5,cv2.INPAINT_TELEA).astype(np.float32)/255;l=cv2.GaussianBlur(c.mean(2),(0,0),.6)
    sat=c.max(2)-c.min(2)
    skin=(c[...,0]-c[...,2]>.12)&(c[...,0]>.25)
    # the light comes from the right behind the camera
    side=np.clip(.55+.75*(xx/w),0,1.4)
    arm=(xx>150)&(yy<300);shirt=(((yy<222)&(yy>45))|arm)&~skin; hat=(yy<52)&~skin; tr=(yy>=205)&~skin&~arm
    v=np.clip((l-.02)*7.5,0.22,1.25)[...,None]
    R=np.where(shirt[...,None],v*np.array([.78,.25,.15])*side[...,None],c)
    R=np.where(hat[...,None],np.clip(l*2.2,.15,1)[...,None]*np.array([.80,.72,.55])*side[...,None],R)
    m=cv2.GaussianBlur((tr&(yy+ (xx-60)*.12>212)).astype(np.float32),(0,0),1)[...,None]
    R=R*(1-m)+m*np.clip((l-.01)*6.5,0.2,1)[...,None]*np.array([.42,.45,.50])*side[...,None]
    o=o.copy();o[...,:3]=np.clip(R*255,0,255);return o
def boat(photo,out):
    P=Image.open(photo).convert('RGB');M=Image.new('L',(P.width*2,P.height*2),0)
    q=[(0,535),(40,528),(120,533),(178,512),(180,374),(155,370),(440,182),(612,153),(630,160),(953,348),(927,352),(928,515),(1023,537),(1023,585),(880,586),(780,583),(755,583),(575,590),(560,594),(0,606)]
    ImageDraw.Draw(M).polygon([(x*2,y*2) for x,y in q],fill=255);M=M.resize(P.size,Image.LANCZOS)
    a=np.asarray(P).astype(np.float32)/255
    a=np.clip(a**.82*1.12,0,1)
    o=np.dstack([a*255,np.asarray(M)]).astype(np.uint8)[150:608];Image.fromarray(o).save(out);print(out,o.shape)
if __name__=='__main__':
    true_colour('org/person.jpg','../cut/person.webp',0,'../cut/p_person.png',person,flip=True)
    def bird(o):
        o=o.copy();o[150:,:,3]=0;o[:, :,3]=np.where((np.arange(o.shape[0])[:,None]>143)&(np.arange(o.shape[1])[None]<300)&(np.arange(o.shape[1])[None]>150),0,o[...,3]);return o
    true_colour('org/bird.jpg','../cut/bird.webp',0,'../cut/p_bird.png',bird)
    true_colour('org/oakred.jpg','../cut/oakred.webp',0,'../cut/p_oakred.png')
    boat('org/boat.jpg','../cut/p_boat.png')
    Image.open('../cut/pine2.png').crop((0,0,268,397)).save('../cut/p_pine2.png')
