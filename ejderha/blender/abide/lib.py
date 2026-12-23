# mesh qurucusu: divar hücrələri, tağlar, karnizlər, sütunlar, fırlanma və şəbəkə səthləri
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/pylib')
import numpy as np,shapely,mapbox_earcut as earcut
from contextlib import contextmanager
import data as D
pi=math.pi;cos=math.cos;sin=math.sin
A=lambda *a:np.array(a,float)
STONE,WHITE,GLASS,LED,DARK,GOLD,WOOD,WIN,LAMP,TILE,CONC,PAVE,GLAZE,LEAF,WATER,OLD,FLOOD=range(17)
def hexc(s):
    """sRGB hex -> xətti albedo"""
    if not isinstance(s,str):return np.asarray(s,float)
    s=s.lstrip('#');c=np.array([int(s[i:i+2],16)/255 for i in(0,2,4)]);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
DEF={STONE:hexc('d9c29a'),WHITE:hexc('ecebe6'),GLASS:hexc('5c7486'),LED:hexc('5a7485'),DARK:hexc('3a3d40'),GOLD:hexc('c79a3e'),WOOD:hexc('7a5232'),WIN:hexc('2c3a45'),LAMP:hexc('ffdf9e'),TILE:hexc('a5563a'),CONC:hexc('b9b6ae'),PAVE:hexc('a8a49a'),GLAZE:hexc('2f7f9e'),LEAF:hexc('3f5a2a'),WATER:hexc('2f5560'),OLD:hexc('b79c72'),FLOOD:hexc('d9c29a')}
def nrm(v,ax=-1):
    v=np.asarray(v,float);l=np.linalg.norm(v,axis=ax,keepdims=True);return v/np.where(l<1e-12,1,l)
def cw(p):
    """plan konturu: kənardan baxanda soldan sağa (xarici normal = (-dz,dx))"""
    p=np.asarray(p,float)
    if np.allclose(p[0],p[-1]):p=p[:-1]
    x,z=p[:,0],p[:,1];a=(x*np.roll(z,-1)-np.roll(x,-1)*z).sum()
    return p if a<0 else p[::-1]
