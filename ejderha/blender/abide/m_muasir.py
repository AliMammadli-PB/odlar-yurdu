# müasir hündürlər: Crescent (aypara) oteli, Crescent City qülləsi, Port Baku qüllələri, JW Marriott Absheron, Hilton, Four Seasons
from lib import *
L2=lambda x,z:np.array([x-1396.,z-196.])
osm=lambda i:cw(D.R[i][0])
def flat(m,g,y,mm,c):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon' and q.area>1:m.poly(ringxz(q),[np.array(h.coords)[:-1] for h in q.interiors],'xz',y,mm,c)
def crescent():
    """tərs aypara: buynuzları suya söykənən tağ-otel, 166 m"""
    m=Mesh('aypara');P=D.G(D.LM['aypara']);c=P.mean(0);d=nrm(P[0]-P[3]);o=np.array([-d[1],d[0]]);y0=1.2;H=166.;hd=15.2
    gl=hexc('5d7a8c');wh=hexc('d9d6cc');go=hexc('c9b083')
    oc,orx,ory=66.,87.,100.;ic,irx,iry=28.,53.,60.
    xo=lambda y:orx*math.sqrt(max(0,1-((y-oc)/ory)**2));xi=lambda y:irx*math.sqrt(max(0,1-((y-ic)/iry)**2)) if y<ic+iry else 0.
    fh=4.15;ys=list(np.arange(0,H-3,fh));
    while ys[-1]<H-.05:ys.append(min(H,ys[-1]+max(.5,(H-ys[-1])*.5)) if H-ys[-1]>.6 else H)
    ys=sorted(set([round(y,3) for y in ys]+[ic+iry]))
    with m.at(c[0],y0,c[1],math.atan2(o[0],o[1])):
        for sd in(0,1):
            with m.at(rot=pi*sd):
                for a,b in zip(ys[:-1],ys[1:]):
                    A_=[(-xo(a),-xi(a),-xo(b),-xi(b)),(xi(a),xo(a),xi(b),xo(b))] if b<=ic+iry+.01 else [(-xo(a),xo(a),-xo(b),xo(b))]
                    bd=min(.85,(b-a)*.3)
                    for l0,r0,l1,r1 in A_:
                        f=bd/(b-a);lm,rm=l0+(l1-l0)*f,r0+(r1-r0)*f;n=max(1,int((max(r0,r1)-min(l0,l1))/22));t=np.linspace(0,1,n+1);z=hd+.0
                        for u,v in zip(t[:-1],t[1:]):
                            q=lambda l,r,s:l+(r-l)*s
                            m.quad((q(lm,rm,u),a+bd,z-.3),(q(lm,rm,v),a+bd,z-.3),(q(l1,r1,v),b,z-.3),(q(l1,r1,u),b,z-.3),GLASS,gl*(1+.08*sin(a*2+u*9)))
                            m.quad((q(l0,r0,u),a,z),(q(l0,r0,v),a,z),(q(lm,rm,v),a+bd,z),(q(lm,rm,u),a+bd,z),WHITE,wh)
                            m.quad((q(lm,rm,u),a+bd,z),(q(lm,rm,v),a+bd,z),(q(lm,rm,v),a+bd,z-.3),(q(lm,rm,u),a+bd,z-.3),WHITE,wh);m.quad((q(l0,r0,u),a,z-.3),(q(l0,r0,v),a,z-.3),(q(l0,r0,v),a,z),(q(l0,r0,u),a,z),WHITE,wh)
                # şaquli bölgülər (hər ~8.7 m)
                for X in np.arange(-78.3,79,8.7):
                    ta=oc+ory*math.sqrt(max(0,1-(X/orx)**2));lo=oc-ory*math.sqrt(max(0,1-(X/orx)**2)) if abs(X)>xo(0) else 0;lo=max(lo,ic+iry*math.sqrt(max(0,1-(X/irx)**2)) if abs(X)<irx else 0)
                    if abs(X)<irx and X**2<irx**2 and lo<1:lo=0
                    m.box(X-.22,X+.22,max(lo,0)+.4,ta-.8,hd-.3,hd+.35,WHITE,wh,'bnt')
        # aypara çərçivəsi (xarici və daxili kənar), yan səth
        def rim(cy,rx,ry,out,w,n):
            a0=math.asin(max(-1,-cy/ry));a=np.linspace(a0,pi-a0,n+1);p=np.stack([rx*np.cos(a),cy+ry*np.sin(a)],1);nn=nrm(np.stack([np.cos(a)/rx,np.sin(a)/ry],1))*out;q=p+nn*.0;r=p-nn*w;S=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
            zz=[(-hd-.9),(-hd*.45),(hd*.45),(hd+.9)]
            for (za,zb,mt,cl) in((zz[0],zz[1],WHITE,wh),(zz[1],zz[2],GLASS,gl*.9),(zz[2],zz[3],WHITE,wh)):
                e=0;g=np.stack([np.c_[(p+nn*e)[:,0],(p+nn*e)[:,1],np.full(n+1,z)] for z in(za,zb)],1);m.grid(g,mt,cl,flip=(out<0),N=np.repeat(np.c_[nn,np.zeros(n+1)][:,None],2,1),u=np.stack([S,S],1))
            for s_ in(1,-1):
                g=np.stack([np.c_[q,np.full(n+1,s_*(hd+.9))],np.c_[r,np.full(n+1,s_*(hd+.9))]],1);m.grid(g,WHITE,wh*1.03,flip=(s_*out<0),smooth=False);g=np.stack([np.c_[r,np.full(n+1,s_*(hd+.9))],np.c_[r,np.full(n+1,s_*(hd-.4))]],1);m.grid(g,WHITE,wh,flip=(s_*out<0),N=np.repeat(np.c_[-nn,np.zeros(n+1)][:,None],2,1))
                for k in range(0,n+1):   # yan qabırğa (mərtəbə izləri)
                    pass
            for k in range(1,n):
                t=np.array([-nn[k,1],nn[k,0]])*.25;P_=p[k]-nn[k]*.5;Q_=p[k]+nn[k]*.05
                v=[(*(Q_-t),-hd*.45),(*(Q_+t),-hd*.45),(*(Q_+t),hd*.45),(*(Q_-t),hd*.45)];m.quad(*v,WHITE,wh)
        rim(oc,orx,ory,1,2.6,64);rim(ic,irx,iry,-1,2.6,40)
        # buynuzların dayağı və podium
        for s in(-1,1):m.box(s*57-13,s*57+13,-5,1.2,-hd-4,hd+4,CONC,'b9b5aa','b')
        m.extrude([(-70,-24),(70,-24),(84,0),(70,24),(-70,24),(-84,0)],-5,.6,PAVE,'b5ae9f')
        p=cw([(-36,-13),(36,-13),(40,0),(36,13),(-36,13),(-40,0)]);m.curtain(p,.6,9.6,4.5,band=.8,rec=.4,fin=4,find=.1,cb=wh,cg=gl);m.sweep(p,[(0,9.6),(2.2,9.6),(2.2,10.2),(0,10.3)],True,WHITE,wh);m.poly(p,(),'xz',10.2,WHITE,wh*.9)
        m.box(-1.2,1.2,H-1,H+1.4,-hd,hd,WHITE,wh,'b')
    R=lambda x,z=0:c+d*x+o*z
    for s in(-1,1):
        for x,a,b in((58,-3,40),(67,30,75),(64,70,115)):m.solids.append([*R(s*x),16,a,b])
    for x in(-45,-22,0,22,45):m.solids.append([*R(x),17,92+abs(x)*-.15,164-abs(x)*.55])
    m.hide=D.inside(shapely.Polygon(P),.4);m.info['front']=math.atan2(o[0],o[1]);m.info['aod']=25.;return m
