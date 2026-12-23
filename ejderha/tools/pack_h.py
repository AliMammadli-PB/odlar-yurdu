import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
import pyarrow.parquet as pq,sys,shapely
sys.path.insert(0,'/home/user/baku/tools')
import os;os.chdir('/home/user/baku')
OX,OZ,WS=1396.,196.,8192.;MINX,MINZ=-10000,-17000
H=np.load('raw/H.npy')+27;sd=np.load('raw/sd.npy')
def smp(xs,zs,A,o):
    X,Z=np.meshgrid(xs,zs);return map_coordinates(A,[(Z-MINZ)/20,(X-MINX)/20],order=o,mode='nearest')
def comb(xs,zs):
    s=smp(xs,zs,sd,1);h=smp(xs,zs,np.where(H<0,0,H),1);d=np.clip(-s,0,None)
    return np.where(s>0,np.maximum(h,np.clip(s*.35,0,1.6)),-np.clip(d*.16,0,7)-np.clip((d-60)*.012,0,20)-.05),s
N=1024;c=((np.arange(N)+.5)/N-.5)*WS;h,s=comb(OX+c,OZ+c)
q=np.round(h*10).astype(np.int32);p=q.copy();p[:,1:]-=q[:,:-1];p[1:]-=q[:-1];p[1:,1:]+=q[:-1,:-1]
p=np.clip(p,-32000,32000).astype('<i2');open('ejderha/build/h.bin','wb').write((p&255).astype('u1').tobytes()+((p>>8)&255).astype('u1').tobytes())
np.save('/tmp/odlar/h1.npy',h)
# dış xəritə: 96 m addım, 384x384, mərkəz eyni; R hündürlük, G şəhər sıxlığı
M=384;WO=36864.;c2=((np.arange(M)+.5)/M-.5)*WO;h2,s2=comb(OX+c2,OZ+c2)
g=gaussian_filter(h2,.4);h2=np.where(h2>0,np.maximum(g,.8),h2)
from common import load
gb,_=load('building');b=shapely.bounds(gb);x=(b[:,0]+b[:,2])/2;z=(b[:,1]+b[:,3])/2;ar=(b[:,2]-b[:,0])*(b[:,3]-b[:,1])
D,_,_=np.histogram2d(z,x,bins=[OZ+((np.arange(M+1))/M-.5)*WO,OX+((np.arange(M+1))/M-.5)*WO],weights=np.minimum(ar,2500));D=np.clip(gaussian_filter(D/(96*96),.6)*2.4,0,1)*(h2>0)
# şəbəkədən kənar: şimalda düz torpaq, cənub/şərqdə dəniz
q=np.round(np.clip(h2,-30,220)*4).astype(np.int32);p=q.copy();p[:,1:]-=q[:,:-1];p=p.astype('<i2')
open('ejderha/build/o.bin','wb').write((p&255).astype('u1').tobytes()+((p>>8)&255).astype('u1').tobytes()+np.round(D*255).astype('u1').tobytes())
print(h.min(),h.max(),h2.min(),h2.max(),D.mean())
for n,x,z in(('start',620,520),('tele',-1120,1540),('bayraq',800,2330),('ham',2490,-3170),('agseher',3900,-900),('rig',2600,1900),('alov',-903,690),('qiz',1,-5)):
    i=int(((x-OX)/WS+.5)*N);j=int(((z-OZ)/WS+.5)*N);print(n,round(h[j,i],1),round(s[j,i],1))