class Mesh:
    def __init__(s,name):s.name=name;s.P=[];s.N=[];s.C=[];s.M=[];s.U=[];s.W=[];s.V=[];s.T=[];s.nv=0;s.X=[np.eye(4)];s.hide=[];s.solids=[];s.info={}
    # ---- çevirmə
    @contextmanager
    def at(s,x=0,y=0,z=0,rot=0,sc=1,M=None):
        """rot: Y ətrafında; yerli +z (çölə) -> (sin rot, cos rot) istiqaməti"""
        if M is None:
            sc=np.broadcast_to(np.asarray(sc,float),3);c,q=cos(rot),sin(rot);M=np.array([[c*sc[0],0,q*sc[2],x],[0,sc[1],0,y],[-q*sc[0],0,c*sc[2],z],[0,0,0,1.]])
        s.X.append(s.X[-1]@M)
        try:yield s
        finally:s.X.pop()
    def face(s,a,b,y=0):
        """a->b divar çərçivəsi: x soldan sağa, z çölə. qaytarır (kontekst, uzunluq)"""
        a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.hypot(*d);d=d/L
        M=np.array([[d[0],0,-d[1],a[0]],[0,1,0,y],[d[1],0,d[0],a[1]],[0,0,0,1.]]);return s.at(M=M),L
    def add(s,P,T,m,c=None,N=None,u=None,w=None,v=None):
        P=np.asarray(P,float).reshape(-1,3);T=np.asarray(T,np.int64).reshape(-1,3)
        if len(T)==0:return
        c=DEF[m] if c is None else (hexc(c) if isinstance(c,str) else c);X=s.X[-1];R=X[:3,:3];det=np.linalg.det(R)
        P=P@R.T+X[:3,3]
        if N is not None:N=nrm(np.asarray(N,float).reshape(-1,3)@np.linalg.inv(R))
        if det<0:T=T[:,::-1]
        a,b,d=P[T[:,0]],P[T[:,1]],P[T[:,2]];cr=np.cross(b-a,d-a);ar=np.linalg.norm(cr,axis=1);ok=ar>1e-5
        T=T[ok];cr=cr[ok]
        if len(T)==0:return
        cc=np.broadcast_to(np.asarray(c,float),(len(P),3));u=None if u is None else np.asarray(u,float).ravel();w=None if w is None else np.asarray(w,float).ravel();v=None if v is None else np.asarray(v,float).ravel()
        if N is None:
            n=nrm(cr);k=np.round(n*200).astype(np.int64);key=(k[:,0]*1000003+k[:,1])*1000003+k[:,2]
            # eyni normallı üzlər təpəni paylaşır
            q=np.stack([np.repeat(key,3),T.ravel()],1);uq,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
            vi=T.ravel()[ix];P=P[vi];N=np.repeat(n,3,0)[ix];cc=cc[vi];T=inv.reshape(-1,3)
            if u is not None:u=u[vi]
            if w is not None:w=w[vi]
            if v is not None:v=v[vi]
        else:
            us=np.unique(T);mp=np.full(len(P),-1);mp[us]=np.arange(len(us));P=P[us];N=N[us];cc=cc[us];T=mp[T]
            if u is not None:u=u[us]
            if w is not None:w=w[us]
            if v is not None:v=v[us]
        n=len(P);s.P.append(P);s.N.append(N);s.C.append(np.array(cc));s.M.append(np.full(n,m,np.uint8));s.U.append(np.full(n,np.nan) if u is None else u);s.W.append(np.full(n,np.nan) if w is None else w);s.V.append(np.full(n,np.nan) if v is None else v);s.T.append(T+s.nv);s.nv+=n
    def ntri(s):return sum(len(t) for t in s.T)
    def merge(s,o):
        """başqa mesh-i cari çərçivə ilə əlavə et"""
        X=s.X[-1];R=X[:3,:3];IR=np.linalg.inv(R);fl=np.linalg.det(R)<0
        P=np.concatenate(o.P)@R.T+X[:3,3];N=nrm(np.concatenate(o.N)@IR);T=np.concatenate(o.T)
        if fl:T=T[:,::-1]
        s.P.append(P);s.N.append(N);s.C.append(np.concatenate(o.C));s.M.append(np.concatenate(o.M));s.U.append(np.concatenate(o.U));s.W.append(np.concatenate(o.W));s.V.append(np.concatenate(o.V));s.T.append(T+s.nv);s.nv+=len(P)
    # ---- sadə formalar
    def quad(s,a,b,c,d,m,col=None):s.add([a,b,c,d],[[0,1,2],[0,2,3]],m,col)
    def box(s,x0,x1,y0,y1,z0,z1,m,c=None,skip=''):
        """skip: üz hərfləri l r b t n(arxa) f(ön)"""
        v=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]);F=dict(l=(0,1,3,2),r=(4,6,7,5),b=(0,4,5,1),t=(2,3,7,6),n=(0,2,6,4),f=(1,5,7,3));T=[]
        for k,q in F.items():
            if k not in skip:T+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
        s.add(v,T,m,c)
    def cbox(s,x,z,w,d,y0,y1,m,c=None,skip='b'):s.box(x-w/2,x+w/2,y0,y1,z-d/2,z+d/2,m,c,skip)
    def poly(s,ring,holes=(),plane='xy',off=0.,m=STONE,c=None,flip=False):
        """yastı çoxbucaqlı; xy: +z-ə baxır, xz: +y-ə baxır"""
        R=[np.asarray(r,float) for r in[ring,*holes]];R=[r[:-1] if np.allclose(r[0],r[-1]) else r for r in R];v=np.concatenate(R);T=earcut.triangulate_float64(v,np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1,3).astype(int)
        a,b,d=v[T[:,0]],v[T[:,1]],v[T[:,2]];ar=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0]);T[ar<0]=T[ar<0][:,::-1]
        if plane=='xy':P=np.c_[v,np.full(len(v),off)]
        else:P=np.c_[v[:,0],np.full(len(v),off),v[:,1]];T=T[:,::-1]
        s.add(P,T[:,::-1] if flip else T,m,c)
    def extrude(s,ring,y0,y1,m=STONE,c=None,top=True,bot=False,holes=(),mt=None,ct=None,smooth=0):
        """plan konturu -> divar + dam"""
        for k,r in enumerate([ring,*holes]):
            r=cw(r)
            if k:r=r[::-1]
            s.sweep(r,[(0,y0),(0,y1)],True,m,c,smooth=smooth)
        if top:s.poly(ring,holes,'xz',y1,m if mt is None else mt,c if ct is None else ct)
        if bot:s.poly(ring,holes,'xz',y0,m,c,flip=True)
    def sweep(s,path,prof,closed=True,m=STONE,c=None,smooth=0,ends=False,u0=0):
        """plan boyunca profil [(çölə,y)...] aşağıdan yuxarı. smooth: dərəcə həddi (plan küncləri)"""
        p=np.asarray(path,float)
        if closed and np.allclose(p[0],p[-1]):p=p[:-1]
        n=len(p);pr=np.asarray(prof,float);k=len(pr);nx=np.roll(p,-1,0) if closed else p[1:];d=nrm(nx-p[:len(nx)]);o=np.stack([-d[:,1],d[:,0]],1)  # seqment normalı
        ns=len(d);prv=np.roll(o,1,0) if closed else np.vstack([o[:1],o]);cur=o if closed else np.vstack([o,o[-1:]])
        mt=prv+cur;mt/=np.maximum((mt*cur).sum(1,keepdims=True),.25)   # mitre
        L=np.r_[0,np.cumsum(np.hypot(*(nx-p[:len(nx)]).T))]+u0
        V=np.zeros((n,k,3));V[...,0]=p[:,None,0]+mt[:,None,0]*pr[None,:,0];V[...,2]=p[:,None,1]+mt[:,None,1]*pr[None,:,0];V[...,1]=pr[None,:,1]
        dp=np.diff(pr,axis=0);pn=nrm(np.stack([dp[:,1],-dp[:,0]],1))   # (çölə,yuxarı)
        P=[];N=[];T=[];U=[];o2=0;vn=nrm(prv+cur);ct=cos(math.radians(smooth))
        for i in range(ns):
            j=(i+1)%n
            for q in range(k-1):
                if np.hypot(*dp[q])<1e-6:continue
                P+=[V[i,q],V[j,q],V[j,q+1],V[i,q+1]];na=vn[i] if smooth and (prv[i]*o[i]).sum()>ct else o[i];
                nx_=cur[j] if closed else (o[i+1] if i+1<ns else o[i]);nb=vn[j] if smooth and (nx_*o[i]).sum()>ct else o[i]
                A_=[na[0]*pn[q,0],pn[q,1],na[1]*pn[q,0]];B_=[nb[0]*pn[q,0],pn[q,1],nb[1]*pn[q,0]];N+=[A_,B_,B_,A_];T+=[(o2,o2+1,o2+2),(o2,o2+2,o2+3)];o2+=4;U+=[L[i],L[i+1],L[i+1],L[i]]
        if P:s.add(P,T,m,c,N=N,u=U)
        if ends and not closed:
            for i,fl in((0,0),(n-1,1)):
                e=V[i];base=np.array([[p[i,0],y,p[i,1]] for y in pr[:,1]]);q=np.vstack([e,base[::-1]]);t2=np.c_[np.r_[pr[:,0],np.zeros(k)],np.r_[pr[:,1],pr[::-1,1]]]
                try:t=earcut.triangulate_float64(t2,np.array([len(t2)],np.uint32)).reshape(-1,3).astype(int)
                except Exception:continue
                a,b,dd=t2[t[:,0]],t2[t[:,1]],t2[t[:,2]];ar=(b[:,0]-a[:,0])*(dd[:,1]-a[:,1])-(b[:,1]-a[:,1])*(dd[:,0]-a[:,0]);t[ar<0]=t[ar<0][:,::-1]
                s.add(q,t if not fl else t[:,::-1],m,c)
    def lathe(s,prof,n=12,m=STONE,c=None,x=0,z=0,a0=0,a1=2*pi,crease=35,flat=False,sx=1,sz=1,ph=0):
        """prof [(r,y)] aşağıdan yuxarı; kəskin künclər ayrılır"""
        pr=np.asarray(prof,float);full=abs(a1-a0-2*pi)<1e-6;an=np.linspace(a0,a1,n+1)+ph;cs=np.cos(an);sn=np.sin(an);dp=np.diff(pr,axis=0);keep=np.hypot(dp[:,0],dp[:,1])>1e-6
        pn=nrm(np.stack([dp[:,1],-dp[:,0]],1));R0=max(pr[:,0].max(),.01);P=[];N=[];T=[];U=[];o=0;cc=cos(math.radians(crease));idx=[q for q in range(len(dp)) if keep[q]]
        # bucaq artdıqca sağdan sola gedir -> sıra tərsinə
        for e,q in enumerate(idx):
            n0=pn[q];nA=nB=n0
            if e>0 and (pn[idx[e-1]]*n0).sum()>cc:nA=nrm(pn[idx[e-1]]+n0)
            if e+1<len(idx) and (pn[idx[e+1]]*n0).sum()>cc:nB=nrm(pn[idx[e+1]]+n0)
            if flat:
                for i in range(n):
                    P+=[[pr[q,0]*cs[i],pr[q,1],pr[q,0]*sn[i]],[pr[q,0]*cs[i+1],pr[q,1],pr[q,0]*sn[i+1]],[pr[q+1,0]*cs[i+1],pr[q+1,1],pr[q+1,0]*sn[i+1]],[pr[q+1,0]*cs[i],pr[q+1,1],pr[q+1,0]*sn[i]]]
                    am=(an[i]+an[i+1])/2;f=[cos(am)*n0[0],n0[1],sin(am)*n0[0]];N+=[f]*4;T+=[(o,o+2,o+1),(o,o+3,o+2)];o+=4;U+=[an[i]*R0,an[i+1]*R0,an[i+1]*R0,an[i]*R0]
            else:
                for y,rr,nn in((pr[q,1],pr[q,0],nA),(pr[q+1,1],pr[q+1,0],nB)):
                    P+=np.stack([rr*cs,np.full(n+1,y),rr*sn],1).tolist();N+=np.stack([cs*nn[0],np.full(n+1,nn[1]),sn*nn[0]],1).tolist();U+=(an*R0).tolist()
                k=n+1
                for i in range(n):
                    a,b,g,h=o+i,o+i+1,o+k+i+1,o+k+i
                    if pr[q,0]>1e-6:T.append((a,g,b))
                    if pr[q+1,0]>1e-6:T.append((a,h,g))
                o+=2*k
        P=np.array(P);N=np.array(N);P[:,0]*=sx;P[:,2]*=sz;N[:,0]/=sx;N[:,2]/=sz;P[:,0]+=x;P[:,2]+=z;s.add(P,T,m,c,N=N,u=np.array(U))
    def grid(s,P,m,c=None,closed=False,flip=False,u=None,w=None,N=None,mask=None,smooth=True):
        """P[i,j,3]: i sola-sağa, j aşağı-yuxarı (kənardan baxanda) -> CCW"""
        P=np.asarray(P,float);nu,nv=P.shape[:2]
        if N is None and smooth:
            Q=np.concatenate([P[-2:-1],P,P[1:2]],0) if closed else P
            du=(Q[2:]-Q[:-2]) if closed else np.gradient(P,axis=0);dv=np.gradient(P,axis=1) if nv>1 else 0
            N=np.cross(du,dv);bad=np.linalg.norm(N,axis=2)<1e-9
            for _ in range(3):
                if not bad.any():break
                M_=np.where(bad[...,None],0,N);S=np.zeros_like(N);
                for ax,sh in((0,1),(0,-1),(1,1),(1,-1)):
                    R=np.roll(nrm(M_),sh,ax);S+=R
                N=np.where(bad[...,None],S,N);bad=np.linalg.norm(N,axis=2)<1e-9
            N=nrm(N)
            if flip:N=-N
        i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij');a=(i*nv+j).ravel();b=a+nv;T=np.concatenate([np.stack([a,b,b+1],1),np.stack([a,b+1,a+1],1)])
        if mask is not None:
            k=np.asarray(mask,bool).ravel();T=T[np.r_[k,k]]
        if flip:T=T[:,::-1]
        cc=c if c is None or isinstance(c,str) or np.ndim(c)==1 else np.asarray(c).reshape(-1,3)
        s.add(P.reshape(-1,3),T,m,cc,N=None if N is None else N.reshape(-1,3),u=None if u is None else np.asarray(u).ravel(),w=None if w is None else np.asarray(w).ravel())
    # ---- memarlıq
    def ring(s,lp0,lp1,z0,z1,m,c=None,smooth=30,flip=False):
        """iki qapalı kontur arasında lent (xy müstəvisində konturlar, z0->z1). lp CCW"""
        a=np.asarray(lp0,float);b=np.asarray(lp1,float);n=len(a);P=[];N=[];T=[];o=0
        A_=np.c_[a,np.full(n,z0)];B_=np.c_[b,np.full(n,z1)];fn=[]
        for i in range(n):
            j=(i+1)%n;f=np.cross(A_[j]-A_[i],B_[i]-A_[i])
            if np.linalg.norm(f)<1e-9:f=np.cross(B_[j]-B_[i],B_[i]-A_[i])
            fn.append(nrm(f))
        ct=cos(math.radians(smooth))
        for i in range(n):
            j=(i+1)%n;f=fn[i];na=nrm(f+fn[i-1]) if (f*fn[i-1]).sum()>ct else f;nb=nrm(f+fn[j]) if (f*fn[j]).sum()>ct else f
            P+=[A_[i],A_[j],B_[j],B_[i]];N+=[na,nb,nb,na];T+=[(o,o+1,o+2),(o,o+2,o+3)];o+=4
        if flip:T=[t[::-1] for t in T];N=[-q for q in N]
        s.add(P,T,m,c,N=N)
    def cell(s,x0,x1,y0,y1,hole=None,depth=.3,m=STONE,c=None,pane=WIN,pc=None,mr=None,cr=None,z=0,arch=0,archp=.12,ma=None,ca=None,mull=0,trans=(),bars=DARK,bc=None,back=True,bw=.08,rear=None):
        """divar hücrəsi + oyuq. hole: CCW kontur (mütləq x,y). arch: çərçivə eni"""
        R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        if hole is None:s.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),m,c);return
        h=np.asarray(hole,float)
        on=abs(h[:,1]-y0)<1e-4
        if on.sum()>=2:   # yerə qədər oyuq: konturu bir çoxbucaqlı kimi
            i0=int(np.argmin(np.where(on,h[:,0],1e9)));i1=int(np.argmax(np.where(on,h[:,0],-1e9)));n=len(h);q=[];k=i1
            while True:
                q.append(h[k]);
                if k==i0:break
                k=(k+1)%n
            q=np.array(q)  # sağ alt -> yuxarı -> sol alt
            r=[(x0,y0)]+[tuple(v) for v in q[::-1]]+[(x1,y0),(x1,y1),(x0,y1)];s.poly(r,(),'xy',z,m,c)
        else:
            b=[h[:,0].min(),h[:,0].max(),h[:,1].min(),h[:,1].max()];g=[min(.45,q*.5) for q in(b[0]-x0,x1-b[1],b[2]-y0,y1-b[3])]
            if min(g)>.06 and max(b[0]-x0,b[2]-y0,y1-b[3])>.7:
                k=[(b[0]-g[0],b[2]-g[2]),(b[1]+g[1],b[2]-g[2]),(b[1]+g[1],b[3]+g[3]),(b[0]-g[0],b[3]+g[3])]
                for i in range(4):s.quad((*R[i],z),(*R[(i+1)%4],z),(*k[(i+1)%4],z),(*k[i],z),m,c)
                s.poly(k,[h],'xy',z,m,c)
            else:s.poly(R,[h],'xy',z,m,c)
        if depth:s.ring(h[::-1],h[::-1],z,z-depth,m if mr is None else mr,c if cr is None else cr,flip=True) if False else s.ring(h,h,z-depth,z,m if mr is None else mr,(c if cr is None else cr),flip=True)
        if back and pane is not None:s.poly(h,(),'xy',z-depth,pane,pc)
        if (pane is None if rear is None else rear):
            if on.sum()>=2:s.poly(r,(),'xy',z-depth,m,c,flip=True)
            else:s.poly(R,[h],'xy',z-depth,m,c,flip=True)
        if arch:s.archivolt(h,arch,archp,z,m if ma is None else ma,c if ca is None else ca)
        if mull or len(trans):
            a,b=h[:,0].min(),h[:,0].max();e,f=h[:,1].min(),h[:,1].max();zz=z-depth+.05
            hp=shapely.Polygon(h)
            for k in range(1,mull+1):
                X=a+(b-a)*k/(mull+1);l=shapely.LineString([(X,e-1),(X,f+1)]).intersection(hp)
                if l.length>.05:q=l.bounds;s.quad((X-bw/2,q[1],zz),(X+bw/2,q[1],zz),(X+bw/2,q[3],zz),(X-bw/2,q[3],zz),bars,bc)
            for t in trans:
                Y=e+(f-e)*t if t<=1 else e+t;l=shapely.LineString([(a-1,Y),(b+1,Y)]).intersection(hp)
                if l.length>.05:q=l.bounds;s.quad((q[0],Y-bw/2,zz),(q[2],Y-bw/2,zz),(q[2],Y+bw/2,zz),(q[0],Y+bw/2,zz),bars,bc)
    def archivolt(s,h,w,p,z=0,m=STONE,c=None,openb=True):
        """oyuq ətrafında qabarıq çərçivə (alt kənarsız)"""
        h=np.asarray(h,float);n=len(h);d=nrm(np.roll(h,-1,0)-h);o=np.stack([d[:,1],-d[:,0]],1);v=o+np.roll(o,1,0);v/=np.maximum((v*o).sum(1,keepdims=True),.35);H=h+v*w
        yb=h[:,1].min()
        if openb:H[:,1]=np.maximum(H[:,1],yb)
        P=[];T=[];k=0
        for i in range(n):
            j=(i+1)%n
            if openb and abs(h[i,1]-yb)<1e-4 and abs(h[j,1]-yb)<1e-4:continue
            a,b,B,A_=h[i],h[j],H[j],H[i];zz=z+p
            P+=[[*a,zz],[*A_,zz],[*B,zz],[*b,zz],[*A_,z],[*B,z],[*a,z],[*b,z]];T+=[(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+5),(k+1,k+5,k+2)]+([(k,k+3,k+7),(k,k+7,k+6)] if p>.13 else []);k+=8
        if P:s.add(P,T,m,c)
    def column(s,x,z,y0,y1,r,n=10,m=STONE,c=None,base=True,cap=True,ent=.88,sq=True):
        h=y1-y0;p=[];bh=min(r*.9,h*.08) if base else 0;ch=min(r*1.5,h*.12) if cap else 0;ya=y0
        if base:
            if sq:s.cbox(x,z,2.7*r,2.7*r,y0,y0+bh*.45,m,c);ya=y0+bh*.45
            p+=[(r*1.3,ya),(r*1.34,ya+bh*.2),(r*1.12,y0+bh)]
        yb=y1-ch
        if not p:p=[(r,y0)]
        p+=[(r,y0+bh+.01),(r*(1+ent)/2+r*.03,(y0+yb)/2),(r*ent,yb)]
        if cap:p+=[(r*ent*1.12,yb+ch*.08),(r*ent,yb+ch*.14),(r*1.0,yb+ch*.5),(r*1.38,yb+ch*.78)]
        else:p+=[(r*ent,y1)]
        s.lathe(p,n,m,c,x,z)
        if cap:s.cbox(x,z,2.9*r,2.9*r,yb+ch*.78,y1,m,c,skip='')
    def balus(s,path,y,h=.95,closed=False,m=STONE,c=None,step=.55,t=.22,post=4.):
        """məhəccər: alt/üst rels + balyasinlər + dirəklər"""
        p=np.asarray(path,float);q=np.vstack([p,p[:1]]) if closed else p
        for a,b in zip(q[:-1],q[1:]):
            ctx,L=s.face(a,b,y)
            with ctx:
                s.box(0,L,0,h*.16,-t/2,t/2,m,c,'blr');s.box(0,L,h*.82,h,-t*.65,t*.65,m,c,'lr')
                k=max(1,int(round(L/post)))
                for i in range(k+1):X=L*i/k;s.box(X-t*.7,X+t*.7,0,h*1.06,-t*.75,t*.75,m,c,'b')
                nn=int(L/step)
                for i in range(nn):X=(i+.5)*L/nn;s.lathe([(t*.38,h*.16),(t*.24,h*.82)],4,m,c,X,0,flat=False)
    def dome(s,r,y0,h,m,c=None,n=32,k=10,x=0,z=0,kind='round',ribs=0,rib=.03):
        t=np.linspace(0,1,k+1)
        if kind=='round':R=r*np.cos(t*pi/2);Y=h*np.sin(t*pi/2)
        elif kind=='point':  # sivri şərq günbəzi
            a=t*pi/2;R=r*np.cos(a)**.82*(1-.0*t);Y=h*(.86*np.sin(a)+.14*t**3)
        elif kind=='bulb':
            a=t;R=r*np.interp(a,[0,.1,.25,.4,.55,.7,.82,.92,1],[.9,.99,1.0,.93,.78,.55,.33,.15,0]);Y=h*a
        R[-1]=0
        if not ribs:s.lathe(np.stack([R,y0+Y],1),n,m,c,x,z,crease=60)
        else:
            nn=n;an=-np.linspace(0,2*pi,nn+1);f=1+rib*np.abs(np.cos(an*ribs/2));P=np.stack([x+np.outer(np.cos(an)*f,R),y0+np.tile(Y,(nn+1,1)),z+np.outer(np.sin(an)*f,R)],2);s.grid(P,m,c,closed=True)
