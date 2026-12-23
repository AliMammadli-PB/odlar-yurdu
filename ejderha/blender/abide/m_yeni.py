# Kristal zal, Xalça muzeyi, Dəniz Mall, teleqüllə, Kiçik Venesiya, funikulyor, Şəhidlər xiyabanı
from lib import *
from m_icheri import octa
L2=lambda x,z:np.array([x-1396.,z-196.])
osm=lambda i:cw(D.R[i][0])
def tri(m,a,b,c,mm,cl):m.add([a,b,c],[(0,1,2)],mm,cl)
def panel(m,q,fr,dp,cl,cf,mm=WHITE):
    """üçbucaq panel: alüminium çərçivə + içəri çökük membran"""
    q=np.array(q,float);n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n);ln=[np.linalg.norm(q[(i+1)%3]-q[(i+2)%3]) for i in range(3)];ic=sum(ln[i]*q[i] for i in range(3))/sum(ln);ar=np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))/2;ri=2*ar/sum(ln);k=max(.3,1-fr/ri);r=ic+(q-ic)*k
    for i in range(3):
        j=(i+1)%3;m.quad(q[i],q[j],r[j],r[i],WHITE,cf);m.quad(r[i],r[j],r[j]-n*dp,r[i]-n*dp,WHITE,cf*.8)
    tri(m,*(r-n*dp),mm,cl)
def kristal():
    """Bakı Kristal Zalı: üçbucaq/romb membran panellərdən kristal fasad, 25 m"""
    m=Mesh('kristal');P=cw(D.G(D.LM['kristal']));c=np.array(shapely.Polygon(P).centroid.coords[0]);y0=1.6;H=25.;nb=40;fr=hexc('d5d9dc')
    q=resample(smoothp(P,1),1.);S=len(q);p=lambda f,s,y:np.array([*(c+(q[int(round((f%nb)/nb*S))%S]-c)*s),y0+y]).take([0,2,1])
    rg=np.random.default_rng(3);jt=rg.uniform(-1,1,(nb,4));cols=[hexc('c3c9cd'),hexc('8e979d'),hexc('4d5459'),hexc('b2b9be'),hexc('757e84')]
    A0=[p(i,.985,3.6) for i in range(nb)];B=[p(i+.5,1.075+.022*jt[i,0],10.5+2.2*jt[i,1]) for i in range(nb)];C_=[p(i,1.03+.02*jt[i,2],17.5+1.8*jt[i,3]) for i in range(nb)];T_=[p(i+.5,1.085+.02*jt[i,1],24.2+1.4*jt[i,0]) for i in range(nb)]
    ci=0
    for i in range(nb):
        j=(i+1)%nb;Q=[(A0[i],A0[j],B[i]),(A0[i],B[i],C_[i]),(B[i-1],A0[i],C_[i]),(C_[i],B[i],C_[j]),(C_[i],C_[j],T_[i]),(T_[i-1],C_[i],T_[i])]
        for k,t in enumerate(Q):
            if k==1:continue
            if k==2:t=(B[i-1],A0[i],C_[i]);panel(m,t,.38,.25,cols[(i*3+k)%5],fr);t=(A0[i],B[i],C_[i])
            panel(m,t,.38,.25 if k<4 else .04,cols[(i*7+k*2+int(jt[i,1]>0))%5],fr)
        for v in(B[i],C_[i],T_[i]):d=nrm(v[[0,2]]-c);m.lathe([(.28,v[1]-.28),(.4,v[1]),(0,v[1]+.3)],6,LAMP,None,v[0]+d[0]*.1,v[2]+d[1]*.1)
    # şüşə foye
    f=cw(np.array([c+(q[int(i*S/(nb*2))]-c)*.955 for i in range(nb*2)]));m.sweep(f,[(0,y0-3),(0,y0+.2)],True,CONC,'b4b1aa',smooth=30);m.curtain(f,y0+.2,y0+4.6,4.4,band=.4,rec=.1,fin=5,find=.12,cg='4a5a63',cb=fr,smooth=30)
    for i in range(nb):v=A0[i];m.lathe([(.34,y0-1),(.26,v[1]+.1)],8,DARK,'8b9195',v[0],v[2])
    # parapetin arxası və dam
    r1=[p(i+.5,1.0,21.5) for i in range(nb)]
    for i in range(nb):m.quad(r1[(i+1)%nb],r1[i],T_[i],T_[(i+1)%nb],WHITE,fr*.75)
    R=cw(np.array([v[[0,2]] for v in r1]));m.poly(R,(),'xz',y0+21.5,CONC,'8f9496')
    g=lambda s:cw(np.array([c+(q[int(i*S/80)]-c)*s for i in range(80)]))
    m.sweep(g(.86),[(0,y0+21.5),(0,y0+24.2),(-1.2,y0+24.5)],True,WHITE,'b9bec0',smooth=30);m.sweep(g(.86),[(-1.2,y0+24.5),(-20,y0+26.4)],True,WHITE,'cfd3d4',smooth=30);G=shapely.Polygon(g(.86)).buffer(-19.9);m.poly(cw(ringxz(G.simplify(.3))),(),'xz',y0+26.38,WHITE,'cfd3d4')
    ax=nrm(A(1,.02));o=np.array([-ax[1],ax[0]]);big=shapely.Polygon(g(.80))
    for s in np.linspace(-64,64,9):   # dam fermaları
        l=shapely.LineString([c+ax*s-o*90,c+ax*s+o*90]).intersection(big);a,b=np.array(l.coords)[[0,-1]];n_=int(np.hypot(*(b-a))/6);ctx,L=m.face(a,b,y0+25.2)
        with ctx:
            m.box(0,L,3.3,3.7,-.25,.25,DARK,'c8cccd','');m.box(0,L,.6,.9,-.25,.25,DARK,'c8cccd','')
            for k in range(n_):
                X=k*L/n_;Y=(k+1)*L/n_
                for u,v,s_ in(((X,.8),((X+Y)/2,3.4),1),((Y,.8),((X+Y)/2,3.4),1)):
                    for e,fl in((-.14,0),(.14,1)):Q=[(u[0]+e,u[1],-.1),(u[0]+e,u[1],.1),(v[0]+e,v[1],.1),(v[0]+e,v[1],-.1)];m.quad(*(Q if not fl else Q[::-1]),DARK,'c8cccd')
                    for zz,fl in((.1,0),(-.1,1)):w=.14;Z=[(u[0]-w,u[1],zz),(u[0]+w,u[1],zz),(v[0]+w,v[1],zz),(v[0]-w,v[1],zz)];sg=(Z[1][0]-Z[0][0])*(Z[2][1]-Z[0][1])>0;m.quad(*(Z if sg!=bool(fl) else Z[::-1]),DARK,'c8cccd')
    for a in range(12):
        t=2*pi*a/12;v=c+ax*cos(t)*46+o*sin(t)*30;m.cbox(v[0],v[1],5,3.4,y0+25.4,y0+28.3,WHITE,'aeb4b6') if False else None
    m.solids=[[*(c+ax*x+o*z),40,y0-3,y0+27] for x,z in((-48,-26),(-48,26),(0,-28),(0,28),(48,-26),(48,26))];m.info['aod']=22.;return m
