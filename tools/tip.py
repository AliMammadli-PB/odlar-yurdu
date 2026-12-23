# hər oyun binası üçün: mərtəbə, fasad növü, hündürlük -> ejderha/build/bina.npz
import sys
exec(open('/home/user/baku/tools/mertebe2.py').read().split("if __name__=='__main__':")[0])
import common as C0,json,zlib,re
from concurrent.futures import ThreadPoolExecutor
def smooth(P,ix,own):  # eyni konturlu yaxın evlər eyni layihədir: ehtimalları birləşdir
    k=cKDTree(C[ix]);D,I=k.query(C[ix],k=min(24,len(ix)),distance_upper_bound=170);O=P.copy()
    for r in range(len(ix)):
        i=ix[r]
        if A[i]<220:continue
        m=np.isfinite(D[r])&(D[r]>0);q=I[r][m];e=abs(np.log(A[ix[q]]/A[i]))+abs(np.log(W[ix[q]]/W[i]))*1.5;w=np.exp(-(e/.10)**2)*.8
        if w.sum()>.05:O[r]=(P[r]+(P[q]*w[:,None]).sum(0))/(1+w.sum())
    return O
BN=np.array([1,2,3,4,5,6,7,8,9,10,12,14,16,18,20,25]);cidx=lambda f:np.array([np.argmin(abs(np.log(BN/v))) for v in f])
pc_=dict(par,objective='multiclass',num_class=len(BN),num_leaves=15,learning_rate=.06,min_data_in_leaf=10,lambda_l2=4,max_delta_step=.8,feature_fraction=.6,num_threads=1)
NR=75
def lim(P,ix):  # ölçülmüş hündürlüyə (GBA) zidd mərtəbəni istisna et
    hh_=np.maximum(np.nan_to_num(h[ix]),mx[ix]*.75);up=np.where(A[ix]>250,2.6*hh_+4,2.1*hh_+2.6);up=np.where(A[ix]<90,np.minimum(up,9.5),up);lo=np.where(A[ix]>400,h[ix]*.30-3,0);k=BN[None]*3.05
    Q=P*np.where(k>up[:,None],np.exp(-((k/up[:,None]-1)/.12)**2),1)*np.where(k<lo[:,None],np.exp(-((1-k/np.maximum(lo[:,None],1))/.25)**2),1)+1e-9*(k<=np.maximum(up,3.1)[:,None]);return Q/Q.sum(1,keepdims=True)
if 'cv' in sys.argv:
    blk=(np.floor(C[:,0]/350).astype(int)*7919+np.floor(C[:,1]/350).astype(int)*104729)%5;p1=np.zeros(len(g));p2=p1.copy()
    def job(k):
        a=tag[blk[tag]!=k];q=tag[blk[tag]==k];m=lgb.train(pc_,lgb.Dataset(np.c_[base[a],nbf(a,a,1)],cidx(f[a])),NR);P=lim(m.predict(np.c_[base[q],nbf(q,a,0)]),q);p1[q]=pick(P);p2[q]=pick(smooth(P,q,0))
    with ThreadPoolExecutor(3) as ex:list(ex.map(job,range(5)))
    for nm,p in(('tək',p1),('qrup',p2)):
        for s,mm in(('hamısı',tag),('A>250, 3+',tag[(A[tag]>250)&(f[tag]>=3)]),('5 mərt.',tag[f[tag]==5]),('9 mərt.',tag[f[tag]==9]),('1-2',tag[f[tag]<3])):e=abs(p[mm]-f[mm]);print(nm,s,len(mm),'dəqiq %.0f%%'%(100*(e<.5).mean()),'±1 %.0f%%'%(100*(e<1.5).mean()),'səhv %.2f'%e.mean())
    sys.exit()
M_=np.load('/tmp/odlar/match.npz');best=M_['best'];ok=best>=0
u=np.unique(best[ok]);un=u[f[u]==0];m=lgb.train(dict(pc_,num_threads=3),lgb.Dataset(np.c_[base[tag],nbf(tag,tag,1)],cidx(f[tag])),NR);PR=lim(smooth(lim(m.predict(np.c_[base[un],nbf(un,tag,0)]),un),un,0),un);fp=f.copy();fp[un]=pick(PR);cf=np.ones(len(g));cf[un]=PR.max(1)
np.savez('/home/user/baku/ejderha/build/mertebe.npz',fp=fp,cf=cf,known=f>0);import collections
print('təxmin edilən',len(un),'böyük (A>250):',collections.Counter(fp[un[A[un]>250]].astype(int).tolist()).most_common(14));print('kiçik',collections.Counter(fp[un[A[un]<=250]].astype(int).tolist()).most_common(6))
print('məlum böyük:',collections.Counter(f[u[(f[u]>0)&(A[u]>250)]].astype(int).tolist()).most_common(14))
