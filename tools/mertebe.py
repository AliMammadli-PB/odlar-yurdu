import numpy as np,pyarrow.parquet as pq,shapely,collections,math
LON0,LAT0=49.8372,40.3661;kx=math.cos(math.radians(LAT0))*111320;kz=110950
def loc(g):return shapely.transform(g,lambda c:np.c_[(c[:,0]-LON0)*kx,-(c[:,1]-LAT0)*kz])
def big(g):return np.array([max(shapely.get_parts(a),key=lambda p:p.area) for a in g])
t=pq.read_table('raw/building.parquet',columns=['geometry','num_floors','height','class','subtype','names','bbox'])
b=t['bbox'].combine_chunks();x0,y0=b.field('xmin').to_numpy(),b.field('ymin').to_numpy();ok=(x0>49.75)&(x0<49.93)&(y0>40.31)&(y0<40.43);t=t.filter(ok)
g=loc(big(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))));f=np.array([v or 0 for v in t['num_floors'].to_pylist()],float);H=np.array([v or 0 for v in t['height'].to_pylist()],float)
G=pq.read_table('raw/gba/baku.parquet');gg=loc(big(shapely.from_wkb(G['geometry'].to_numpy(zero_copy_only=False))));gh=G['height'].to_numpy();gv=G['var'].to_numpy()
print('bina',len(g),'GBA',len(gg),'mərtəbəsi məlum',(f>0).sum(),'hündürlüyü məlum',(H>0).sum())
tr=shapely.STRtree(gg);i,j=tr.query(g,'intersects');a=shapely.area(shapely.intersection(g[i],gg[j]));s=np.zeros(len(g));w=np.zeros(len(g));vv=np.zeros(len(g));mx=np.zeros(len(g))
np.add.at(s,i,a*gh[j]);np.add.at(vv,i,a*gv[j]);np.add.at(w,i,a);np.maximum.at(mx,i,np.where(a>10,gh[j],0));A=shapely.area(g);cov=w/np.maximum(A,1);h=np.where(w>0,s/np.maximum(w,1e-9),np.nan);v=np.where(w>0,vv/np.maximum(w,1e-9),np.nan)
print('örtülən',(cov>.5).mean())
for lo,hi in((1,1),(2,2),(3,3),(4,4),(5,5),(6,8),(9,9),(10,12),(13,15),(16,17),(18,50)):
    m=(f>=lo)&(f<=hi)&(cov>.5);print(lo,hi,m.sum(),np.percentile(h[m],[10,25,50,75,90]).round(1) if m.sum() else '')
np.savez('/tmp/odlar/mb.npz',h=h,v=v,mx=mx,cov=cov,f=f,H=H,A=A);
