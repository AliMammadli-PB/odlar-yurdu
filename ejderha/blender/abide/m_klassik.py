# klassik/şərq üslublu binalar: İsmailiyyə, Filarmoniya, Opera, Nizami muzeyi, Təzəpir, Vağzal, Kukla teatrı
from lib import *
from m_icheri import portal,octa,minaret
L2=lambda x,z:np.array([x-1396.,z-196.])
osm=lambda i:cw(D.R[i][0])
def edge(P,x,z):
    """konturun (x,z) istiqamətinə baxan ən uzun kənarının indeksi"""
    v=nrm(A(x,z));return max(range(len(P)),key=lambda i:(lambda d:np.dot(np.array([-d[1],d[0]]),v)*(1 if np.dot(np.array([-d[1],d[0]])/np.hypot(*d),v)>.8 else 0))(P[(i+1)%len(P)]-P[i]))
def flat(m,g,y,mm,c):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon' and q.area>1:m.poly(ringxz(q),[np.array(h.coords)[:-1] for h in q.interiors],'xz',y,mm,c)
def tracery(m,x0,x1,y0,y1,xc,ys,w,h,c,c2,lights=2,gl=None):
    """Venesiya pəncərəsi: böyük S-tağ, içində qoşa S-tağ və dairə"""
    o=ogee(xc,ys,w,h,5);m.cell(x0,x1,y0,y1,o,depth=.3,m=STONE,c=c,pane=None,rear=False,arch=.24,archp=.14,ca=c2)
    lw=(w-.24*(lights+1))/lights;hh=[ogee(xc-w/2+.24+lw/2+i*(lw+.24),ys+.12,lw,(h-w*.62) if h-w*.62>1.2 else h*.6,4) for i in range(lights)]
    if lights==2:hh.append(circ(xc,ys+h-w*.50,w*.15,10))
    big=shapely.Polygon(o).buffer(-.02);hh=[q for q in hh if big.contains(shapely.Polygon(q))]
    m.poly(np.array(big.exterior.coords)[:-1],hh,'xy',-.22,STONE,c2);[m.ring(q,q,-.5,-.22,STONE,c2,flip=True) for q in hh];m.poly(o,(),'xy',-.5,WIN,gl)
def pinnacle(m,x,z,y,h,w,c):
    m.box(x-w/2,x+w/2,y,y+h*.45,z-w/2,z+w/2,STONE,c,'b');m.box(x-w*.62,x+w*.62,y+h*.45,y+h*.5,z-w*.62,z+w*.62,STONE,c);m.lathe([(w*.62,y+h*.5),(w*.1,y+h*.93),(w*.2,y+h*.96),(0,y+h)],4,STONE,c,x,z,flat=True,ph=pi/4)
