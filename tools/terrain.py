# DEM -> 20 m şəbəkə; dəniz səviyyəsi -27 m. Göllər, sahil xətti, zərif hamarlama.
import numpy as np,math,json,shapely,pyarrow.parquet as pq
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from common import *
z=13;X0,X1,Y0,Y1=5226,5236,3085,3093
big=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):
        a=np.asarray(Image.open(f'raw/dem/{z}_{x}_{y}.png').convert('RGB')).astype(np.float32)
        big[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
gx=np.arange(GW)*CELL+MINX; gz=np.arange(GH)*CELL+MINZ
lon=LON0+gx/KX; lat=LAT0-gz/KZ
n=2**z*256
px=(lon+180)/360*n-X0*256-.5
py=(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-Y0*256-.5
PY,PX=np.meshgrid(py,px,indexing='ij')
h=nd.map_coordinates(big,[PY,PX],order=1,mode='nearest')
print('dem',h.min(),np.median(h),h.max())
def rast(polys,ss=1):
    im=Image.new('L',(GW*ss,GH*ss));d=ImageDraw.Draw(im)
    for p in polys:
        for q in shapely.get_parts(p):
            f=lambda r:[(((x-MINX)/CELL+.5)*ss,((zz-MINZ)/CELL+.5)*ss) for x,zz in r.coords]
            d.polygon(f(q.exterior),fill=1)
            for r in q.interiors:d.polygon(f(r),fill=0)
    return np.asarray(im).astype(bool)
g,t=load('water');cl=t['class'].to_pylist()
S=4
sea4=rast([a for a,c in zip(g,cl) if c=='ocean' and a.geom_type in('Polygon','MultiPolygon')],S)
print('sea frac',sea4.mean())
sd=(nd.distance_transform_edt(~sea4)-nd.distance_transform_edt(sea4))*CELL/S  # + quruda
sd=sd[S//2::S,S//2::S]
sea=sd<0
# dənizi quruya qarışdırmadan hamarla
w=(~sea).astype(np.float32);hh=np.maximum(h,-26)
a=nd.gaussian_filter(nd.median_filter(hh,5)*w,2.2)/np.maximum(nd.gaussian_filter(w,2.2),1e-3)
land=np.maximum(a,-25.6)
k=np.clip(sd/30,0,1);land=-27+np.clip(sd/9,0,1)*1.5+(land+25.5)*k
H=np.where(sea,-27-np.clip(-sd*.12,0,7),land)
lakes=[]
for a,c in zip(g,cl):
    if c=='ocean' or a.geom_type!='Polygon' or c=='swimming_pool' or a.area<900: continue
    m=rast([a]); m2=nd.binary_dilation(m,iterations=2)
    if m.sum()<2:
        p=a.centroid;i=int((p.y-MINZ)/CELL);j=int((p.x-MINX)/CELL)
        if not(0<=i<GH and 0<=j<GW):continue
        lv=H[i,j]-.3
    else:
        if sea[m].mean()>.3: continue
        lv=float(np.percentile(H[m],25))
        ring=m2&~m; H[ring]=np.maximum(H[ring],lv+.5); H[m]=lv-1.6
    p=a.simplify(1.5)
    lakes.append(dict(y=round(lv,2),p=[[[round(x,1),round(zz,1)] for x,zz in r.coords[:-1]] for r in [p.exterior,*p.interiors]]))
print('lakes',len(lakes))
np.save('raw/H.npy',H);np.save('raw/sd.npy',sd)
q=np.round(H*20).astype(np.int32)  # 5 sm
d=np.diff(q,axis=1,prepend=0); d[:,0]=np.diff(q[:,0],prepend=0)
import zlib
def defl(b): c=zlib.compressobj(9,zlib.DEFLATED,-15);return c.compress(b)+c.flush()
d=d.astype(np.int16);b=d.view(np.uint8).reshape(-1,2)
r=defl(b[:,0].tobytes()+b[:,1].tobytes());open('site/data/terrain.bin','wb').write(r);print('terrain',len(r))
json.dump(lakes,open('raw/lakes.json','w'))
