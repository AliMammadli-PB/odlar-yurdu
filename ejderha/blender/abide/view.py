# sürətli baxış (embree): günəş + göy + AO, şüşədə səma əksi
import numpy as np,sys
from lib import *
from PIL import Image
def ground(cx,cz,r,n=60,hidefn=None):
    x=np.linspace(cx-r,cx+r,n);z=np.linspace(cz-r,cz+r,n);X,Z=np.meshgrid(x,z,indexing='ij');P=np.stack([X,D.h(X,Z),Z],2).reshape(-1,3);i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij');a=(i*n+j).ravel();T=np.concatenate([np.stack([a,a+1,a+n+1],1),np.stack([a,a+n+1,a+n],1)]);return P,T
def boxes(cx,cz,r,hide=()):
    m=Mesh('b');h=set(hide)
    for i in D.near(cx,cz,r):
        if i in h:continue
        p=cw(D.R[i][0]);y=D.h(p[:,0],p[:,1])
        try:m.extrude(p,y.min()-1,y.max()+D.bh[i],STONE,(.5,.48,.45))
        except Exception:pass
    return m
def prep(m,rays=32,dist=14.,ctx=0,gr=None,ao=True):
    P=np.concatenate(m.P);N=np.concatenate(m.N);C=np.concatenate(m.C);M=np.concatenate(m.M);T=np.concatenate(m.T);c=(P.min(0)+P.max(0))/2;R=max(np.ptp(P[:,0]),np.ptp(P[:,2]))
    gp,gt=ground(c[0],c[2],max(R*2.2,150) if gr is None else gr);a=bake(P,N,T,extra=gp[gt],rays=rays,dist=dist) if ao else np.ones(len(P));o=dict(P=P,N=N,C=C*a[:,None],M=M,T=T,gp=gp,gt=gt)
    if ctx:
        b=boxes(c[0],c[2],ctx,m.hide)
        if b.nv:o['P']=np.vstack([P,np.concatenate(b.P)]);o['T']=np.vstack([T,np.concatenate(b.T)+len(P)]);o['N']=np.vstack([N,np.concatenate(b.N)]);o['C']=np.vstack([o['C'],np.concatenate(b.C)*.8]);o['M']=np.r_[M,np.concatenate(b.M)]
    return o
SUN=nrm(A(.45,.62,.62))
def sky(d):
    t=np.clip(d[:,1],0,1)[:,None];s=np.array([.62,.74,.86])*(1-t)**2+np.array([.16,.32,.62])*(1-(1-t)**2);g=np.array([.30,.27,.22]);return np.where(d[:,1:2]<0,g*np.clip(1+d[:,1:2],.4,1),s)
