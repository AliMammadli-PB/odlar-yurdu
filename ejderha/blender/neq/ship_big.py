from sea import *
def anchor(so,s,z,y,sc=1.):
    p,n=s.at('s',z,y);o=Soup();o.mesh(*box((0,0,0),(.22*sc,1.7*sc,.26*sc)),FIX,DK);V,F=prism([(-.9*sc,.2*sc),(-.55*sc,-.75*sc),(.55*sc,-.75*sc),(.9*sc,.2*sc),(.35*sc,-.35*sc),(-.35*sc,-.35*sc)],-.16*sc,.16*sc,'x');o.mesh(V,F,FIX,DK);a=math.atan2(n[2],n[0]);r=Soup();r.add(o,rot('y',-a),p+n*.18*sc);so.both(r)
def crane(so,x,y,z,h,L,az,el,col,r=.55,lod=0):
    """pedestal deck crane with a plain jib"""
    so.mesh(*cyl((x,y,z),(x,y+h,z),r,r*.85,8 if not lod else 4,2),FIX,col,50);so.mesh(*box((x,y+h+r*1.0,z),(r*3,r*2.2,r*3),r*.3 if not lod else 0),FIX,col,30);d=A([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)]);a=A([x,y+h+r*1.4,z]);b=a+d*L;so.mesh(*tube([a,a+d*L*.5,b],[r*.75,r*.6,r*.35],4),FIX,col,0)
    if not lod: so.mesh(*tube([(x,y+h+r*3.2,z),b],.05,3),FIX,BLK);so.mesh(*cyl((x,y+h+r*1.5,z),(x,y+h+r*3.3,z),r*.3,n=5),FIX,col);so.mesh(*tube([b,b-[0,L*.35,0]],.04,3),FIX,BLK);so.mesh(*box(b-[0,L*.35+.4,0],(.5,.8,.5)),FIX,YEL)
