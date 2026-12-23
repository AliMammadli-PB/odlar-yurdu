# İçərişəhər: Qız qalası, qala divarları, Şirvanşahlar sarayı, Sınıq qala, Cümə məscidi
from lib import *
L2=lambda x,z:(x-1396.,z-196.)
SC='bda683'   # köhnə əhəng
def qiz():
    m=Mesh('qiz');cx,cz=L2(1.05,-5.35);yb=7.6;y0=10.2;H=29.;R=8.35;c1=hexc('b39c76');c2=hexc('c0a981');n=72
    a0=0
    # aşağı hissə: hamar, azca maili
    pr=[(R+.55,yb),(R+.5,y0+.3),(R+.42,y0+.9),(R+.30,y0+.95)]
    y=y0+.95;k=0
    while y<y0+13.4:
        r=R+.30-.018*(y-y0);pr+=[(r+(.035 if k%2 else 0),y+.02),(r+(.035 if k%2 else 0),y+.84)];y+=.86;k+=1
    m.lathe(pr,n,OLD,c1,cx,cz,crease=20)
    # yuxarı: qabarıq/çökük cərgələr
    pr=[pr[-1]]
    while y<y0+H-1.75:
        r=R+.02-.012*(y-y0-13);pr+=[(r+.17,y+.03),(r+.17,y+.29),(r-.03,y+.33),(r-.03,y+.60)];y+=.62
    m.lathe(pr,n,OLD,c2,cx,cz,crease=20);yt=y0+H
    r=pr[-1][0];m.lathe([pr[-1],(r+.18,y+.05),(r+.18,yt-.12),(r+.26,yt-.12),(r+.26,yt+.06),(r-.75,yt+.06),(r-.75,yt-1.05)],n,OLD,c2,cx,cz,crease=20)
    m.lathe([(r-.75,yt-1.05),(0,yt-1.0)],n,PAVE,'a99a80',cx,cz,crease=50) if False else m.poly(np.stack([cx+(r-.7)*np.cos(np.linspace(0,2*pi,40)[:-1]),cz+(r-.7)*np.sin(np.linspace(0,2*pi,40)[:-1])],1),(),'xz',yt-1.05,PAVE,'a5957a')
    # dam: pilləkən köşkü, işıq quyusu, şüşə məhəccər
    with m.at(cx-3.2,yt-1.05,cz+1.5,.5):m.box(-1.3,1.3,0,2.1,-1.6,1.6,OLD,c2,'b');m.box(-1.45,1.45,2.1,2.25,-1.75,1.75,OLD,c2);m.poly(rect(0,0,.95,1.8),(),'xy',1.62,WOOD)
    m.lathe([(1.5,yt-1.05),(1.5,yt-.35),(1.2,yt-.35),(1.2,yt-1.0)],20,OLD,c2,cx+1.5,cz-1.5);m.lathe([(1.2,yt-.5),(.0,yt-.25)],20,GLASS,None,cx+1.5,cz-1.5)
    a=np.linspace(0,2*pi,41)[:-1];m.rail(cw(np.stack([cx+(r-.5)*np.cos(a),cz+(r-.5)*np.sin(a)],1)),yt+.0,.75)
    # kontrfors (şərqə çıxan bütöv dişli hissə)
    F=[(6.2,-10.6),(9.21,-7.9),(19.62,-1.45),(18.95,1.75),(8.73,-1.75),(5.5,1.2)];F=[L2(*q) for q in F];p=cw(F);top=yt-.6
    pass
    y=yb;k=0;P=[]
    while y<top-1.2:
        o=.07 if y<y0+13.4 else (.12 if k%2 else -.02);d=.86 if y<y0+13.4 else .31;P+=[(o if y>y0 else .25,y),(o if y>y0 else .25,min(y+d,top-1.2))];y+=d;k+=1
    m.sweep(p,P+[(.1,top-1.2),(.18,top-1.15),(.18,top)],True,OLD,c1);m.poly(p,(),'xz',top,OLD,c2)
    # dar pəncərələr (cənub-şərq tərəf), giriş (qərb)
    def slot(az,y,w,h,mat=WIN,kind=tudor,fr=.22,col=None,dd=.35):
        b=radians(az);rr=R+.02+(.30 if y<y0+13 else .10)
        with m.at(cx+sin(b)*rr,y,cz+cos(b)*rr,b):
            o=kind(0,0,w,h);W=w/2+fr;q=rect(0,-.18,2*W,h+fr+.18)
            hole=o;m.poly(q,[hole],'xy',.12,OLD,c2);m.ring(q,q,-.6,.12,OLD,c2);m.ring(o,o,-dd,.12,OLD,c1,flip=True);m.poly(o,(),'xy',-dd+.42 if mat==WIN else -dd+.38,mat,col)
    radians=math.radians
    for i,(az,h) in enumerate([(28,6.4),(24,10.2),(22,14.2),(20,17.6),(18,21.),(16,24.3)]):slot(az,y0+h,.75,1.7,dd=.30)
    slot(150,y0+17.,.6,1.4,dd=.3);slot(205,y0+21.,.6,1.4,dd=.3)
    slot(-75,y0-.1,1.5,2.7,WOOD,tudor,.35,dd=.3);slot(-62,y0+13.2,1.5,.9,OLD,rect,.12,'cbb893',dd=.02);slot(8,y0+14.6,1.3,.8,OLD,rect,.12,'cbb893',dd=.02)
    # ətraf: alçaq dairəvi hasar və tağlı arkada qalıqları (qərbdə)
    a=np.linspace(math.radians(100),math.radians(330),40);W=np.stack([cx+13.2*np.cos(-a),cz+13.2*np.sin(-a)],1);yg=D.h(W[:,0],W[:,1])
    q=[np.array(L2(x,z)) for x,z in[(-36,18),(-41.5,-3.5),(-13.5,-28.5)]]
    for u,v,nb in((q[0],q[1],5),(q[1],q[2],9)):
        yy=float(min(D.h(*u),D.h(*v)));ctx,L=m.face(v,u,yy)   # tağlar meydana (şərqə) baxır
        B=L/nb;hh=4.5
        with ctx:
            for i in range(nb):
                x=i*B;xc=x+B/2;m.cell(x,x+B,0,hh,tudor(xc,0,B-.95,3.5),depth=.9,m=OLD,c=c2,pane=None,arch=.22,archp=.06);m.box(x-.62,x+.62,-1.4,.0,-1.05,.12,OLD,c1,'b')

            # arxa divar və dam
            m.quad((0,-1.5,-4.),(L,-1.5,-4.),(L,hh,-4.),(0,hh,-4.),OLD,c1);m.box(-.5,L+.5,hh,hh+.45,-4.3,.18,OLD,c2,'');m.quad((L,-1.5,-4.3),(0,-1.5,-4.3),(0,hh,-4.3),(L,hh,-4.3),OLD,c1)
            m.quad((0,hh,-.9),(L,hh,-.9),(L,0,-.9),(0,0,-.9),OLD,c1) if False else None
            for s_ in(0,1):
                X=-.5 if s_==0 else L+.5
                if s_==0:m.quad((X,-1.5,-4.3),(X,-1.5,0),(X,hh,0),(X,hh,-4.3),OLD,c1)
                else:m.quad((X,-1.5,0),(X,-1.5,-4.3),(X,hh,-4.3),(X,hh,0),OLD,c1)
    m.solids=[[cx,cz,8.6,yb,yt],[cx+11,cz+3.5,4,yb,top],[cx+15.5,cz+5,2.5,yb,top]];m.hide=D.inside(shapely.Polygon([L2(-6,-13),L2(20,-10),L2(20,4),L2(-6,4)]));return m