def ismailiyye():
    m=Mesh('ismailiyye');P=osm(22817);n=len(P);yb,yt=base_y(P);c=hexc('d3b98c');c2=hexc('e2cda4');c3=hexc('c4a87a');gl=hexc('2f3a42');fi=edge(P,-.42,-.91);si=edge(P,.91,-.42);y0=float(D.h(*((P[fi]+P[(fi+1)%n])/2)))+.2;H1,H2,H3=6.6,8.4,6.2;HT=H1+H2+H3
    from shapely import Polygon
    for i in range(n):
        a,b=P[i],P[(i+1)%n];L=np.hypot(*(b-a))
        if i in(fi,si) or L>30:
            ctx,_=m.face(a,b,y0)
            with ctx:
                m.quad((0,yb-y0,0),(L,yb-y0,0),(L,0,0),(0,0,0),STONE,c3);front=i==fi
                cen=13.5 if front else 0;cw_=6.2;k=max(1,int(round((L-cen-2*cw_)/2/4.3))) if front else max(1,int(round((L-2*cw_)/4.3)))
                xs=[(0,cw_,'r')];bw=(L-cen-2*cw_)/(2*k) if front else (L-2*cw_)/k
                if front:
                    xs+=[(cw_+j*bw,cw_+(j+1)*bw,'n') for j in range(k)]+[(L/2-cen/2+j*cen/3,L/2-cen/2+(j+1)*cen/3,'c') for j in range(3)]+[(L/2+cen/2+j*bw,L/2+cen/2+(j+1)*bw,'n') for j in range(k)]
                else:xs+=[(cw_+j*bw,cw_+(j+1)*bw,'n') for j in range(k)]
                xs+=[(L-cw_,L,'r')]
                for x0,x1,t in xs:
                    xc=(x0+x1)/2;z=.55 if t=='r' else (.8 if t=='c' else 0);W=x1-x0
                    with m.at(0,0,z):
                        # 1-ci mərtəbə
                        if t=='c':m.cell(x0,x1,0,H1,ogee(xc,.1,2.7,5.7),depth=.6,m=STONE,c=c3,pane=WOOD if abs(xc-L/2)<1 else WIN,pc=None if abs(xc-L/2)<1 else gl,arch=.3,archp=.16,ca=c2,mull=1,trans=(.55,))
                        else:tracery(m,x0,x1,0,H1,xc,1.5,2.0 if t=='n' else 2.6,4.3,c3,c2,2,gl)
                        tracery(m,x0,x1,H1,H1+H2,xc,H1+1.25,2.7 if t!='r' else 3.3,6.3,c,c2,2 if t!='r' else 3,gl)
                        # 3-cü: üçlü lanset
                        q=(W-1.1)/3
                        for j in range(3):
                            u0=x0 if j==0 else x0+.55+j*q;u1=x1 if j==2 else x0+.55+(j+1)*q;xm=x0+.55+(j+.5)*q;m.cell(u0,u1,H1+H2,HT,ogee(xm,H1+H2+1.2,q-.42,3.7,4),depth=.4,m=STONE,c=c,pc=gl,arch=.13,archp=.08,ca=c2)
                        # parapet: dilimli dişlər
                        top=HT+(3.4 if t=='c' else 1.2 if t=='r' else 0)
                        if top>HT:m.quad((x0,HT,0),(x1,HT,0),(x1,top,0),(x0,top,0),STONE,c);m.quad((x1,HT,-1.),(x0,HT,-1.),(x0,top,-1.),(x1,top,-1.),STONE,c);m.quad((x0,HT,-1),(x0,HT,0),(x0,top,0),(x0,top,-1),STONE,c);m.quad((x1,HT,0),(x1,HT,-1),(x1,top,-1),(x1,top,0),STONE,c);m.quad((x0,top,0),(x1,top,0),(x1,top,-1),(x0,top,-1),STONE,c)
                        if t=='c':
                            for q_ in(-1,1):m.poly(circ(xc+q_*0,HT+1.7,.85,14),(),'xy',.03,STONE,c2)
                        m.box(x0,x1,top,top+.46,-.35,.02,STONE,c2,'fb');nn=int(W/1.05)
                        for j in range(nn):
                            with m.at(x0+(j+.5)*W/nn,top+.45,-.2):q=ogee(0,0,.85,1.45,3);m.poly(q,(),'xy',.12,STONE,c2);m.ring(q,q,-.12,.12,STONE,c2);m.poly(q,(),'xy',-.12,STONE,c2,flip=True)
                        for yy,h_,p in((H1-.3,.55,.35),(H1+H2-.25,.5,.3),(top-.35,.8,.5)):m.sweep([(x0-(.0),0),(x1,0)],corn(yy,h_,p),False,STONE,c2,ends=True)
                        for s_,X in((0,x0),(1,x1)):
                            if z>0:
                                v=[(X,yb-y0,-z),(X,yb-y0,0),(X,top,0),(X,top,-z)];m.quad(*(v if s_==0 else v[::-1]),STONE,c)
                        if z>0:m.quad((x0,yb-y0,0),(x1,yb-y0,0),(x1,0,0),(x0,0,0),STONE,c3)
                        # balkon məhəccəri
                        if t in'cr':m.box(x0+.4,x1-.4,H1+.25,H1+.5,0,1.1,STONE,c2,'n');m.balus([(x0+.45,1.0),(x1-.45,1.0)],H1+.5,1.,step=.36,t=.2,c=c2)
                xsb=sorted(set([round(v,3) for a_ in xs for v in a_[:2]]))
                for X in xsb:   # burulmuş nazik sütun + sivri qüllələr
                    z=.8 if front and abs(X-L/2)<cen/2+.1 else .55 if (X<=cw_+.01 or X>=L-cw_-.01) else 0;X_=min(max(X,.3),L-.3);tp=HT+(3.4 if z==.8 else 1.2 if z==.55 else 0);m.lathe([(.34,0),(.34,.9),(.2,1.1),(.2,tp-1.),(.34,tp-.5),(.34,tp)],8,STONE,c2,X_,z);pinnacle(m,X_,z-.05,tp+.4,4.6 if z==.8 else 3.6,.62,c2)
                if front:   # mərkəzi pilləli fronton
                    with m.at(L/2,HT+3.8,.75):
                        g=np.array([(-4.4,0),(4.4,0),(4.4,1.2),(3.0,1.5),(2.6,2.8),(1.1,3.5),(0,6.0),(-1.1,3.5),(-2.6,2.8),(-3.0,1.5),(-4.4,1.2)]);h=ogee(0,.6,2.1,3.3,4);m.poly(g,[h],'xy',0,STONE,c);m.ring(g,g,-.7,0,STONE,c2);m.poly(g,[h],'xy',-.7,STONE,c,flip=True);m.poly(h,(),'xy',-.3,STONE,c3);m.archivolt(h,.2,.12,0,STONE,c2);m.poly(h,(),'xy',-.4,STONE,c3,flip=True)
                        pinnacle(m,0,-.35,5.6,3.4,.6,c2);pinnacle(m,-3.6,-.35,1.2,3.,.5,c2);pinnacle(m,3.6,-.35,1.2,3.,.5,c2)
        else:
            low=y0-yb;m.facade(a,b,y0,[(H1,dict(bw=4.2,kind='ogee',w=1.5,h=3.6,sill=1.6,depth=.35,arch=.16,archp=.08) if L>3 else None),(H2,dict(bw=4.2,kind='ogee',w=1.6,h=5.,sill=1.4,depth=.35,arch=.16,archp=.08) if L>3 else None),(H3,dict(bw=4.2,kind='ogee',w=1.3,h=3.4,sill=1.2,depth=.35,arch=.12,archp=.07) if L>3 else None)],STONE,c,yb=yb)
    m.sweep(P,[(0,y0+HT-.35),(.35,y0+HT-.05),(.35,y0+HT+.45),(-.4,y0+HT+.45),(-.4,y0+HT-.6)],True,STONE,c2);m.poly(P,(),'xz',y0+HT-.5,TILE,'8d8a80');R=Polygon(P);cc=np.array(R.centroid.coords[0])
    r=R.buffer(-6).simplify(1);r=max(getattr(r,'geoms',[r]),key=lambda g:g.area);m.sweep(cw(ringxz(r)),[(0,y0+HT-.5),(0,y0+HT+.4),(.25,y0+HT+.5),(-1.8,y0+HT+1.6)],True,TILE,'7f8583');flat(m,r.buffer(-1.75,join_style='mitre'),y0+HT+1.58,TILE,'7f8583')
    a,b=P[fi],P[(fi+1)%n];d=nrm(b-a);o=np.array([d[1],-d[0]]);m.hide=[22817];m.solids=[[*((a+b)/2+d*t+o*s),9.5,yb,y0+HT+2] for t in(-12,2,13) for s in(10,)]+[[*cc,14,yb,y0+HT],[*(cc-o*0+o*12),11,yb,y0+HT]];return m
def turret(m,x,z,y0,h,r,c,c2,dc,win=True,n=16,dh=None,gold=True):
    """günbəzli zərif qüllə"""
    m.lathe([(r*1.12,y0),(r*1.12,y0+.8),(r,y0+1.),(r,y0+h*.62),(r*1.14,y0+h*.635),(r*1.14,y0+h*.66),(r*.94,y0+h*.67),(r*.94,y0+h-.7),(r*1.05,y0+h-.6),(r*1.25,y0+h-.15),(r*1.25,y0+h)],n,STONE,c,x,z,crease=20);
    for k in range(8):
        a=2*pi*k/8+pi/8
        with m.at(x+sin(a)*r*.94,y0+h*.69,z+cos(a)*r*.94,a):m.poly(arch(0,0,r*.42,h*.30-1.1,6),(),'xy',.05,WIN);m.archivolt(arch(0,0,r*.42,h*.30-1.1,6),.1,.12,0,STONE,c2)
    dh=dh or r*2.1;m.lathe([(r*1.25,y0+h),(r*1.05,y0+h+.02)],n,STONE,c2,x,z);t=np.linspace(0,1,10);R=r*1.08*np.interp(t,[0,.15,.35,.6,.8,.92,1],[.96,1.03,.97,.72,.38,.13,.03]);m.lathe(np.stack([R,y0+h+dh*t],1),n,GLAZE,dc,x,z,crease=60);m.lathe([(.06,y0+h+dh-.1),(.2,y0+h+dh+.3),(.05,y0+h+dh+.6),(0,y0+h+dh+2.)],6,GOLD,None,x,z)