# ---- oyuq konturları (CCW, aşağı soldan başlayır), alt mərkəz (x,y)
def rect(x,y,w,h):return A((x-w/2,y),(x+w/2,y),(x+w/2,y+h),(x-w/2,y+h)).reshape(-1,2)
def arch(x,y,w,h,n=10,k=1.):
    """yarımdairəvi tağ; k: qalxma/(w/2)"""
    r=w/2;s=y+h-r*k;a=np.linspace(0,pi,n+1);return np.vstack([[(x-r,y),(x+r,y)],np.stack([x+r*np.cos(a),s+r*k*np.sin(a)],1)])
def ogive(x,y,w,h,n=5,k=1.15):
    """sivri tağ (iki mərkəzli). k: qalxma/(w/2)"""
    r=w/2;s=y+h-r*k;R=(r*r*(1+k*k))/(2*r);cx=R-r;a=np.linspace(0,math.asin(min(1,k*r/R)),n+1);xr=-cx+R*np.cos(a);yr=R*np.sin(a);rt=np.stack([x+xr,s+yr],1);lt=np.stack([x-xr[:-1][::-1],s+yr[:-1][::-1]],1);return np.vstack([[(x-r,y),(x+r,y)],rt,lt])
def tudor(x,y,w,h,k=.75,n=5):
    """şərq dördmərkəzli (keyli) tağ"""
    r=w/2;s=y+h-r*k;t=np.linspace(0,1,2*n+1);X=r*(1-t);Y=r*k*np.where(t<.5,np.sin(np.minimum(t/.5,1)*pi/2)*.72,.72+.28*((t-.5)/.5)**1.0);X=r*np.where(t<.5,np.cos(t/.5*pi/2*.62),cos(pi/2*.62)*(1-(t-.5)/.5))
    rt=np.stack([x+X,s+Y],1);lt=np.stack([x-X[:-1][::-1],s+Y[:-1][::-1]],1);return np.vstack([[(x-r,y),(x+r,y)],rt,lt])
