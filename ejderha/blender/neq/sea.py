# ship helpers
from cars import *
WH=hx('eef0f0');NAVY=hx('14243f');OX=hx('7c2a20');BOOT=hx('0d0e10');DKG=hx('7a7f83');ORG=hx('e8560f');YEL=hx('e9b01e');TEAK=hx('b98a55');STEEL=hx('9aa0a4')
LM=[.7]  # shortest wall that keeps its window strip in the far model
ST=[0,.03,.09,.18,.30,.44,.58,.69,.78,.855,.92,.965,1.]
def hb(t,te,pe,rt,tr):
    t=np.asarray(t,float);e=np.where(t>te,1-(np.clip((t-te)/(1-te),0,1))**pe,1);return e*(rt+(1-rt)*np.sin(math.pi/2*np.clip(t/tr,0,1)))
def hullnet(B,rows,st=ST):
    """rows bottom->top: dict(y=const|f(t), a=stern z, b=stem z, w=relative breadth, te,pe,rt,tr)"""
    t=A(st);N=[]
    for r in rows:
        z=r['a']+(r['b']-r['a'])*t;y=r['y'](t) if callable(r['y']) else np.full(len(t),float(r['y']));x=B/2*r.get('w',1)*hb(t,r.get('te',.6),r.get('pe',2),r.get('rt',.8),r.get('tr',.2));N.append(np.stack([x,y,z],1))
    return np.stack(N,1)
def lvl(s,y,z0=-1e9,z1=1e9,n=60):
    """constant-height line on the hull as (U,V)"""
    U=np.linspace(0,s.Um,n);v=np.linspace(0,s.Vm,300);uu,vv=np.meshgrid(U,v,indexing='ij');P=s.P(uu,vv);V=A([np.interp(y,P[i,:,1],v) for i in range(n)]);z=s.P(U,V)[:,2];k=(z>=z0)&(z<=z1);return np.stack([U[k],V[k]],1)
def simp(s,L,tol=.05):
    """thin a domain polyline"""
    P=s.P(L[:,0],L[:,1]);k=[0]
    while k[-1]<len(L)-1:
        i=k[-1];j=i+1
        while j<len(L)-1:
            d=nz(P[j+1]-P[i]);q=P[i:j+2]-P[i];h=q-(q@d)[:,None]*d
            if np.linalg.norm(h,axis=1).max()>tol: break
            j+=1
        k.append(j)
    return L[k]
def band(s,y0,y1,mat,col,d=0,tol=.05,z0=-1e9,z1=1e9):
    a=lvl(s,y0,z0,z1);b=lvl(s,y1,z0,z1);a,b=simp(s,a,tol),simp(s,b,tol);return R(np.concatenate([a,b[::-1]]),mat,col,d)
def below(s,y,mat,col,tol=.05):
    b=simp(s,lvl(s,y),tol);return R(np.concatenate([[(0,-.01),(s.Um,-.01)],b[::-1]]),mat,col)