def filarmoniya():
    m=Mesh('filarmoniya');P=osm(23505);yb,yt=base_y(P);R=shapely.Polygon(P);n=len(P);c=hexc('e6cf96');c2=hexc('f2ebdb');dc=hexc('5f7f6e');gl=hexc('38454b');y0=float(np.median(D.h(P[:,0],P[:,1])))+.3
    g=edge(P,.5,-.87);H=10.4;ap=L2(-494.5,216.);RR=15.4
    for i in range(n):
        a,b=P[i],P[(i+1)%n];L=np.hypot(*(b-a));mid=(a+b)/2
        if np.hypot(*(mid-ap))<RR+1.2 and L<8:continue
        m.facade(a,b,y0,[(1.,None),(6.4,dict(bw=4.6,kind='arch',w=2.5,h=5.0,sill=.35,depth=.45,arch=.28,archp=.12,ca=c2,pc=gl,mull=1,trans=(.6,)) if L>3.2 else None),(3.,dict(bw=4.6,w=1.5,h=1.5,sill=.7,depth=.3,arch=.15,archp=.07,ca=c2,pc=gl) if L>3.2 else None)],STONE,c,yb=yb)
        if L>8:
            ctx,_=m.face(a,b,y0);k=int(round(L/4.6))
            with ctx:
                for j in range(k+1):X=min(max(j*L/k,.4),L-.4);m.box(X-.36,X+.36,0,H-.8,0,.2,STONE,c2,'nb');m.box(X-.48,X+.48,H-1.5,H-.8,0,.32,STONE,c2,'n')
    m.sweep(P,band(y0+.8,.25,.14),True,STONE,c2);m.sweep(P,band(y0+7.2,.3,.2),True,STONE,c2);m.sweep(P,corn(y0+H-.7,1.1,.75),True,STONE,c2);m.poly(P,(),'xz',y0+H+.44,TILE,'8f9a94');m.balus(cw(ringxz(R.simplify(.5).buffer(-.3))),y0+H+.4,1.0,True,STONE,c2,step=.8,t=.26,post=4.6)
    # qış zalı: yarımdairəvi rotonda, kolonnada, alçaq günbəz
    x,z=ap;nn=18;q=octa(x,z,RR+.3,nn)
    m.lathe([(RR+1.6,yb),(RR+1.6,y0+.9),(RR-.5,y0+.9)],48,STONE,c2,x,z,crease=20)
    for i in range(nn):
        a,b=q[i],q[(i+1)%nn];ctx,L=m.face(a,b,y0+.9)
        with ctx:m.cell(0,L,0,8.8,arch(L/2,.1,L-1.9,7.4,10),depth=.9,m=STONE,c=c,pane=WIN,pc=gl,arch=.3,archp=.14,ca=c2,mull=1,trans=(.45,.72))
        v=a+(a-ap)/np.hypot(*(a-ap))*.45;m.column(v[0],v[1],y0+.9,y0+9.0,.42,12,STONE,c2)
    m.sweep(q,[(0,y0+9.),(.95,y0+9.),(.95,y0+9.7),(1.2,y0+9.9),(1.55,y0+10.4),(1.55,y0+10.8),(-.5,y0+10.9)],True,STONE,c2);m.balus(cw(np.array(octa(x,z,RR+1.3,nn))),y0+10.85,1.0,True,STONE,c2,step=.8,t=.26,post=5.4)
    o=octa(x,z,RR-2.2,nn)
    for i in range(nn):m.facade(o[i],o[(i+1)%nn],y0+10.6,[(4.6,dict(n=1,kind='arch',w=1.7,h=3.,sill=.7,depth=.35,arch=.2,archp=.1,ca=c2,pc=gl))],STONE,c)
    m.sweep(o,corn(y0+14.7,.9,.6),True,STONE,c2);m.dome(RR-2.3,y0+15.4,6.4,TILE,dc,48,12,x,z,'round',ribs=0);m.poly(o,(),'xz',y0+15.4,TILE,dc)
    for k in range(18):
        a=2*pi*k/18;t=np.linspace(0,.96,9)*pi/2;r_=RR-2.3;p=np.stack([x+sin(a)*r_*np.cos(t)*1.006,y0+15.4+6.4*np.sin(t),z+cos(a)*r_*np.cos(t)*1.006],1);w=np.array([cos(a),0,-sin(a)])*.13;up=np.array([sin(a),1.2,cos(a)])*.07
        for u,v in zip(p[:-1],p[1:]):m.quad(u-w+up,u+w+up,v+w*.6+up,v-w*.6+up,TILE,dc*1.35)
    m.lathe([(1.7,y0+21.2),(1.7,y0+22.6),(2.0,y0+22.8),(0,y0+24.6)],14,STONE,c2,x,z,crease=20);m.lathe([(.07,y0+24.5),(.2,y0+25),(0,y0+27)],6,GOLD,None,x,z)
    # qüllələr
    for v in(L2(-489.5,195.5),L2(-504.,239.)):turret(m,v[0],v[1],yb,18.5+y0-yb,2.5,c,c2,dc)
    v=L2(-505.6,181.8);turret(m,v[0],v[1],yb,13+y0-yb,5.6,c,c2,dc,n=24,dh=6.5)
    # bağ tərəfin portalı: iki qüllə arasında tağlı eyvan
    a,b=P[g],P[(g+1)%n];ctx,L=m.face(a,b,y0)
    with ctx:
        X=L/2;W=19.
        with m.at(X-W/2,0,2.2):
            for j in range(3):m.cell(j*W/3,(j+1)*W/3,0,H+3,arch((j+.5)*W/3,.3,4.4,10.2,12),depth=.8,m=STONE,c=c,pane=WIN,pc=gl,arch=.35,archp=.16,ca=c2,mull=2,trans=(.4,.68))
            m.box(0,W,yb-y0,H+3,-2.4,0,STONE,c,'fbt');m.box(0,W,yb-y0,0,-2.4,0,STONE,c2,'tbn');m.sweep([(0,-2.3),(0,0),(W,0),(W,-2.3)],corn(H+2.4,1.1,.8),False,STONE,c2);m.box(0,W,H+3.4,H+3.5,-9,0,TILE,'8f9a94','b');m.box(2,W-2,H+3.5,H+5.6,-1.2,-.4,STONE,c,'b');g_=np.array([(3.5,H+5.6),(W-3.5,H+5.6),(W/2+3,H+7.2),(W/2,H+8.4),(W/2-3,H+7.2)]);m.poly(g_,(),'xy',-.4,STONE,c2);m.ring(g_,g_,-1.2,-.4,STONE,c2);m.poly(g_,(),'xy',-1.2,STONE,c2,flip=True)
            for j in range(4):m.column(j*W/3+(.5 if j==0 else -.5 if j==3 else 0),.55,0,H+2.2,.42,12,STONE,c2)
    d=nrm(b-a);oo=np.array([-d[1],d[0]]);mid=(a+b)/2+oo*1.
    for s in(-1,1):v=mid+d*s*12.2;turret(m,v[0],v[1],yb,21.5+y0-yb,2.7,c,c2,dc)
    cc=np.array(R.centroid.coords[0]);m.hide=[23505];m.solids=[[*ap,15.5,yb,y0+16],[*ap,9,y0+16,y0+21],[*cc,22,yb,y0+H],[*(cc+d*24),16,yb,y0+H],[*(cc-d*18),14,yb,y0+H]]+[[*(mid+d*s*12.2),2.9,yb,y0+27] for s in(-1,1)];return m