def ogee(x,y,w,h,n=5):
    """Venesiya qotikası: dilimli / S-tağ"""
    r=w/2;s=y+h-w*.95;t=np.linspace(0,1,2*n+1);X=r*np.array([1-.0*q if q<.02 else (cos(q/.55*pi/2*.72) if q<.55 else cos(pi/2*.72)*(1-(q-.55)/.45)**1.6) for q in t]);Y=w*.95*np.array([.55*sin(q/.55*pi/2) if q<.55 else .55+.45*((q-.55)/.45)**1.25 for q in t])
    rt=np.stack([x+X,s+Y],1);lt=np.stack([x-X[:-1][::-1],s+Y[:-1][::-1]],1);return np.vstack([[(x-r,y),(x+r,y)],rt,lt])
def circ(x,y,r,n=16):a=np.linspace(0,2*pi,n,endpoint=False);return np.stack([x+r*np.cos(a),y+r*np.sin(a)],1)
def shift(l,dx,dy):return np.asarray(l)+np.array([dx,dy])
CORN=lambda h,p:[(0,0),(p*.12,0),(p*.12,h*.18),(p*.3,h*.3),(p*.3,h*.45),(p*.78,h*.6),(p*.78,h*.78),(p,h*.86),(p,h),(0,h*1.04)]
def corn(y,h,p):return [(a,y+b) for a,b in CORN(h,p)]
def band(y,h,p):return [(0,y),(p,y),(p,y+h),(0,y+h)]
def noise3(p,seed=0):
    r=np.random.default_rng(seed);o=0;
    for f in(.05,.13,.31):
        k=r.normal(size=(5,3))*f*2;ph=r.uniform(0,6.28,5);o=o+np.sin(p@k.T+ph).mean(1)*.9
    return o/3