def tanker(lod=0):
    LM[0]=2.5
    so=Soup();L0=not lod;HC=hx('15171b');DKC=hx('8b3a2c');HO=hx('f0eee6');tol=.07 if L0 else 1.;mx=7 if L0 else 60;R2=lambda a,b:a if L0 else b
    D=5.6;dy=lambda t:D+.0*t+2.0*np.clip((t-.86)/.14,0,1)**1.3
    # forecastle step: bulwark height varies
    R_=[dict(y=-3.,a=-60,b=65.0,w=.80,te=.80,pe=2.0,rt=.10,tr=.28),dict(y=-1.2,a=-66,b=65.6,w=1.,te=.80,pe=2.1,rt=.42,tr=.22),dict(y=.6,a=-68.5,b=66.2,w=1.,te=.81,pe=2.2,rt=.62,tr=.19),dict(y=2.4,a=-69.5,b=67.2,w=1.,te=.82,pe=2.3,rt=.76,tr=.17),dict(y=lambda t:dy(t)*.80,a=-69.9,b=68.6,w=1.,te=.835,pe=2.5,rt=.84,tr=.15),dict(y=lambda t:dy(t),a=-70,b=70.,w=1.,te=.85,pe=2.7,rt=.88,tr=.14)]
    s=Loft(hullnet(17.6,R_),mir=(0,0));rg=[below(s,1.35,FIX,hx('8a2c1f'),.1),band(s,1.35,1.75,FIX,HO,tol=.1)]
    if L0:
        l=np.stack([np.linspace(0,s.Um,60),np.full(60,s.Vm-.62)],1);rg.append(R(np.concatenate([simp(s,l,.05),simp(s,l+[0,.20],.05)[::-1]]),FIX,HO*.9))
        for z in(40,-12): # draught/tug marks
            rg.append(R(s.map([(z-.9,2.6),(z+.9,2.6),(z,3.8)]),FIX,HO))
    e,dk=hull(so,s,rg,(FIX,HC),tol,mx,lod,bul=.25,deckc=(FIX,DKC),cap=.3,capc=HC,deckmx=R2(4.2,60));Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1])
    so.mesh(*ball((0,-1.7,66.3),1,R2(10,5),R2(6,3),(1.7,1.7,4.6)),FIX,hx('8a2c1f'),60)
    y0=D-.25
    # forecastle house + mast, windlasses, anchors
    fz=59.5;yf=Y(0,fz);crv=[(0,66.2),(1.8,65.2),(4.2,62.3),(5.8,58.8),(6.4,56.4),(0,56.4)];skirt(so,mir(crv),yf-2.,yf-.6,HC*1.3);house(so,mir(crv),yf-.6,yf+2.1,[],HC*1.3,lod=lod,roofc=DKC,rmx=R2(3,99),th=.1);yq=yf+2.2
    if L0:
        for x in(-2.1,2.1): winch(so,x,yq,60.6,1.25,hx('5b7f6a'))
        for q in(1,-1): bitts(so,q*3.6,yq,59,1.4);bitts(so,q*1.4,yq,63.7,1.2)
        anchor(so,s,62.6,5.3,1.25);rail(so,[(p[0],yq,p[1]) for p in offset(mir(crv),-.2)],1.1,2.6,3,.045,closed=True)
    so.mesh(*tube([(0,yq,57.4),(0,yq+9.5,57.4)],[.32,.14],R2(7,4)),FIX,HO,60)
    if L0: so.mesh(*box((0,yq+6.0,57.4),(3.2,.18,.3)),FIX,HO);so.mesh(*box((0,yq+8.4,57.4),(1.4,.14,.24)),FIX,HO);pipe(so,[(0,yq+8,57.4),(0,yq+.2,63)],.03,col=BLK,n=3)
    # cargo deck: longitudinal lines, catwalk, manifold, tank domes, vents
    za,zb=-38,54;pc=[hx('9aa39b'),hx('b9482f'),hx('9aa39b'),hx('c9a23a'),hx('9aa39b'),hx('4f7a94')]
    if L0:
        for x,r,c in zip((-1.9,-1.2,-.5,.35,1.15,1.95),(.24,.17,.26,.26,.17,.22),pc):
            z0,z1=za+abs(x)*1.2,zb-6-abs(x)*7;so.mesh(*tube([(x,y0+.9,z0),(x,y0+.9,z1)],r,7),FIX,c,60)
        for z in np.arange(za+3,zb-8,5.6): so.mesh(*box((0,y0+.33,z),(4.7,.62,.22)),FIX,DKC*.9)
        # catwalk above the pipes
        cy=y0+2.6;so.mesh(*box((0,cy,8),(1.5,.10,90)),FIX,hx('6f8a7c'));rail2(so,[(.72,cy+.05,za+1),(.72,cy+.05,zb-1.2)],h=1.05,sp=6,bars=2,r=.04)
        for z in np.arange(za+3,zb,11.2):
            for q in(1,-1): so.mesh(*cyl((q*.62,y0,z),(q*.62,cy,z),.07,n=4,caps=0),FIX,hx('6f8a7c'))
        # manifold
        for k,z in enumerate((4.2,5.7,7.2,8.7,10.2)):
            c=pc[k%6];so.mesh(*tube([(-7.0,y0+1.45,z),(7.0,y0+1.45,z)],.24,7,caps=False),FIX,c,60)
            for q in(1,-1): so.mesh(*cyl((q*6.9,y0+1.45,z),(q*7.15,y0+1.45,z),.40,n=8),FIX,DK,30);so.mesh(*cyl((q*5.2,y0+1.45,z),(q*5.5,y0+1.45,z),.34,n=7),FIX,hx('a83224'),30);so.mesh(*lathe([(.30,-.03),(.34,0),(.30,.03)],7,(q*5.35,y0+2.15,z)),FIX,hx('a83224'))
        for q in(1,-1): so.mesh(*box((q*6.4,y0+.35,7.2),(1.7,.7,8.6),.08),FIX,DKC*.75,30)
        # expansion trunks/hatches, vent risers, side lines
        for z in np.arange(-31,50,11.5):
            for q in(1,-1):
                x=q*4.9 if z<44 else q*3.6
                if abs(z-7)<6: continue
                so.mesh(*cyl((x,y0,z),(x,y0+1.05,z),.85,n=10,caps=2),FIX,hx('6f8a7c'),40);so.mesh(*box((x+q*0,y0+1.15,z),(.3,.18,1.9)),FIX,DK);xv=q*3.3 if z<44 else q*2.8;so.mesh(*cyl((xv,y0,z+3.1),(xv,y0+3.0,z+3.1),.13,n=5),FIX,hx('a83224') if 0 else HO,60);so.mesh(*cyl((xv,y0+3.0,z+3.1),(xv,y0+3.45,z+3.1),.26,.2,6),FIX,HO,30);so.mesh(*box((x+q*1.4 if z<44 else x,y0+.3,z+4.4),(1.0,.6,1.0),.05),FIX,HO*.8,30)
        for q in(1,-1): so.mesh(*tube([(q*6.9,y0+.45,za+2),(q*6.9,y0+.45,40)],.12,5),FIX,hx('a83224'),60)
        # transverse frames on deck (typical for this type)
        for z in np.arange(-35,52,5.75):
            w=float(np.interp(z,dk.ez,dk.ex))-.6;so.mesh(*box((0,y0+.14,z+1.4),(2*w,.30,.24)),FIX,DKC*1.1)
        crane(so,2.9,y0,13.4,6.2,10.5,math.pi*.98,.10,YEL,.55)
        crane(so,-6.2,y0,-34.5,4.2,6.5,.35,.35,YEL,.38)
    else:
        so.mesh(*box((0,y0+.9,8),(4.2,.7,88)),FIX,hx('9aa39b'));so.mesh(*box((0,y0+1.45,7.2),(14,.5,6.4)),FIX,hx('a85a3c'));so.mesh(*box((0,y0+2.6,8),(1.5,.12,90)),FIX,hx('6f8a7c'));crane(so,2.9,y0,13.4,6.2,10.5,math.pi*.98,.10,YEL,.55,1)
    # deck rails
    k=np.where((e[:,2]<56)&(e[:,2]>-69.8))[0];P=e[k]-[.15,0,0];rail2(so,P,h=1.15,sp=R2(3.4,1e3),bars=R2(3,1),r=R2(.045,.09))
    # aft superstructure
    w0=7.4;za_=-42.5;zb_=-60.5;y=y0;WN=('s',2.5,.75,.95,1.15,.08,LIT,1.4);WF=('f',2.35,.75,.95,1.15,.08,LIT,1.2);WB=('b',2.8,.75,.95,1.15,.08,LIT,1.6)
    lev=[(8.1,za_,-64.5,3.0),(7.5,za_,zb_,2.8),(7.2,za_-.2,zb_+.5,2.8),(6.9,za_-.4,zb_+2,2.8),(6.6,za_-.6,zb_+4,2.8)]
    for i,(w,a,b,h) in enumerate(lev):
        o=mir([(0,a),(w-.5,a),(w,a-.5),(w,b),(0,b)]) if L0 else mir([(0,a),(w,a),(w,b),(0,b)]);y=house(so,o,y,y+h,[WN,WF,WB],HO,lod=lod,ov=R2(.75,0),th=.14,roofc=hx('6f8a7c'),rmx=R2(4.5,99))
        if L0:
            q=offset(o,.62);rail(so,[(p[0],y,p[1]) for p in q],1.05,3.0,3,.036,closed=True)
    # bridge
    b0=mir([(0,za_-.4),(5.2,za_-.4),(6.1,za_-1.4),(6.1,-51),(0,-51)]);b1=mir([(0,za_+.1),(5.4,za_+.1),(6.35,za_-1.2),(6.35,-51),(0,-51)]);house(so,b0,y,y+1.15,[],HO,lod=lod,roof=False)
    y2=house(so,b0,y+1.15,y+2.5,[('a',1.35,1.2,1.15,.08,.05,LIT,.12)],HO,lod=lod,out2=b1,ov=R2(.5,.0),th=.2,roofc=hx('6f8a7c'),rmx=R2(4.5,99))
    # wings
    for q in(1,-1):
        so.mesh(*box((q*7.7,y-.02,za_-1.9),(2.9,.18,2.6)),FIX,HO);so.mesh(*box((q*9.1,y+.55,za_-1.9),(.10,1.1,2.6)),FIX,HO);so.mesh(*box((q*7.7,y+.55,za_-.65),(2.9,1.1,.10)),FIX,HO)
        if L0: so.mesh(*tube([(q*9.0,y-.1,za_-1.9),(q*6.7,y-2.6,za_-1.9)],.09,4),FIX,HO)
    top=y2
    # monkey island: mast, radars, domes
    if L0:
        for q in(1,-1): pipe(so,[(q*1.0,top,-46.6),(q*.28,top+6.4,-46.9)],.13,col=HO,n=5)
        pipe(so,[(0,top,-48.4),(0,top+7.6,-46.9)],.16,col=HO,n=5);so.mesh(*box((0,top+3.2,-46.4),(4.6,.16,1.3)),FIX,HO);so.mesh(*box((0,top+5.4,-46.9),(3.4,.14,.5)),FIX,HO);radar(so,0,top+3.25,-46.0,3.4);radar(so,0,top+5.45,-46.9,2.2);dome(so,3.9,top,-48,.75);dome(so,-3.9,top,-46,.5);rail(so,[(p[0],top,p[1]) for p in offset(b1,.3)],1.05,2.6,2,.034,closed=True)
        for q in(-3.0,3.4): pipe(so,[(q,top,-50),(q,top+5.5,-50.3)],.03,col=HO,n=3)
    else: so.mesh(*cyl((0,top,-47),(0,top+7.6,-47),.4,.15,4,2),FIX,HO,60)
    # funnel casing
    yf_=y0+3.0+.14;FC=hx('1f5fa6');fn=lambda w,a,b:fillet(A([(w,a),(w,b),(-w,b),(-w,a)]),1.0,R2(3,0)) if L0 else A([(w,a),(w,b),(-w,b),(-w,a)])
    for ya,yb,c in((yf_-.2,yf_+8.6,HO),(yf_+8.6,yf_+10.4,FC),(yf_+10.4,yf_+11.6,HO),(yf_+11.6,yf_+13.4,FC),(yf_+13.4,yf_+14.3,HC)): V,F=prism([tuple(p) for p in fn(2.5,-58.9,-64.0)],ya,yb,caps=2);so.mesh(V,F,FIX,c,40)
    if L0:
        for x,z in((-1.1,-60.6),(1.1,-60.6),(0,-62.3)): so.mesh(*cyl((x,yf_+14.3,z),(x,yf_+15.6,z-.35),.38,n=7),FIX,HC,50)
        for q in(1,-1): so.mesh(*[(V,F) for V,F in [box((q*2.52,yf_+6.4,-61.5),(.06,1.6,2.4))]][0],FIX,DKG)
        # poop deck gear
        for q in(1,-1): winch(so,q*3.6,y0,-67,1.1,hx('5b7f6a'));bitts(so,q*6.1,y0,-66.2,1.3);so.mesh(*lathe([(.32,0),(.32,.9),(.62,1.1),(.62,1.5),(0,1.7)],8,(q*4.9,yf_,-62.8)),FIX,HO,40)
        # lifebuoys
        for q in(1,-1):
            for z in(-47,-55): o=Soup();o.mesh(*lathe([(.33,-.06),(.46,0),(.33,.06),(.33,-.06)],8,ax='x'),FIX,ORG,60);so.add(o,None,(q*8.22,y0+1.6,z))
    for q in(1,-1): lifeboat(so,q*8.6,y0+3.14+2.3,-53.5,7.4,lod,True,q)
    navs(so,8.9,y+1.25,za_-1.9,(0,top+7.7,-46.9),.22);lamp(so,(0,yq+9.7,57.4),hx('ffffff'),.22);return so,[]
