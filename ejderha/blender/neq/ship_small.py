from sea import *
def loftup(so,rails_,regsf,base,tol,mx,lod,crown=.12,top=None,rows=0,L=None):
    """smooth superstructure: rails = outlines (x,z,y) bottom->top, half; returns loft + roof deck"""
    s=Loft(np.stack([A([(x,y,z) for x,z,y in r],float) for r in rails_],1),mir=(1,1));rg=regsf(s);
    for r in rg: r.poly[np.abs(r.poly[:,0])<.02,0]=0;r.poly[np.abs(r.poly[:,0]-s.Um)<.02,0]=s.Um
    h=Soup();Uk=shell(h,s,rg,base,tol,mx,rows=rows);so.both(h);e=s.P(Uk,np.full(len(Uk),s.Vm));d=Deck(e,lambda z:crown+0*z,2.4);d.ta=.8;deck_with_hole(so,d,None,[],top or base,tol,mx);return s,d
def bandz(s,y0,y1,z1,mat,col,d=0,tol=.03,slant=0.):
    """window band from the front centre aft to z1; slant moves the upper end"""
    a=lvl(s,y0,z1,1e9,90);b=lvl(s,y1,z1+slant,1e9,90);return R(np.concatenate([simp(s,a,tol),simp(s,b,tol)[::-1]]),mat,col,d)
def cutband(s,y0,y1,za,zb,mat,col,d=0,tol=.03,sl=0.):
    a=lvl(s,y0,za,zb,90);b=lvl(s,y1,za+sl,zb+sl,90);return R(np.concatenate([simp(s,a,tol),simp(s,b,tol)[::-1]]),mat,col,d)
