# modelling toolkit: B-spline cages (same limit surface as subdivision), line-art cutting through constrained Delaunay, primitives, AO, export
import bpy, numpy as np, math, json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
PAINT,FIX,GLASS,RUB,CHR,HEAD,TAIL,LIT,WOOD,SAIL,NAV=range(11)
A=np.array
def hx(h):
    c=A([int(h[i:i+2],16)/255 for i in(0,2,4)]);return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
WHITE=A([.92]*3)
def nz(v): 
    v=np.asarray(v,float);return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
# ---------------------------------------------------------------- soup
class Soup:
    def __init__(s): s.P=[];s.N=[];s.C=[];s.M=[]
    def tris(s,P,mat,col,N=None):
        P=np.asarray(P,float).reshape(-1,3,3)
        if not len(P): return s
        fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(fn,axis=1);ok=l>1e-9
        if N is None: N=np.repeat(nz(fn)[:,None],3,1)
        N=np.asarray(N,float).reshape(-1,3,3)
        s.P.append(P[ok]);s.N.append(N[ok]);n=ok.sum()
        col=np.asarray(col,float);s.C.append(np.broadcast_to(col if col.ndim==2 else col[None],(len(P),3))[ok].copy());m=np.broadcast_to(np.asarray(mat),(len(P),))[ok].copy();s.M.append(m);return s
    def mesh(s,V,F,mat,col,ang=0):
        V=np.asarray(V,float);T=[];Nn=[];cn=corner_normals(V,F,ang)
        for f,n in zip(F,cn):
            for i in range(1,len(f)-1): T.append(V[[f[0],f[i],f[i+1]]]);Nn.append(n[[0,i,i+1]])
        return s.tris(A(T),mat,col,A(Nn)) if T else s
    def add(s,o,M=None,t=(0,0,0),flip=False):
        """append another soup, transformed by 3x3 M and translation"""
        if not o.P: return s
        P,N,C,Mt=o.arr()
        if M is not None:
            M=np.asarray(M,float);P=P@M.T;N=nz(N@np.linalg.inv(M))
            if np.linalg.det(M)<0: P=P[:,::-1];N=N[:,::-1]
        s.P.append(P+A(t,float));s.N.append(N);s.C.append(C);s.M.append(Mt);return s
    def mirror(s,o): return s.add(o,np.diag([-1.,1,1]))
    def both(s,o): s.add(o);return s.mirror(o)
    def arr(s): return np.concatenate(s.P),np.concatenate(s.N),np.concatenate(s.C),np.concatenate(s.M)
    @property
    def n(s): return sum(len(p) for p in s.P)
def corner_normals(V,F,ang):
    fn=[];inc={}
    for k,f in enumerate(F):
        p=V[list(f)];n=np.cross(p,np.roll(p,-1,0)).sum(0);fn.append(n)
        for i in f: inc.setdefault(i,[]).append(k)
    fn=A(fn);un=nz(fn);c=math.cos(math.radians(ang))-1e-6;out=[]
    for k,f in enumerate(F):
        if ang<=0: out.append(np.repeat(un[k][None],len(f),0));continue
        r=[]
        for i in f:
            q=inc[i];w=(un[q]@un[k])>=c;r.append((fn[q]*w[:,None]).sum(0))
        out.append(nz(A(r)))
    return out
def rot(ax,a):
    c,s=math.cos(a),math.sin(a)
    return A({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],float)