# --------------------------------------------------------- qala divarları
WN=[(-247.5,-244.5),(-225,-252.5),(-200,-264.5),(-176,-277),(-151,-290),(-122.5,-296.8),(-93,-296.8)]
WN2=[(-62.5,-297.2),(-33,-298),(-12,-281.5),(-11,-280)]
WW=[(-435,-12),(-429,-45),(-420,-80),(-408,-105),(-390,-122)]
def buyuk():   # qərb divarı: Böyük Qala küçəsinin bayırı
    return [(-431,22),(-425,48),(-422,80),(-419,110),(-413,140),(-405,165),(-392,186),(-377,205),(-362,219),(-345,229),(-326,240),(-310,252)]
def wall(m,line,h0=7.6,t=2.2,tw=(),twr=3.2,seed=0,c=SC,twh=1.9,ends=True):
    """dişli divar. line soldan sağa (bayırdan baxanda). tw: qüllələrin xətt üzrə məsafələri"""
    p=np.array([L2(*q) for q in line]);q=resample(p,2.,False);n=len(q);d=nrm(np.gradient(q,axis=0));o=np.stack([-d[:,1],d[:,0]],1);g=np.minimum(D.h(q[:,0],q[:,1]),D.h(*(q+o*3).T))
    from scipy.ndimage import uniform_filter1d as U
    gt=U(np.maximum(g,U(g,15,mode='nearest')),25,mode='nearest');yt=np.maximum(gt+h0,g+5.5);S=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];rg=np.random.default_rng(seed);c=hexc(c)
    lv=np.array([0,.08,.3,.55,.8,1.]);bat=np.array([.55,.42,.3,.17,.07,0])
    def side(off,sg):
        J=rg.normal(0,.035,(n,len(lv)));J[0]=J[-1]=0;P=np.zeros((n,len(lv),3));C=np.zeros((n,len(lv),3))
        for j,(l,b) in enumerate(zip(lv,bat)):
            e=off+sg*(b+J[:,j]);P[:,j,0]=q[:,0]+o[:,0]*e;P[:,j,2]=q[:,1]+o[:,1]*e;P[:,j,1]=(g-2)+(yt-g+2)*l;C[:,j]=c*(1+.10*noise3(P[:,j]*3)[:,None])*(.86+.14*min(1,l*3))
        m.grid(P,OLD,C,flip=sg<0,u=np.tile(S[:,None],(1,len(lv))))
        return P
    f=side(t/2,1);b=side(-t/2,-1)
    T_=np.stack([f[:,-1],b[:,-1]],1);m.grid(T_,OLD,c*.92,smooth=False)
    if ends:
        for i,fl in((0,True),(n-1,False)):m.grid(np.stack([f[i],b[i]],0),OLD,c,flip=fl,smooth=False)
    # dişlər
    st=1.55;k=int(S[-1]/st)
    for i in range(k):
        s=(i+.5)*S[-1]/k;x=np.interp(s,S,q[:,0]);z=np.interp(s,S,q[:,1]);y=np.interp(s,S,yt);dx=np.interp(s,S,d[:,0]);dz=np.interp(s,S,d[:,1])
        if any(abs(s-a)<twr*.95 for a in tw):continue
        with m.at(x-dz*(t/2-.3),y-.05,z+dx*(t/2-.3),math.atan2(-dz,dx)):merlon(m,1.12,1.35,.55,c*(1+rg.normal(0,.05)))
    for a in tw:
        x=np.interp(a,S,q[:,0]);z=np.interp(a,S,q[:,1]);gy=np.interp(a,S,g);y=np.interp(a,S,yt)+twh;ox,oz=-np.interp(a,S,d[:,1]),np.interp(a,S,d[:,0]);tower(m,x+ox*.6,z+oz*.6,gy-2,y,twr,c,math.atan2(ox,oz))
        m.solids.append([x,z,twr+.4,gy-2,y+1.2])
    for i in range(0,n,4):m.solids.append([float(q[i,0]),float(q[i,1]),t*.9,float(g[i]-2),float(yt[i]+1.2)])
