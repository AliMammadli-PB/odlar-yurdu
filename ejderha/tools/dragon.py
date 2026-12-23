# Ejderha heykeli: işaretli uzaklık alanı -> marching cubes -> sadeleştirme -> iskelet ağırlıkları
import numpy as np, zlib, json, base64, time, sys
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.measure import marching_cubes
import fast_simplification as fs
t0=time.time(); Q=float(sys.argv[1]) if len(sys.argv)>1 else 1.
V=lambda *a:np.array(a,float)
# ---- gövde ekseni: z, merkez y, yan, üst, alt yarıçap
S=np.array([[-11.9,.20,.03,.03,.03],[-11,.16,.07,.08,.07],[-9.6,.08,.13,.15,.13],[-8,.0,.21,.23,.2],[-6.4,-.03,.31,.34,.3],[-4.9,-.02,.44,.47,.43],[-3.6,.02,.6,.6,.56],[-2.5,.06,.76,.7,.72],[-1.6,.07,.82,.74,.78],[-.6,.05,.78,.76,.8],[.5,.03,.9,.84,1.0],[1.6,.07,1.02,.9,1.2],[2.5,.2,.96,.86,1.18],[3.3,.45,.74,.72,.95],[4.1,.82,.56,.56,.7],[5,1.28,.45,.46,.54],[6,1.8,.385,.4,.44],[7,2.24,.36,.37,.4],[7.8,2.5,.37,.36,.38],[8.6,2.56,.34,.33,.33],[9.6,2.5,.25,.24,.24],[10.4,2.46,.2,.2,.2]])
cy,rx,rt,rb=[PC(S[:,0],S[:,i],extrapolate=True) for i in range(1,5)]
HY=float(cy(7.8)); H=lambda x,y,z:V(x,HY+y,7.8+z)
def smin(a,b,k):
    if k<=0:return np.minimum(a,b)
    h=np.clip(k-np.abs(a-b),0,None)/k;return np.minimum(a,b)-h*h*k*.25
LITE=len(sys.argv)>2
P=[] # (tür, veri, k, işaret)
def cone(a,b,ra,rb_,k=.12,s=1,sc=(1,1,1)):P.append(('c',(np.array(a,float),np.array(b,float),ra,rb_,np.array(sc,float)),k,s))
def ell(c,r,k=.12,s=1,tilt=0):P.append(('e',(np.array(c,float),np.array(r,float),tilt),k,s))
def both(f,*a,**kw):
    for m in(1,-1):f(*[ (V(q[0]*m,q[1],q[2]) if isinstance(q,np.ndarray) else q) for q in a],**kw)
# ---- eklemler
J={'hum':V(.72,.72,2.3),'elb':V(3.2,1.2,1.0),'wri':V(5.7,1.3,2.95),
 'fu':V(.78,-.35,2.25),'fe':V(1.22,-1.32,1.5),'fw':V(1.12,-2.32,2.02),'fp':V(1.12,-2.68,2.25),
 'ru':V(.62,-.12,-1.75),'rk':V(1.28,-1.08,-.75),'rh':V(1.14,-2.0,-1.95),'rp':V(1.16,-2.66,-1.5)}
# omuz, kürek, göğüs, sağrı kasları
both(ell,V(.62,.55,2.15),(.42,.42,.95),k=.35,tilt=.12); both(ell,V(.55,-.35,2.35),(.5,.72,.8),k=.4); both(ell,V(.6,-.05,-1.75),(.48,.74,.92),k=.35)
both(ell,V(.5,.62,1.2),(.3,.25,1.0),k=.3)
# ön ayaklar
both(cone,J['fu'],J['fe'],.40,.225,k=.28); both(ell,(J['fu']*.6+J['fe']*.4)+V(.05,0,-.1),(.26,.42,.3),k=.15); both(cone,J['fe'],J['fw'],.225,.135,k=.1); both(ell,J['fe']*.72+J['fw']*.28+V(.04,.0,-.03),(.19,.34,.2),k=.12); both(cone,J['fw'],J['fp'],.135,.17,k=.1)
# arka ayaklar
both(cone,J['ru'],J['rk'],.58,.29,k=.32); both(ell,J['ru']*.5+J['rk']*.5+V(.02,.02,.08),(.33,.5,.46),k=.2); both(cone,J['rk'],J['rh'],.28,.135,k=.1); both(ell,J['rk']*.7+J['rh']*.3+V(0,.02,-.1),(.21,.36,.27),k=.14); both(cone,J['rh'],J['rp'],.135,.175,k=.1); both(cone,J['rh']+V(0,.02,.0),J['rh']+V(0,.12,-.22),.1,.05,k=.08)
TOES=[]
def foot(c,yaws,L,r):
    for a in yaws:
        d=V(np.sin(a),0,np.cos(a)); m=c+d*L*.62+V(0,.0,0); e=c+d*L*1.12+V(0,-.1,0)
        both(cone,c+V(0,-.02,0),m,r*1.05,r*.92,k=.07); both(cone,m,e,r*.9,r*.72,k=.04); both(ell,m,(r*1.05,r*1.05,r*1.05),k=.04); TOES.append((c,e,d,r))