# ---------------------------------------------------------------- primitives
def box(c,d,ch=0,top=None):
    """box: centre, size, chamfer; top=(sx,sz) scale of the top face"""
    x,y,z=[q/2 for q in d];c=A(c,float)
    if not ch:
        V=[(sx*x,sy*y,sz*z) for sy in(-1,1) for sz in(-1,1) for sx in(-1,1)]
        F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        V=A(V)
    else:
        V=[];ix={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for a in range(3):
                        p=[sx*x,sy*y,sz*z]
                        for b in range(3):
                            if b!=a: p[b]-=[sx,sy,sz][b]*min(ch,.45*d[b])
                        ix[sx,sy,sz,a]=len(V);V.append(p)
        F=[]
        for a in range(3):
            b,e=(a+1)%3,(a+2)%3
            for s in(-1,1):
                q=[]
                for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):
                    k=[0]*3;k[a]=s;k[b]=u;k[e]=v;q.append(ix[(*k,a)])
                F.append(q if s>0 else q[::-1])
        for a in range(3):
            b,e=(a+1)%3,(a+2)%3
            for u in(-1,1):
                for v in(-1,1):
                    k0=[0]*3;k0[a]=-1;k0[b]=u;k0[e]=v;k1=list(k0);k1[a]=1
                    F.append([ix[(*k0,b)],ix[(*k1,b)],ix[(*k1,e)],ix[(*k0,e)]])
        for k in [(i,j,l) for i in(-1,1) for j in(-1,1) for l in(-1,1)]: F.append([ix[(*k,a)] for a in range(3)])
        V=A(V)
        for i,f in enumerate(F):
            p=V[f];n=np.cross(p,np.roll(p,-1,0)).sum(0)
            if n@p.mean(0)<0: F[i]=f[::-1]
    if top is not None:
        t=(V[:,1]+y)/(2*y);V[:,0]*=1+(top[0]-1)*t;V[:,2]*=1+(top[1]-1)*t
    return V+c,F
def frame(d):
    d=nz(d);u=A([0,1,0.]) if abs(d[1])<.9 else A([1,0,0.]);a=nz(np.cross(u,d));return a,np.cross(d,a),d
def cyl(p0,p1,r0,r1=None,n=8,caps=3,ph=0):
    p0,p1=A(p0,float),A(p1,float);r1=r0 if r1 is None else r1;a,b,d=frame(p1-p0)
    th=np.arange(n)/n*2*math.pi+ph;R=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b
    V=np.concatenate([p0+R*r0,p1+R*r1]);F=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    if caps&1: F.append(tuple(range(n))[::-1])
    if caps&2: F.append(tuple(range(n,2*n)))
    return V,F
def tube(path,r,n=5,closed=False,caps=True):
    path=A(path,float);m=len(path);V=[];F=[];pu=None
    for i in range(m):
        a=path[i-1] if (i>0 or closed) else path[i];b=path[(i+1)%m] if (i<m-1 or closed) else path[i]
        t=nz(b-a)
        if closed and abs(t[1])<.9: x=nz(np.cross([0,1.,0],t));y=np.cross(t,x)
        elif pu is None: x,y,_=frame(t)
        else:  # carry the section round the corner by the smallest rotation
            w=np.cross(pt,t);cs=float(pt@t);x=pu+np.cross(w,pu)+np.cross(w,np.cross(w,pu))/(1+cs) if cs>-.99 else pu;x=nz(x-t*(x@t));y=np.cross(t,x)
        pu=x;pt=t;R=r if np.isscalar(r) else r[i]
        for k in range(n):
            q=2*math.pi*k/n;V.append(path[i]+R*(math.cos(q)*x+math.sin(q)*y))
    for i in range(m if closed else m-1):
        j=(i+1)%m
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k))
    if caps and not closed: F+= [tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    return A(V),F
def lathe(prof,n,o=(0,0,0),ax='y',a0=0,a1=None):
    """profile [(r,h)] about an axis; outward normals when h grows with r on the outside"""
    o=A(o,float);full=a1 is None;a1=2*math.pi if full else a1;m=n if full else n+1;V=[];F=[]
    for r,h in prof:
        for k in range(m):
            t=a0+(a1-a0)*k/n;c,s=math.cos(t),math.sin(t)
            V.append({'y':(r*s,h,r*c),'x':(h,r*c,r*s),'z':(r*c,r*s,h)}[ax])
    for i in range(len(prof)-1):
        for k in range(n):
            j=(k+1)%m;q=(i*m+k,i*m+j,(i+1)*m+j,(i+1)*m+k)
            q=[v for v in q]
            if prof[i][0]<1e-9: q=[q[0],q[2],q[3]]
            elif prof[i+1][0]<1e-9: q=[q[0],q[1],q[2]]
            F.append(tuple(q))
    return A(V)+o,F
def ball(c,r,nu=10,nv=6,sc=(1,1,1),pw=1):
    P=[(math.sin(math.pi*i/nv),-math.cos(math.pi*i/nv)) for i in range(nv+1)];V,F=lathe([(max(0,a) if 0<i<nv else 0,b) for i,(a,b) in enumerate(P)],nu)
    if pw!=1: V=np.sign(V)*np.abs(V)**pw
    return V*r*A(sc)+A(c,float),F
def prism(poly,y0,y1,ax='y',caps=3):
    """extrude CCW (seen from +axis) polygon. ax y: poly=(x,z)->; ax x: (z,y); ax z: (x,y)"""
    P=A(poly,float);n=len(P)
    ar=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])
    if ar<0: P=P[::-1]
    def mk(h): 
        h=np.full(n,h) if np.isscalar(h) else np.asarray(h)
        return np.stack({'y':(P[:,0],h,P[:,1]),'x':(h,P[:,1],P[:,0]),'z':(P[:,0],P[:,1],h)}[ax],1)
    V=np.concatenate([mk(y0),mk(y1)]);F=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    d=np.roll(P,-1,0)-P;e=np.roll(d,-1,0);cv=(d[:,0]*e[:,1]-d[:,1]*e[:,0]).min()>-1e-9;T=[tuple(range(n))] if cv else tripoly(P)
    if caps&1: F+=[tuple(t)[::-1] for t in T]
    if caps&2: F+=[tuple(i+n for i in t) for t in T]
    if ax!='z': F=[f[::-1] for f in F]
    return V,F