def citytower():
    """Crescent City: aşağıda dar, yuxarıda genişlənən məşəl forması, təpəsi çökük"""
    m=Mesh('crescentcity');i=21993;P=osm(i);c=np.array(shapely.Polygon(P).centroid.coords[0]);q=P-c;y0=float(D.h(*c))-.5;H=210.;ax=nrm(A(.78,-.62));gl=hexc('5b7788');wh=hexc('dcdad3')
    # künclər yumşaldılmış plan
    q=smoothp(q,2);q=resample(q,3.0);n=len(q);R=np.abs(q@ax).max();nn=nrm(np.roll(q,-1,0)-np.roll(q,1,0));nn=np.stack([-nn[:,1],nn[:,0]],1)
    sc=lambda v:.70+.10*np.clip(1-v*9,0,1)**2+.36*v**1.5
    top=H-24*np.clip(1-(np.abs(q@ax)/R/.80)**2.2,0,1)
    F=48;ys=np.linspace(0,1,F+1)
    def row(v,e=0.):
        yb=v*H;y=np.where(yb<140,yb,140+(yb-140)*(top-140)/(H-140));p=q*sc(v)+nn*e+c;return np.c_[p[:,0],y0+y,p[:,1]]
    cl=lambda a:np.vstack([a,a[:1]]);U=np.r_[0,np.cumsum(np.hypot(*(np.roll(q,-1,0)-q).T))]
    for k in range(F):
        a,b=ys[k],ys[k+1];mid=a+(b-a)*.24;rec=(k%12==11)   # hər 12 mərtəbədən bir texniki zolaq
        m.grid(np.stack([cl(row(mid,-.25)),cl(row(b,-.25))],1),GLASS if not rec else DARK,gl*(1+.07*sin(k*2.1)) if not rec else hexc('4a5154'),closed=True,u=np.stack([U,U],1))
        for u,v in(((a,-.25),(a,.05)),((a,.05),(mid,.05)),((mid,.05),(mid,-.25))):m.grid(np.stack([cl(row(*u)),cl(row(*v))],1),WHITE,wh,closed=True,u=np.stack([U,U],1),N=None if u[1]==v[1] else np.tile([0,-1. if u[1]<0 else 1.,0],(n+1,2,1)))
    for j in range(0,n,2):   # məşəl qabırğaları
        t=nrm(np.roll(q,-1,0)[j]-q[j]);E=[];
        for v in np.linspace(0,1,17):p=row(v,.05)[j];e=row(v,.75)[j];w=np.array([t[0],0,t[1]])*.14;E.append([p-w,e-w,e+w,p+w])
        E=np.array(E)
        for a,b in((0,1),(1,2),(2,3)):m.grid(np.stack([E[:,a],E[:,b]],0),WHITE,wh*1.03,smooth=False)
    # taxça dam
    r=row(1,-.25);r2=r.copy();r2[:,1]-=3.5;ct=r2.mean(0)
    m.grid(np.stack([cl(row(1,.05)),cl(row(1,-1.0))],1),WHITE,wh,closed=True,smooth=False);rr=row(1,-1.);r3=rr.copy();r3[:,1]-=3.5;m.grid(np.stack([cl(rr),cl(r3)],1),WHITE,wh,closed=True,smooth=False)
    # dam səthi: ax boyunca zolaqlar
    s_=r3[:,[0,2]]@np.array([-ax[1],ax[0]]);o=np.argsort(r3[:,[0,2]]@ax);
    T=Delaun(r3[:,[0,2]],shapely.Polygon(r3[:,[0,2]]));m.add(r3,T,CONC,'9fa0a0')
    p=cw(P+0);b=base_y(P)[0];lob=cw(ringxz(shapely.Polygon(P).buffer(3)));m.sweep(lob,[(0,b),(0,y0+7.5),(1.6,y0+7.6),(1.6,y0+8.3),(-.5,y0+8.42)],True,WHITE,wh);m.poly(lob,(),'xz',y0+8.4,WHITE,wh*.9)
    ctx=lob
    q2=np.vstack([lob,lob[:1]])
    for a,b_ in zip(q2[:-1],q2[1:]):
        cx,L=m.face(a,b_,y0)
        if L<2:continue
        with cx:m.quad((.6,.3,.03),(L-.6,.3,.03),(L-.6,6.6,.03),(.6,6.6,.03),GLASS,gl*.8)
    m.hide=D.inside(shapely.Polygon(P).buffer(2),.5);m.solids=[[*c,18*s,y0+a*H,y0+b*H] for a,b,s in((0,.3,.95),(.3,.6,1.0),(.6,.8,1.15),(.8,.97,1.3))];m.info['aod']=25.;return m
