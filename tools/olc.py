# küçə şəklindən ölçülmüş hündürlük: dam xətti (seqm.) + kamera həndəsəsi -> raw/mly/olc.npz
import sys;sys.path.insert(0,'/home/user/baku/tools');from vereq import *
import collections
def olc(V):
    R=collections.defaultdict(list)
    for b in V:
        for q in V[b]:
            g=q.get('g')
            if not g or g['top'] is None or g['bl']<.12 or g['tn']<.5:continue
            try:G=geo(q)
            except Exception:continue
            if not G:continue
            t=g['top'];hs=[]
            for rl in G[1]:
                y=np.array([p[1] for p in rl]);k=np.nonzero((y[:-1]>=t)&(y[1:]<t))[0]
                if len(k):k=k[0];hs.append(3*(k+(y[k]-t)/(y[k]-y[k+1])))
            if hs:R[b].append((float(np.mean(hs)),g['ts'],g['tn'],g['tr'],g['bl'],q['q'],q['d'],t))
    return R
if __name__=='__main__':
    V=views();R=olc(V);import pickle;pickle.dump(dict(R),open('raw/mly/olc.pkl','wb'));kn=H['kn'];FF=np.array([3.1,4.3,4.2,4.3,3.0,2.9,3.0,3.4,3.3,3.9,3.6,4.2,3.1,3.7,3.9,2.8,3.6,3.0]+[3.2]*14)
    x=[];
    for b in R:
        v=[r for r in R[b] if r[1]>.5 and r[7]>.01]
        if not v:continue
        w=np.array([r[1]*r[2]*(1-r[3])*min(1,r[5]+.1) for r in v]);h=np.array([r[0] for r in v]);o=np.argsort(h);c=np.cumsum(w[o]);m=h[o][np.searchsorted(c,c[-1]/2)];x.append((b,m,len(v)))
    x=np.array(x);b=x[:,0].astype(int);k=kn[b];print('olculen',len(b),'melum',k.sum());HD_=HD['HG'][b]
    for lo,hi in((1,1),(2,2),(3,3),(4,4),(5,5),(6,8),(9,9),(10,15),(16,30)):
        s=k&(H['f'][b]>=lo)&(H['f'][b]<=hi);s2_=s&(x[:,2]>=2)
        if s.sum()>3:print(lo,hi,'n',s.sum(),'kuce olcusu m',np.percentile(x[s,1],[25,50,75]).round(1),'>=2 gorunus',s2_.sum(),np.percentile(x[s2_,1],[25,50,75]).round(1) if s2_.sum()>3 else '','peyk olcusu',np.percentile(HD_[s],[25,50,75]).round(1))
