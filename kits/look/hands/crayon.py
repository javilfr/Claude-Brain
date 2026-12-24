"""crayon.py: crayon lithograph. Six inks from six stones, each with its own tooth, printed one over the other on cream paper.

WHAT IT IS  The colour lithograph of posters and picture books: Henri Riviere's landscapes, Steinlen's streets, the Mourlot workshop, the books of Pere Castor. Everything is pressure on six stones; pull() alone makes grain of it. So letters, people, rock and photograph all come from one hand.
MADE FOR  landscape, weather, water, stone, woods, streets, houses, animals, still life, maps, night with lit windows. Large calm masses with rich small things in them.
IT SPOILS  faces larger than a thumb, glass and chrome, thin technical drawing, text under 9 points, flat plain areas meant to look clean (take lino.py).

    from crayon import *
    from people import figure
    s = Sheet(390, 844, px=2, seed=3)
    s.sky(0, 430)
    s.cloud([(230, 250, 18), (270, 236, 28), (320, 240, 22)], flat=268)
    s.hills((46.4215, 9.7455, 184, 230), 0, 390, 430, sun=(116, 13), snow=2380, trees=2130)
    s.house(230, 426, 90); s.tree('larch', 345, 430, 100)
    s.mirror(430, 700)
    s.ground(box(0, 690, 390, 154)); s.stones(box(0, 696, 390, 160), (3, 11))
    s.person(figure('stand', 90, 760, 170, clothes={'coat': '#c98a34'}))
    s.words('Lake', 'Federo', 90, 30, 120, '#202237')
    s.save('lake.png')

All in points, y down, angles in degrees (0 right, 90 down). A shape is a list of points, a list of such lists, or (mask, x, y). Colours are '#hex' or arrays. Draw from far to near: what comes later covers.

SHEET  Sheet(w, h, px, seed, night, inks, paper, light=(-1,-1)). inks: 'autumn', 'south', 'garden', 'desk', 'rose', 'night' or six hexes in this order: yellow, red, light blue, dark blue, warm grey, darkest. light: where it comes from.
  save(path)   pull() the print as an array   piece(draw, w, h) RGBA, a thing with its shadow on clear ground; draw(t) draws on t
  onto(quad, draw, w, h) a flat drawing on any four corners: pavement, sign, wall
MARKS
  area(shape, colour, along, mark, length, rough, round, soft, edge, over, glow, strength)   colour may be an array or f(x, y); along: way of the strokes; round: points of modelling at the rim; soft: blurred rim; edge: width of a drawn outline; over: only adds ink; glow: keeps its colour at night
  line(points, width, colour, end, mid, smooth, over, closed)   strokes([(points, width, colour, end width), ...]) thousands at once; width None = filled
  shadow(shape, size, strength)   edge(points, width)   calm(shape) steady hand for dials and scales   lamp(x, y, r, colour, strength, squash) a pool of light
  words(text, font or (font, weight), size, x, y, colour, align, weight, track, width, turn)   width: set to exactly this width
  tone(colour, k) lighter to 1, darker to -1   box(x, y, w, h)   oval(x, y, rx, ry)   curve(points, n)
PHOTOGRAPH  after(photo, x, y, w, tones, detail, line, contrast, colour, flip, turn, shadow) redraws a cut-out in few tones with strokes along its form. detail .5 broad .. 1 fine.  bird(photo, x, y, w, water) x, y = middle of foot or waterline
LAND
  sky(y0, y1, top, low, along, stars, clear)   moon(x, y, r, phase)   cloud([(x, y, r), ...], flat=foot, low, depth)
  hills((lat, lon, az0, az1), x0, x1, y, lift, sun=(azimuth, height), snow, trees, meadow, wood, share, near) true mountains; near hides ridges closer than so many metres
  tree(kind, x, y, h, haze) larch spruce pine cypress birch oak olive umbrella palm bare   woods(shape, kinds, n, size, haze)
  bough(points, kind, w, twigs, length, droop, cones) larch, needles, leaf   leaf(x, y, length, width, angle)   grass(shape, colour, size)   reeds(x, y, n, h, spread)
  ground(shape, colour)   stones(shape, size, dens, keep)   stone(kind, x, y, rx, ry, turn, seed, angular) Sheet.ROCKS
WATER  mirror(y, y1) turns over what stands above y   shallows(draw, y0, edge) clear water over draw's ground, edge a number or f(x)   water(shape, colour, wind)   rings(x, y, r)   reflect(draw, x, y, w, h, foot)
BUILT  lit: share of windows with light at night, 0..1.   house(x, y, w, floors, lit)   front(quad, floors, cols, colour, kind, shutters, door, shade, lit)   wall(shape, kind, colour, size, joint) plaster brick slabs tiles planks cobbles   window(x, y, w, h, shutters, balcony, lit)
PEOPLE  person(figure(...)) from people.py; 100 to 330 points high; what they throw: shadow(people.shadow(parts), 2, .6, toward=(0, 0)) before them

MEASURES  Outline .5 to 1 point, a drawn line 1 to 3, title 58 and more, small line 14 and more. Three tones to a thing. 390 x 844 at px=2: 9 to 17 s; px=1: 3 to 7 s for the masses. First run some seconds more. Needs a C compiler.

LOOKS WRONG, AND WHY
  Coloured confetti: three or more inks in half tone at one place. Choose colours near an ink, or a lighter or darker one.
  Mud: neighbours of one lightness. Set light against dark first, look at px=1, then add things.
  Greasy: round on everything. Only fruit, stones, knobs; never cloth, paper, walls.
  Woods like noise: trees evenly mixed. Mass the kinds.
  A strip between land and mirror: hills and mirror need the same y.
  Black photograph: raise contrast and colour of the cut-out before after().
  Night glitters: light things small and many. A few lit windows, one moon; people in clear colours.
  Each px has its own tooth. Never scale a print up; print it again.
"""
import os, sys, math, time, ctypes, hashlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import need
import numpy as np, cv2
from world import rgb, mix, lighter, curve, ribbon, spaced, noise, even, panorama, sun, font, cutout, outline, inside, to_lab, from_lab, CACHE
cv2.setNumThreads(1)

PAPER = '#f8f2e2'
INKS = dict(          # yellow, red, light blue, dark blue, warm grey, the darkest; each palette must hold a light, a warm, a cool and a very dark one
    autumn=['#f6be45', '#db623e', '#93cbdf', '#2b5c8f', '#b3a6a7', '#202237'],
    south=['#f7cd46', '#e2683f', '#8dd0e6', '#2a62b0', '#d0b3a2', '#2b2742'],
    garden=['#f3cf4a', '#e2654c', '#a5d2a2', '#2b7a5c', '#c8b39a', '#1d2b30'],
    desk=['#ecc566', '#cc4a36', '#a3c9c4', '#2f6283', '#b9a78e', '#1f2129'],
    rose=['#f5c86e', '#d94c6c', '#abcbe4', '#4c5cab', '#cfaea8', '#2b2039'],
    night=['#f9c74f', '#dc6f3f', '#8db4d6', '#274b8a', '#8c86a6', '#0f1530'])

# ---------------------------------------------------------------- the quick part, in C
_C = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define SUB 4
static int cmp(const void*a,const void*b){float d=((const float*)a)[0]-((const float*)b)[0];return (d>0)-(d<0);}
/* coverage of one outline (what lies inside at least once) on a window */
void cover(const float*p,int n,int x0,int y0,int w,int h,float*m){
  float*cr=malloc(sizeof(float)*2*(n+2));
  for(int y=0;y<h;y++){float*r=m+(long)y*w;
    for(int s=0;s<SUB;s++){float fy=y0+y+(s+.5f)/SUB;int k=0;
      for(int i=0;i<n;i++){const float*a=p+2*i,*b=p+2*((i+1)%n);
        if((a[1]<=fy)!=(b[1]<=fy)){cr[2*k]=a[0]+(fy-a[1])/(b[1]-a[1])*(b[0]-a[0])-x0;cr[2*k+1]=a[1]<b[1]?1:-1;k++;}}
      if(k<2)continue;
      if(k==2){if(cr[0]>cr[2]){float t=cr[0];cr[0]=cr[2];cr[2]=t;}cr[1]=1;cr[3]=-1;}else qsort(cr,k,2*sizeof(float),cmp);
      float wn=0;
      for(int i=0;i+1<k;i++){wn+=cr[2*i+1];if(wn==0)continue;float a=cr[2*i],b=cr[2*i+2];
        if(a<0)a=0;if(b>w)b=w;if(b<=a)continue;int ia=(int)a,ib=(int)b;
        if(ia==ib){r[ia]+=(b-a)/SUB;continue;}
        r[ia]+=(ia+1-a)/SUB;for(int x=ia+1;x<ib;x++)r[x]+=1.f/SUB;if(ib<w)r[ib]+=(b-ib)/SUB;}}
    for(int x=0;x<w;x++)if(r[x]>1)r[x]=1;}
  free(cr);}
static void put(float*C,float*A,int W,int H,const float*p,int n,const float*t,int over,float*buf,long cap){
  float ax=1e9,ay=1e9,bx=-1e9,by=-1e9;for(int i=0;i<n;i++){float x=p[2*i],y=p[2*i+1];if(x<ax)ax=x;if(x>bx)bx=x;if(y<ay)ay=y;if(y>by)by=y;}
  if(!(bx>0&&by>0&&ax<W&&ay<H))return;int x0=ax<0?0:(int)ax,y0=ay<0?0:(int)ay,x1=bx>=W?W:(int)bx+1,y1=by>=H?H:(int)by+1,w=x1-x0,h=y1-y0;if(w<1||h<1)return;
  float*m=(long)w*h>cap?malloc(sizeof(float)*w*h):buf;memset(m,0,sizeof(float)*w*h);cover(p,n,x0,y0,w,h,m);
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){float a=m[(long)y*w+x];if(a<=0)continue;long q=(long)(y0+y)*W+x0+x;float*c=C+q*6;
    if(over)for(int i=0;i<6;i++){float v=a*t[i];if(v>c[i])c[i]=v;}else{for(int i=0;i<6;i++)c[i]+=a*(t[i]-c[i]);A[q]+=a*(1-A[q]);}}
  if(m!=buf)free(m);}
/* many strokes: lines of points with a width at start, middle, end; width<0 = the points are an outline to fill */
void strokes(float*C,float*A,int W,int H,const float*p,const int*off,int n,const float*wd,const float*col,const unsigned char*over){
  long cap=65536;float*buf=malloc(sizeof(float)*cap);int mx=0;for(int i=0;i<n;i++)if(off[i+1]-off[i]>mx)mx=off[i+1]-off[i];float*o=malloc(sizeof(float)*4*(mx+2)),*s=malloc(sizeof(float)*(mx+2));
  for(int i=0;i<n;i++){const float*q=p+2*off[i];int k=off[i+1]-off[i];const float*w=wd+3*i;if(k<2)continue;
    if(w[0]<0){put(C,A,W,H,q,k,col+6*i,over[i],buf,cap);continue;}
    s[0]=0;for(int j=1;j<k;j++)s[j]=s[j-1]+hypotf(q[2*j]-q[2*j-2],q[2*j+1]-q[2*j-1]);float L=s[k-1]>1e-6f?s[k-1]:1e-6f;
    for(int j=0;j<k;j++){int a=j?j-1:0,b=j<k-1?j+1:k-1;float dx=q[2*b]-q[2*a],dy=q[2*b+1]-q[2*a+1],l=hypotf(dx,dy);if(l<1e-6f)l=1e-6f;
      float t=s[j]/L,ww=t<.5f?w[0]+(w[1]-w[0])*2*t:w[1]+(w[2]-w[1])*(2*t-1);ww*=.5f/l;
      o[2*j]=q[2*j]-dy*ww;o[2*j+1]=q[2*j+1]+dx*ww;o[2*(2*k-1-j)]=q[2*j]+dy*ww;o[2*(2*k-1-j)+1]=q[2*j+1]-dx*ww;}
    put(C,A,W,H,o,2*k,col+6*i,over[i],buf,cap);}
  free(buf);free(o);free(s);}
static float at(const float*a,int w,int h,float x,float y){if(x<0)x=0;if(y<0)y=0;if(x>w-1.001f)x=w-1.001f;if(y>h-1.001f)y=h-1.001f;int i=(int)x,j=(int)y;float u=x-i,v=y-j;const float*q=a+(long)j*w+i;return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[w]*(1-u)+q[w+1]*u)*v;}
/* a picture smeared along a field of directions; where m is 0 nothing is done; the smear ends at the rim of m */
void smear(const float*a,const float*vx,const float*vy,const float*m,int w,int h,int L,float*out){
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){long q=(long)y*w+x;out[q]=a[q];if(m[q]<=0)continue;float s=a[q],c=1;
    for(int d=-1;d<2;d+=2){float X=x,Y=y,lx=d*vx[q],ly=d*vy[q];
      for(int k=1;k<=L;k++){X+=lx;Y+=ly;if(X<0||Y<0||X>w-1||Y>h-1)break;long r=(long)(Y+.5f)*w+(int)(X+.5f);if(m[r]<=0)break;float g=1-.7f*k/L;s+=g*at(a,w,h,X,Y);c+=g;
        float nx=vx[r],ny=vy[r];if(nx*lx+ny*ly<0){nx=-nx;ny=-ny;}lx=nx;ly=ny;}}
    out[q]=s/c;}}
/* colours to the pressure of six inks through a table of N*N*N */
void inks(const float*rgb,long n,const float*T,int N,float*out){
  for(long i=0;i<n;i++){float f[3];int k[3];for(int c=0;c<3;c++){float v=rgb[3*i+c];v=v<0?0:v>1?1:v;v*=N-1;k[c]=(int)v;if(k[c]>N-2)k[c]=N-2;f[c]=v-k[c];}
    for(int j=0;j<6;j++)out[6*i+j]=0;
    for(int b=0;b<8;b++){float g=(b&1?f[0]:1-f[0])*(b&2?f[1]:1-f[1])*(b&4?f[2]:1-f[2]);if(g==0)continue;
      const float*t=T+6*(((long)(k[0]+(b&1))*N+k[1]+((b>>1)&1))*N+k[2]+(b>>2));for(int j=0;j<6;j++)out[6*i+j]+=g*t[j];}}}