def shot(o,cam,tar,fov=50,w=900,h=650,ss=2,sun=SUN,path=None):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    P,N,C,M,T=o['P'],o['N'],o['C'],o['M'],o['T'];ng=len(o['gt']);off=P.mean(0);AP=np.vstack([P,o['gp']])-off;AT=np.vstack([T,o['gt']+len(P)])
    if 'sc' not in o:o['sc']=rs.EmbreeScene();TriangleMesh(o['sc'],AP[AT].astype(np.float32))
    sc=o['sc'];cam=np.asarray(cam,float);f=nrm(np.asarray(tar,float)-cam);r=nrm(np.cross(f,[0,1,0]));u=np.cross(r,f);W,H=w*ss,h*ss;x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);t=math.tan(math.radians(fov)/2);d=nrm(f+(x[...,None]*t*w/h)*r+(y[...,None]*t)*u).reshape(-1,3);O=np.broadcast_to(cam-off,d.shape)
    q=sc.run(O.astype(np.float32).copy(),d.astype(np.float32),query='INTERSECT',output=1);id=q['primID'].astype(int);hit=id>=0;col=sky(d)
    k=np.nonzero(hit)[0];tr=id[k];uu,vv=q['u'][k],q['v'][k];ww=1-uu-vv;tf=q['tfar'][k];pos=O[k]+d[k]*tf[:,None];v=AT[tr];isg=tr>=len(T)
    AN=np.vstack([N,np.tile([[0,1.,0]],(len(o['gp']),1))]);AC=np.vstack([C,np.tile([[.30,.28,.23]],(len(o['gp']),1))]);AM=np.r_[M,np.full(len(o['gp']),99)]
    bl=lambda a:a[v[:,0]]*ww[:,None]+a[v[:,1]]*uu[:,None]+a[v[:,2]]*vv[:,None]
    n=nrm(bl(AN));c=bl(AC);mt=AM[v[:,0]];gn=nrm(np.cross(AP[v[:,1]]-AP[v[:,0]],AP[v[:,2]]-AP[v[:,0]]));gn[isg]*=np.sign(gn[isg][:,1:2]);back=(gn*d[k]).sum(1)>0
    so=pos+gn*.03;sh=np.asarray(sc.run(so.astype(np.float32),np.broadcast_to(sun,so.shape).astype(np.float32).copy(),query='OCCLUDED'))
    lit=(sh<0) if sh.dtype.kind in'iu' else sh>1e30
    nl=np.clip((n*sun).sum(1),0,1)*lit;sk=.5+.5*n[:,1:2];L=nl[:,None]*np.array([3.0,2.75,2.35])+ (sk*np.array([.62,.74,.95])+(1-sk)*np.array([.42,.36,.28]))*.95;out=c*L
    gl=np.isin(mt,(GLASS,LED,WIN,WATER,GOLD));rf=d[k]-2*(d[k]*n).sum(1,keepdims=True)*n;fr=.06+.94*(1-np.clip(-(d[k]*n).sum(1),0,1))**5;fr=np.where(np.isin(mt,(GLASS,LED)),.28+.72*fr,np.where(mt==GOLD,.35,fr))[:,None]
    sp=np.clip((rf*sun).sum(1),0,1)**300*lit*8;out=np.where(gl[:,None],out*(1-fr)+(sky(rf)+sp[:,None])*fr,out);out[back&~isg]=[1,0,1];col[k]=out
    fog=np.zeros(len(d));fog[k]=1-np.exp(-tf/9000);col=col*(1-fog[:,None])+np.array([.62,.7,.8])*fog[:,None]
    c=col*.62;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);im=np.clip(c,0,1)**(1/2.2);im=im.reshape(H,W,3).reshape(h,ss,w,ss,3).mean((1,3));I=Image.fromarray((im*255).astype(np.uint8))
    if path:I.save(path)
    return I
def orbit(o,az,el,dist,ty=.45,fov=45,tar=None,**k):
    """az: 0=cənubdan baxış, 90=şərqdən"""
    P=o['P0'] if 'P0' in o else o['P'];c=(P.min(0)+P.max(0))/2
    if tar is None:tar=A(c[0],P[:,1].min()+(P[:,1].max()-P[:,1].min())*ty,c[2])
    a,e=math.radians(az),math.radians(el);return shot(o,np.asarray(tar)+dist*A(sin(a)*cos(e),sin(e),cos(a)*cos(e)),tar,fov=fov,**k)
def sheet(ims,path,cols=2):
    w,h=ims[0].size;r=(len(ims)+cols-1)//cols;S=Image.new('RGB',(w*cols,h*r))
    for i,m in enumerate(ims):S.paste(m,(i%cols*w,i//cols*h))
    S.save(path)
def look(m,views,path,ctx=0,cols=2,w=800,h=600,rays=24,ao=True,dist=14.,**k):
    import time;t=time.time();o=prep(m,rays=rays,ctx=ctx,ao=ao,dist=dist);P=np.concatenate(m.P);o['P0']=P;print(m.name,'tri',m.ntri(),'v',m.nv,'y',P[:,1].min().round(1),P[:,1].max().round(1),end=' ')
    T=o['T'][:m.ntri()];g=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);N=np.concatenate(m.N);print('ters',int(((g*N[T].mean(1)).sum(1)<=0).sum()),'nan',int(np.isnan(P).sum()+np.isnan(N).sum()),end=' ')
    sheet([orbit(o,*v[:4],**(dict(v[4]) if len(v)>4 else {}),w=w,h=h,**k) for v in views],path,cols);print('%.0fs'%(time.time()-t))