def opera():
    m=Mesh('opera');P=osm(21875);P=cw(ringxz(shapely.Polygon(P).minimum_rotated_rectangle));yb,yt=base_y(P);y0=yt+.1;c=hexc('e3cfa2');c2=hexc('f1e8d4');rf=hexc('8c5a45');gl=hexc('343f45');f=edge(P,.42,.91);H=14.5
    for i in range(4):
        a,b=P[i],P[(i+1)%4];L=np.hypot(*(b-a))
        if i!=f:
            m.facade(a,b,y0,[(1.2,None),(6.3,dict(bw=4.4,kind='arch',w=1.9,h=4.4,sill=.7,depth=.4,arch=.2,archp=.1,ca=c2,pc=gl,mull=1,trans=(.6,))),(4.6,dict(bw=4.4,kind='rect',w=1.6,h=2.9,sill=.7,depth=.35,arch=.18,archp=.09,ca=c2,pc=gl,mull=1,trans=(.7,),hood=1)),(2.4,None)],STONE,c,yb=yb)
            ctx,_=m.face(a,b,y0);k=int(round(L/4.4))
            with ctx:
                for j in range(k+1):X=min(max(j*L/k,.4),L-.4);m.box(X-.34,X+.34,0,H-1.2,0,.22,STONE,c2,'nb')
    a,b=P[f],P[(f+1)%4];ctx,L=m.face(a,b,y0)
    with ctx:
        T=6.4;mid=L-2*T
        m.quad((0,yb-y0,.0),(L,yb-y0,.0),(L,0,.0),(0,0,.0),STONE,c)
        # künc qüllələri
        for s in(0,1):
            X0=0 if s==0 else L-T
            with m.at(X0,0,.9):
                m.box(0,T,yb-y0,0,-1,0,STONE,c2,'tbn');m.cell(0,T,0,6.2,arch(T/2,.2,2.6,5.,10),depth=.6,m=STONE,c=c,pc=gl,pane=WOOD,arch=.32,archp=.16,ca=c2,mull=1,trans=(.66,));m.cell(0,T,6.2,12.6,arch(T/2,7.4,2.3,4.4,10),depth=.45,m=STONE,c=c,pc=gl,arch=.3,archp=.14,ca=c2,mull=1,trans=(.6,));m.cell(0,T,12.6,17.4,circ(T/2,15.1,1.1,18),depth=.35,m=STONE,c=c,pc=gl,arch=0)
                m.archivolt(circ(T/2,15.1,1.1,18),.28,.12,0,STONE,c2,openb=False)
                m.box(0,T,yb-y0,17.4,-T,0,STONE,c,'fbt')
                for X in(.45,T-.45):m.box(X-.4,X+.4,0,16.6,0,.25,STONE,c2,'nb')
                Q=cw([(0,-T),(T,-T),(T,0),(0,0)]);
                for yy,h_,p in((5.9,.5,.4),(12.2,.6,.5),(16.8,.9,.8)):m.sweep(Q,corn(yy,h_,p),True,STONE,c2)
                m.poly(Q,(),'xz',17.6,STONE,c2)
                # dördtilli günbəz
                t=np.linspace(0,1,9);w=(T/2-.3)*np.interp(t,[0,.2,.45,.7,.88,1],[1,1.02,.86,.52,.22,.1]);yy=17.7+5.6*t;pts=[]
                m.lathe(np.stack([w*1.35,yy],1),4,TILE,rf,T/2,-T/2,flat=True,ph=pi/4);m.lathe([(.5,23.2),(.5,24.3),(.75,24.4),(0,25.4)],8,STONE,c2,T/2,-T/2);m.lathe([(.06,25.3),(0,27.5)],5,GOLD,None,T/2,-T/2)
                for X in(.5,T-.5):pinnacle(m,X,-.5,17.6,2.6,.6,c2)
        # mərkəz: üç qapı, nəhəng tağlı pəncərə, əyri fronton
        with m.at(T,0,.25):
            for j in range(3):m.cell(j*mid/3,(j+1)*mid/3,0,6.2,arch((j+.5)*mid/3,.2,3.2,5.1,10),depth=.7,m=STONE,c=c,pane=WOOD,arch=.3,archp=.14,ca=c2,mull=1,trans=(.62,))
            m.cell(0,mid,6.2,17.8,arch(mid/2,7.4,mid*.56,9.2,20),depth=1.0,m=STONE,c=c,pc=gl,arch=.6,archp=.3,ca=c2,mull=5,trans=(.28,.55));
            for X in(1.3,mid*.15+.75,mid-1.3,mid*.85-.75):m.column(X,.45,6.9,15.2,.4,10,STONE,c2)
            
            for X0,X1 in((.55,mid*.15+1.5),(mid*.85-1.5,mid-.55)):
                m.box(X0,X1,15.2,15.75,0,1.,STONE,c2,'n');m.box(X0-.15,X1+.15,15.75,16.1,0,1.2,STONE,c2,'n');m.box(X0,X1,6.2,6.9,0,.95,STONE,c2,'n');pinnacle(m,(X0+X1)/2,.55,16.1,1.5,.5,c2)
            m.box(mid/2-.45,mid/2+.45,16.3,17.25,0,.55,STONE,c2,'n')   # kilid daşı
            for j in range(int(mid/.62)):X=(j+.5)*mid/int(mid/.62);m.box(X-.13,X+.13,16.85,17.25,0,.5,STONE,c2,'n')
            m.sweep([(0,0),(mid,0)],corn(5.8,.7,.5),False,STONE,c2,ends=True);m.sweep([(0,0),(mid,0)],corn(17.2,1.,.8),False,STONE,c2,ends=True)
            u=np.linspace(-1,1,25);g=np.stack([mid/2+u*mid/2,17.9+5.2*(np.cos(u*pi)*.5+.5)**.8+.5],1);G=np.vstack([[(0,17.8),(mid,17.8)],g[::-1]]);h=circ(mid/2,20.1,1.3,18);m.poly(G,[h],'xy',0,STONE,c);m.ring(G,G,-1.,0,STONE,c2);m.poly(G,(),'xy',-1.,STONE,c,flip=True);m.poly(h,(),'xy',-.3,WIN,gl);m.ring(h,h,-.3,0,STONE,c2,flip=True);m.archivolt(h,.3,.15,0,STONE,c2,openb=False)
            m.box(2,mid-2,2.0+3.9,6.15,0,2.6,DARK,'50565a','n')   # giriş örtüyü
        for k in range(4):m.box(1-.3*k,L-1+.3*k,-.2-.2*k-.6,-.0-.2*k,.9,2.2+.4*k,PAVE,'b9b2a2','bn')
    for i in range(4):   # karniz altında dişciklər, pilyastr başlıqları
        if i==f:continue
        a_,b_=P[i],P[(i+1)%4];ctx,L_=m.face(a_,b_,y0);k=int(round(L_/4.4));nd=int(L_/.7)
        with ctx:
            for j in range(nd):X=(j+.5)*L_/nd;m.box(X-.14,X+.14,H-1.15,H-.75,0,.42,STONE,c2,'n')
            for j in range(k+1):X=min(max(j*L_/k,.5),L_-.5);m.box(X-.46,X+.46,H-1.75,H-1.2,0,.34,STONE,c2,'n');m.box(X-.44,X+.44,0,1.2,0,.32,STONE,c2,'nb')
            for j in range(k):X=(j+.5)*L_/k;m.box(X-1.1,X+1.1,12.5,13.05,0,.09,STONE,c2,'n')
    Pn=P[[(f+1)%4,(f+2)%4,(f+3)%4,f]]   # ön üz xaric
    m.sweep(Pn,corn(y0+7.3,.45,.28),False,STONE,c2,ends=True);m.sweep(Pn,corn(y0+H-.8,1.1,.7),False,STONE,c2,ends=True);m.sweep(Pn,[(0,y0+H+.3),(0,y0+H+1.),(-.3,y0+H+1.),(-.3,y0+H+.2)],False,STONE,c2);Pr=P.copy();dn=nrm(P[(f+1)%4]-P[f]);on=np.array([dn[1],-dn[0]])*1.15;Pr[f]=P[f]+on;Pr[(f+1)%4]=P[(f+1)%4]+on;m.poly(Pr,(),'xz',y0+H+.3,TILE,'9a8f86')
    # səhnə qutusu və dam
    d=nrm(b-a);o=np.array([d[1],-d[0]]);mi=(a+b)/2;ctx,L=m.face(a,b,y0+H)
    with ctx:
        m.box(3,L-3,.3,3.,-24,-8,STONE,c,'b');r=[(2.4,3.),(L-2.4,3.),(L/2,6.6)];m.quad((2.4,3,-7.6),(L-2.4,3,-7.6),(L/2,6.6,-9.5),(L/2,6.6,-9.5),TILE,rf);m.quad((L-2.4,3,-7.6),(L-2.4,3,-24.),(L/2,6.6,-24.),(L/2,6.6,-9.5),TILE,rf);m.quad((2.4,3,-24.),(2.4,3,-7.6),(L/2,6.6,-9.5),(L/2,6.6,-24.),TILE,rf)
        m.box(2,L-2,.3,9.5,-42,-24,STONE,c,'b');Q=cw([(2,-42),(L-2,-42),(L-2,-24),(2,-24)]);m.sweep(Q,corn(8.9,.8,.5),True,STONE,c2);m.sweep(Q,[(.4,9.7),(-7.,12.6)],True,TILE,rf);m.box(9,L-9,12.55,12.6,-35,-31,TILE,rf,'b')
        for X in np.arange(4.5,L-3,4.2):
            m.poly(arch(X,2.6,1.3,3.2,6),(),'xy',-23.96,WIN,gl)
    m.hide=[21875];m.solids=[[*(mi+o*s+d*t),9,yb,y0+h] for s,t,h in((8,-7,19),(8,7,19),(20,-7,17),(20,7,17),(33,-6,25),(33,6,25),(42,0,24))];return m