def Delaun(p,poly):
    from scipy.spatial import Delaunay
    T=Delaunay(p).simplices;ce=p[T].mean(1);T=T[shapely.contains_xy(poly,ce[:,0],ce[:,1])];a,b,c=p[T[:,0]],p[T[:,1]],p[T[:,2]];f=((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])>0;T[f]=T[f][:,::-1];return T
def portbaku():
    """Port Baku qüllələri: üçkünc yelkən planlı iki göy şüşə qüllə"""
    m=Mesh('portbaku');gl=hexc('4d7391');wh=hexc('dfe1e0')
    for i,H,drop in((17766,80.,9.),(17800,120.,13.)):
        P=osm(i);R=shapely.Polygon(P);c=np.array(R.centroid.coords[0]);p=cw(resample(smoothp(ringxz(R.simplify(.8)),2),3.6));yb,yt=base_y(p);y0=yt;m.sweep(p,[(0,yb),(0,y0)],True,STONE,'b9b3a6',smooth=40)
        # meyilli tac: çıxıntı künc yuxarı
        far=p[np.argmax(np.hypot(*(p-c).T))];ax=nrm(far-c);pr=(p-c)@ax;tt=(pr-pr.min())/np.ptp(pr);F=int(round((H-drop)/4.));y1=y0+(H-drop)
        m.curtain(p,y0,y0+9,4.5,band=.7,rec=.5,fin=3.6,find=.0,cb='c8c4b8',cg=gl*.7,smooth=40)
        m.curtain(p,y0+9,y1,4.,band=.55,rec=.22,fin=3.6,finw=.12,find=.16,cb=wh,cg=gl,cf=wh,smooth=40)
        cl=lambda a:np.vstack([a,a[:1]]);yo=y1+2+(drop-2)*tt**1.3;d=nrm(np.roll(p,-1,0)-np.roll(p,1,0));o=np.stack([-d[:,1],d[:,0]],1);w=lambda e,y:cl(np.c_[p[:,0]+o[:,0]*e,np.broadcast_to(y,len(p)),p[:,1]+o[:,1]*e])
        m.grid(np.stack([w(-.22,y1),w(-.22,yo)],1),GLASS,gl*1.1,closed=True);m.grid(np.stack([w(-.22,yo),w(.25,yo),],1),WHITE,wh,closed=True,smooth=False);m.grid(np.stack([w(.25,yo),w(.25,yo+.7)],1),WHITE,wh,closed=True);m.grid(np.stack([w(.25,yo+.7),w(-.6,yo+.7)],1),WHITE,wh,closed=True,smooth=False);m.grid(np.stack([w(-.6,yo+.7),w(-.6,y1+.2)],1),GLASS,gl*.8,closed=True)
        m.poly(p,(),'xz',y1+.3,CONC,'a5a7a6');m.extrude(cw(ringxz(R.buffer(-9))),y1+.3,y1+4.6,WHITE,wh*.85)
        # üç künc boyunca ağ şaquli zolaq
        g=R.simplify(3);
        for v in np.array(g.exterior.coords)[:-1]:
            k=np.argmin(np.hypot(*(p-v).T));a,b=p[k-1],p[(k+1)%len(p)]
            t=nrm(b-a);oo=np.array([-t[1],t[0]])
            with m.at(p[k][0],0,p[k][1],math.atan2(oo[0],oo[1])):m.box(-.45,.45,y0+9,float(yo[k])+.7,-.3,.45,WHITE,wh,'b')
        m.solids.append([*c,min(22.,math.sqrt(R.area/pi)*.95),yb,y1+4]);m.hide.append(i)
    m.info['aod']=25.;return m