def tripoly(P2):
    """triangulate simple polygon, returns index triples CCW"""
    v,_,f,o,_,_=delaunay_2d_cdt([Vector(p) for p in P2],[],[list(range(len(P2)))],1,1e-6)
    return [tuple(o[i][0] for i in t) for t in f if all(len(o[i]) for i in t)]
def cap(poly,y,up=1,ax='y'):
    P=A(poly,float);T=tripoly(P);V=[]
    for p in P: V.append({'y':(p[0],y,p[1]),'x':(y,p[1],p[0]),'z':(p[0],p[1],y)}[ax])
    V=A(V,float);F=[]
    k={'y':1,'x':0,'z':2}[ax]
    for t in T:
        n=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]])[k];F.append(t if n*up>0 else t[::-1])
    return V,F
# ---------------------------------------------------------------- 2D helpers
def area(P): P=A(P,float);return .5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])
def pip(pts,poly):
    x,y=pts[:,0],pts[:,1];P=np.asarray(poly,float);Q=np.roll(P,-1,0);ins=np.zeros(len(pts),bool)
    for (x0,y0),(x1,y1) in zip(P,Q):
        if y0==y1: continue
        c=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0);ins^=c
    return ins
def fillet(P,r,n=4):
    """round polygon corners; r scalar or list"""
    P=A(P,float);m=len(P);r=[r]*m if np.isscalar(r) else r;o=[]
    for i in range(m):
        a,b,c=P[i-1],P[i],P[(i+1)%m];u=a-b;v=c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if r[i]<=0 or lu<1e-9 or lv<1e-9: o.append(b);continue
        u/=lu;v/=lv;th=math.acos(max(-1,min(1,u@v)));
        if th>3.05: o.append(b);continue
        d=min(r[i]/math.tan(th/2),.48*lu,.48*lv);p0=b+u*d;p2=b+v*d
        for k in range(n+1):
            t=k/n;w=math.sin(th/2);B0,B1,B2=(1-t)**2,2*t*(1-t)*w,t*t;o.append((B0*p0+B1*b+B2*p2)/(B0+B1+B2))
    return A(o)
def offset(P,d,closed=True):
    """miter offset; positive = outward for CCW"""
    P=A(P,float);keep=[0]+[i for i in range(1,len(P)) if np.linalg.norm(P[i]-P[i-1])>1e-7];P=P[keep]
    if closed and np.linalg.norm(P[0]-P[-1])<1e-7: P=P[:-1]
    s=1 if not closed or area(P)>0 else -1;m=len(P);o=[]
    for i in range(m):
        a=P[i-1] if closed or i>0 else None;c=P[(i+1)%m] if closed or i<m-1 else None;b=P[i]
        t0=nz(b-a) if a is not None else nz(c-b);t1=nz(c-b) if c is not None else t0
        n0=A([t0[1],-t0[0]]);n1=A([t1[1],-t1[0]]);n=n0+n1;q=n@n
        n=n0 if q<.05 else n*2/q
        l=np.linalg.norm(n)
        if l>2: n*=2/l
        o.append(b+n*d*s)
    return A(o)
