"""What every kind of thing here shares: points, paths, letters. skia draws flat; blender.py lights it."""
import sys, math, numpy as np, skia
LOOK='TRIALS/looks/exam-32-cards-studio-1-1798143635/user/Claude-Brain/kits/look'
sys.path.insert(0,LOOK+'/hands')
from world import font, noise
HERE='/tmp/cards/one'
def C(h,a=1.): n=int(h[1:],16); return skia.Color((n>>16)&255,(n>>8)&255,n&255,int(round(255*a)))
_F={}
def T(name,w=400,size=20,it=False,sx=1.):
    k=(name,w,it)
    if k not in _F: _F[k]=skia.Typeface.MakeFromFile(str(font(name,w,it)))
    f=skia.Font(_F[k],size); f.setScaleX(sx); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def P(col,a=1.,w=0,blur=0,dash=None,cap=False):
    p=skia.Paint(AntiAlias=True,Color=C(col,a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join)
    if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if dash: p.setPathEffect(skia.DashPathEffect.Make(dash,0))
    return p
def poly(pts,close=True): q=skia.Path(); q.addPoly([skia.Point(float(a),float(b)) for a,b in pts],close); return q
def width(s,f,track=0): return sum(f.measureText(ch)+track for ch in s)-track
def text(c,s,f,x,y,p,al='l',track=0):
    x-={'l':0,'m':width(s,f,track)/2,'r':width(s,f,track)}[al]
    for ch in s: c.drawString(ch,x,y,f,p); x+=f.measureText(ch)+track
def arctext(c,s,f,cx,cy,r,mid,p,track=0):
    """letters stand on an arc and are read from outside it; mid in degrees, 90 = straight below the centre (y down)"""
    a=math.radians(mid)+width(s,f,track)/2/r
    for ch in s:
        cw=f.measureText(ch); a-=cw/2/r
        c.save(); c.translate(cx+r*math.cos(a),cy+r*math.sin(a)); c.rotate(math.degrees(a)-90); c.drawString(ch,-cw/2,0,f,p); c.restore(); a-=(cw/2+track)/r
def surface(w,h): return skia.Surface(np.zeros((h,w,4),np.uint8),colorType=skia.kRGBA_8888_ColorType)
def canvas(w,h,bg=None):
    a=np.zeros((h,w,4),np.uint8); s=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType); c=s.getCanvas()
    if bg: c.drawColor(C(bg))
    return a,s,c
def straight(a):
    """premultiplied to straight alpha"""
    q=a.astype(np.float32); al=q[...,3:]/255; q[...,:3]=np.where(al>0,q[...,:3]/np.maximum(al,1e-4),0); return np.clip(q+.5,0,255).astype(np.uint8)
def image(a): return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType)