# ---- AO (embree)
def bake(P,N,T,extra=None,rays=48,dist=14.,power=1.,seed=1):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    c0=P.mean(0);sc=rs.EmbreeScene();TriangleMesh(sc,(P-c0)[T].astype(np.float32))
    if extra is not None:TriangleMesh(sc,(extra-c0).astype(np.float32))
    ce=P[T].mean(1);S=np.zeros_like(P);k=np.zeros(len(P))
    for i in range(3):np.add.at(S,T[:,i],ce);np.add.at(k,T[:,i],1)
    dr=S/np.maximum(k,1)[:,None]-P;l=np.linalg.norm(dr,axis=1,keepdims=True)
    rng=np.random.default_rng(seed);up=np.where(np.abs(N[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);tx=nrm(np.cross(up,N));ty=np.cross(N,tx);OC=np.zeros(len(P))
    for st,fr,wt,nr,up_ in((.12,.25,.4,rays//2,.03),(1.1,.40,.6,rays-rays//2,.16)):
        O=P+dr*np.minimum(fr,st/np.maximum(l,1e-6))+N*up_-c0;u=(np.arange(nr)+.5)/nr;ph=np.arange(nr)*2.399963;r=np.sqrt(u);L=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-u)],1);rot=rng.uniform(0,2*pi,len(P));occ=np.zeros(len(P))
        for q in range(nr):
            a,b,cz=L[q];x=a*np.cos(rot)-b*np.sin(rot);y=a*np.sin(rot)+b*np.cos(rot);d=tx*x[:,None]+ty*y[:,None]+N*cz
            t=sc.run(O.astype(np.float32),d.astype(np.float32),query='DISTANCE',dists=np.full(len(P),dist,np.float32));t=np.asarray(t,float)
            occ+=np.where(t<dist*.999,(1-np.sqrt(np.clip(t/dist,0,1)))**.7,0)
        OC+=wt*occ/nr
    occ=OC*rays
    ao=1-occ/rays;ao=np.clip(ao,0,1)**power;return ao/(1-.35*(1-ao))
def curtain(s,path,y0,y1,fh,band=.7,rec=.25,fin=0,finw=.14,find=.3,mg=GLASS,cg=None,mb=WHITE,cb=None,mf=DARK,cf=None,closed=True,smooth=0,cap=True,inset=0):
    """mərtəbə-mərtəbə şüşə fasad: şüşə zolaq + qabarıq döşəmə zolağı + şaquli qabırğalar"""
    n=max(1,int(round((y1-y0)/fh)));fh=(y1-y0)/n
    for i in range(n):
        y=y0+i*fh;s.sweep(path,[(-rec,y+band),(-rec,y+fh)],closed,mg,cg,smooth=smooth);s.sweep(path,[(-rec,y),(0,y),(0,y+band),(-rec,y+band)],closed,mb,cb,smooth=smooth)
    if fin:
        p=np.asarray(path,float);q=np.vstack([p,p[:1]]) if closed else p
        for a,b in zip(q[:-1],q[1:]):
            if np.hypot(*(b-a))<fin*.5:continue
            cx,L=s.face(a,b);k=max(1,int(round(L/fin)))
            with cx:
                for j in range(k):X=(j+.5)*L/k;s.box(X-finw/2,X+finw/2,y0,y1,-rec,find,mf,cf,'bnt')
Mesh.curtain=curtain
def resample(p,step,closed=True):
    p=np.asarray(p,float)
    if closed:p=np.vstack([p,p[:1]])
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(3,int(round(L[-1]/step)));t=np.linspace(0,L[-1],n+1);q=np.stack([np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])],1);return q[:-1] if closed else q
def smoothp(p,it=2,closed=True):
    """Chaikin"""
    p=np.asarray(p,float)
    for _ in range(it):
        q=np.roll(p,-1,0) if closed else p[1:];a=p if closed else p[:-1];r=np.stack([a*.75+q*.25,a*.25+q*.75],1).reshape(-1,2);p=r if closed else np.vstack([p[:1],r,p[-1:]])
    return p