def rrect(x0,y0,x1,y1,r=0,n=3):
    P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];return fillet(P,r,n) if r else A(P,float)
def circ(cx,cy,r,n=16,ry=None,a0=0): return A([(cx+r*math.cos(a0+2*math.pi*k/n),cy+(ry or r)*math.sin(a0+2*math.pi*k/n)) for k in range(n)])
def smooth(P,n=4,closed=False):
    """Catmull-Rom through points"""
    P=A(P,float);m=len(P);o=[]
    for i in range(m if closed else m-1):
        g=lambda k:P[k%m] if closed else (P[k] if 0<=k<m else (2*P[0]-P[1] if k<0 else 2*P[-1]-P[-2]))
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n):
            t=k/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: o.append(P[-1])
    return A(o)
# ---------------------------------------------------------------- surfaces
class Loft:
    """uniform cubic B-spline over control net [nu][nv][3]; mirrored at x=0 on flagged u ends. Domain is (U,V) ~ metres"""
    def __init__(s,net,mir=(1,1),mod=None,L=None,W=None,cz=0.):
        net=A(net,float);s.mod=mod;s.mir=mir;s.set(net)
        if L or W:
            for _ in range(3):
                P=s.raw(*np.meshgrid(np.linspace(0,s.tu,160),np.linspace(0,s.tv,50),indexing='ij'))
                if W: net[...,0]*=W/2/P[...,0].max()
                if L: a,b=P[...,2].min(),P[...,2].max();net[...,2]=(net[...,2]-(a+b)/2)*L/(b-a)+cz
                s.set(net)
        t=np.linspace(0,s.tu,60*(s.nu-1)+1);v=np.linspace(0,s.tv,40*(s.nv-1)+1);P=s.raw(*np.meshgrid(t,v,indexing='ij'))
        d=np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1);s.Ut=t;s.Uc=np.concatenate([[0],np.cumsum(np.maximum(d,1e-6))]);s.Um=s.Uc[-1]
        d=np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0);s.Vt=v;s.Vc=np.concatenate([[0],np.cumsum(np.maximum(d,1e-6))]);s.Vm=s.Vc[-1]
        gu,gv=np.linspace(0,s.Um,260),np.linspace(0,s.Vm,60);s.gU,s.gV=[q.ravel() for q in np.meshgrid(gu,gv,indexing='ij')];s.gP,s.gN=s.PN(s.gU,s.gV)
    def set(s,net):
        s.net=net;m=A([-1.,1,1]);a=net[1]*m if s.mir[0] else 2*net[0]-net[1];b=net[-2]*m if s.mir[1] else 2*net[-1]-net[-2]
        E=np.concatenate([a[None],net,b[None]]);E=np.concatenate([2*E[:,:1]-E[:,1:2],E,2*E[:,-1:]-E[:,-2:-1]],1);s.E=E;s.nu,s.nv=net.shape[:2];s.tu,s.tv=s.nu-1.,s.nv-1.
    @staticmethod
    def B(t,n):
        i=np.clip(np.floor(t).astype(int),0,n-2);f=t-i;return i,np.stack([(1-f)**3,3*f**3-6*f*f+4,-3*f**3+3*f*f+3*f+1,f**3],-1)/6
    def raw(s,t,v):
        i,a=s.B(t,s.nu);j,b=s.B(v,s.nv);P=0
        for p in range(4):
            for q in range(4): P=P+(a[...,p]*b[...,q])[...,None]*s.E[i+p,j+q]
        return P
    def P(s,U,V):
        U=np.asarray(U,float);V=np.asarray(V,float)
        P=s.raw(np.interp(U,s.Uc,s.Ut),np.interp(V,s.Vc,s.Vt))
        return s.mod(P) if s.mod else P
    def PN(s,U,V,e=2e-3):
        U=np.clip(U,0,s.Um);V=np.clip(V,0,s.Vm)
        u0,u1,v0,v1=np.maximum(U-e,0),np.minimum(U+e,s.Um),np.maximum(V-e,0),np.minimum(V+e,s.Vm)
        du=s.P(u1,V)-s.P(u0,V);dv=s.P(U,v1)-s.P(U,v0);N=nz(np.cross(du,dv));P=s.P(U,V)
        # orientation: outward = away from the axis
        if not hasattr(s,'sg'): s.sg=1.;c=A([0,P[...,1].mean(),P[...,2].mean()]);s.sg=1. if np.sum(N*(P-c))>0 else -1.
        N=N*s.sg
        for m,t in((s.mir[0],0),(s.mir[1],s.Um)):
            if m: k=np.abs(U-t)<1e-6;N[k,0]=0
        return P,nz(N)
    def inv(s,view,a,b):
        """view point -> (U,V). s:(z,y) f:(x,y) front, b:(x,y) back, u:(U,y)"""
        if view=='uv': return A([a,b],float)
        if view=='u':
            v=np.linspace(0,s.Vm,400);y=s.P(np.full(400,a),v)[:,1];return A([a,np.interp(b,y,v)])
        i=2 if view=='s' else 0;G=s.gP;m={'s':s.gN[:,0]>.12,'f':s.gN[:,2]>.05,'b':s.gN[:,2]<-.05}[view]
        d=(G[:,i]-a)**2+(G[:,1]-b)**2+(~m)*1e3;k=np.argmin(d);x=A([s.gU[k],s.gV[k]]);e=1e-3
        f=lambda x:s.P(x[0],x[1])[[i,1]]-A([a,b]);cl=lambda x:A([min(max(x[0],0),s.Um),min(max(x[1],0),s.Vm)])
        for _ in range(10):
            r=f(x)
            if abs(r).max()<1e-5: break
            hu=-e if x[0]>s.Um-e else e;hv=-e if x[1]>s.Vm-e else e
            J=np.stack([(f(x+A([hu,0]))-r)/hu,(f(x+A([0,hv]))-r)/hv],1)
            try: x=cl(x-np.clip(np.linalg.solve(J+np.eye(2)*1e-9,r),-.1,.1))
            except np.linalg.LinAlgError: break
        return x
    def map(s,pts,view='s'):
        """pts: list of (a,b) or (view,a,b)"""
        return A([s.inv(p[0],p[1],p[2]) if isinstance(p[0],str) else s.inv(view,p[0],p[1]) for p in pts])
    def at(s,view,a,b): x=s.inv(view,a,b);P,N=s.PN(x[:1],x[1:]);return P[0],N[0]