def yacht(lod=0):
    so=Soup();L0=not lod;tol=.02 if L0 else .22;mx=1.5 if L0 else 9;W=WH*1.0;TE=hx('b0814e')
    dy=lambda t:1.95+1.25*np.clip((t-.15)/.85,0,1)**1.7
    R_=[dict(y=-1.1,a=-11.5,b=8.5,w=.10,te=.3,pe=1.6,rt=.6,tr=.4),dict(y=-.55,a=-12.2,b=10.3,w=.72,te=.35,pe=1.7,rt=.85,tr=.3),dict(y=.02,a=-12.4,b=11.4,w=.90,te=.42,pe=1.75,rt=.92,tr=.3),dict(y=.18,a=-12.4,b=11.6,w=.935,te=.43,pe=1.8,rt=.92,tr=.3),dict(y=lambda t:.18+(dy(t)-.18)*.5,a=-12.4,b=12.7,w=.97,te=.46,pe=1.95,rt=.93,tr=.3),dict(y=lambda t:dy(t)-.12,a=-12.4,b=13.7,w=1.,te=.52,pe=2.2,rt=.93,tr=.3),dict(y=lambda t:dy(t)+.18,a=-12.4,b=14.,w=1.,te=.54,pe=2.3,rt=.93,tr=.3)]
    s=Loft(hullnet(6.5,R_),mir=(0,0));rg=[below(s,.10,FIX,hx('5a1a18')),band(s,.10,.24,FIX,hx('101a2c'))]
    if L0:
        for a,b in((-4.5,-2.2),(-1.9,.4),(.7,3.0)): rg.append(R(fillet(s.map([(a+.0,1.05),(b-.0,1.10),(b+.35,1.62),(a+.35,1.57)]),.12,2),GLASS,GL,-.02,FIX,BLK))
        for z in(4.3,5.4,6.5): rg.append(R(s.map([(z+.30*math.cos(t),1.50+.17*math.sin(t)) for t in np.linspace(0,6.283,10)[:-1]]),GLASS,GL,-.02,FIX,BLK))
        rg.append(cutband(s,1.78,1.84,-12.2,9.5,CHR,CRM)) if False else None
        # sheer line in dark
        T=np.linspace(0,1,40);b=s.PN(np.linspace(0,s.Um,40),np.full(40,s.Vm))[0];V=s.Vm-.26;l=np.stack([np.linspace(0,s.Um,30),np.full(30,V)],1);rg.append(R(np.concatenate([simp(s,l,.01),simp(s,l+[0,.07],.01)[::-1]]),CHR,CRM))
    else: rg.append(R(s.map([(-4.5,1.05),(3.0,1.1),(3.3,1.62),(-4.2,1.57)]),GLASS,GL))
    e,dk=hull(so,s,rg,(FIX,W),tol,mx,lod,bul=.18,deckc=(WOOD,TE),cap=.14,capc=W,deckmx=1.5 if L0 else 30);Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1])
    # swim platform
    V,F=prism(rnd([(0,-12.3),(2.75,-12.3),(2.75,-13.75),(0,-13.95)],.4,2),.28,.50);so.mesh(V,F,FIX,W,30);so.mesh(*cap(rnd([(0,-12.4),(2.6,-12.4),(2.6,-13.62),(0,-13.8)],.35,2),.515),WOOD,TE)
    # main saloon
    lo=[(0,7.4),(1.0,7.2),(1.85,6.0),(2.28,4.0),(2.42,1.0),(2.42,-3.0),(2.40,-6.6),(2.1,-7.3),(0,-7.4)];up=[(0,4.9),(.95,4.75),(1.68,4.0),(2.08,2.6),(2.28,.2),(2.30,-3.0),(2.30,-6.9),(2.05,-7.6),(0,-7.7)]
    mk=lambda P,Q,f,y:[(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f,y) for p,q in zip(P,Q)]
    ya,yb=1.85,4.45
    def rm(q):
        r=[bandz(q,3.0,4.12,-6.4,FIX,BLK,-.015 if L0 else 0,slant=-.35)]
        if L0:
            cz=[(4.05,9),(1.6,3.95),(-1.0,1.5),(-3.6,-1.1),(-6.3,-3.7)]
            for a,b in cz: r.append(R(clipz(q,r[0].poly.copy(),a,b),LIT if b<4 else GLASS,GL,-.03,FIX,BLK)) if False else r.append(cutband(q,3.06,4.06,a,b,LIT,GL,-.03,sl=-.28) if b<8 else bandz(q,3.06,4.06,a,GLASS,GL,-.03,slant=-.28))
        else: r[0].mat=LIT;r[0].col=GL
        return r
    m,_=loftup(so,[mk(lo,up,0,ya),mk(lo,up,.35,ya+.35*(yb-ya)),mk(lo,up,.7,ya+.7*(yb-ya)),mk(lo,up,1,yb)],rm,(FIX,W),tol,mx,lod)
    # upper deck slab with aft overhang
    sl=rnd([(0,5.4),(1.3,5.1),(2.3,3.6),(2.85,1.2),(2.95,-3),(2.85,-9.4),(2.2,-10.4),(0,-10.7)],.7 if L0 else 0,2) if L0 else mir([(0,5.4),(1.3,5.1),(2.85,1.2),(2.95,-3),(2.85,-9.6),(0,-10.7)]);V,F=prism([tuple(p) for p in sl],4.30,4.55,caps=1);so.mesh(V,F,FIX,W,40);deckcap(so,sl,4.55,WOOD,TE,1.6 if L0 else None)
    for q in(1,-1): so.mesh(*cyl((q*2.5,2.0,-9.9),(q*2.55,4.3,-10.0),.06,n=6 if L0 else 3,caps=0),CHR,CRM,60)
    # skylounge / wheelhouse
    lo2=[(0,4.3),(.95,4.1),(1.7,2.9),(2.0,1.2),(2.05,-1.0),(2.05,-3.0),(1.9,-3.7),(0,-3.8)];up2=[(0,1.9),(.9,1.75),(1.5,1.0),(1.78,-.2),(1.85,-1.6),(1.85,-3.3),(1.75,-4.0),(0,-4.1)];y0,y1=4.5,6.55
    def r2(q):
        r=[bandz(q,5.22,6.32,-3.0,FIX,BLK,-.012 if L0 else 0,slant=-.4)]
        if L0: r+=[bandz(q,5.28,6.26,1.35,GLASS,GL,-.028,slant=-.5),cutband(q,5.28,6.26,-1.0,1.25,LIT,GL,-.028,sl=-.45),cutband(q,5.28,6.26,-2.9,-1.1,LIT,GL,-.028,sl=-.40)]
        else: r[0].mat=GLASS;r[0].col=GL
        return r
    loftup(so,[mk(lo2,up2,0,y0),mk(lo2,up2,.35,y0+.35*(y1-y0)),mk(lo2,up2,.7,y0+.7*(y1-y0)),mk(lo2,up2,1,y1)],r2,(FIX,W),tol,mx,lod)
    ht=rnd([(0,2.3),(1.1,2.1),(1.85,.8),(2.15,-1.2),(2.15,-6.2),(1.6,-6.9),(0,-7.0)],.6,2) if L0 else mir([(0,2.3),(1.1,2.1),(2.15,-1.2),(2.15,-6.4),(0,-7.0)]);V,F=prism([tuple(p) for p in ht],6.52,6.70);so.mesh(V,F[:-2],FIX,W,40);deckcap(so,ht,6.70,FIX,W,1.8 if L0 else None);so.mesh(*cap(ht,6.52,-1),FIX,W*.9)
    for q in(1,-1):
        P=[(q*2.0,4.55,-5.2),(q*2.0,4.55,-6.4),(q*1.95,6.55,-6.6),(q*1.95,6.55,-5.7)];o=Soup();V=A(P);V2=V-[q*.14,0,0];o.mesh(np.concatenate([V,V2]),[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(3,7,4,0)],FIX,W);P_,N,C,M=o.arr();c=P_.reshape(-1,3).mean(0);fn=np.cross(P_[:,1]-P_[:,0],P_[:,2]-P_[:,0]);b=(fn*(P_.mean(1)-c)).sum(1)<0;P_[b]=P_[b][:,::-1];so.tris(P_,M,C)
    # radar arch + domes
    so.mesh(*box((0,7.25,-3.4),(.5,1.15,.9),.08 if L0 else 0,top=(.6,.55)),FIX,W,30);so.mesh(*cyl((0,7.8,-3.5),(0,9.4,-3.75),.05,n=4),FIX,W,60)
    if L0:
        so.mesh(*box((0,7.78,-3.35),(2.6,.09,.38),.03),FIX,W,30);radar(so,0,7.82,-3.1,1.5);dome(so,1.1,7.82,-3.4,.33);dome(so,-1.1,7.82,-3.4,.33)
        for q in(1,-1): pipe(so,[(q*.9,6.7,-2.2),(q*.95,9.2,-2.5)],.014,col=WH*.8,n=3)
        # sun deck furniture, sun pads, tender
        so.mesh(*box((0,4.80,-9.2),(3.2,.5,.8),.12),FIX,hx('d9d4c8'),40);so.mesh(*box((0,5.15,-9.55),(3.2,.55,.18),.07),FIX,hx('d9d4c8'),40)
        for x in(-1.15,1.15): so.mesh(*box((x,4.78,-7.4),(.8,.45,1.9),.1),FIX,hx('d9d4c8'),40)
        so.mesh(*box((0,4.95,-7.5),(.8,.06,1.3),.02),WOOD,TE*.8,30);so.mesh(*cyl((0,4.55,-7.5),(0,4.95,-7.5),.06,n=6),CHR,CRM,60)
        yb_=Y(0,8.6);so.mesh(*box((0,yb_+.28,8.4),(2.3,.42,1.9),.14),FIX,hx('d9d4c8'),40);so.mesh(*box((0,yb_+.22,-10.6),(3.6,.45,.8),.12),FIX,hx('d9d4c8'),40)
        winch(so,0,Y(0,11.6),11.6,.35);
        # stainless rails
        k=np.where((e[:,2]>-2)&(e[:,0]>.02))[0];path=e[k];path=np.stack([path[:,0]-.10,path[:,1],path[:,2]],1);path=np.concatenate([path[::1],[[.0,e[-1][1],e[-1][2]-.2]]]);rail2(so,path,h=.85,sp=1.5,bars=3,r=.022,mat=CHR,col=CRM)
        q=[p for p in sl if p[1]<-3.9];o=offset(sl,-.12);q=[(p[0],4.55,p[1]) for p in o if p[1]<-4.2];i=int(np.argmax([abs(q[(j+1)%len(q)][2]-q[j][2])+abs(q[(j+1)%len(q)][0]-q[j][0]) for j in range(len(q))]));q=q[i+1:]+q[:i+1];rail(so,q,h=.9,sp=1.4,bars=3,r=.02,mat=CHR,col=CRM)
    else: so.mesh(*box((0,4.85,-8.6),(3.0,.6,1.6)),FIX,hx('d9d4c8'))
    navs(so,2.35,4.9,1.6,(0,9.5,-3.76),.09);return so,[]