def statue(m,x,y,z,h,c):
    """sadə fiqur (libaslı silüet)"""
    m.box(x-.42,x+.42,y,y+.35,z-.35,z+.35,STONE,c,'bn');y+=.35;h-=.35
    m.lathe([(.36*h/2.4,y),(.30*h/2.4,y+h*.3),(.27*h/2.4,y+h*.55),(.33*h/2.4,y+h*.74),(.15*h/2.4,y+h*.82),(.09*h/2.4,y+h*.84),(.14*h/2.4,y+h*.9),(.12*h/2.4,y+h*.97),(0,y+h)],8,STONE,c,x,z,crease=70,sz=.75)
def nizami():
    """Nizami Gəncəvi muzeyi: göy kaşılı altı loca, heykəllər"""
    m=Mesh('nizami');P=osm(22869);P=cw(ringxz(shapely.Polygon(P).simplify(.8)));yb,yt=base_y(P);f=edge(P,.3,.95);a,b=P[f],P[(f+1)%len(P)];L=np.hypot(*(b-a));y0=yt;c=hexc('dccaa4');c2=hexc('eadfc4');bl=hexc('2a6f95');bl2=hexc('3d93a8');gl=hexc('333e45');LM_=47.;cp=np.array(shapely.Polygon(P).centroid.coords[0]);d=nrm(b-a)
    # bina: qərb hissə muzey (hündür), şərq hissə adi klassik
    o=np.array([d[1],-d[0]]);s_=(P-a)@o;Dp=min(17.,s_.max());H=17.2
    west=(a@A(-1,0))>(b@A(-1,0));X0,X1=(0,LM_) if west else (L-LM_,L)
    ctx,_=m.face(a,b,y0)
    with ctx:
        low=yb-y0
        m.quad((X0,low,0),(X1,low,0),(X1,0,0),(X0,0,0),STONE,'a89a80')
        cn=4.6;n=6;W=(LM_-2*cn)/n
        # birinci mərtəbə: vitrinlər
        for x0,x1 in [(X0,X0+cn)]+[(X0+cn+i*W,X0+cn+(i+1)*W) for i in range(n)]+[(X1-cn,X1)]:
            w=x1-x0;xc=(x0+x1)/2;edge_=w<W-.1 and False;cr=x0==X0 or x1==X1
            m.cell(x0,x1,0,5.0,arch(xc,.15,w-1.9 if not cr else 1.7,4.1,10),depth=.55,m=STONE,c=c,pc=gl,arch=.22,archp=.1,ca=c2,mull=1 if cr else 3,trans=(.6,))
            if cr:
                m.cell(x0,x1,5.0,9.6,rect(xc,6.0,1.5,2.7),depth=.4,m=STONE,c=c,pc=gl,arch=.2,archp=.1,mull=1,ca=c2);m.cell(x0,x1,9.6,13.4,rect(xc,10.4,1.5,2.),depth=.4,m=STONE,c=c,pc=gl,arch=.2,archp=.1,mull=1,ca=c2);m.cell(x0,x1,13.4,H,rect(xc,14.2,1.5,1.8),depth=.4,m=STONE,c=c,pc=gl,arch=.16,archp=.08,mull=1,ca=c2)
            else:   # loca: sivri tağ, göy kaşı fon, heykəl
                h=tudor(xc,5.5,W-1.35,7.4,.62,6);m.cell(x0,x1,5.0,13.4,h,depth=1.7,m=GLAZE,c=bl2*.9,mr=STONE,cr=c2,pane=GLAZE,pc=bl,arch=.32,archp=.14,ma=STONE,ca=c2)
                R=tudor(xc,5.6,W-2.6,6.2,.62,5);m.archivolt(R,.12,.05,-1.7,GOLD,hexc('b9a25a'));m.poly(tudor(xc,5.6,1.3,3.,.7,4),(),'xy',-1.66,WIN,gl)
                m.box(x0+.75,x1-.75,5.3,5.55,-1.7,.3,STONE,c2,'n');statue(m,xc,5.55,-.75,3.7,hexc('d8cdb6'));m.balus([(x0+.8,.12),(x1-.8,.12)],5.55,.8,step=.42,t=.18,c=c2)
                for k in range(2):m.cell(x0+k*W/2,x0+(k+1)*W/2,13.4,H,rect(x0+(k+.5)*W/2,14.2,1.35,1.8),depth=.4,m=STONE,c=c,pc=gl,arch=.14,archp=.07,mull=1,ca=c2)
        for i in range(n+1):X=X0+cn+i*W;m.box(X-.3,X+.3,5.1,13.3,0,.3,STONE,c2,'n');m.box(X-.42,X+.42,12.7,13.5,0,.42,STONE,c2,'n')
        Q=cw([(X0,0),(X1,0),(X1,-Dp),(X0,-Dp)]);
        for yy,h_,p in((4.75,.45,.3),(13.2,.6,.4),(H-.7,1.2,.95)):m.sweep(Q,corn(yy,h_,p),True,STONE,c2)
        m.sweep(Q,[(0,H+.5),(0,H+1.5),(.08,H+1.5),(.08,H+1.7),(-.3,H+1.7),(-.3,H+.4)],True,STONE,c);m.poly(Q,(),'xz',H+.45,TILE,'8d8980')
        for i in range(n+2):
            X=X0+cn/2 if i==0 else X1-cn/2 if i==n+1 else X0+cn+(i-.5)*W;q=tudor(X,H+1.7,2.0,1.6,.8,3);m.poly(q,(),'xy',.05,GLAZE,bl2);m.ring(q,q,-.25,.05,STONE,c2);m.poly(q,(),'xy',-.25,STONE,c2,flip=True)
        # yan və arxa üzlər
        for i in range(4):
            u,v=Q[i],Q[(i+1)%4]
            if abs(u[1])<.1 and abs(v[1])<.1:continue
            m.facade(u,v,0,[(5.,dict(bw=4.4,kind='arch',w=1.8,h=3.6,sill=.6,depth=.35,arch=.16,pc=gl,ca=c2)),(4.6,dict(bw=4.4,w=1.4,h=2.6,sill=1.,depth=.35,arch=.16,pc=gl,ca=c2,mull=1)),(3.8,dict(bw=4.4,w=1.4,h=2.,sill=.8,depth=.35,arch=.14,pc=gl,ca=c2,mull=1)),(H-13.4,dict(bw=4.4,w=1.35,h=1.8,sill=.8,depth=.35,arch=.12,pc=gl,ca=c2,mull=1))],STONE,c,yb=low)
        # şərq qanadı
        E=(LM_,L) if west else (0,L-LM_);q=cw([(E[0],-.6),(E[1],-.6),(E[1],-Dp+1),(E[0],-Dp+1)]);h2=12.6
        for i in range(4):m.facade(q[i],q[(i+1)%4],0,[(4.8,dict(bw=4.6,kind='arch',w=2.4,h=3.9,sill=.2,depth=.4,arch=.2,pc=gl,ca=c2,mull=1,trans=(.65,))),(3.9,dict(bw=4.6,w=1.4,h=2.4,sill=.8,depth=.3,arch=.16,pc=gl,ca=c2,mull=1,hood=1)),(3.9,dict(bw=4.6,w=1.4,h=2.2,sill=.8,depth=.3,arch=.14,pc=gl,ca=c2,mull=1))],STONE,c*.97,yb=low)
        m.sweep(q,corn(4.5,.45,.3),True,STONE,c2);m.sweep(q,corn(h2-.6,1.,.8),True,STONE,c2);m.sweep(q,[(.6,h2+.4),(-5,h2+2.4)],True,TILE,'8b4f3a');m.box(E[0]+5,E[1]-5,h2+2.35,h2+2.4,-Dp+5.9,-5.5,TILE,'8b4f3a','b')
    # heykəl (Nizami abidəsi) meydanda
    x,z=L2(-169,-378);yy=float(D.h(x,z));m.extrude(octa(x,z,5.5,8),yy-1,yy+.6,STONE,'8d8478');m.extrude(octa(x,z,4.2,8),yy+.6,yy+1.2,STONE,'8d8478');m.lathe([(2.2,yy+1.2),(2.0,yy+2),(1.6,yy+2.2),(1.5,yy+7.6),(1.9,yy+8.),(1.9,yy+8.5),(0,yy+8.5)],8,STONE,'7d7468',x,z,flat=True);t=5.6
    m.lathe([(1.05,yy+8.5),(.95,yy+10.2),(.82,yy+11.8),(1.0,yy+12.7),(.5,yy+13.2),(.27,yy+13.3),(.4,yy+13.6),(.46,yy+13.95),(.5,yy+14.2),(.3,yy+14.55),(0,yy+14.6)],12,DARK,hexc('4c4a3f'),x,z,crease=70,sz=.8)
    m.hide=[22869];O=lambda X,Z:a+d*X+o*Z;m.solids=[[*O(X0+LM_*t,Dp/2),Dp*.62,yb,y0+H+1] for t in(.15,.4,.6,.85)]+[[*O(E[0]+(E[1]-E[0])*t,Dp/2),Dp*.6,yb,y0+h2] for t in(.12,.37,.63,.88)];return m