foot(J['fp'],(-.52,-.02,.5),.42,.105); foot(J['fp'],(2.9,),.26,.085); foot(J['rp'],(-.5,0,.48),.5,.12); foot(J['rp'],(2.95,),.3,.09)
# kanat kolu
both(cone,V(.55,.6,2.3),J['elb'],.46,.2,k=.38); both(ell,J['hum']*.55+J['elb']*.45+V(0,.06,.05),(.78,.2,.27),k=.2); both(cone,J['elb'],J['wri'],.19,.125,k=.1); both(cone,J['elb']+V(.1,.05,.12),J['elb']*.45+J['wri']*.55+V(0,.03,.03),.15,.07,k=.12); both(ell,J['wri'],(.19,.17,.2),k=.08); both(ell,J['elb'],(.23,.2,.22),k=.08)
# ---- kafa
nh=len(P)
ell(H(0,.09,.26),(.42,.35,.58),k=.2); cone(H(0,.08,.6),H(0,.0,1.35),.35,.225,k=.12,sc=(1,.84,1)); cone(H(0,.0,1.3),H(0,.015,1.98),.225,.2,k=.08,sc=(1,.84,1)); ell(H(0,.02,2.06),(.225,.17,.24),k=.08); ell(H(0,.2,1.9),(.11,.07,.2),k=.07)
cone(H(0,.24,.7),H(0,.13,1.85),.12,.07,k=.1)
both(cone,H(.27,.35,.1),H(.36,.385,.6),.13,.115,k=.05); both(cone,H(.36,.385,.6),H(.2,.2,1.25),.11,.045,k=.05)
both(cone,H(.35,.0,.5),H(.27,.03,1.15),.12,.06,k=.08); both(ell,H(.33,-.12,.12),(.2,.33,.4),k=.12); both(ell,H(.24,-.03,1.0),(.05,.05,.34),k=.06)
both(ell,H(.125,.13,1.97),(.085,.07,.14),k=.05); both(cone,H(.27,-.085,.55),H(.175,-.12,1.98),.062,.055,k=.05); cone(H(0,-.06,2.2),H(0,-.2,2.27),.08,.045,k=.05)
both(ell,H(.42,.2,.68),(.1,.085,.15),k=.05,s=-1); both(ell,H(.165,.145,2.06),(.034,.03,.07),k=.02,s=-1)
def body(x,y,z):
    c=cy(z);X=rx(z);sl=np.sqrt(1+cy.derivative()(z)**2);T=rt(z)*sl;B=rb(z)*sl
    dy=y-c;ry=np.where(dy>0,T,B);h=np.sqrt(x*x+dy*dy)+1e-6;p=2.15
    rr=((np.abs(x)/X)**p+(np.abs(dy)/ry)**p)**(1/p)+1e-9;R=h/rr
    th=np.arctan2(dy,np.abs(x)) # -pi/2 alt, pi/2 üst
    tr=np.clip((z+10)/3,0,1)*np.clip((8-z)/1.,0,1)
    R=R*(1+tr*(.075*np.exp(-((th-1.57)/.2)**2)-.03*np.exp(-((th-1.12)/.2)**2)))
    nk=np.clip((z-3.4)/.8,0,1)*np.clip((7.9-z)/.6,0,1); R=R*(1+nk*.055*np.cos(4*th+.4))
    ks=np.exp(-((z-2.2)/1.1)**2); R=R*(1+ks*.1*np.exp(-((th+1.57)/.35)**2))
    rib=np.clip((z+.7)/.6,0,1)*np.clip((2.4-z)/.6,0,1)*np.exp(-((th+.35)/.55)**2); R=R*(1+rib*.018*np.sin((z+.25*th)*11.5))
    bel=np.exp(-((th+1.57)/.42)**4)*np.clip((z+10.6)/2,0,1)*np.clip((7.7-z)/.5,0,1); n=np.where(z>3,z*4.6-4.6*3+3*3.1,z*3.1); saw=n-np.floor(n); R=R*(1+bel*.05*(saw-.5)*np.clip(.35/np.maximum(X,.2)+.5,0,1.2))
    return np.maximum((h-R)*.92,(z-8.25)*.9)
def prim(kind,d,x,y,z):
    if kind=='c':
        a,b,ra,rb_,sc=d;ab=(b-a)/sc;px,py,pz=(x-a[0])/sc[0],(y-a[1])/sc[1],(z-a[2])/sc[2];t=np.clip((px*ab[0]+py*ab[1]+pz*ab[2])/(ab@ab),0,1)
        return (np.sqrt((px-ab[0]*t)**2+(py-ab[1]*t)**2+(pz-ab[2]*t)**2)-(ra+(rb_-ra)*t))*sc.min()
    c,r,ti=d;px,py,pz=x-c[0],y-c[1],z-c[2]
    if ti:py,pz=py*np.cos(ti)-pz*np.sin(ti),py*np.sin(ti)+pz*np.cos(ti)
    k0=np.sqrt((px/r[0])**2+(py/r[1])**2+(pz/r[2])**2)+1e-9;k1=np.sqrt((px/r[0]**2)**2+(py/r[1]**2)**2+(pz/r[2]**2)**2)+1e-9;return k0*(k0-1)/k1
def bounds(kind,d):
    if kind=='c':a,b,ra,rb_,sc=d;m=max(ra,rb_);return np.minimum(a,b)-m,np.maximum(a,b)+m
    return d[0]-max(d[1]),d[0]+max(d[1])
def field(lo,hi,res,prims,base=True,cut=None):
    ax=[np.arange(lo[i],hi[i]+res,res) for i in range(3)];D=np.full([len(a) for a in ax],3.,np.float32);g=lambda sl:np.meshgrid(*[ax[i][sl[i]] for i in range(3)],indexing='ij',sparse=True)
    if base:
        st=40
        for i in range(0,len(ax[2]),st):
            sl=(slice(None),slice(None),slice(i,i+st));D[sl]=body(*g(sl)).astype(np.float32)
    for kind,d,k,s in prims:
        a,b=bounds(kind,d);sl=[]
        for i in range(3):
            u=int(np.floor((a[i]-k-.35-lo[i])/res));v=int(np.ceil((b[i]+k+.35-lo[i])/res))+1;sl.append(slice(max(0,u),max(0,min(len(ax[i]),v))))
        sl=tuple(sl)
        if any(q.stop<=q.start for q in sl):continue
        e=prim(kind,d,*g(sl)).astype(np.float32);D[sl]=smin(D[sl],e,k) if s>0 else -smin(-D[sl],e,k)
    if cut:
        x,y,z=np.meshgrid(*ax,indexing='ij',sparse=True);D=np.maximum(D,cut(x,y,z)).astype(np.float32)
    return D,ax