def hull(so,s,regs,base,tol,mx,lod,bul=0.,deckc=None,cap=.12,capc=None,inner=True,ymin=None,deckmx=3.,bulf=None,deckreg=(),hole=None,transom=None,rows=0,bottom=True,capm=FIX):
    """shell both sides, transom, bulwark (height bul(z) above the deck), deck. returns (edge points, deck surface)"""
    # stem and transom coordinates must stay exact
    for r in regs: r.poly[r.poly[:,0]<1e-3,0]=0;r.poly[r.poly[:,0]>s.Um-1e-3,0]=s.Um
    h=Soup();Uk=shell(h,s,regs,base,tol,mx,rows=rows);so.both(h)
    e=s.P(Uk,np.full(len(Uk),s.Vm));bf=bulf or (lambda z:np.full(np.shape(z),float(bul)))
    # transom: same colour levels
    V=np.unique(np.concatenate([np.linspace(0,s.Vm,8 if not lod else 3)]+[r.poly[np.abs(r.poly[:,0])<1e-6][:,1] for r in regs]));V=V[(V>=0)&(V<=s.Vm)];Q=s.P(np.zeros(len(V)),V);t=Soup()
    for i in range(len(V)-1):
        m=pip(A([[1e-4,(V[i]+V[i+1])/2]]),A([(0,0),(1,0),(1,1)]))
        mt,cl=base
        for r in regs:
            if r.mat is not None and pip(A([[2e-3,(V[i]+V[i+1])/2]]),r.poly)[0]: mt,cl=r.mat,r.col
        if transom: mt,cl=transom(Q[i][1],mt,cl)
        a,b=Q[i],Q[i+1];t.mesh([a,a*[-1,1,1],b*[-1,1,1],b],[(0,1,2,3)],mt,cl)
    if t.P and t.arr()[1][...,2].mean()>0: P,N,C,M=t.arr();t=Soup();t.tris(P[:,::-1],M,C)
    so.add(t)
    if bottom:
        b=s.P(Uk,np.zeros(len(Uk)));q=[p for p in b if p[0]>1e-3]
        if len(q)>1: G=[[p,p*[-1,1,1]] for p in b];o=Soup();grid(o,G,regs[0].mat if regs else base[0],regs[0].col if regs else base[1],0,flip=True);P,N,C,M=o.arr();P=P if N[...,1].mean()<0 else P[:,::-1];so.tris(P,M,C)
    # bulwark + deck
    z=e[:,2];bh=bf(z);T=np.gradient(e,axis=0);n=nz(np.stack([T[:,2],0*z,-T[:,0]],1));n*=np.sign(np.sum(n*[1,0,.0],1,keepdims=True)+1e-9);I=e-n*cap;I[:,0]=np.maximum(I[:,0],0);k=e[:,0]>1e-6
    I[~k]=e[~k]-[0,0,cap*1.6];I[0,2]=e[0,2]+cap;I[0,0]=max(0,e[0,0]-cap);d=Soup();cc=capc if capc is not None else base[1]
    def up(P,m,c,sgn=1,N3=None):
        o=Soup();grid(o,P,m,c,50);p,N,C,M=o.arr();s_=np.sign(N[...,1].mean()) if N3 is None else np.sign((N[...,0]).mean()*N3)
        p,N=(p,N) if s_>0 else (p[:,::-1],-N[:,::-1])
        if N3 is not None:
            g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);b=g[:,0]*N3<0;p=p.copy();N=N.copy();p[b]=p[b][:,::-1];N[b]=N[b][:,::-1]
            q=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,None]*N).sum(2)<0;N[q]*=-1
        d.tris(p,M,C,N)
    up(np.stack([e,I],1),capm,cc)
    def lay(f):
        q=I.copy();vv=np.linspace(0,s.Vm,200)
        for i,u in enumerate(Uk):
            yq=e[i,1]-bh[i]*f;hp=s.P(np.full(200,u),vv);v=np.interp(yq,hp[:,1],vv);p=s.P(np.array([u]),np.array([v]))[0];q[i]=p+(I[i]-e[i]);q[i][1]=yq;q[i][0]=max(q[i][0],0)
            if e[i][0]<1e-6: q[i][0]=0
        p=s.P(np.zeros(200),vv);q[0,2]=np.interp(e[0,1]-bh[0]*f,p[:,1],p[:,2])+cap;return q
    D=lay(1.) if bh.max()>.02 else I.copy()
    if inner and bh.max()>.02: up(np.stack([I]+([lay(.5)] if bh.max()>.3 and not lod else [])+[D],1),base[0],base[1],N3=-1)
    if lod and bh.max()<.35: D=e.copy();d=Soup();I=e.copy()
    so.both(d);t=[(I[0]),(I[0]*[-1,1,1]),(D[0]*[-1,1,1]),D[0]]
    so.mesh([e[0],e[0]*[-1,1,1],I[0]*[-1,1,1],I[0]],[(0,1,2,3)],capm,cc);
    P,N,C,M=(lambda o:o.arr())(Soup().mesh(t,[(0,1,2,3)],*base)) if bh[0]>.02 else (None,)*4
    if P is not None and len(P): so.tris(P if N[0,0,2]>0 else P[:,::-1],M,C)
    dk=None
    if deckc is not None:
        E=D[::-1].copy() ;dk=Deck(E,lambda z:0*z,2.);t=Soup();o=[(p[0],p[2]) for p in E];z0,z1=o[0][1],o[-1][1];zc=np.linspace(z1,z0,max(2,int((z0-z1)/deckmx)+1))[1:-1];outer=o+([(0.,z1)] if o[-1][0]>1e-6 else [])+[(0.,z_) for z_ in zc]
        if o[0][0]>1e-6: outer=[(0.,o[0][1])]+outer
        X=np.linspace(0,E[:,0].max(),max(2,int(math.ceil(E[:,0].max()/deckmx))+1));Z=np.linspace(z1,z0,max(2,int(math.ceil((z0-z1)/deckmx))+1));g=np.stack(np.meshgrid(X,Z,indexing='ij'),-1).reshape(-1,2)
        patch(t,dk,A(outer),list(deckreg)+([R(hole,None)] if hole is not None else []),deckc,9,99,pts=(g,np.full(len(g),deckmx)),gap=.3);so.both(t)
    return e,dk