def tezepir():
    """Təzəpir məscidi (1914): böyük günbəz, iki minarə, portal"""
    m=Mesh('tezepir');P=osm(21227);P=cw(ringxz(shapely.Polygon(P).minimum_rotated_rectangle));yb,yt=base_y(P);y0=yt+.8;c=hexc('d6c096');c2=hexc('e5d5b2');gd=hexc('c9a24a');gl=hexc('2f3d44');H=12.5;cc=P.mean(0);e=edge(P,1,0)
    for i in range(4):
        a,b=P[i],P[(i+1)%4];L=np.hypot(*(b-a))
        m.facade(a,b,y0,[(1.4,None),(8.,dict(n=5,kind='tudor',w=2.2,h=6.2,sill=.7,depth=.5,arch=.32,archp=.14,ca=c2,pc=gl,mull=1,trans=(.35,.62))),(H-9.4,dict(n=10,kind='tudor',w=.9,h=1.7,sill=.6,depth=.3,arch=.12,pc=gl,ca=c2))],STONE,c,yb=yb)
        ctx,_=m.face(a,b,y0)
        with ctx:
            for j in range(6):X=min(max(j*L/5,.55),L-.55);m.box(X-.5,X+.5,0,H-.6,0,.35,STONE,c2,'nb');m.box(X-.32,X+.32,1.8,8.6,.35,.42,STONE,c,'nb')
            if i==e:
                with m.at(L/2,0,2.0):portal(m,9.,H+4.2,5.4,12.2,1.9,c2,tiers=6,door=(2.2,4.2));m.box(-4.0,4.0,H+3.2,H+3.8,.12,.18,GOLD,gd,'n')
            else:
                with m.at(L/2,0,.6):m.quad((-3.4,H-2,0),(3.4,H-2,0),(3.4,H+2.0,0),(-3.4,H+2.0,0),STONE,c2);m.box(-3.4,3.4,H-2,H+2.,-1.1,0,STONE,c2,'fb');m.poly(circ(0,H,1.0,16),(),'xy',.03,WIN,gl)
    m.sweep(P,band(y0+1.2,.3,.45),True,STONE,c2);m.sweep(P,corn(y0+H-.8,1.3,.8),True,STONE,c2)
    q=np.vstack([P,P[:1]])
    for a,b in zip(q[:-1],q[1:]):
        ctx,L=m.face(a,b,y0+H+.5)
        with ctx:
            k=int(L/1.15)
            for j in range(k):
                with m.at((j+.5)*L/k,0,-.25):s=tudor(0,0,.82,1.25,.9,3);m.poly(s,(),'xy',.13,STONE,c2);m.ring(s,s,-.13,.13,STONE,c2);m.poly(s,(),'xy',-.13,STONE,c2,flip=True)
    m.poly(P,(),'xz',y0+H+.55,PAVE,'aba08a')
    x,z=L2(-724,-666.4);y=y0+H+.4;o=octa(x,z,9.4,16);dh=5.2
    m.extrude(octa(x,z,10.6,8),y,y+1.4,STONE,c)
    for i in range(16):
        m.facade(o[i],o[(i+1)%16],y+1.4,[(dh-1.4,dict(n=1,kind='tudor',w=1.7,h=2.9,sill=.45,depth=.4,arch=.2,archp=.1,ca=c2,pc=gl,mull=1))],STONE,c);v=o[i];m.lathe([(.28,y+1.4),(.28,y+dh)],6,STONE,c2,v[0],v[1])
    m.sweep(o,corn(y+dh-.4,.9,.6),True,STONE,c2);t=np.linspace(0,1,15);R=9.3*np.interp(t,[0,.08,.2,.35,.5,.65,.8,.92,1],[.97,1.0,1.0,.94,.83,.66,.42,.18,.01]);an=-np.linspace(0,2*pi,65);yy=y+dh+.4+11.2*t;f=1+.012*np.abs(np.cos(an*16));m.grid(np.stack([x+np.outer(np.cos(an)*f,R),np.tile(yy,(65,1)),z+np.outer(np.sin(an)*f,R)],2),STONE,hexc('dfcfa8'),closed=True);m.poly(o,(),'xz',y+dh+.4,STONE,c2)
    m.lathe([(.5,yy[-1]-.4),(.6,yy[-1]+.2),(.2,yy[-1]+.6),(.42,yy[-1]+1.2),(.12,yy[-1]+1.7),(.05,yy[-1]+3.6),(0,yy[-1]+3.7)],10,GOLD,gd,x,z)
    for dz in(-678.3,-656.6):
        v=L2(-712.6,dz);s=2.35;m.extrude(octa(v[0],v[1],s*1.25,8),yb,y0+H+1.4,STONE,c);m.sweep(octa(v[0],v[1],s*1.25,8),corn(y0+H+.8,.8,.5),True,STONE,c2);minaret(m,v[0],v[1],y0+H+1.4,24.,1.75,c2,rings=((.05,.4),(.45,.25),(.72,.25),(.93,.25)),top=.30,capc=None,n=20);
        m.lathe([(1.75*.86*.66*1.13,y0+H+1.4+24-1.848),(1.75*.86*.66*1.25,y0+H+1.4+24-1.7),(1.1,y0+H+1.4+23.),(.45,y0+H+1.4+23.85),(0,y0+H+1.4+24.3)],16,GOLD,gd,v[0],v[1],crease=60);m.solids.append([*v,2.8,yb,y0+H+25])
    m.hide=[21227];m.solids+=[[*cc,16,yb,y0+H+1],[x,z,9.6,y0+H,y0+H+15]];return m