class Deck:
    """top surface between an edge curve (front centre -> side -> rear centre, half) and the centreline; domain (x,z)"""
    def __init__(s,edge,crown,p=2.6,ext=None):
        e=A(edge,float);z=e[:,2];k=np.concatenate([[True],z[1:]<np.minimum.accumulate(z)[:-1]-1e-6]);e=e[k][::-1];s.ez,s.ex,s.ey=e[:,2],e[:,0],e[:,1];s.cr=crown;s.p=p;s.ta=.22;s.ext=ext;s.edge=A(edge,float)
    def P(s,x,z):
        x=np.asarray(x,float);z=np.asarray(z,float);xe=np.maximum(np.interp(z,s.ez,s.ex),1e-3);ye=np.interp(z,s.ez,s.ey);w=np.clip(x/xe,0,1);t0,t1=np.clip((z-s.ez[0])/s.ta,0,1),np.clip((s.ez[-1]-z)/s.ta,0,1);y=ye+s.cr(z)*(1-w**s.p)*np.sqrt(t0*(2-t0)*t1*(2-t1))
        if s.ext: y=y+s.ext(x,z)*np.clip((1-w)*6,0,1)
        return np.stack([x,y,z],-1)
    def PN(s,x,z,e=4e-3):
        du=s.P(x+e,z)-s.P(np.maximum(x-e,0),z);dv=s.P(x,z+e)-s.P(x,z-e);N=nz(np.cross(dv,du));N[np.abs(x)<1e-6,0]=0;return s.P(x,z),nz(N)
    def map(s,pts,view='t'): return A([p[-2:] for p in pts],float)
class Flat:
    """plane: origin, u axis, v axis"""
    def __init__(s,o,u,v,Um=None,Vm=None): s.o,s.u,s.v=A(o,float),nz(A(u,float)),nz(A(v,float));s.nn=nz(np.cross(s.u,s.v));s.Um,s.Vm=Um,Vm
    def P(s,U,V): return s.o+np.asarray(U)[...,None]*s.u+np.asarray(V)[...,None]*s.v
    def PN(s,U,V): P=s.P(U,V);return P,np.broadcast_to(s.nn,P.shape).copy()
    def map(s,pts,view=None): return A(pts,float)