def tower(m,x,z,y0,y1,r,c,ang,n=22):
    m.lathe([(r+.5,y0),(r+.42,y0+2.4),(r+.16,(y0+y1)/2),(r,y1-1.3),(r+.02,y1-1.0),(r+.28,y1-.55),(r+.28,y1)],n,OLD,c,x,z,crease=25);a=-np.linspace(0,2*pi,n+1)[:-1]
    m.poly(np.stack([x+(r+.28)*np.cos(a),z+(r+.28)*np.sin(a)],1),(),'xz',y1-.02,OLD,c*.9);k=int(2*pi*r/1.55)
    for i in range(k):
        b=2*pi*i/k
        with m.at(x+sin(b)*(r+.02),y1-.05,z+cos(b)*(r+.02),b):merlon(m,1.12,1.35,.5,c)
    for b in(-50,0,50):   # atəş yarıqları
        e=ang+math.radians(b);rr=r+.16
        for yy in(.45,.72):
            with m.at(x+sin(e)*(rr+.04),y0+2+(y1-y0-2)*yy,z+cos(e)*(rr+.04),e):m.poly(rect(0,0,.22,1.),(),'xy',0.03,WIN,'171410')
    # maşikuli konsolları
    for i in range(n):
        b=2*pi*i/n
        with m.at(x+sin(b)*(r+.02),y1-.95,z+cos(b)*(r+.02),b):m.box(-.13,.13,-.35,.4,0,.24,OLD,c*.95,'nt')
def gate(m,a,b,y0,H,arches,c=SC,depth=3.4):
    """darvaza bloku a->b (bayır üz). arches: [(x mərkəz, en, hünd)]"""
    c=hexc(c);ctx,L=m.face(a,b,y0)
    with ctx:
        xs=[0]+[ (arches[i][0]+arches[i+1][0])/2 for i in range(len(arches)-1)]+[L]
        for sd in(0,1):
            with m.at(M=np.eye(4) if sd==0 else np.array([[-1,0,0,L],[0,1,0,0],[0,0,-1,-depth],[0,0,0,1.]])):
                for i,(x,w,h) in enumerate(arches if sd==0 else [(L-x,w,h) for x,w,h in arches[::-1]]):
                    X=xs if sd==0 else [L-v for v in xs[::-1]]
                    m.cell(X[i],X[i+1],0,H,tudor(x,0,w,h),depth=depth/2,m=OLD,c=c,pane=None,rear=False,arch=.45,archp=.14)
                    # düzbucaqlı çərçivə (piştaq)
                    for bx in[(x-w/2-.95,x-w/2-.7,0,h+1.35),(x+w/2+.7,x+w/2+.95,0,h+1.35),(x-w/2-.95,x+w/2+.95,h+1.35,h+1.62)]:m.box(*bx,0,.18,OLD,c*1.05,'n')
                    m.poly(circ(x-w*.28,h+.55,.26,10),(),'xy',.1,OLD,c*1.1);m.poly(circ(x+w*.28,h+.55,.26,10),(),'xy',.1,OLD,c*1.1)
                    m.box(x-.7,x+.7,h+1.85,h+2.75,0,.12,OLD,c*1.12,'n')
                m.quad((0,-2.5,0),(L,-2.5,0),(L,0,0),(0,0,0),OLD,c)
        m.box(0,L,H,H+.05,-depth,0,OLD,c*.95,'')
        for zz in(-.3,-depth+.3):
            k=int(L/1.5)
            for i in range(k):
                with m.at((i+.5)*L/k,H,zz):merlon(m,1.1,1.3,.5,c)
        for X,fl in((0,1),(L,0)):
            q=[(X,-2.5,-depth),(X,-2.5,0),(X,H,0),(X,H,-depth)];q=q if fl else q[::-1];m.quad(*q,OLD,c)