def vagzal():
    """Bakı (Sabunçu) dəmiryol vağzalı, 1926: mavritan üslublu portal, tağlar, qüllələr"""
    m=Mesh('vagzal');P=osm(7665);yb,yt=base_y(P);R=shapely.Polygon(P);f=edge(P,.42,.91);n=len(P);a,b=P[f],P[(f+1)%n];d=nrm(b-a);o=np.array([d[1],-d[0]]);L=np.hypot(*(b-a));y0=float(max(D.h(*a),D.h(*b)))+.4;c=hexc('d8c194');c2=hexc('e8dab8');gl=hexc('323d43');tl=hexc('2f7f8f');DP=38.;H=12.4;yb=min(yb,y0-2)
    ctx,_=m.face(a,b,y0)
    with ctx:
        low=yb-y0;W=15.;S=(L-W)/2;m.quad((0,low,0),(L,low,0),(L,0,0),(0,0,0),STONE,'a99b80')
        for x0,k in((0,3),(L-S,3)):
            for j in range(k):
                B=S/k;u=x0+j*B;m.cell(u,u+B,0,7.4,tudor(u+B/2,.2,B-1.5,6.2,.85,6),depth=1.0,m=STONE,c=c,pc=gl,arch=.32,archp=.14,ca=c2,mull=2,trans=(.5,.72))
                for q in range(3):m.cell(u+q*B/3,u+(q+1)*B/3,7.4,H,tudor(u+(q+.5)*B/3,8.4,.95,2.5,.9,4),depth=.35,m=STONE,c=c,pc=gl,arch=.14,archp=.07,ca=c2)
            for j in range(k+1):X=min(max(x0+j*S/k,.45),L-.45);m.box(X-.4,X+.4,0,H-.5,0,.3,STONE,c2,'nb')
        with m.at(L/2,0,2.4):portal(m,W,H+8.,8.6,15.6,2.6,c2,tiers=7,door=(4.2,6.2));m.box(-W/2+.9,W/2-.9,17.1,18.0,.1,.17,GLAZE,tl,'n')
        for s in(-1,1):   # yan qüllələr
            X=L/2+s*(W/2+1.9);Q=cw(np.array(octa(X,1.2,2.35,8)));m.extrude(Q,low,H+8.6,STONE,c)
            for yy in(5,10,15):m.sweep(Q,band(yy,.3,.15),True,STONE,c2)
            m.sweep(Q,corn(H+7.9,.9,.6),True,STONE,c2)
            for i in range(8):m.facade(Q[i],Q[(i+1)%8],H+8.7,[(3.4,dict(n=1,kind='tudor',w=.95,h=2.4,sill=.3,depth=.25,arch=.12,pc=gl,ca=c2))],STONE,c2)
            m.sweep(Q,corn(H+11.9,.6,.4),True,STONE,c2);m.dome(2.2,H+12.4,3.4,GLAZE,tl,20,9,X,1.2,'bulb');m.lathe([(.06,H+15.7),(.2,H+16.1),(0,H+17.4)],6,GOLD,None,X,1.2)
            # künc günbəzcikləri
            X=L/2+s*(L/2-2.);Q=cw(np.array(octa(X,-2.,1.9,8)));m.extrude(Q,H,H+2.6,STONE,c2);m.dome(1.95,H+2.6,2.6,GLAZE,tl,18,8,X,-2.,'point')
        Q=cw([(0,0),(L,0),(L,-DP),(0,-DP)])
        for yy,h_,p in((7.0,.5,.3),(H-.6,1.1,.75)):m.sweep(Q,corn(yy,h_,p),True,STONE,c2)
        for i in range(4):
            u,v=Q[i],Q[(i+1)%4]
            if abs(u[1])<.1 and abs(v[1])<.1:continue
            m.facade(u,v,0,[(7.4,dict(bw=5.4,kind='tudor',w=3.2,h=5.6,sill=.8,depth=.6,arch=.28,pc=gl,ca=c2,mull=2,trans=(.6,))),(H-7.4,dict(bw=2.7,kind='tudor',w=.95,h=2.5,sill=1.,depth=.3,arch=.12,pc=gl,ca=c2))],STONE,c,yb=low)
        k=int(L/1.2)
        for j in range(k):
            X=(j+.5)*L/k
            if abs(X-L/2)<W/2+4:continue
            with m.at(X,H+.4,-.3):s=tudor(0,0,.85,1.3,.9,3);m.poly(s,(),'xy',.13,STONE,c2);m.ring(s,s,-.13,.13,STONE,c2);m.poly(s,(),'xy',-.13,STONE,c2,flip=True)
        m.poly(Q,(),'xz',H+.54,PAVE,'a59b88');q=cw(np.array(octa(L/2,-19,8.5,16)))
        for i in range(16):m.facade(q[i],q[(i+1)%16],H+.4,[(3.2,dict(n=1,kind='tudor',w=1.4,h=2.,sill=.5,depth=.3,arch=.14,pc=gl,ca=c2))],STONE,c)
        m.sweep(q,corn(H+3.2,.7,.5),True,STONE,c2);m.dome(8.3,H+3.8,6.6,GLAZE,hexc('5d8f95'),40,11,L/2,-19,'point');m.lathe([(.1,H+10.3),(.4,H+10.9),(0,H+13)],8,GOLD,None,L/2,-19)
    # arxada perron zalı
    rest=R.difference(shapely.Polygon([a-d*5-o*5,b+d*5-o*5,b+d*5+o*DP,a-d*5+o*DP]));rest=max(getattr(rest,'geoms',[rest]),key=lambda g:g.area).simplify(1.2);Q=cw(ringxz(rest));m.sweep(Q,[(0,yb),(0,y0)],True,STONE,'a99b80');m.curtain(Q,y0,y0+8.4,4.2,band=.8,rec=.35,fin=4.5,finw=.3,find=.1,cb='d9d3c4',cg='4d606b');m.sweep(Q,[(0,y0+8.4),(1.2,y0+8.4),(1.2,y0+9.1),(0,y0+9.2)],True,WHITE,'dcd8cc');m.poly(Q,(),'xz',y0+9.2,CONC,'aeb0ae')
    m.hide=[7665];mi=(a+b)/2;m.solids=[[*(mi+d*t+o*s),13,yb,y0+H] for t in(-11,11) for s in(12,28)]+[[*(mi+o*s+d*t),14,yb,y0+9] for s in(52,75,100,125) for t in(-10,10)]+[[*(mi+d*t),4,yb,y0+27] for t in(-9,9)];return m