PAL=[hexc(x) for x in('cda055','dcbd80','7d5233','8a4030','e8d9b2','46525f')]
def carpet(U,V,LU,LV):
    """xalça naxışı: haşiyələr, medalyonlar (göl), xırda butalar -> palitra indeksi"""
    e=np.minimum(np.minimum(U,LU-U),np.minimum(V,LV-V));I=np.zeros(U.shape,int);cu=24.;u=(U-LU/2+cu/2)%cu-cu/2;cv=22.;v=(V-LV/2+cv/2)%cv-cv/2
    d=np.abs(u)/10.5+np.abs(v)/9.5;I[d<1]=2;I[d<.88]=1;I[d<.66]=3;I[d<.46]=4;I[d<.30]=5;I[d<.14]=0
    s=np.maximum(np.abs(np.abs(u)-10.6),np.abs(np.abs(v)-9.6));I[(s<1.7)]=2;I[(np.abs(np.abs(u)-10.6)+np.abs(np.abs(v)-9.6))<1.2]=4
    h=(np.abs(((U+V)%6)-3)<.55)&(d>1.08)&(s>2);I[h]=1
    z=((U+V*0)//2).astype(int)%2;b=(e<7);I[b]=2;I[b&(e>1.)&(e<6)]=1;w=np.where(np.abs((U-LU/2))/LU>np.abs(V-LV/2)/LV,V,U)%6-3;k=np.abs(w)+np.abs(e-3.5);I[b&(k<2.6)]=3;I[b&(k<1.4)]=4;I[e<1]=4;return I
def xalca():
    """Azərbaycan Xalça Muzeyi: bürmələnmiş xalça formasında bina"""
    m=Mesh('xalca');P=D.G(D.LM['xalca']);a,b=P[2],P[3];ax=nrm(b-a);L=float(np.hypot(*(b-a)));Pc=cw(P);poly=shapely.Polygon(P);yb,yt=base_y(P);y0=yt+.2;st=hexc('cfc3a8');R=10.4;yc=y0+5.6+R;gl=hexc('4c5b61');o=np.array([-ax[1],ax[0]])
    m.sweep(Pc,[(0,yb),(0,y0)],True,STONE,'b8ad95')
    f=shapely.Polygon(P).buffer(-1.6,join_style='mitre');F=cw(ringxz(f));m.curtain(F,y0,y0+5.4,5.4,band=.35,rec=.1,fin=3.6,finw=.2,find=.15,cg=gl,cb=st,mb=STONE);m.poly(Pc,(),'xz',y0+.01,PAVE,'c4baa4')
    m.sweep(Pc,[(-1.7,y0+5.3),(0,y0+5.3),(0,y0+5.95)],True,STONE,st);m.poly(Pc,(),'xz',y0+5.95,PAVE,'c4baa4')
    q=np.vstack([Pc,Pc[:1]])
    for u,v in zip(q[:-1],q[1:]):   # sütunlar
        Ln=np.hypot(*(v-u));d=nrm(v-u);i_=np.array([d[1],-d[0]])
        for t in np.arange(3.6,Ln-2,7.2):p=u+d*t+i_*.7;m.lathe([(.42,y0),(.36,y0+5.4)],10,STONE,st,*p)
    ctx,_=m.face(a,b,0)
    with ctx:
        # spiral: phi=0 altda, cənubdan yuxarı
        nx=int(L);X=np.linspace(-1.2,L+1.2,nx+1);pit=1.7;ph=np.linspace(0,2*pi,61);r=R-pit*ph/(2*pi)*.92;Z=-R+r*np.sin(ph);Y=yc-r*np.cos(ph)
        tail=np.arange(28,0,-1.);zz=np.r_[-R-tail*1.36,Z];yy=np.r_[np.full(len(tail),yc-R)+.0,Y];S=np.r_[0,np.cumsum(np.hypot(np.diff(zz),np.diff(yy)))];LV=S[-1]
        # bina konturu içində qalan xanalar
        i,j=np.meshgrid(np.arange(nx),np.arange(len(zz)-1),indexing='ij');Xm=(X[i]+X[i+1])/2;Zm=(zz[j]+zz[j+1])/2;w=a+Xm[...,None]*ax+Zm[...,None]*(np.array([-ax[1],ax[0]]))
        ok=(j>=len(tail)-2)|shapely.contains_xy(poly.buffer(.9),w[...,0],w[...,1]);I=carpet(Xm+1.2,(S[j]+S[j+1])/2,L+2.4,LV);col=np.array(PAL)[I]
        dz=np.gradient(zz);dy=np.gradient(yy);nrmv=nrm(np.stack([dy,-dz],1));nrmv=np.where((np.arange(len(zz))<len(tail))[:,None],[[0,1.]],nrmv*A(1,1))
        # tail üst səthi yuxarı baxır, bürmə xaricə
        for J in range(len(zz)-1):
            t_=J<len(tail)-0;ii=np.nonzero(ok[:,J])[0];T=[];V_=[];N=[];C=[];k=0
            yo=.55 if t_ else 0
            for i0 in ii:
                p0,p1=(X[i0],yy[J]+yo,zz[J]),(X[i0+1],yy[J]+yo,zz[J]);p2,p3=(X[i0+1],yy[J+1]+yo,zz[J+1]),(X[i0],yy[J+1]+yo,zz[J+1])
                V_+=[p0,p1,p2,p3];T+=[(k,k+2,k+1),(k,k+3,k+2)] if t_ else [(k,k+1,k+2),(k,k+2,k+3)];C+=[col[i0,J]]*4
                if t_:N+=[(0,1,0)]*4
                else:n0=(0,-cos(ph[J-len(tail)]),sin(ph[J-len(tail)]));n1=(0,-cos(ph[J+1-len(tail)]),sin(ph[J+1-len(tail)]));N+=[n0,n0,n1,n1]
                k+=4
            m.add(V_,T,GLAZE,np.array(C),np.array(N,float))
        # quyruğun kənarı və altı
        cel=shapely.union_all([shapely.box(X[i0],zz[J],X[i0+1],zz[J+1]) for J in range(len(tail)) for i0 in range(nx) if ok[i0,J]]);
        for g in getattr(cel,'geoms',[cel]):
            e=cw(ringxz(g.simplify(.05)));m.sweep(e,[(0,yc-R-.35),(0,yc-R+.55)],True,GLAZE,PAL[2]);m.poly(e,(),'xz',yc-R-.35,STONE,st,flip=True)
        # uclar: spiral qat görünür
        ps=np.linspace(0,2*pi*3.4,150);rs=R-pit*ps/(2*pi)*.92;
        for sg,X0 in((-1,-1.2),(1,L+1.2)):
            pt=lambda r_,p_,x:(x,yc-r_*np.cos(p_),-R+r_*np.sin(p_));xi=X0-sg*2.2
            for k in range(len(ps)-1):
                r0,r1=rs[k],rs[k+1];a0,a1=ps[k],ps[k+1];th=.62;Q=[pt(r0,a0,X0),pt(r1,a1,X0),pt(r1-th,a1,X0),pt(r0-th,a0,X0)];m.quad(*(Q if sg<0 else Q[::-1]),STONE,hexc('dccfae'))
                Q=[pt(r0-th,a0,X0),pt(r1-th,a1,X0),pt(r1-th,a1,xi),pt(r0-th,a0,xi)];m.quad(*(Q if sg<0 else Q[::-1]),GLAZE,PAL[0]*.8)
                if a0>2*pi:Q=[pt(r1,a1,X0),pt(r0,a0,X0),pt(r0,a0,xi),pt(r1,a1,xi)];m.quad(*(Q if sg<0 else Q[::-1]),GLAZE,PAL[1]*.8)
            dk=[pt(R-.3,t,xi)[1:] for t in np.linspace(0,2*pi,41)[:-1]];ct=(xi,yc,-R)
            for k in range(40):A_,B_=dk[k],dk[(k+1)%40];t3=[ct,(xi,*A_),(xi,*B_)];tri(m,*(t3 if sg<0 else t3[::-1]),GLASS,gl*.8)
        # ön üzdə pilləkən
        for k in range(8):m.box(L*.36-k*.3,L*.64+k*.3,yb,y0-.05-.18*k,.3*k+.02,.3*k+.34,PAVE,'c9bfa9','bn')
    R_=lambda x,z:a+ax*x+o*z
    m.solids=[[*R_(x,-R),R+.6,yb,yc+R] for x in np.linspace(8,L-8,8)]+[[*np.mean([P[0],P[1],P[7]],0),15,yb,yc-R+.6],[*np.mean([P[4],P[5],P[6]],0),11,yb,yc-R+.6]];m.hide=[];m.info['front']=math.atan2(o[0],o[1]);return m
def denizmall():
    """Dəniz Mall: səkkiz qabıq-qanad və mərkəzdə şüşə alov"""
    m=Mesh('denizmall');P=cw(D.G(D.LM['denizmall']));c=np.array([(P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,1].max())/2]);r=np.hypot(*(P-c).T);an=np.arctan2(P[:,0]-c[0],P[:,1]-c[1]);y0=1.6;wh=hexc('e9eaea');gl=hexc('54707f')
    n=len(P);V=[i for i in range(n) if r[i]<r[i-1] and r[i]<r[(i+1)%n] and r[i]<72];V=sorted(V,key=lambda i:an[i]);K=len(V);assert K==8,(K,r.round())
    va=[P[i] for i in V];r0=13.5;t=np.linspace(0,1,15);s=np.linspace(-1,1,21)
    for k in range(8):
        A_,B_=va[k],va[(k+1)%8]   # bucaq artan sıra (cənubdan şərqə): soldan sağa
        i0,i1=V[k],V[(k+1)%8];cand=[i for i in range(n) if ((an[i]-an[i0])%(2*pi))<((an[i1]-an[i0])%(2*pi)) and i!=i0];tp=P[max(cand,key=lambda i:r[i])]
        da,db,dt=nrm(A_-c),nrm(B_-c),nrm(tp-c);rT=np.hypot(*(tp-c));ra,rb=np.hypot(*(A_-c)),np.hypot(*(B_-c))
        def S(sv,tv,off=0.):
            q=abs(sv);d_,rv=(da,ra) if sv<0 else (db,rb);f=c+d_*(r0+(rv-r0)*tv);fy=1.+19.5*(1-tv**1.9);rd=c+dt*(r0+(rT-r0)*tv);ry=21.5+13.5*tv**1.35+2.5*sin(tv*pi);u=q**1.0;h=rd*(1-u)+f*u;y=fy+(ry-fy)*(1-q**2.3)**.92;return np.array([h[0],y0+y+off,h[1]])
        G=np.array([[S(sv,tv) for tv in t[::-1]] for sv in s]);cl=np.tile(wh,(G.shape[0]*G.shape[1],1)).reshape(*G.shape)
        m.grid(G,WHITE,wh);U=G.copy();U[:,:,1]-=1.0;m.grid(U,WHITE,wh*.92,flip=True)
        m.grid(np.stack([U[:,0],G[:,0]],1),WHITE,wh*1.02,smooth=False)   # ağız kənarı
        # panel tikişləri (qabırğalar)
        for sv in np.linspace(-.8,.8,9):
            E=[]
            for tv in t:p=S(sv,tv);d_=(S(min(sv+.02,1),tv)-S(max(sv-.02,-1),tv));d_/=np.linalg.norm(d_);E.append([p-d_*.12-A(0,.05,0),p+A(0,.16,0)-d_*.1,p+A(0,.16,0)+d_*.1,p+d_*.12-A(0,.05,0)])
            E=np.array(E);
            for a_,b_ in((0,1),(1,2),(2,3)):m.grid(np.stack([E[:,a_],E[:,b_]],0),WHITE,wh*.86,smooth=False,flip=True)
        # ağızda şüşə divar (maili), mərtəbə zolaqları
        Mx=16;ss=np.linspace(-.985,.985,Mx+1);top=np.array([S(v,.90) for v in ss]);top[:,1]-=.8;gm=c+dt*(rT*.70);bt=[]
        for v in ss:
            q=abs(v);e_=(c+da*ra*.97) if v<0 else (c+db*rb*.97);h=gm*(1-q)+e_*q;bt.append([h[0],y0-.2,h[1]])
        bt=np.array(bt);top[:,1]=np.maximum(top[:,1],y0+.4);N_=6;f=np.linspace(0,1,N_+1)
        W=lambda i,q:bt[i]+(top[i]-bt[i])*q
        g=np.array([[W(i,q) for q in f] for i in range(Mx+1)]);m.grid(g,GLASS,gl)
        ou=np.array([dt[0],0,dt[1]])*.28
        for i in range(1,Mx):
            tt=nrm((g[min(i+1,Mx),0]-g[i-1,0])[[0,2]]);T=np.array([tt[0],0,tt[1]])*.09
            for x,y in((g[i,0]-T+ou,g[i,0]+T+ou),):m.quad(x,y,g[i,-1]+T+ou,g[i,-1]-T+ou,DARK,'c5cbcd');m.quad(g[i,0]-T,x,g[i,-1]-T+ou,g[i,-1]-T,DARK,'c5cbcd');m.quad(y,g[i,0]+T,g[i,-1]+T,g[i,-1]+T+ou,DARK,'c5cbcd')
        for j in range(1,N_):
            for i in range(Mx):
                a0,a1=g[i,j]+ou,g[i+1,j]+ou;h=A(0,min(.5,.08*(top[i,1]-y0)),0);m.quad(a0,a1,a1+h,a0+h,WHITE,wh*.95);m.quad(a0+h,a1+h,a1+h-ou,a0+h-ou,WHITE,wh*.95)
        m.solids+=[[*(c+dt*rT*q),w,y0+z0,y0+z1] for q,w,z0,z1 in((.36,14,0,30),(.62,13,0,33),(.86,7,18,37))]
    # özül və mərkəzi alov
    m.sweep(P,[(0,y0-3),(0,y0+.15)],True,PAVE,'c2beb4');m.poly(P,(),'xz',y0+.15,PAVE,'c2beb4')
    nf=16;Y=np.linspace(0,1,15);prof=np.interp(Y,[0,.15,.35,.55,.75,.9,1],[13.8,14.6,13.2,10.2,6.2,2.9,.35]);Yh=y0+17+39*Y;lean=np.stack([3.2*np.sin(Y*2.6),2.0*Y**2],1);G=[]
    for i in range(nf+1):
        a=2*pi*i/nf;fz=1+(.10 if i%2 else -.03)*np.sin(np.clip(Y*1.2,0,1)*pi);tw=.55*Y;G.append(np.stack([c[0]+lean[:,0]+prof*fz*np.sin(a+tw),Yh+0*Y,c[1]+lean[:,1]+prof*fz*np.cos(a+tw)],1))
    G=np.array(G)
    for i in range(nf):m.grid(G[i:i+2],GLASS,gl*1.25*(1+.06*(i%2)),smooth=False)
    for i in range(0,nf,1):
        w=.16 if i%2 else .30;g=G[i];o_=np.stack([g[:,0]-c[0]-lean[:,0],0*Y,g[:,2]-c[1]-lean[:,1]],1);o_/=np.maximum(np.linalg.norm(o_,axis=1,keepdims=True),1e-6);tt=np.stack([o_[:,2],0*Y,-o_[:,0]],1)*w;E=[g-tt,g-tt+o_*.3,g+tt+o_*.3,g+tt]
        for a_,b_ in((0,1),(1,2),(2,3)):m.grid(np.stack([E[a_],E[b_]],0),WHITE,wh,smooth=False)
    for j in range(1,14):
        for i in range(nf):
            a0,a1=G[i,j],G[i+1,j];o_=nrm(((a0+a1)/2)[[0,2]]-c-lean[j]);O=np.array([o_[0],0,o_[1]])*.12;h=A(0,.28,0);m.quad(a0+O,a1+O,a1+O+h,a0+O+h,WHITE,wh)
    m.lathe([(.55,Yh[-1]-.3),(.5,Yh[-1]+.3),(0,Yh[-1]+2.2)],10,WHITE,wh,c[0]+lean[-1,0],c[1]+lean[-1,1],crease=60)
    m.sweep(octa(c[0],c[1],15.4,32),[(1.4,y0+20.2),(1.4,y0+21.6),(-1.,y0+21.9)],True,WHITE,wh,smooth=30);m.poly(octa(c[0],c[1],15.4,32),(),'xz',y0+21.4,WHITE,wh*.9)
    m.solids+=[[*c,14.5,y0,y0+34],[*c,9,y0+34,y0+50]];m.info['aod']=22.;return m