def sail(so,luff,leech,cam,nu,nv,side=1,col=hx('f4f1e8'),battens=(),off=.0):
    """luff/leech: functions v->point (3), camber fraction of the chord towards side*x"""
    vs=sorted(set(list(np.linspace(0,1,nv+1))+[b+d for b in battens for d in(-.006,.006)]));G=[]
    for v in vs:
        a,b=A(luff(v)),A(leech(v));c=np.linalg.norm(b-a);r=[]
        for u in np.linspace(0,1,nu+1): p=a+(b-a)*u;p=p+A([side,0,0])*cam*c*math.sin(math.pi*u**.75)*(1-.25*v);r.append(p)
        G.append(r)
    G=A(G);o=Soup();m,n=G.shape[:2];du=np.gradient(G,axis=1);dv=np.gradient(G,axis=0);N=nz(np.cross(du,dv))
    for i in range(m-1):
        bt=any(abs((vs[i]+vs[i+1])/2-b)<.003 for b in battens);c=col*(.55 if bt else 1)
        for j in range(n-1):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            for t in((0,1,2),(0,2,3)): o.tris([[G[q[k]] for k in t]],SAIL,c,[[N[q[k]] for k in t]]);o.tris([[G[q[k]]-N[q[k]]*.02 for k in t[::-1]]],SAIL,c,[[-N[q[k]] for k in t[::-1]]])
    so.add(o)