OUT=[] # her parça: pos,nrm,uv,ao,belly,kind,ext,weights fn sonucu, faces
def seg(a,b,ra,rb_):return(np.array(a,float),np.array(b,float),ra,rb_)
# ---- kemikler
B=[];BI={}
def bone(n,p,par):BI[n]=len(B);B.append((n,[float(q) for q in p],BI[par] if par else -1))
ctr=lambda z:V(0,float(cy(z)),z)
bone('root',V(0,.05,-.6),None);bone('chest',V(0,.1,.9),'root')
NZ=[3.2,4.1,5.0,5.9,6.8]; 
for i,z in enumerate(NZ):bone(f'n{i}',ctr(z),'chest' if i==0 else f'n{i-1}')
bone('head',ctr(7.8),'n4');bone('jaw',H(0,-.17,.22),'head')
TZ=[-2.6,-3.5,-4.5,-5.5,-6.5,-7.5,-8.5,-9.5,-10.5]
for i,z in enumerate(TZ):bone(f't{i}',ctr(z),'root' if i==0 else f't{i-1}')
W0=J['wri'];FT=[V(12.6,1.45,2.0),V(11.5,1.15,-2.2),V(8.7,.95,-4.9),V(5.35,.85,-5.6)];FM=[]
for i,t in enumerate(FT):
    m=W0*.53+t*.47+V(.15,.18,[.55,.35,.2,.05][i]);FM.append(m)
for s,m in(('L',1),('R',-1)):
    k=V(m,1,1);bone('hum'+s,J['hum']*k,'chest');bone('fore'+s,J['elb']*k,'hum'+s);bone('hand'+s,W0*k,'fore'+s)
    for i in range(4):bone(f'f{i}a{s}',W0*k,'hand'+s);bone(f'f{i}b{s}',FM[i]*k,f'f{i}a{s}')
    bone('fu'+s,J['fu']*k,'chest');bone('fl'+s,J['fe']*k,'fu'+s);bone('fp'+s,J['fw']*k,'fl'+s)
    bone('ru'+s,J['ru']*k,'root');bone('rl'+s,J['rk']*k,'ru'+s);bone('rm'+s,J['rh']*k,'rl'+s);bone('rp'+s,J['rp']*k,'rm'+s)
R_=lambda z:float((rx(z)+rt(z)+rb(z))/3)
SEG=[]
def sg(n,a,b,ra,rb_):SEG.append((BI[n],np.array(a,float),np.array(b,float),ra,rb_))
sg('root',ctr(-2.6),ctr(.4),R_(-2.6),R_(.4));sg('chest',ctr(.4),ctr(3.2),R_(.4),R_(3.2))
zz=NZ+[7.8]
for i in range(5):sg(f'n{i}',ctr(zz[i]),ctr(zz[i+1]),R_(zz[i]),R_(zz[i+1]))
sg('head',ctr(7.8),ctr(10.2),.45,.3);zz=TZ+[-11.9]
for i in range(9):sg(f't{i}',ctr(zz[i]),ctr(zz[i+1]),R_(zz[i]),R_(zz[i+1]))
for s,m in(('L',1),('R',-1)):
    k=V(m,1,1);sg('hum'+s,J['hum']*k+V(.35*m,.1,-.1),J['elb']*k,.36,.2);sg('fore'+s,J['elb']*k,W0*k,.19,.14);sg('hand'+s,W0*k,W0*k+V(.15*m,0,0),.16,.12)
    sg('fu'+s,J['fu']*k+V(.1*m,-.25,-.15),J['fe']*k,.34,.23);sg('fl'+s,J['fe']*k,J['fw']*k,.23,.15);sg('fp'+s,J['fw']*k,J['fp']*k+V(0,-.05,.3),.15,.24)
    sg('ru'+s,J['ru']*k+V(.15*m,-.15,.15),J['rk']*k,.5,.29);sg('rl'+s,J['rk']*k,J['rh']*k,.28,.15);sg('rm'+s,J['rh']*k,J['rp']*k,.14,.17);sg('rp'+s,J['rp']*k,J['rp']*k+V(0,-.08,.45),.2,.2)
def top4(w):
    i=np.argsort(-w,1)[:,:4];v=np.take_along_axis(w,i,1);return i,v/v.sum(1,keepdims=True)
def autow(p):
    w=np.zeros((len(p),len(B)))
    for b,a,e,ra,rb_ in SEG:
        ab=e-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);d=np.linalg.norm(p-a-t[:,None]*ab,axis=1)/(ra+(rb_-ra)*t);w[:,b]+=(1/(d+.02))**9
    return top4(w)
# ---- pul koordinatları (konform: pul boyu yarıçapla küçülür)
KB=34.;zs=np.linspace(-12,10.6,3000);rm=(rx(zs)+rt(zs)+rb(zs))/3;vs=np.concatenate([[0],np.cumsum((zs[1]-zs[0])*np.sqrt(1+cy.derivative()(zs)**2)[1:]/np.maximum(rm[1:],.09))])*KB/2/np.pi
LIMB=[]
def limb(pts,rs,K):
    for m in(1,-1):LIMB.append(([p*V(m,1,1) for p in pts],rs,K,m))
limb([J['fu'],J['fe'],J['fw'],J['fp']+V(0,-.05,.35)],[.4,.23,.14,.2],17);limb([J['ru'],J['rk'],J['rh'],J['rp']+V(0,-.05,.45)],[.55,.29,.14,.2],20);limb([V(.55,.6,2.3),J['elb'],W0+V(.2,.0,.05)],[.42,.2,.15],15)
def chainq(p,pts,rs):
    best=np.full(len(p),9e9);v=np.zeros(len(p));u=np.zeros(len(p));acc=0
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1];ab=b-a;L=np.linalg.norm(ab);t=np.clip(((p-a)@ab)/L**2,0,1);r=rs[i]+(rs[i+1]-rs[i])*t;q=p-a-t[:,None]*ab;d=np.linalg.norm(q,axis=1)/r
        z=ab/L;x=np.cross(V(0,1,0) if abs(z[1])<.9 else V(0,0,1),z);x/=np.linalg.norm(x);y=np.cross(z,x);dl=(rs[i+1]-rs[i])/L;vv=acc+(np.log(r/rs[i])/dl if abs(dl)>1e-4 else t*L/rs[i]);k=d<best;best=np.where(k,d,best);v=np.where(k,vv,v);u=np.where(k,np.arctan2(q@y,q@x),u);acc+=np.log(rs[i+1]/rs[i])/dl if abs(dl)>1e-4 else L/rs[i]
    return best,u,v
