# Heydər Əliyev Mərkəzi (Zaha Hadid): axıcı ağ qabıq
from lib import *
from scipy.interpolate import RBFInterpolator,PchipInterpolator
from scipy.spatial import Delaunay
WH=hexc('f1f0ec')
def build():
    m=Mesh('ham');P=cw(D.G(D.LM['ham']));sp=shapely.Polygon(P).buffer(0);L=np.array(sp.exterior.coords);Lc=shapely.LineString(L)
    # kənar hündürlükləri (yerli koordinat -> h)
    K=[((2467,-3293),0),((2482,-3311),9),((2498,-3329),20),((2516,-3349),27),((2534,-3369),24),((2553,-3390),13),((2571,-3411),3),((2585,-3426),0),((2600,-3411),7),((2620,-3393),14),((2640,-3374),12),((2657,-3358),4),((2668,-3340),0),((2678,-3318),0),((2681,-3305),0),((2673,-3294),2),((2650,-3284),15),((2628,-3274),24),((2606,-3265.5),20),((2585,-3257),8),((2570,-3250.5),1.),((2561,-3247.5),0),((2566,-3258),3),((2580,-3268),13),((2586,-3278),25),((2583,-3290),31),((2573,-3300),27),((2561.5,-3309),17),((2555,-3294),12),((2548,-3276),6),((2541,-3260),1),((2530,-3247.5),0),((2521,-3245.5),0),((2512,-3251),0),((2504,-3265),0),((2494,-3274),3),((2480,-3282),3)]
    s=[Lc.project(shapely.Point(D.G(np.array(k)))) for k,_ in K];o=np.argsort(s);s=np.array(s)[o];e=np.array([h for _,h in K],float)[o];LL=Lc.length;E=PchipInterpolator(np.r_[s-LL,s,s+LL],np.r_[e,e,e])
    n=int(LL/2);S=np.arange(n)*LL/n;B=shapely.get_coordinates(Lc.interpolate(S));eb=np.maximum(E(S),0)
    d=np.roll(B,-1,0)-np.roll(B,1,0);d=nrm(d);out=np.stack([-d[:,1],d[:,0]],1);
    if not sp.buffer(.01).contains(shapely.Point(B[10]-out[10]*.5)):out=-out
    G=lambda q:D.h(q[:,0],q[:,1])
    # daxili zirvələr
    pk=[(2592,-3303,51),(2600,-3318,49),(2585,-3318,43),(2612,-3300,45),(2622,-3318,38),(2516,-3318,33),(2530,-3338,37),(2505,-3298,22),(2545,-3352,34),(2524,-3280,17),(2527,-3263,8),(2548,-3322,27),(2560,-3345,30),(2575,-3385,19),(2628,-3352,27),(2645,-3335,20),(2610,-3375,22),(2660,-3318,8),(2590,-3262,15),(2600,-3285,40),(2572,-3253,3.5),(2640,-3300,24),(2580,-3405,9)]
    pk=np.array([[*D.G(np.array([x,z])),h] for x,z,h in pk]);step=3;lowm=eb<1.2;ap=B[lowm]+out[lowm]*11;ap2=B[lowm]+out[lowm]*22
    ap=np.vstack([ap,ap2]);ap=ap[[not sp.buffer(3).contains(shapely.Point(q)) for q in ap]]
    X=np.vstack([B[::step],pk[:,:2],ap[::3]]);Y=np.r_[eb[::step],pk[:,2],np.zeros(len(ap[::3]))];F=RBFInterpolator(X,Y,kernel='thin_plate_spline',smoothing=.6)
    # sahə: iz + yerə toxunan yerlərdə 9 m ətək
    from scipy.ndimage import gaussian_filter1d as gf
    ou=gf(np.clip(2.5-eb,0,2.5)/2.5*9,5,mode='wrap')*np.clip((3.5-eb)/2,0,1);no=nrm(gf(out,2.5,axis=0,mode='wrap'));ring=B+no*ou[:,None];dom=shapely.Polygon(ring).buffer(0)
    if dom.geom_type!='Polygon':dom=max(dom.geoms,key=lambda g:g.area)
    q=resample(np.array(dom.exterior.coords)[:-1],2.);b=dom.bounds;st=2.1;gx,gz=np.meshgrid(np.arange(b[0],b[2],st),np.arange(b[1],b[3],st));g=np.c_[gx.ravel()+(np.arange(gx.size)//gx.shape[1]%2)*st/2,gz.ravel()];inn=shapely.contains_xy(dom.buffer(-1.1),g[:,0],g[:,1]);pts=np.vstack([q,g[inn]]);T=Delaunay(pts).simplices;ce=pts[T].mean(1);T=T[shapely.contains_xy(dom,ce[:,0],ce[:,1])]
    def hh(p):
        h=F(p);inside=shapely.contains_xy(sp,p[:,0],p[:,1]);d0=shapely.distance(shapely.points(p),sp);h=np.where(inside,np.maximum(h,.4),np.maximum(h,0)*np.clip(1-d0/9,0,1)**2);return h
    def Yf(p):return G(p)+hh(p)+.25-.6*np.clip((shapely.distance(shapely.points(p),sp)-7.5)/1.5,0,1)
    # kənar təpələrin hündürlüyü dəqiq E ilə
    y=Yf(pts);e_=.6;nx=(Yf(pts+[e_,0])-Yf(pts-[e_,0]))/(2*e_);nz=(Yf(pts+[0,e_])-Yf(pts-[0,e_]))/(2*e_);N=nrm(np.stack([-nx,np.ones(len(pts)),-nz],1))
    a,b_,c=pts[T[:,0]],pts[T[:,1]],pts[T[:,2]];fl=((b_-a)[:,0]*(c-a)[:,1]-(b_-a)[:,1]*(c-a)[:,0])>0;T[fl]=T[fl][:,::-1]
    o0=pts.min(0);sl=np.c_[pts[:,0],y,pts[:,1]];ln=(np.clip(hh(pts)/51,0,1)**3)*np.clip(shapely.distance(shapely.points(pts),Lc)/9,0,1);sl[:,0]-=ln*5.2;sl[:,2]+=ln*7.5;
    from scipy.sparse import coo_matrix
    ed=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);W_=coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(len(sl),)*2).tocsr();dg=np.maximum(np.asarray(W_.sum(1)).ravel(),1);k_=np.clip(shapely.distance(shapely.points(pts),shapely.LineString(np.array(dom.exterior.coords)))/6-.2,0,1)[:,None]*.6
    for _ in range(34):sl=sl+k_*(W_@sl/dg[:,None]-sl)
    cr=np.cross(sl[T[:,1]]-sl[T[:,0]],sl[T[:,2]]-sl[T[:,0]]);N=np.zeros_like(sl);[np.add.at(N,T[:,k],cr) for k in range(3)];N=nrm(N);m.add(sl,T,WHITE,WH,N=N,u=pts[:,0]-o0[0],v=pts[:,1]-o0[1])
    nq=len(q);k0=np.arange(nq);k1=(k0+1)%nq;gq=G(sl[:nq][:,[0,2]]);lw=sl[:nq,1]-gq<.7   # ətəyin altı: yerin 1.8 m altına enən kənar
    cc_=np.array(dom.centroid.coords[0]);ccw=np.sum(pts[k0,0]*pts[k1,1]-pts[k1,0]*pts[k0,1])>0
    for i,j in zip(k0,k1):
        if lw[i] and lw[j]:
            a_,b__=(j,i) if ccw else (i,j);p0,p1=sl[a_],sl[b__];Q=[A(p1[0],gq[b__]-1.8,p1[2]),A(p0[0],gq[a_]-1.8,p0[2]),p0,p1];nn_=np.cross(Q[1]-Q[0],Q[2]-Q[0]);mm_=(Q[0]+Q[2])/2;ot=dom.contains(shapely.Point(mm_[0]+.3*np.sign(nn_[0])*abs(nn_[0])/np.hypot(nn_[0],nn_[2]),mm_[2]+.3*nn_[2]/np.hypot(nn_[0],nn_[2])));m.quad(*(Q[::-1] if ot else Q),WHITE,WH)
    # panel dərzləri: nazik tünd xətlər (3.0 x 9 m, yüngül) yalnız rəng xəritəsində deyil, şeyderdə. Burada əsas qatlar boyunca iki drenaj xətti
    # qalxan kənarlar: qabıq qalınlığı + soffit + şüşə
    n=len(B);by=Yf(B);gy=G(B);hi=eb>1.6;nxt=np.roll(np.arange(n),-1)
    def off(k):return B-out*k
    lay=[(0,by),(.05,by-.55),(-.25,by-1.0),(.35,by-1.5),(2.6,by-1.25)]
    J=np.linalg.norm(np.roll(B,-1,0)-B,axis=1);U=np.r_[0,np.cumsum(J)[:-1]]
    runs=[];i0=int(np.argmin(eb));idx=[(i0+i)%n for i in range(n)];cur=[]
    for i in idx+[idx[0]]:
        if hi[i]:cur.append(i)
        else:
            if len(cur)>3:runs.append(cur)
            cur=[]
    # B istiqaməti: soldan-sağa? out=(-dz,dx) olmalıdır
    dd=B[1]-B[0];lr=np.dot(np.array([-dd[1],dd[0]]),out[0])>0
    for r in runs:
        r=np.array(r)
        r=np.r_[(r[0]-1)%n,r,(r[-1]+1)%n]
        if not lr:r=r[::-1]
        u=np.arange(len(r))*2.;tk=np.clip((eb[r])/4,0,1)
        def row(k,yy):p=B[r]-out[r]*(k*tk)[:,None];return np.c_[p[:,0],yy,p[:,1]]
        rows=[row(0,by[r]),row(-.06,by[r]-.5*tk),row(.1,by[r]-1.0*tk),row(.7,by[r]-1.35*tk),row(3.,by[r]-1.15*tk)]
        for a,b__ in zip(rows[1:],rows[:-1]):m.grid(np.stack([a,b__],1),WHITE,WH*.97,u=np.stack([u,u],1))
        bot=row(2.4,gy[r]-1.5);top=row(2.4,by[r]-1.1*tk);nz_=5;g=np.stack([bot+(top-bot)*k/nz_ for k in range(nz_+1)],1);m.grid(g,GLASS,hexc('4f6573'),u=np.repeat(u[:,None],nz_+1,1))
        for i in range(0,len(r)):   # şaquli qabırğalar
            hgt=top[i,1]-gy[r[i]]
            if hgt<1.2:continue
            p=B[r[i]]-out[r[i]]*2.35*tk[i];w=np.array([out[r[i]][1],-out[r[i]][0]])
            with m.at(p[0],0,p[1],math.atan2(out[r[i]][0],out[r[i]][1])):m.box(-.07,.07,gy[r[i]]-1.,top[i,1]+.1,-.05,.55,DARK,'c4c8c9','bnt')
        for f in np.arange(4.6,40,4.6):   # döşəmə xətləri
            k=[i for i in range(len(r)) if top[i,1]-gy[r[i]]>f+.5]
            for i,j in zip(k[:-1],k[1:]):
                if j!=i+1:continue
                p0=B[r[i]]-out[r[i]]*2.3*tk[i];p1=B[r[j]]-out[r[j]]*2.3*tk[j];ctx,LQ=m.face(p0,p1)
                gm=min(gy[r].mean(),gy[r[i]]+3)
                with ctx:m.box(0,LQ,gm+f-.18,gm+f+.18,0,.16,WHITE,'d8d8d4','nlr')
    # meydan: ağ pilləli terraslar (cənub girişi)
    c=np.array(sp.centroid.coords[0]);y=float(D.h(*D.G(np.array([2573,-3290]))));ent=[D.G(np.array(q)) for q in[(2549,-3277),(2562,-3308),(2583,-3289),(2585,-3278),(2562,-3256)]]
    m.solids=[]
    for x,z,h in pk:
        if h>14:g0=float(D.h(x,z));m.solids.append([x,z,15. if h<30 else 17.,g0-3,g0+h*.93])
    m.hide=D.inside(sp,.4);m.info['front']=.5;return m