def qala():
    m=Mesh('qala')
    def cum(l):p=np.array(l);return np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    s=cum(WN);wall(m,WN,tw=[s[1],s[2],s[3],s[4],s[5]+.5,s[6]-.5],seed=1);s2=cum(WN2);wall(m,WN2,tw=[.0+.3,s2[1]],seed=2)
    y=float(D.h(*L2(-78,-296)));gate(m,L2(-60.5,-299) if False else L2(-86.8,-298.6),L2(-69.4,-298.6),y,9.6,[(4.6,4.3,5.6),(12.9,4.3,5.6)]) if False else None
    # bayır (şimal) tərəf: soldan sağa = şərqdən qərbə baxış -> a=şərq
    gate(m,L2(-69.0,-298.8),L2(-87.2,-298.8),y,9.4,[(4.7,4.4,5.7),(13.4,4.4,5.7)])
    m.solids+= [[*L2(-69.5,-297),1.8,y,y+10.5],[*L2(-78,-297),1.4,y,y+10.5],[*L2(-87,-297),1.8,y,y+10.5]]
    B=buyuk();s=cum(B);wall(m,B[::-1],tw=[s[-1]-s[i] for i in(1,3,4,5,6,7,8,9,10)],seed=3,twr=3.4)
    s=cum(WW);wall(m,WW[::-1],tw=[s[-1]-s[1],s[-1]-s[2],s[-1]-s[3]],seed=4,twr=3.4)
    # metro tərəfdə tağlı giriş
    a,b=L2(-431.5,21),L2(-435.3,-11.5);y=float(min(D.h(*a),D.h(*b)));a=np.array(a);b=np.array(b);d=nrm(b-a);a=a+d*9;b=a+d*14;y=float(min(D.h(*a),D.h(*b)));gate(m,b,a,y,8.6,[(3.7,4.2,5.4),(10.3,4.2,5.4)])
    m.hide=[22840,22861];from collections import Counter
    P=shapely.unary_union([shapely.LineString([L2(*q) for q in l]).buffer(2.4) for l in(WN,WN2,B,WW)]);m.info['overlap']=D.inside(P,.35);m.hide=sorted(set(m.hide+m.info['overlap']));return m

# --------------------------------------------------------- Şirvanşahlar sarayı
def octa(x,z,r,n=8,ph=None):
    a=np.linspace(0,2*pi,n,endpoint=False)+(pi/n if ph is None else ph);return cw(np.stack([x+r*np.cos(a),z+r*np.sin(a)],1))
def portal(m,W,H,aw,ah,d=1.6,c=SC,tiers=5,door=(1.5,2.6)):
    """piştaq: hündür çərçivə, sivri tağ taxçası, muqarnas yarımgünbəzi. yerli çərçivə, mərkəz x=0, üz z=0"""
    c=hexc(c);h=tudor(0,0,aw,ah,.9);m.cell(-W/2,W/2,0,H,h,depth=.35,m=STONE,c=c,pane=None,arch=.16,archp=.07)
    for x0,x1,y0,y1 in[(-W/2+.18,-W/2+.42,0,H-.2),(W/2-.42,W/2-.18,0,H-.2),(-W/2+.18,W/2-.18,H-.42,H-.18)]:m.box(x0,x1,y0,y1,0,.10,STONE,c*1.04,'n')
    m.box(-W/2-.12,W/2+.12,H,H+.28,-d-.3,.16,STONE,c,'');m.box(-W/2,W/2,-1.5,H,-d-.3,0,STONE,c,'tbf');m.box(-W/2,W/2,-1.5,0,-.3,0,STONE,c,'tbnlr')
    for s_ in(-1,1):m.poly(circ(s_*aw*.36,ah+.35,.3,12),(),'xy',.06,STONE,c*1.1)
    # taxça: yarımçoxbucaqlı plan
    r=aw/2+.2;a=np.linspace(pi,2*pi,7);pl=np.stack([r*np.cos(a),-.25+d*np.sin(a)],1)[::1];hs=ah-r*.9
    ps=[(x,z) for x,z in pl]   # sol->sağ, içəriyə baxan üz kənara
    for i in range(6):
        u,v=pl[i],pl[i+1]
        if i in(2,3):continue
        m.quad((u[0],0,u[1]),(v[0],0,v[1]),(v[0],hs,v[1]),(u[0],hs,u[1]),STONE,c)
    u,v=pl[2],pl[4];ctx,L=m.face(u,v)
    with ctx:
        m.cell(0,L,0,hs,tudor(L/2,0,min(door[0],L*.8),door[1]),depth=.3,m=STONE,c=c,pane=WOOD,arch=.14);m.box(L/2-.8,L/2+.8,door[1]+.35,door[1]+1.05,0,.06,STONE,c*1.1,'n')
        m.quad((0,hs,0),(L,hs,0),(L/2,hs,.0),(0,hs,0),STONE,c)
    # muqarnas: içəri yığılan dişli yaruslar
    top=ah+.12;T=tiers;pf=[(r*(1-(k/T)**1.5),hs+(top-hs)*k/T) for k in range(T+1)]   # taxça alnı: tağla muqarnas arasındakı boşluq
    m.poly([(-r-.3,hs),*[(-x,y) for x,y in pf],*[(x,y) for x,y in pf[:-1][::-1]],(r+.3,hs),(r+.3,top+.4),(-r-.3,top+.4)],(),'xy',-.252,STONE,c)
    for k in range(T):
        f0=1-(k/T)**1.5;f1=1-((k+1)/T)**1.5;y0=hs+(top-hs)*k/T;y1=hs+(top-hs)*(k+1)/T;n=max(3,2*(T-k)+1);an=np.linspace(pi,2*pi,n+1)+0
        for i in range(n):
            am=(an[i]+an[i+1])/2;q=lambda f,a,y:(r*f*cos(a),y,-.25+(d*f)*sin(a))
            A0,B0=q(f0,an[i],y0),q(f0,an[i+1],y0);A1,B1=q(f1,an[i],y1),q(f1,an[i+1],y1);M1=q(f1*.9+f0*.1,am,y1);M0=q(f0*1.0,am,y0+(y1-y0)*.35);Mx=q(f0*1.03,am,y0+(y1-y0)*.9)
            m.add([A0,B0,B1,A1,Mx],[(0,1,4),(1,2,4),(3,0,4)],STONE,c*(1.02-.03*(i%2)));m.add([A1,B1,Mx],[(0,2,1)],STONE,c*.9)