def kukla():
    """Kukla teatrı (1910): açıq fransız intibahı"""
    m=Mesh('kukla');P=osm(22880);P=cw(ringxz(shapely.Polygon(P).simplify(.6)));yb,yt=base_y(P);y0=yt+.6;c=hexc('e4d3b0');c2=hexc('f3ecdc');rf=hexc('6f7f80');gl=hexc('35424a');R=shapely.Polygon(P);n=len(P);H=10.2
    for i in range(n):
        a,b=P[i],P[(i+1)%n];L=np.hypot(*(b-a));ok=L>3.5;m.facade(a,b,y0,[(.8,None),(6.4,dict(bw=4.2,kind='arch',w=2.2,h=5.2,sill=.4,depth=.45,arch=.3,archp=.14,ca=c2,pc=gl,mull=1,trans=(.62,)) if ok else None),(3.,dict(bw=4.2,w=1.3,h=1.4,sill=.7,depth=.3,arch=.14,ca=c2,pc=gl) if ok else None)],STONE,c,yb=yb);ctx,_=m.face(a,b,y0)
        with ctx:
            k=max(1,int(round(L/4.2)))
            for j in range(k+1):
                X=min(max(j*L/k,.4),L-.4)
                if L>3.5:m.box(X-.4,X+.4,0,.9,0,.6,STONE,c2,'nb');m.lathe([(.32,.9),(.27,H-1.6),(.42,H-1.1),(.42,H-.88),(0,H-.88)],8,STONE,c2,X,.3)
    m.sweep(P,band(y0+6.9,.35,.2),True,STONE,c2);m.sweep(P,corn(y0+H-.9,1.2,.9),True,STONE,c2);m.balus(cw(ringxz(R.buffer(-.3))),y0+H+.3,1.,True,STONE,c2,step=.75,t=.26,post=4.2);m.poly(P,(),'xz',y0+H+.35,TILE,'8c8f8b')
    mr=np.array(R.minimum_rotated_rectangle.exterior.coords);cc=np.array(R.centroid.coords[0]);P0=cw(ringxz(R.buffer(-3.5,join_style='mitre').simplify(1.5)));m.sweep(P0,[(0,y0+H+.3),(-.5,y0+H+1.9),(-1.6,y0+H+3.0),(-1.4,y0+H+3.05),(-1.4,y0+H+3.3),(-2.2,y0+H+3.3)],True,TILE,rf);flat(m,shapely.Polygon(P0).buffer(-2.15,join_style='mitre'),y0+H+3.28,TILE,rf)
    for v in P:   # künclərdə güldanlar
        q=v+(cc-v)/np.hypot(*(cc-v))*.7;m.box(q[0]-.55,q[0]+.55,y0+H+.3,y0+H+1.6,q[1]-.55,q[1]+.55,STONE,c2,'b');m.lathe([(.2,y0+H+1.6),(.18,y0+H+1.85),(.5,y0+H+2.4),(.42,y0+H+2.7),(.52,y0+H+2.8),(.15,y0+H+3.),(0,y0+H+3.3)],10,STONE,c2,*q,crease=50)
    # uzun üzlərdə attik frontonu və künc taxçalarında heykəllər
    E=sorted(range(n),key=lambda i:-np.hypot(*(P[(i+1)%n]-P[i])))[:2]
    for i in E:
        ctx,L=m.face(P[i],P[(i+1)%n],y0)
        with ctx:
            X=L/2;u=np.linspace(0,pi,15);g=np.vstack([[(X-5,H+.2),(X+5,H+.2),(X+5,H+1.5)],np.stack([X+3.6*np.cos(u),H+1.5+2.0*np.sin(u)],1),[(X-5,H+1.5)]]);h=circ(X,H+1.9,.75,14);m.poly(g,[h],'xy',.15,STONE,c2);m.ring(g,g,-.6,.15,STONE,c2);m.poly(g,(),'xy',-.6,STONE,c2,flip=True);m.poly(h,(),'xy',-.1,GLASS,gl);m.ring(h,h,-.1,.15,STONE,c2,flip=True)
            for X in(2.1,L-2.1):statue(m,X,.8,.75,2.6,hexc('cfc6b4'))
    m.solids+=[[*cc,13,yb,y0+H+4]];m.hide=[22880];return m
