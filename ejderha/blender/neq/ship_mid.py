from sea import *
def tour(lod=0):
    """two-deck boulevard excursion boat"""
    LM[0]=.7
    so=Soup();L0=not lod;BL=hx('1b4f8f');W=WH;TE=hx('a97c4c');tol=.02 if L0 else .22;mx=1.6 if L0 else 9
    dy=lambda t:1.55+1.0*np.clip((t-.45)/.55,0,1)**1.8
    R_=[dict(y=-1.2,a=-13.6,b=11.0,w=.60,te=.5,pe=1.7,rt=.75,tr=.25),dict(y=-.3,a=-14.4,b=12.6,w=.95,te=.55,pe=1.8,rt=.9,tr=.2),dict(y=.25,a=-14.6,b=13.0,w=.98,te=.57,pe=1.9,rt=.91,tr=.2),dict(y=lambda t:.25+(dy(t)-.25)*.55,a=-14.7,b=13.9,w=1.,te=.62,pe=2.1,rt=.92,tr=.2),dict(y=dy,a=-14.8,b=14.7,w=1.,te=.66,pe=2.3,rt=.92,tr=.2),dict(y=lambda t:dy(t)+.25,a=-14.8,b=15.,w=1.,te=.67,pe=2.4,rt=.92,tr=.2)]
    s=Loft(hullnet(6.6,R_),mir=(0,0));rg=[below(s,.12,FIX,hx('8a2a1c')),band(s,.12,.24,FIX,W)]
    if L0:
        l=np.stack([np.linspace(0,s.Um,40),np.full(40,s.Vm-.62)],1);rg.append(R(np.concatenate([simp(s,l,.01),simp(s,l+[0,.13],.01)[::-1]]),FIX,hx('e6b53a')))
        for z in np.arange(-10,8,2.25): rg.append(R(s.map([(z+.20*math.cos(t),.72+.20*math.sin(t)) for t in np.linspace(0,6.283,9)[:-1]]),LIT,GL,-.02,CHR,CRM))
    e,dk=hull(so,s,rg,(FIX,BL),tol,mx,lod,bul=.25,deckc=(WOOD,TE),cap=.14,capc=W,deckmx=1.7 if L0 else 30);Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1])
    if L0: # rubbing strake
        for q in(1,-1): so.mesh(*tube(e[::2]*[q,1,1]-[0,.28,0],.09,5,caps=False),FIX,W,60)
    yd=1.45;h1=rnd([(0,8.6),(1.6,8.2),(2.75,6.2),(2.85,4.5),(2.85,-9.6),(0,-9.6)],.4,2) if L0 else mir([(0,8.6),(1.6,8.2),(2.85,5.4),(2.85,-9.6),(0,-9.6)])
    y1=house(so,h1,yd,4.15,[('s',1.75,1.52,1.15,.95,.12,LIT,.35),('f',1.3,1.1,1.05,1.0,.12,LIT,.2),('b',2.2,.9,2.0,.12,.05,LIT,.9)],W,lod=lod,roof=False,wd=.05,fr=W*.6,rmx=1.8)
    if L0:
        for q in(1,-1): so.mesh(*box((q*2.87,2.02,-1.5),(.03,.16,15.4)),FIX,BL);so.mesh(*box((q*2.87,3.86,-1.5),(.03,.05,15.4)),FIX,hx('e6b53a'))
    # upper deck slab
    sl=rnd([(0,9.6),(1.9,9.1),(3.05,6.6),(3.15,4.5),(3.15,-12.6),(0,-12.9)],.5,2) if L0 else mir([(0,9.6),(1.9,9.1),(3.15,5.6),(3.15,-12.6),(0,-12.9)]);V,F=prism([tuple(p) for p in sl],4.15,4.38,caps=1);so.mesh(V,F,FIX,W,30);deckcap(so,sl,4.38,WOOD,TE*.9,1.8 if L0 else None);yu=4.38
    for q in(1,-1):
        for z in((-10.6,-12.3) if L0 else (-12.3,)): so.mesh(*cyl((q*2.8,1.5,z),(q*2.8,4.15,z),.06,n=5 if L0 else 3,caps=0),FIX,W,60)
    # wheelhouse
    b0=mir([(0,7.2),(1.2,7.0),(1.8,5.8),(1.8,3.6),(0,3.6)]);b1=mir([(0,6.7),(1.1,6.5),(1.75,5.4),(1.75,3.6),(0,3.6)]);yh=house(so,b0,yu,yu+.95,[],W,lod=lod,roof=False)
    y2=house(so,b0,yu+.95,yu+2.15,[('f',1.25,1.12,1.0,.08,.06,GLASS,.05),('s',1.15,1.02,1.0,.08,.06,LIT,.08)],W,lod=lod,out2=b1,ov=.28,th=.14,wd=.03,rmx=2)
    # canopy over the upper deck: arched canvas on posts
    zs=np.linspace(3.1,-12.0,8);n=7 if L0 else 3;G=[[(2.95*math.sin(a),yu+2.35+.42*math.cos(a*1.0)-.42,z) for a in np.linspace(-math.pi/2*1.0,math.pi/2,n)] for z in zs]
    G=[[(x,yu+2.25+.45*(1-(x/2.95)**2),z) for x,_,z in r] for r in G]
    for fl,dy_ in((0,0),(1,-.05)):
        o=Soup();grid(o,A(G)+[0,dy_,0],SAIL,W,60,flip=True);P,N,C,M=o.arr();up=N[...,1].mean()>0;cz=((P[:,:,2].mean(1)-3.1)/-15.1*7).astype(int)%2;C=np.where((cz==1)[:,None],BL*1.5,W)
        if up==bool(fl): P=P[:,::-1];N=-N[:,::-1]
        so.tris(P,SAIL,C,N)
    if L0:
        for q in(1,-1):
            for z in zs[::1]: so.mesh(*cyl((q*2.92,yu,z),(q*2.92,yu+2.28,z),.035,n=4,caps=0),FIX,W,60)
            so.mesh(*tube([(q*2.92,yu+2.25,3.1),(q*2.92,yu+2.25,-12.0)],.04,4,caps=False),FIX,W,60);so.mesh(*box((q*2.95,yu+2.17,-4.45),(.03,.22,15.1)),SAIL,BL)
        # benches
        for z in np.arange(1.9,-11,-1.55):
            for x in(-1.55,1.55): so.mesh(*box((x,yu+.42,z),(1.9,.07,.45)),WOOD,hx('c08a4a'));V,F=box((x,yu+.72,z-.24),(1.9,.42,.06));so.mesh(V,F,WOOD,hx('c08a4a'));so.mesh(*box((x,yu+.2,z),(1.5,.38,.06)),FIX,DKG)
        o=offset(sl,-.10);q=[(p[0],yu,p[1]) for p in o];rail(so,q,h=1.05,sp=1.55,bars=3,r=.026,closed=True)
        k=np.where((e[:,0]>.02)&(e[:,2]>5.0))[0];P=e[k]-[.08,0,0];P=np.concatenate([P,[[0,e[-1][1],e[-1][2]-.15]]]);rail2(so,P,h=.95,sp=1.3,bars=3,r=.024);k=np.where(e[:,2]<-9.3)[0][::-1];P=[(p[0]-.08,p[1],p[2]) for p in e[k]]+[(.9,e[0][1],e[0][2]+.08)];rail2(so,P,h=.95,sp=1.3,bars=3,r=.024)
        # string of deck lights, lifebuoys, stairs, anchors
        for z in np.linspace(2.4,-11.4,8): so.mesh(*ball((0,yu+2.52,z),.09,5,3),LIT,hx('ffd890'))
        for q in(1,-1):
            for z in(2.5,-4.5,-10.8): o=Soup();o.mesh(*lathe([(.24,-.05),(.33,0),(.24,.05),(.24,-.05)],9,ax='x'),FIX,ORG,60);so.add(o,None,(q*3.12,yu+.6,z))
        for k in range(9): so.mesh(*box((2.0,1.65+k*.30,-12.2+k*.27),(.85,.05,.28)),FIX,DKG)
        winch(so,0,Y(0,12.2),12.2,.55);bitts(so,.8,Y(0,11.4),11.4,.6);bitts(so,-.8,Y(0,11.4),11.4,.6)
        for x in(-1.2,1.2): so.mesh(*box((x,yu+.42,8.2),(1.3,.07,.45)),WOOD,hx('c08a4a'))
    so.mesh(*tube([(0,y2,4.8),(0,y2+2.9,4.5)],.06,5 if L0 else 3),FIX,W,60);
    if L0:
        so.mesh(*box((0,y2+1.7,4.6),(1.7,.05,.08)),FIX,W);radar(so,0,y2+.6,5.0,1.1)
        # bunting from the mast to bow and stern
        cc=[hx('d8342c'),hx('f2f2f2'),hx('2c8fd0'),hx('2f9e4f'),hx('efb72f')]
        for a,b in(((0,y2+2.9,4.5),(0,Y(0,13.8)+1.2,14.3)),((0,y2+2.9,4.5),(0,yu+1.05,-12.7))):
            a,b=A(a),A(b);m=11 if b[2]>0 else 16;pt=lambda f:a+(b-a)*f-A([0,1.2*4*f*(1-f)*(.5 if b[2]>0 else -.25),0]);so.mesh(*tube([pt(f) for f in np.linspace(0,1,8)],.012,3),FIX,W)
            for k in range(m): p,q=pt((k+.25)/m),pt((k+.8)/m);t=(p+q)/2-[0,.38,0];so.mesh([p,q,t],[(0,1,2) if b[2]>a[2] else (2,1,0)],SAIL,cc[k%5]);so.mesh([p-[.012,0,0],q-[.012,0,0],t-[.012,0,0]],[(2,1,0) if b[2]>a[2] else (0,1,2)],SAIL,cc[k%5])
    navs(so,1.95,yu+1.6,5.0,(0,y2+3.0,4.5),.10);return so,[]