def saray():
    m=Mesh('saray');c1=hexc('c6b08a');c2=hexc('bfa882');c3=hexc('cdb994');g=lambda x,z:float(D.h(*L2(x,z)))
    osm=lambda i:cw(D.R[i][0])
    # --- yaşayış binası (22795): iki mərtəbə, kor hamar divarlar, kiçik tağlı pəncərələr, qərbdə baş portal
    P=osm(22795);gy=D.h(P[:,0],P[:,1]);yt=float(gy.max())+8.6;yb=float(gy.min())-1.5;rg=np.random.default_rng(4);n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];L=np.hypot(*(b-a));y0=min(D.h(*a),D.h(*b));d=(b-a)/L;out=np.array([-d[1],d[0]]);H=yt-y0;main=L>18 and out[0]<-.8
        low=H-4.1
        rows=[(low*.5,None),(low*.5,dict(bw=5.2,kind='rect',w=.55,h=.9,sill=.2,depth=.35,arch=.0,skip=lambda i,n:(i%2==1))),(4.1,dict(bw=3.6,kind='tudor',w=1.05,h=1.9,sill=.9,depth=.4,arch=.14,archp=.05,mull=1,trans=(.55,)) if L>5 else None)]
        m.facade(a,b,y0,rows,STONE,c1,yb=yb)
        if main:
            ctx,LL=m.face(a,b,float(max(D.h(*a),D.h(*b)))-.1)
            with ctx:
                with m.at(LL*.42,0,1.7):portal(m,5.6,yt-max(D.h(*a),D.h(*b))+1.1,3.3,7.0,1.5,c3)
    m.sweep(P,[(0,yt),(.14,yt+.04),(.14,yt+.22),(.3,yt+.34),(.3,yt+.55),(-.35,yt+.55),(-.35,yt)],True,STONE,c2);m.poly(P,(),'xz',yt+.02,PAVE,'b3a68c')
    cx,cz=P[:,0].mean(),P[:,1].mean();x,z=L2(-318.5,-13.5)   # mərkəzi səkkizguşəli zalın günbəzi
    def drumdome(x,z,r,y,hd,h,c=c3,n=8,win=True,k=24):
        o=octa(x,z,r,n)
        for i in range(n):m.facade(o[i],o[(i+1)%n],y,[(hd,dict(n=1,kind='tudor',w=r*.26,h=hd*.6,sill=hd*.2,depth=.2,arch=.08) if win else None)],STONE,c)
        m.sweep(o,[(0,y+hd),(.1,y+hd),(.18,y+hd+.12),(.18,y+hd+.26),(-.2,y+hd+.3)],True,STONE,c);m.poly(o,(),'xz',y+hd+.2,STONE,c);m.dome(r*.94,y+hd+.2,h,STONE,c,k,9,x,z,'point');m.lathe([(.05,y+hd+h),(.16,y+hd+h+.35),(.04,y+hd+h+.6),(0,y+hd+h+1.2)],6,GOLD,None,x,z)
    drumdome(x,z,4.6,yt,1.7,3.6);drumdome(*L2(-309.5,-20.5),1.9,yt,.9,1.6,n=8,k=16,win=False);drumdome(*L2(-311,-6),1.7,yt,.8,1.4,k=16,win=False);drumdome(*L2(-324,3.5),1.5,yt,.8,1.3,k=16,win=False)
    # --- Divanxana: həyət arkadası + rotonda
    gg=g(-334,-37)+.2;U=dict(xw=-347.3,xe=-321.6,zn=-51.1,zs=-28.6,t=3.1);X0,X1,Z0,Z1=U['xw'],U['xe'],U['zn'],U['zs'];hh=6.1;tt=3.1;yl=min(g(X0,Z0),g(X1,Z0),g(X0,Z1),g(X1,Z1))-1.5
    outr=[L2(X0,Z1),L2(X0,Z0),L2(X1,Z0),L2(X1,Z1)];inn=[L2(X0+tt,Z1),L2(X0+tt,Z0+tt),L2(X1-tt,Z0+tt),L2(X1-tt,Z1)]
    for a,b in zip(outr[:-1],outr[1:]):
        # bayır: kor divar
        m.facade(b,a,gg,[(hh,None)],STONE,c1,yb=yl)
    for a,b,nb in zip(inn[:-1],inn[1:],(6,5,6)):
        ctx,L=m.face(a,b,gg);B=L/nb
        with ctx:
            for i in range(nb):m.cell(i*B,(i+1)*B,0,hh,tudor((i+.5)*B,.0,B-.62,4.6,.85),depth=.5,m=STONE,c=c3,pane=None,arch=.12,archp=.05)
            m.quad((L,0,-.5),(0,0,-.5),(0,hh,-.5),(L,hh,-.5),STONE,c1) if False else None
            m.quad((0,0,-tt+.3),(L,0,-tt+.3),(L,hh,-tt+.3),(0,hh,-tt+.3),STONE,c1)
    for a,b in((outr[0],inn[0]),(inn[3],outr[3])):m.facade(a,b,gg,[(hh,None)],STONE,c1,yb=yl)
    ring=[*outr,*inn[::-1]];m.poly(ring,(),'xz',gg+hh+.3,PAVE,'b9aa8c');m.poly(ring,(),'xz',gg+hh-.02,STONE,c1,flip=True);m.sweep(cw(ring),[(0,gg+hh),(.12,gg+hh+.05),(.22,gg+hh+.3),(.22,gg+hh+.5),(-.2,gg+hh+.5),(-.2,gg+hh+.3)],True,STONE,c2)
    m.poly([L2(X0+.2,Z0+.2),L2(X1-.2,Z0+.2),L2(X1-.2,Z1),L2(X0+.2,Z1)],(),'xz',gg,PAVE,'b7a98d')
    # portal (şimal, küçəyə)
    ctx,L=m.face(L2(-331.2,Z0-.0),L2(-337.2,Z0-.0),min(g(-334,-53),gg))
    with ctx:
        with m.at(L/2,0,1.5):portal(m,5.2,9.4,3.0,7.0,1.35,c3)
    x,z=L2(-333.9,-36.6);S=octa(x,z,6.75);m.extrude(S,gg-1,gg+.75,STONE,c2);m.sweep(S,band(gg+.55,.2,.12),True,STONE,c2);y=gg+.75;O=octa(x,z,5.75);Ih=5.1
    for i in range(8):   # örtülü qalereya: sivri tağlar, küncdə nazik sütun
        a,b=O[i],O[(i+1)%8];ctx,L=m.face(a,b,y)
        with ctx:m.cell(0,L,0,Ih,tudor(L/2,0,L-.75,4.2,.95),depth=.55,m=STONE,c=c3,pane=None,arch=.13,archp=.06);m.box(0,L,Ih-.02,Ih,-.55,0,STONE,c3,'ltrfn')
        q=a+(np.array([x,z])-a)*.03;m.column(q[0],q[1],y,y+2.75,.24,8,STONE,c3,sq=False)
    I=octa(x,z,3.75)
    for i in range(8):
        m.facade(I[i],I[(i+1)%8],y,[(Ih,dict(n=1,kind='tudor',w=.95,h=2.3,sill=.1 if i%2 else 1.2,depth=.3,arch=.1,pane=WOOD if i%4==1 else WIN))],STONE,c3)
        a,b=O[i],O[(i+1)%8];u,v=I[i],I[(i+1)%8];m.quad((a[0],y+Ih-.05,a[1]),(b[0],y+Ih-.05,b[1]),(v[0],y+Ih-.05,v[1]),(u[0],y+Ih-.05,u[1]),STONE,c1) if False else m.add([(a[0],y+Ih-.05,a[1]),(b[0],y+Ih-.05,b[1]),(v[0],y+Ih-.05,v[1]),(u[0],y+Ih-.05,u[1])],[(0,2,1),(0,3,2)] if True else 0,STONE,c1)
    m.sweep(O,[(0,y+Ih),(.1,y+Ih+.03),(.25,y+Ih+.22),(.25,y+Ih+.42),(-.3,y+Ih+.5)],True,STONE,c2);m.poly(O,(),'xz',y+Ih+.42,STONE,c2);drumdome(x,z,3.6,y+Ih+.4,1.5,3.3)
    # --- Şah məscidi: iki günbəz + minarə
    x0,x1,z0,z1=-362.6,-351.7,-3.4,10.2;Q=cw([L2(x0,z0),L2(x1,z0),L2(x1,z1),L2(x0,z1)]);y0=max(g(x0,z0),g(x1,z1),g(x0,z1),g(x1,z0));yb=min(g(x0,z0),g(x1,z1),g(x0,z1),g(x1,z0))-1.5;H=6.4
    for i in range(4):m.facade(Q[i],Q[(i+1)%4],y0,[(H,dict(bw=4.6,kind='tudor',w=.8,h=1.7,sill=2.3,depth=.35,arch=.12))],STONE,c1,yb=yb)
    m.sweep(Q,[(0,y0+H),(.1,y0+H),(.22,y0+H+.2),(.22,y0+H+.45),(-.3,y0+H+.45),(-.3,y0+H)],True,STONE,c2);m.poly(Q,(),'xz',y0+H+.1,STONE,c2);drumdome(*L2(-357.2,4.6),3.7,y0+H,1.1,3.3,win=False);drumdome(*L2(-357.2,-1.0),1.75,y0+H,.7,1.6,k=16,win=False)
    ctx,L=m.face(L2(x0+7.4,z0),L2(x0+3.4,z0)) if False else m.face(L2(x1-3.2,z0-.0),L2(x1-7.4,z0-.0),y0)
    with ctx:
        with m.at(L/2,0,.55):portal(m,3.6,H+.9,2.0,4.6,.5,c3,tiers=4,door=(1.0,2.1))
    minaret(m,*L2(-352.8,-2.2),yb,22.5+y0-yb-1.0,1.32,c3,rings=((.55,.25),(.86,.9),(.93,.2)),top=.20)
    # --- Türbə
    P=osm(22799);gy=D.h(P[:,0],P[:,1]);yb=float(gy.min())-1.5;y0=float(gy.max());H=5.9
    if len(P)==4:
        for i in range(4):m.facade(P[i],P[(i+1)%4],y0,[(H,dict(bw=5,kind='tudor',w=.7,h=1.2,sill=2.6,depth=.35,arch=.12))],STONE,c1,yb=yb)
        L=[np.hypot(*(P[(i+1)%4]-P[i])) for i in range(4)];east=max(range(4),key=lambda i:((P[i]+P[(i+1)%4])/2)[0]);a,b=P[east],P[(east+1)%4];ctx,LL=m.face(a,b,y0-.3)
        with ctx:
            with m.at(LL/2,0,1.15):portal(m,4.8,H+2.2,2.9,6.0,1.1,c3)
    m.sweep(P,[(0,y0+H),(.1,y0+H),(.22,y0+H+.2),(.22,y0+H+.45),(-.3,y0+H+.45),(-.3,y0+H)],True,STONE,c2);m.poly(P,(),'xz',y0+H+.1,STONE,c2);x,z=P.mean(0);r=3.55
    o=octa(x,z,r,6);m.extrude(o,y0+H,y0+H+1.6,STONE,c3,top=False);m.sweep(o,band(y0+H+1.35,.25,.15),True,STONE,c2)   # altıüzlü günbəz, ulduz naxışı
    k=12;t=np.linspace(0,1,9);an=-np.linspace(0,2*pi,6*8+1)-pi/6;f=np.cos(pi/6)/np.cos((np.mod(-an-pi/6,pi/3))-pi/6);R=r*np.cos(t*pi/2)**.82;Y=y0+H+1.6+3.5*(.84*np.sin(t*pi/2)+.16*t**3);m.grid(np.stack([x+np.outer(np.cos(an)*f,R),np.tile(Y,(len(an),1)),z+np.outer(np.sin(an)*f,R)],2),STONE,c3,closed=True)
    for i in range(6):   # tillərdə qabırğa
        a=pi/6+pi/3*i;p=np.stack([x+cos(a)*R*1.012,Y,z+sin(a)*R*1.012],1);w=np.array([-sin(a),0,cos(a)])*.09;e=np.array([cos(a),.3,sin(a)])*.07
        for u,v in zip(p[:-1],p[1:]):m.quad(u-w+e,u+w+e,v+w+e,v-w+e,STONE,c1) if np.dot(np.cross(2*w,v-u),e)>0 else m.quad(u+w+e,u-w+e,v-w+e,v+w+e,STONE,c1)
    m.lathe([(.06,Y[-1]),(.16,Y[-1]+.3),(.04,Y[-1]+.55),(0,Y[-1]+1.1)],6,GOLD,None,x,z)
    # --- Seyid Yəhya Bakuvi türbəsi: səkkizguşə, çadır dam
    x,z=L2(-312.7,24.9);y0=g(-312.7,24.9);o=octa(x,z,2.45)
    for i in range(8):m.facade(o[i],o[(i+1)%8],y0,[(5.0,dict(n=1,kind='tudor',w=.6,h=1.1 if i%4 else 1.9,sill=1.9 if i%4 else .1,depth=.3,arch=.09,pane=WIN if i%4 else WOOD))],STONE,c3,yb=y0-1.8)
    m.sweep(o,[(0,y0+5),(.1,y0+5),(.24,y0+5.2),(.24,y0+5.4)],True,STONE,c2);m.lathe([(2.2,y0+5.4),(2.95,y0+5.4),(0,y0+9.1)],8,STONE,c3,x,z,flat=True,ph=pi/8);m.lathe([(.05,y0+9),(.14,y0+9.3),(0,y0+9.9)],6,GOLD,None,x,z)
    # --- Keyqubad məscidi qalıqları (alçaq divar xarabaları + sütun kötükləri)
    x,z=L2(-368,1.5);y0=g(-368,1.5)
    with m.at(x,y0,z,.08):
        for q in[(-5,5,-1,1.1,-4.6,-3.9),(-5,-4.3,-1,1.6,-3.9,4.4),(4.3,5,-1,.7,-3.9,4.4),(-4.3,-1,-1,.9,3.7,4.4),(1.4,4.3,-1,1.3,3.7,4.4)]:m.box(*q[:4],q[4],q[5],OLD,c2,'b')
        for dx in(-2,2):
            for dz in(-1.8,1.8):m.lathe([(.42,-.5),(.42,.9),(0,.9)],10,OLD,c2,dx,dz,crease=20)
    # --- hasar divarı (OSM city_wall xətti) və Murad darvazası
    W=[np.array(gg_.coords) for n_,cl,nm,h_,f_,gg_ in D.osm() if cl=='city_wall']
    if W:
        w=max(W,key=len);w=w[:-1] if np.allclose(w[0],w[-1]) else w;body=shapely.unary_union([shapely.Polygon(osm(i)).buffer(.7) for i in(22795,22797,22796,22798,22799,23706) if len(D.R[i][0])>3]);ln=shapely.LineString(np.vstack([w,w[:1]])).difference(body)
        for q in getattr(ln,'geoms',[ln]):
            if q.length<4:continue
            m.fence(np.array(q.coords),3.6,.7,m=OLD,c=c2,cc=c1)
    y0=g(-283.5,4);ctx,L=m.face(L2(-284.6,11),L2(-284.9,0) ,y0-.2)
    with ctx:
        with m.at(L/2,0,.6):portal(m,6.2,8.8,3.4,6.9,1.3,c3);
        m.box(L/2-3.1,L/2+3.1,-1.5,9.0,-1.7,-1.25,STONE,c1,'b')
    # hide və bərk silindrlər
    m.hide=[i for i in(22795,22796,22797,22798,22799,23706,23704) if D.bh[i]>0 and i!=22798]
    q=np.array([L2(-317,-14),L2(-334,-37),L2(-357,3.5),L2(-372,-11),L2(-313,25)])
    m.solids=[[*q[0],12,yl-5,yt+4],[*q[1],6.5,gg-2,gg+11],[*q[2],6.5,gg-6,y0+14],[*q[3],6,gg-8,gg+9],[*q[4],2.6,gg-14,gg+4],[*L2(-352.8,-2.2),1.7,gg-6,gg+20]];return m
