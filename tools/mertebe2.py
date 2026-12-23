import os;os.chdir('/home/user/baku');sys_=__import__('sys');sys_.path.insert(0,'/home/user/baku/tools');exec(open('tools/mertebe.py').read().split("print('örtülən'")[0].replace("print('bina'","0 and print('bina'"))
import lightgbm as lgb;from scipy.spatial import cKDTree
S='/tmp/odlar/'
C=shapely.get_coordinates(shapely.centroid(g));P=shapely.length(g);mr=[shapely.get_coordinates(m) for m in shapely.minimum_rotated_rectangle(g)]
wl=np.array([sorted((np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1])))) if len(m)>=4 else (1,1) for m in mr]);W,L=wl[:,0]+.1,wl[:,1]+.1;fill=A/(W*L);nv=shapely.get_num_coordinates(g)
kd=cKDTree(C);d,n=kd.query(C,k=17);hh=np.nan_to_num(h,nan=0.);nh=hh[n[:,1:]];na=A[n[:,1:]]
near=[nh[:,:8].mean(1),nh.max(1),np.median(nh,1),d[:,8],d[:,16],na.mean(1),(na>250).mean(1),na.max(1)]
from PIL import Image;import glob,re;from scipy.ndimage import percentile_filter,map_coordinates,gaussian_filter
TL={tuple(map(int,re.findall(r'\d+',q.split('/')[-1])[1:3])):q for q in glob.glob('raw/dem/13_*.png')};XS=sorted({k[0] for k in TL});YS=sorted({k[1] for k in TL});Z=np.zeros((256*(YS[-1]-YS[0]+1),256*(XS[-1]-XS[0]+1)))
for (X_,Y_),q in TL.items():
    im=np.asarray(Image.open(q).convert('RGB')).astype(float);Z[(Y_-YS[0])*256:(Y_-YS[0]+1)*256,(X_-XS[0])*256:(X_-XS[0]+1)*256]=im[...,0]*256+im[...,1]+im[...,2]/256-32768
bare=gaussian_filter(percentile_filter(Z,12,size=23),4);dz=Z-bare;lon=C[:,0]/kx+LON0;lat=np.radians(-C[:,1]/kz+LAT0);cc=((lon+180)/360*8192-XS[0])*256-.5;rr=((1-np.log(np.tan(lat)+1/np.cos(lat))/np.pi)/2*8192-YS[0])*256-.5
from scipy.ndimage import maximum_filter
dm=[map_coordinates(q,[rr,cc],order=1) for q in(dz,maximum_filter(dz,3),gaussian_filter(dz,1.5),Z-gaussian_filter(Z,3))]
cl=t['class'].to_pylist();su=t['subtype'].to_pylist();cls=['house','apartments','retail','industrial','residential','school','kindergarten','hospital','commercial','office','hotel','garages','warehouse','manufacture','university'];CL=np.array([cls.index(c)+1 if c in cls else 0 for c in cl])
base=np.c_[hh,np.nan_to_num(v),mx,cov,A,W,L,L/W,fill,nv,P,A/P,C,np.array(near).T,np.array(dm).T,CL,np.where(H>0,H,np.nan)]
tag=np.where(f>0)[0]
def nbf(idx,tg,same):  # oxşar formalı məlum qonşular
    k=cKDTree(C[tg]);D,I=k.query(C[idx],k=14);Q=tg[I];self_=Q==idx[:,None];o=np.argsort(self_,1,kind='stable')[:,:13];r=np.arange(len(idx))[:,None];Q=Q[r,o];D=D[r,o]
    s=D/250+abs(np.log(A[Q]/A[idx][:,None]))*1.6+abs(W[Q]-W[idx][:,None])*.08;z=np.argsort(s,1)[:,:4];sz=s[r,z];fz=f[Q[r,z]];w=np.exp(-sz*1.2)+1e-9
    return np.c_[fz[:,0],sz[:,0],(fz*w).sum(1)/w.sum(1),sz.mean(1),f[Q[:,:6]].mean(1),D[:,0]]
par=dict(objective='regression_l1',learning_rate=.04,num_leaves=31,min_data_in_leaf=12,feature_fraction=.7,bagging_fraction=.8,bagging_freq=1,verbose=-1,num_threads=3,seed=5)
wgt=np.where(f>=3,2.,1.)

BN=np.array([1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,20,25,40]);cidx=lambda f:np.array([np.argmin(abs(BN-v)) for v in f])
pc_=dict(par,objective='multiclass',num_class=len(BN),num_leaves=15,learning_rate=.06,min_data_in_leaf=8)
def pick(Q):  # orta səhvi az, amma tipik mərtəbəyə (5, 9, 12, 16) üstünlük verən seçim
    lg=np.log(BN);cost=np.minimum(abs(lg[:,None]-lg[None]),.55)+.22*(BN[:,None]!=BN[None]);return BN[np.argmin(Q@cost,1)]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    blk=(np.floor(C[:,0]/350).astype(int)*7919+np.floor(C[:,1]/350).astype(int)*104729)%5;pr=np.zeros(len(g));p2=np.zeros(len(g));par['num_threads']=pc_['num_threads']=1
    def job(k):
        a=tag[blk[tag]!=k];q=tag[blk[tag]==k];Fa=nbf(a,a,1);Fq=nbf(q,a,0);X=np.c_[base[a],Fa];Y=np.c_[base[q],Fq];m=lgb.train(par,lgb.Dataset(X,np.log(f[a]),weight=wgt[a]),400);pr[q]=np.exp(m.predict(Y))
        m2=lgb.train(pc_,lgb.Dataset(X,cidx(f[a])),70);p2[q]=pick(m2.predict(Y));return m
    with ThreadPoolExecutor(3) as ex:m=list(ex.map(job,range(5)))[0]
    for nm,p in(('reqressiya',np.round(pr)),('təsnifat',p2)):
        for s,mm in(('hamısı',tag),('A>250, 3+',tag[(A[tag]>250)&(f[tag]>=3)]),('1-2',tag[f[tag]<3])):e=abs(p[mm]-f[mm]);print(nm,s,len(mm),'dəqiq %.0f%%'%(100*(e<.5).mean()),'±1 %.0f%%'%(100*(e<1.5).mean()),'orta səhv %.2f'%e.mean())
    N='h var mx cov A W L LW fill nv P AP x z nh8 nhmax nhmed d8 d16 na na250 namax dz dzmx dzs dzh cls H f0 s0 fw sm f6 d0'.split();print(sorted(zip(m.feature_importance('gain').astype(int),N),reverse=True)[:12])