class R:
    """region: polygon in the surface domain, material, colour, depth along the normal, wall material/colour. mat None = hole"""
    def __init__(s,poly,mat,col=(0,0,0),d=0.,wm=None,wc=None,hole=None,n=None): s.poly,s.mat,s.col,s.d,s.hole=A(poly,float),mat,A(col,float),d,(None if hole is None else A(hole,float));s.wm=wm;s.wc=wc;s.nt=n
def strip(P,w,closed=False):
    P=A(P,float)
    if closed:
        return offset(P,w/2),offset(P,-w/2)
    a=offset(P,w/2,False);b=offset(P,-w/2,False);return np.concatenate([a,b[::-1]])
def seam(P,w=.010,col=None,closed=False,mat=FIX,d=0.):
    col=hx('101113') if col is None else col
    if closed: o,i=strip(P,w,True);return R(o,mat,col,d,hole=i)
    return R(strip(P,w),mat,col,d)
def knots(f,a,b,oth,tol,mx,axis=0,n=360):
    """greedy knot positions so that chords stay within tol"""
    t=np.linspace(a,b,n);C=[f(t,np.full(n,o)) if axis==0 else f(np.full(n,o),t) for o in oth];out=[0];i=0
    while i<n-1:
        j=i+1
        while j<n-1:
            k=j+1
            if t[k]-t[i]>mx: break
            bad=False
            for c in C:
                seg=c[i:k+1];d=nz(seg[-1]-seg[0]);q=seg-seg[0];h=q-(q@d)[:,None]*d
                if np.abs(np.einsum('ij,ij->i',h,h)).max()>tol*tol: bad=True;break
            if bad: break
            j=k
        out.append(j);i=j
    return t[out]
def dens(surf,P,tol,closed=True,mx=9):
    """subdivide polyline in the domain so the edges follow the surface"""
    P=A(P,float);m=len(P);o=[]
    for i in range(m if closed else m-1):
        a,b=P[i],P[(i+1)%m];o.append(a);n=9;t=np.linspace(0,1,n)[:,None];q=a+(b-a)*t;c=surf.P(q[:,0],q[:,1]);l=np.linalg.norm(c[-1]-c[0])
        d=nz(c[-1]-c[0]);h=c-c[0];h=h-(h@d)[:,None]*d;e=np.linalg.norm(h,axis=1).max();k=max(1,math.ceil(math.sqrt(e/tol)-.05),math.ceil(l/mx));k=min(k,24)
        for j in range(1,k): o.append(a+(b-a)*j/k)
    if not closed: o.append(P[-1])
    return A(o)