def siniq():
    """Sınıq qala: Məhəmməd məscidi (1078)"""
    m=Mesh('siniq');c=hexc('bca37c');P=cw(D.R[23538][0]);gy=D.h(P[:,0],P[:,1]);y0=float(gy.max());yb=float(gy.min())-1.5;H=6.
    for i in range(len(P)):m.facade(P[i],P[(i+1)%len(P)],y0,[(H,dict(bw=4.2,kind='tudor',w=.8,h=1.7,sill=2.4,depth=.35,arch=.12))],OLD,c,yb=yb)
    m.sweep(P,corn(y0+H-.3,.6,.25),True,OLD,c);m.poly(P,(),'xz',y0+H+.3,PAVE,'a89a80');q=P[np.argmin(P[:,1]-P[:,0]*.3)];cc=P.mean(0);q=q+(cc-q)*.14
    minaret(m,q[0],q[1],yb,23+y0-yb,1.75,hexc('b59b73'),mat=OLD,rings=((.30,.2),(.72,.25),(.80,1.1),(.92,.25)),top=.17,cap='dome',n=24)
    m.dome(3.,y0+H,2.4,OLD,c,24,8,cc[0],cc[1],'point');m.hide=[23538];m.solids=[[q[0],q[1],2.2,yb,y0+23],[cc[0],cc[1],8,yb,y0+H]];return m