class Quad:
    """bilinear wall; U,V in metres"""
    def __init__(s,a,b,c,d): s.q=[A(p,float) for p in(a,b,c,d)];s.Um=(np.linalg.norm(s.q[1]-s.q[0])+np.linalg.norm(s.q[2]-s.q[3]))/2;s.Vm=(np.linalg.norm(s.q[3]-s.q[0])+np.linalg.norm(s.q[2]-s.q[1]))/2;s.nn=nz(np.cross(s.q[1]-s.q[0],s.q[3]-s.q[0]))
    def P(s,U,V): u=(np.asarray(U)/s.Um)[...,None];v=(np.asarray(V)/s.Vm)[...,None];a,b,c,d=s.q;return a*(1-u)*(1-v)+b*u*(1-v)+c*u*v+d*(1-u)*v
    def PN(s,U,V): P=s.P(U,V);return P,np.broadcast_to(s.nn,P.shape).copy()
def mir(h): 
    """half outline front centre -> rear centre => closed CCW polygon seen from above"""
    h=[tuple(map(float,p)) for p in h]
    if len(h)>3 and h[0][0]==0 and abs(h[0][1]-h[1][1])<1e-6: h=h[1:]
    if len(h)>3 and h[-1][0]==0 and abs(h[-1][1]-h[-2][1])<1e-6: h=h[:-1]
    a=[p for p in h if p[0]>1e-6];o=[p for p in h]+[(-p[0],p[1]) for p in h[::-1] if p[0]>1e-6];return A(o)
def rnd(h,r,n=3):
    """round the corners of a half outline (list) before mirroring"""
    P=mir(h);return fillet(P,r,n)