def sailer(lod=0):
    so=Soup();L0=not lod;tol=.014 if L0 else .12;mx=1.0 if L0 else 5;TE=hx('b98a55');BL=hx('1c3f7a')
    dy=lambda t:1.12+.42*np.clip((t-.2)/.8,0,1)**1.6+.05*np.clip((.2-t)/.2,0,1)
    R_=[dict(y=-.75,a=-4.2,b=4.6,w=.06,te=.3,pe=1.7,rt=.4,tr=.5),dict(y=-.62,a=-5.8,b=5.6,w=.50,te=.32,pe=1.6,rt=.45,tr=.5),dict(y=-.25,a=-6.8,b=6.5,w=.84,te=.36,pe=1.6,rt=.60,tr=.45),dict(y=.12,a=-7.15,b=6.85,w=.93,te=.40,pe=1.65,rt=.68,tr=.42),dict(y=lambda t:.12+(dy(t)-.12)*.5,a=-7.2,b=7.2,w=.985,te=.42,pe=1.75,rt=.72,tr=.42),dict(y=dy,a=-7.05,b=7.5,w=1.,te=.44,pe=1.85,rt=.74,tr=.42)]
    s=Loft(hullnet(4.4,R_),mir=(0,0));rg=[below(s,.07,FIX,hx('6a1d1a'),.02),band(s,.07,.17,FIX,BL,tol=.02)]
    if L0:
        l=np.stack([np.linspace(0,s.Um,40),np.full(40,s.Vm-.17)],1);rg.append(R(np.concatenate([simp(s,l,.006),simp(s,l+[0,.075],.006)[::-1]]),FIX,BL))
        for z in(-1.5,.6,2.4): rg.append(R(fillet(s.map([(z-.35,.72),(z+.35,.74),(z+.35,.90),(z-.35,.88)]),.07,2),GLASS,GL,-.01))
    e,dk=hull(so,s,rg,(FIX,WH),tol,mx,lod,bul=.05,deckc=(WOOD,TE),cap=.05,capc=WH*.9,deckmx=.8 if L0 else 20);Y=lambda x,z:float(dk.P(A([abs(x)]),A([z]))[0,1])
    # keel + rudder
    K=[(1.3,-.6),(-1.2,-.6),(-1.0,-2.6),(.5,-2.6)];V,F=prism(K,-.09,.09,'x');so.mesh(V,F,FIX,hx('6a1d1a'),0);V,F=prism([(-5.9,-.3),(-6.5,-.3),(-6.4,-1.9),(-6.0,-1.9)],-.04,.04,'x');so.mesh(V,F,FIX,hx('6a1d1a'))
    # coach roof
    y0=Y(0,1)-.05;h=.62
    ro=lambda f,y:[(x*(1-f*.16),z-(.55 if i<2 else .35 if i==2 else 0)*f*(1 if z>0 else 0),y) for i,(x,z) in enumerate([(0,4.4),(.62,4.2),(1.05,2.9),(1.30,1.0),(1.36,-1.2),(1.30,-2.3),(0,-2.35)])]
    def rm(q): return [cutband(q,y0+.22,y0+.47,-1.7,2.9,GLASS,GL,-.008 if L0 else 0,.012 if L0 else .1,sl=-.15)]
    c,cd=loftup(so,[ro(0,y0),ro(.35,y0+h*.4),ro(.8,y0+h*.85),ro(1.1,y0+h)],rm,(FIX,WH),tol,mx,lod,crown=.08);yr=y0+h
    # cockpit: benches round a sunken floor
    ck=[(0,-2.5),(1.25,-2.5),(1.15,-5.9),(0,-5.9)];o=mir(ck);yy=Y(0,-4);house(so,o,yy,yy+.30,[],WH,lod=lod,roof=False);i_=offset(o,-.16)
    V=[(p[0],yy+.30,p[1]) for p in o]+[(p[0],yy+.30,p[1]) for p in i_];n=len(o);so.mesh(V,[(k,(k+1)%n,(k+1)%n+n,k+n) if area(o)<0 else (k+n,(k+1)%n+n,(k+1)%n,k) for k in range(n)],FIX,WH);house(so,i_[::1],yy+.02,yy+.30,[],WH*.8,lod=1,roof=False) if False else None
    q=Soup();house(q,i_,yy+.012,yy+.30,[],WH*.8,lod=1,roof=False);P,N,C,M=q.arr();so.tris(P[:,::-1],M,C);so.mesh(*cap(i_,yy+.014),WOOD,TE*.55)
    if L0:
        for q in(1,-1): so.mesh(*box((q*.85,yy+.15,-3.9),(.42,.26,2.6),.04),WOOD,TE,30)
        for q in(1,-1):
            t=Soup();V,F=lathe([(.40,-.02),(.44,0),(.40,.02)],14,ax='z');t.mesh(V,F,CHR,CRM,60)
            for k in range(3): a=k*math.pi/3;t.mesh(*cyl((-.4*math.cos(a),-.4*math.sin(a),0),(.4*math.cos(a),.4*math.sin(a),0),.012,n=3,caps=0),CHR,CRM)
            so.add(t,None,(q*.55,yy+.62,-5.15));so.mesh(*box((q*.55,yy+.35,-5.02),(.28,.62,.20),.05),FIX,WH,30)
        # spray hood
        G=[[(1.12*math.cos(a)*(1-.10*f),yr-.02+(.10+.78*math.sin(a)*(.35+.65*math.sin(f*math.pi/2))) ,-1.05-1.25*f) for a in np.linspace(0,math.pi,9)] for f in(0,.35,.7,1)]
        for fl in(0,1): grid(so,[[(x*(1-.012*fl),y_-.012*fl,z) for x,y_,z in g_] for g_ in G],FIX,BL,60,flip=bool(fl))
        for x,z in((0,2.9),(0,.9)): so.mesh(*box((x,yr+.10,z),(.55,.07,.55),.02),GLASS,GL*2,30)
        for q in(1,-1): 
            for z in(-1.0,-2.6,-3.6): so.mesh(*cyl((q*(1.42 if z<-1.5 else .75),yy+.05 if z<-1.5 else yr+.02,z),(q*(1.42 if z<-1.5 else .75),(yy if z<-1.5 else yr)+.24,z),.09,.075,8,2),CHR,SIL,40)
    # rig
    mz=1.35;mt=20.2;tw=-6.4;bs=1  # boom sheeted to one side
    so.mesh(*tube([(0,yr-.1,mz),(0,yr+9,mz-.03),(0,mt,mz-.12)],[.115,.105,.07],8 if L0 else 4),CHR,SIL,60)
    bm=A([0,yr+1.35,mz-.1]);be=A([1.25,yr+1.5,-5.0]);so.mesh(*tube([bm,be],.085,7 if L0 else 4),CHR,SIL,60)
    top=A([0,mt-.35,mz-.22]);lu=lambda v:bm+A([0,.18,-.08])+(top-bm-A([0,.18,-.08]))*v
    le=lambda v:(be+A([0,.16,.1]))+(top+A([.16,0,-.35])-be-A([0,.16,.1]))*v+A([.35*math.sin(math.pi*v)*.5,0,-1.05*math.sin(math.pi*min(1,v*1.0))**.9])
    sail(so,lu,le,.105,8 if L0 else 2,12 if L0 else 3,1,battens=(.2,.4,.6,.8) if L0 else ())
    st=A([0,Y(0,7.1)+.15,7.15]);hd=A([0,mt-1.3,mz+.03]);cl=A([1.75,Y(1.7,.6)+.55,.35]);ll=lambda v:st+A([0,.35,-.08])+(hd-st-A([0,.6,-.15]))*v
    lc=lambda v:cl+(hd+A([.12,-.55,-.22])-cl)*v+A([.25*math.sin(math.pi*v),0,.25*math.sin(math.pi*v)])
    sail(so,ll,lc,.13,8 if L0 else 2,11 if L0 else 3,1)
    w=lambda a,b,r=.011:pipe(so,[a,b],r if L0 else .02,CHR,SIL,3)
    w(st,hd);w((0,mt-.1,mz-.1),(0,Y(0,-6.9)+.1,-6.95))
    if L0:
        for q in(1,-1):
            sp=[A([q*1.05,yr+6.2,mz-.25]),A([q*.75,yr+11.8,mz-.2])];chain_=A([q*1.98,Y(1.9,1.1)+.05,1.05])
            for p in sp: so.mesh(*cyl((0,p[1],mz-.05),p,.035,.02,4),CHR,SIL,60)
            w(chain_,sp[0]);w(sp[0],sp[1]);w(sp[1],(0,mt-.6,mz-.1));w(chain_-[0,0,.3],(0,yr+6.0,mz-.1))
        # pulpit, pushpit, lifelines
        k=np.where((e[:,2]>-6.6)&(e[:,2]<6.2))[0];P=e[k]-[.10,0,0];rail2(so,P,h=.62,sp=1.75,bars=2,r=.011,mat=CHR,col=CRM);rail(so,[(.62,e[-1][1]-.02,6.2),(.34,e[-1][1],7.0),(0,e[-1][1],7.35),(-.34,e[-1][1],7.0),(-.62,e[-1][1]-.02,6.2)],h=.66,sp=1.,bars=2,r=.016,mat=CHR,col=CRM);xs=e[k[0]][0]-.1;rail(so,[(xs,Y(1,-6.6),-6.6),(-xs,Y(1,-6.6),-6.6)],h=.66,sp=1.2,bars=2,r=.016,mat=CHR,col=CRM)
        o=Soup();o.mesh(*lathe([(.20,-.05),(.27,0),(.20,.05),(.20,-.05)],10,ax='z'),FIX,ORG,60);so.add(o,None,(1.15,Y(1,-6.6)+.42,-6.62));pipe(so,[(-1.2,Y(1,-6.7),-6.75),(-1.2,Y(1,-6.7)+1.7,-7.0)],.016,WOOD,TE,4)
    navs(so,.38,Y(0,7)+.62,6.95,(0,mt+.05,mz-.12),.05);return so,[]