def fishing(lod=0):
    """open wooden fishing boat with an inboard box"""
    so=Soup();L0=not lod;tol=.008 if L0 else .08;mx=.55 if L0 else 3;BL=hx('2f7fa8');W=hx('e9e6da');WD=hx('a9784a')
    dy=lambda t:.62+.62*np.clip((t-.35)/.65,0,1)**1.8+.10*np.clip((.35-t)/.35,0,1)**1.5
    R_=[dict(y=-.42,a=-3.5,b=2.6,w=.05,te=.4,pe=1.7,rt=.6,tr=.4),dict(y=-.34,a=-3.65,b=3.0,w=.50,te=.4,pe=1.6,rt=.7,tr=.4),dict(y=-.12,a=-3.8,b=3.35,w=.78,te=.42,pe=1.6,rt=.74,tr=.4),dict(y=.12,a=-3.88,b=3.55,w=.88,te=.45,pe=1.7,rt=.76,tr=.4),dict(y=lambda t:.12+(dy(t)-.12)*.55,a=-3.95,b=3.8,w=.95,te=.48,pe=1.8,rt=.78,tr=.4),dict(y=dy,a=-4.0,b=4.0,w=1.,te=.52,pe=1.9,rt=.78,tr=.4)]
    s=Loft(hullnet(2.55,R_),mir=(0,0));rg=[below(s,.06,FIX,hx('7c2a20'),.01)]
    l=np.stack([np.linspace(0,s.Um,40),np.full(40,s.Vm-.17)],1);rg.append(R(np.concatenate([simp(s,l,.006 if L0 else .08),simp(s,l+[0,.18],.006 if L0 else .08)[::-1]]),FIX,W))
    if L0:
        for f in(.42,.60): l=np.stack([np.linspace(0,s.Um,40),np.full(40,s.Vm*f)],1);rg.append(R(np.concatenate([simp(s,l,.008),simp(s,l+[0,.014],.008)[::-1]]),FIX,BL*.45))
    fy=lambda z:np.interp(z,[-4,-2,1.5,2.6,4],[.50,.50,.55,.42,.20])
    e,dk=hull(so,s,rg,(FIX,BL),tol,mx,lod,bulf=fy,deckc=(WOOD,WD*.8),cap=.07,capc=WD,deckmx=.5 if L0 else 9,capm=WOOD)
    # repaint the inside as bare wood
    P,N,C,M=so.arr();c=P.mean(1);T=(N[:,:,0].mean(1)*c[:,0]<0)&(np.abs(N[:,:,0].mean(1))>.3)&(M==FIX);C[T]=WD*.9;M[T]=WOOD;so.P,so.N,so.C,so.M=[P],[N],[C],[M];Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1]);hw=lambda z:float(np.interp(z,dk.ez,dk.ex))
    ey=lambda z:float(np.interp(z,e[:,2],e[:,1]))
    # thwarts, ribs, fore deck
    for z in(-2.6,-.4,1.35): so.mesh(*box((0,ey(z)-.17,z),(hw(z)*2+.05,.05,.30)),WOOD,WD*1.1)
    zf=2.35;k=np.where(e[:,2]>zf)[0];F=[(p[0]-.02,p[1]+.012,p[2]) for p in e[k]];x0=float(np.interp(zf,e[:,2],e[:,0]));F=[(x0-.02,ey(zf)+.012,zf)]+F;n=len(F);V=[p for p in F]+[(-p[0],p[1],p[2]) for p in F];o=Soup();o.mesh(V,[(j,j+1,j+1+n,j+n) for j in range(n-1)],WOOD,WD);p,N,C,M=o.arr();so.tris(p if N[...,1].mean()>0 else p[:,::-1],M,C);so.mesh(*box((0,ey(zf)-.10,zf),(x0*2-.06,.24,.04)),WOOD,WD*.9)
    if L0:
        for z in np.arange(-3.2,2.2,.52):
            if min(abs(z-t) for t in(-2.6,-.4,1.35))<.16: continue
            x=float(np.interp(z,e[:,2],e[:,0]))-.075;yf=Y(0,z)
            for q in(1,-1): so.mesh(*tube([(q*x,ey(z)-.02,z),(q*(hw(z)-.03),yf+.25,z),(q*(hw(z)-.10),yf+.03,z)],.028,4),WOOD,WD*.8,30)
        # rubbing rope
        for q in(1,-1): so.mesh(*tube(e*[q,1,1]+[q*.02,-.05,0],.035,5,caps=False),WOOD,hx('d9c9a0'),60)
    # engine box, tiller, outboard
    so.mesh(*box((0,Y(0,-1.6)+.24,-1.6),(.62,.48,.85),.04 if L0 else 0),FIX,hx('c8512e'),30)
    so.mesh(*box((0,.78,-4.14),(.30,.42,.40),.07 if L0 else 0),FIX,hx('26282c'),40);so.mesh(*box((0,.10,-4.16),(.12,1.0,.16)),FIX,DKG)
    if L0:
        so.mesh(*box((0,1.02,-4.14),(.27,.06,.36),.02),FIX,WH,30);so.mesh(*tube([(0,.82,-3.95),(.05,.98,-3.35)],.022,5),FIX,BLK,60);so.mesh(*cyl((0,Y(0,-1.6)+.48,-1.75),(0,Y(0,-1.6)+.95,-1.75),.035,n=6),CHR,GREY*.6)
        # crates with fish, net pile, buoys, oars, rope, lamp mast, bollard
        def crate(x,y,z,c,fish=True):
            o=Soup();w,h,l=.40,.20,.58;t=.02;O=rrect(-w/2,-l/2,w/2,l/2);house(o,O,0,h,[],c,roof=False);I=rrect(-w/2+t,-l/2+t,w/2-t,l/2-t);q=Soup();house(q,I,.03,h,[],c*.7,roof=False);P,N,C,M=q.arr();o.tris(P[:,::-1],M,C)
            o.mesh([(a[0],h,a[1]) for a in O]+[(a[0],h,a[1]) for a in I],[(k,k+4,(k+1)%4+4,(k+1)%4) for k in range(4)],FIX,c);o.mesh(*cap(I,.12),FIX,hx('9fb0b8') if fish else c*.5)
            if fish:
                r=np.random.RandomState(int(abs(z*100)));
                for k in range(6): a=r.rand()*.8-.4;V,F=lathe([(0,-1),(.8,-.4),(1,.2),(.25,.8),(.7,1.05)],5,ax='z');V=V*[.030,.022,.13];o.mesh(V@rot('y',a+(math.pi if k%2 else 0)).T+[r.rand()*.24-.12,.145+.01*k%2*.02,r.rand()*.36-.18],F,CHR,hx('c3ced4'),40)
            so.add(o,None,(x,y,z))
        crate(.42,Y(0,.4),.42,hx('d9a23a'));crate(-.05,Y(0,.4),.42,hx('4f86b8'));crate(.42,Y(0,.4)+.205,.44,hx('4f86b8'),False)
        # net heap
        G=[];r=np.random.RandomState(4)
        for i in range(7):
            f=i/6;rr=[]
            for j in range(10): a=2*math.pi*j/10;q=math.sin(f*math.pi/2);rad=.42*(1-f*f)**.5*(1+.18*r.rand()) if i<6 else 0;rr.append((-.38+rad*math.cos(a)*.9,Y(0,.4)+.34*q+(.05*r.rand() if 0<i<6 else 0),.35+rad*math.sin(a)*1.1))
            G.append(rr+[rr[0]])
        o=Soup();grid(o,G,FIX,hx('2f6b57'),50);P,N,C,M=o.arr();s_=N[...,1].mean()>0;so.tris(P if s_ else P[:,::-1],M,C,N if s_ else -N[:,::-1])
        for x,y,z,c in((-.55,.42,.05,ORG),(-.22,.46,.55,ORG),(-.6,.36,.62,WH)): so.mesh(*ball((x,Y(0,.4)+y-.08,z),.105,7,5),FIX,c,60)
        for q in(1,-1):
            a,b=A([q*.62,ey(1.35)-.10,1.75]),A([q*.70,ey(-2.4)-.10,-2.1]);so.mesh(*cyl(a,b,.024,n=5),WOOD,WD*1.2,60);d=nz(b-a);so.mesh(*box((b+d*.28),(.035,.13,.62)),WOOD,WD*1.2)
        rp=[(.0+.20*math.cos(t)*(1-t/60),ey(3.0)+.045+t*.0022,2.85+.20*math.sin(t)*(1-t/60)) for t in np.linspace(0,18,28)];so.mesh(*tube(rp,.022,4),FIX,hx('cdbb8a'),60);so.mesh(*cyl((0,ey(3.4),3.38),(0,ey(3.4)+.28,3.38),.05,n=6),WOOD,WD*.8,50)
        so.mesh(*cyl((.0,Y(0,1.9),2.28),(.0,2.75,2.22),.032,.024,6),WOOD,WD,60);so.mesh(*tube([(0,2.7,2.22),(0,e[-1][1],3.9)],.007,3),FIX,W);so.mesh(*tube([(0,2.7,2.22),(.9,ey(.6),.7)],.007,3),FIX,W);so.mesh(*tube([(0,2.7,2.22),(-.9,ey(.6),.7)],.007,3),FIX,W)
        for x in(.28,): so.mesh(*lathe([(.13,0),(.16,.30),(.145,.30),(.12,.04),(0,.04)],10,(x,Y(0,-3.1),-3.05)),FIX,hx('3f9bd0'),30)
        for q in(1,-1): # painted eye-stripe bow boards
            pass
    if not L0: so.mesh(*tube([(0,Y(0,1.9),2.28),(0,2.75,2.22)],.04,3),WOOD,WD)
    lamp(so,(0,2.80,2.22),hx('ffffff'),.05);lamp(so,(.5,ey(2.9)+.05,2.75),hx('ff1a10'),.035);lamp(so,(-.5,ey(2.9)+.05,2.75),hx('10ff40'),.035);return so,[]
