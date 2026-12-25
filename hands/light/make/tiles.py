"""tiles.py: heights and colours of any place.  tiles(lat0,lon0,lat1,lon1,out_dem.npy,out_sat.png,z=14): north-west and south-east corner -> metres (h,w) and a picture on the same pixels.
Prints metres a pixel and the pixel of any point asked for with at(lat,lon). Free: Terrarium tiles; Sentinel-2 cloudless 2016 (CC BY 4.0). The picture is bluish: its channels are brought to the mean of a moor."""
import math,io,sys,numpy as np,urllib.request,concurrent.futures as cf
from PIL import Image
D='https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png';S='https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'
def at(lat,lon,z=14):n=2**z;return (lon+180)/360*n*256,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n*256
def get(u):return np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB'))
def tiles(lat0,lon0,lat1,lon1,dem,sat,z=14,mean=(48,60,31)):
    a,b=at(lat0,lon0,z),at(lat1,lon1,z);X=range(int(a[0]//256),int(b[0]//256)+1);Y=range(int(a[1]//256),int(b[1]//256)+1)
    def row(t):
        with cf.ThreadPoolExecutor(6) as e:return np.vstack([np.hstack(list(e.map(lambda x:get(t.format(z=z,x=x,y=y)),X))) for y in Y])
    h=row(D).astype(np.float32);np.save(dem,h[...,0]*256+h[...,1]+h[...,2]/256-32768)
    s=row(S).astype(np.float32);s=np.maximum(s-np.percentile(s.reshape(-1,3)[::50],1,axis=0),0);s*=np.array(mean)/s.mean((0,1));Image.fromarray(np.clip(s,0,255).astype(np.uint8)).save(sat)
    print('first tile',X[0],Y[0],'metres a pixel',156543.03*math.cos(math.radians((lat0+lat1)/2))/2**z,h.shape)
if __name__=='__main__':tiles(54.51,-3.36,54.40,-3.14,'../work/dem.npy' if len(sys.argv)<2 else sys.argv[1],'../work/sat.png' if len(sys.argv)<3 else sys.argv[2])