def ringxz(poly):return np.array(poly.exterior.coords)[:-1]
def base_y(p,pad=1.5):p=np.asarray(p,float);y=D.h(p[:,0],p[:,1]);return float(y.min()-pad),float(y.max())
def rail(s,path,y,h=1.1,closed=True,m=GLASS,c='8fa3ad',cap=True):
    """nazik iki üzlü məhəccər"""
    p=np.asarray(path,float);s.sweep(p,[(0,y),(0,y+h)],closed,m,c);s.sweep(p[::-1],[(.06,y),(.06,y+h)],closed,m,c)
    if cap:s.sweep(p,[(-.08,y+h),(.04,y+h),(.04,y+h+.07),(-.08,y+h+.07),(-.08,y+h)],closed,DARK,'b8bcbc')
Mesh.rail=rail
KIND=dict(rect=rect,arch=arch,ogive=ogive,tudor=tudor,ogee=ogee)
def facade(s,a,b,y0,rows,m=STONE,c=None,z=0,yb=None):
    """a->b divarı sıra-sıra: rows=[(hündürlük, None|dict(...))]. yb: ilk sıranın altı (yamac üçün aşağı uzadılır)"""
    ctx,L=s.face(a,b)
    with ctx:
        if yb is not None and yb<y0:s.quad((0,yb,z),(L,yb,z),(L,y0,z),(0,y0,z),m,c)
        y=y0
        for h,sp in rows:
            if sp is None:
                k=max(1,int(L/8));[s.quad((L*i/k,y,z),(L*(i+1)/k,y,z),(L*(i+1)/k,y+h,z),(L*i/k,y+h,z),m,c) for i in range(k)]
            else:
                q=dict(sp);mg=q.pop('margin',0);n=q.pop('n',None);bw=q.pop('bw',3.5);sk=q.pop('skip',None);kd=q.pop('kind','rect');w=q.pop('w',1.2);hh=q.pop('h',2.);sill=q.pop('sill',.9);sb=q.pop('sillb',False);hood=q.pop('hood',0);kw=q.pop('kw',{});pair=q.pop('pair',0);cc=q.pop('c',c);mm=q.pop('m',m);extra=q.pop('fn',None)
                LL=L-2*mg;n=n or max(1,int(round(LL/bw)));B=LL/n
                if mg:
                    for X in(0,L-mg):s.quad((X,y,z),(X+mg,y,z),(X+mg,y+h,z),(X,y+h,z),mm,cc)
                for i in range(n):
                    x0=mg+i*B;xc=x0+B/2
                    if sk and sk(i,n):s.quad((x0,y,z),(x0+B,y,z),(x0+B,y+h,z),(x0,y+h,z),mm,cc);continue
                    ww=min(w,B*.86)
                    if pair:   # qoşa pəncərə
                        for t in range(pair):
                            xa=x0+B*t/pair;xb=x0+B*(t+1)/pair;off=(pair-1)/2;xm=xc+(t-off)*(w+pair_gap(q));s.cell(x0 if t==0 else xc+(t-off-.5)*(w+pair_gap(q)),x0+B if t==pair-1 else xc+(t-off+.5)*(w+pair_gap(q)),y,y+h,KIND[kd](xm,y+sill,w,hh,**kw),m=mm,c=cc,z=z,**{k:v for k,v in q.items() if k!='gap'})
                    else:s.cell(x0,x0+B,y,y+h,KIND[kd](xc,y+sill,ww,hh,**kw),m=mm,c=cc,z=z,**q)
                    W2=(ww if not pair else pair*(w+pair_gap(q)))/2
                    if sb:s.box(xc-W2-.18,xc+W2+.18,y+sill-.16,y+sill,z,z+.16,mm,cc,'n')
                    if hood:
                        yy=y+sill+hh+.18;s.box(xc-W2-.25,xc+W2+.25,yy,yy+.14,z,z+.18,mm,cc,'n');
                        if hood==2:s.add([(xc-W2-.3,yy+.14,z+.22),(xc+W2+.3,yy+.14,z+.22),(xc,yy+.62,z+.22),(xc-W2-.3,yy+.14,z),(xc+W2+.3,yy+.14,z),(xc,yy+.62,z)],[(0,1,2),(0,2,5),(0,5,3),(1,4,5),(1,5,2)],mm,cc)
                    if extra:extra(s,i,n,x0,B,y,h)
            y+=h
    return y
