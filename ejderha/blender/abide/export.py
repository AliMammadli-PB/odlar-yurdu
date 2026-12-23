# hamısını yığır: AO, rəng, uv -> build/abide.bin/json (müvəqqəti fayl + ad dəyişmə)
import sys,os,json,importlib,time,pickle,hashlib
from lib import *
ITEMS=[('m_alov','build'),('m_icheri','qiz'),('m_hokumet','build'),('m_icheri','qala'),('m_icheri','saray'),('m_icheri','siniq'),('m_icheri','cume'),
 ('m_ham','build'),('m_muasir','crescent'),('m_muasir','citytower'),('m_muasir','portbaku'),('m_muasir','marriott'),('m_muasir','hilton'),('m_muasir','fourseasons'),('m_muasir','ritz'),
 ('m_klassik','ismailiyye'),('m_klassik','filarmoniya'),('m_klassik','opera'),('m_klassik','nizami'),('m_klassik','tezepir'),('m_klassik','vagzal'),('m_klassik','kukla'),
 ('m_yeni','kristal'),('m_yeni','xalca'),('m_yeni','denizmall'),('m_yeni','tv'),('m_yeni','venesiya'),('m_yeni','funikulyor'),('m_yeni','sehidler'),('m_yeni','socar')]
OUT='/home/user/baku/ejderha/build/';CD=HERE=os.path.dirname(os.path.abspath(__file__))+'/cache';os.makedirs(CD,exist_ok=True)
def finish(m):
    """AO + hava təsiri + uv"""
    from view import ground
    P=np.concatenate(m.P);N=np.concatenate(m.N);C=np.concatenate(m.C);M=np.concatenate(m.M);U=np.concatenate(m.U);W=np.concatenate(m.W);V=np.concatenate(m.V);T=np.concatenate(m.T)
    ky=np.c_[np.round(P*400),np.round(N*60),np.round(C*300),M,np.round(np.where(np.isnan(U),-9,U)*40),np.round(np.where(np.isnan(W),-9,W)*2000),np.round(np.where(np.isnan(V),-9,V)*40)].astype(np.int64)
    _,ix,iv=np.unique(ky,axis=0,return_index=True,return_inverse=True);T=iv.ravel()[T];P,N,C,M,U,W,V=[a[ix] for a in(P,N,C,M,U,W,V)]
    c=(P.min(0)+P.max(0))/2;R=max(np.ptp(P[:,0]),np.ptp(P[:,2]));gp,gt=ground(c[0],c[2],R*.6+60,80);ex=gp[gt]
    ao=bake(P,N,T,extra=ex,rays=64,dist=m.info.get('aod',14.));st=np.isin(M,(STONE,OLD,CONC,TILE,PAVE));C=C.copy()
    C[st]*=(1+.07*noise3(P[st]+c*.01,5))[:,None]
    y0=float(P[:,1].min());y1=float(P[:,1].max());q=P-A(c[0],0,c[2]);tn=nrm(np.stack([N[:,2],-N[:,0]],1));flat=np.hypot(N[:,0],N[:,2])<.35;u=q[:,0]*tn[:,0]+q[:,2]*tn[:,1]
    ex_=~np.isnan(U);u=np.where(ex_,U,u);v=P[:,1]-y0;u=np.where(flat,q[:,0],u);v=np.where(flat,q[:,2],v);xv=~np.isnan(V);v=np.where(xv,V,v);u=np.where(xv&ex_,U,u);u=u-min(0,u.min());v2=v.copy();q2=flat&~xv;v2[q2]-=min(0,v[q2].min()) if q2.any() else 0;u=np.clip(u,0,1310);v2=np.clip(v2,0,1310)
    if m.info.get('front') is not None:f=m.info['front'];w=(q[:,0]*cos(f)-q[:,2]*sin(f));w=(w-w.min())/max(np.ptp(w),1e-6)
    else:w=(np.arctan2(q[:,0],q[:,2])/(2*pi))%1
    w=np.where(np.isnan(W),w,W);h=(P[:,1]-y0)/max(y1-y0,1e-6)
    a=nrm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]));ar=np.linalg.norm(np.cross(P[T[:,1]].astype(np.float32)-P[T[:,0]].astype(np.float32),P[T[:,2]].astype(np.float32)-P[T[:,0]].astype(np.float32)),axis=1);T=T[ar>1e-6]
    ub=np.unique(T);mp=np.zeros(len(P),int);mp[ub]=np.arange(len(ub));T=mp[T];k=ub
    col=np.sqrt(np.clip(C*np.maximum(ao,.16)[:,None],0,1))
    assert np.isfinite(P).all() and np.isfinite(N).all() and np.isfinite(col).all(),m.name
    r=float(np.linalg.norm(P-(P.min(0)+P.max(0))/2,axis=1).max());c=(P.min(0)+P.max(0))/2
    return dict(n=m.name,p=P[k].astype('<f4'),nn=np.c_[np.round(nrm(N[k])*127),np.zeros(len(k))].astype(np.int8),c=np.c_[np.round(col[k]*255),M[k]].astype(np.uint8),u=np.stack([u[k]*50,v2[k]*50,w[k]*65535,h[k]*65535],1).clip(0,65535).astype('<u2'),i=T.astype('<u4'),hide=[int(x) for x in m.hide],cc=c,r=r,y0=y0,y1=y1,solids=[[round(float(v),2) for v in s] for s in m.solids])