def uvs(p,f):
    z=np.clip(p[:,2],-12,10.5);dy=p[:,1]-cy(z);dn=np.sqrt((p[:,0]/rx(z))**2+(dy/np.where(dy>0,rt(z),rb(z)))**2);L=[(dn*1.02,np.arctan2(p[:,0],dy),np.interp(z,zs,vs),KB)] # üstten 0, altta ±pi
    for pts,rs,K,m in LIMB:
        d,u,v=chainq(p,pts,rs);L.append((d,u,v*K/2/np.pi,K))
    D=np.stack([l[0] for l in L],1);lab=np.argmin(D,1);fl=np.sort(lab[f],1)[:,1];key=f*16+fl[:,None];uq,inv=np.unique(key.ravel(),return_inverse=True);vi=uq//16;vl=uq%16;nf=inv.reshape(-1,3);U=np.zeros(len(vi));Vv=np.zeros(len(vi));Ks=np.zeros(len(vi))
    for i,l in enumerate(L):
        k=vl==i;U[k]=l[1][vi[k]];Vv[k]=l[2][vi[k]];Ks[k]=l[3]
    # dikiş: üçgen içinde açı sıçrarsa köşeyi çoğalt
    a=U[nf];w=(a.max(1)-a.min(1))>np.pi;ex=[];nx=len(vi);vi=list(vi);U=list(U);Vv=list(Vv);Ks=list(Ks);vl=list(vl);mp={}
    for q in np.where(w)[0]:
        for c in range(3):
            j=nf[q,c]
            if U[j]<0:
                if j not in mp:mp[j]=len(vi);vi.append(vi[j]);U.append(U[j]+2*np.pi);Vv.append(Vv[j]);Ks.append(Ks[j]);vl.append(vl[j])
                nf[q,c]=mp[j]
    U=np.array(U);Ks=np.array(Ks);return np.array(vi),nf,np.stack([U*Ks/2/np.pi,np.array(Vv)],1),np.array(vl)
def push(p,n,uv,ao,bel,kind,ext,wi,wv,f):
    OUT.append(dict(p=p,n=n,uv=uv,ao=np.broadcast_to(ao,len(p)),bel=np.broadcast_to(bel,len(p)),kind=np.full(len(p),kind),ext=np.broadcast_to(ext,len(p)),wi=wi,wv=wv,f=f))
