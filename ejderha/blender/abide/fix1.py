s=open('m_icheri.py').read()
if 'taxça alnı' not in s:
    s=s.replace("    # muqarnas: içəri yığılan dişli yaruslar\n    top=ah+.12;T=tiers\n","    # muqarnas: içəri yığılan dişli yaruslar\n    top=ah+.12;T=tiers;pf=[(r*(1-(k/T)**1.5),hs+(top-hs)*k/T) for k in range(T+1)]   # taxça alnı: tağla muqarnas arasındakı boşluq\n    m.poly([(-r-.3,hs),*[(-x,y) for x,y in pf],*[(x,y) for x,y in pf[:-1][::-1]],(r+.3,hs),(r+.3,top+.4),(-r-.3,top+.4)],(),'xy',-.252,STONE,c)\n")
    open('m_icheri.py','w').write(s)
s=open('m_klassik.py').read()
a=s.index("    # əsas girişdə dairəvi fronton");b=s.index("    m.solids+=[[*cc,13,yb,y0+H+4]];m.hide=[22880]")
s=s[:a]+"""    for v in P:   # künclərdə güldanlar
        q=v+(cc-v)/np.hypot(*(cc-v))*.7;m.box(q[0]-.55,q[0]+.55,y0+H+.3,y0+H+1.6,q[1]-.55,q[1]+.55,STONE,c2,'b');m.lathe([(.2,y0+H+1.6),(.18,y0+H+1.85),(.5,y0+H+2.4),(.42,y0+H+2.7),(.52,y0+H+2.8),(.15,y0+H+3.),(0,y0+H+3.3)],10,STONE,c2,*q,crease=50)
    # uzun üzlərdə attik frontonu və künc taxçalarında heykəllər
    E=sorted(range(n),key=lambda i:-np.hypot(*(P[(i+1)%n]-P[i])))[:2]
    for i in E:
        ctx,L=m.face(P[i],P[(i+1)%n],y0)
        with ctx:
            X=L/2;u=np.linspace(0,pi,15);g=np.vstack([[(X-5,H+.2),(X+5,H+.2),(X+5,H+1.5)],np.stack([X+3.6*np.cos(u),H+1.5+2.0*np.sin(u)],1),[(X-5,H+1.5)]]);h=circ(X,H+1.9,.75,14);m.poly(g,[h],'xy',.15,STONE,c2);m.ring(g,g,-.6,.15,STONE,c2);m.poly(g,(),'xy',-.6,STONE,c2,flip=True);m.poly(h,(),'xy',-.1,GLASS,gl);m.ring(h,h,-.1,.15,STONE,c2,flip=True)
            for X in(2.1,L-2.1):statue(m,X,.8,.75,2.6,hexc('cfc6b4'))
"""+s[b:]
s=s.replace("(.42,H-1.1),(.42,H-.9)],8,STONE,c2,X,.3)","(.42,H-1.1),(.42,H-.88),(0,H-.88)],8,STONE,c2,X,.3)")
s=s.replace("(-.6,y0+H+3.),(-1.8,y0+H+4.6),(-1.5,y0+H+4.7),(-1.5,y0+H+5.0),(-2.2,y0+H+5.0)","(-.5,y0+H+1.9),(-1.6,y0+H+3.0),(-1.4,y0+H+3.05),(-1.4,y0+H+3.3),(-2.2,y0+H+3.3)").replace("y0+H+5.,TILE,rf)","y0+H+3.28,TILE,rf)")
open('m_klassik.py','w').write(s)
s=open('m_muasir.py').read()
if 'def ritz' not in s:
    s+='''def ritz():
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
'''
    open('m_muasir.py','w').write(s)