def marriott():
    """JW Marriott Absheron: yumru uclu yüksək plitə"""
    m=Mesh('marriott');P=osm(21998);R=shapely.Polygon(P);c=np.array(R.centroid.coords[0]);yb,yt=base_y(P);st=hexc('d5c6a8');gl=hexc('4f6878');wh=hexc('e4e0d4')
    ax=nrm(A(.40,.916)) ;p=cw(resample(P,3.4));y0=yt;n=len(p)
    mr=R.minimum_rotated_rectangle;e=np.array(mr.exterior.coords);k=np.argmax([np.hypot(*(e[i+1]-e[i])) for i in range(4)]);ax=nrm(e[k+1]-e[k]);sx=np.array([-ax[1],ax[0]])
    m.sweep(p,[(0,yb),(0,y0+.6)],True,STONE,st,smooth=35);m.curtain(p,y0+.6,y0+11.4,5.4,band=1.0,rec=.6,fin=3.4,finw=.5,find=.05,cb=st,cg=gl*.8,mb=STONE,mf=STONE,cf=st,smooth=35)
    m.sweep(p,[(0,y0+11.4),(1.4,y0+11.5),(1.4,y0+12.1),(0,y0+12.2)],True,STONE,wh,smooth=35);m.poly(p,(),'xz',y0+12.1,PAVE,'aaa79f') 
    q=cw(resample(ringxz(R.buffer(-1.2)),3.4));m.curtain(q,y0+12.2,y0+72.6,3.55,band=1.15,rec=.35,fin=3.4,finw=.45,find=.06,cb=st,cg=gl,mb=STONE,mf=STONE,cf=wh,smooth=35)
    m.sweep(q,[(0,y0+72.6),(1.1,y0+72.7),(1.1,y0+73.4),(-.4,y0+73.5)],True,STONE,wh,smooth=35);m.poly(q,(),'xz',y0+73.4,PAVE,'aaa79f')
    L=max(np.hypot(*(e[i+1]-e[i])) for i in range(4));W=min(np.hypot(*(e[1]-e[0])),np.hypot(*(e[2]-e[1])));core=shapely.Polygon([c+ax*a*L*.33+sx*b*W*.36 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]).intersection(R.buffer(-3));co=cw(resample(ringxz(core),3.6))
    m.curtain(co,y0+73.4,y0+82,4.3,band=.8,rec=.3,fin=3.6,find=.1,cb=wh,cg=gl);m.sweep(co,[(0,y0+82),(2.4,y0+82.6),(2.4,y0+83.3),(0,y0+83.6)],True,WHITE,wh);m.poly(co,(),'xz',y0+83.6,CONC,'b5b3ad')
    m.hide=[21998];m.solids=[[*(c+ax*t*L*.27),W*.5,yb,y0+82] for t in(-1,0,1)];return m