def tv():
    """Bakı Teleqülləsi: 310 m, dəmir-beton gövdə, fırlanan restoranlı gövdə, qırmızı-ağ antena"""
    m=Mesh('tv');x,z=L2(-1174.5,1615.);P=cw(D.G(D.LM['tv']));cc=octa(x,z,21.6,36);gy=D.h(*np.vstack([P,cc]).T);yb,yt=float(gy.min())-1.6,float(gy.max());g=float(D.h(x,z));y0=g;co=hexc('bdb8ac');cd=hexc('a7a297');wh=hexc('e8e6e0');rd=hexc('c2321f');gl=hexc('43555f')
    # terras və xidmət binası
    m.sweep(cc,[(0,yb),(0,y0+3.2)],True,STONE,'b9ad96',smooth=25);m.poly(cc,(),'xz',y0+3.2,PAVE,'aaa598');m.sweep(cc,[(.5,y0+3.0),(.5,y0+3.6),(-.4,y0+3.6),(-.4,y0+3.15)],True,STONE,'cbbfa6',smooth=25);m.rail(cc,y0+3.6,1.0)
    pt=float(D.h(*P.T).max());q=cw(ringxz(shapely.Polygon(P).difference(shapely.Point(x,z).buffer(21.4))));m.sweep(q,[(0,yb),(0,y0+.5)],True,STONE,'b9ad96');T_=max(y0+8.2,pt+3.5);m.curtain(q,y0+.5,T_,3.9,band=1.,rec=.25,fin=3.2,find=.1,cb='c9c2b2',cg=gl);m.poly(q,(),'xz',T_,CONC,'9d9b94');m.sweep(q,[(0,T_-.1),(.6,T_),(.6,T_+.7),(-.2,T_+.7),(-.2,T_)],True,CONC,'c9c2b2')
    # gövdə: konusvari ayaq + 8 qabırğa
    n=32;m.lathe([(13.2,y0+3.2),(12.2,y0+7),(10.6,y0+14),(9.2,y0+26),(8.2,y0+45),(7.2,y0+80),(6.3,y0+120),(5.6,y0+160),(5.3,y0+173)],n,CONC,co,x,z,crease=60)
    rr=lambda y:np.interp(y,[3.2,7,14,26,45,80,120,160,173],[13.2,12.2,10.6,9.2,8.2,7.2,6.3,5.6,5.3])
    for k in range(8):
        a=2*pi*k/8+pi/8;ys=np.array([3.2,7,14,26,45,80,120,160,171.]);ro=rr(ys);o=np.array([sin(a),0,cos(a)]);t=np.array([cos(a),0,-sin(a)]);w=np.interp(ys,[0,30,170],[1.0,.7,.45]);p=np.array([x,0,z])+np.outer(ro,o)+np.c_[0*ys,y0+ys,0*ys];d=np.interp(ys,[3,20,170],[2.2,.8,.45]);E=[p-t*w[:,None]-o*.5,p-t*w[:,None]+o*d[:,None],p+t*w[:,None]+o*d[:,None],p+t*w[:,None]-o*.5]
        for i,j in((0,1),(1,2),(2,3)):m.grid(np.stack([E[i],E[j]],0),CONC,cd,smooth=False)
    for k in range(4):   # pəncərə zolaqları
        a=pi/2*k
        for y in np.arange(16,168,6.):r=float(rr(y));ctx=m.at(x+sin(a)*r,y0+y,z+cos(a)*r,a);ctx.__enter__();m.box(-.45,.45,0,2.0,-.4,.06,WIN,gl,'b');m.box(-.62,.62,-.15,0,-.3,.16,CONC,wh,'');ctx.__exit__(None,None,None)
        with m.at(x+sin(a)*12.6,y0+3.2,z+cos(a)*12.6,a):m.box(-1.8,1.8,0,3.6,-1,1.4,CONC,wh,'bn');m.box(-1.4,1.4,0,3.,1.38,1.42,GLASS,gl,'bn')
    for y in(124.,134.,144.,154.,163.):   # texniki meydançalar, antenalar
        r=float(rr(y));R=r+2.8;m.lathe([(r-.1,y0+y-1.2),(R,y0+y),(R,y0+y+.35),(r-.1,y0+y+.35)],24,CONC,cd,x,z,crease=20);m.rail(octa(x,z,R-.15,24),y0+y+.35,1.1,m=DARK,c='c9c4ba')
        for k in range(6):
            a=2*pi*k/6+y;sx,sz=x+sin(a)*(R-.6),z+cos(a)*(R-.6);ro=1.0 if k%2 else .7
            with m.at(sx,y0+y+1.6,sz,a):m.poly(circ(0,0,ro,12),(),'xy',.35,WHITE,wh);m.ring(circ(0,0,ro,12),circ(0,0,ro,12),0,.35,WHITE,wh);m.poly(circ(0,0,ro,12),(),'xy',0,WHITE,wh,flip=True)
    # gövdə üstü "baş": tərs konus, 3 şüşəli mərtəbə
    b=y0+171;m.lathe([(5.3,b),(5.6,b+.5),(11.8,b+6.5),(13.6,b+7.2),(13.6,b+8.0)],48,WHITE,wh,x,z,crease=20)
    for i,(r,h) in enumerate(((13.3,3.4),(13.9,3.6),(12.2,3.2),(10.2,3.0))):
        o_=b+8.0+[0,4.4,9.0,13.2][i];m.lathe([(r-.35,o_),(r-.05,o_+h)],48,GLASS,gl,x,z);m.lathe([(r-.35,o_+h),(r+.7,o_+h),(r+.7,o_+h+1.),([13.5,11.8,9.8,6.][i],o_+h+1.0)],48,WHITE,wh,x,z,crease=20)
        if i==0:m.lathe([(r-.4,o_),(r+.3,o_)][::-1],48,WHITE,wh,x,z)
        for k in range(24):
            a=2*pi*k/24
            with m.at(x+sin(a)*(r-.2),o_,z+cos(a)*(r-.2),a):m.box(-.1,.1,0,h,-.2,.22,WHITE,wh,'bnt')
    t=b+25.4;m.rail(octa(x,z,10.3,32),t-.0,1.1,m=DARK,c='c9c4ba');m.lathe([(6.,t-.1),(5.4,t+.2),(5.0,t+3),(3.6,t+4.4),(3.3,y0+220)],24,CONC,co,x,z,crease=30)
    for y in(205.,212.):m.lathe([(3.4,y0+y-.6),(5.4,y0+y),(5.4,y0+y+.3),(3.3,y0+y+.3)],20,CONC,cd,x,z,crease=20);m.rail(octa(x,z,5.2,20),y0+y+.3,1.1,m=DARK,c='c9c4ba')
    # antena: növbəli qırmızı-ağ
    seg=[(220.,243.,1.9,3),(243.,268.,1.3,3),(268.,303.,.75,4)];k=0
    for a,e,r,nn in seg:
        m.lathe([(r*1.7,y0+a-.5),(r*1.7,y0+a+.4),(r,y0+a+.5)],16,WHITE,wh,x,z,crease=20);yy=np.linspace(a,e,nn+1)
        for u,v in zip(yy[:-1],yy[1:]):
            m.lathe([(r,y0+u),(r,y0+v)],14,WHITE,rd if k%2==0 else wh,x,z)
            for q_ in range(4):   # dipol panelləri
                an=pi/2*q_+.4
                for w in np.arange(u+1.2,v-1.4,2.6):
                    with m.at(x+sin(an)*r,y0+w,z+cos(an)*r,an):m.box(-.42*r-.12,.42*r+.12,0,1.9,.12,.32,WHITE,(rd if k%2==0 else wh)*.93,'')
            k+=1
    m.lathe([(.75,y0+303),(.3,y0+303.4),(.22,y0+309),(0,y0+310)],8,WHITE,rd,x,z,crease=20);m.lathe([(0,y0+302.9),(.5,y0+303.2),(.5,y0+303.6),(0,y0+304)],8,LAMP,hexc('ff5030'),x+.9,z)
    m.solids=[[x,z,12,yb,y0+25],[x,z,8.6,y0+25,y0+90],[x,z,7,y0+90,y0+170],[x,z,14,y0+172,y0+197],[x,z,4,y0+197,y0+243],[x,z,1.8,y0+243,y0+308]];m.info['aod']=18.;return m