def cume():
    """Cümə məscidi (1899) + XV əsr minarəsi"""
    m=Mesh('cume');c=hexc('cbb48b');c2=hexc('d4c09a');P=cw(D.R[23531][0]);R=shapely.Polygon(P).minimum_rotated_rectangle;P=cw(ringxz(R));gy=D.h(P[:,0],P[:,1]);y0=float(gy.max());yb=float(gy.min())-1.5;H=9.2;cc=P.mean(0)
    # ən cənub-qərb üz (küçə) portallı
    for i in range(4):
        a,b=P[i],P[(i+1)%4];L=np.hypot(*(b-a))
        m.facade(a,b,y0,[(1.1,None),(H-1.1,dict(bw=4.4,kind='tudor',w=1.7,h=4.3,sill=1.6,depth=.45,arch=.28,archp=.12,mull=1,trans=(.35,.68)))],STONE,c,yb=yb)
        ctx,L=m.face(a,b,y0)
        with ctx:
            n=int(round(L/4.4))
            for k in range(n+1):X=min(max(k*L/n,.3),L-.3);m.box(X-.28,X+.28,-1.,H,0,.2,STONE,c2,'nb')
    m.sweep(P,band(y0+.9,.25,.12),True,STONE,c2);m.sweep(P,corn(y0+H-.6,1.0,.55),True,STONE,c2);m.sweep(P,[(0,y0+H+.38),(0,y0+H+1.3),(.08,y0+H+1.3),(.08,y0+H+1.45),(-.3,y0+H+1.45),(-.3,y0+H+.3)],True,STONE,c);m.poly(P,(),'xz',y0+H+.35,PAVE,'a89a80')
    i=max(range(4),key=lambda k:((P[k]+P[(k+1)%4])/2-cc)@np.array([.55,-.83]));a,b=P[i],P[(i+1)%4];ctx,L=m.face(a,b,y0-.2)
    with ctx:
        with m.at(L/2,0,.9):portal(m,6.4,H+3.0,3.6,8.2,.85,c2)
    x,z=cc;o=octa(x,z,5.0,12);y=y0+H+.35
    for k in range(12):m.facade(o[k],o[(k+1)%12],y,[(2.3,dict(n=1,kind='tudor',w=.8,h=1.4,sill=.45,depth=.25,arch=.1))],STONE,c2)
    m.sweep(o,corn(y+2.1,.45,.25),True,STONE,c2);m.dome(4.9,y+2.5,5.2,STONE,c2,36,12,x,z,'point');m.lathe([(.08,y+7.6),(.22,y+8.1),(.05,y+8.5),(0,y+9.4)],8,GOLD,None,x,z)
    q=P[np.argmin(P[:,1]+P[:,0]*.2)];q=q+(cc-q)*.10;minaret(m,q[0],q[1],yb,27.5+y0-yb,1.35,c2,rings=((.34,.2),(.62,.2),(.84,1.0),(.93,.2)),top=.18)
    m.hide=[23531];m.solids=[[x,z,9.5,yb,y0+H+1],[x,z,5,y0+H,y+7],[q[0],q[1],1.8,yb,y0+27]];return m