def sculpt(lo,hi,res,prims,target,base=True,cut=None,name='',mouth=None,rigid=None,mirror=False):
    D,ax=field(lo,hi,res,prims,base,cut);print(name,'qutunun kəsdiyi üzlər:',[n for n,q in(('x-',D[0]),('x+',D[-1]),('y-',D[:,0]),('y+',D[:,-1]),('z-',D[:,:,0]),('z+',D[:,:,-1])) if q.min()<0]);v,f,_,_=marching_cubes(D,0,spacing=(res,)*3);n0=len(f);f=f[:,::-1]
    v2,f2=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=int(target*Q),agg=5);v2=v2.astype(float);c=v2/res
    G=[gaussian_filter(np.gradient(D,axis=i),.7) for i in range(3)];n=np.stack([map_coordinates(g,c.T,order=1,mode='nearest') for g in G],1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    ao=np.zeros(len(v2))
    for h,w in((.06,.2),(.14,.25),(.3,.3),(.6,.3),(1.0,.25)):
        d=map_coordinates(D,((v2+n*h)/res).T,order=1,mode='nearest');ao+=w*np.clip((h-d)/h,0,1)
    ao=np.clip(1-ao*1.05,.08,1);p=v2+np.array(lo)
    # yüz yönü
    a,b,cc=p[f2[:,0]],p[f2[:,1]],p[f2[:,2]];fn=np.cross(b-a,cc-a);flip=(fn*(n[f2].sum(1))).sum(1)
    if np.median(np.sign(flip))<0:f2=f2[:,::-1]
    ar=np.linalg.norm(fn,axis=1);f2=f2[ar>1e-9]
    vi,nf,uv,lab=uvs(p,f2.astype(np.int64));p=p[vi];n=n[vi];ao=ao[vi]
    z=p[:,2];dy=p[:,1]-cy(np.clip(z,-12,10.5));th=np.arctan2(-dy,np.abs(p[:,0]));bel=np.where(lab==0,np.clip((th-.75)/.35,0,1),np.clip(-n[:,1]*.4,0,.35));ext=mouth(p,n) if mouth else np.zeros(len(p))
    if rigid is not None:wi=np.tile([rigid,0,0,0],(len(p),1));wv=np.tile([1.,0,0,0],(len(p),1))
    else:wi,wv=autow(p)
    push(p,n,uv,ao,bel,0,ext,wi,wv,nf);print(f'{name}: {n0} -> {len(nf)} üçgen, {len(p)} köşe, {time.time()-t0:.1f}s')
    if mirror:
        sw=np.array([BI[b[0][:-1]+'R'] if b[0].endswith('L') and len(b[0])>2 and b[0][:-1]+'R' in BI else i for i,b in enumerate(B)]);push(p*V(-1,1,1),n*V(-1,1,1),uv,ao,bel,0,ext,sw[wi],wv,nf[:,::-1])
bp=[q for q in P[:nh]];hp=P
sculpt((-2.3,-3.15,-12.1),(2.3,HY+.95,7.72),.03,bp,50000,name='gövde')
hz=7.8
def upcut(x,y,z):return np.minimum(-(y-(HY-.155)),z-(hz+.42))   # ağız boşluğu
sculpt((-.85,HY-.75,7.6),(.85,HY+.75,10.3),.0145,hp,17000,name='kafa',cut=upcut,mouth=lambda p,n:np.clip((-n[:,1]-.6)*4,0,1)*(p[:,2]>hz+.42)*(np.abs(p[:,1]-(HY-.155))<.03))
P=[];both(cone,H(.27,-.24,.08),H(.13,-.29,1.9),.105,.08,k=.06);ell(H(0,-.34,1.0),(.19,.075,1.05),k=.12);ell(H(0,-.3,1.98),(.155,.1,.18),k=.08);both(ell,H(.27,-.2,.12),(.1,.14,.2),k=.08);cone(H(0,-.36,.3),H(0,-.42,1.2),.1,.05,k=.12)
sculpt((-.6,HY-.62,7.7),(.6,HY-.02,10.1),.0145,P,7000,base=False,name='çene',cut=lambda x,y,z:np.minimum(y-(HY-.195),z-(hz+.42)),mouth=lambda p,n:np.clip((n[:,1]-.6)*4,0,1)*(p[:,2]>hz+.4),rigid=BI['jaw'])
sculpt((2.26,.55,.5),(6.1,1.85,3.5),.026,bp,5200,name='kol',mirror=True)
# ---- eğri borular: boynuz, diken, pençe, diş, parmak
def frame(c):
    t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;u=np.zeros_like(t);r=V(0,1,0) if abs(t[0,1])<.9 else V(1,0,0);u[0]=np.cross(r,t[0]);u[0]/=np.linalg.norm(u[0])
    for i in range(1,len(c)):q=u[i-1]-t[i]*(u[i-1]@t[i]);u[i]=q/np.linalg.norm(q)
    return t,u,np.cross(t,u)
def tube(pts,rad,sides,rings,kind,wf,flat=None,ridge=0,ao0=.55,axis=None):
    if LITE:sides=max(4,int(sides*.6));rings=max(3,int(rings*.42))
    pts=np.array(pts,float);s=np.linspace(0,1,len(pts));c=np.stack([PC(s,pts[:,i])(np.linspace(0,1,rings)) for i in range(3)],1);t,u,w=frame(c)
    if axis is not None:
        u=axis-t*(t@axis)[:,None];u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(t,u)
    q=np.linspace(0,1,rings);r=np.interp(q,np.linspace(0,1,len(rad)),rad)
    if ridge:r=r*(1+.09*np.maximum(0,np.sin(q*ridge*2*np.pi))**2*(1-q))
    a=np.linspace(0,2*np.pi,sides+1);fa,fb=flat or(1,1);off=u[:,None]*np.cos(a)[None,:,None]*fa+w[:,None]*np.sin(a)[None,:,None]*fb;nn=u[:,None]*np.cos(a)[None,:,None]/fa+w[:,None]*np.sin(a)[None,:,None]/fb
    p=(c[:,None]+off*r[:,None,None]).reshape(-1,3);dr=np.gradient(r)/np.maximum(np.linalg.norm(np.gradient(c,axis=0),axis=1),1e-6);nn=(nn/np.linalg.norm(nn,axis=2,keepdims=True)-t[:,None]*np.clip(dr,-1,1)[:,None,None]).reshape(-1,3);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    uv=np.stack([np.tile(np.linspace(0,1,sides+1),rings),np.repeat(q,sides+1)],1);f=[]
    for i in range(rings-1):
        for j in range(sides):k=i*(sides+1)+j;f+=[[k,k+1,k+sides+1],[k+1,k+sides+2,k+sides+1]]
    f=np.array(f);fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    if ((fn*nn[f[:,0]]).sum(1)).mean()<0:f=f[:,::-1]
    tq=np.repeat(q,sides+1);wi,wv=wf(p,tq);push(p,nn,uv,np.clip(ao0+tq*(1.2-ao0)*1.6,0,1),0,kind,tq,wi,wv,f)
def rig(b):return lambda p,t:(np.tile([b,0,0,0],(len(p),1)),np.tile([1.,0,0,0],(len(p),1)))
def nearw(c):
    i,v=autow(np.array([c]));return lambda p,t:(np.tile(i[0],(len(p),1)),np.tile(v[0],(len(p),1)))
hd=BI['head'];jw=BI['jaw']
for m in(1,-1):
    h=lambda x,y,z:H(x*m,y,z)
    tube([h(.22,.27,.12),h(.36,.52,-.2),h(.56,.76,-.75),h(.68,.8,-1.4),h(.6,.66,-1.98),h(.46,.55,-2.35)],[.15,.135,.11,.08,.045,.006],12,44,1,rig(hd),ridge=15)
    tube([h(.36,.1,.0),h(.58,.2,-.38),h(.72,.2,-.82),h(.72,.1,-1.22)],[.085,.07,.045,.005],8,20,1,rig(hd),ridge=7)
    tube([h(.36,-.14,-.02),h(.56,-.16,-.34),h(.66,-.26,-.72)],[.07,.05,.005],8,14,1,rig(hd),ridge=5)
    tube([h(.32,-.36,.08),h(.44,-.5,-.18),h(.5,-.66,-.42)],[.055,.04,.004],7,12,1,rig(hd))
    tube([h(.335,.4,.52),h(.39,.55,.36),h(.42,.66,.12)],[.06,.042,.004],7,10,1,rig(hd)); tube([h(.25,.4,.75),h(.28,.5,.64),h(.3,.56,.48)],[.042,.03,.004],6,8,1,rig(hd))
    # yelpaze zarı
    a=[h(.36,.1,.0),h(.72,.12,-1.16)];b=[h(.36,-.14,-.02),h(.65,-.25,-.7)];c=[h(.32,-.36,.08),h(.49,-.64,-.4)]
    for q0,q1 in((a,b),(b,c)):
        n=8;g=np.array([[ (q0[0]*(1-r)+q0[1]*r)*(1-t)+(q1[0]*(1-r)+q1[1]*r)*t for t in np.linspace(0,1,n+1)] for r in np.linspace(0,1,n+1)]);
        for i in range(n+1):
            for j in range(n+1):g[i,j]-=(g[i,j]-(q0[0]+q1[0])/2)*.22*np.sin(j/n*np.pi)*(i/n)
        pp=g.reshape(-1,3);f=np.array([[i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j] for i in range(n) for j in range(n)]+[[i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j] for i in range(n) for j in range(n)]);nn=np.zeros_like(pp);fn=np.cross(pp[f[:,1]]-pp[f[:,0]],pp[f[:,2]]-pp[f[:,0]]);[np.add.at(nn,f[:,k],fn) for k in range(3)];nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
        uv=np.array([[j/n,i/n] for i in range(n+1) for j in range(n+1)]);wi,wv=rig(hd)(pp,0);push(pp,nn,uv,.85,0,2,.55,wi,wv,f)
    # dişler
    for i in range(15):
        z=.72+i*.098;x=np.interp(z,[.5,2.0,2.2],[.268,.172,.1]);L=[.1,.13,.09,.15,.1,.12,.16,.1,.13,.11,.17,.13,.27,.15,.12][i];b0=h(x,-.135,z)
        tube([b0+V(0,.05,0),b0+V(-.01*m,-L*.5,.0),b0+V(-.03*m,-L,-.035)],[.03+L*.05,.022+L*.03,.002],6,6,6,rig(hd),ao0=.5)
        if i<14:
            z2=z+.05;x2=np.interp(z2,[.5,1.9,2.15],[.255,.135,.08]);L2=[.07,.1,.08,.12,.07,.1,.12,.08,.1,.09,.14,.2,.12,.1][i];b0=h(x2,-.215,z2);tube([b0+V(0,-.04,0),b0+V(.004*m,L2*.5,0),b0+V(-.012*m,L2,-.02)],[.028+L2*.05,.02+L2*.03,.002],6,6,6,rig(jw),ao0=.5)
    # göz
    c=h(.352,.195,.675);a=np.linspace(0,np.pi*2,19);e=np.linspace(0,np.pi,11);d=np.array([[np.cos(e_),np.sin(e_)*np.cos(a_),np.sin(e_)*np.sin(a_)] for e_ in e for a_ in a])*V(m,1,1);fw=V(m*.93,.06,.36);fw/=np.linalg.norm(fw);sx=np.cross(V(0,1,0),fw);sx/=np.linalg.norm(sx);sy=np.cross(fw,sx)
    n=19;f=np.array([[i*n+j,i*n+j+1,(i+1)*n+j] for i in range(10) for j in range(18)]+[[i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(10) for j in range(18)]);pp=c+d*.1;fn=np.cross(pp[f[:,1]]-pp[f[:,0]],pp[f[:,2]]-pp[f[:,0]]);
    if (fn*d[f[:,0]]).sum(1).mean()<0:f=f[:,::-1]
    wi,wv=rig(hd)(pp,0);push(pp,d,np.stack([d@sx,d@sy],1),1,0,3,np.clip(d@fw,0,1),wi,wv,f)
    # pençeler
for c,e,d,r in TOES:
    for m in(1,-1):
        k=V(m,1,1);n=('fp' if c[2]>0 else 'rp')+('L' if m>0 else 'R');tube([(e-d*r*.3+V(0,r*.35,0))*k,(e+d*r*1.6+V(0,r*.45,0))*k,(e+d*r*3.0+V(0,-r*.35,0))*k],[r*.62,r*.44,.004],8,9,1,rig(BI[n]))
tube([H(0,.14,1.72),H(0,.27,1.66),H(0,.38,1.52)],[.055,.036,.003],7,9,1,rig(hd));tube([H(0,.2,1.45),H(0,.29,1.39),H(0,.35,1.28)],[.042,.028,.003],7,8,1,rig(hd));tube([H(0,-.36,1.95),H(0,-.5,1.93),H(0,-.62,1.82)],[.05,.03,.003],7,9,1,rig(jw))
# dil
def tw(p,t):return rig(jw)(p,t)
tube([H(0,-.21,.45),H(0,-.17,.9),H(0,-.18,1.35),H(0,-.2,1.75)],[.09,.1,.075,.01],10,16,4,tw,flat=(1,.35),axis=V(1,0,0),ao0=.4)
# sırt dikenleri
z=7.35;i=0
while z>-11.2:
    r=float(rt(z));hh=np.interp(z,[-11.2,-8,-5,-2,0,2,2.7,3.0,3.9,4.2,5.5,7.35],[.13,.27,.42,.55,.5,.4,.22,.14,.14,.34,.44,.3])*(1+.16*(i%2));sl=float(cy.derivative()(z));y=float(cy(z))+r*np.sqrt(1+sl*sl)*1.05;b0=V(0,y-.06,z);w=.2*hh+.035
    tube([b0,b0+V(0,hh*.5+.03,-hh*.22+0),b0+V(0,hh*.98,-hh*.85)],[w*1.25,w*.78,.004],8,8,1,nearw(V(0,y,z)),flat=(.32,1),axis=V(1,0,0),ao0=.45)
    z-=np.interp(z,[-11,-6,0,7],[.16,.26,.36,.27]);i+=1
for m in(1,-1):
    for z in np.arange(-3.4,-10.8,-.62):
        r=float(rx(z));b0=V(m*r*.92,float(cy(z))+r*.2,z);L=.1+.3*r;tube([b0,b0+V(m*L*.5,.03,-L*.4),b0+V(m*L*.8,.02,-L*1.2)],[.03+.09*r,.02+.05*r,.003],6,6,1,nearw(b0))
    for q,(dx,dz,L) in enumerate(((.05,-10.9,.5),(.05,-11.25,.62),(.03,-11.55,.55))):
        b0=V(m*dx,float(cy(dz)),dz);tube([b0,b0+V(m*L*.55,.02,-L*.35),b0+V(m*L*.8,.0,-L*1.05)],[.06,.045,.003],7,9,1,nearw(b0),flat=(1,.5),axis=V(1,0,.4))
tube([V(0,.19,-11.7),V(0,.2,-12.2),V(0,.16,-12.75)],[.05,.05,.003],7,9,1,nearw(V(0,.2,-11.8)))
# ---- kanat parmakları ve zar
def fcurve(i):
    a,b,c=W0,FM[i],FT[i];q=PC([0,.47,1],np.stack([a,b,c]));return lambda t:q(t)
def fw(i,s):
    A,Bb=BI[f'f{i}a{s}'],BI[f'f{i}b{s}'];Hh=BI['hand'+s]
    def g(p,t):
        t=np.broadcast_to(t,len(p));w=np.clip((t-.47)/.1+.5,0,1);w=w*w*(3-2*w);h=np.clip(1-t/.05,0,1)*.5;return np.stack([np.full(len(p),A),np.full(len(p),Bb),np.full(len(p),Hh),np.zeros(len(p),int)],1).astype(int),np.stack([(1-w)*(1-h),w*(1-h),h,np.zeros(len(p))],1)
    return g
def sheet(g,uv,wi,wv,th):
    a,b=g.shape[:2];pp=g.reshape(-1,3);f=[]
    for i in range(a-1):
        for j in range(b-1):k=i*b+j;f+=[[k,k+1,k+b],[k+1,k+b+1,k+b]]
    f=np.array(f);nn=np.zeros_like(pp);fn=np.cross(pp[f[:,1]]-pp[f[:,0]],pp[f[:,2]]-pp[f[:,0]]);[np.add.at(nn,f[:,k],fn) for k in range(3)];nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    if nn[:,1].mean()<0:nn=-nn;f=f[:,::-1]
    push(pp,nn,uv,.95,0,2,th,wi,wv,f)
for s,m in(('L',1),('R',-1)):
    k=V(m,1,1)
    for i in range(4):
        q=fcurve(i);pts=q(np.linspace(0,1,9))*k;rr=[.13,.1,.085,.08,.095,.06,.05,.035,.012]
        if i==3:rr=[r*.85 for r in rr]
        tube(pts,rr,8,26,5,fw(i,s),ao0=.7);e=q(1.)*k;d=(q(1.)-q(.93))*k;d/=np.linalg.norm(d);tube([e-d*.08,e+d*.12,e+d*.3+V(0,-.05,-.06)],[.035,.026,.003],6,7,1,rig(BI[f'f{i}b{s}']))
    w=W0*k;tube([w+V(0,.08,.1),w+V(.05*m,.2,.42),w+V(.02*m,.1,.78)],[.1,.075,.004],9,14,1,rig(BI['hand'+s]))
    NU,NV=(8,9) if LITE else (15,20)
    for i in range(3):
        qa,qb=fcurve(i),fcurve(i+1);g=np.zeros((NV+1,NU+1,3));wi=np.zeros((NV+1,NU+1,4),int);wv=np.zeros((NV+1,NU+1,4));uv=np.zeros((NV+1,NU+1,2));ba,ma=BI[f'f{i}a{s}'],BI[f'f{i}b{s}'];bb,mb=BI[f'f{i+1}a{s}'],BI[f'f{i+1}b{s}'];sc=[.2,.2,.17][i]
        for a in range(NV+1):
            for b in range(NU+1):
                r=a/NV;t=b/NU;e=np.sin(t*np.pi);rr=r*(1-sc*e**.8*r**1.5);pa,pb=qa(rr),qb(rr);p=pa*(1-t)+pb*t;p=p+V(0,-.34*e*np.sin(min(rr,1)*2.4)*rr,0);x=float(np.clip((rr-.47)/.12+.5,0,1));g[a,b]=p*k;wi[a,b]=[ba,ma,bb,mb];wv[a,b]=[(1-t)*(1-x),(1-t)*x,t*(1-x),t*x];uv[a,b]=[i+t,r]
        sheet(g,uv.reshape(-1,2),wi.reshape(-1,4),wv.reshape(-1,4),np.repeat(np.linspace(0,1,NV+1),NU+1))
    # kol altı zar: bilek-dirsek-omuz ile 4. parmak-gövde arası
    NU,NV=(12,10) if LITE else (24,22);q3=fcurve(3);R0=V(.86,.62,1.9);BE=V(.62,.42,-2.7);g=np.zeros((NV+1,NU+1,3));WW=np.zeros(((NV+1)*(NU+1),len(B)));uv=np.zeros((NV+1,NU+1,2))
    for a in range(NV+1):
        for b in range(NU+1):
            v=a/NV;u=b/NU;top=W0*(1-u*2)+J['elb']*u*2 if u<.5 else J['elb']*(2-2*u)+R0*(2*u-1);top=top+V(0,-.05,-.08);e=np.sin(u*np.pi);vv=v*(1-.2*e**.8*v**1.5);f4=q3(vv);bd=R0*(1-vv)+BE*vv+V(.0,.12*np.sin(vv*np.pi),0);bot=q3(1.)*(1-u)+BE*u;p=top*(1-vv)+bot*vv;ed=(1-u)**6;p=p*(1-ed)+f4*ed;eb=u**6;p=p*(1-eb)+bd*eb;p=p+V(0,-.3*e*np.sin(vv*2.6)*vv,0);g[a,b]=p*k;uv[a,b]=[3+u*1.6,v]
            w=WW[a*(NU+1)+b];x=float(np.clip((vv-.47)/.12+.5,0,1));fg=(1-u)**1.6*min(1,vv*2.2+.0);w[BI[f'f3a{s}']]+=fg*(1-x);w[BI[f'f3b{s}']]+=fg*x;rest=1-fg;bo=u**1.6*min(1,vv*1.6+max(0,(u-.8)*5));bo=min(1,bo);zc=np.clip((p[2]+.6)/2.4,0,1);w[BI['chest']]+=rest*bo*zc;w[BI['root']]+=rest*bo*(1-zc);rest*=1-bo;h=np.clip((u-.5)/.16+.5,0,1);w[BI['hum'+s]]+=rest*h;w[BI['fore'+s]]+=rest*(1-h)
    wi,wv=top4(WW);sheet(g,uv.reshape(-1,2),wi,wv,np.repeat(np.linspace(0,1,NV+1),NU+1))
    # ön kenar zarı
    NU,NV=(9,3) if LITE else (18,7);N0=V(.62,.98,3.35);g=np.zeros((NV+1,NU+1,3));WW=np.zeros(((NV+1)*(NU+1),len(B)));uv=np.zeros((NV+1,NU+1,2))
    for a in range(NV+1):
        for b in range(NU+1):
            v=a/NV;u=b/NU;arm=J['hum']*(1-u*2)+J['elb']*u*2 if u<.5 else J['elb']*(2-2*u)+W0*(2*u-1);arm=arm+V(0,.04,.06);fr=N0*(1-u)+(W0+V(-.1,.04,.12))*u;fr=fr+V(0,0,-.42*np.sin(u*np.pi));p=arm*(1-v)+fr*v+V(0,-.1*np.sin(v*np.pi)*np.sin(u*np.pi),0);g[a,b]=p*k;uv[a,b]=[5+u*1.4,.25+v*.5];w=WW[a*(NU+1)+b];h=np.clip((u-.5)/.5*(.6+.4*v)+.5,0,1);ch=max(0,1-u*2.2)*v;w[BI['chest']]+=ch*.6;w[BI['n0']]+=ch*.4;w[BI['fore'+s]]+=(1-ch)*h;w[BI['hum'+s]]+=(1-ch)*(1-h)
    wi,wv=top4(WW);sheet(g,uv.reshape(-1,2),wi,wv,.3)
# ---- binici (pelerinli)
P=[];C=V(0,float(cy(3.45)+rt(3.45))+.02,3.45);c=lambda x,y,z:C+V(x,y,z)
ell(c(0,.2,-.05),(.2,.17,.2),k=.08);cone(c(0,.25,-.03),c(0,.68,.1),.155,.17,k=.08);both(cone,c(.13,.18,.0),c(.42,.02,.22),.1,.08,k=.08);both(cone,c(.42,.02,.22),c(.46,-.38,.02),.08,.06,k=.05);both(cone,c(.46,-.4,.02),c(.47,-.44,.17),.062,.05,k=.04);both(cone,c(.2,.66,.1),c(.27,.42,.33),.075,.06,k=.06);both(cone,c(.27,.42,.33),c(.1,.34,.6),.058,.045,k=.04)
ell(c(0,.92,.17),(.125,.15,.14),k=.05);ell(c(0,.95,.13),(.155,.17,.165),k=.03);ell(c(0,.86,.31),(.085,.11,.07),k=.03,s=-1);cone(c(0,.98,.02),c(0,.9,-.16),.11,.03,k=.06);ell(c(0,.72,.06),(.21,.09,.17),k=.06)
cb=BI['chest'];n0=BI['n0'];nb=len(OUT);sculpt(tuple(C-V(.7,.62,.4)),tuple(C+V(.7,1.25,.8)),.016,P,6500,base=False,name='binici',rigid=cb);OUT[nb]['kind'][:]=7;OUT[nb]['wi']=np.tile([cb,n0,0,0],(len(OUT[nb]['p']),1));OUT[nb]['wv']=np.tile([.5,.5,0,0],(len(OUT[nb]['p']),1));q=OUT[nb]['p']-C;OUT[nb]['ext']=np.where((np.linalg.norm((q-V(0,.87,.24))/V(.1,.12,.09),axis=1)<1),1.,np.where(q[:,1]<.12,.5,0.));OUT[nb]['uv']=q[:,:2]
NU,NV=12,16;g=np.zeros((NV+1,NU+1,3));uv=np.zeros((NV+1,NU+1,2))
for a in range(NV+1):
    for b in range(NU+1):
        v=a/NV;u=b/NU*2-1;g[a,b]=c(u*(.2+.42*v),.76-.12*v-.1*u*u,-.06-1.75*v-.05*np.cos(u*3)*0+.09*u*u);uv[a,b]=[u,v]
n=(NV+1)*(NU+1);nb=len(OUT);sheet(g,uv.reshape(-1,2),np.tile([cb,n0,0,0],(n,1)),np.tile([.5,.5,0,0],(n,1)),np.repeat(np.linspace(0,1,NV+1),NU+1));OUT[nb]['kind'][:]=8
# ---- paketle
off=0;F=[]
for o in OUT:F.append(o['f']+off);off+=len(o['p'])
cat=lambda k:np.concatenate([o[k] for o in OUT]);p=cat('p');n=cat('n');uv=cat('uv');f=np.concatenate(F);wi=cat('wi');wv=cat('wv');lo=p.min(0);hi=p.max(0);ul=uv.min(0);uh=uv.max(0)
# önbellek için üçgen sırası
q=lambda a,l,h:np.round((a-l)/(h-l)*65535).astype('<u2');w8=np.round(wv*255).astype(int);w8[np.arange(len(w8)),w8.argmax(1)]+=255-w8.sum(1);assert(w8>=0).all()
m8=np.stack([np.round(np.clip(cat('ao'),0,1)*255),np.round(np.clip(cat('bel'),0,1)*255),cat('kind')*20,np.round(np.clip(cat('ext'),0,1)*255)],1).astype('u1')
def dl(a):a=a.astype(np.int32);d=np.diff(a,axis=0,prepend=0);return (d&0xffff).astype('<u2')
idx=f.ravel().astype(np.int64);di=np.diff(idx,prepend=0);zz=np.where(di>=0,di*2,-di*2-1).astype('<u4')
blocks=[dl(q(p,lo,hi)).T.tobytes(),np.round(n*127).astype('i1').T.tobytes(),dl(q(uv,ul,uh)).T.tobytes(),m8.T.tobytes(),wi.astype('u1').T.tobytes(),w8.astype('u1').T.tobytes(),zz.tobytes()]
raw=b''.join(blocks);cz=zlib.compressobj(9,zlib.DEFLATED,-15);z=cz.compress(raw)+cz.flush();hdr=dict(nv=len(p),ni=len(idx),lo=lo.tolist(),hi=hi.tolist(),ul=ul.tolist(),uh=uh.tolist(),bones=B)
nm='lite' if LITE else 'dragon';open(f'build/{nm}.bin','wb').write(z);json.dump(hdr,open(f'build/{nm}.json','w'));print('toplam',len(p),'köşe',len(f),'üçgen',len(B),'kemik',f'{len(z)/1e6:.2f} MB sıkışık',f'{time.time()-t0:.1f}s')