def house(so,out,y0,y1,win=(),col=WH,mat=FIX,lod=0,out2=None,roof=True,ov=.0,th=.12,roofc=None,roofm=None,rmx=None,wd=0.,fr=None,floor=False):
    """walls from a closed outline (x,z), optional different top outline; win: list of (side, pitch, w, h, sill, r, mat[, margin]) side s/f/b/a; pitch 0 = one strip"""
    P=A(out,float);Q=P if out2 is None else A(out2,float);n=len(P);ar=area(P)
    if ar<0: P=P[::-1];Q=Q[::-1]
    # CCW in (x,z) looks clockwise from above -> wall order b,a
    for i in range(n):
        a,b=P[i],P[(i+1)%n];a2,b2=Q[i],Q[(i+1)%n]
        if np.linalg.norm(b-a)<1e-4: continue
        w=Quad((b[0],y0,b[1]),(a[0],y0,a[1]),(a2[0],y1,a2[1]),(b2[0],y1,b2[1]));nn=w.nn;L=w.Um;rg=[];k='f' if nn[2]>.75 else 'b' if nn[2]<-.75 else 's'
        for q in win:
            sd,pt,ww,hh,sl,r,m=q[:7];mg=q[7] if len(q)>7 else .4
            if sd not in(k,'a'): continue
            H=w.Vm;sc=H/(y1-y0);y_0,y_1=sl*sc,(sl+hh)*sc;cm=GL if m in(GLASS,LIT) else hx('2a2c2e')
            if pt==0 or lod:
                if L<.3: continue
                g=min(mg,L*.12) if pt==0 else min(mg,L*.2);
                if L-2*g<(.2 if not lod else LM[0]): continue
                p=rrect(g,y_0,L-g,y_1,0 if lod else r,2);rg.append(R(p,m,cm,-wd if not lod else 0,FIX,fr if fr is not None else BLK))
            else:
                c=int((L-2*mg+pt-ww)//pt)
                if c<1:
                    if L>ww+.1: c=1
                    else: continue
                x0=(L-(c-1)*pt-ww)/2
                for j in range(c): rg.append(R(rrect(x0+j*pt,y_0,x0+j*pt+ww,y_1,r,2),m,cm,-wd,FIX,fr if fr is not None else BLK))
        mxw=rmx or 6.;ku=max(1,int(L/mxw)) if not lod else 1;kv=1;o=[]
        ue=np.linspace(0,L,ku+1);o=[(u,0) for u in ue]+[(u,w.Vm) for u in ue[::-1]];patch(so,w,o,rg,(mat,col),9,99)
    if lod and roof: deckcap(so,Q,y1,mat if roofm is None else roofm,col*.92 if roofc is None else roofc);return y1+th
    rc=col*.92 if roofc is None else roofc;rm=mat if roofm is None else roofm
    if roof:
        O=offset(Q,ov) if ov else Q
        if ov or th>.0:
            V,F=prism([tuple(p) for p in O],y1,y1+th,caps=0);so.mesh(V,F,mat,col,30)
            if ov and not lod: so.mesh(*cap(O,y1,-1),mat,col*.8)
        deckcap(so,O,y1+th,rm,rc,rmx if not lod else 99)
    return y1+th if roof else y1
def deckcap(so,O,y,mat,col,mx=None,regs=()):
    O=A(O,float);
    f=type('T',(),{})();f.P=lambda U,V:np.stack([np.asarray(U,float),np.full(np.shape(U),float(y)),np.asarray(V,float)],-1);f.PN=lambda U,V:(f.P(U,V),np.broadcast_to(A([0,1.,0]),np.shape(U)+(3,)).copy());pts=None
    if mx: 
        a,b=O.min(0),O.max(0);X=np.arange(a[0]+mx/2,b[0],mx);Z=np.arange(a[1]+mx/2,b[1],mx)
        if len(X) and len(Z): g=np.stack(np.meshgrid(X,Z,indexing='ij'),-1).reshape(-1,2);pts=(g,np.full(len(g),mx))
    patch(so,f,O,list(regs),(mat,col),9,99,pts=pts,gap=.35)
def rail(so,path,h=1.05,sp=2.,bars=2,r=.03,mat=FIX,col=WH,closed=False,n=3,top=1.3,gap=()):
    """posts + bars; path = base points"""
    P=A(path,float)
    if closed: P=np.concatenate([P,P[:1]])
    seg=np.linalg.norm(np.diff(P,axis=0),axis=1);c=np.concatenate([[0],np.cumsum(seg)]);m=max(1,int(round(c[-1]/sp)));t=np.linspace(0,c[-1],m+1)
    if closed: t=t[:-1]
    for q in t:
        p=A([np.interp(q,c,P[:,k]) for k in range(3)]);so.mesh(*cyl(p,p+[0,h,0],r,n=n,caps=0),mat,col,80)
    for b in range(bars): 
        f=h*(1-b/bars);so.mesh(*tube(P+[0,f,0],r*(top if b==0 else .8),n,caps=False),mat,col,80)
def rail2(so,path,**k):
    """port + starboard"""
    o=Soup();rail(o,path,**k);so.both(o)
def pipe(so,path,r,mat=FIX,col=STEEL,n=6,caps=False): so.mesh(*tube(path,r,n,caps=caps),mat,col,60)
def lifeboat(so,x,y,z,L=7.5,lod=0,davit=True,s2=1):
    o=Soup();w=L*.17
    if lod: so.mesh(*box((x,y+.2,z),(w*1.7,w*1.7,L*.9),0,top=(.7,.8)),FIX,ORG);return
    V,F=ball((0,0,0),1,8 if not lod else 5,6 if not lod else 3);V=V[:,[0,2,1]] if False else V
    V,F=lathe([(0,-1),(.55,-.86),(.92,-.5),(1,0),(.92,.5),(.55,.86),(0,1)] if not lod else [(0,-1),(1,-.4),(1,.4),(0,1)],8 if not lod else 5,ax='z');V=V*[w,w*.85,L/2];o.mesh(V,F,FIX,ORG,60)
    if not lod:
        o.mesh(*box((0,w*.75,-L*.02),(w*1.1,w*.6,L*.45),.12,top=(.75,.85)),FIX,ORG,30);o.mesh(*box((0,w*.95,L*.12),(w*.9,w*.3,.6)),GLASS,GL)
        for g in(-.36,.36):
            if davit: o.mesh(*tube([(-s2*w*1.25,-w*1.1,g*L),(-s2*w*1.25,w*1.2,g*L),(-s2*w*.6,w*2.0,g*L),(0,w*1.9,g*L)],.11,4),FIX,WH,60);o.mesh(*cyl((0,w*.8,g*L),(0,w*1.9,g*L),.03,n=3,caps=0),FIX,BLK)
    so.add(o,None,(x,y,z))
def lamp(so,p,c,r=.12): so.mesh(*ball(p,r*1.15,4,2),NAV,c)
def navs(so,x,y,z,mast,r=.14):
    lamp(so,(x,y,z),hx('ff1a10'),r);lamp(so,(-x,y,z),hx('10ff40'),r);lamp(so,mast,hx('ffffff'),r)
def radar(so,x,y,z,w=2.4,ax=0,col=WH):
    so.mesh(*cyl((x,y,z),(x,y+.35,z),.16,.11,6),FIX,col,40);so.mesh(*box((x,y+.45,z),(w,.16,.20) if not ax else (.20,.16,w),.05),FIX,col,30)
def dome(so,x,y,z,r,col=WH,n=8): so.mesh(*lathe([(r*.55,0),(r*.9,r*.35),(r,r*.9),(r*.8,r*1.5),(r*.4,r*1.82),(0,r*1.92)],n,(x,y,z)),FIX,col,60)
def bitts(so,x,y,z,s=1.): 
    for q in(-.35,.35): so.mesh(*cyl((x,y,z+q*s),(x,y+.55*s,z+q*s),.14*s,.16*s,6,2),FIX,DK,50)
def winch(so,x,y,z,s=1.,col=GREY):
    so.mesh(*cyl((x-.9*s,y+.6*s,z),(x+.9*s,y+.6*s,z),.38*s,n=8),FIX,col,40)
    for q in(-.95,-.1,.95): so.mesh(*cyl((x+(q-.05)*s,y+.6*s,z),(x+(q+.05)*s,y+.6*s,z),.60*s,n=8),FIX,col*.8,30)
    so.mesh(*box((x,y+.25*s,z),(2.2*s,.4*s,.8*s)),FIX,col*.7)

def lattice(so,a,b,wa,wm,wb,n,r,col,up=(0,1,0),lod=0):
    """square lattice boom: width wa->wm->wb"""
    a,b,up=A(a,float),A(b,float),A(up,float);d=nz(b-a);L=np.linalg.norm(b-a);x=nz(np.cross(up,d));y=np.cross(d,x);W=lambda f:(wa+(wm-wa)*min(1,f/.15) if f<.15 else wm if f<.8 else wm+(wb-wm)*(f-.8)/.2)
    if lod: so.mesh(*tube([a,a+d*L*.15,a+d*L*.8,b],[wa*.55,wm*.55,wm*.55,wb*.55],4),FIX,col,0);return
    F=np.linspace(0,1,n+1);C=[[a+d*L*f+(x*sx+y*sy)*W(f)/2 for f in F] for sx,sy in((1,1),(-1,1),(-1,-1),(1,-1))];K=[0]+[i for i in range(1,n) if abs(F[i]-.15)<.5/n or abs(F[i]-.8)<.5/n]+[n]
    for c in C: so.mesh(*tube([c[i] for i in range(n+1)] if n<12 else [c[i] for i in K],r,4,caps=False),FIX,col,0)
    for k in range(4):
        p,q=C[k],C[(k+1)%4]
        for i in range(n): u,v=(p[i],q[i+1]) if (i+k)%2 else (q[i],p[i+1]);so.mesh(*tube([u,v],r*.55,3,caps=False),FIX,col,0)
def container(so,x,y,z,col,L=12.2,lod=0,ax=0):
    o=Soup()
    if lod: o.mesh(*box((0,1.3,0),(2.44,2.6,L)),FIX,col)
    else:
        o.mesh(*box((0,1.3,0),(2.38,2.52,L-.08)),FIX,col*.85)
        for q in(1,-1):
            for z_ in(-1,1): o.mesh(*box((q*1.16,1.3,z_*(L/2-.08)),(.16,2.6,.16)),FIX,col)
            o.mesh(*box((q*1.19,2.52,0),(.10,.16,L)),FIX,col);o.mesh(*box((q*1.19,.08,0),(.10,.16,L)),FIX,col)
            for k in range(int(L//2.4)): o.mesh(*box((q*1.195,1.3,-L/2+1.3+k*2.4),(.05,2.3,.9)),FIX,col)
    so.add(o,rot('y',math.pi/2) if ax else None,(x,y,z))

def skirt(so,out,y0,y1,col):
    """plain wall below a house so that it always meets the deck"""
    V,F=prism([tuple(p) for p in out],y0,y1,caps=0);so.mesh(V,F,FIX,col,30)