def hilton():
    """Hilton Baku: 25 mərtəbəli plitə, damda fırlanan disk (360 Bar)"""
    m=Mesh('hilton');i=21950;P=cw(ringxz(shapely.Polygon(D.R[i][0]).minimum_rotated_rectangle));R=shapely.Polygon(D.R[i][0]);P=osm(i);yb,yt=base_y(P);y0=yt;c=np.array(R.centroid.coords[0]);st=hexc('d9ccb2');wh=hexc('e9e5da');gl=hexc('466a84');H=92.
    m.sweep(P,[(0,yb),(0,y0+.5)],True,STONE,st);m.curtain(P,y0+.5,y0+10.5,5.,band=1.2,rec=.5,fin=4,finw=.7,find=.1,cb=st,mb=STONE,mf=STONE,cf=st,cg=gl*.7);m.sweep(P,corn(y0+10.2,.9,.6),True,STONE,wh)
    q=np.vstack([P,P[:1]]);n=23;fh=(H-11)/n
    for a,b in zip(q[:-1],q[1:]):
        ctx,L=m.face(a,b,y0+11)
        with ctx:
            if L<3:m.quad((0,0,0),(L,0,0),(L,H-11,0),(0,H-11,0),STONE,st);continue
            k=max(2,int(round(L/3.7)));B=L/k;gs=max(1,int(k*.34)) if L>30 else 0;g0=(k-gs)//2
            for j in range(k):
                x0=j*B
                if gs and g0<=j<g0+gs:   # mərkəzi şüşə zolaq
                    m.quad((x0,0,.5),(x0+B,0,.5),(x0+B,H-11,.5),(x0,H-11,.5),GLASS,gl)
                    m.box(x0-.08,x0+.08,0,H-11,.5,.8,WHITE,wh,'bnt')
                    continue
                for f in range(n):
                    y=f*fh;m.cell(x0,x0+B,y,y+fh,rect(x0+B/2,y+.85,B-1.15,fh-1.15),depth=.3,m=STONE,c=st,pane=WIN,pc=hexc('35505f'))
            if gs:
                X0,X1=g0*B,(g0+gs)*B;m.box(X0-.7,X0,0,H-10,0,.9,STONE,wh,'bn');m.box(X1,X1+.7,0,H-10,0,.9,STONE,wh,'bn')
                for f in range(n):m.box(X0,X1,f*fh,f*fh+.6,.5,.62,WHITE,wh*.92,'nlr')
    yt=y0+H;m.sweep(P,[(0,yt),(.9,yt+.1),(.9,yt+1.1),(-.4,yt+1.1),(-.4,yt)],True,STONE,wh);m.poly(P,(),'xz',yt+.05,PAVE,'a9a69c')
    m.lathe([(8,yt),(8,yt+3.2),(12.6,yt+4.2),(12.9,yt+4.7),(12.5,yt+4.7)],40,WHITE,wh,*c);m.lathe([(12.6,yt+4.7),(12.6,yt+8.0)],40,GLASS,gl*.9,*c);m.lathe([(12.6,yt+8),(13.6,yt+8.1),(13.6,yt+8.8),(9,yt+9.8),(4,yt+10.4),(4,yt+12.5),(3.6,yt+13),(0,yt+13.2)],40,WHITE,wh,*c)
    for k in range(40):
        a=2*pi*k/40
        with m.at(c[0]+sin(a)*12.6,yt+4.7,c[1]+cos(a)*12.6,a):m.box(-.07,.07,0,3.3,0,.12,WHITE,wh,'bnt')
    m.lathe([(.25,yt+13),(.08,yt+22),(0,yt+22.1)],6,DARK,'c8c8c8',*c)
    # girişin yarımdairəvi örtüyü
    e=osm(21949);ce=e.mean(0);yy=float(D.h(*ce));m.extrude(e,yy+4.6,yy+5.5,WHITE,wh,bot=True)
    for v in e[::3]:v=v+(ce-v)*.12;m.lathe([(.28,yy-1),(.28,yy+4.6)],10,WHITE,wh,v[0],v[1])
    for j in range(len(e)):
        pass
    mr=np.array(R.minimum_rotated_rectangle.exterior.coords);k=np.argmax([np.hypot(*(mr[j+1]-mr[j])) for j in range(4)]);ax=nrm(mr[k+1]-mr[k]);L=np.hypot(*(mr[k+1]-mr[k]));m.solids=[[*(c+ax*t*L*.36),11,yb,yt+2] for t in(-1,0,1)]+[[*c,13,yt,yt+12]];m.hide=[21950,21949];return m
