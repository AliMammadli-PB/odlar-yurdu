# bina növü (hərf): gözlə oxunan ~2000 nümunədən öyrənir, qalan binalara verir -> scratchpad/mly/tur.npz
import sys;ARG2=sys.argv[:];sys.argv=['x']
exec(open('/home/user/baku/tools/tip2.py').read().split("if 'cv' in ARG:")[0])
sys.path.insert(0,'/home/user/baku/ejderha/blender/abide');import data as DD
E=eyes();N=len(DD.R);Bz=np.load('/home/user/baku/ejderha/build/bina.npz');LY=np.load(S+'bina_21.npz')['ly'];Pg=[shapely.Polygon(r[0]).buffer(0) if len(r[0])>2 else shapely.Point(r[0][0]).buffer(1) for r in DD.R]
CC=np.array([p.centroid.coords[0] for p in Pg]);AA=np.array([p.area for p in Pg]);wl2=np.array([sorted((np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1])))) if len(m)>4 else (1,1) for m in(shapely.get_coordinates(shapely.minimum_rotated_rectangle(p)) for p in Pg)]);nv2=np.array([len(r[0]) for r in DD.R])
fpz=np.load('/home/user/baku/ejderha/build/mertebe.npz')['fp'];FB=np.where(ok,fpz[best],1).astype(float);HB_=np.where(ok,np.nan_to_num(h)[best],0);kh=np.where(ok,SF[best,0],np.nan)
for b,(F,t_,c) in E.items():
    if F>0 and not(ok[b] and f[best[b]]>0) and c<=2:FB[b]=F
rg=np.load('raw/mly/reng.npz');CO=np.full((N,3),np.nan);CO[rg['b']]=rg['rgb'];bs0=np.array([0]*N)
K='e t s h p n w g f k d i q c'.split();norm=lambda t:{'H':'h','m':'p','r':None,'-':None,'u':None}.get(t,t)
lab={b:norm(t) for b,(F,t,c) in E.items() if F>0 and c<=2 and norm(t) in K and LY[b]!=31};ib=np.array(sorted(lab));y=np.array([K.index(lab[b]) for b in ib])
clg=np.where(ok,CL[best],0);X0=np.c_[CC,AA,wl2,wl2[:,1]/np.maximum(wl2[:,0],1),AA/np.maximum(wl2.prod(1),1),nv2,FB,HB_,kh,CO,CO[:,0]/CO[:,2],clg,np.where(LY<18,LY,20)]
def nb(q,tr,yt,same):
    k=cKDTree(CC[tr]);D,I=k.query(CC[q],k=min(13,len(tr)));O=np.zeros((len(q),len(K)))
    for r in range(len(q)):
        for d_,j in zip(D[r],I[r]):
            if same and tr[j]==q[r]:continue
            O[r,yt[j]]+=np.exp(-d_/160-abs(np.log((AA[tr[j]]+20)/(AA[q[r]]+20)))*.7-abs(np.log(FB[tr[j]]/FB[q[r]]))*.8)
    return np.c_[O,O.sum(1)]
pt_=dict(objective='multiclass',num_class=len(K),num_leaves=9,learning_rate=.05,min_data_in_leaf=8,lambda_l2=3,feature_fraction=.6,bagging_fraction=.8,bagging_freq=1,verbose=-1,num_threads=2,seed=3);NT_=110
def heur(l):return {0:'e',1:'t',2:'t',3:'s',4:'h',17:'h',5:'p',6:'p',7:'n',8:'w',9:'g',10:'f',16:'f',11:'i',12:'c',13:'k',14:'d',15:'q'}.get(int(l),'e')
if 'cv' in ARG2:
    bk=(np.floor(CC[ib,0]/300).astype(int)*7919+np.floor(CC[ib,1]/300).astype(int)*104729)%5;P_=np.zeros((len(ib),len(K)))
    for q in range(5):a=bk!=q;m=lgb.train(pt_,lgb.Dataset(np.c_[X0[ib[a]],nb(ib[a],ib[a],y[a],1)],y[a]),NT_);P_[~a]=m.predict(np.c_[X0[ib[~a]],nb(ib[~a],ib[a],y[a],0)])
    p=P_.argmax(1);hq=np.array([K.index(heur(LY[b])) for b in ib]);print('n',len(ib),'köhnə qayda %.0f%%'%(100*(hq==y).mean()),'model %.0f%%'%(100*(p==y).mean()),'ilk 2 %.0f%%'%(100*np.mean([y[i] in np.argsort(-P_[i])[:2] for i in range(len(y))])),'əmin>.5: %.0f%% (%d)'%(100*(p==y)[P_.max(1)>.5].mean(),(P_.max(1)>.5).sum()));print(collections.Counter(K[i] for i in y).most_common())
else:
    m=lgb.train(pt_,lgb.Dataset(np.c_[X0[ib],nb(ib,ib,y,1)],y),NT_);al=np.arange(N);PP=m.predict(np.c_[X0,nb(al,ib,y,0)]);np.savez(S+'mly/tur.npz',P=PP.astype(np.float32),K=np.array(K));print('növ yazıldı',N)