def pair_gap(q):return q.get('gap',.25)
Mesh.facade=facade
def minaret(m,x,z,y0,h,r,c=None,bal=None,mat=STONE,top=.24,n=20,rings=(),capc=None,ribs=0,cap='dome'):
    """silindrik minarə: gövdə, stalaktitli eyvan (şərəfə), baş hissə, günbəz"""
    hb=h*(1-top);R=r*.86;p=[(r*1.12,y0),(r*1.12,y0+h*.03),(r,y0+h*.045),(R,y0+hb)]
    m.lathe(p,n,mat,c,x,z)
    for f,t in rings:
        rr=r+(R-r)*f;yy=y0+hb*f;m.lathe([(rr*.98,yy),(rr*1.05,yy),(rr*1.05,yy+t),(rr*.98,yy+t)],n,mat,c,x,z)
    # muqarnas pillələri
    y=y0+hb;q=[(R*.98,y-h*.06)]
    for k in range(4):f=(k+1)/4;q+=[(R*(1+.17*(k+.2)),y-h*.06+h*.018*(k+.55)),(R*(1+.17*(k+1)),y-h*.06+h*.018*(k+1))]
    m.lathe(q,n,mat,c,x,z,crease=5);rb=R*1.70
    for k in range(3):   # stalaktit dişləri
        rr=R*(1.08+.17*(k+.4));yy=y-h*.06+h*.018*(k+.2)
        for i in range(n):
            a=2*pi*(i+.5*(k%2))/n
            with m.at(x+cos(a)*rr,yy,z+sin(a)*rr,pi/2-a):m.add([(-.09*r,0,.02),(.09*r,0,.02),(0,-.16*r,0),(-.09*r,h*.018,.13*r),(.09*r,h*.018,.13*r),(-.09*r,h*.018,-.05*r),(.09*r,h*.018,-.05*r)],[(0,2,1),(0,1,4),(0,4,3),(0,3,5),(1,6,4)],mat,c)
    m.lathe([(rb*.95,y+h*.012),(rb,y+h*.012),(rb,y+h*.02),(rb*.93,y+h*.02),(rb*.93,y+h*.02+1.0),(rb*.97,y+h*.02+1.0),(rb*.97,y+h*.02+1.12),(rb*.82,y+h*.02+1.12),(rb*.82,y+h*.018),(0,y+h*.018)],n,mat,c,x,z,crease=20)
    ru=R*.66;yt=y0+h-ru*1.6;m.lathe([(ru,y+h*.018),(ru,yt-.3),(ru*1.18,yt-.12),(ru*1.18,yt)],n,mat,c,x,z)
    # qapı oyuğu
    a=0
    with m.at(x,y+h*.02,z+ru*.98):m.poly(tudor(0,0,ru*.9,min(1.8,yt-y-.4)),(),'xy',.03,WIN)
    if cap=='dome':m.dome(ru*1.12,yt,ru*1.5,mat if capc is None else GLAZE,c if capc is None else capc,n,8,x,z,'point')
    else:m.lathe([(ru*1.2,yt),(0,yt+ru*2.6)],n,mat if capc is None else GLAZE,c if capc is None else capc,x,z,crease=5)
    m.lathe([(.05*r,y0+h),(.12*r,y0+h+.15),(.03*r,y0+h+.35),(.02*r,y0+h+1.1),(0,y0+h+1.15)],6,GOLD,None,x,z)
