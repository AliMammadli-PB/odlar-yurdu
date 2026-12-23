from sea import *
def tug(lod=0):
    LM[0]=.7
    so=Soup();L0=not lod;H=hx('16305e');HO=hx('f2f2ee');BUF=hx('d98a2b')
    dy=lambda t:1.35+1.95*np.clip((t-.28)/.72,0,1)**2.0;bw=.95
    R_=[dict(y=-2.6,a=-9.5,b=9.5,w=.55,te=.35,pe=1.8,rt=.2,tr=.6),dict(y=-1.5,a=-12.6,b=11.6,w=.90,te=.45,pe=2.,rt=.62,tr=.4),dict(y=-.4,a=-13.7,b=12.7,w=.975,te=.50,pe=2.2,rt=.80,tr=.3),dict(y=.5,a=-13.9,b=13.1,w=.99,te=.55,pe=2.4,rt=.84,tr=.28),dict(y=lambda t:dy(t)*.55+.3,a=-14,b=13.4,te=.58,pe=2.5,rt=.86,tr=.26),dict(y=lambda t:dy(t),a=-14,b=13.75,te=.62,pe=2.7,rt=.87,tr=.25),dict(y=lambda t:dy(t)+bw,a=-14,b=14,te=.64,pe=2.8,rt=.87,tr=.25)]
    s=Loft(hullnet(9.6,R_),mir=(0,0));regs=[below(s,.25,FIX,OX),band(s,.25,.45,FIX,hx('e8e8e4'))]
    e,dk=hull(so,s,regs,(FIX,H),.03 if L0 else .25,1.8 if L0 else 9,lod,bul=bw,deckc=(FIX,hx('5c6a5e')),cap=.18,capc=H*1.3,deckmx=1.5 if L0 else 30)
    dkY=lambda x,z:float(dk.P(np.array([abs(x)]),np.array([z]))[0,1])
    # rubber fender round the gunwale + bow pudding + tyres
    F=e[::2] if L0 else e[::3]
    if not np.allclose(F[-1],e[-1]): F=np.concatenate([F,e[-1:]])
    for q in(1,-1): so.mesh(*tube(F*[q,1,1]-[0,.22,0]+[0,0,0],.24,6 if L0 else 3,caps=False),RUB,RUBC*1.3,60)
    if L0:
        so.mesh(*tube([(-e[0][0],e[0][1]-.22,e[0][2]),(e[0][0],e[0][1]-.22,e[0][2])],.24,6),RUB,RUBC*1.3,60)
        U=np.linspace(s.Um*.955,s.Um,7);p=[s.P(U,np.full(7,s.Vm*f)) for f in(.90,.80,.70)]
        for q in p: 
            for sg in(1,-1): so.mesh(*tube(q*[sg,1,1],.20,6),RUB,RUBC*1.2,60)
        for z in np.linspace(-11,5.5,9):
            P,N=s.at('s',z,.0+dkY(3,z)*.72+.1);T=Soup();V_,Fc=lathe([(.46,-.13),(.52,0),(.46,.13),(.30,.10),(.30,-.10)],9,ax='x');a=math.atan2(N[2],N[0]);T.mesh(V_@rot('y',-a).T+P+N*.13,Fc,RUB,RUBC*1.4,60);so.both(T)
    # deckhouse, wheelhouse
    y0=dkY(0,1.0)-.15;h1=rnd([(0,8.0),(2.1,8.0),(3.1,6.2),(3.1,-1.2),(0,-1.2)],.5,2);y1=house(so,h1,min(y0,1.2),4.55,[('s',1.7,.62,.62,2.15,.30,LIT,.8),('f',1.3,.55,.6,2.15,.28,LIT,.6),('b',2.,.0001,.01,.1,0,FIX)][:2],HO,lod=lod,ov=.25,th=.10,roofc=hx('5c6a5e'),wd=.05,rmx=1.6)
    if L0:
        for x,sg in((1.3,-1),(-1.3,-1)): so.mesh(*box((x,2.45,-1.23),(.85,1.9,.06)),FIX,HO*.8);so.mesh(*box((x,2.9,-1.265),(.32,.4,.02)),LIT,GL)
        for q in(1,-1): so.mesh(*box((q*3.13,2.5,.2),(.06,1.9,.85)),FIX,HO*.8);so.mesh(*box((q*3.165,2.95,.2),(.02,.4,.32)),LIT,GL)
    h2=rnd([(0,6.3),(1.7,6.3),(2.5,5.3),(2.5,.6),(0,.6)],.3,2);y2=house(so,h2,y1,6.55,[('s',1.5,.6,.6,.9,.1,LIT,.6),('f',1.2,.55,.6,.9,.1,LIT,.5)],HO,lod=lod,ov=.35,th=.10,roofc=hx('5c6a5e'),wd=.05,rmx=1.6)
    # bridge: raked all-round glass
    b0=mir([(0,5.6),(1.35,5.6),(2.35,4.6),(2.35,1.8),(1.6,1.1),(0,1.1)]);b1=mir([(0,6.05),(1.5,6.05),(2.65,4.9),(2.65,1.6),(1.75,.85),(0,.85)])
    house(so,b0,y2,y2+.85,[],HO,lod=lod,roof=False);y3=y2+.85;mid=lambda f:b0+(b1-b0)*f
    y4=house(so,b0,y3,y3+1.35,[('a',1.35,1.22,1.18,.08,.06,LIT,.08)],BLK,lod=lod,out2=b1,ov=.32,th=.20,roofc=HO*.9,wd=.03,rmx=1.6)
    # funnels
    for q in(1,-1):
        P=fillet(A([(q*2.2-.55,.1),(q*2.2+.55,.1),(q*2.2+.55,-1.7),(q*2.2-.55,-1.7)]),.25,2 if L0 else 0) if L0 else A([(q*2.2-.55,.1),(q*2.2+.55,.1),(q*2.2+.55,-1.7),(q*2.2-.55,-1.7)])
        for ya,yb,c in((y1-.1,6.1,BUF),(6.1,6.7,HO),(6.7,7.3,BLK)): V,Fc=prism([tuple(p) for p in P],ya,yb,caps=2);so.mesh(V,Fc,FIX,c,40)
        if L0: so.mesh(*cyl((q*2.2,7.3,-.8),(q*2.25,8.0,-1.05),.16,n=7),CHR,GREY*.6,50)
    # mast
    mz=2.4;top=y4+4.6
    if L0:
        for q in(1,-1): pipe(so,[(q*.7,y4,mz),(q*.22,top-1.0,mz-.2)],.075,col=HO)
        pipe(so,[(0,y4,mz-1.0),(0,top,mz-.2)],.09,col=HO)
        for f in(.25,.5,.75): so.mesh(*box((0,y4+(top-1-y4)*f,mz-.1-.08*f),(1.5-1.0*f,.07,.07)),FIX,HO)
        so.mesh(*box((0,top-1.2,mz-.2),(2.6,.09,.12)),FIX,HO);radar(so,0,y4+1.9,mz+.35,1.9);so.mesh(*box((0,y4+1.87,mz+.2),(.5,.08,.9)),FIX,HO);dome(so,1.35,y4,3.4,.36);dome(so,-1.35,y4,1.8,.26)
        for x in(-1.2,-.6,.6,1.2): lamp(so,(x,top-1.05,mz-.2),hx('ffffff'),.09)
        for q in(1,-1): so.mesh(*cyl((q*1.7,y4+.35,5.0),(q*1.7,y4+.45,5.4),.20,.24,7),CHR,SIL,30);so.mesh(*cyl((q*1.7,y4,5.0),(q*1.7,y4+.3,5.0),.05,n=4),FIX,HO);pipe(so,[(q*1.9,y4,1.4),(q*2.0,y4+3.2,1.3)],.018,col=BLK,n=3)
    else: so.mesh(*cyl((0,y4,mz),(0,top,mz-.2),.16,.08,4,2),FIX,HO,60)
    navs(so,2.75,y3+.9,3.2,(0,top+.1,mz-.2),.14)
    # aft deck: winch, H-bitt, tow line, hatches
    d=dkY(0,-4)
    if L0:
        winch(so,0,d,-3.2,1.35,hx('d9b23a'))
        for q in(1,-1): so.mesh(*cyl((q*.75,d-.1,-7.2),(q*.75,d+1.55,-7.2),.24,n=8),FIX,BUF,50);bitts(so,q*3.1,d,-9.6,1.1);bitts(so,q*3.4,d,-4.0,1.)
        so.mesh(*cyl((-1.25,d+1.05,-7.2),(1.25,d+1.05,-7.2),.18,n=8),FIX,BUF,50);pipe(so,[(0,d+.9,-3.9),(0,d+1.2,-7.2),(.3,d+.35,-10),(.6,d+.95,-13.8)],.05,col=hx('c9b98a'),n=4)
        for x,z in((1.7,-9.0),(-1.7,-10.2)): so.mesh(*box((x,d+.2,z),(1.1,.4,1.1),.06),FIX,HO*.8,30)
        fz=9.8;winch(so,0,dkY(0,fz)+.0,fz,1.0,hx('d9b23a'));bitts(so,1.2,dkY(1,11.2),11.2,.9);bitts(so,-1.2,dkY(1,11.2),11.2,.9)
        O=offset(h1,.12);k=(O[:,1]<7.0)&(O[:,1]>-1.0);rail(so,[(p[0],y1,p[1]) for p in offset(h1,.1)],1.0,1.5,2,.028,closed=True,col=HO)
        rail(so,[(p[0],y4,p[1]) for p in offset(b1,.18)],.85,1.7,2,.024,closed=True,col=HO)
        for q in(1,-1): 
            o=Soup();o.mesh(*lathe([(.30,-.05),(.38,0),(.30,.05),(.30,-.05)],10,ax='x'),FIX,ORG,60);so.add(o,None,(q*3.16,3.4,-.6))
            so.mesh(*cyl((q*2.6,y1+.55,-.0+2.9),(q*2.6,y1+.55,1.9),.30,n=8),FIX,WH,50) if False else None
        # ladder to the bridge deck + life raft
        for q in(1,-1): so.mesh(*cyl((q*2.95,y1+.45,2.2),(q*2.95,y1+.45,3.4),.28,n=8),FIX,WH,50)
    else: so.mesh(*box((0,d+.7,-3.2),(2.4,1.4,1.4)),FIX,BUF*.8)
    return so,[]