def tree(m,x,z,y,h,r,c):
    m.lathe([(r*.10,y-.3),(r*.07,y+h*.45)],5,WOOD,'6b5640',x,z);k=np.random.default_rng(int(abs(x*31+z*17))%9999)
    for i in range(3):
        a=k.uniform(0,6.28);q=r*(.62-.1*i);cx,cz=x+cos(a)*r*.32*(i>0),z+sin(a)*r*.32*(i>0);cy=y+h*(.55+.13*i);t=np.linspace(-pi/2,pi/2,6);m.lathe(np.stack([q*np.cos(t)*(1+.12*np.sin(t*5+i)),cy+q*.9*np.sin(t)],1),7,LEAF,c*(1+.12*i),cx,cz,crease=80,ph=a)
def venesiya():
    """Kiçik Venesiya: daş sahilli kanallar, adalar, tağlı körpülər, qayıqlar"""
    m=Mesh('venesiya');W=[o[5] for o in D.osm() if o[0]=='water' and o[2]=='Kiçik Venesiya'][0];W=max(getattr(W,'geoms',[W]),key=lambda g:g.area).simplify(.4);P=cw(ringxz(W));gy=D.h(*P.T);gx=np.array(list(shapely.points(P)));y=float(max(gy.max(),max(float(D.h(*q)) for q in resample(P,6))))+.25;yb=float(gy.min())-1.6;st=hexc('cdbf9e');s2=hexc('dccfb0');lf=hexc('4c6b35')
    inn=W.buffer(-.9,join_style='mitre');I=cw(ringxz(inn));m.sweep(P,[(0,yb),(0,y+.55)],True,STONE,st);m.poly(P,[I],'xz',y+.55,STONE,s2);m.sweep(I[::-1],[(0,y+.05),(0,y+.55)],True,STONE,st);m.poly(I,(),'xz',y+.12,WATER,hexc('2f6f78'))
    # adalar: əsas ox boyunca, kanallar arasında
    mr=np.array(W.minimum_rotated_rectangle.exterior.coords);k=int(np.argmax([np.hypot(*(mr[i+1]-mr[i])) for i in range(2)]));ax=nrm(mr[k+1]-mr[k]);ax=ax if ax[1]>0 else -ax;o=np.array([-ax[1],ax[0]]);c0=np.array(W.centroid.coords[0]);S=[(P-c0)@ax,(P-c0)@o];s0,s1=S[0].min(),S[0].max();isl=[];rg=np.random.default_rng(8);core=W.buffer(-5.2)
    cut=[-46,-22,2,27,52]
    B=[s0]+cut+[s1]
    for a,b in zip(B[:-1],B[1:]):
        q=shapely.Polygon([c0+ax*u+o*v for u,v in((a+2.4,-60),(b-2.4,-60),(b-2.4,60),(a+2.4,60))]).intersection(core)
        for g in getattr(q,'geoms',[q]):
            if g.geom_type!='Polygon' or g.area<60:continue
            c=np.array(g.centroid.coords[0]);w=g.buffer(-3).buffer(3,quad_segs=4);w=max(getattr(w,'geoms',[w]),key=lambda e:e.area) if not w.is_empty else None
            if w is None or w.is_empty:continue
            wide=np.ptp((np.array(w.exterior.coords)-c0)@o)>24
            if wide:   # ortadan da kanal
                v0=float((c-c0)@o);l=shapely.LineString([c0+ax*(a-9)+o*(v0+3),c0+ax*((a+b)/2)+o*(v0-3),c0+ax*(b+9)+o*(v0+3)]).buffer(2.3);w=w.difference(l)
            isl+=[g_.simplify(.2) for g_ in getattr(w,'geoms',[w]) if g_.area>40]
    rest=[shapely.Polygon(D.R[i][0]) for i in(23553,23861)]
    for g in isl:
        r=cw(ringxz(g));m.sweep(r,[(0,y-.3),(0,y+.95)],True,STONE,st,smooth=30);m.sweep(r,[(0,y+.95),(.18,y+.95),(.18,y+1.15),(-.5,y+1.15)],True,STONE,s2,smooth=30);i_=g.buffer(-.45);
        for e in getattr(i_,'geoms',[i_]):
            if e.area>4:m.poly(cw(ringxz(e.simplify(.15))),(),'xz',y+1.12,PAVE,'c0b69e')
        lawn=g.buffer(-2.4);
        for e in getattr(lawn,'geoms',[lawn]):
            if e.is_empty or e.area<20:continue
            for rr in rest:e=e.difference(rr.buffer(1.8))
            for f in getattr(e,'geoms',[e]):
                if f.is_empty or f.area<15:continue
                q=cw(ringxz(f.simplify(.2)));m.sweep(q,[(0,y+1.1),(0,y+1.35),(-.3,y+1.4)],True,STONE,s2,smooth=30);m.poly(q,(),'xz',y+1.38,LEAF,lf);b_=f.buffer(-1.2);n=0;bb=f.bounds
                for _ in range(200):
                    if n>=f.area/26 or b_.is_empty:break
                    p=np.array([rg.uniform(bb[0],bb[2]),rg.uniform(bb[1],bb[3])])
                    if b_.contains(shapely.Point(p)):tree(m,p[0],p[1],y+1.4,rg.uniform(3.2,5.6),rg.uniform(1.3,2.1),lf*rg.uniform(.8,1.25));n+=1
        for v in resample(r,11):   # fanarlar
            u=v+(np.array(g.centroid.coords[0])-v)*.06;m.lathe([(.1,y+1.1),(.05,y+4.)],6,DARK,None,*u);m.lathe([(.05,y+4.),(.24,y+4.2),(.28,y+4.55),(0,y+4.8)],8,LAMP,None,*u)
    # restoran pavilyonları (mövcud iki bina)
    for i in(23553,23861):
        q=cw(ringxz(shapely.Polygon(D.R[i][0]).buffer(-.6,join_style='mitre')));n=len(q);t=y+1.1;m.extrude(cw(D.R[i][0]),y-.3,t,STONE,s2)
        for k in range(n):m.facade(q[k],q[(k+1)%n],t,[(4.3,dict(bw=3.2,kind='arch',w=2.1,h=3.5,sill=.05,depth=.35,arch=.22,archp=.1,mull=1,trans=(.62,)))],STONE,'d9c69e')
        m.sweep(q,corn(t+4.,.7,.55),True,STONE,s2);R_=shapely.Polygon(q);m.sweep(q,[(.7,t+4.7),(-3.2,t+6.7)],True,TILE,'a4553a');e=R_.buffer(-3.2,join_style='mitre')
        for f in getattr(e,'geoms',[e]):
            if f.area>1:m.poly(cw(ringxz(f)),(),'xz',t+6.68,TILE,'a4553a')
        m.hide.append(i);m.solids.append([*np.array(R_.centroid.coords[0]),min(11,math.sqrt(R_.area/pi)),yb,t+6.7])
    # tağlı körpülər: qonşu adalar və sahil arasında
    def bridge(a,b,w=2.6):
        L=np.hypot(*(b-a));n=12;t=np.linspace(0,1,n+1);h=lambda q:y+1.15+min(1.7,L*.2)*np.sin(q*pi);ctx,_=m.face(a,b,0)
        with ctx:
            X=t*L;up=h(t);lo=np.maximum(y-.2,up-.35-1.0*(np.abs(2*t-1)**3))
            for s_ in(1,-1):
                z_=s_*w/2;g=np.stack([np.c_[X,lo,0*X+z_],np.c_[X,up,0*X+z_]],1);m.grid(g if s_>0 else g[::-1],STONE,st,smooth=False);g=np.stack([np.c_[X,up+.0,0*X+z_],np.c_[X,up+.9,0*X+z_]],1)
                for k in range(n+1):m.box(X[k]-.09,X[k]+.09,up[k],up[k]+.85,z_-.09,z_+.09,STONE,s2,'b')
                for k in range(n):
                    for e,f in((.8,.98),):
                        for zz,fl in((z_+.12,0),(z_-.12,1)):Q=[(X[k],up[k]+e,zz),(X[k+1],up[k+1]+e,zz),(X[k+1],up[k+1]+f,zz),(X[k],up[k]+f,zz)];m.quad(*(Q[::-1] if fl else Q),STONE,s2)
                        m.quad((X[k],up[k]+f,z_+.12),(X[k+1],up[k+1]+f,z_+.12),(X[k+1],up[k+1]+f,z_-.12),(X[k],up[k]+f,z_-.12),STONE,s2)
            for k,sg in((0,-1),(n,1)):Q=[(X[k],lo[k],-w/2),(X[k],lo[k],w/2),(X[k],up[k],w/2),(X[k],up[k],-w/2)];m.quad(*(Q if sg<0 else Q[::-1]),STONE,st)
            m.grid(np.stack([np.c_[X,up,0*X+w/2],np.c_[X,up,0*X-w/2]],1),PAVE,'c0b69e');m.grid(np.stack([np.c_[X,lo,0*X-w/2],np.c_[X,lo,0*X+w/2]],1),STONE,st)
    nb=0
    from shapely.ops import nearest_points
    for i in range(len(isl)):
        for j in range(i+1,len(isl)):
            d=isl[i].distance(isl[j])
            if d<7:
                l=isl[i].buffer(6).intersection(isl[j].buffer(6)).centroid;a,b=[np.array(nearest_points(g,l)[0].coords[0]) for g in(isl[i],isl[j])]
                if 3<np.hypot(*(b-a))<11:u=nrm(b-a);bridge(a-u*.6,b+u*.6);nb+=1
    for i in range(0,len(isl),2):
        a,b=[np.array(q.coords[0]) for q in nearest_points(isl[i],W.exterior)];u=nrm(b-a);bridge(a-u*.6,b+u*.4);nb+=1
    # qayıqlar
    free=inn.difference(shapely.union_all([g.buffer(1.5) for g in isl])).buffer(-.05);k=0;bt=[]
    for f in np.tile(np.linspace(.05,.95,60),12):
        p=c0+ax*(s0+(s1-s0)*f)+o*rg.uniform(-32,32);
        if k>=7 or not free.contains(shapely.LineString([p-ax*4.3,p+ax*4.3]).buffer(.75)) or any(np.hypot(*(p-e))<16 for e in bt):continue
        k+=1;bt.append(p)
        with m.at(p[0],y+.12,p[1],math.atan2(o[0],o[1])):
            t=np.linspace(-1,1,13);w=.75*np.sqrt(np.clip(1-np.abs(t)**2.6,0,1))+.02;yy=.42+.9*np.abs(t)**4
            for s_ in(1,-1):
                g=np.stack([np.c_[t*3.6,0*t-.1,s_*w*.6],np.c_[t*4.1,yy,s_*w]],1);m.grid(g if s_>0 else g[::-1],WOOD,'2f2520');g=np.stack([np.c_[t*4.1,yy,s_*w*.93],np.c_[t*3.6,0*t+.05,s_*w*.5]],1);m.grid(g if s_>0 else g[::-1],WOOD,'8a5a34')
            for s_ in(1,-1):g=np.stack([np.c_[t*4.1,yy,s_*w],np.c_[t*4.1,yy,s_*w*.92]],1);m.grid(g if s_>0 else g[::-1],WOOD,'8a5a34',smooth=False)
            m.poly(np.vstack([np.c_[t*3.6,w*.52],np.c_[t[::-1]*3.6,-w[::-1]*.52]]),(),'xz',.06,WOOD,'8a5a34')
            for q in(-1.4,0,1.4):m.box(q-.2,q+.2,.05,.36,-.6,.6,WOOD,'9a2f26','b')
    m.info['n']=(len(isl),nb,k);return m