def roundcols(m,pts,y0,y1,r,**k):
    for x,z in pts:m.column(x,z,y0,y1,r,**k)
def merlon(m,w,h,t,c=None,mat=OLD,n=5):
    """dairəvi başlıqlı diş, yerli xy"""
    k=arch(0,0,w,h,n,.9);m.poly(k,(),'xy',t/2,mat,c);
    m.ring(k,k,-t/2,t/2,mat,c,smooth=40)
    P=k[::-1].copy()
    m.poly(k,(),'xy',-t/2,mat,c,flip=True)

def fence(s,path,h,t=.7,closed=False,m=OLD,c=None,cc=None,cap=.12,step=2.5,deep=1.6,ch=.22):
    """relyefi izləyən hasar divarı, künclər mitrlə"""
    p=np.asarray(path,float)
    if closed and np.allclose(p[0],p[-1]):p=p[:-1]
    q=[];n0=len(p)
    for i in range(n0 if closed else n0-1):
        a,b=p[i],p[(i+1)%n0];k=max(1,int(np.hypot(*(b-a))/step));q+=[a+(b-a)*j/k for j in range(k)]
    q.append(p[0] if closed else p[-1]);q=np.array(q);d=nrm(np.diff(q,axis=0));o=np.stack([-d[:,1],d[:,0]],1);A0=np.vstack([o[-1:] if closed else o[:1],o]);B0=np.vstack([o,o[:1] if closed else o[-1:]]);mt=A0+B0;mt/=np.maximum((mt*B0).sum(1,keepdims=True),.3)
    g=D.h(q[:,0],q[:,1]);top=g+h;S=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    def row(e,y):return np.column_stack([q[:,0]+mt[:,0]*e,y,q[:,1]+mt[:,1]*e])
    e=t/2;cc=c if cc is None else cc
    for pr in([(e,-1,0),(e,0,0)],[(-e,0,0),(-e,-1,0)]):
        r=[row(x,top-ch if f==0 else g-deep) for x,f,_ in pr];s.grid(np.stack(r,1),m,c,u=np.stack([S,S],1),smooth=False)
    ln=[row(e,top-ch),row(e+cap,top-ch),row(e+cap,top),row(-e-cap,top),row(-e-cap,top-ch),row(-e,top-ch)]
    for a,b in zip(ln[:-1],ln[1:]):s.grid(np.stack([a,b],1),m,cc,u=np.stack([S,S],1),smooth=False)
    if not closed:
        for i,fl in((0,1),(len(q)-1,0)):
            v=[row(e,g-deep)[i],row(-e,g-deep)[i],row(-e,top)[i],row(e,top)[i]];s.quad(*(v if not fl else v[::-1]),m,c)
Mesh.fence=fence
