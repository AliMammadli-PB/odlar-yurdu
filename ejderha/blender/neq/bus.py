from cars import *
RD=hx('c01722')
def bus(lod=0):
    so=Soup();L0=lod==0;tol=.008 if L0 else .05;mx=.95 if L0 else 4;B=(FIX,RD)
    cols=[(0,6.0),(.55,5.99),(1.02,5.93),(1.22,5.74),(1.272,5.35),(1.275,4.6),(1.275,2.5),(1.275,0),(1.275,-2.5),(1.275,-4.6),(1.272,-5.45),(1.23,-5.82),(1.05,-5.96),(.55,-6.0),(0,-6.0)]
    SD=[(.04,.27),(.0,.36),(.0,.60),(.0,1.0),(.004,1.7),(.012,2.35),(.02,2.72),(.045,2.90),(.12,3.00),(.27,3.04)]
    FR=[(.09,.27),(.015,.36),(.0,.60),(.01,1.0),(.07,1.7),(.13,2.35),(.17,2.72),(.21,2.90),(.30,3.01),(.48,3.05)]
    RC=[(.05,.32),(.0,.40),(.0,.62),(.0,1.0),(.01,1.7),(.03,2.35),(.05,2.72),(.08,2.90),(.16,3.00),(.32,3.04)]
    s=Loft(netof(cols,{0:FR,2:FR,4:SD,10:SD,12:RC,14:RC}),L=12.,W=2.55);um=s.Um;V=lambda *p:s.map(p)
    zf,zr,yw,rw=3.30,-2.75,.485,.485;y0,y1=1.02,2.52
    def rz(z0,z1,a,b,r=.05): q=V((z1,a),(z0,a),(z0,b),(z1,b));return fillet(q,r,2) if L0 else q
    def side(right):
        r=[]
        if L0: r+=[R([(0,0),(um,0),(um,.10),(0,.10)],FIX,DK)]
        doors=[(4.02,5.28),(-.45,.85),(-5.0,-3.72)] if right else []
        g0,g1=-5.55,5.42
        # continuous black glazing band
        r+=[R(rz(g0,g1,y0-.05,y1+.05,.10),FIX,BLK,-.004 if L0 else 0)]
        ps=[-5.45,-3.72,-2.2,-.45,.85,2.4,4.02,5.34] if right else [-5.45,-3.9,-2.35,-.8,.75,2.3,3.85,5.34]
        for a,b in zip(ps[:-1],ps[1:]):
            if any(abs(a-d[0])<.02 for d in doors): continue
            if a==4.02 or (a==3.85): r+=[R(rz(a+.035,b,y0+.0,y1,.05),GLASS,GL,-.010 if L0 else 0,FIX,BLK)];continue
            if L0: r+=[R(rz(a+.035,b-.035,y0,2.10,.05),LIT,GL,-.010,FIX,BLK),R(rz(a+.035,b-.035,2.135,y1,.04),LIT,GL,-.010,FIX,BLK)]
            else: r+=[R(rz(a+.035,b-.035,y0,y1),LIT,GL)]
        for a,b in doors:
            if L0:
                r+=[R(rz(a,b,.36,2.56,.05),FIX,BLK,-.030,FIX,BLK)];m=(a+b)/2
                for c,d in((a,m),(m,b)): r+=[R(rz(c+.03,d-.03,.40,2.50,.04),FIX,GREY*.5,-.022),R(rz(c+.075,d-.075,.50,2.42,.05),LIT if a<4 else GLASS,GL,-.034,FIX,BLK),R(rz(c+.12 if c==m else d-.15,c+.15 if c==m else d-.12,.95,1.55,0),FIX,hx('e8c21a'),-.018)]
            else: r+=[R(rz(a,b,.40,2.50),LIT,GL)]
        # white swoosh-less strip, seams, lamps
        if L0:
            for z in(-4.35,-1.55,1.6): 
                if not any(d[0]-.1<z<d[1]+.1 for d in doors): r+=[seam(V((z,.40),(z,.95)),.014)]
            r+=[seam(V((2.70,.40),(2.70,.95)),.014),seam(V((3.88,.40),(3.88,.95)),.014),seam(V((-2.1,.40),(-2.1,.95)),.014),seam(V((-3.4,.40),(-3.4,.95)),.014)]
            for z in(-1.9,.95,2.45): r+=[R(rz(z-.05,z+.05,.62,.655,0),FIX,AMB,.006)]
            if not right: r+=[R(rz(-5.35,-4.45,.48,.92,.02),FIX,BLK,-.012,FIX,BLK)]+[R(rz(-5.33,-4.47,.50+k*.07,.53+k*.07,0),FIX,RD*.6,-.004) for k in range(6)]
        # windscreen + destination display
        ws=V(('f',0,.98),('f',1.02,.98),('s',5.60,1.06),('s',5.52,2.36),('f',.98,2.44),('f',0,2.46));wd=V(('f',0,2.42),('f',.98,2.40),('s',5.52,2.30),('s',5.50,2.80),('f',.88,2.86),('f',0,2.88))
        if L0:
            r+=[R(fillet(wd,[0,0,.05,.08,.08,0],2),FIX,BLK,-.004),R(fillet(ws,[0,.08,.08,.05,.03,0],2),FIX,BLK,-.004),R(fillet(offset(ws,-.05),[0,.08,.08,.05,.03,0],2),GLASS,GL,-.008,FIX,BLK),R(V(('f',0,2.55),('f',.74,2.545),('f',.72,2.77),('f',0,2.78)),LIT,hx('ffa21c')*.8,-.006)]
            dg=hx('1a0f04')
            for x,wx in((.60,.03),(.50,.045),(.36,.05),(.25,.03),(.15,.045),(.0,.05)): r+=[R(V(('f',max(0,x-wx),2.595),('f',x+wx,2.595),('f',x+wx,2.735),('f',max(0,x-wx),2.735)),FIX,dg,-.006)]
            # face
            r+=[R(fillet(V(('f',.66,.60),('f',1.03,.62),('u',1.42,.68),('u',1.42,.80),('f',1.03,.84),('f',.66,.80)),.04,2),GLASS,hx('2b3036'),-.008,FIX,DK)]
            for cx in(.76,.94): r+=[R(V(*[('f',cx+.072*math.cos(t),.71+.066*math.sin(t)) for t in np.linspace(0,2*math.pi,11)[:-1]]),HEAD,WHT,-.002)]
            r+=[R(V(('u',1.18,.70),('u',1.38,.71),('u',1.38,.775),('u',1.18,.79)),FIX,AMB,-.002),R(fillet(V(('f',0,.40),('f',.62,.40),('f',.58,.52),('f',0,.52)),[0,.03,.03,0],2),FIX,BLK,-.02,FIX,BLK),seam(V(('f',0,.575),('f',1.0,.585),('u',1.5,.60)),.014),seam(V(('f',.60,.58),('f',.60,.93)),.012)]
        else: r+=[R(ws,GLASS,GL),R(V(('f',.70,.62),('f',1.05,.62),('f',1.05,.82),('f',.70,.82)),HEAD,WHT*.8)]
        # rear
        rw_=V(('b',0,1.45),('b',.92,1.45),('b',.98,1.55),('b',.96,2.35),('b',.90,2.46),('b',0,2.47))
        if L0:
            r+=[R(fillet(offset(rw_,.03),[0,.08,.08,.08,.08,0],2),FIX,BLK,-.002),R(fillet(rw_,[0,.08,.08,.08,.08,0],2),GLASS,GL,-.010,FIX,BLK),R(V(('b',0,2.56),('b',.42,2.56),('b',.42,2.74),('b',0,2.74)),LIT,hx('ffa21c')*.8,-.004)]
            r+=[seam(V(('b',.80,.45),('b',.80,1.38),('b',0,1.38)),.014)]+[R(V(('b',0,.78+k*.085),('b',.66,.78+k*.085),('b',.66,.815+k*.085),('b',0,.815+k*.085)),FIX,BLK,-.010) for k in range(5)]
            for ya,yb,m,c in((.70,.86,TAIL,RED*1.1),(.88,1.02,FIX,AMB),(1.04,1.20,TAIL,RED*1.1)): r+=[R(fillet(V(('b',.92,ya),('b',1.06,ya),('b',1.06,yb),('b',.92,yb)),.03,2),m,c,.006,CHR,GREY)]
        else: r+=[R(rw_,GLASS,GL),R(V(('b',.90,.70),('b',1.08,.70),('b',1.08,1.2),('b',.90,1.2)),TAIL,RED)]
        return r
    ac=[(zf,yw,.565,.27,16 if L0 else 5),(zr,yw,.565,.27,16 if L0 else 5)]
    rf=onebox(so,s,side(False),side(True),B,tol,mx,rows=.12,crown=lambda z:.055,arches=ac,xin=.70 if L0 else .95,mxr=.9 if L0 else 6,L0=L0)
    # roof units
    ry=lambda z:rf.P(0,z)[1]
    if L0:
        for z,l,w,h in((2.9,2.3,1.75,.21),(-2.6,2.6,1.75,.23),(-4.9,1.0,1.5,.16)):
            V_,F=box((0,ry(z)+h/2-.05,z),(w,h+.06,l),.09);V_[V_[:,1]>ry(z)+h*.3,0]*=.93;so.mesh(V_,F,FIX,RD if z>-4 else GREY*.8,35)
            for q in((-.38,0),(.38,0)) if l>1.5 else (): so.mesh(*lathe([(.27,0),(.25,.02),(.24,.0)],12,(q[0],ry(z)+h-.022,z+q[1])),FIX,DK,20);so.mesh(*cap([(q[0]+.24*math.cos(t),z+.24*math.sin(t)) for t in np.linspace(0,6.283,13)[:-1]],ry(z)+h-.008),FIX,BLK)
        for z in(.55,-.75): so.mesh(*box((0,ry(z)+.02,z),(.72,.07,.62),.02),FIX,RD*.9,35)
    else:
        for z,l,w,h in((2.9,2.3,1.75,.21),(-2.6,2.6,1.75,.23)): V_,F=box((0,ry(z)+h/2-.05,z),(w,h+.06,l));so.mesh(V_,F[1:],FIX,RD)
    W=[]
    for z,st in((zf,'heavy'),(zr,'rear')):
        for sd in(1,-1): x=sd*(1.235-.15);wheel(so,x,yw,z,rw,.29,st,lod,sd,rr=.30,n=18);W.append((round(x,3),yw,z,rw))
    if L0:
        # mirrors on arms, wipers, plate
        for sd in(1,-1):
            so.mesh(*tube(smooth([(sd*1.02,2.74,5.72),(sd*1.22,2.86,6.02),(sd*1.34,2.70,6.14),(sd*1.34,2.45,6.14)],2),.022,4),FIX,BLK,60);so.mesh(*box((sd*1.34,2.25,6.13),(.22,.42,.11),.035),FIX,BLK,40);so.mesh(*box((sd*1.34,2.25,6.073),(.17,.36,.004)),GLASS,GL*2)
            p=[];
            for a,b in((.12,1.02),(.50,1.5),(.62,1.9)): q=s.P(*s.inv('f',a,b));p.append((sd*(a+(.0 if sd>0 else -.0)),b,q[2]+.03))
            so.mesh(*tube(p,.012,3),FIX,BLK,60)
        plate(so,(0,.47,zon(s,.47)+.03),1);plate(so,(0,.58,zon(s,.58,1)+.012-.02),-1)
    so.mesh([(-1.1,.30,-5.6),(1.1,.30,-5.6),(1.1,.30,5.6),(-1.1,.30,5.6)],[(0,1,2,3)],FIX,BLK);return so,W