'''


def _lib():
    p = os.path.join(CACHE, 'crayon-' + hashlib.md5(_C.encode()).hexdigest()[:10] + '.so')
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        src = f'{p}.{os.getpid()}.c'
        open(src, 'w').write(_C)
        for cc in ('cc', 'gcc', 'clang'):
            try:
                subprocess.run([cc, '-O3', '-ffast-math', '-shared', '-fPIC', src, '-o', src + '.so', '-lm'], check=True, capture_output=True)
                break
            except FileNotFoundError:
                continue
        else:
            raise SystemExit('crayon.py needs a C compiler (gcc or clang)')
        os.replace(src + '.so', p)
        os.remove(src)
    return ctypes.CDLL(p)


_L = _lib()
_P = lambda a: a.ctypes.data_as(ctypes.c_void_p)


def _f(a):
    return np.ascontiguousarray(a, np.float32)


_tables = {}


def _table(inks, paper, N=33):
    """For every colour the pressures of six inks that print it, with as few inks as will do."""
    key = (tuple(inks), paper)
    if key in _tables:
        return _tables[key]
    path = os.path.join(CACHE, 'inks-' + hashlib.md5(repr((key, N, 6)).encode()).hexdigest()[:12] + '.npy')
    if os.path.exists(path):
        _tables[key] = _f(np.load(path))
        return _tables[key]
    g = np.linspace(0, 1, N, dtype=np.float32)
    T = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    film = 1 - np.stack([rgb(i) for i in inks])
    P = np.ones_like(T) * rgb(paper)
    c = np.zeros((len(T), 6), np.float32)
    W = np.float32([1, 1.25, .75])
    dark = film.mean(1)
    lum = T @ np.float32([.3, .6, .1])
    cost = np.repeat((.0022 + .006 * dark ** 2)[None], len(T), 0)
    cost[:, 5] *= np.clip((lum - .16) / .3, .06, 1)          # what is nearly black is one ink, not a mixture
    c[:, 5] = np.clip((.42 - lum) / .3, 0, 1)
    P = P * (1 - c[:, 5:] * film[5])
    for sweep in range(160):
        for i in (3, 2, 4, 0, 1, 5):
            t = 1 - c[:, i:i + 1] * film[i]
            Q = P / np.maximum(t, 1e-3)
            G = Q * film[i]
            n = np.clip((((Q - T) * G * W).sum(1) - cost[:, i]) / np.maximum((G * G * W).sum(1), 1e-5), 0, 1)
            c[:, i] += .8 * (n - c[:, i])
            P = Q * (1 - c[:, i:i + 1] * film[i])
    _tables[key] = _f(c)
    np.save(f'{path}.{os.getpid()}.npy', c)
    os.replace(f'{path}.{os.getpid()}.npy', path)
    return _tables[key]


# ---------------------------------------------------------------- small helpers for whoever draws
def several(shape):
    return shape if isinstance(shape, list) and np.ndim(shape[0]) == 2 else [shape]


def box(x, y, w, h):
    return np.float32([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])


def oval(x, y, rx, ry=None, n=48, turn=0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    u, v = rx * np.cos(a), (rx if ry is None else ry) * np.sin(a)
    return np.stack([x + u * c - v * s, y + u * s + v * c], 1).astype(np.float32)


def tone(c, k):
    """The same colour in the light (k up to 1) or in the shade (k down to -1): shade turns a little to blue, light to yellow."""
    q = to_lab(rgb(c)).copy()
    q[..., 0] = q[..., 0] + (1 - q[..., 0]) * .62 * k if k > 0 else q[..., 0] * (1 + .52 * k)
    q[..., 1:] *= 1 - (.45 if k > 0 else .15) * abs(k)
    y = np.clip(q[..., 2] / .11, 0, 1)                             # yellow in the shade goes to orange, not to green
    q[..., 1] -= (k < 0) * .045 * k * y * (q[..., 1] > -.05)
    q[..., 2] += .012 * k if k > 0 else .035 * k * (1 - y)
    return from_lab(q)


FLESH = {'face', 'hand', 'neck', 'ear', 'arm', 'finger', 'thumb', 'leg'}
TREADS = ([-1, -.90, -.82, -.66, -.60, -.44, -.38, -.20, -.13, .12, .19, .40, .48, .72, .80, 1], [-1, -1, -.80, -.76, -.56, -.52, -.34, -.27, 0, .05, .26, .30, .52, .56, .82, .86])   # light on a body -> flat steps


def tones(c, k):
    """tone() for a whole picture c with a k for every place"""
    q, k = to_lab(np.asarray(c, np.float32)).copy(), np.asarray(k, np.float32)
    up, dn = np.maximum(k, 0), np.minimum(k, 0)
    q[..., 0] = q[..., 0] + (1 - q[..., 0]) * .62 * up + q[..., 0] * .52 * dn
    q[..., 1:] *= (1 - .45 * up + .15 * dn)[..., None]
    y = np.clip(q[..., 2] / .11, 0, 1)
    q[..., 1] -= .045 * dn * y * (q[..., 1] > -.05)
    q[..., 2] += .012 * up + .035 * dn * (1 - y)
    return from_lab(q)


class Sheet:
    def __init__(s, w, h, px=3, seed=1, night=False, inks=None, paper=PAPER, light=(-1, -1)):
        s.t0 = time.time()
        s.w, s.h, s.px, s.seed, s.night, s.paper = w, h, px, seed, night, paper
        s.inks = INKS[inks] if isinstance(inks, str) else inks or INKS['night' if night else 'autumn']
        s.light = np.float32(light) / np.linalg.norm(light)
        s.W, s.H = int(round(w * px)), int(round(h * px))
        s.C = np.zeros((s.H, s.W, 6), np.float32)
        s.A = np.zeros((s.H, s.W), np.float32)
        s.still, s.r, s.n, s._c = [], np.random.default_rng(seed), 0, {}
        s.T = _table(s.inks, paper)
        s.air = rgb('#a9cbd6')

    # ------------------------------------------------ inks
    def dusk(s, c):
        """A colour of the day as it is after dark."""
        q = to_lab(c).copy()
        q[..., 0] = .215 + .53 * q[..., 0] ** 1.65
        q[..., 1] = q[..., 1] * .72 - .004
        q[..., 2] = q[..., 2] * .66 - .030
        return from_lab(q)

    def ink(s, c, glow=False):
        """A colour (or a picture of colours) -> the pressure of the six inks. Six numbers pass as they are."""
        a = np.asarray(c, np.float32) if not isinstance(c, str) else None
        if a is not None and a.shape[-1] == 6:
            return a
        a = rgb(c)
        if a.ndim == 1:
            k = (a.tobytes(), glow)
            if k in s._c:
                return s._c[k]
        q = _f(s.dusk(a) if s.night and not glow else a).reshape(-1, 3)
        out = np.empty((len(q), 6), np.float32)
        _L.inks(_P(q), ctypes.c_long(len(q)), _P(s.T), 33, _P(out))
        out = out.reshape(a.shape[:-1] + (6,))
        if a.ndim == 1:
            s._c[k] = out
        return out

    def seen(s, C=None):
        """The mean colour the pressures print."""
        C = s.C if C is None else C
        out = np.ones(C.shape[:-1] + (3,), np.float32) * rgb(s.paper)
        for i, k in enumerate(s.inks):
            out *= 1 - np.clip(C[..., i:i + 1], 0, 1) * (1 - rgb(k))
        return out

    def rng(s, seed=None):
        s.n += 1
        return np.random.default_rng((s.seed * 1009 + s.n) if seed is None else seed)

    # ------------------------------------------------ shapes
    def mask(s, shape, soft=0):
        """shape -> (x0, y0, mask) in pixels of the sheet. shape: an outline, a list of them, (mask, x, y) or (mask, x, y, width)"""
        px = s.px
        if isinstance(shape, tuple) and len(shape) >= 3 and np.ndim(shape[0]) == 2:
            m = np.asarray(shape[0], np.float32)
            if len(shape) == 4:
                k = shape[3] * px / m.shape[1]
                m = cv2.resize(m, (max(1, int(round(m.shape[1] * k))), max(1, int(round(m.shape[0] * k)))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
            x0, y0 = int(round(shape[1] * px)), int(round(shape[2] * px))
            ax, ay = max(0, -x0), max(0, -y0)
            m = m[ay:min(m.shape[0], s.H - y0), ax:min(m.shape[1], s.W - x0)] if y0 < s.H and x0 < s.W else m[:0]
            x0, y0 = x0 + ax, y0 + ay
        else:
            ps = [_f(p) * px for p in several(shape)]
            a = np.concatenate(ps)
            g = 2 + int(soft * px * 3)
            x0, y0 = np.maximum(0, np.floor(a.min(0)).astype(int) - g)
            x1, y1 = np.minimum([s.W, s.H], np.ceil(a.max(0)).astype(int) + g)
            if x1 <= x0 or y1 <= y0:
                return None
            m = np.zeros((y1 - y0, x1 - x0), np.float32)
            for p in ps:
                q = np.zeros_like(m)
                _L.cover(_P(_f(p)), len(p), int(x0), int(y0), q.shape[1], q.shape[0], _P(q))
                np.maximum(m, q, out=m)
        if m.size == 0:
            return None
        if soft:
            m = cv2.GaussianBlur(m, (0, 0), soft * px)
        return int(x0), int(y0), m

    def lay(s, m, T, over=False):
        """pressures T (six numbers or a picture of them) on the stones where m = (x0, y0, mask) says. over: ink added, nothing wiped"""
        x0, y0, a = m
        h, w = a.shape
        R, a = s.C[y0:y0 + h, x0:x0 + w], a[..., None]
        if over:
            np.maximum(R, a * T, out=R)
        else:
            R += a * (T - R)
            B = s.A[y0:y0 + h, x0:x0 + w]
            B += a[..., 0] * (1 - B)

    def flow(s, along, x0, y0, h, w, k=1):
        """directions on a window of the sheet, k pixels to a step: degrees (0 to the right, 90 down), a function of x, y in points, or a picture of degrees"""
        if callable(along):
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32) * k
            along = along((X + x0) / s.px, (Y + y0) / s.px)
        a = np.asarray(along, np.float32)
        if a.ndim == 2 and a.shape != (h, w):
            c, d = (cv2.resize(f(np.radians(a)), (w, h)) for f in (np.cos, np.sin))
            n = np.hypot(c, d) + 1e-6
            return _f(c / n), _f(d / n)
        a = np.radians(np.broadcast_to(a, (h, w)))
        return _f(np.cos(a)), _f(np.sin(a))

    def grain(s, m, along, mark=.8, length=16, seed=None):
        """crayon strokes along a direction, about -1..1, on the window of m"""
        x0, y0, a = m
        k = max(1, int(mark * s.px / 1.5))
        h, w = -(-a.shape[0] // k), -(-a.shape[1] // k)
        b = a if k == 1 else cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        vx, vy = s.flow(along, x0, y0, h, w, k)
        g = s.rng(seed).normal(size=(h + 4, w + 4)).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), max(.5, mark * s.px / k * .55))[2:-2, 2:-2]
        out = np.empty((h, w), np.float32)
        _L.smear(_P(_f(g)), _P(vx), _P(vy), _P(_f(b)), w, h, max(2, int(length * s.px / k / 2)), _P(out))
        v = out[b > 0]
        out *= .5 / (v.std() + 1e-6) if v.size > 9 else 1
        return out if k == 1 else cv2.resize(out, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)

    # ------------------------------------------------ the two calls that carry a picture
    def area(s, shape, colour, along=None, mark=.9, length=16, rough=.13, round=0, soft=0, edge=0, edge_colour=None, over=False, glow=False, strength=1, seed=None):
        m = s.mask(shape, soft)
        if m is None:
            return
        x0, y0, a = m
        h, w = a.shape
        if callable(colour):
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
            colour = colour((X + x0 + .5) / s.px, (Y + y0 + .5) / s.px)
        c = colour if isinstance(colour, str) else np.asarray(colour)
        if not isinstance(c, str) and c.ndim == 3 and c.shape[:2] != (h, w):
            c = cv2.resize(np.asarray(c, np.float32) if c.dtype != np.uint8 else c.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_LINEAR)
        if round:                                  # swelling: lit where it turns to the light, dark where it turns away
            d = cv2.distanceTransform((np.pad(a, 1) > .5).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1] / (round * s.px)
            z = np.sqrt(np.clip(1 - (1 - np.minimum(d, 1)) ** 2, 0, 1)) * round * s.px
            z = cv2.GaussianBlur(z, (0, 0), max(.8, round * s.px * .22))
            gy, gx = np.gradient(z)
            v = (gx * s.light[0] + gy * s.light[1]) / np.sqrt(gx * gx + gy * gy + 1) * -1.0
            v = v + .10 * noise(h, w, max(3, round * s.px * .7), int(s.rng(seed).integers(1 << 30)), 2)
            b = rgb(c) if isinstance(c, str) or c.ndim == 1 else c
            q = to_lab(b)
            f = lambda t, p, q_: np.clip((t - p) / (q_ - p), 0, 1)[..., None]
            hi, lo, dk = (to_lab(tone(b, k)) for k in (.55, -.42, -.85))
            q = q + (hi - q) * f(v, .30, .62) + (lo - q) * f(v, -.12, -.34) + (dk - lo) * f(v, -.52, -.80)
            c = from_lab(q)
        T = s.ink(c, glow)
        if rough:
            g = s.grain(m, 35 if along is None else along, mark, length, seed)[..., None]
            g = g + .35 * noise(h, w, 14 * s.px, int(s.rng(seed).integers(1 << 30)), 2)[..., None]
            T = np.where(T > .03, np.clip(T + rough * g * np.clip(3 * T, 0, 1) * (1.15 - .75 * np.clip(T, 0, 1)), 0, 1), T)
        s.lay((x0, y0, a * strength if strength != 1 else a), _f(T), over)
        if edge and not isinstance(shape, tuple):
            for p in several(shape):
                s.edge(p, edge, edge_colour, seed)

    def edge(s, p, width=.8, colour=None, seed=None):
        """the point goes round a form: heavier on the side away from the light, lifted here and there towards it"""
        r = s.rng(seed)
        q = spaced(np.concatenate([_f(p), _f(p)[:1]]), 2.2)
        if len(q) < 4:
            return
        ctr = q.mean(0)
        n = np.gradient(q, axis=0)
        n = np.stack([n[:, 1], -n[:, 0]], 1)
        area = np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1])
        n *= (1 if area > 0 else -1) / np.maximum(1e-4, np.linalg.norm(n, axis=1))[:, None]
        d = -(n @ s.light)
        L, i = [], 0
        while i < len(q) - 1:
            k = int(r.integers(4, 9))
            j = min(len(q) - 1, i + k)
            v = float(d[i:j + 1].mean())
            if v > -.45 or r.random() < .45:
                wd = width * (.55 + .85 * max(0, v + .3))
                L.append((q[i:j + 1], wd, '#1b1f33' if colour is None else colour, wd * .8, wd))
            i = j
        s.strokes(L, over=True)

    def strokes(s, L, over=False, glow=False):
        """many strokes at once, in order: (points, width, colour, width at the end, width in the middle); width None = the points are an outline to fill"""
        if not L:
            return
        px = s.px
        n = len(L)
        ps, wd, col, off = [], np.empty((n, 3), np.float32), np.empty((n, 6), np.float32), [0]
        for i, q in enumerate(L):
            p, w, c = q[0], q[1], q[2]
            w1 = q[3] if len(q) > 3 and q[3] is not None else w
            ps.append(np.asarray(p, np.float32))
            off.append(off[-1] + len(ps[-1]))
            wd[i] = -1 if w is None else (w, q[4] if len(q) > 4 and q[4] is not None else (w + w1) / 2, w1)
            col[i] = s.ink(c, glow)
        P = _f(np.concatenate(ps) * px)
        thin = np.maximum(1, .75 / np.maximum(wd[:, 1] * px, 1e-3))      # a stroke thinner than a pixel stays a pixel wide and grows paler
        ok = wd[:, 0] >= 0
        wd[ok] *= px * thin[ok][:, None]
        o = np.full(n, over, np.uint8)
        if over:
            col[ok] = col[ok] / np.sqrt(thin[ok])[:, None]
        _L.strokes(_P(s.C), _P(s.A), s.W, s.H, _P(P), _P(np.asarray(off, np.int32)), n, _P(_f(wd)), _P(_f(col)), _P(o))

    def line(s, points, width, colour, end=None, mid=None, smooth=True, over=False, wobble=0, glow=False, closed=False):
        p = _f(points)
        if smooth and len(p) > 2:
            p = curve(p, 6, closed)
            p = np.concatenate([p, p[:1]]) if closed else p
        elif closed:
            p = np.concatenate([p, p[:1]])
        if wobble:
            p = spaced(p, 3)
            p = p + cv2.GaussianBlur(s.rng().normal(0, wobble * 2, p.shape).astype(np.float32), (1, 5), 1.2)
        s.strokes([(p, width, colour, end, mid)], over, glow)

    # ------------------------------------------------ after a photograph
    def after(s, photo, x, y, w, tones=10, detail=1.0, rough=.12, line=.8, contrast=1.12, colour=1.12, flip=False, turn=0, shadow=0, still=.72, seed=None, over_line='#1b1f33', glow=False):
        a = cutout(photo) if isinstance(photo, str) else np.asarray(photo, np.float32)
        a = a[:, ::-1] if flip else a
        px = s.px
        W = max(8, int(round(w * px)))
        k = W / a.shape[1]
        pre = a.copy()
        pre[..., :3] *= pre[..., 3:]
        pre = cv2.resize(pre, (W, max(2, int(round(a.shape[0] * k)))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        if turn:
            H0, W0 = pre.shape[:2]
            c, q = abs(math.cos(math.radians(turn))), abs(math.sin(math.radians(turn)))
            W1, H1 = int(W0 * c + H0 * q) + 2, int(W0 * q + H0 * c) + 2
            M = cv2.getRotationMatrix2D((W0 / 2, H0 / 2), -turn, 1)
            M[:, 2] += (W1 / 2 - W0 / 2, H1 / 2 - H0 / 2)
            pre = cv2.warpAffine(pre, M, (W1, H1), flags=cv2.INTER_CUBIC)
            x, y = x - (W1 - W0) / 2 / px, y - (H1 - H0) / 2 / px
        al = np.clip(pre[..., 3], 0, 1)
        g = max(3, int(3 * px))
        pre, al = (np.pad(q, ((g, g), (g, g)) + (((0, 0),) if q.ndim == 3 else ())) for q in (pre, al))
        x, y = x - g / px, y - g / px
        h, W = al.shape
        full = cv2.GaussianBlur(pre, (0, 0), 6 * px)            # what lies outside takes the colour of the rim
        c = np.where(al[..., None] > .5, pre[..., :3] / np.maximum(al[..., None], .02), full[..., :3] / np.maximum(full[..., 3:], 1e-3))
        q = to_lab(np.clip(c, 0, 1))
        inn = al > .5
        lo, hi = np.percentile(q[..., 0][inn], [1, 99])
        l = (q[..., 0] - lo) / max(hi - lo, .05)
        span = min(.80, (hi - lo) * contrast)                    # the light spread a little, never blown up
        mid = np.clip((lo + hi) / 2, .22 + span / 2, .985 - span / 2)
        q[..., 0] = np.clip(mid + (l - .5) * span, .1, .99)
        q[..., 1:] *= colour
        d = detail * px
        sm = q.astype(np.float32)
        for _ in range(2):
            sm = cv2.bilateralFilter(sm, 0, .07, max(.6, .9 * d))
        # the way the form runs: across the steepest change of light, gathered over a neighbourhood
        L0 = cv2.GaussianBlur(sm[..., 0], (0, 0), max(.6, .7 * d))
        gx, gy = cv2.Sobel(L0, cv2.CV_32F, 1, 0), cv2.Sobel(L0, cv2.CV_32F, 0, 1)
        E, F, G = (cv2.GaussianBlur(v, (0, 0), 2.6 * d) for v in (gx * gx, gx * gy, gy * gy))
        ang = .5 * np.arctan2(2 * F, E - G) + math.pi / 2
        vx, vy = _f(np.cos(ang)), _f(np.sin(ang))
        me = _f(al > .02)
        out = np.empty((h, W), np.float32)
        for i in range(3):
            _L.smear(_P(_f(sm[..., i])), _P(vx), _P(vy), _P(me), W, h, max(1, int(round_(1.6 * d))), _P(out))
            sm[..., i] = out
        # few tones, as forms with clean rims
        r = s.rng(seed)
        pts = sm[inn]
        pts = pts[r.integers(0, len(pts), 9000)] * np.float32([1, 1.7, 1.7])
        cv2.setRNGSeed(5)
        _, _, cen = cv2.kmeans(_f(pts), min(tones, len(pts)), None, (3, 25, 1e-4), 2, cv2.KMEANS_PP_CENTERS)
        v = sm * np.float32([1, 1.7, 1.7])
        dist = np.stack([((v - e) ** 2).sum(-1) for e in cen], -1)
        lab = dist.argmin(-1)
        num = den = 0
        for i, e in enumerate(cen):
            o = cv2.GaussianBlur((lab == i).astype(np.float32), (0, 0), max(.45, .42 * d)) ** 5
            num, den = num + o[..., None] * (e / np.float32([1, 1.7, 1.7])), den + o
        flat = num / np.maximum(den, 1e-9)[..., None]
        col = from_lab(still * flat + (1 - still) * sm)
        T = s.ink(col, glow)
        m = (int(round_(x * px)), int(round_(y * px)), al)
        if rough:
            n = cv2.GaussianBlur(r.normal(size=(h, W)).astype(np.float32), (0, 0), max(.5, .45 * px))
            _L.smear(_P(_f(n)), _P(vx), _P(vy), _P(me), W, h, max(2, int(5 * px)), _P(out))
            n = out / (out[inn].std() + 1e-6) * .5
            T = np.where(T > .03, np.clip(T + rough * n[..., None] * np.clip(3 * T, 0, 1) * (1.15 - .75 * np.clip(T, 0, 1)), 0, 1), T)
        soft = np.clip((cv2.GaussianBlur(al, (0, 0), max(.5, .35 * px)) - .5) * 2.2 + .5, 0, 1)
        if shadow:
            s.shadow((soft, x, y), shadow)
        mm = s.mask((soft, x, y))
        if mm is None:
            return
        cx, cy = mm[0] - m[0], mm[1] - m[1]
        cut = lambda A: A[cy:cy + mm[2].shape[0], cx:cx + mm[2].shape[1]]
        s.lay(mm, _f(cut(T)))
        if line:                                                # dark accents with the point, only where light and dark really meet
            sg = max(.55, .50 * d)
            a1, a2 = cv2.GaussianBlur(q[..., 0], (0, 0), sg), cv2.GaussianBlur(q[..., 0], (0, 0), 1.7 * sg)
            D = _f((a2 - a1))
            _L.smear(_P(D), _P(vx), _P(vy), _P(me), W, h, max(1, int(round_(1.5 * px))), _P(out))
            e = np.clip((out - .020) * 26, 0, 1) * np.clip((.78 - q[..., 0]) * 5, 0, 1) * line
            t = s.ink(over_line)
            s.lay((mm[0], mm[1], _f(cut(e * soft))), t, True)

    def shadow(s, shape, size=4, strength=.75, colour='#2a3350', toward=None):
        """what a thing throws on the ground: laid under it, away from the light"""
        d = -s.light * size if toward is None else np.float32(toward)
        if isinstance(shape, tuple):
            shape = (shape[0], shape[1] + d[0], shape[2] + d[1]) + tuple(shape[3:])
            m = s.mask(shape)
        else:
            m = s.mask([_f(p) + d for p in several(shape)])
        if m is None:
            return
        a = cv2.copyMakeBorder(m[2], 0, 0, 0, 0, cv2.BORDER_CONSTANT)
        a = cv2.GaussianBlur(a, (0, 0), max(.5, size * .16 * s.px))
        under = s.seen(s.C[m[1]:m[1] + a.shape[0], m[0]:m[0] + a.shape[1]])
        q = to_lab(under) * .45 + to_lab(rgb(colour)) * .55
        T = s.ink(from_lab(q), True) if not s.night else s.ink(mix(under, '#080c1c', .6), True)
        h, w = a.shape
        R = s.C[m[1]:m[1] + h, m[0]:m[0] + w]
        R += (a * strength)[..., None] * (T - R)

    # ------------------------------------------------ words
    def solid(s, colour, glow=True):
        """the inks of a colour for letters and fine points: what is dark lies full, what would only fringe it is left out"""
        T = s.ink(colour, glow)
        if to_lab(rgb(colour))[0] > .52:
            return T
        return np.where(T > .3, np.minimum(T * 1.8, 1.4), 0).astype(np.float32)

    def words(s, text, name, size, x, y, colour, align='left', weight=0, track=0, tremble=None, glow=True, width=None, turn=0):
        """name: a font of Google Fonts, (name, weight) or a path; y = the foot of the letters. Gives the width in points."""
        from PIL import Image, ImageDraw, ImageFont
        path = name if isinstance(name, str) and os.path.exists(name) else font(*name) if isinstance(name, tuple) else font(name)
        k = 2
        F = ImageFont.truetype(path, max(4, int(round_(size * s.px * k))))
        ln = F.getlength(text) / k / s.px + track * max(0, len(text) - 1)
        if width and ln > width:
            return s.words(text, name, size * width / ln, x, y, colour, align, weight, track, tremble, glow, None, turn)
        pad = int(size * s.px * k * .4) + 4
        im = Image.new('L', (int(ln * s.px * k) + 2 * pad, int(size * s.px * k * 1.7) + 2 * pad), 0)
        d, foot = ImageDraw.Draw(im), int(size * s.px * k * 1.2) + pad
        if track:
            q = pad
            for c in text:
                d.text((q, foot), c, 255, F, anchor='ls')
                q += F.getlength(c) + track * s.px * k
        else:
            d.text((pad, foot), text, 255, F, anchor='ls')
        a = np.asarray(im).astype(np.float32) / 255
        h, w = a.shape
        tr = (.012 * size if size > 40 else 0) if tremble is None else tremble
        if tr:
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
            sd = int(s.rng().integers(1 << 30))
            n = max(4, size * s.px * k * .20)
            a = cv2.remap(a, X + noise(h, w, n, sd, 2) * tr * s.px * k * .5, Y + noise(h, w, n, sd + 1, 2) * tr * s.px * k * .5, 1)
        if weight:
            a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(weight * s.px * k) | 1,) * 2))
        if size > 26:                                           # corners a brush would make
            a = np.clip((cv2.GaussianBlur(a, (0, 0), size * s.px * k * .012) - .5) * 3 + .5, 0, 1)
        a = cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA)
        if turn:                                                # round the foot of the word, clockwise
            f = np.float32([(pad / k) + ln * s.px * (.5 if align in ('middle', 'center') else 1 if align == 'right' else 0), foot / k])
            R = int(np.hypot(*a.shape)) + 2
            M = cv2.getRotationMatrix2D((float(f[0]), float(f[1])), -turn, 1)
            M[:, 2] += R - f
            a = cv2.warpAffine(a, M, (2 * R, 2 * R), flags=cv2.INTER_AREA)
            m = s.mask((a, x - R / s.px, y - R / s.px))
            if m:
                s.lay(m, s.solid(colour, glow))
                if size <= 40:
                    c, q = m[2].shape[0] // 4, m[2].shape[1] // 4
                    s.still.append((m[0] + q, m[1] + c, m[0] + 3 * q, m[1] + 3 * c))
            return ln
        ox = x - pad / k / s.px - (ln / 2 if align in ('middle', 'center') else ln if align == 'right' else 0)
        oy = y - foot / k / s.px
        m = s.mask((a, ox, oy))
        if m:
            s.lay(m, s.solid(colour, glow))
            if size <= 40:
                s.still.append((m[0], m[1], m[0] + m[2].shape[1], m[1] + m[2].shape[0]))
        return ln

    def calm(s, shape):
        """here the hand does not tremble: dials, scales, fine drawings"""
        m = s.mask(shape)
        if m:
            s.still.append((m[0], m[1], m[0] + m[2].shape[1], m[1] + m[2].shape[0]))

    # ------------------------------------------------ pieces and pictures
    def child(s, w, h, px=None, night=None):
        t = Sheet(w, h, px or s.px, s.seed * 31 + s.n + 1, s.night if night is None else night, s.inks, s.paper, s.light)
        s.n += 1
        t.air, t.t0 = s.air, s.t0
        return t

    def piece(s, draw, w, h):
        t = s.child(w, h)
        draw(t)
        im = t.pull()
        ink = np.clip((1 - (im / rgb(s.paper)).min(-1)) * 1.02, 0, 1)      # beyond the thing only its shadow: grains on a clear ground
        a = np.maximum(t.A, ink * (t.C.max(-1) > .02))
        back = (im - rgb(s.paper) * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3)
        return np.dstack([np.clip(np.where(t.A[..., None] > .98, im, back), 0, 1), a]).astype(np.float32)

    def onto(s, quad, draw, w, h, strength=1):
        """a flat drawing of w x h points laid on any four corners (upper left, upper right, lower right, lower left): walls, tiles, books, signs in perspective"""
        q = _f(quad)
        long_ = max(np.linalg.norm(q[1] - q[0]) / w, np.linalg.norm(q[2] - q[3]) / w, np.linalg.norm(q[3] - q[0]) / h, np.linalg.norm(q[2] - q[1]) / h)
        t = s.child(w, h, max(.5, min(s.px * long_ * 1.1, 2600 / max(w, h))))
        draw(t)
        x0, y0 = np.maximum(0, np.floor(q.min(0) * s.px).astype(int) - 1)
        x1, y1 = np.minimum([s.W, s.H], np.ceil(q.max(0) * s.px).astype(int) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [t.W, 0], [t.W, t.H], [0, t.H]]), q * s.px - np.float32([x0, y0]))
        f = lambda a: cv2.warpPerspective(a, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA)
        T = np.dstack([f(t.C[..., :3]), f(t.C[..., 3:])])
        a = f(t.A)
        T = T / np.maximum(a[..., None], .02) * (a[..., None] > .02)
        s.lay((int(x0), int(y0), a * strength), _f(np.clip(T, 0, 1.4)))

    def pull(s):
        """print: six stones one after the other, each with its own tooth and a slightly wrong place"""
        px, h, w, sd = s.px, s.H, s.W, s.seed * 100 + 7
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        wa = .24 * px * min(1, px / 2)
        dx, dy = ((noise(h, w, 3 * px, sd + i) + noise(h, w, 13 * px, sd + i + 1)) * wa for i in (1, 3))
        g = max(1, int(2 * px))
        free = np.ones((h, w), np.float32)                       # small letters and dials: here the hand is steady and the stones lie true
        for a, b, c, d in s.still:
            free[max(0, b - g):d + g, max(0, a - g):c + g] = .15
        free = cv2.GaussianBlur(free, (0, 0), max(.5, px))
        dx, dy = dx * free, dy * free
        r = np.random.default_rng(sd)
        out = np.ones((h, w, 3), np.float32) * rgb(s.paper) * (1 + .010 * noise(h, w, max(1, px), sd + 5)[..., None])
        out = np.minimum(out, 1)
        C = np.clip(s.C, 0, 1)
        busy = np.clip((4 * C * (1 - C)).sum(-1) - 1.0, 0, 2)                      # many inks in half tone at one place would be confetti: there they lie smoother
        film = np.clip((.40 if px > 1.5 else .58) + .22 * busy + (.36 if s.night else 0), 0, .92)   # after dark the bare paper would glitter
        soft, size = (.30 if px > 1.5 else .5), max(.58, .295 * px)
        n = 1024
        for i, k in enumerate(s.inks):
            ox, oy = (0, 0) if i == 5 else r.uniform(-.38 * px, .38 * px, 2) * min(1, px / 2) * (.45 if s.night else 1)
            c = cv2.remap(s.C[..., i], (X + dx + ox * free).astype(np.float32), (Y + dy + oy * free).astype(np.float32), 1, borderMode=cv2.BORDER_REPLICATE)
            if c.max() < .01:
                continue
            c = c * (1 + .06 * noise(h, w, 9 * px, sd + 20 + i, 3))
            N = n - 37 * i
            q = r.normal(size=(N, N)).astype(np.float32)
            q = np.tile(q, (3, 3))[N - 32:2 * N + 32, N - 32:2 * N + 32]
            q = cv2.GaussianBlur(q, (0, 0), size) - cv2.GaussianBlur(q, (0, 0), size * 2.1)
            q = q[32:-32, 32:-32]
            t = .05 + .88 * even(q / q.std())
            t = np.tile(t, (h // N + 1, w // N + 1))[:h, :w]
            a = np.clip((c - t) / soft + .5, 0, 1) * np.clip(c * 30, 0, 1)
            a = a * a * (3 - 2 * a)
            a = film * np.clip(c, 0, 1) + (1 - film) * a
            out *= 1 - a[..., None] * (1 - rgb(k))
        return np.clip(out, 0, 1)

    def save(s, path, quality=90):
        im = (s.pull() * 255 + .5).astype(np.uint8)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        cv2.imwrite(path, im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, quality] if path.lower().endswith(('jpg', 'jpeg')) else [])
        print(f'{path}  {s.W} x {s.H}  {time.time() - s.t0:.1f} s')
        return im


    # ================================================ things, each from its own way of growing or being built
    def far(s, c, haze):
        """a colour seen through air: haze 0..1"""
        return mix(c, s.air, haze) if haze else rgb(c)

    def sky(s, y0, y1, top='#7fbdd3', low='#dcebe3', along=-24, seed=None, stars=None, air=None, clear=()):
        """the whole width, from y0 to y1 (the horizon): more grains high up, fewer low down, loose strokes, nowhere even. clear = boxes (x, y, w, h) without stars, where words will stand"""
        r = s.rng(seed)
        sd = int(r.integers(1 << 30))
        if s.night and (top, low) == ('#7fbdd3', '#dcebe3'):
            top, low = '#6d9cc4', '#c5d3d8'
        s.air = rgb(air) if air is not None else mix(low, top, .35)
        x0, y, a = s.mask(box(0, y0, s.w, y1 - y0))
        h, w = a.shape
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None] ** 1.1 + .13 * noise(h, w, (34 * s.px, 110 * s.px), sd, 3)
        ang = along + 13 * noise(max(3, h // 8), max(3, w // 8), 2 * s.px + 2, sd + 1)
        s.area(box(0, y0, s.w, y1 - y0), mix(top, low, np.clip(t, 0, 1)), along=ang, mark=1.5, length=34, rough=.05 if s.night else .10, seed=sd)
        if s.night if stars is None else stars:
            for _ in range(int(s.w * (y1 - y0) / 1500)):
                x, y, k = r.uniform(0, s.w), y0 + (y1 - y0) * r.beta(1, 1.7), .35 + 1.1 * r.random() ** 5
                if any(a - 3 < x < a + c + 3 and b - 3 < y < b + d + 3 for a, b, c, d in clear):
                    continue
                s.area(oval(x, y, k, k, 7), '#fff6dc', rough=0, glow=True)

    def moon(s, x, y, r, colour='#fff3cf', phase=0):
        """phase 0 full .. .5 half .. .9 a sickle; a halo of thinner grain round it"""
        s.lamp(x, y, r * 5, colour, .34)
        o = oval(x, y, r)
        if phase:
            a = np.linspace(-math.pi / 2, math.pi / 2, 24)
            o = np.concatenate([np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1), np.stack([x + r * (2 * phase - 1) * np.cos(a[::-1]), y + r * np.sin(a[::-1])], 1)])
        s.area(o, colour, rough=.05, glow=True)
        g = s.rng()
        for _ in range(0 if phase else 5):
            b, q = g.uniform(0, 6.3), g.uniform(.1, .6) * r
            s.area(oval(x + q * math.cos(b), y + q * math.sin(b), r * .2, r * .13, 12, 30), mix(colour, '#b9b6b0', .35), rough=.05, glow=True)

    def lamp(s, x, y, r, colour='#ffc95a', strength=.8, squash=1):
        """light on what is already drawn: a pool of thinner dark and warmer grain round x, y (squash .3 = lying on the ground)"""
        m = s.mask(oval(x, y, r * 1.6, r * 1.6 * squash, 40))
        if m is None:
            return
        x0, y0, a = m
        h, w = a.shape
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((X + x0) / s.px - x, ((Y + y0) / s.px - y) / squash) / r
        f = np.exp(-(d * 1.7) ** 2) * strength
        f = np.clip(f + .10 * noise(h, w, (3 * s.px, 7 * s.px), int(s.rng().integers(1 << 30)), 2) * (f > .03), 0, 1) * (d < 1.55)
        R = s.C[y0:y0 + h, x0:x0 + w]
        q = to_lab(s.seen(R))
        c = to_lab(rgb(colour))
        n = q.copy()
        n[..., 0] = q[..., 0] + (1 - q[..., 0]) * .72 * f * (.35 + q[..., 0])
        n[..., 1:] = q[..., 1:] * (1 - .8 * f[..., None]) + c[1:] * f[..., None] * .95
        R += np.clip(f * 6, 0, 1)[..., None] * (s.ink(from_lab(n), True) - R)

    def cloud(s, spine, seed=None, light='#fcf5e2', shade='#a9b4c0', mid=None, flat=None, low=1.0, rough=1.0, depth=3):
        """a bank of cumulus: spine = [(x, y, radius), ...]. Puffs grow on puffs and are lit. flat: a level underside at that y; low < 1 presses it to a long roll"""
        r = s.rng(seed)
        sd = int(r.integers(1 << 30))
        px = s.px
        P = []

        def grow(x, y, z, R, k):
            P.append((x, y, z, R))
            if k == 0 or R < 1.7:
                return
            for _ in range(9 if k > 1 else 7):
                a, b, q = r.uniform(-.35, math.pi + .35), r.uniform(-.2, 1.2), R * r.uniform(.30, .56)
                grow(x + math.cos(a) * math.cos(b) * R * .86, y - math.sin(a) * math.cos(b) * R * .8 * low, z + math.sin(b) * R * .86, q, k - 1)
        for x, y, R in spine:
            grow(x + r.normal(0, R * .12), y, r.normal(0, R * .3), R, depth)
        P = np.array(P) * px
        g = 7 * px
        x0, x1 = int((P[:, 0] - P[:, 3]).min() - g), int((P[:, 0] + P[:, 3]).max() + g)
        y0, y1 = int((P[:, 1] - P[:, 3]).min() - g), int((P[:, 1] + P[:, 3]).max() + g)
        x0, x1 = max(int(-14 * px), x0), min(int(s.W + 14 * px), x1)
        w, h = x1 - x0, y1 - y0
        if w < 4 or h < 4:
            return
        Z, N = np.full((h, w), -1e6, np.float32), np.zeros((h, w, 3), np.float32)
        for x, y, z, R in P:
            a, b = int(max(0, x - x0 - R)), int(min(w, x - x0 + R + 1))
            c, e = int(max(0, y - y0 - R * low)), int(min(h, y - y0 + R * low + 1))
            if a >= b or c >= e:
                continue
            Y, X = np.mgrid[c:e, a:b]
            u, v = (X + x0 - x) / R, (Y + y0 - y) / (R * low)
            q = 1 - u * u - v * v
            t = np.sqrt(np.maximum(q, 0))
            zz = z + R * t
            m = (q > 0) & (zz > Z[c:e, a:b])
            Z[c:e, a:b][m] = zz[m]
            N[c:e, a:b][m] = np.stack([u, -v, t], -1)[m]
        M = (Z > -1e5).astype(np.float32)
        if not M.any():
            return
        Zf = np.where(M > 0, Z, Z[M > 0].min())
        ao = np.clip((cv2.GaussianBlur(Zf, (0, 0), 7.3 * px) - Zf) / (13 * px), -.6, 1)
        yy = np.linspace(0, 1, h)[:, None]
        l = N @ np.float32([s.light[0] * 1.1, -s.light[1] * .7, .33]) - .45 * ao - .38 * np.clip(yy * 1.35 - .35, 0, 1)
        l = cv2.GaussianBlur(l.astype(np.float32), (0, 0), .6 * px)
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        ns = 11 * px if low == 1 else (5 * px, 19 * px)
        dx, dy = noise(h, w, ns, sd + 1, 4) * (3 if low == 1 else 8) * px * rough, noise(h, w, ns, sd + 2, 4) * 2.7 * px * rough
        l, M = (cv2.remap(q, _f(X + dx), _f(Y + dy), 1) for q in (l, M))
        if flat is not None:
            b = flat * px - y0 + noise(h, w, (10 * px, 20 * px), sd + 4, 3) * 2.3 * px
            M = M * np.clip((b - Y) / (2.3 * px) + .5, 0, 1)
            l = l - .35 * np.clip(1 - (b - Y) / (15 * px), 0, 1)
        l = l + noise(h, w, (1.05 * px, 4.3 * px), sd + 3, 2) * .07
        k = lambda a, b: np.clip((l - a) / (b - a), 0, 1)[..., None]
        A, B, C, D = (to_lab(rgb(c)) for c in (light, mix(light, shade, .42) if mid is None else mid, shade, mix(shade, '#5f86a4', .35)))
        q = A * k(.38, .60) + (1 - k(.38, .60)) * (B * k(.05, .25) + (1 - k(.05, .25)) * (C * k(-.35, -.12) + (1 - k(-.35, -.12)) * D))
        cx, cy = max(0, -x0), max(0, -y0)
        s.area((_f(M), x0 / px, y0 / px), from_lab(q)[cy:s.H - y0, cx:s.W - x0], along=-20, rough=.07, seed=sd)

    def hills(s, where, x0, x1, y, lift=1.15, sun=(130, 20), snow=None, trees=None, meadow='#d3a552', rock='#a3979a', wood=('#eda62f', '#2c5b56'), share=.45, haze=15000, eye=2, seed=None, crag=1.0, near=150):
        """true mountains: where = (lat, lon, az0, az1); from x0 to x1, horizon at y. snow, trees: metres above which snow lies and below which woods grow; share: how much of the first wood colour"""
        r = s.rng(seed)
        sd, px = int(r.integers(1 << 30)), s.px
        W = int(round((x1 - x0) * px))
        p = panorama(*where, eye=eye, step=(where[3] - where[2]) / max(8, W - 1), near=near)
        dg = 1 / p.step                                             # pixels to a degree
        h = min(int(float(p.el[0]) * dg * lift), int(y * px) + 2)
        rows = np.interp(np.linspace(h / dg / lift, 0, h), p.el[::-1], np.arange(len(p.el))[::-1])
        X = _f(np.broadcast_to(np.arange(W), (h, W)))
        Y = _f(np.broadcast_to(rows[:, None], (h, W)))
        none = ~np.isfinite(p.dist)
        f = lambda a: cv2.remap(_f(np.where(none, 0, a)), X, Y, 1)
        d, e, gx, gy = f(p.dist), f(p.height), f(p.gx), f(p.gy)
        ok = (cv2.remap(_f(~none), X, Y, 1) > .5) & (e > p.ground + 1.5)
        if not ok.any():
            return
        d = np.maximum(d, 100)
        a = np.radians(np.linspace(where[2], where[3], W, dtype=np.float32))[None]
        g = np.hypot(gx, gy) + 1e-4
        ux, uy = -gx / g, -gy / g
        rr, tt = ux * np.sin(a) - uy * np.cos(a), ux * np.cos(a) + uy * np.sin(a)
        vx, vy = tt / d, (g + (e - p.ground) / d * rr) / d
        n = np.hypot(vx, vy) + 1e-12
        fall = np.degrees(np.arctan2(cv2.GaussianBlur(_f(vy / n), (0, 0), .7 * px), cv2.GaussianBlur(_f(vx / n), (0, 0), .7 * px)))
        m = (int(round(x0 * px)), int(round(y * px)) - h, _f(ok))
        gul, gul2, wide = (s.grain(m, fall, k, q, sd + i) for i, (k, q) in enumerate(((1.0, 17), (.6, 8), (2.4, 34))))
        light = slope_light(gx, gy, sun)
        lo_, hi_ = np.percentile(light[ok & (e >= np.percentile(e[ok], 45))], [6, 94])
        l = np.clip((light - lo_) / max(hi_ - lo_, .05), -.3, 1.3)
        n1 = noise(h, W, 5.3 * px, sd + 5, 3)
        k = l + .34 * wide + .16 * gul + .10 * n1
        sn = e + 70 * n1 + 55 * wide
        cr = noise(h, W, (3 * px, 5 * px), sd + 15, 3) * crag
        if snow is not None:
            k = k + np.where(sn > snow - 120, .13 * cr + .10 * gul2, 0)
        lit, half = k > .52, (k > .26) & (k <= .52)
        hz = 1 - np.exp(-np.maximum(d - 1500, 0) / haze)
        Q = np.zeros((h, W, 3), np.float32)

        def put(w_, A, B, C):
            Q[w_ & lit], Q[w_ & half], Q[w_ & ~lit & ~half] = A, B, C
        steep = g + .22 * wide + .10 * gul + .20 * cr + .10 * gul2
        for w_, c in ((ok, meadow), (ok & (steep > .86 - .10 * (l < .3)), rock)):
            put(w_, tone(c, .30), rgb(c), tone(c, -.55))
        if snow is not None:
            put(ok & (sn > snow) & (steep <= .90 - .10 * (l < .3)), rgb('#fcf5e3'), rgb('#bdd5de'), rgb('#7594ad'))
        K = cv2.GaussianBlur(_f(l + .30 * wide), (0, 0), 2.4 * px)
        wd = cv2.erode(ok.astype(np.uint8), np.ones((2 * int(px) + 3,) * 2, np.uint8), borderValue=1).astype(bool) & (e < trees + 60 * n1) if trees is not None else None
        if trees is not None:
            u = cv2.GaussianBlur(_f(wd), (0, 0), .5 * px)[..., None]
            Q = Q * (1 - u) + np.where((K > .42)[..., None], mix(wood[0], wood[1], .45), tone(wood[1], -.15)) * u
        T = s.ink(mix(Q, s.air, hz * .9))
        T = np.where(T > .05, np.clip(T + (.11 * gul + .06 * gul2)[..., None], 0, 1), T)
        mm = s.mask((cv2.GaussianBlur(_f(ok), (0, 0), max(.4, .2 * px)), x0, y - h / px))
        cx, cy = max(0, -m[0]), max(0, -m[1])
        s.lay(mm, _f(T[cy:cy + mm[2].shape[0], cx:cx + mm[2].shape[1]]))
        if trees is not None and wd.any():                          # the woods, tree by tree, in stands of one kind
            ys, xs = np.nonzero(wd)
            q = np.sort(r.integers(0, len(ys), int(len(ys) / px / px * .31)))
            ys, xs = ys[q], xs[q]
            st = np.clip(share - .02 + .62 * (.75 * noise(h, W, (10 * px, 23 * px), sd + 9, 3) + .75 * noise(h, W, (20 * px, 80 * px), sd + 10, 2) + np.clip((e - trees + 170) / 170, -1, 1)), .02, .96)
            out, u = [], r.random((len(ys), 4))
            for i, (yy, xx) in enumerate(zip(ys, xs)):
                H = min(8.7, max(1.7, 24 * (.6 + .65 * u[i, 0]) / d[yy, xx] * 57.3 * dg / px * 2.2))
                key = (u[i, 1] < st[yy, xx], K[yy, xx] < .42, int(u[i, 2] * 4), int(hz[yy, xx] * 12))
                X_, Y_, b = x0 + xx / px, y - (h - yy) / px, H * (.17 + .08 * u[i, 3])
                out.append((np.float32([[X_ - b, Y_], [X_ - b * .5, Y_ - H * .55], [X_, Y_ - H], [X_ + b * .55, Y_ - H * .5], [X_ + b, Y_]]), None, key))
            cs = {q: mix(tone(wood[0] if q[0] else wood[1], (-.35 if q[1] else .12) + .06 * (q[2] - 1.5)), s.air, q[3] / 12 * .9) for q in {o[2] for o in out}}
            s.strokes([(a, b, cs[c]) for a, b, c in out])
        for q, dd in p.ridges(.6):                                  # the point along the ridges
            q = p.place(q, x0, x1, y, lift)
            z = math.exp(-dd / 16000)
            for i in range(0, len(q), int(15 * px)):
                j = q[i:i + int(14.5 * px):max(1, int(px))]
                if len(j) > 3:
                    s.line(j, .40, mix('#2a3a58', s.air, 1 - z), 1.0, r.uniform(.6, 1.05), over=True, wobble=.1)

    def woods(s, shape, kinds, n=40, size=(20, 34), haze=0, seed=None):
        """a wood standing in a shape, far ones first: kinds as for tree; size of the far and of the near ones"""
        r = s.rng(seed)
        p = _f(shape)
        lo, hi = p.min(0), p.max(0)
        q = np.stack([r.uniform(lo[0], hi[0], n * 8), r.uniform(lo[1], hi[1], n * 8)], 1)
        q = q[inside(q, p)][:n]
        for x, y in q[np.argsort(q[:, 1])]:
            t = (y - lo[1]) / max(1, hi[1] - lo[1])
            s.tree(kinds[int(r.integers(len(kinds)))], x, y, (size[0] + (size[1] - size[0]) * t) * r.uniform(.75, 1.2), haze=haze * (1 - .6 * t), seed=int(r.integers(1 << 30)))

    def tree(s, kind, x, y, h, colour=None, seed=None, haze=0, lean=0):
        """kind: larch, spruce, pine, cypress, birch, oak, olive, umbrella, palm, bare. x, y = its foot, h = its height"""
        r = s.rng(seed)
        c0 = colour if colour is not None else dict(larch='#eea733', spruce='#2f6460', pine='#416a45', cypress='#2f5a45', birch='#e08f35', oak='#5c8a48', olive='#93a27c', umbrella='#3f7350', palm='#5a8f5e', bare='#6b5750')[kind]
        cs = [s.far(tone(c0, k), haze) for k in (.50, .16, -.22, -.60)]
        bark, dark = s.far('#6b4a3f', haze), s.far('#35282f', haze)
        k = h / 66
        L = []
        pick = lambda v: cs[0] if v > .70 else cs[1] if v > .12 else cs[2] if v > -.42 else cs[3]
        lx = float(np.sign(s.light[0]) or -1)                        # the side the light comes from
        if kind in ('larch', 'spruce'):
            top = np.float32([x + lean * h, y - h])
            stem = curve([[x, y], [x + lean * h * .3 + r.normal(0, h * .006), y - h * .45], top], 10)
            L.append((stem, .034 * h, bark if kind == 'larch' else dark, .004 * h))
            at = lambda t: stem[min(len(stem) - 1, int(t * (len(stem) - 1)))]
        if kind == 'larch':                                          # uneven tiers, limbs that sag, twigs hanging from them like fringe
            hp, full, n = r.uniform(.24, .33), r.uniform(.17, .24) * h, int(36 * min(1, max(.55, k)))
            tiers = []
            for i in range(n):
                t = .14 + .85 * i / n + r.normal(0, .008)
                ln = full * min(1, max(0, 1 - t) / (1 - hp)) ** .8 * min(1, max(.1, t - .05) / (hp - .05)) * r.uniform(.62, 1.22) + h * .012
                tiers.append((r.random(), t, 1 if (i + r.integers(0, 2)) % 2 else -1, ln * (.55 if r.random() < .1 else 1)))
            for _, t, sd, ln in sorted(tiers):
                a, sag = at(t), r.uniform(.10, .38) * (1 - t * .8)
                p = curve([a, a + [sd * ln * .5, ln * sag * .8], a + [sd * ln, ln * sag * .62 - ln * .1 * t]], 6)
                L.append((p, .55 * k, dark, .17 * k))
                for _ in range(max(4, int(ln / (.48 * max(.8, k ** .5))))):
                    q = p[int(r.uniform(.12, 1) * (len(p) - 1))] + r.normal(0, .5 * k, 2)
                    v = (q[0] - x) / (full + .3) * lx * .75 + r.normal(0, .38) + .25 * (t - .5)
                    l2, w = r.uniform(1.7, 4.3) * k * (1.2 - .4 * t), r.uniform(.57, 1.1) * max(k, .6)
                    L.append(([q + [0, -.5 * k], q + [r.normal(0, .4) * k + sd * .33 * k, l2 * .5], q + [r.normal(0, .5) * k + sd * .5 * k, l2]], w * .7, pick(v), .13, w))
        elif kind == 'spruce':                                       # a spire of close tiers, boughs hang, tips turned up
            W, n = r.uniform(.125, .165) * h, int(40 * min(1, max(.5, k)))
            for i in range(n):
                t = .06 + .92 * i / n
                w, yy, xx = W * (1 - t) ** .86 * r.uniform(.78, 1.18) + h * .008, y - t * h, x + lean * h * t
                for sd in r.permutation([-1, 1, -1, 1]):
                    f = r.uniform(.45, 1)
                    a, b = np.float32([xx, yy - k]), np.float32([xx + sd * w * f, yy + w * .46 * f + r.normal(0, .33) * k])
                    L.append(([a, (a + b) / 2, b, b + [sd * .8 * k, -.6 * k]], .8 * k, pick(sd * f * .8 * lx + r.normal(0, .25)), .2 * k, 2.1 * k))
        elif kind in ('pine', 'cypress'):                            # stone pine: blunt crown of tufts that stand up like candles; cypress: the same as a flame
            cy = kind == 'cypress'
            L.append((curve([[x - h * .004, y], [x + r.normal(0, .01) * h, y - h * .4], [x + lean * h, y - h * .9]], 8), (.03 if cy else .055) * h, bark, .01 * h))
            W, ph, Q = (r.uniform(.075, .10) if cy else r.uniform(.17, .225)) * h, r.uniform(0, 6), []
            for _ in range(int(330 * min(1.6, max(.45, k)))):
                t = r.beta(1.15, 1.05) * (.93 if cy else .86) + (.05 if cy else .13)
                pr = math.sin(math.pi * min(1, max(.001, t - (0 if cy else .06))) ** (.62 if cy else .72)) ** .55 * (1 - .30 * t) * (.84 + .16 * math.sin(t * 23 + ph))
                Q.append((r.uniform(-1, 1), t, pr))
            Q.sort(key=lambda q: abs(q[0]) * -.4 + r.random() * .5 - q[1] * .6)
            for u, t, pr in Q:
                a, c = np.float32([x + lean * h * t + u * W * pr, y - t * h]), pick(u * .8 * lx + .45 * (t - .5) + r.normal(0, .36))
                n = int(r.integers(3, 6))
                for j in range(n):
                    an, ln = -math.pi / 2 + (j - (n - 1) / 2) * (.2 if cy else .33) + u * (.12 if cy else .38) + r.normal(0, .1), r.uniform(2, 4) * k
                    q = np.float32([math.cos(an), math.sin(an)]) * ln
                    L.append(([a, a + q * .55, a + q + [u * .3 * k, -.3 * k]], 1.05 * k, c, .27 * k, k))
        elif kind == 'palm':
            stem = curve([[x, y], [x + lean * h * .4 + .02 * h, y - h * .5], [x + lean * h, y - h * .80]], 14)
            L.append((stem, .055 * h, bark, .032 * h))
            for i in range(2, len(stem) - 1):
                L.append(([stem[i] + [-.018 * h, 0], stem[i] + [0, .008 * h], stem[i] + [.018 * h, 0]], .012 * h, dark if i % 2 else s.far('#a4836b', haze), .003 * h))
            for an in sorted(r.uniform(-math.pi - .55, .55, 26), key=lambda q: -abs(q + math.pi / 2) + r.uniform(-.5, .5)):
                ln = r.uniform(.24, .36) * h
                e = np.float32([math.cos(an) * ln, math.sin(an) * ln * .7])
                p = curve([stem[-1], stem[-1] + e * .55 + [0, -.045 * h], stem[-1] + e + [0, .11 * h]], 12)
                c = pick(math.cos(an) * lx * .6 - math.sin(an) * .55 - .15 + r.normal(0, .2))
                L.append((p, .010 * h, c, .003 * h))
                for i in range(2, len(p)):
                    d = p[i] - p[i - 1]
                    d = d / (np.linalg.norm(d) + 1e-6)
                    l2 = .082 * h * math.sin(math.pi * min(1, .15 + .8 * i / len(p)))
                    for sd in (-1, 1):
                        L.append(([p[i], p[i] + (d * .75 + np.float32([-d[1], d[0]]) * sd * .75) * l2 + [0, l2 * .45]], .013 * h, c, .002 * h))
        else:                                                        # broad crowns: limbs, on them clouds of leaves, each cloud lit by itself
            W, H0, H1, n, leaf = dict(birch=(.21, .34, .96, 12, .034), oak=(.40, .28, .94, 11, .036), olive=(.42, .36, .92, 9, .030), umbrella=(.46, .70, .95, 9, .026), bare=(.34, .34, .95, 0, 0))[kind]
            tw = dict(birch=.026, oak=.06, olive=.07, umbrella=.045, bare=.045)[kind] * h
            bk = s.far('#f0e8da', haze) if kind == 'birch' else bark
            fork = np.float32([x + lean * h * .3 + r.normal(0, .02) * h, y - H0 * h * (.9 if kind == 'umbrella' else .75)])
            L.append((curve([[x, y], (np.float32([x, y]) + fork) / 2 + [r.normal(0, .025) * h, 0], fork], 6), tw, bk, tw * .7))
            lobes, m = [], n or 9
            for i in range(m):
                u = (i + .5) / m * 2 - 1
                up = r.uniform(.45, .8) if kind == 'umbrella' else (1 - abs(u) ** 1.8) * r.uniform(.15 if kind == 'birch' else .35, .95) + .12
                a = np.float32([x + lean * h + u * W * h * r.uniform(.72, 1.0), y - h * (H0 + (H1 - H0) * min(1, up))])
                L.append((curve([fork + [0, tw], fork * .5 + a * .5 + [0, -.03 * h * (1 - abs(u))], a], 6), tw * .5, bk if i % 2 else s.far('#54413f', haze), tw * .1))
                if kind == 'bare':
                    for _ in range(9):
                        b = fork + (a - fork) * r.uniform(.35, 1)
                        e = b + np.float32([r.normal(0, .07) + u * .05, -r.uniform(.03, .14)]) * h
                        L.append((curve([b, (b + e) / 2 + r.normal(0, .012, 2) * h, e], 4), tw * .16, bark, .1))
                else:
                    lobes.append((a, W * h * r.uniform(.34, .52) * (.95 if kind == 'birch' else 1)))
            lobes.sort(key=lambda q: q[0][1])
            sq = .5 if kind == 'umbrella' else .78
            for a, R in lobes:
                if kind != 'birch':
                    o = oval(a[0], a[1], R * .84, R * .84 * sq, 14)
                    L.append((o + r.normal(0, R * .07, o.shape), None, cs[3]))
                m = int(190 * min(1.4, max(.35, k)) * (.7 if kind == 'birch' else 1))
                q = r.normal(size=(m, 2))
                q = q / np.linalg.norm(q, axis=1)[:, None] * np.sqrt(r.random(m))[:, None]
                for u, v in q[np.argsort(-q[:, 1] + .5 * r.random(m))]:
                    b, l2 = a + np.float32([u * R, v * R * sq]), leaf * h * r.uniform(.6, 1.25) * max(1, .75 / max(k, .3))
                    an = r.uniform(-.9, .9) + (r.uniform(0, 1.6) if kind == 'birch' else 0)
                    e = np.float32([math.cos(an), math.sin(an)]) * l2 * .6
                    L.append(([b - e, b, b + e], l2 * .15, pick(u * lx * .75 - v * .85 + .1 + r.normal(0, .26)), l2 * .1, l2 * .62))
        s.strokes(L)

    def bough(s, points, kind='larch', w=5, twigs=9, length=70, size=1.0, colour=None, droop=.7, cones=5, seed=None):
        """a branch near by, over the edge of the picture: the limb through points (thick end first), twigs at uneven gaps, some long, some mere stumps, all bent by their weight (droop 0..1).
        kind: larch (gold rosettes, cones), needles (fir), or leaf (small leaves)"""
        r = s.rng(seed)
        c0 = colour or dict(larch='#eea733', needles='#4c7a58', leaf='#6d9a4c')[kind]
        cs = [tone(c0, k) for k in (.45, .12, -.22, -.5)]
        bark, dark = rgb('#6d4d42'), rgb('#33262e')
        b = curve(points, 14)
        s.strokes([(b, w, bark, w * .22), (b + [0, w * .20], w * .42, dark, w * .1), (b - [0, w * .22], w * .22, tone(bark, .5), w * .06)])
        s.strokes([(np.float32([b[i] - [0, w * .3], b[i] + [r.normal(0, w * .3), w * .3]]), .55, dark, .15) for i in r.integers(0, int(len(b) * .8), 26)])
        gap = r.exponential(1, twigs) + .25
        at = .08 + .90 * np.cumsum(gap) / gap.sum()
        T = [(b[int(len(b) * .45):], 1.0)]

        def twig(p, a, l, th, deep):
            q, step = [p], l / 9
            for j in range(9):
                a += (math.pi / 2 - a) * droop * .16 * (1 + j / 5) + r.normal(0, .07)     # it leans down more and more
                q.append(q[-1] + np.float32([math.cos(a), math.sin(a)]) * step)
            q = np.float32(q)
            T.append((q, th))
            if deep:
                for _ in range(int(r.integers(0, 3))):
                    k = int(r.integers(2, 7))
                    twig(q[k], a + r.choice([-1, 1]) * r.uniform(.5, 1.1), l * r.uniform(.25, .5), th * .7, 0)
        for t in at:
            i = min(len(b) - 2, int(t * (len(b) - 1)))
            d = b[i + 1] - b[i]
            a = math.atan2(d[1], d[0])
            a = (a + math.pi) % (2 * math.pi) - math.pi
            a += (1 if abs(a) < math.pi / 2 else -1) * r.uniform(.35, 1.25) * (1 if r.random() < .78 else -1)
            twig(b[i], a, length * size * (1.1 - .55 * t) * min(1.7, r.lognormal(-.25, .55)), 1.3 * size, 1)
        s.strokes([(q, th, mix(bark, dark, .4), th * .35) for q, th in T])
        G = []
        for q, th in T:
            q = spaced(q, 1)
            j = r.uniform(1, 5)
            while j < len(q):
                G.append((q[int(j)], q[min(len(q) - 1, int(j) + 2)] - q[max(0, int(j) - 2)]))
                j += r.uniform(2.4, 7.5) * size * (1 if kind != 'needles' else .45)
        r.shuffle(G)
        L = []
        for p, d in G:
            a = math.atan2(d[1], d[0])
            if kind == 'leaf':
                a += r.choice([-1, 1]) * r.uniform(.4, 1.2)
                l = r.uniform(5, 9) * size
                e = p + np.float32([math.cos(a), math.sin(a)]) * l
                L.append(([p, (p + e) / 2 + [0, -.1 * l], e], .5, cs[int(r.integers(4))], .2, l * .46))
                continue
            n, spread, ln = (int(r.integers(8, 15)), 2.9, r.uniform(4, 8)) if kind == 'larch' else (6, 2.2, r.uniform(4, 6))
            a0 = a + r.choice([-1, 1]) * r.uniform(.6, 1.6)
            for j in range(n):
                q = a0 + (j - (n - 1) / 2) * spread / n + r.normal(0, .1)
                l = ln * size * r.uniform(.7, 1.1)
                e = p + np.float32([math.cos(q) * l, math.sin(q) * l + l * .14])
                v = (math.cos(q) * s.light[0] + math.sin(q) * s.light[1]) * .7 + r.normal(0, .3)
                L.append(([p, (p + e) / 2 + [0, -.05 * l], e], .42 * size, cs[0 if v > .55 else 1 if v > 0 else 2 if v > -.5 else 3], .22 * size, .66 * size))
        s.strokes(L)
        if kind != 'larch':
            return
        L = []
        for i in r.integers(0, len(T), cones):                        # cones sit upright on the twig, scale over scale
            q = T[i][0]
            p, h, a = q[int(r.uniform(.15, .8) * (len(q) - 1))], r.uniform(8.5, 11) * size, r.uniform(-.4, .4)
            ro = lambda u, v: p + np.float32([u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)])
            L.append((curve([ro(u * h, v * h) for u, v in ((0, 0), (-.28, -.2), (-.34, -.45), (-.2, -.85), (0, -1), (.2, -.85), (.34, -.45), (.28, -.2))], 5, True), None, '#5a332b'))
            for row in range(4):
                for u in ((-.55, .35) if row % 2 else (-.9, 0, .7)):
                    x_, y_, k = u * h * (.27 - .045 * row), -h * (.2 + .2 * row), 1.2 * size
                    L.append(([ro(x_ - k, y_ - .3), ro(x_, y_ - k), ro(x_ + k, y_ - .3)], .7 * size, '#b98058' if u < .3 else '#8a5238', .3 * size))
        s.strokes(L)

    def leaf(s, x, y, length, width, angle=-60, colour='#4f8a4c', bend=.15, veins=6, seed=None, vein=None, wave=.03):
        """one leaf seen near, from its stalk at x, y: two halves in different light, the veins spared out"""
        r = s.rng(seed)
        a = math.radians(angle)
        d, n = np.float32([math.cos(a), math.sin(a)]), np.float32([-math.sin(a), math.cos(a)])
        t = np.linspace(0, 1, 22)[:, None]
        rib = np.float32([x, y]) + d * length * t + n * length * bend * np.sin(t * math.pi * .9)
        pr = np.maximum(0, np.sin(math.pi * t ** .72)) ** .85 * width / 2
        e = [rib + n * k * pr * (1 + wave * np.sin(t * 21 + r.uniform(0, 6))) for k in (1, -1)]
        for k, q in zip((1, -1), e):
            s.area(np.concatenate([rib, q[::-1]]), tone(colour, .22 if float(n @ s.light) * k > 0 else -.28), along=angle + k * 38, rough=.16, length=12)
        s.edge(np.concatenate([e[0], e[1][::-1]]), .7)
        vc = vein if vein is not None else tone(colour, .75)
        L = [(rib, .022 * length, vc, .003 * length)]
        for i in range(1, veins + 1):
            j = int(1 + i / (veins + 1.3) * 20)
            j3, j4 = min(21, j + 3), min(21, j + 4)
            for q in e:
                L.append((curve([rib[j], rib[j] * .45 + q[j3] * .55 + d * length * .01, q[j4] * .93 + rib[j4] * .07], 4), .010 * length, vc, .002 * length))
        s.strokes(L)

    def grass(s, shape, colour='#8a9a4a', size=5, dens=1.0, seed=None, others=('#d9a441', '#c7c06a', '#4f6f45'), ground=True):
        """blades standing in a shape, far ones first"""
        r = s.rng(seed)
        if ground:
            s.area(shape, tone(colour, -.12), along=-80, rough=.2)
        p = _f(shape)
        lo, hi = p.min(0), p.max(0)
        n = int(dens * 1.6 * np.prod(hi - lo) / size)
        q = np.stack([r.uniform(lo[0], hi[0], n), r.uniform(lo[1], hi[1], n)], 1)
        q = q[inside(q, p)]
        L = []
        cs = [tone(colour, k) for k in (.35, 0, -.35)] + [rgb(c) for c in others]
        for x, y in q[np.argsort(q[:, 1])]:
            l, b = size * r.uniform(.5, 1.3), r.normal(.12, .28)
            L.append(([[x, y], [x + b * l * .35, y - l * .6], [x + b * l, y - l]], size * .13, cs[int(r.integers(len(cs)))], .1))
        s.strokes(L)

    def reeds(s, x, y, n=14, h=120, spread=50, colour='#b99a4e', lean=.12, plume='#8f6250', seed=None):
        """reed: stalks from the water, long blades that bend and break, plumes"""
        r = s.rng(seed)
        L = []
        for _ in range(n):
            X, H, b, Y = x + r.normal(0, spread / 2), h * r.uniform(.62, 1.1), lean + r.normal(0, .06), y + r.uniform(-.03, .05) * h
            st = curve([[X, Y], [X + b * H * .3, Y - H * .5], [X + b * H, Y - H]], 10)
            L.append((st, h * .013, tone(colour, r.uniform(-.4, .4)), h * .004))
            for _ in range(int(r.integers(3, 6))):
                a = st[int(r.uniform(.15, .8) * (len(st) - 1))]
                sd, l = 1 if r.random() < .5 + lean else -1, H * r.uniform(.25, .5)
                e = [a, a + [sd * l * .35, -l * .5], a + [sd * l * .85, -l * r.uniform(-.05, .6)]]
                L.append((curve(e, 7), h * .004, tone(mix(colour, '#6f8a4c', r.random() * .7), r.uniform(-.45, .35)), .1, h * .024))
            for j in range(26 if r.random() < .7 else 0):
                a = st[-1] + (st[-1] - st[-3]) / 54 * j
                q = np.float32([r.uniform(-.2, 1) * (1 if b > 0 else -1), r.uniform(-.55, .5)]) * h * .06 * (1 - j / 34)
                L.append(([a, a + q * .5, a + q], .35, tone(plume, r.uniform(-.3, .5)), .15, h * .009))
        s.strokes(L)

    ROCKS = dict(serpentine=('#b7c69c', '#64937c', '#24433f'), radiolarite=('#e6a387', '#c65a3b', '#582a2e'), granite=('#f1eadb', '#bdbab6', '#626872'), gneiss=('#dacdb2', '#a59c90', '#55575f'),
                 marble=('#f8f0de', '#e0d5b9', '#a7aba9'), slate=('#a8bcc6', '#6c8297', '#2d3b50'), ochre=('#ecd89a', '#d4a159', '#7d6b4b'), basalt=('#8f9097', '#555865', '#23263a'), brick=('#e2a184', '#bf6a4c', '#5f3436'))

    def stone(s, kind, x, y, rx, ry, turn=0, seed=None, angular=3.2, shadow=True, colours=None):
        """one stone lying flat: its own outline, faces, veins and grain. kinds: Sheet.ROCKS; angular 2 round .. 5 blocky; or colours=(light, mid, dark)"""
        r, px = s.rng(seed), s.px
        sd = int(r.integers(1 << 30))
        X_, Y_ = rx * px, ry * px
        R = int(max(X_, Y_) * 1.35) + 4
        n = 2 * R + 1
        Y, X = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        xr, yr = (X * c + Y * q) / X_, (-X * q + Y * c) / Y_
        w = [(r.normal(0, .10 / k ** .8), r.uniform(0, 6.3)) for k in range(1, 6)]
        wob = lambda t: 1 + sum(a * np.cos((k + 1) * t + b) for k, (a, b) in enumerate(w))
        rad = (np.abs(xr) ** angular + np.abs(yr) ** angular) ** (1 / angular) / wob(np.arctan2(yr, xr))
        m = np.clip((1 - rad) * max(1.2, min(X_, Y_)) + .5, 0, 1)
        big = noise(n, n, max(3, X_ * .55), sd + 1, 2)
        z = np.sqrt(np.clip(1 - np.clip(rad, 0, 1) ** 2.6, 0, 1)) * (1 + .10 * big)
        gy, gx = np.gradient(z * min(X_, Y_) * .60)
        l = (-(gx * s.light[0] + gy * s.light[1] * .65) + .56) / np.sqrt(gx * gx + gy * gy + 1) + (.10 if rx < 20 else .055) * big
        if rx > 7:
            l = l + .05 * noise(n, n, (max(1, .7 * px), X_ * .12 + 2), sd + 2)
        A, B, C = (to_lab(rgb(k)) for k in (colours or s.ROCKS[kind]))
        f = lambda a, b: np.clip((l - a) / (b - a), 0, 1)[..., None]
        Q = A * f(.62, .80) + (1 - f(.62, .80)) * (B * f(.24, .44) + (1 - f(.24, .44)) * C)
        if rx > 3 and kind in ('gneiss', 'slate', 'marble', 'ochre', 'brick'):
            b = np.sin((yr * r.uniform(5, 9) + 1.6 * big + .8 * xr * r.uniform(-1, 1)) * math.pi)
            Q[..., 0] -= (b > .55) * (.09 if kind != 'marble' else .05)
        if kind == 'granite':
            a, b = noise(n, n, max(.9, X_ * .022, .30 * px), sd + 4), noise(n, n, max(1, X_ * .034, .4 * px), sd + 5)
            Q[a > .74] = to_lab(rgb('#33384c'))
            Q[(b > .82) & (a < .5)] = to_lab(rgb('#bdb799'))
            Q[b < -.85] = Q[b < -.85] * .4 + to_lab(rgb('#fdf6e6')) * .6
        if kind == 'basalt':
            Q[noise(n, n, max(.9, .5 * px), sd + 4) > 1.0] = to_lab(rgb('#1b1e30'))
        if kind in ('serpentine', 'radiolarite') and rx > 2.7:
            red, main = kind == 'radiolarite', r.uniform(-.25, .25)
            for j in range(6 if rx > 20 else 2):
                a = r.uniform(-1, 1)
                t = r.uniform(-1.1, 1.1) + .8 * j if j > 1 else a * 2.2 + .8 * j
                if red:
                    t = main + (r.normal(0, .11) if j < 4 else 1.58)
                    a = -1.1 + .62 * j + r.normal(0, .12) if j < 4 else a
                u = np.abs(xr * math.sin(t) + yr * math.cos(t) - a * .6 + .07 * big + .03 * noise(n, n, max(2, X_ * .1), sd + 30 + j))
                wd = ((.034 if j == 1 else .010) if red else (.022 if j < 1 else .010)) * (1 + .8 * noise(n, n, X_ * .3 + 2, sd + 50 + j))
                v = np.clip((wd - u) * X_ / 1.2, 0, 1)[..., None]
                Q = Q * (1 - .86 * v) + v * to_lab(rgb('#f7eeda')) * .86
            if not red:
                Q[..., 0] -= .13 * (noise(n, n, (X_ * .09 + 2, X_ * .16 + 2), sd + 8, 3) > .38)
        ox, oy = int(x * px) - R, int(y * px) - R
        mm = s.mask((m, ox / px, oy / px))
        if mm is None:
            return
        if shadow:
            k = -s.light * np.float32([rx * .26, ry * .24])
            s.shadow((m, ox / px, oy / px), max(1.2, rx * .10), .85, toward=k + np.sign(k) * .3)
        T = s.ink(from_lab(Q))
        if rx > 4.5:
            T = np.where(T > .05, T + (.09 * noise(n, n, (max(1, .87 * px), X_ * .10 + px), sd + 12))[..., None], T)
        cx, cy = mm[0] - ox, mm[1] - oy
        s.lay(mm, _f(np.clip(T, 0, 1)[cy:cy + mm[2].shape[0], cx:cx + mm[2].shape[1]]))
        if rx > 3.5:
            t = np.linspace(0, 2 * math.pi, 90 if rx > 20 else 30, endpoint=False)
            ca, sa = np.cos(t), np.sin(t)
            a = wob(t) / (np.abs(ca) ** angular + np.abs(sa) ** angular) ** (1 / angular)
            u, v = a * ca * rx, a * sa * ry
            s.edge(np.stack([x + u * c - v * q, y + u * q + v * c], 1), min(1.1, .28 + rx / 65), '#232941', sd)

    def ground(s, shape, colour='#d3bb95', grit=1.0, seed=None, along=0):
        """sand, earth, gravel from afar: soft patches and grit"""
        r = s.rng(seed)
        sd = int(r.integers(1 << 30))
        m = s.mask(shape)
        h, w = m[2].shape
        n = noise(h, w, (9 * s.px, 40 * s.px), sd, 4)
        s.area(shape, mix(tone(colour, .22), tone(colour, -.25), np.clip(.45 + .33 * n, 0, 1)), along=along, rough=.08, seed=sd)
        ys, xs = np.nonzero(m[2] > .9)
        if not len(ys):
            return
        k = r.integers(0, len(ys), int(grit * len(ys) / s.px ** 2 / 46))
        cs = [tone(colour, v) for v in (-.75, -.5, .6, .35)]
        L = []
        for i, t in zip(k, (ys[k] - ys.min()) / max(1, np.ptp(ys))):
            x, y, q = (xs[i] + m[0]) / s.px, (ys[i] + m[1]) / s.px, r.uniform(.33, .85) * (.6 + .7 * t)
            L.append((np.float32([[x - q * 1.4, y], [x - q * .2, y - q * .8], [x + q * 1.3, y - q * .1], [x + q * .2, y + q * .7]]), None, cs[int(r.integers(4))]))
        s.strokes(L)

    def stones(s, shape, size=(3, 10), dens=1.0, kinds=('gneiss', 'gneiss', 'granite', 'slate', 'marble', 'gneiss', 'serpentine', 'radiolarite', 'ochre', 'slate', 'granite'), keep=(), flat=(.62, .96), seed=None):
        """gravel in a shape: small and flat far off (top), larger near. keep = [(x, y, rx, ry)] places left quiet; dens 1 = it lies close"""
        r = s.rng(seed)
        p = _f(shape)
        lo, hi = p.min(0), p.max(0)
        nz = noise(int(hi[1] - lo[1]) + 9, int(hi[0] - lo[0]) + 9, (9, 40), int(r.integers(1 << 30)), 3)
        L, area, goal = [], 0, dens * .95 * float(np.prod(hi - lo))
        while area < goal:
            x, y = r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1])
            t = (y - lo[1]) / max(1, hi[1] - lo[1])
            q = (size[0] + (size[1] - size[0]) * t) * min(1.9, max(.32, r.lognormal(-.35, .48)))
            area += q * q * 2.2
            if r.random() > .62 + .5 * nz[int(y - lo[1]), int(x - lo[0])] and dens < 1.4:
                continue
            if any(((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1 for a, b, c, d in keep) and q > 3.6:
                continue
            L.append((y, x, q, t))
        L = [q for q, k in zip(L, inside([(b, a) for a, b, _, _ in L], p)) if k] if L else L
        for y, x, q, t in sorted(L):
            s.stone(kinds[int(r.integers(len(kinds)))], x, y, q, q * r.uniform(.5, .8) * (flat[0] + (flat[1] - flat[0]) * t), r.normal(0, 12), int(r.integers(1 << 30)), r.uniform(2, 3.3))

    # ------------------------------------------------ water
    def mirror(s, y, y1, x0=0, x1=None, tint='#7eb4c9', still=1.0, depth=.30, squash=1.0, seed=None):
        """still water from y (its far shore) down to y1: what stands above y turned over, pulled apart by small waves that grow towards us"""
        x1, px = s.w if x1 is None else x1, s.px
        sd = int(s.rng(seed).integers(1 << 30))
        a, b, X0, X1 = int(round(y * px)), min(s.H, int(round(y1 * px))), int(x0 * px), int(x1 * px)
        n, w = b - a, X1 - X0
        Y, X = np.mgrid[0:n, 0:w].astype(np.float32)
        t = Y / n
        ph = np.cumsum(1 / (px * (1 + 6.7 * np.linspace(0, 1, n))))[:, None] * 2 * math.pi
        na, nb = noise(n, w, (8.7 * px, 50 * px), sd, 2), noise(n, w, (13 * px, 87 * px), sd + 1, 2)
        wave = np.sin(ph + 2.6 * na) + .6 * np.sin(ph * .61 + 3.1 * nb + 1)
        dy = px * (.4 + 5 * t ** 1.2) * wave * .55 * still * np.clip(.65 + .6 * nb, .15, 1.6)
        dx = px * (.33 + 1.7 * t) * np.cos(ph + 2.6 * na) * .7 * still
        sy = np.abs(a - 1 - (Y * squash + dy))
        R = cv2.remap(s.seen(s.C[:a, X0:X1]), _f(X + dx), _f(np.clip(sy, 0, a - 1)), 1, borderMode=cv2.BORDER_REPLICATE)
        R = cv2.GaussianBlur(R, (0, 0), sigmaX=max(.4, .35 * px), sigmaY=max(.5, .95 * px))
        q, tn = to_lab(R), to_lab(s.dusk(rgb(tint)) if s.night else rgb(tint))
        k = np.clip(depth * (.6 + .9 * t) + .06 * wave, 0, .9)[..., None]     # colours sink into the water before they are set in ink: two or three inks, no confetti
        q = q * (1 - k) + tn * k
        q[..., 1:] *= .86
        q[..., 0] = q[..., 0] * .97 + .035 * np.clip(noise(n, w, (.9 * px, 16 * px), sd + 4, 2) + .5 * noise(n, w, (3 * px, 60 * px), sd + 5, 2), -1.5, 1.5) * (.3 + .7 * t)
        s.lay((X0, a, np.ones((n, w), np.float32)), s.ink(from_lab(q), True))

    def shallows(s, draw, y0, y1, tint='#8dbfc8', clear=.9, seed=None, foam=True):
        """clear water over a bottom: draw(t) draws ground and stones on an empty sheet of the same size; it is seen through the water from y0 (not yet) to the edge y1 (a number or a function of x), and dry beyond it"""
        t_ = s.child(s.w, s.h)
        draw(t_)
        px, w = s.px, s.W
        sd = int(s.rng(seed).integers(1 << 30))
        edge = np.vectorize(y1 if callable(y1) else lambda x: y1, otypes=[np.float32])
        a = int(y0 * px)
        h = s.H - a
        Y, X = np.mgrid[a:s.H, 0:w].astype(np.float32)
        ln = edge(np.arange(w) / px)[None] * px
        d = ln - Y
        t = np.clip(1 - d / np.maximum(ln - y0 * px, 1), 0, 1)
        p = 2 * math.pi * Y / (px * (8.7 + 7.3 * t)) + 3 * noise(h, w, (13 * px, 60 * px), sd, 2)
        bot = s.seen(t_.C)
        b = cv2.remap(bot, _f(X + px * (.5 + 2 * (1 - t)) * np.sin(p)), _f(Y + px * (.3 + 1.3 * (1 - t)) * np.sin(p * .7 + 1)), 1, borderMode=cv2.BORDER_REPLICATE)
        u, v = noise(h, w, (5.7 * px, 15 * px), sd + 3, 2), noise(h, w, (5.7 * px, 15 * px), sd + 4, 2)
        net = np.clip(1 - np.minimum(np.abs(u), np.abs(v)) * 9 * (.6 + .8 * (1 - t)), 0, 1) * np.clip(d / (20 * px), 0, 1)
        k = (.24 + .34 * (1 - t))[..., None]
        q = to_lab(b) * (1 - k) + to_lab(s.dusk(rgb(tint)) if s.night else rgb(tint)) * k
        q[..., 0] += .10 * net * (.4 if s.night else 1)
        f = np.clip((t - .10) / .62, 0, 1)
        f = f * f * (3 - 2 * f) * clear
        f = np.clip(f + .5 * np.sin(p) * f * (1 - f), 0, 1)[..., None]
        R = s.C[a:]
        wet = s.ink(from_lab(to_lab(s.seen(R)) * (1 - f) + q * f), True)
        z = np.clip(1 + d / (15 * px), 0, 1)
        g = to_lab(bot[a:])
        g[..., 0] -= .09 * z
        dry = np.where((z > 0)[..., None], s.ink(from_lab(g), True), t_.C[a:])
        R[:] = np.where((d > 0)[..., None], wet, dry)
        if not foam:
            return
        r = np.random.default_rng(sd)
        xs = np.arange(-4, s.w + 5, 3.)
        at = lambda x: edge(np.clip(x, 0, s.w))
        e = np.stack([xs, at(xs)], 1).astype(np.float32)
        q1, q2 = (np.interp(xs, np.linspace(0, s.w, 14), r.random(14) ** 1.6) for _ in range(2))
        s.area(np.concatenate([e + [0, .3], (e + np.stack([0 * xs, 1 + 1.4 * q1], 1))[::-1]]), '#33415a', rough=0, over=True)
        s.area(np.concatenate([e - np.stack([0 * xs, .5 + 2 * q2], 1), e[::-1]]), '#fdf6e6', rough=0)
        for j, off in enumerate((9, 20, 35)):
            for x in np.arange(0, s.w, 43.):
                if r.random() < .62:
                    xx = np.linspace(x + r.uniform(0, 20), x + r.uniform(45, 80), 9)
                    s.line(np.stack([xx, at(xx) - off + 1.7 * np.sin(xx / 20 + j) + r.normal(0, .4, 9)], 1), .27, '#eef3e8', .2, r.uniform(.8, 1.5))

    def water(s, shape, colour='#5f9db8', seed=None, wind=.5, glitter='#eef3e6', dark=None):
        """open water with waves: short dark and light strokes, close and thin at its far edge, long and wide near us"""
        r = s.rng(seed)
        m = s.mask(shape)
        y0, H = m[1] / s.px, m[2].shape[0] / s.px
        s.area(shape, lambda X, Y: mix(tone(colour, .25), tone(colour, -.18), np.clip((Y - y0) / H, 0, 1)), along=0, length=30, rough=.10)
        ys, xs = np.nonzero(m[2] > .95)
        if not len(ys):
            return
        k = np.sort(r.integers(0, len(ys), int(len(ys) / s.px ** 2 / 26 * (.4 + wind))))
        cs = glitter, tone(colour, .4), tone(colour, -.4) if dark is None else dark
        L = []
        for i in k:
            t = ys[i] / s.px / H
            if r.random() < .55 * t:
                continue
            x, y, l = (xs[i] + m[0]) / s.px, ys[i] / s.px + y0, (2 + 15 * t) * r.uniform(.6, 1.5)
            b, u = .06 * l * (.4 + wind), r.random()
            L.append((curve([[x - l / 2, y], [x - l / 6, y - b], [x + l / 5, y + b * .4], [x + l / 2, y - b * .3]], 4), .1, cs[0 if u > .86 else 1 if u > .55 else 2], .1, .35 + 1.3 * t))
        s.strokes(L)

    def rings(s, x, y, r, n=3, flat=.17, light='#f4f4e8', dark='#2f5f8a'):
        """rings where something has touched the water"""
        L = []
        for i in range(n):
            q, a = r * (1 - .36 * i), np.linspace(0, 2 * math.pi, 40)
            p = np.stack([x + q * np.cos(a), y + q * flat * np.sin(a)], 1)
            k = (1 - .2 * i) * min(1.2, .5 + r / 30)
            L += [(p[2:19], .2, light, .2, 1.4 * k), (p[21:38], .2, light, .2, .8 * k), (p[22:37] + [0, min(1, r / 20)], .2, dark, .2, .85 * k)]
        s.strokes(L)

    def reflect(s, draw, x, y, w, h, foot, strength=.8, tint='#7eb4c9', limit=None, seed=None):
        """draw(t) draws a thing on a sheet of w x h with its foot at y = foot; here it is turned over in the water under (x, y + foot)"""
        t = s.child(w, h)
        draw(t)
        px, n, W = s.px, int(foot * s.px), t.W
        sd = int(s.rng(seed).integers(1 << 30))
        Y, X = np.mgrid[0:n, 0:W].astype(np.float32)
        q = Y / n
        ph = 2 * math.pi * Y / (px * (4.3 + 5.3 * q)) + 3 * noise(n, W, (10 * px, 40 * px), sd)
        sx, sy = _f(X + 1.6 * px * np.sin(ph) * (.4 + q)), _f(n - 1 - Y * 1.02 + px * np.sin(ph + 1))
        R, a = cv2.remap(t.seen(), sx, sy, 1), cv2.remap(t.A, sx, sy, 1)
        a = a * strength * (1 - .45 * q) * np.clip(1.15 + .7 * np.sin(ph + .6) - .55 * q, 0, 1)
        if limit is not None:
            a = a * (Y / px + y + foot < np.float32([limit(x + i / px) for i in range(W)])[None] - 2)
        c = s.ink(mix(R, s.dusk(rgb(tint)) if s.night else tint, .28 + .2 * q), True)
        m = s.mask((_f(a), x, y + foot))
        if m:
            cx, cy = m[0] - int(round(x * px)), m[1] - int(round((y + foot) * px))
            s.lay(m, _f(c[cy:cy + m[2].shape[0], cx:cx + m[2].shape[1]]))

    # ------------------------------------------------ what people build
    def wall(s, shape, kind='plaster', colour='#ecdcc0', size=8, seed=None, joint=None, along=80):
        """plaster, brick, slabs, tiles (azulejos), planks, cobbles; size = height of one course in points. Lay it on a slanted plane with onto()"""
        r = s.rng(seed)
        sd = int(r.integers(1 << 30))
        if kind == 'plaster':
            m = s.mask(shape)
            n = noise(*m[2].shape, (22 * s.px, 14 * s.px), sd, 4)
            s.area(shape, mix(tone(colour, .15), tone(colour, -.22), np.clip(.35 + .4 * n, 0, 1)), along=along, mark=1.3, length=20, rough=.10)
            return
        dark = tone(colour, -.6) if joint is None else joint
        s.area(shape, tone(colour, -.45) if joint is None else joint, along=along, rough=.1)
        p = _f(shape)
        (ax, ay), (bx, by) = p.min(0), p.max(0)
        cs = [tone(colour, k) for k in np.linspace(-.5, .45, 20)]
        L, row, y = [], 0, ay
        while y < by:
            hh = size * (r.uniform(.75, 1.25) if kind == 'slabs' else 1)
            x = ax - (size * r.uniform(0, 1.5) if kind not in ('tiles', 'brick') else 0) - (size * 1.2 if kind == 'brick' and row % 2 else 0)
            while x < bx:
                ww = dict(brick=size * 2.4, tiles=size, planks=size * r.uniform(8, 22), cobbles=size * r.uniform(.8, 1.35)).get(kind, size * r.uniform(1.2, 3))
                g = size * dict(tiles=.05, cobbles=.10, planks=.06).get(kind, .09)
                a, b = max(x, ax), min(x + ww, bx)
                if b - a > 3 * g and inside([[(a + b) / 2, min(y + hh / 2, by - .01)]], p)[0]:
                    v = r.normal(0, .06 if kind == 'tiles' else .20)
                    o = np.float32([[a + g, y + g], [b - g, y + g], [b - g, y + hh - g], [a + g, y + hh - g]])
                    if kind == 'cobbles':
                        o = curve(o + r.normal(0, size * .04, (4, 2)), 3, True)
                    elif kind in ('brick', 'slabs'):
                        o = o + r.normal(0, size * .03, (4, 2))
                    L.append((o, None, cs[int(np.clip((v + .5) / .95 * 19, 0, 19))]))
                    if kind == 'tiles':                              # four tiles make one rosette
                        i = int(round((x - ax) / size)) % 2
                        cx, cy, fx, fy = x + (0 if i else size), y + (0 if row % 2 else size), 1 if i else -1, 1 if row % 2 else -1
                        t = np.linspace(0, math.pi / 2, 7)
                        for q, wd in ((.72, .16), (.36, .12)):
                            L.append((np.stack([cx + fx * size * q * np.cos(t), cy + fy * size * q * np.sin(t)], 1), size * wd, dark, None, size * wd * 1.3))
                        L.append(([[cx + fx * size * .1, cy + fy * size * .1], [cx + fx * size * .85, cy + fy * size * .85]], size * .2, dark, size * .05))
                    elif kind == 'planks':
                        for _ in range(2):
                            q = y + hh * r.uniform(.2, .8)
                            L.append(([[a + ww * .05, q], [(a + b) / 2, q + r.normal(0, hh * .06)], [b - ww * .05, q]], .15, tone(colour, -.35), .1, hh * .07))
                    else:
                        L.append(([[a + 2.5 * g, y + 2 * g], [b - 3.5 * g, y + 2 * g]], size * .06, tone(colour, .5), size * .02))
                x += ww
            y += hh
            row += 1
        s.strokes(L)

    def window(s, x, y, w, h, frame='#f3ead6', glass='#5b7f98', trim=None, bars=(2, 3), shutters=None, lit=None, balcony=None, curtain=None, sill=True, arch=0, seed=None):
        """one window or glazed door seen from the front: x, y its upper left corner. trim: colour of the stone round it; shutters, balcony: their colour; lit: after dark a warm room (True, or its chance 0..1)"""
        r = s.rng(seed)
        lit = s.night and r.random() < (.45 if lit is None else float(lit))
        o = box(x, y, w, h)
        if arch:
            a = np.linspace(0, math.pi, 14)
            o = np.concatenate([[[x + w, y + h], [x, y + h]], np.stack([x + w / 2 - w / 2 * np.cos(a), y + w * arch * (1 - np.sin(a))], 1)]).astype(np.float32)
        t, i, c = w * .16, w * .07, np.float32([x + w / 2, y + h / 2])
        if trim is not None:
            s.area(c + (o - c) * np.float32([(w + 2 * t) / w, (h + 2 * t) / h]), trim, along=85, rough=.08)
            s.strokes([([[x + w + t, y - t], [x + w + t, y + h + t]], w * .05, tone(trim, -.6), None)])
        s.area(o, tone(glass, -.75), rough=.05)
        g = c + (o - c) * np.float32([(w - 2 * i) / w, (h - 2 * i) / h])
        v = r.uniform(0, 6)
        if lit:
            s.area(g, lambda X, Y: mix('#ffe9a0', '#f0a040', np.clip((Y - y) / h, 0, 1)), along=80, rough=.08, glow=True)
        else:
            s.area(g, lambda X, Y: mix(tone(glass, .25), tone(glass, -.55), np.clip((Y - y) / h * 1.2 + .15 * np.sin(X / w * 5 + v), 0, 1)), along=-60, rough=.10)
        if curtain if curtain is not None else r.random() < .4:
            for sd in (1, -1):
                k, a = r.uniform(.18, .34) * w * sd, x + i if sd > 0 else x + w - i
                s.area(np.float32([[a, y + h * .06], [a + k * 1.3, y + h * .06], [a + k * .8, y + h * .55], [a + k, y + h * .94], [a, y + h * .94]]), '#fff1c8' if lit else '#f1ead9', along=88, rough=.2, glow=bool(lit))
        L = [([[x + w * k / bars[0], y + h * .02], [x + w * k / bars[0], y + h]], w * .055, frame, None) for k in range(1, bars[0])]
        L += [([[x, y + h * k / bars[1]], [x + w, y + h * k / bars[1]]], w * .04, frame, None) for k in range(1, bars[1])]
        s.strokes(L + [(np.concatenate([o, o[:1]]), w * .08, frame, None)])
        if shutters is not None:
            for a in (x - w * .5 - i, x + w + i):
                s.area(box(a, y, w * .5, h), shutters, along=88, rough=.08)
                s.strokes([([[a + w * .05, yy], [a + w * .45, yy]], h * .012, tone(shutters, -.45), None) for yy in np.arange(y + h * .06, y + h * .97, h * .05)])
        if balcony is not None:
            b, yy, hh = w * .34, y + h, h * .36
            s.area(box(x - b, yy, w + 2 * b, h * .05), '#d9d0bd' if trim is None else trim, rough=.06)
            s.area(box(x - b, yy + h * .05, w + 2 * b, h * .05), '#4c5268', over=True, strength=.8, rough=.1)
            L = [([[q, yy - hh], [q, yy]], w * .030, balcony, None) for q in np.linspace(x - b, x + w + b, 14)]
            L += [([[x - b, yy - hh], [x + w + b, yy - hh]], w * .065, balcony, None), ([[x - b, yy - h * .02], [x + w + b, yy - h * .02]], w * .05, balcony, None)]
            s.strokes(L)
        elif sill:
            s.area(box(x - t * 1.2, y + h, w + 2.4 * t, h * .035 + .3), frame if trim is None else trim, rough=.05)
            s.area(box(x - t, y + h * 1.035 + .3, w + 2 * t, h * .03), '#5a6075', rough=.05, over=True, strength=.8)

    def front(s, quad, floors=3, cols=3, colour='#efdcb8', kind='plaster', trim='#f3ead6', shutters=None, balcony='#2c3a44', door='#2f5d56', glass='#5b7f98', seed=None, roof='#c0674a', lit=None, size=6, shade=0):
        """a house front on four corners (upper left, upper right, lower right, lower left), so it stands in perspective: floors, columns of windows, balconies, a door, cornice, tiles on top. shade: how far it lies in the shade"""
        q = _f(quad)
        sd = int(s.rng(seed).integers(1 << 30))
        r = np.random.default_rng(sd)
        H, W = floors * 44 + 10, cols * 30 + 10
        dim = lambda c: None if c is None else tone(c, -shade) if shade else c
        colour, trim, shutters, door, glass, roof = map(dim, (colour, trim, shutters, door, glass, roof))
        dc = int(r.integers(cols))
        bals = [balcony is not None and r.random() < .75 for _ in range(floors)]

        def draw(t):
            t.wall(box(0, 0, W, H), kind, colour, size, seed=sd)
            t.area(box(0, 0, W, 5), trim, rough=.06)
            t.area(box(0, 5, W, 1.8), '#565d74', over=True, strength=.75, rough=.1)
            t.area(box(0, H - 5, W, 5), tone(trim, -.3), rough=.12)
            cw = W / cols
            for f in range(floors):
                y, bal = 10 + f * 44, bals[f]
                for c in range(cols):
                    x = cw * (c + .5)
                    if f == floors - 1:
                        w = min(15, cw * .5)
                        if c != dc:
                            t.window(x - w / 2, y + 8, w, 19, trim, glass, trim, (2, 2), shutters, lit, seed=sd + c)
                            continue
                        t.area(box(x - w / 2 - 2, y + 3, w + 4, H - y - 3), trim, rough=.06)
                        t.area(box(x - w / 2, y + 5, w, H - y - 5), door, along=88, rough=.12)
                        for k in (0, 1):
                            for j in (0, 1):
                                t.line(box(x - w / 2 + 1.4 + k * w / 2, y + 12 + j * 12, w / 2 - 2.8, 9), .5, tone(door, -.5), smooth=False, closed=True)
                        t.line([[x, y + 9], [x, H]], .5, tone(door, -.7))
                        t.area(box(x - w / 2 + 1, y + 6, w - 2, 4), glass, rough=.05)
                    else:
                        w = min(12.5, cw * .42)
                        t.window(x - w / 2, y + 7, w, 26 if bal else 21, trim, glass, trim, (2, 4), None if bal else shutters, lit, balcony if bal else None, seed=sd + 50 + f * 9 + c)
        s.onto(q, draw, W, H)
        if roof is not None:
            k, k2 = np.linalg.norm(q[0] - q[3]) / H, np.linalg.norm(q[1] - q[2]) / H
            a, b = q[0], q[1]
            n = max(4, int(np.linalg.norm(b - a) / (2.2 * (k + k2) + .5)))
            w = np.linalg.norm(b - a) / n * .62
            s.strokes([([a, b], 5 * k, tone(roof, -.35), 5 * k2)] + [([a + (b - a) * (i + .5) / n + [0, -1.5 * k], a + (b - a) * (i + .5) / n + [0, 2.2 * k]], w, tone(roof, float(r.normal(.1, .2))), None) for i in range(n)])

    def house(s, x, y, w, wall='#f8f0de', roof='#8d8a92', wood='#7d3f2e', floors=2, side=.6, gate=True, seed=None, trim='#c0563c', slabs=True, lit=None):
        """a house standing free, gable towards us and one side: x, y its lower left corner, w both sides together"""
        r = s.rng(seed)
        u, g = w / 100, 100 / (1 + side)                             # g: width of the gable
        eave = 17 * floors + 5
        top = eave + g * .30
        P = lambda *q: np.float32([[x + a * u, y - b * u] for a, b in q])
        shade_ = tone(wall, -.32)
        s.area(P((g, 0), (100, 1), (100, eave - 2), (g, eave)), shade_, along=88)
        s.area(P((0, 0), (g, 0), (g, eave), (g / 2, top), (0, eave)), wall, along=80, rough=.08)
        s.strokes([(P((a, b), (a + 4, b + .5)), .3 * u ** .5, tone(wall, -.16), .15) for a, b in zip(r.uniform(3, g - 6, 22), r.uniform(2, eave, 22))])
        s.area(P((g / 2, top + 5), (94, top + 2), (105, eave - 3), (g + 1, eave - 2)), roof, along=20)
        L = []
        for row in range(6 if slabs else 0):
            t = (row + .5) / 6
            a, b, c = np.float32([g / 2 + t * g / 2, top + 4 - t * (top - eave + 5)]), np.float32([94 + t * 10.5, top + 1.6 - t * (top - eave + 4)]), 0
            while c < 1:
                d = r.uniform(.05, .12)
                L.append((P(a + (b - a) * (c + .008), a + (b - a) * min(1, c + d - .006)), r.uniform(.045, .08) * (top - eave + 8) * u * 2, tone(roof, float(r.normal(.05, .28))), None))
                c += d
        s.strokes(L)
        s.area(P((-5, eave - 2), (g / 2, top + 5), (g + 4, eave - 2), (g + 4, eave - 4.6), (g / 2, top + 1.6), (-5, eave - 4.8)), wood, rough=.1)
        s.area(P((78, top), (84, top - .3), (84, top + 11), (78, top + 11.3)), wall)
        s.area(P((84, top - .3), (86, top + .5), (86, top + 11.2), (84, top + 11)), shade_)
        s.area(P((76.6, top + 11), (87.4, top + 11), (87.4, top + 13), (76.6, top + 13.2)), wood)
        if gate:
            m = g * .48
            o = [(m - g * .11, 0)] + [(m + g * .11 * math.cos(q), 9 + g * .11 * math.sin(q)) for q in np.linspace(math.pi, 0, 12)] + [(m + g * .11, 0)]
            s.area(P(*[(m + (p - m) * 1.3, q * 1.13) for p, q in o]), tone(trim, .35))
            s.area(P(*o), wood, along=90, rough=.2)
            s.strokes([(P((p, .5), (p, 14)), .5 * u, tone(wood, -.6), None) for p in (m - g * .05, m, m + g * .05)])

        def win(a, b, k, sh):
            W_, H_ = 5.4 * k * u, 7.6 * k * u
            s.window(x + a * u - W_ / 2, y - b * u - H_ * .6, W_, H_, trim='#fdf6e6' if not sh else tone(wall, -.2), bars=(2, 2), lit=lit, curtain=False, sill=False, seed=int(r.integers(1 << 30)))
            s.area(P((a - 3.6 * k, b - 5.2 * k), (a + 3.6 * k, b - 5.2 * k), (a + 3.6 * k, b - 3.4 * k), (a - 3.6 * k, b - 3.4 * k)), trim, rough=.2)
        for f in range(floors):
            for a in ((.17, .80) if f == 0 and gate else (.18, .48, .78)):
                win(g * a, 11 + f * 17, 1, 0)
            for a in (.3, .7):
                win(g + (100 - g) * a, 11.5 + f * 16, .95, 1)
        win(g / 2, eave + g * .10, .7, 0)
        s.strokes([(P((g, 0), (g, eave)), .5 * u, tone(wall, -.6), None), (P((-1, 0), (101, .6)), 1.3 * u, '#4b5a3c', None)])

    def bird(s, photo, x, y, w, water=False, **k):
        """a bird after its cut-out photograph; x, y = the middle of its foot or waterline. water: its picture in the water and the line it swims on"""
        a = cutout(photo) if isinstance(photo, str) else photo
        h = w * a.shape[0] / a.shape[1]
        k.setdefault('detail', max(.5, min(1.0, w / 130)))
        if water:
            s.reflect(lambda t: t.after(a, 6, 4, w, **k), x - w / 2 - 6, y - h - 4, w + 12, h + 8, h + 4, .8)
        s.after(a, x - w / 2, y - h, w, **k)
        if water:
            q = np.linspace(-1, 1, 13)
            s.line(np.stack([x + q * w * .40, y + .4 + .6 * np.sin(q * 9)], 1), .4, '#263c5c', .3, 1.1, over=True)
            for sd in (-1, 1):
                s.line([[x + sd * w * .36, y + 2.4], [x + sd * w * .62, y + 5.6], [x + sd * w * .95, y + 10]], .35, '#f4f4e8', .2, 1.3)

    def _figure(s, p, o, m, rough, edge):
        """one part with its relief: the light in seven tones with a drawn border, the grain along the thread, the outline only where it is dark"""
        r, n, (x0, y0, a) = p['relief'], p.get('name', ''), m
        h, w = a.shape
        X, Y = np.meshgrid((np.arange(w) + x0 + .5) / s.px, (np.arange(h) + y0 + .5) / s.px)
        T, c, way = r.at(p['outline'], X, Y, p['colour'])
        g = s.grain(m, way, .7, 5, None) * (.05 if n in FLESH else .11)
        size = float(np.linalg.norm(np.ptp(o, 0)))
        k = np.interp(T + g * min(1, size / 30), *TREADS)
        s.area(o, tones(c, k), along=way, mark=.6 if n == 'hair' else .7, length=9 if n == 'hair' else 6, rough=rough * (.55 if n in FLESH else 1.25))
        q = min(1.0, .25 + size / 90)
        if edge and size > 6:
            e = spaced(np.concatenate([o, o[:1]]), 2.)
            i = lambda z, v: z[np.clip((v[:, 1] * s.px - y0).astype(int), 0, h - 1), np.clip((v[:, 0] * s.px - x0).astype(int), 0, w - 1)]
            d = np.gradient(e, axis=0)
            d = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(1e-4, np.linalg.norm(d, axis=1))[:, None] * 1.6
            d *= 1 if np.sum(e[:-1, 0] * e[1:, 1] - e[1:, 0] * e[:-1, 1]) > 0 else -1
            t = i(T, e + d)
            L = []
            for j in range(0, len(e) - 1, 4):                       # lost on the side of the light, firm in the shade
                v = float(t[j:j + 5].mean())
                if v < .06:
                    wd = edge * q * (.45 + .75 * min(1, -v + .1))
                    L.append((e[j:j + 5], wd, tone(p['colour'], -.92 if v < -.3 else -.7), wd * .8, wd))
            s.strokes(L, over=True)
        L = []
        for l, t, wd, col in r.seams(p['outline']):
            wd = max(.3, wd)
            L.append((l, wd * .8, tone(p['colour'] if col is None else col, t), wd * .5, wd))
        s.strokes(L)
        for x, y, z, col in r.dots(p['outline']):
            s.area(oval(x, y, max(.6, z)), col, rough=0)

    def person(s, parts, rough=.12, edge=.55):
        """the parts of people.py, from back to front: each in its colour, its shade as a second tone, its lines with the point"""
        for p in parts:                                             # the dark place under what touches the ground
            t = p['relief'].touch(p['outline']) if p.get('relief') is not None and p['relief'].fits(p['outline']) else None
            if t is not None:
                s.shadow(t, 2.2, .62, toward=(0, 0))
        for p in parts:
            o, c = _f(p['outline']), p['colour']
            m = s.mask(o)
            if m is None:
                continue
            if p.get('relief') is not None:
                if p['relief'].fits(p['outline']):
                    s._figure(p, o, m, rough, edge)
                if p['relief'].fits(p['outline']) or p['relief'].skip:
                    continue
            al = 80 if p.get('along') is None else p['along']
            skin = any(k in p.get('name', '') for k in ('face', 'hand', 'skin', 'neck', 'ear', 'head'))
            s.area(o, c, along=al, mark=.7, length=8, rough=rough * (.6 if skin else 1))
            a = s.mask(_f(p['shade'])) if p.get('shade') is not None and len(p['shade']) > 2 else None
            if a:                                                   # the shade never runs over its part
                f = np.zeros_like(m[2])
                X0, Y0 = max(m[0], a[0]), max(m[1], a[1])
                X1, Y1 = min(m[0] + f.shape[1], a[0] + a[2].shape[1]), min(m[1] + f.shape[0], a[1] + a[2].shape[0])
                if X1 > X0 and Y1 > Y0:
                    f[Y0 - m[1]:Y1 - m[1], X0 - m[0]:X1 - m[0]] = a[2][Y0 - a[1]:Y1 - a[1], X0 - a[0]:X1 - a[0]]
                    s.area((np.minimum(f, m[2]), m[0] / s.px, m[1] / s.px), tone(c, -.30 if skin else -.48), along=al, mark=.7, length=8, rough=rough)
            size = float(np.linalg.norm(np.ptp(o, 0)))
            k = min(1.0, .25 + size / 90)
            if edge and size > 6:
                s.edge(o, edge * k, tone(c, -.85))
            s.strokes([(curve(l, 4) if len(l) > 2 else l, .28 * k + .1, tone(c, -.72), .12, .62 * k + .1) for l in (p.get('lines') or []) if len(l) > 1])


def slope_light(gx, gy, at):
    a, e = math.radians(at[0]), math.radians(max(3, at[1]))
    l = (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
    return np.clip((-gx * l[0] - gy * l[1] + l[2]) / np.sqrt(gx ** 2 + gy ** 2 + 1), 0, 1)


round_ = round                    # area() has an argument of that name


def _sheet(folder, px=1, night=False):
    """everything in this file on one small sheet"""
    s = Sheet(500, 700, px, night=night)
    s.sky(0, 150)
    s.moon(455, 30, 12, phase=.7)
    s.hills((46.4215, 9.7455, 184, 230), 0, 200, 150, sun=(116, 13), snow=2380, trees=2130)
    s.cloud([(250, 70, 14), (275, 60, 20), (310, 62, 24), (345, 72, 16)], flat=84)
    s.woods([(196, 146), (240, 140), (240, 148)], ['larch', 'spruce'], 8, (14, 22), haze=.3)
    for i, k in enumerate('larch spruce pine cypress birch oak olive umbrella palm bare'.split()):
        s.tree(k, 215 + i * 30, 148, 46 if i % 2 else 56)
    s.mirror(150, 215)
    s.area(box(0, 215, 500, 120), '#e9ddc4')
    s.house(10, 310, 90, lit=.6 if night else None)
    s.front([[110, 225], [190, 240], [190, 300], [110, 310]], 3, 3, kind='tiles', colour='#e8eef0', seed=4, lit=.5 if night else None)
    for i, (k, c) in enumerate(zip('plaster brick slabs tiles planks cobbles'.split(), ('#e8c890', '#c5714e', '#c9bfae', '#e9eff0', '#a9784f', '#b9b0a8'))):
        s.wall(box(200 + i * 50, 220, 46, 40), k, c, 8 if i == 4 else 6, joint='#2f62a8' if i == 3 else None)
    s.window(210, 270, 18, 28, trim='#e0d5bd', balcony='#22303a')
    s.window(265, 270, 18, 28, trim='#e0d5bd', shutters='#3b7a5e')
    for i in range(3):
        s.leaf(330 + i * 30, 312, 46, 20, -80 + i * 25)
    s.grass(box(420, 280, 70, 30))
    s.reeds(470, 312, 8, 80, 24)
    s.ground(box(0, 320, 500, 120))
    s.stones(box(0, 330, 220, 100), (3, 9), .8)
    for i, k in enumerate(Sheet.ROCKS):
        s.stone(k, 245 + (i % 5) * 56, 350 + (i // 5) * 50, 24, 15, seed=i)
    s.water(box(0, 440, 240, 110))
    s.rings(120, 480, 30)
    s.bough([(500, 452), (420, 470), (350, 468), (280, 490)], 'larch', 5, 8, 44)
    s.bough([(500, 540), (440, 552), (380, 548)], 'leaf', 4, 7, 34)
    s.area(box(0, 550, 500, 150), '#f3ead6')
    s.shadow(oval(60, 600, 26), 5)
    s.area(oval(60, 600, 26), '#e2683f', round=9, edge=.8)
    s.line([(110, 620), (150, 580), (190, 620), (230, 580)], 4, '#2b5c8f', .5)
    pot = np.zeros((120, 100, 4), np.float32)                     # a jug instead of a photograph
    X, Y = np.meshgrid(np.linspace(-1, 1, 100), np.linspace(0, 1, 120))
    pot[..., 3] = np.abs(X) < .45 + .3 * np.sin(Y * 3)
    pot[..., :3] = mix('#8fc0b8', '#1f4a55', np.clip(.5 + .6 * X, 0, 1))
    s.after(pot, 245, 565, 60, shadow=4)
    s.onto([(320, 570), (400, 580), (400, 630), (320, 620)], lambda t: (t.area(box(0, 0, 80, 50), '#2b7a5c'), t.words('SIGN', 'Federo', 26, 40, 34, '#fff6dc', 'middle')), 80, 50)
    s.lamp(450, 600, 30)
    try:
        from people import figure
        s.person(figure('stand', 450, 690, 120, clothes={'coat': '#c98a34', 'trousers': '#46597a'}))
    except ImportError:
        pass
    s.words('Crayon', 'Federo', 44, 14, 684, '#202237' if not night else '#fff6dc')
    s.words('six inks, six stones', ('Josefin Sans', 500), 15, 190, 682, '#202237' if not night else '#fff6dc')
    s.save(os.path.join(folder, f'crayon-{"night" if night else "day"}.png'))


if __name__ == '__main__':
    import sys, tempfile
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'crayon-sheet')
    _sheet(out)
    _sheet(out, night=True)
    p = Sheet(10, 10, 1, inks='garden').piece(lambda t: (t.shadow(oval(40, 42, 22), 6), t.area(oval(40, 40, 22), '#e2654c', round=8)), 90, 90)
    cv2.imwrite(os.path.join(out, 'crayon-piece.png'), (p[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8))
    print('sheets in', out)