def ferry(lod=0):
    LM[0]=2.5
    so=Soup();L0=not lod;HB=hx('1c3f74');HO=hx('f1f2f1');DG=hx('4f7064');tol=.07 if L0 else 1.1;mx=8 if L0 else 70;R2=lambda a,b:a if L0 else b;D=8.4;W2=9.25
    dy=lambda t:D+2.6*np.clip((t-.80)/.20,0,1)**1.4
    R_=[dict(y=-3.2,a=-64,b=69.,w=.62,te=.52,pe=1.7,rt=.15,tr=.35),dict(y=-1.,a=-71,b=69.5,w=.92,te=.55,pe=1.7,rt=.55,tr=.28),dict(y=.9,a=-73.4,b=70.2,w=.975,te=.57,pe=1.75,rt=.80,tr=.24),dict(y=3.2,a=-74.6,b=71.4,w=1.,te=.60,pe=1.9,rt=.92,tr=.2),dict(y=lambda t:3.2+(dy(t)-3.2)*.55,a=-75,b=73.2,w=1.,te=.65,pe=2.1,rt=.97,tr=.15),dict(y=dy,a=-75,b=75,w=1.,te=.70,pe=2.3,rt=.98,tr=.12)]
    s=Loft(hullnet(18.5,R_),mir=(0,0));rg=[below(s,1.2,FIX,hx('8a2c1f'),.1),band(s,1.2,1.55,FIX,HO,tol=.1),band(s,5.3,30,FIX,HO,tol=.1),]
    if L0:
        rg.append(band(s,4.85,5.12,FIX,hx('c9302c'),tol=.1))
        for z in np.arange(-66,2,5.2): rg.append(R(fillet(s.map([(z,5.95),(z+3.6,5.95),(z+3.6,7.45),(z,7.45)]),.4,2),FIX,hx('14181c'),-.35,FIX,HO*.8))
        for z in np.arange(8,50,2.6): rg.append(R(s.map([(z+.32*math.cos(t),6.6+.32*math.sin(t)) for t in np.linspace(0,6.283,7)[:-1]]),LIT,GL))
        for z in np.arange(-40,48,6.6): rg.append(R(s.map([(z+.26*math.cos(t),3.6+.26*math.sin(t)) for t in np.linspace(0,6.283,7)[:-1]]),LIT,GL))
        # bow visor joint + pilot door
        rg+=[seam(s.map([(58.0,D+1.2),(60.5,6.),(61.5,2.2)]),.16),R(s.map([(20,2.0),(22.4,2.0),(22.4,4.4),(20,4.4)]),FIX,HB*1.5,-.15,FIX,HB*.5)]
    else: rg+=[R(s.map([(-66,5.95),(2,5.95),(2,7.45),(-66,7.45)]),FIX,hx('30363c')),R(s.map([(8,6.3),(50,6.3),(50,6.9),(8,6.9)]),LIT,GL)]
    e,dk=hull(so,s,rg,(FIX,HB),tol,mx,lod,bulf=lambda z:np.where(np.asarray(z)>48,1.1,.10),deckc=(FIX,DG),cap=.3,capc=HO,deckmx=R2(5,80));Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1])
    so.mesh(*ball((0,-1.9,69.5),1,R2(9,5),R2(6,3),(1.5,1.6,4.2)),FIX,hx('8a2c1f'),60);y0=D-.1
    # stern door with ribs and the portal
    so.mesh(*box((0,4.9,-75.15),(11.5,6.6,.35)),FIX,hx('3b4652'))
    if L0:
        for x in np.linspace(-5,5,6): so.mesh(*box((x,4.9,-75.4),(.35,6.4,.25)),FIX,hx('4d5a68'))
        for q in(1,-1): so.mesh(*box((q*6.3,5.3,-75.3),(.9,7.6,.7)),FIX,HO)
    for q in(1,-1): so.mesh(*box((q*7.6,y0+3.2,-72.8),(1.6,6.6,2.4),.2 if L0 else 0),FIX,HO,30)
    so.mesh(*box((0,y0+6.9,-72.8),(16.8,1.3,2.6),.2 if L0 else 0),FIX,HO,30)
    if L0:
        rail(so,[(-8,y0+7.55,-73.9),(8,y0+7.55,-73.9),(8,y0+7.55,-71.7),(-8,y0+7.55,-71.7)],1.05,2.4,2,.045,closed=True);so.mesh(*cyl((0,y0+7.5,-72.8),(0,y0+12.5,-72.8),.18,.08,6,2),FIX,HO,60);lamp(so,(0,y0+12.6,-72.8),hx('ffffff'),.2)
    # tier 1..4
    wn=lambda sl,p=2.6,w=1.15,h=1.0:[('s',p,w,h,sl,.12,LIT,1.2),('f',2.0,1.2,h,sl,.12,LIT,.35),('b',2.6,w,h,sl,.12,LIT,1.0)]
    t1=[(0,55.5),(2.6,54.9),(5.4,52.6),(7.2,48.8),(8.2,43.5),(8.7,38),(W2-.15,31),(W2-.10,24),(W2-.10,-30),(0,-30)];T=lambda p:mir(p);skirt(so,T([(0,55.5),(2.6,54.9),(5.4,52.6),(6.6,50.3),(0,50.3)]),y0-1.0,y0,HO)
    y1=house(so,T(t1),y0-.3 if False else y0,y0+2.9,wn(1.15),HO,lod=lod,ov=R2(.0,0),th=.16,roofc=DG,rmx=R2(6,99))
    t2=[(0,53.0),(2.6,52.4),(5.0,50.2),(6.9,46.5),(7.3,42),(7.3,-27),(0,-27)];y2=house(so,T(t2),y1,y1+2.8,wn(1.05,2.6,1.4,1.05),HO,lod=lod,ov=R2(1.75,0),th=.16,roofc=DG,rmx=R2(5,99))
    t3=[(0,50.6),(2.6,50.0),(5.0,47.8),(6.6,44.4),(7.0,40),(7.0,-14),(0,-14)];y3=house(so,T(t3),y2,y2+2.8,wn(1.05,2.3),HO,lod=lod,ov=R2(1.0,0),th=.16,roofc=DG,rmx=R2(5,99))
    t4=[(0,48.2),(3.6,47.6),(6.2,45.4),(6.4,42),(6.4,14),(0,14)];y4=house(so,T(t4),y3,y3+2.7,wn(1.05,2.6),HO,lod=lod,ov=R2(.6,0),th=.16,roofc=DG,rmx=R2(5,99))
    b0=mir([(0,47.2),(4.2,46.8),(6.6,45.2),(6.6,38.5),(0,38.5)]);b1=mir([(0,48.0),(4.4,47.6),(7.0,45.7),(7.0,38.5),(0,38.5)]);house(so,b0,y4,y4+1.1,[],HO,lod=lod,roof=False);yb=house(so,b0,y4+1.1,y4+2.5,[('a',1.45,1.3,1.2,.08,.05,LIT,.1)],HO,lod=lod,out2=b1,ov=R2(.5,0),th=.2,roofc=DG,rmx=R2(5,99))
    for q in(1,-1):
        so.mesh(*box((q*8.0,y4+.0,43.6),(2.8,.2,3.0)),FIX,HO);so.mesh(*box((q*8.0,y4+.55,45.05),(2.8,1.1,.1)),FIX,HO);so.mesh(*box((q*9.35,y4+.55,43.6),(.1,1.1,3.0)),FIX,HO)
    # blue-red livery line on the superstructure
    if L0:
        for q in(1,-1): so.mesh(*box((q*(W2-.08),y0+.55,-3.2),(.05,.30,53)),FIX,hx('c9302c'))
    # funnels: twin, raked
    for q in(1,-1):
        P=lambda dz,y:[(q*5.0+x,y,z+dz) for x,z in((-1.5,-15.6),(-1.5,-22.2),(1.5,-22.2),(1.5,-15.6))];lv=[(y2-.2,0,HO),(y2+5.4,-.7,HO),(y2+7.4,-.95,HB),(y2+8.1,-1.05,hx('c9302c')),(y2+9.6,-1.25,HB),(y2+10.3,-1.3,hx('15171b'))]
        for (ya,da,_),(yb_,db,c) in zip(lv[:-1],lv[1:]):
            a,b=P(da,ya),P(db,yb_);so.mesh(a+b,[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],FIX,c)
        so.mesh(P(-1.3,y2+10.3),[(3,2,1,0)],FIX,hx('15171b'))
        if L0:
            for dz in(-18.6,-21.4): so.mesh(*cyl((q*5.0,y2+10.3,dz),(q*5.0,y2+11.4,dz-.4),.42,n=7),FIX,BLK,50)
            so.mesh(*box((q*6.52,y2+3.4,-19.2),(.08,1.8,3.2)),FIX,DKG)
    # orientation fix for the raked funnel boxes happens in fixwind()
    # lifeboats
    for q in(1,-1):
        for z in((28,16.5,5) if L0 else (25,5)): lifeboat(so,q*8.75,y2+1.9,z,8.2,lod,True,q)
        if L0:
            for z in(-9,-11,-13): so.mesh(*cyl((q*8.4,y2+.5,z-.7),(q*8.4,y2+.5,z+.7),.42,n=8),FIX,HO,50)
    # masts, radars
    if L0:
        for q in(1,-1): pipe(so,[(q*1.1,yb,41.6),(q*.3,yb+7.0,40.8)],.15,col=HO,n=5)
        pipe(so,[(0,yb,39.4),(0,yb+8.4,40.7)],.18,col=HO,n=5);so.mesh(*box((0,yb+3.4,41.4),(5.0,.16,1.4)),FIX,HO);so.mesh(*box((0,yb+5.8,40.9),(3.4,.14,.5)),FIX,HO);radar(so,0,yb+3.5,41.7,3.6);radar(so,0,yb+5.9,40.9,2.4);dome(so,4.2,yb,40.5,.8);dome(so,-4.2,yb,42.5,.55);rail(so,[(p[0],yb,p[1]) for p in offset(b1,.3)],1.05,2.6,2,.036,closed=True)
        for t,y,o in((t1,y1,-.25),(t2,y2,1.55),(t3,y3,.85),(t4,y4,.45)): q=[p for p in t];rail(so,[(p[0],y,p[1]) for p in offset(mir(q),o)],1.1,3.6,3,.04,closed=True)
        anchor(so,s,64.5,7.2,1.3)
        zf=60.5;winch(so,2.3,Y(2,zf),zf,1.2,hx('5b7f6a'));winch(so,-2.3,Y(2,zf),zf,1.2,hx('5b7f6a'));bitts(so,1.5,Y(1,66),66,1.3);bitts(so,-1.5,Y(1,66),66,1.3);so.mesh(*tube([(0,Y(0,63),63.),(0,Y(0,63)+8,63.)],[.26,.12],6),FIX,HO,60);lamp(so,(0,Y(0,63)+8.1,63.),hx('ffffff'),.2)
        # sun deck: benches, skylights, vents
        for z in np.arange(-11,12,4.4):
            for x in(-2.6,2.6): so.mesh(*box((x,y3+.42,z),(2.6,.10,.6)),WOOD,TEAK);so.mesh(*box((x,y3+.2,z),(2.2,.36,.12)),FIX,DKG)
        for z in(20,26,32): so.mesh(*box((0,y4+.45,z),(3.6,.9,2.6),.2),FIX,HO*.9,30)
        for x,z in((3.8,18),(-3.8,18),(4,29),(-4,29)): so.mesh(*lathe([(.35,0),(.35,1.0),(.75,1.25),(.75,1.7),(0,1.95)],8,(x,y4,z)),FIX,HO,40)
        k=np.where(e[:,2]<-31)[0];rail2(so,e[k]-[.2,0,0],h=1.15,sp=3.2,bars=3,r=.045)
    if not L0: so.mesh(*cyl((0,yb,40.7),(0,yb+8.4,40.7),.4,.15,3,0),FIX,HO,60)
    # wagons and trailers on the open aft deck
    cs=[hx('a8472c'),hx('4b5b66'),hx('2f6f9e'),hx('8a8f93'),hx('b98a2f'),hx('5f7a4a')];j=0
    for x in(-5.6,-1.9,1.9,5.6):
        for z in(-39,-53) if L0 else (-46,):
            c=cs[j%6];j+=1;l=12.2 if L0 else 25
            if j%4==1 and L0: so.mesh(*cyl((x,y0+2.35,z-5.9),(x,y0+2.35,z+5.9),1.35,n=12),FIX,c,50);so.mesh(*box((x,y0+.8,z),(2.2,.3,12.2)),FIX,DK);so.mesh(*cyl((x,y0+3.6,z),(x,y0+4.0,z),.4,n=7,caps=2),FIX,c)
            else: container(so,x,y0+.85,z,c,l,lod)
            if L0:
                for q in(-4.2,4.2): so.mesh(*box((x,y0+.40,z+q),(2.1,.75,1.9)),FIX,BLK)
    navs(so,9.4,y4+1.35,43.6,(0,yb+8.5,40.7),.24);return so,[]
