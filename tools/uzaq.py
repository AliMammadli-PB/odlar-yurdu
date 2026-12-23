# oyun pəncərəsindən kənardakı real binalar: sadə qutular -> build/uzaq.bin (x,z i16/2m; en,uzun,bucaq,hünd. u8)
import sys,os;os.chdir('/home/user/baku');sys.path.insert(0,'tools')
import numpy as np,shapely,pyarrow.parquet as pq,common as K
t=pq.read_table('raw/building.parquet',columns=['geometry','num_floors','height','class','subtype','bbox']);b=t['bbox'].combine_chunks()
x0,y0=b.field('xmin').to_numpy(),b.field('ymin').to_numpy();gx=(x0-K.LON0)*K.KX-1396;gz=-(y0-K.LAT0)*K.KZ-196;R=11500
t=t.filter((abs(gx)<R)&(abs(gz)<R)&((abs(gx)>4000)|(abs(gz)>4000)));g=shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False));g=np.array([max(shapely.get_parts(a),key=lambda p:p.area) for a in g]);g=shapely.transform(g,lambda c:K.xz(c)-np.array([1396,196]))
A=shapely.area(g);C=shapely.get_coordinates(shapely.centroid(g));out=(abs(C)>=4080).any(1)&(A>55);g,A,C=g[out],A[out],C[out];f=np.array([v or 0 for v in t['num_floors'].to_pylist()],float)[out];H=np.array([v or 0 for v in t['height'].to_pylist()],float)[out];su=np.array([v or '' for v in t['subtype'].to_pylist()],object)[out]
G=pq.read_table('raw/gba/baku.parquet');gg=shapely.transform(shapely.from_wkb(G['geometry'].to_numpy(zero_copy_only=False)),lambda c:K.xz(c)-np.array([1396,196]));gh=G['height'].to_numpy();i,j=shapely.STRtree(gg).query(shapely.points(C),'intersects');h=np.zeros(len(g));h[i]=gh[j]
r=(np.sin(C[:,0]*12.9898+C[:,1]*78.233)*43758.5453)%1;f=np.where(f>45,9,f);q=np.where(H>2,H,np.where(f>0,f*3.1+.6,np.where(A<250,np.where(h>9,6.6,3.6),np.where(h>0,np.clip(h*.78,3.8,45),4.5+3*r))))
mr=shapely.minimum_rotated_rectangle(g);W=np.zeros(len(g));L=W.copy();an=W.copy()
for k,m in enumerate(mr):
    c=shapely.get_coordinates(m);a,b_=c[1]-c[0],c[2]-c[1];la,lb=np.hypot(*a),np.hypot(*b_);d=a if la>=lb else b_;L[k]=max(la,lb);W[k]=min(la,lb);an[k]=np.arctan2(d[1],d[0])%np.pi
s=np.sqrt(np.clip(A/(W*L+.01),.4,1));W*=s;L*=s;c=shapely.get_coordinates(shapely.centroid(mr));dist=np.hypot(*C.T);keep=(A>np.interp(dist,[4000,7000,11000],[55,110,190]))|(q>9)
print(len(g),'saxlanan',keep.sum(),'hünd.',np.percentile(q[keep],[10,50,90,99]).round(1))
k=np.nonzero(keep)[0];o=np.lexsort((np.floor(c[k,0]/1500),np.floor(c[k,1]/1500)));k=k[o];n=len(k);u8=lambda v:np.clip(np.round(v),1,255).astype(np.uint8);x=np.round(c[k,0]*2).astype(np.int16);z=np.round(c[k,1]*2).astype(np.int16)
import zlib;raw=np.r_[(x&255).astype(np.uint8),((x>>8)&255).astype(np.uint8),(z&255).astype(np.uint8),((z>>8)&255).astype(np.uint8),u8(W[k]*2),u8(L[k]),np.floor(an[k]/np.pi*255.99).astype(np.uint8),u8(q[k]*2)].tobytes();e=zlib.compressobj(9,8,-15);b=e.compress(raw)+e.flush();open('ejderha/build/uzaq.bin','wb').write(b);print(n,len(b))