def fourseasons():
    """Four Seasons: boz-ar əhəngdaşı, mansard dam, yumru künclər"""
    m=Mesh('fourseasons');P=osm(23556);R=shapely.Polygon(P);yb,yt=base_y(P);y0=yt;st=hexc('dccba8');w2=hexc('e6d9bd');rf=hexc('5f666b');c=np.array(R.centroid.coords[0]);n=len(P)
    P=cw(ringxz(R.simplify(.35)));n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];L=np.hypot(*(b-a));k=max(1,int(round(L/4.4)))
        S=dict(n=k,w=1.5,depth=.35,mull=1,trans=(.68,))
        rows=[(5.6,dict(S,kind='arch',w=2.3,h=4.5,sill=.35,arch=.25,archp=.1,kw=dict(n=8)) if L>2.6 else None),(4.2,dict(S,h=2.7,sill=.7,arch=.18,archp=.09) if L>2.2 else None),(4.4,dict(S,h=3.0,sill=.45,arch=.2,archp=.1,hood=2,sillb=True) if L>2.6 else (dict(S,h=3.,sill=.45) if L>2.2 else None)),(4.0,dict(S,h=2.6,sill=.55,arch=.16,archp=.08,hood=1) if L>2.6 else (dict(S,h=2.6,sill=.55) if L>2.2 else None)),(3.8,dict(S,h=2.4,sill=.6,arch=.14,archp=.07) if L>2.2 else None),(3.4,dict(S,h=2.0,sill=.6,arch=.12,archp=.06,kind='arch',kw=dict(n=6)) if L>2.2 else None)]
        m.facade(a,b,y0,rows,STONE,st,yb=yb)
        if L>8:
            ctx,_=m.face(a,b,y0)
            with ctx:
                for j in range(k+1):   # pilyastrlar yuxarı mərtəbələrdə
                    X=min(max(j*L/k,.4),L-.4);m.box(X-.36,X+.36,10.2,21.6,0,.22,STONE,w2,'nb');m.box(X-.46,X+.46,21.0,21.9,0,.32,STONE,w2,'n')
                for j in range(1,k-1,3):   # balkonlar
                    X=(j+.5)*L/k;m.box(X-1.5,X+1.5,9.95,10.2,0,1.0,STONE,w2,'n')
                    for u,v in(((X-1.45,.95),(X+1.45,.95)),):m.box(u[0],v[0],11.0,11.12,.88,.98,DARK,'2c2e30');[m.box(u[0]+t*(v[0]-u[0])/14-.02,u[0]+t*(v[0]-u[0])/14+.02,10.2,11.0,.9,.95,DARK,'2c2e30','btn') for t in range(15)]
    for yy,h,p in((5.35,.45,.3),(9.75,.5,.4),(21.75,.6,.45)):m.sweep(P,corn(y0+yy,h,p),True,STONE,w2)
    yc=y0+25.4;m.sweep(P,corn(yc-.7,1.3,.95),True,STONE,w2)
    q=np.vstack([P,P[:1]])
    for a,b in zip(q[:-1],q[1:]):
        cx,L=m.face(a,b,yc-.35)
        with cx:[m.box(X-.12,X+.12,-.25,.3,.1,.62,STONE,w2,'nt') for X in np.arange(.4,L,.95)]
    m.balus(cw(ringxz(R.simplify(.35).buffer(-.35,join_style='mitre'))),yc+.6,1.0,True,STONE,w2,step=.8,post=4.4)
    # mansard: iki maillik, çardaq pəncərələri
    b0=R.simplify(.35).buffer(-1.4,join_style='mitre');P0=cw(ringxz(b0));prof=[(0,yc+.5),(-.35,yc+2.2),(-1.0,yc+4.2),(-1.9,yc+5.9)];m.sweep(P0,prof,True,TILE,rf);m.sweep(P0,[(-1.9,yc+5.9),(-1.65,yc+5.95),(-1.65,yc+6.25),(-2.1,yc+6.3)],True,DARK,rf*.9);top=b0.buffer(-2.08,join_style='mitre');flat(m,top,yc+6.28,CONC,'9a9c9b');flat(m,R.simplify(.35).buffer(.2),yc+.56,STONE,w2*.9);[m.extrude(cw(ringxz(shapely.box(c[0]+u-3,c[1]+v-2,c[0]+u+3,c[1]+v+2))),yc+6.2,yc+8.4,CONC,'b0b0ac') for u,v in((-4,10),(2,-12),(6,22))]
    q=np.vstack([P0,P0[:1]])
    for a,b in zip(q[:-1],q[1:]):
        cx,L=m.face(a,b,yc)
        if L<5:continue
        with cx:
            k=max(1,int(round(L/4.4)))
            for j in range(k):
                X=(j+.5)*L/k;m.poly(arch(X,1.2,1.25,2.3,6),(),'xy',.02,WIN);f=arch(X,1.2,1.25,2.3,6);F=arch(X,.6,1.95,3.3,6);m.poly(F,[f],'xy',.12,STONE,w2);m.ring(F,F,-1.6,.12,DARK,rf);m.ring(f,f,.02,.12,STONE,w2,flip=True)
    # künc qübbəsi (cənub-şərq yumru künc)
    k=np.argmax(P@nrm(A(.55,.83)));v=P[k]+(c-P[k])*.075;m.lathe([(4.6,yc-.6),(4.6,yc+3.4),(4.95,yc+3.5),(4.95,yc+4.0),(4.5,yc+4.1)],24,STONE,w2,*v,crease=20);m.dome(4.4,yc+4.1,5.2,TILE,rf,24,9,*v,kind='round');m.lathe([(.9,yc+9),(.9,yc+10.6),(1.15,yc+10.7),(0,yc+12.4),],10,DARK,rf,*v,crease=20);m.lathe([(.08,yc+12.3),(0,yc+15.2)],5,GOLD,None,*v)
    for a_ in np.linspace(0,2*pi,9)[:-1]:
        with m.at(v[0]+sin(a_)*4.6,yc+.4,v[1]+cos(a_)*4.6,a_):m.poly(arch(0,0,1.3,2.5,6),(),'xy',.03,WIN)
    # giriş örtüyü şərq üzündə
    m.hide=[23556];mr=np.array(R.minimum_rotated_rectangle.exterior.coords);k=np.argmax([np.hypot(*(mr[j+1]-mr[j])) for j in range(4)]);ax=nrm(mr[k+1]-mr[k]);L=np.hypot(*(mr[k+1]-mr[k]));W=min(np.hypot(*(mr[1]-mr[0])),np.hypot(*(mr[2]-mr[1])));m.solids=[[*(c+ax*t*L*.33),W*.46,yb,yc+7] for t in(-1,0,1)];return m