def build(only=None):
    R=[]
    for mod,fn in ITEMS:
        f=f'{HERE}/../{mod}.py'
        if not os.path.exists(f) or f'def {fn}' not in open(f).read():continue
        src=open(f).read()+open(HERE+'/../lib.py').read()+fn+open(__file__).read().split('def build')[0].split('def finish')[1];k=f'{CD}/{mod}_{fn}_{hashlib.md5(src.encode()).hexdigest()[:10]}.pkl'
        if os.path.exists(k):R+=pickle.load(open(k,'rb'));continue
        t=time.time();x=getattr(importlib.import_module(mod),fn)();x=x if isinstance(x,list) else [x];o=[finish(m) for m in x]
        for g in os.listdir(CD):
            if g.startswith(f'{mod}_{fn}_'):os.remove(CD+'/'+g)
        pickle.dump(o,open(k,'wb'));R+=o;print(mod,fn,[ (q['n'],len(q['i']),len(q['p'])) for q in o],'%.0fs'%(time.time()-t),flush=True)
    return R
def write(R):
    it=[];v0=i0=0
    for q in R:
        it.append(dict(n=q['n'],v0=v0,nv=len(q['p']),i0=i0,ni=q['i'].size,hide=q['hide'],c=[round(float(x),2) for x in q['cc']],r=round(q['r'],2),y0=round(q['y0'],2),y1=round(q['y1'],2),solids=q['solids']));v0+=len(q['p']);i0+=q['i'].size
    buf=bytearray();off={}
    for k,s in(('p','p'),('n','nn'),('c','c'),('u','u'),('i','i')):
        while len(buf)%4:buf.append(0)
        off[k]=len(buf);buf+=np.concatenate([q[s] for q in R]).tobytes()
    open(OUT+'abide.bin.tmp','wb').write(buf);json.dump(dict(items=it,nv=v0,ni=i0,off=off),open(OUT+'abide.json.tmp','w'),separators=(',',':'));os.replace(OUT+'abide.bin.tmp',OUT+'abide.bin');os.replace(OUT+'abide.json.tmp',OUT+'abide.json')
    print('CƏMİ üçbucaq',i0//3,'təpə',v0,'MB',round(len(buf)/1e6,1));
    for q in it:print(f"  {q['n']:14s} tri {q['ni']//3:7d} v {q['nv']:7d} y {q['y0']}..{q['y1']} r {q['r']} hide {len(q['hide'])} solids {len(q['solids'])}")
if __name__=='__main__':write(build())