def patch(so,surf,outer,regs,base,tol=.003,mx=.4,Uk=None,Vk=None,pts=None,lines=(),flipx=False,gap=.45,lod=0):
    """cut line-art into a surface: constrained Delaunay in the domain, evaluated on the surface. base=(mat,col). outer: polygon (kept as is)"""
    V=[];E=[]
    def loop(P,closed=True):
        i0=len(V);n=len(P);V.extend(map(tuple,P));E.extend((i0+i,i0+(i+1)%n) for i in range(n if closed else n-1))
    outer=A(outer,float);loop(outer)
    for r in regs:
        if len(r.poly)<3: continue
        loop(dens(surf,r.poly,tol,mx=mx))
        if r.hole is not None: loop(dens(surf,r.hole,tol,mx=mx))
    for l in lines: loop(dens(surf,l,tol,False,mx),False)
    if pts is None and Uk is not None:
        g=np.stack(np.meshgrid(Uk,Vk,indexing='ij'),-1).reshape(-1,2);du=np.gradient(A(Uk,float));dv=np.gradient(A(Vk,float));sp=np.minimum(*np.meshgrid(np.abs(du),np.abs(dv),indexing='ij')).ravel()
        pts=(g,sp)
    if pts is not None and len(pts[0]):
        g,sp=pts;VA=A(V);a=VA[[e[0] for e in E]];b=VA[[e[1] for e in E]];ab=b-a;L=np.maximum((ab**2).sum(1),1e-12)
        ap=g[:,None]-a[None];t=np.clip((ap*ab).sum(2)/L,0,1);d=np.sqrt(((ap-t[...,None]*ab)**2).sum(2)).min(1)
        g=g[(d>gap*sp)&pip(g,outer)];V.extend(map(tuple,g))
    v,_,f,*_=delaunay_2d_cdt([Vector(p) for p in V],E,[],0,1e-5);v=A([tuple(p) for p in v]);f=A(f,int).reshape(-1,3)
    c=v[f].mean(1);ok=pip(c,outer);f=f[ok];c=c[ok];e1=v[f[:,1]]-v[f[:,0]];e2=v[f[:,2]]-v[f[:,0]];ar=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]);k=ar>1e-9;f=f[k];c=c[k]
    reg=np.full(len(f),-1)
    for i,r in enumerate(regs):
        if len(r.poly)<3: continue
        m=pip(c,r.poly)
        if r.hole is not None: m&=~pip(c,r.hole)
        reg[m]=i
    P,N=surf.PN(v[:,0],v[:,1]);D=A([0.]+[r.d for r in regs])[reg+1];MT=[base[0]]+[r.mat for r in regs];CL=[A(base[1],float)]+[r.col for r in regs]
    T=P[f]+N[f]*D[:,None,None];TN=N[f];g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);fl=(g*TN.sum(1)).sum(1)<0;f=f.copy();f[fl]=f[fl][:,::-1];T[fl]=T[fl][:,::-1];TN=TN.copy();TN[fl]=TN[fl][:,::-1]
    tmp=Soup()
    for i in range(-1,len(regs)):
        m=reg==i
        if MT[i+1] is None or not m.any(): continue
        tmp.tris(T[m],MT[i+1],CL[i+1],TN[m])
    # walls
    ed={}
    for ti,t in enumerate(f):
        for k in range(3): ed[(t[k],t[(k+1)%3])]=ti
    W={}
    for (a,b),ti in ed.items():
        tj=ed.get((b,a))
        if tj is None or D[ti]<=D[tj]+1e-6: continue
        r=regs[reg[tj]] if reg[tj]>=0 and (reg[ti]<0 or regs[reg[tj]].wm is not None or D[tj]<0) else regs[max(reg[ti],reg[tj])]
        if r.wm is None and MT[reg[ti]+1] is not None: key=(MT[reg[ti]+1],tuple(CL[reg[ti]+1]))
        else: key=(r.wm if r.wm is not None else FIX,tuple(r.wc if r.wc is not None else hx('0c0d0e')))
        W.setdefault(key,[]).append((a,b,D[ti],D[tj]))
    for (m,cc),q in W.items():
        ix={};VV=[];FF=[]
        def vi(a,d):
            k=(a,round(d,5))
            if k not in ix: ix[k]=len(VV);VV.append(P[a]+N[a]*d)
            return ix[k]
        for a,b,h,l in q: FF.append((vi(a,h),vi(a,l),vi(b,l),vi(b,h)))
        tmp.mesh(A(VV),FF,m,A(cc),50)
    so.mirror(tmp) if flipx else so.add(tmp)
    return so
def shell(so,s,regs,base,tol=.003,mx=.4,flipx=False,lines=(),Uk=None,Vk=None,oth=5,gap=.45,mu=None,rows=0):
    """whole Loft domain as one patch; returns U knots of the border (shared with the deck)"""
    if Uk is None: Uk=knots(s.P,0,s.Um,np.linspace(.05,1,oth)*s.Vm,tol,mu or mx)
    if Vk is None: Vk=knots(s.P,0,s.Vm,np.linspace(.0,1,9)*s.Um,tol,mx,1)
    o=A([(u,0) for u in Uk]+[(s.Um,v) for v in Vk[1:-1]]+[(u,s.Vm) for u in Uk[::-1]]+[(0,v) for v in Vk[1:-1][::-1]],float)
    lines=list(lines)
    if rows:
        for i in range(1,len(Vk)-1):
            if min(Vk[i]-Vk[i-1],Vk[i+1]-Vk[i])<rows: lines.append([(u,Vk[i]) for u in Uk])
    patch(so,s,o,regs,base,tol,mx,Uk,Vk,flipx=flipx,lines=lines,gap=gap);return Uk
def grid(so,P,mat,col,ang=60,flip=False,closed=False):
    """quad grid [m][n][3]"""
    P=A(P,float);m,n=P.shape[:2];F=[]
    for i in range(m-1 if not closed else m):
        for j in range(n-1):
            a,b=i*n+j,((i+1)%m)*n+j;q=(a,b,b+1,a+1);F.append(q[::-1] if flip else q)
    return so.mesh(P.reshape(-1,3),F,mat,col,ang)