def ritz():
    """The Ritz-Carlton (keçmiş Trump Tower): 33 mərtəbəli yelkən"""
    m=Mesh('ritz');P=osm(14041);yb,yt=base_y(P);y0=yt+.3;c=P.mean(0);R=shapely.Polygon(P).minimum_rotated_rectangle;c=np.array(R.centroid.coords[0]);e=np.array(R.exterior.coords);k=int(np.argmax([np.hypot(*(e[i+1]-e[i])) for i in range(2)]));ax=nrm(e[k+1]-e[k]);o=np.array([-ax[1],ax[0]])
    if o[1]<0:ax,o=-ax,-o
    wh=hexc('e2e4e4');gl=hexc('6d8a9c');st=hexc('cfc6b4');H=130.;PH=13.
    # podium + iki aşağı qanad
    for i,h in((14041,PH),(14040,8.),(14039,7.)):
        q=osm(i);b_,_=base_y(q);m.sweep(q,[(0,b_),(0,y0)],True,STONE,st);m.curtain(q,y0,y0+h,h/round(h/4.4),band=.9,rec=.35,fin=3.6,finw=.3,find=.12,cb=st,mb=STONE,mf=STONE,cf=st,cg=gl*.7);m.sweep(q,[(0,y0+h),(.7,y0+h+.05),(.7,y0+h+.9),(-.3,y0+h+.9),(-.3,y0+h)],True,WHITE,wh);m.poly(q,(),'xz',y0+h+.02,PAVE,'a9a79f')
    n=22;t=np.linspace(-1,1,n+1);F=31;fh=(H-6-PH)/F
    def sec(y,e=0.):   # plan kəsiyi: iki qövs arasında linza, sol kənar yuxarıda sağa əyilir (yelkən)
        v=np.clip((y-PH)/(H-PH),0,1);xl=-26+33*v**2.3;xr=25.5-2.5*v**2;w=(xr-xl)/2;xc=(xr+xl)/2;d=11.5*(1-.45*v**1.5);x=xc+(w+e*.3)*np.sin(t*pi/2);z=(d*np.cos(t*pi/2)**.85)+e
        f=np.c_[x,np.full(n+1,y),z];b=np.c_[x[::-1],np.full(n+1,y),-z[::-1]*.72];return np.vstack([f,b[1:-1],f[:1]])
    with m.at(c[0],y0,c[1],math.atan2(o[0],o[1])):
        ys=[PH+i*fh for i in range(F+1)]
        S0=sec(PH);U=np.r_[0,np.cumsum(np.hypot(*np.diff(S0[:,[0,2]],axis=0).T))];U=np.stack([U,U],1)
        for i in range(F):
            a,b=ys[i],ys[i+1];mid=a+fh*.24
            m.grid(np.stack([sec(mid,-.25),sec(b,-.25)],1),GLASS,gl*(1+.06*sin(i*1.7)),closed=True,u=U);m.grid(np.stack([sec(a,.05),sec(mid,.05)],1),WHITE,wh,closed=True,u=U);m.grid(np.stack([sec(mid,.05),sec(mid,-.25)],1),WHITE,wh,closed=True,smooth=False);m.grid(np.stack([sec(a,-.25),sec(a,.05)],1),WHITE,wh,closed=True,smooth=False)
        # şaquli qabırğalar və kənar zolaqlar
        Y=np.linspace(PH,H-6,24)
        for j in range(0,2*n,2):
            ed=j in(0,n);w=.55 if ed else .11;dp=.9 if ed else .35;E=[]
            for y in Y:
                p=sec(y,.0)[j];r=sec(y,0)[[j-1 if j else 2*n-1,j+1]];tt=nrm((r[1]-r[0])[[0,2]]);nn=np.array([-tt[1],tt[0]]);T=np.array([tt[0],0,tt[1]])*w;N=np.array([nn[0],0,nn[1]]);E.append([p-T-N*.2,p-T+N*dp,p+T+N*dp,p+T-N*.2])
            E=np.array(E)
            for a,b in((0,1),(1,2),(2,3)):m.grid(np.stack([E[:,a],E[:,b]],0),WHITE,wh*1.03,smooth=False)
        # tac: yelkən ucuna doğru qalxan ekran
        A0=sec(H-6);tp=A0.copy();q=(A0[:,0]-A0[:,0].min())/np.ptp(A0[:,0]);tp[:,1]=H-5+7*q**1.4;m.grid(np.stack([A0,tp],1),GLASS,gl*1.1,closed=True);ip=tp*A(1,1,.93);ip2=ip.copy();ip2[:,1]=H-6;t2=tp.copy();t2[:,1]+=.5;i2=ip.copy();i2[:,1]+=.5
        for u,v,mm,cc in((tp,t2,WHITE,wh),(t2,i2,WHITE,wh),(i2,ip2,WHITE,wh*.9)):m.grid(np.stack([u,v],1),mm,cc,closed=True,smooth=False)
        m.poly(A0[:-1][:,[0,2]],(),'xz',H-5.9,CONC,'a9abab')
    m.solids=[[*(c+ax*x),12.,yb,y0+h] for x,h in((-14,72),(0,105),(13,132))]+[[*c,24,yb,y0+PH]];m.hide=[14041,14039,14040];m.info['front']=math.atan2(o[0],o[1]);m.info['aod']=22.;return m