def funikulyor():
    """funikulyor: aşağı/yuxarı stansiyalar, estakada, iki vaqon"""
    m=Mesh('funikulyor');g=hexc('5f7b88');st=hexc('d4c6a6');wh=hexc('e6e3da');lo=osm(23880);A0=np.array(shapely.Polygon(lo).centroid.coords[0]);B0=L2(-725.,835.);ax=nrm(B0-A0);o=np.array([-ax[1],ax[0]])
    LT=np.hypot(*(B0-A0));n=48;t=np.linspace(0,1,n+1);p=A0+np.outer(t*LT,ax);gr=np.array([max(float(D.h(*(q+o*s))) for s in(-3,0,3)) for q in p]);k=np.arange(n+1);y=gr+.8   # yolun profili: relyefin üstündə qabarıq zərf
    for _ in range(60):y=np.maximum(gr+.8,np.convolve(np.pad(y,1,'edge'),[.25,.5,.25],'valid'))
    gm=np.array([min(float(D.h(*(q+o*s))) for s in(-3,0,3)) for q in p])-1.6
    w=3.1
    for s in(1,-1):
        E=p+o*s*w;G=np.stack([np.c_[E[:,0],gm,E[:,1]],np.c_[E[:,0],y,E[:,1]]],1);m.grid(G if s>0 else G[::-1],CONC,'b3afa5',smooth=False)
        i_=p+o*s*(w-.35);G=np.stack([np.c_[E[:,0],y+.5,E[:,1]],np.c_[i_[:,0],y+.5,i_[:,1]]],1);m.grid(G if s>0 else G[::-1],CONC,'c4c0b5',smooth=False);G=np.stack([np.c_[E[:,0],y,E[:,1]],np.c_[E[:,0],y+.5,E[:,1]]],1);m.grid(G if s>0 else G[::-1],CONC,'c4c0b5',smooth=False);G=np.stack([np.c_[i_[:,0],y+.5,i_[:,1]],np.c_[i_[:,0],y,i_[:,1]]],1);m.grid(G if s>0 else G[::-1],CONC,'c4c0b5',smooth=False)
        for v in(.55,1.95):   # relslər
            a,b=p+o*(s*v+.05),p+o*(s*v-.05);
            for u1,u2,h1,h2 in((a,a,0,.16),(a,b,.16,.16),(b,b,.16,0)):m.grid(np.stack([np.c_[u1[:,0],y+h1+.02,u1[:,1]],np.c_[u2[:,0],y+h2+.02,u2[:,1]]],1),DARK,'7d7770',smooth=False)
    a,b=p+o*w,p-o*w;m.grid(np.stack([np.c_[a[:,0],y,a[:,1]],np.c_[b[:,0],y,b[:,1]]],1),CONC,'9f9a90',smooth=False)
    rot=math.atan2(o[0],o[1])
    for i in range(0,n,1):   # şpallar
        for f in(0,.5):q=p[i]+(p[i+1]-p[i])*f;yy=y[i]+(y[i+1]-y[i])*f;m.at(q[0],yy,q[1],rot).__enter__() if False else None
    # vaqonlar (pilləli, göy-ağ)
    for f,s in((.32,1),(.68,-1)):
        i=int(f*n);sl=math.atan2(y[i+1]-y[i-1],np.hypot(*(p[i+1]-p[i-1])));q=p[i]+o*s*1.25
        with m.at(q[0],y[i]+.3,q[1],rot):
            for j in range(3):
                x0=-4.5+j*3.0;dy=(x0+1.5)*math.tan(sl);m.box(x0,x0+3.,dy,dy+.95,-1.05,1.05,WHITE,'2d5f9a','');m.box(x0+.12,x0+2.88,dy+.95,dy+2.35,-1.0,1.0,GLASS,g*.8,'b');m.box(x0,x0+3.,dy+2.35,dy+2.7,-1.1,1.1,WHITE,wh,'')
                for X in(x0+.02,x0+1.45,x0+2.86):m.box(X,X+.12,dy+.95,dy+2.35,-1.06,1.06,WHITE,wh,'bt')
    # aşağı stansiya: şüşə tağtavan altında daş pavilyon
    P=lo;yb,yt=base_y(P);y0=yt+.2;m.sweep(P,[(0,yb),(0,y0)],True,STONE,st)
    q=np.vstack([P,P[:1]])
    for a,b in zip(q[:-1],q[1:]):m.facade(a,b,y0,[(5.8,dict(bw=4.6,kind='arch',w=3.3,h=4.9,sill=.05,depth=.5,arch=.32,archp=.14,mull=2,trans=(.66,)))],STONE,st)
    m.sweep(P,corn(y0+5.5,.9,.7),True,STONE,wh);m.poly(P,(),'xz',y0+6.3,PAVE,'aaa598');mr=np.array(shapely.Polygon(P).minimum_rotated_rectangle.exterior.coords);k=int(np.argmax([np.hypot(*(mr[i+1]-mr[i])) for i in range(2)]));d=nrm(mr[k+1]-mr[k]);L=np.hypot(*(mr[k+1]-mr[k]));Wd=np.hypot(*(mr[k+2]-mr[k+1])) if k+2<len(mr) else 14.;ctx=m.at(A0[0],y0+6.3,A0[1],math.atan2(-d[1],d[0]))
    def vault(L,W,h):
        a=np.linspace(0,pi,13);z=np.cos(a)*W/2;yv=np.sin(a)*h;X=np.linspace(-L/2,L/2,9)
        for i in range(8):
            G=np.stack([np.stack([0*z+x,yv,z],1) for x in(X[i],X[i+1])],0);m.grid(G,GLASS,g*1.1)
        for x in X:
            for s,x_ in((-1,x-.12),(1,x+.12)):
                r=np.stack([z*1.0,yv],1);R=np.stack([z*1.025,yv*1.04],1);G=np.stack([np.c_[0*z+x_,r[:,1],r[:,0]],np.c_[0*z+x_,R[:,1],R[:,0]]],1);m.grid(G[::-1] if s<0 else G,WHITE,wh,smooth=False)
            G=np.stack([np.stack([0*z+x+e,yv*1.04,z*1.025],1) for e in(-.12,.12)],0);m.grid(G,WHITE,wh)
        for s in(-1,1):e=np.stack([np.cos(a)*W/2,yv],1);[tri(m,*( [(s*L/2,0,0),(s*L/2,e[i,1],e[i,0]),(s*L/2,e[i+1,1],e[i+1,0])][::-s] ),GLASS,g) for i in range(12)]
    with ctx:vault(L-3,Wd-2.5,4.2)
    m.solids.append([*A0,11,yb,y0+10])
    # yuxarı stansiya
    P=cw(ringxz(shapely.Polygon(D.R[23836][0]).simplify(.4)));yb,yt=base_y(P);y0=yt+.2;m.sweep(P,[(0,yb),(0,y0)],True,STONE,st);m.curtain(P,y0,y0+5.2,5.2,band=.5,rec=.3,fin=3.2,finw=.35,find=.15,cb=st,mb=STONE,mf=STONE,cf=st,cg=g*.8);m.sweep(P,[(0,y0+5.2),(1.3,y0+5.3),(1.3,y0+6.0),(-.3,y0+6.1)],True,STONE,wh);m.poly(P,(),'xz',y0+6.05,PAVE,'c0b8a4');m.rail(cw(ringxz(shapely.Polygon(P).buffer(-.1))),y0+6.1,1.1);c=P.mean(0);m.solids.append([*c,13,yb,y0+6])
    cor=shapely.LineString([A0,B0]).buffer(3.4);m.hide=sorted(set([23880,23836]+[i for i in D.near(*((A0+B0)/2),260) if len(D.R[i][0])>2 and shapely.Polygon(D.R[i][0]).buffer(0).intersection(cor).area>.25*shapely.Polygon(D.R[i][0]).area]));m.info['cor']=[i for i in D.near(*((A0+B0)/2),260) if len(D.R[i][0])>2 and shapely.Polygon(D.R[i][0]).buffer(0).intersects(cor)];return m
