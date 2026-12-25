"""What one sees from a real point: panorama(lat,lon,...) -> arrays over (elevation angle, azimuth): dist, height, gx, gy (slope), nan where sky.
Heights: terrarium tiles z_x_y saved as dem/{x}_{y}.png."""
import numpy as np, math, os, glob
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
R=6371000*1.16
def load(folder,z=13):
    fs=[tuple(map(int,os.path.basename(f)[:-4].split('_'))) for f in glob.glob(folder+'/*.png')]
    X0=min(f[0] for f in fs);Y0=min(f[1] for f in fs);X1=max(f[0] for f in fs);Y1=max(f[1] for f in fs)
    A=np.full(((Y1-Y0+1)*256,(X1-X0+1)*256),1800,np.float32)
    for x,y in fs:
        try:a=np.asarray(Image.open(f'{folder}/{x}_{y}.png').convert('RGB')).astype(np.float32)
        except Exception as e: print('missing',x,y);continue
        A[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    return A,X0,Y0,z
def panorama(dem,lat,lon,eye,az0,az1,el0,el1,W,H,near=300,far=40000):
    A,X0,Y0,z=dem;n=2**z*256;mpp=156543.034*math.cos(math.radians(lat))/2**z
    vx=(lon+180)/360*n-X0*256;vy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n-Y0*256
    S=gaussian_filter(A,.8);gy,gx=np.gradient(gaussian_filter(A,1.3),mpp)
    az=np.radians(np.linspace(az0,az1,W));ds=np.concatenate([np.arange(near,3000,6),np.arange(3000,9000,10),np.arange(9000,far,25)])
    out={k:np.full((H,W),np.nan,np.float32) for k in('dist','elev','gx','gy')}
    el=np.linspace(el0,el1,H)
    for i,a in enumerate(az):
        X=vx+ds*math.sin(a)/mpp;Y=vy-ds*math.cos(a)/mpp
        ok=(X>1)&(Y>1)&(X<A.shape[1]-2)&(Y<A.shape[0]-2);X=X[ok];Y=Y[ok];d=ds[ok]
        h=map_coordinates(S,[Y,X],order=1)
        e=np.degrees(np.arctan2(h-eye-d*d/(2*R),d));m=np.maximum.accumulate(e)
        k=np.searchsorted(m,el,'left');good=k<len(d);k=np.clip(k,0,len(d)-1)
        for name,src in(('dist',None),('elev',None),('gx',gx),('gy',gy)):
            v=d[k] if name=='dist' else h[k] if name=='elev' else map_coordinates(src,[Y[k],X[k]],order=1)
            out[name][:,i]=np.where(good,v,np.nan)
    return out,A[int(vy),int(vx)]
def sun(lat,lon,y,mo,d,hour_utc):
    """azimuth, height of the sun in degrees"""
    doy=(np.datetime64(f'{y}-{mo:02d}-{d:02d}')-np.datetime64(f'{y}-01-01')).astype(int)+1
    g=2*math.pi/365*(doy-1+(hour_utc-12)/24)
    eq=229.18*(7.5e-5+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    de=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)
    ha=math.radians((hour_utc*60+eq+4*lon)/4-180);la=math.radians(lat)
    s=math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(ha);e=math.asin(s)
    az=math.atan2(-math.sin(ha),math.tan(de)*math.cos(la)-math.sin(la)*math.cos(ha))
    return math.degrees(az)%360,math.degrees(e)
def light(p,az,el):
    a,e=math.radians(az),math.radians(el);L=(math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))
    return np.clip((-p['gx']*L[0]-p['gy']*L[1]+L[2])/np.sqrt(p['gx']**2+p['gy']**2+1),0,1)