# ---------------------------------------------------------------- AO, weld, export
def _hemi(n,seed=3):
    i=np.arange(n)+.5;r=np.sqrt(i/n);p=i*math.pi*(3-math.sqrt(5));return np.stack([r*np.cos(p),r*np.sin(p),np.sqrt(1-r*r)],1)
def finish(so,dist=1.5,rays=48,ground=True,floor=.12,pw=1.,gy=0.,eps=.004,water=False):
    """weld to unique corners, bake AO -> dict of arrays"""
    P,N,C,M=so.arr();T=len(P);P=P.reshape(-1,3);N=nz(N.reshape(-1,3));C=np.repeat(C,3,0);M=np.repeat(M,3)
    qn=np.round(N*127).astype(int);key=np.concatenate([np.round(P/2e-4).astype(int),qn,np.round(C*400).astype(int),M[:,None]],1)
    _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    F=inv.reshape(-1,3);bad=(F[:,0]==F[:,1])|(F[:,1]==F[:,2])|(F[:,0]==F[:,2]);F=F[~bad]
    # vertex order by first use (cache friendly)
    o=np.full(len(ix),-1);u=F.ravel();_,fi=np.unique(u,return_index=True);od=u[np.sort(fi)];o[od]=np.arange(len(od));F=o[F];ix=ix[od];P,N,C,M=P[ix],N[ix],C[ix],M[ix]
    ao=np.ones(len(P))
    if rays:
        BV=[tuple(p) for p in P];BF=[tuple(map(int,f)) for f in F]
        if ground:
            q=60;k=len(BV);BV+=[(-q,gy,-q),(q,gy,-q),(q,gy,q),(-q,gy,q)];BF+=[(k,k+1,k+2,k+3)]
        bvh=BVHTree.FromPolygons(BV,BF,epsilon=0.);H=_hemi(rays);rc=bvh.ray_cast;rng=np.random.RandomState(5)
        for i in range(len(P)):
            n=N[i];a,b,_=frame(n);t=rng.rand()*6.283;c,s=math.cos(t),math.sin(t);D=(H[:,:1]*c-H[:,1:2]*s)*a+(H[:,:1]*s+H[:,1:2]*c)*b+H[:,2:]*n;o0=Vector(P[i]+n*eps);h=0.
            for d in D:
                r=rc(o0,Vector(d),dist)
                if r[0] is not None: h+=1-(r[3]/dist)**1.5
            ao[i]=1-h/rays
        ao=floor+(1-floor)*np.clip(ao,0,1)**pw
    c=np.sqrt(np.clip(C*ao[:,None],0,1))
    return dict(p=P.astype('<f4'),n=np.concatenate([np.round(N*127),np.zeros((len(N),1))],1).astype('i1'),c=np.concatenate([np.round(c*255),M[:,None]],1).astype('u1'),i=F.astype('<u4'))
def write(items,path):
    P=np.concatenate([d['p'] for _,d in items]);N=np.concatenate([d['n'] for _,d in items]);C=np.concatenate([d['c'] for _,d in items]);I=np.concatenate([d['i'].ravel() for _,d in items]);js=[];v=i=0
    for m,d in items:
        a,b=d['p'].min(0),d['p'].max(0);js.append(dict(n=m['n'],k=m['k'],lod=m['lod'],L=round(float(b[2]-a[2]),2),W=round(float(b[0]-a[0]),2),H=round(float(b[1]),2),v0=v,nv=len(d['p']),i0=i,ni=d['i'].size,wheels=[[round(float(x),3) for x in w] for w in m.get('wheels',[])]));v+=len(d['p']);i+=d['i'].size
    S=[P.astype('<f4').tobytes(),N.tobytes(),C.tobytes(),I.astype('<u4').tobytes()];off={};o=0;buf=b''
    for k,b in zip('pnci',S): b+=b'\0'*(-len(b)%4);off[k]=o;o+=len(b);buf+=b
    open(path+'.bin','wb').write(buf);json.dump(dict(items=js,nv=v,ni=i,off=off),open(path+'.json','w'),separators=(',',':'));return len(buf)