def cranship(lod=0):
    """offshore crane vessel"""
    LM[0]=2.5
    so=Soup();L0=not lod;HC=hx('b5341c');HO=hx('f0eee6');DG=hx('3f6b5a');YL=hx('e8a51c');tol=.08 if L0 else 1.2;mx=8 if L0 else 60;R2=lambda a,b:a if L0 else b;D=6.4;B=29.
    dy=lambda t:D+3.6*np.clip((t-.74)/.10,0,1)**1.0*.85+.6*np.clip((t-.85)/.15,0,1)
    R_=[dict(y=-3.2,a=-52,b=55.,w=.86,te=.72,pe=1.9,rt=.85,tr=.1),dict(y=-1.,a=-57,b=55.5,w=.99,te=.73,pe=2.,rt=.94,tr=.08),dict(y=1.0,a=-59.2,b=56.2,w=1.,te=.74,pe=2.1,rt=.97,tr=.07),dict(y=3.,a=-59.8,b=57.2,w=1.,te=.76,pe=2.2,rt=.985,tr=.06),dict(y=lambda t:3+(dy(t)-3)*.55,a=-60,b=58.6,w=1.,te=.78,pe=2.35,rt=.99,tr=.05),dict(y=dy,a=-60,b=60,w=1.,te=.80,pe=2.5,rt=.99,tr=.05)]
    s=Loft(hullnet(B,R_),mir=(0,0));rg=[below(s,1.3,FIX,hx('5e1f1a'),.1),band(s,1.3,1.65,FIX,HO,tol=.1)]
    if L0:
        for z in np.arange(-54,28,6.5): rg.append(R(s.map([(z,2.6),(z+.5,2.6),(z+.5,D-.7),(z,D-.7)]),FIX,BLK,.10,FIX,BLK))
        for z in np.arange(30,46,2.6): rg.append(R(s.map([(z+.3*math.cos(t),7.0+.3*math.sin(t)) for t in np.linspace(0,6.283,8)[:-1]]),LIT,GL))
    e,dk=hull(so,s,rg,(FIX,HC),tol,mx,lod,bulf=lambda z:np.where(np.asarray(z)>31,1.0,.15),deckc=(FIX,DG),cap=.35,capc=HC,deckmx=R2(5,80));Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1]);y0=D-.15
    # accommodation block
    skirt(so,mir([(0,45),(10.9,45),(10.9,43),(0,43)]),y0-1.2,y0,HO);ya=y0;wn=[('s',2.6,.85,1.0,1.1,.08,LIT,1.2),('f',2.5,.85,1.0,1.1,.08,LIT,1.2),('b',2.9,.85,1.0,1.1,.08,LIT,1.6)]
    y=ya
    for i,(w,a,b,h) in enumerate(((12.4,45,26,3.4),(11.8,44.4,27,2.8),(11.4,44,27.5,2.8),(11.0,43.6,28,2.8),(10.4,43.2,29,2.8))):
        o=mir([(0,a),(w-1.2,a),(w,a-1.2),(w,b),(0,b)]) if L0 else mir([(0,a),(w,a),(w,b),(0,b)]);y=house(so,o,y,y+h,wn,HO,lod=lod,ov=R2(.7,0),th=.15,roofc=DG,rmx=R2(5,99))
        if L0: rail(so,[(p[0],y,p[1]) for p in offset(o,.55)],1.05,3.4,2 if i<4 else 3,.04,closed=True)
    b0=mir([(0,42.6),(7.6,42.6),(9.2,41.0),(9.2,33),(0,33)]);b1=mir([(0,43.4),(7.9,43.4),(9.8,41.5),(9.8,33),(0,33)]);house(so,b0,y,y+1.1,[],HO,lod=lod,roof=False);yb=house(so,b0,y+1.1,y+2.55,[('a',1.5,1.35,1.25,.08,.05,LIT,.1)],HO,lod=lod,out2=b1,ov=R2(.5,0),th=.2,roofc=DG,rmx=R2(5,99))
    # helideck over the bow
    hc=A([0,yb-.6,54.5]);rh=10.4;oc=[(hc[0]+rh*math.cos(a),hc[2]+rh*math.sin(a)) for a in np.arange(8)*math.pi/4+math.pi/8];V,F=prism(oc,hc[1]-.45,hc[1],caps=1);so.mesh(V,F,FIX,HO,0)
    gn=hx('2f6e4f');rgs=[]
    if L0:
        C=lambda r,n=24:circ(0,hc[2],r,n);rgs=[R(C(9.3),FIX,HO,hole=C(8.9)),R(C(5.6),FIX,YL,hole=C(4.9)),R(A([(-1.5,-2),(-.9,-2),(-.9,-.3),(.9,-.3),(.9,-2),(1.5,-2),(1.5,2),(.9,2),(.9,.3),(-.9,.3),(-.9,2),(-1.5,2)])+[0,hc[2]],FIX,HO)]
    deckcap(so,A(oc),hc[1]+.01,FIX,gn,R2(5,None),rgs)
    if L0:
        n_=offset(A(oc),1.3);V=[(p[0],hc[1]-.05,p[1]) for p in oc]+[(p[0],hc[1]+.25,p[1]) for p in n_]
        for i in range(8): j=(i+1)%8;so.mesh(*tube([V[8+i],V[8+j]],.06,3,caps=False),FIX,YL);so.mesh(*tube([V[i],V[8+i]],.06,3),FIX,YL);[so.mesh(*tube([A(V[i])*(1-f)+A(V[j])*f,A(V[8+i])*(1-f)+A(V[8+j])*f],.04,3),FIX,YL) for f in(.33,.67)]
        for q in(1,-1):
            for z,z2 in((48.5,46.5),(56.5,52)): yy=Y(q*4,z2);so.mesh(*tube([(q*5.6,hc[1]-.4,z),(q*4.6,yy,z2)],.30,6,caps=False),FIX,HO,60)
            so.mesh(*tube([(q*5.6,hc[1]-.4,56.5),(q*4.6,Y(4,46.5),46.5)],.18,5,caps=False),FIX,HO,60);so.mesh(*tube([(q*5.4,hc[1]-.6,48.5),(q*5.4,hc[1]-.6,58)],.22,4),FIX,HO,0)
        so.mesh(*box((0,hc[1]-.45,44.6),(3,.15,2.4)),FIX,DG)
    else:
        for q in(1,-1): so.mesh(*tube([(q*5.6,hc[1]-.4,53),(q*4.6,Y(4,50),50)],.4,3),FIX,HO)
    # mast, domes, funnels
    if L0:
        for q in(1,-1): pipe(so,[(q*1.1,yb,36.5),(q*.3,yb+7,36)],.15,col=HO,n=5);dome(so,q*6.2,yb,36,1.05);so.mesh(*lathe([(.3,0),(.3,.9),(.6,1.1),(.6,1.5),(0,1.7)],8,(q*3.6,yb,34.4)),FIX,HO,40)
        pipe(so,[(0,yb,34.6),(0,yb+8.5,36)],.18,col=HO,n=5);so.mesh(*box((0,yb+3.6,36.6),(5,.16,1.3)),FIX,HO);radar(so,0,yb+3.7,36.8,3.4);so.mesh(*box((0,yb+5.9,36.1),(3.2,.14,.5)),FIX,HO);radar(so,0,yb+6,36.1,2.2);rail(so,[(p[0],yb,p[1]) for p in offset(b1,.3)],1.05,2.8,2,.036,closed=True)
    else: so.mesh(*cyl((0,yb,36),(0,yb+8.5,36),.4,.15,4,2),FIX,HO,60)
    for q in(1,-1):
        for ya_,yb_,c in((ya+3.2,ya+15.2,HO),(ya+15.2,ya+17.2,HC),(ya+17.2,ya+18.2,BLK)): so.mesh(*box((q*9.2,(ya_+yb_)/2,23.6),(3.2,yb_-ya_,3.6),0),FIX,c)
        so.mesh(*box((q*9.2,ya+1.7,23.4),(4.6,3.4,5.0)),FIX,HO)
        if L0: so.mesh(*cyl((q*9.2,ya+18.2,23.6),(q*9.2,ya+19.6,23.3),.5,n=7),FIX,BLK,50)
        for z in((38,30) if L0 else (34,)): lifeboat(so,q*13.6,ya+5.6,z,8.0,lod,True,q)
    # revolving crane
    cz=-34;y1=y0+11.5;n=R2(18,8)
    so.mesh(*lathe([(7.2,0),(6.2,2.2),(5.6,4.0),(5.6,10.6),(6.3,11.2),(6.3,11.5),(0,11.5)],n,(0,y0,cz)),FIX,YL,35)
    if L0:
        so.mesh(*lathe([(5.68,8.0),(5.68,8.9)],n,(0,y0,cz)),FIX,BLK,60);rail(so,[(6.1*math.cos(a),y0+4.0,cz+6.1*math.sin(a)) for a in np.arange(14)/14*6.283],1.1,3.0,2,.045,closed=True,col=YL)
        for a in np.arange(8)/8*6.283: V,F=box((0,1.6,0),(.25,3.6,1.6),0,top=(1,.2));so.mesh(V@rot('y',-a).T@np.eye(3)+A([7.0*math.cos(a)*1.0,y0,cz+7.0*math.sin(a)]),F,FIX,YL*.9) if False else None
    so.mesh(*box((0,y1+.6,cz),(12.4,1.2,14.0),.15 if L0 else 0),FIX,YL*.92,30);so.mesh(*box((0,y1+4.0,cz-3.2),(10.4,5.6,7.4),.25 if L0 else 0),FIX,YL,30);so.mesh(*box((0,y1+3.0,cz-8.0),(11.6,4.6,2.6),.3 if L0 else 0),FIX,hx('3c4046'),30)
    so.mesh(*box((4.9,y1+3.0,cz+4.6),(2.6,3.4,3.4),.15 if L0 else 0),FIX,HO,30);so.mesh(*box((4.9,y1+3.5,cz+6.33),(2.1,1.6,.05)),LIT,GL);so.mesh(*box((6.23,y1+3.5,cz+4.7),(.05,1.6,2.6)),LIT,GL)
    bA=A([0,y1+2.2,cz+6.4]);el=math.radians(37);Lb=66.;bd=A([0,math.sin(el),math.cos(el)]);tip=bA+bd*Lb;ap=A([0,y1+22.5,cz-6.5])
    if L0:
        for q in(1,-1):
            o=Soup();lattice(o,bA+[q*3.2,0,0],bA+bd*Lb*.30+[q*1.5,0,0],.8,2.0,1.8,5,.16,YL,up=(0,1,0));so.add(o)
        lattice(so,bA+bd*Lb*.28,tip,4.2,4.2,1.6,13,.20,YL)
        so.mesh(*box(bA+bd*Lb*.29,(6.0,1.2,1.2)),FIX,YL)
        for q in(1,-1): so.mesh(*tube([(q*4.4,y1+1.2,cz+3.6),ap+[q*1.6,0,0]],.42,6),FIX,YL,60);so.mesh(*tube([(q*4.4,y1+6.6,cz-6.6),ap+[q*1.6,0,0]],.36,6),FIX,YL,60)
        so.mesh(*cyl(ap-[2.2,0,0],ap+[2.2,0,0],.62,n=9),FIX,YL*.9,50)
        for f in(.55,.80,.97):
            for q in(.9,-.9): so.mesh(*tube([ap+[q,.3,0],bA+bd*Lb*f+[q*.7,1.3,-.6]],.055,3,caps=False),FIX,BLK)
        for q in(.35,-.35): so.mesh(*tube([tip+[q,0,.4],(q,y0+17,tip[2]+.4)],.05,3,caps=False),FIX,BLK)
        so.mesh(*box((0,y0+15.6,tip[2]+.4),(1.3,2.8,1.0),.25),FIX,YL,30);so.mesh(*tube(smooth([(0,y0+14.2,tip[2]+.4),(0,y0+13.2,tip[2]+.4),(.55,y0+12.5,tip[2]+.4),(0,y0+11.9,tip[2]+.4),(-.65,y0+12.4,tip[2]+.4)],2),.22,5),FIX,DK,60)
        so.mesh(*cyl(tip-[1.1,0,0],tip+[1.1,0,0],.9,n=9),FIX,DK,40);lamp(so,tip+[0,1.2,0],hx('ff1a10'),.28)
        lattice(so,(0,y0,8.5),(0,bA[1]+math.tan(el)*(8.5-bA[2])*0+y0+4.0,8.5),1.2,1.2,1.2,2,.12,YL,up=(0,0,1)) if False else None
    else:
        lattice(so,bA,tip,4.6,4.2,1.6,3,.2,YL,lod=1)
        for q in(1,-1): so.mesh(*tube([(q*4.4,y1+1.2,cz+3.6),ap],.5,3),FIX,YL);so.mesh(*tube([(q*4.4,y1+6.6,cz-6.6),ap],.45,3),FIX,YL)
        so.mesh(*tube([ap,bA+bd*Lb*.9+[0,1.3,0]],.09,3,caps=False),FIX,BLK);so.mesh(*tube([tip,(0,y0+13,tip[2])],.12,3),FIX,BLK)
    # deck cargo
    if L0:
        for r_,c in enumerate((6,5,4)):
            for k in range(c): x=-9.4+(k-(c-1)/2)*1.06;so.mesh(*cyl((x,y0+.70+r_*.92,-16),(x,y0+.70+r_*.92,14),.5,n=8,caps=0),FIX,hx('5d5148'),60);[so.mesh(*lathe([(.5,0),(.40,0),(.40,-1.0*sg)] if 1 else 0,8,(x,y0+.70+r_*.92,zz),ax='z'),FIX,DK,0) for zz,sg in((14,1),)];so.mesh(*cyl((x,y0+.70+r_*.92,-15.95),(x,y0+.70+r_*.92,-16),.5,n=8,caps=2),FIX,BLK)
        for z in(-13,-1,11):
            for x in(-12.8,-6.0): so.mesh(*box((x,y0+1.4,z),(.25,2.8,.3)),FIX,YL)
        container(so,8.6,y0,12.5,hx('2f6f9e'),6.1);container(so,11.2,y0,12.5,hx('b98a2f'),6.1);container(so,8.6,y0+2.62,12.5,hx('a8472c'),6.1);container(so,11.2,y0,4.6,hx('8a8f93'),6.1)
        for z in(-4.5,-11.5): # cable reels
            for x in(8.2,11.6): so.mesh(*lathe([(2.2,x-1.25),(2.2,x-1.05),(1.2,x-1.05),(1.2,x+1.05),(2.2,x+1.05),(2.2,x+1.25)],12,(0,y0+2.2,z),ax='x'),FIX,hx('9a6a3c') if x<10 else hx('d9d4c8'),30);so.mesh(*cap([(y_,z_) for z_,y_ in circ(0,0,2.2,12)] and [(z+2.2*math.cos(a),y0+2.2+2.2*math.sin(a)) for a in np.arange(12)/12*6.283],x+1.25,1,'x'),FIX,hx('8a5c33'));so.mesh(*cap([(z+2.2*math.cos(a),y0+2.2+2.2*math.sin(a)) for a in np.arange(12)/12*6.283],x-1.25,-1,'x'),FIX,hx('8a5c33'))
        crane(so,-12.6,y0,19.5,6.5,15,math.pi*.93,.22,YL,.7)
        for q in(1,-1):
            for z in(-55,-50): winch(so,q*8.8,y0,z,1.5,hx('5b7f6a'))
            for z in(-57,-20,10,26): bitts(so,q*13.4,y0,z,1.4)
            zf=50;winch(so,q*3.2,Y(3,zf),zf,1.3,hx('5b7f6a'))
        anchor(so,s,51,7.6,1.4);k=np.where(e[:,2]<29)[0];rail2(so,e[k]-[.25,0,0],h=1.15,sp=3.8,bars=3,r=.045);rail(so,[(-13.9,y0,-59.7),(13.9,y0,-59.7)],h=1.15,sp=3.8,bars=3,r=.045)
    else: so.mesh(*box((-9.4,y0+1.5,-1),(6,3,30)),FIX,hx('5d5148'));so.mesh(*box((9.9,y0+2.0,12.5),(5,4,6)),FIX,hx('2f6f9e'));so.mesh(*box((9.9,y0+2.0,-8),(6,4,11)),FIX,hx('9a6a3c'));crane(so,-12.6,y0,19.5,6.5,15,math.pi*.93,.22,YL,.7,1)
    navs(so,10.2,y+1.6,40,(0,yb+8.6,36),.24);return so,[]
