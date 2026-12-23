from cars import *
def truck(lod=0):
    """tipper lorry"""
    so=Soup();L0=lod==0;tol=.006 if L0 else .05;mx=.6 if L0 else 3;B=(PAINT,WHITE)
    cols=[(0,3.72),(.55,3.71),(.98,3.64),(1.17,3.46),(1.225,3.10),(1.23,2.6),(1.23,2.15),(1.22,1.86),(1.12,1.74),(.55,1.72),(0,1.72)]
    FR=[(.10,.62),(.02,.70),(.0,.90),(.0,1.35),(.025,1.62),(.12,2.15),(.215,2.62),(.27,2.80),(.36,2.90),(.55,2.94)];SD=[(.05,.95),(.01,1.0),(.0,1.10),(.0,1.40),(.0,1.62),(.02,2.15),(.045,2.62),(.07,2.80),(.14,2.90),(.30,2.94)];RC=[(.02,.95),(.0,1.0),(.0,1.10),(.0,1.40),(.0,1.62),(.0,2.15),(.01,2.62),(.03,2.80),(.10,2.90),(.26,2.94)]
    s=Loft(netof(cols,{0:FR,3:FR,5:SD,6:SD,8:RC,10:RC}),W=2.46);um=s.Um;V=lambda *p:s.map(p)
    zf,yw,rw=2.72,.52,.52;zr1,zr2=-1.05,-2.40
    def side(right):
        r=[]
        ws=V(('f',0,1.68),('f',1.00,1.68),('u',1.27,1.74),('u',1.25,2.46),('f',.93,2.56),('f',0,2.58));sw=V((3.28,1.60),(2.18,1.60),(2.12,2.52),(3.02,2.52),(3.18,2.2))
        if L0:
            r+=[R(fillet(ws,[0,.08,.08,.08,.08,0],2),FIX,BLK,-.004),R(fillet(offset(ws,-.04),[0,.08,.08,.08,.08,0],2),GLASS,GL,-.008)]
            sw=fillet(sw,.06,2);r+=[R(offset(sw,.014),FIX,BLK,-.002),R(offset(sw,-.012),GLASS,GL,-.010,FIX,BLK),R(V((3.03,1.6),(2.99,1.6),(2.99,2.52),(3.03,2.52)),FIX,BLK,-.005)]
            r+=[seam(V((3.36,1.12),(3.38,1.55),(3.27,2.2),(3.09,2.62),(2.05,2.62),(2.05,1.12)),.012),seam(V((3.36,1.13),(2.05,1.13)),.012)]
            r+=[R(fillet(V(('f',0,1.12),('f',.72,1.12),('f',.78,1.50),('f',0,1.52)),[0,.05,.05,0],2),FIX,BLK,-.030,FIX,BLK)]+[R(V(('f',0,1.17+k*.085),('f',.71+k*.012,1.17+k*.085),('f',.715+k*.012,1.21+k*.085),('f',0,1.21+k*.085)),CHR if k==3 else FIX,CRM*.8 if k==3 else GREY*.6,-.010) for k in range(4)]
            r+=[R(V(('u',0,.60),('u',2.05,.60),('u',2.05,1.0),('u',0,1.0)),FIX,GREY*.55,.020,FIX,DK),R(fillet(V(('f',.68,.74),('f',1.02,.76),('u',1.36,.80),('u',1.36,.95),('f',.68,.95)),.03,2),FIX,BLK,.004,FIX,BLK),R(fillet(V(('f',.72,.775),('f',.93,.785),('f',.93,.925),('f',.72,.925)),.03,2),HEAD,WHT,.010),R(V(('u',1.06,.80),('u',1.30,.815),('u',1.30,.92),('u',1.06,.92)),FIX,AMB,.010),R(V(('f',0,.72),('f',.55,.72),('f',.52,.90),('f',0,.90)),FIX,BLK,-.005,FIX,BLK)]
            r+=[R(V(('f',0,2.66),('f',.85,2.65),('f',.85,2.70),('f',0,2.71)),FIX,DK)]
        else: r+=[R(ws,GLASS,GL),R(sw,GLASS,GL),R(V(('f',0,1.12),('f',.75,1.12),('f',.75,1.5),('f',0,1.5)),FIX,BLK),R(V(('u',0,.60),('u',2.05,.60),('u',2.05,1.0),('u',0,1.0)),FIX,GREY*.55),R(V(('f',.70,.77),('f',.98,.77),('f',.98,.93),('f',.70,.93)),HEAD,WHT*.8)]
        return r
    rf=onebox(so,s,side(0),side(1),B,tol,mx,rows=.12,crown=lambda z:.03,arches=[(zf,yw,.66,.60,14 if L0 else 5)],xin=.60 if L0 else .92,L0=L0,ta=.2)
    F_=hx('26282b');bx=lambda c,d,m=FIX,cc=F_,ch=0,**k:so.mesh(*box(c,d,ch if L0 else 0,**k),m,cc,35)
    # chassis
    for q in(1,-1): bx((q*.42,.86,-.95),(.09,.24,5.3))
    if L0:
        for z in(1.0,-.2,-1.72,-3.3): bx((0,.86,z),(.80,.16,.10))
        for z in(zr1,zr2): so.mesh(*cyl((-.95,yw,z),(.95,yw,z),.10,n=8),FIX,F_,50);so.mesh(*ball((0,yw,z),.24,8,5),FIX,F_,60)
        so.mesh(*cyl((1.10,.78,.72),(1.10,.78,-.18),.27,n=12),CHR,SIL*.8,40);bx((-.95,.78,.45),(.46,.44,.62),FIX,DK,.03);so.mesh(*cyl((-1.12,.80,-.28),(-1.12,.80,-.42),.02,n=5),FIX,DK)
        for z in(.55,.05): so.mesh(*cyl((1.10,.78,z),(1.10,.78,z-.04),.278,n=12,caps=3),FIX,DK,40)
        so.mesh(*tube([(-.98,.9,1.55),(-.98,2.9,1.55),(-.98,3.02,1.48)],.055,7),CHR,SIL,60);so.mesh(*cyl((-.98,1.5,1.55),(-.98,2.4,1.55),.085,n=10),CHR,SIL*.7,40)
        so.mesh(*cyl((0,.95,.95),(0,1.9,1.33),.09,n=8),CHR,SIL,40)
    # tipper body: ribbed steel tub
    TB=hx('d9791a') if False else hx('6d7a86');z0,z1=1.28,-3.62;yb,yt=1.18,2.42;w0,w1=1.05,1.23
    o=Soup()
    def wall(P,mat=FIX,c=TB):
        o.mesh(P,[(0,1,2,3)],mat,c)
    t=.07
    for q in(1,-1):
        a=[(q*w0,yb,z0),(q*w0,yb,z1),(q*w1,yt,z1),(q*w1,yt,z0)];b=[(q*(w0-t),yb+.06,z0-t),(q*(w0-t),yb+.06,z1),(q*(w1-t),yt,z1),(q*(w1-t),yt,z0-t)]
        for c,cc,fl,nu,nv in((a,TB,q<0,14,3),(b,TB*.8,q>0,6,2)):
            if not L0: nu=nv=1
            c=A(c);g=[[(c[0]*(1-u)+c[1]*u)*(1-v)+(c[3]*(1-u)+c[2]*u)*v for v in np.linspace(0,1,nv+1)] for u in np.linspace(0,1,nu+1)]
            if nu==14: g=A(g);zs=np.linspace(z0-.06,z1+.06,8);zz=np.sort(np.concatenate([zs[:-1]+.0,(zs[1:]+zs[:-1])/2,[z1]]))[::-1];g[:,:,2]=np.concatenate([[z0],zz[1:]])[:,None]
            grid(o,g,FIX,cc,0,flip=fl)
        o.mesh(*box((q*(w1-.02),yt+.03,(z0+z1)/2),(.13,.10,z0-z1+.04),.02 if L0 else 0),FIX,TB*1.15,35)
        o.mesh([a[0],a[3],b[3],b[0]],[(0,1,2,3) if q>0 else (3,2,1,0)],FIX,TB);o.mesh([a[1],a[2],b[2],b[1]],[(3,2,1,0) if q>0 else (0,1,2,3)],FIX,TB)
        if L0:
            for z in np.linspace(z0-.06,z1+.06,8):
                P=[];d=nz(A([w1-w0,yt-yb,0]));nn=A([d[1],-d[0],0])
                for y,x in((yb-.02,w0),(yt+.0,w1)): P.append([(q*x,y,z+.06),(q*(x+.042*nn[0]),y,z+.035),(q*(x+.042*nn[0]),y,z-.035),(q*x,y,z-.06)])
                g=Soup();grid(g,P,FIX,TB*1.1,0,flip=q>0);Pp,N,C,M=g.arr();o.tris(Pp if (N[:,0,0]*q).sum()>0 else Pp[:,::-1],M,C)
            o.mesh(*box((q*(w0+.01),yb-.03,(z0+z1)/2),(.10,.16,z0-z1),.015),FIX,TB*1.1,35)
    # head board with canopy lip over the cab, tailgate, floor, load
    o.mesh([(-w0,yb-.11,z0),(w0,yb-.11,z0),(w1,yt+.10,z0),(-w1,yt+.10,z0)],[(0,1,2,3)],FIX,TB);o.mesh([(-w0,yb,z0-t),(w0,yb,z0-t),(w1,yt+.10,z0-t),(-w1,yt+.10,z0-t)],[(3,2,1,0)],FIX,TB*.8)
    o.mesh([(-w1,yt+.10,z0-t),(w1,yt+.10,z0-t),(w1,yt+.10,z0),(-w1,yt+.10,z0)],[(3,2,1,0)],FIX,TB)
    if L0:
        o.mesh(*box((0,yt+.26,z0+.18),(w1*2-.1,.05,.62)),FIX,TB*1.1);o.mesh([(-w1+.05,yt,z0),(w1-.05,yt,z0),(w1-.05,yt+.26,z0+.05),(-w1+.05,yt+.26,z0+.05)],[(0,1,2,3)],FIX,TB);o.mesh([(-w1+.05,yt,z0-.02),(w1-.05,yt,z0-.02),(w1-.05,yt+.26,z0+.03),(-w1+.05,yt+.26,z0+.03)],[(3,2,1,0)],FIX,TB)
        for x in(-.8,-.4,0,.4,.8): o.mesh(*box((x,(yb+yt)/2,z0+.03),(.07,yt-yb,.06)),FIX,TB*1.1)
    tg=[(-w0+.02,yb-.11,z1-.02),(w0-.02,yb-.11,z1-.02),(w1-.03,yt+.04,z1-.10),(-w1+.03,yt+.04,z1-.10)];o.mesh(tg,[(3,2,1,0)],FIX,TB);o.mesh(A(tg)+[0,0,.06],[(0,1,2,3)],FIX,TB*.8);o.mesh([tg[3],tg[2],tuple(A(tg[2])+[0,0,.06]),tuple(A(tg[3])+[0,0,.06])],[(3,2,1,0)],FIX,TB)
    tf=[tuple(A(v)+[0,0,.06]) for v in tg];o.mesh(tg+tf,[(1,2,6,5),(3,0,4,7),(0,1,5,4)],FIX,TB)
    o.mesh([(q*x,y,z) for q in(1,-1) for x,y,z in((w0,yb-.11,z0),(w1,yt+.10,z0),(w1,yt+.10,z0-t),(w0,yb,z0-t))],[(3,2,1,0),(4,5,6,7)],FIX,TB)
    if L0:
        for x in(-.75,-.25,.25,.75): V_,F=box((x,(yb+yt)/2+.03,z1-.085),(.08,yt-yb,.05));V_[:,2]-=(V_[:,1]-yb)*.065-.03;o.mesh(V_,F,FIX,TB*1.1)
    yf=yb-.10 if L0 else yb;o.mesh([(-w0,yf,z0),(w0,yf,z0),(w0,yf,z1),(-w0,yf,z1)],[(3,2,1,0)],FIX,TB*.7)
    # sand
    nx,nzv=(9,13) if L0 else (3,4);G=[]
    for i in range(nzv):
        r=[]
        for j in range(nx):
            u,v=j/(nx-1)*2-1,i/(nzv-1);h=.42*(1-abs(u)**2.2)*math.sin(math.pi*min(1,max(0,v)))**.7;h+=(.05*math.sin(5*u+9*v)*math.sin(7*v+2*u))*(1-u*u) if L0 else 0;r.append((u*(w1-t-.03),1.98+h,z0-t+(z1-z0+t+.0)*v))
        G.append(r)
    g=Soup();grid(g,G,FIX,hx('b79a68'),60);Pp,N,C,M=g.arr()
    if N[...,1].sum()<0: Pp=Pp[:,::-1];N=-N[:,::-1]
    o.tris(Pp,M,C,N);so.add(o)
    W=[]
    for z,st in((zf,'heavy'),(zr1,'rear'),(zr2,'rear')):
        for q in(1,-1): x=q*(1.20-.15);wheel(so,x,yw,z,rw,.29,st,lod,q,rr=.31,dual=L0 and st=='rear',inn=True);W.append((round(x,3),yw,z,rw))
        if st=='rear' and L0:
            for q in(1,-1):
                G=[[(q*.72,yw+.60*math.sin(a),z+.60*math.cos(a)),(q*1.20,yw+.60*math.sin(a),z+.60*math.cos(a))] for a in np.linspace(.5,math.pi-.5,7)];g=Soup();grid(g,G,FIX,DK,60);Pp,N,C,M=g.arr();sg=np.sign(N[...,1].sum());o=Soup();U_=Pp if sg>0 else Pp[:,::-1];Nn=N if sg>0 else -N[:,::-1];o.tris(U_+Nn*.006,M,C,Nn);o.tris(U_[:,::-1],M,C,-Nn[:,::-1]);so.add(o)
    bx((0,.72,-3.55),(2.1,.12,.10))
    for q in(1,-1):
        bx((q*.88,.86,-3.60),(.36,.14,.06),FIX,DK);bx((q*.94,.86,-3.635),(.20,.10,.02),TAIL,RED*1.2)
        if L0:
            bx((q*.77,.86,-3.635),(.10,.10,.02),FIX,AMB);so.mesh(*tube([(q*1.12,2.45,3.38),(q*1.38,2.50,3.52),(q*1.38,1.78,3.52)],.018,4),FIX,BLK,60);bx((q*1.40,2.16,3.49),(.24,.46,.10),FIX,BLK,.03);bx((q*1.40,2.16,3.437),(.19,.40,.004),GLASS,GL*2)
            bx((q*1.02,.62,3.36),(.30,.05,.30),FIX,DK);p,_=s.at('s',2.22,1.45);bx(p+[q*0,0,0] if q>0 else p*[-1,1,1],(.05,.035,.17),FIX,DK,.01);bx((q*.8,rf.P(0,2.6)[1]+.035,3.02),(.12,.07,.08),FIX,AMB,.02);bx((q*1.18,1.75,1.62),(.02,.02,.02)) if False else None
    if L0:
        plate(so,(0,.66,3.76),1);plate(so,(.35,.86,-3.62),-1)
        for a,b in((-.02,.62),(-.80,-.12)):
            p=[]
            for k,x in enumerate(np.linspace(a,b,3)): r=s.P(*s.inv('f',abs(x),1.70+.02*k));p.append((x,r[1]+.012,r[2]+.02))
            so.mesh(*tube(p,.009,3),FIX,BLK,60)
        bx((0,rf.P(0,2.4)[1]+.02,2.35),(.60,.06,.45),PAINT,WHITE,.02)
    so.mesh([(-.6,.97,1.75),(.6,.97,1.75),(.6,.70,3.6),(-.6,.70,3.6)],[(0,1,2,3)],FIX,BLK);return so,W