def sehidler():
    """Əbədi Məşəl türbəsi: sivri tağlı səkkizguşə, qızılı şüşə günbəz, ulduz içində alov"""
    m=Mesh('sehidler');P=osm(24218);x,z=shapely.Polygon(P).centroid.coords[0];g=[float(D.h(x+a,z+b)) for a in(-8,0,8) for b in(-8,0,8)];g2=[float(D.h(x+4.6*cos(a),z+4.6*sin(a))) for a in np.linspace(0,6.283,9)];yb,y0=min(g)-1.6,max(g2)-.35;print('sehidler yer',round(min(g),1),round(max(g),1),'platforma',round(y0,1));c=hexc('dccfb2');c2=hexc('e8ddc4');gd=hexc('caa04a')
    for k,(r,h) in enumerate(((9.6,0.),(8.9,.18),(8.2,.36),(7.5,.54))):q=cw(np.array(octa(x,z,r,8)));m.sweep(q,[(0,yb if k==0 else y0+h-.18),(0,y0+h)],True,PAVE,'bdb5a4');m.poly(q,(),'xz',y0+h,PAVE,'c4bcab')
    y=y0+.54;R=4.4;q=cw(np.array(octa(x,z,R,8)));H=10.2
    for i in range(8):
        a,b=q[i],q[(i+1)%8];ctx,L=m.face(a,b,y)
        with ctx:
            m.cell(0,L,0,H,tudor(L/2,.02,L-1.15,7.7,.95,8),depth=.75,m=STONE,c=c,pane=None,arch=.2,archp=.1,ca=c2);m.box(.42,L-.42,8.35,8.45,0,.07,GOLD,gd,'n');m.box(.42,L-.42,9.75,9.85,0,.07,GOLD,gd,'n')
            for k in range(5):X=L/2+(k-2)*.52;h=circ(X,9.1,.19,6);m.poly(h,(),'xy',.04,GOLD,gd)
        d=nrm(a-np.array([x,z]));v=a+d*.02;m.lathe([(.36,y),(.36,y+.6),(.25,y+.75),(.25,y+H-.9),(.36,y+H-.7),(.36,y+H)],8,STONE,c2,*v)
    m.sweep(q,[(0,y+H),(.18,y+H),(.18,y+H+.3),(.42,y+H+.45),(.42,y+H+.75),(.7,y+H+.95),(.7,y+H+1.3),(-.2,y+H+1.4)],True,STONE,c2)
    m.poly(q,(),'xz',y+H+1.4,STONE,c2)
    for v in q:w=np.array([x,z])+nrm(v-np.array([x,z]))*(R-.66);m.lathe([(.40,y),(.40,y+H-.05)],8,STONE,c,*w)
    q1=cw(np.array(octa(x,z,R-.55,8)));m.sweep(q1,[(0,y+H+1.35),(0,y+H+2.3),(.25,y+H+2.4),(.25,y+H+2.7),(-.35,y+H+2.7)],True,STONE,c);yd=y+H+2.7;t=np.linspace(0,1,9);rr=(R-.75)*np.interp(t,[0,.2,.45,.7,.88,1],[1,.97,.80,.50,.22,.02]);yy=yd+4.3*t;n=16
    m.lathe(np.stack([rr,yy],1),n,GLASS,hexc('b99a52'),x,z,crease=60)
    for k in range(n):
        a=2*pi*k/n;o=np.array([sin(a),.35,cos(a)]);T=np.array([cos(a),0,-sin(a)]);p=np.stack([x+sin(a)*rr,yy,z+cos(a)*rr],1);w=np.maximum(.09*(rr/rr[0])**.4,.015)[:,None];E=[p-T*w-o*.02,p-T*w+o*.12,p+T*w+o*.12,p+T*w-o*.02]
        for i,j in((0,1),(1,2),(2,3)):m.grid(np.stack([E[i],E[j]],0),GOLD,gd,smooth=False)
    m.lathe([(.35,yy[-1]-.2),(.4,yy[-1]),(.12,yy[-1]+.4),(.26,yy[-1]+.75),(0,yy[-1]+1.6)],8,GOLD,gd,x,z)
    # içəri tavan, səkkizguşəli ulduz ocaq və alov
    m.poly(cw(np.array(octa(x,z,R-.7,8))),(),'xz',y+H-.05,STONE,c*.8,flip=True);a=np.linspace(0,2*pi,17)[:-1];s=np.stack([x+np.sin(a)*np.where(np.arange(16)%2,1.25,2.1),z+np.cos(a)*np.where(np.arange(16)%2,1.25,2.1)],1);m.extrude(cw(s),y-.02,y+.42,GOLD,gd);m.lathe([(.5,y+.42),(.62,y+.6),(.3,y+.6)],12,DARK,'4a4038',x,z,crease=20)
    for k,(dx,dz,h,r) in enumerate(((0,0,1.9,.34),(.2,.1,1.3,.22),(-.18,.12,1.45,.22),(.02,-.2,1.2,.2))):m.lathe([(r*.5,y+.55),(r,y+.55+h*.25),(r*.6,y+.55+h*.6),(0,y+.55+h)],7,LAMP,hexc('ffab45'),x+dx,z+dz,crease=70)
    # seyr meydanının daş məhəccəri
    W=np.array([L2(*v) for v in((-680.5,1150.7),(-674,1158.5),(-667,1165.5),(-659,1173.5),(-654,1177),(-643.5,1177),(-639.7,1174.2),(-635,1170),(-631.5,1165),(-630.6,1160),(-632,1153),(-635,1147.5))]);m.fence(W,1.15,t=.55,m=STONE,c=hexc('cbbd9f'),cc=c2)
    m.solids=[[x,z,4.8,yb,y+H+7]];m.hide=[24218];return m
