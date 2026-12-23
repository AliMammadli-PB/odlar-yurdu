from lib import *
import sys
DK=hx('17181a');BLK=hx('0a0a0b');GL=hx('10161a');SIL=hx('c9ccd0');CRM=hx('e6e8ea');GREY=hx('5a5d61');RED=hx('b3080c');AMB=hx('d8660a');WHT=hx('f4f6f8');RUBC=hx('1b1b1c')
def netof(cols,secs):
    """cols [(x,z)], secs {col:[(inset,y)..]} linearly blended between the keyed columns -> control net"""
    C=A(cols,float);n=len(C);K=sorted(secs);S=A([secs[k] for k in K],float);out=[]
    E=np.concatenate([[C[1]*[-1,1]],C,[C[-2]*[-1,1]]])
    for i in range(n):
        t=nz(E[i+2]-E[i]);nn=A([-t[1],t[0]]) 
        j=min(max(np.searchsorted(K,i)-1,0),len(K)-2) if len(K)>1 else 0;f=np.clip((i-K[j])/(K[j+1]-K[j]),0,1) if len(K)>1 else 0;s=S[j]*(1-f)+S[min(j+1,len(K)-1)]*f
        if nn@A([C[i][0],C[i][1]*.3])<0: nn=-nn
        out.append([(C[i][0]-nn[0]*d,y,C[i][1]-nn[1]*d) for d,y in s])
    return A(out)
def flare(zc,yc,r,amp,w,x0=.3):
    def f(P):
        d=np.hypot(P[...,2]-zc,P[...,1]-yc)-r;a=np.where(d<0,1,np.exp(-(np.maximum(d,0)/w)**2))*amp;Q=P.copy();Q[...,0]+=a*np.clip(P[...,0]/x0-1,0,1);return Q
    return f
def chain(*fs):
    def f(P):
        for g in fs: P=g(P)
        return P
    return f
def crease(yl,amp,w,z0,z1,x0=.5):
    """character line: sharp above, hollow below. yl(z)"""
    def f(P):
        z,y=P[...,2],P[...,1];d=y-yl(z);e=np.where(d>0,np.exp(-(d/(w*.45))**2),np.exp(-np.abs(d)/w*1.6)-.55*np.exp(-((d+w*1.3)/w)**2))
        k=np.clip((z-z0)/.35,0,1)*np.clip((z1-z)/.35,0,1);k=k*k*(3-2*k);Q=P.copy();Q[...,0]+=amp*e*k*np.clip((P[...,0]-x0)/.2,0,1);return Q
    return f
def wheel(so,x,y,z,r,w,style='multi',lod=0,side=1,rr=None,col=SIL,n=18,dual=False,back=False,inn=False):
    rr=rr or r*.70;o=Soup();h=w/2
    if inn:  # close the inner side: seen under vehicles with an open chassis
        m=7 if lod else n;q=r*1.03 if lod else r*.8 if dual else r-.020*r/.34;xi=-h-w-.03 if dual else -h
        o.mesh([(xi,q*math.cos(2*math.pi*k/m),q*math.sin(2*math.pi*k/m)) for k in range(m)],[tuple(range(m))[::-1]],RUB,RUBC*.8)
    if lod:
        n=7;r=r*1.03
        o.mesh(*lathe([(r,-h),(r,h)],n,ax='x'),RUB,RUBC,60);g=lambda q,x:[(x,q*math.cos(2*math.pi*k/n),q*math.sin(2*math.pi*k/n)) for k in range(n)];o.mesh(g(r,h),[tuple(range(n))],RUB,RUBC);o.mesh(g(rr*.95,h+.012),[tuple(range(n))],FIX,col*.55)
    else:
        o.mesh(*lathe(([(r*.86,-h+.004)] if back else [])+[(r-.020*r/.34,-h),(r,-h+.03*r/.34),(r,h-.03*r/.34),(r-.020*r/.34,h),((r+rr)/2,h+.005),(rr+.004,h-.010)],n,ax='x'),RUB,RUBC,50)
        if style in('multi','five','ten'):
            o.mesh(*lathe([(rr+.004,h-.010),(rr-.014,h-.004),(rr-.030,-h*.21)],n,ax='x'),FIX,col,40)
            V,F=cyl((-h*.22,0,0),(-h*.20,0,0),rr-.01,n=12,caps=2);o.mesh(V,F[-1:],FIX,BLK,0)
            o.mesh(*lathe([(rr*.74,-h*.12),(rr*.30,-h*.02)],12,ax='x'),CHR,GREY*.8,20)
            k={'multi':10,'five':5,'ten':12}[style]
            for q in range(k):
                a=2*math.pi*q/k
                if style=='multi': a+=(.10 if q%2 else -.10)
                wh,wr={'multi':(.017,.022),'five':(.046,.040),'ten':(.012,.017)}[style];wh*=r/.34;wr*=r/.34;P=[]
                for rad,wd,xf in((.045*r/.34,wh,h-.034),(rr-.012,wr,h-.012)): P.append([(xf-.045,rad,-wd*1.35),(xf,rad,-wd*.8),(xf,rad,wd*.8),(xf-.045,rad,wd*1.35)])
                P=A(P)@rot('x',a).T;grid(o,P,FIX,col,30)
            o.mesh(*lathe([(.064*r/.34,h-.05),(.056*r/.34,h-.022),(0,h-.014)],9,ax='x'),FIX,col*.9,35)
        elif style=='steel':  # pressed steel wheel + chrome hub cap
            o.mesh(*lathe([(rr+.004,h-.010),(rr-.012,h-.006),(rr-.022,h-.035),(rr*.72,h-.045),(rr*.60,h-.022),(rr*.5,h-.022)],n,ax='x'),CHR,col*.8,40);o.mesh(*lathe([(rr*.52,h-.024),(rr*.46,h+.004),(rr*.25,h+.018),(0,h+.022)],14,ax='x'),CHR,CRM,50)
            for q in range(12):
                a=2*math.pi*q/12;V,F=cyl((h-.040,rr*.80,0),(h-.036,rr*.80,0),.017,n=4,caps=2);o.mesh(V@rot('x',a).T,F[-1:],FIX,BLK)
        elif style=='heavy': # lorry / bus wheel, deep hub
            o.mesh(*lathe([(rr+.004,h-.010),(rr-.018,h-.004),(rr-.028,h-.05),(rr*.80,h-.10),(rr*.42,h-.085),(rr*.40,h-.02),(rr*.22,h),(0,h)],n,ax='x'),CHR,col*.85,35)
            for q in range(8):
                a=2*math.pi*q/8;V,F=cyl((h-.095,rr*.60,0),(h-.091,rr*.60,0),.034,n=6,caps=2);o.mesh(V@rot('x',a+.39).T,F[-1:],FIX,BLK)
        elif style=='rear': # inset dual rear
            o.mesh(*lathe([(rr+.004,h-.010),(rr-.018,h-.004),(rr-.03,h-.17),(rr*.42,h-.17),(rr*.40,h-.06),(rr*.24,h-.04),(0,h-.04)],n,ax='x'),CHR,col*.75,35)
        if dual: o.mesh(*lathe([(r*.8,-h-w-.03),(r,-h-w),(r,-h-.03),(r*.8,-h-.01)],n,ax='x'),RUB,RUBC,40)
    so.add(o,np.diag([side,1.,1.]) if side<0 else None,(x,y,z))
def plate(so,c,nrm=1,w=.52,h=.112,lod=0,tilt=0):
    """number plate: white, blue band, abstract characters"""
    o=Soup();o.mesh(*box((0,0,0),(w+.02,h+.02,.012)),FIX,BLK)
    s=Flat((-w/2,-h/2,.0085),(1,0,0),(0,1,0));q=[]
    if not lod:
        q=[R(rrect(.0,0,.045,h),FIX,hx('1b3f9b'))];x=.075
        for g in(1,1,0,1,1,0,1,1,1):
            if g: q.append(R(rrect(x,h*.22,x+.034,h*.78),FIX,BLK));x+=.050
            else: x+=.022
    patch(o,s,rrect(0,0,w,h),q,(FIX,WHT*.85));M=rot('x',tilt)
    if nrm<0: M=rot('y',math.pi)@M
    so.add(o,M,c)
def mirror_pair(so,x,y,z,s=1.,mat=PAINT,col=WHITE,arm=.10,h=.135,w=.20,lod=0,vert=False):
    o=Soup()
    if lod: o.mesh(*box((x+arm+w/2,y+.02,z),(w,h,.10)),mat,col)
    else:
        V,F=ball((0,0,0),1,8,5,pw=.62);V=V*[w/2,h/2,.085];k=V[:,2]<-.02;V[k,2]=-.045;V[:,2]+=.02*(V[:,0]/w);V+=[x+arm+w/2,y+.03,z];o.mesh(V,F,mat,col,45)
        o.mesh(*box((x+arm+w/2,y+.03,z-.046),(w*.84,h*.78,.004)),GLASS,GL*2)
        o.mesh(*box((x+arm/2+.02,y-.035,z+.015),(arm+.08,.028,.06),.008),FIX,DK,40)
    so.both(o)
def arch_pts(zc,yc,r,y0,n=18):
    a=math.asin(max(-1,min(1,(y0-yc)/r)));return [(zc+r*math.cos(t),yc+r*math.sin(t)) for t in np.linspace(a,math.pi-a,n)]
def arch(s,zc,yc,r,y0,n=18):
    q=s.map(arch_pts(zc,yc,r,y0,n),'s');q[:,0]=np.clip(q[:,0],0,s.Um);return np.concatenate([[(q[0][0],-.05)],q,[(q[-1][0],-.05)]])
def well(so,s,poly,lip,xin,zc,yc,lod=0):
    """wheel housing behind an arch cut"""
    q=poly[1:-1];P,N=s.PN(q[:,0],q[:,1]);E=P-N*lip;I=E.copy();I[:,0]=xin;o=Soup();grid(o,np.stack([E,I],1),FIX,hx('0d0d0e'),60)
    c=len(I);V=np.concatenate([I,[(xin,yc,zc)]]);o.mesh(V,[(i,i+1,c) for i in range(c-1)],FIX,hx('0d0d0e'))
    # face the wheel
    P,N,C,M=o.arr();ct=A([1.2,yc,zc]);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);bad=(g*(ct-P.mean(1))).sum(1)<0;P[bad]=P[bad][:,::-1];N=N[:,:].copy();N[bad]=N[bad][:,::-1];sg=np.sign((N*(ct-P)).sum(2,keepdims=True));N=N*np.where(sg==0,1,sg)
    r=Soup();r.tris(P,M,C,N);so.both(r)
def lipedge(so,s,Uk,V,d=.03,into=.02,mat=FIX,col=BLK):
    pass
def hood_seam(pts,w=.010): return seam(pts,w)
def deck_with_hole(so,dk,hole,regs,base,tol,mx,lines=(),ring=0):
    e=dk.edge;lines=list(lines)
    if ring: q=np.stack([e[:,0],e[:,2]],1);c=A([0,q[:,1].mean()]);h=np.maximum(e[:,0].max()-ring,.01)/e[:,0].max();zz=(np.abs(q[:,1]-c[1]).max()-ring)/np.abs(q[:,1]-c[1]).max();lines.append((q-c)*[h,zz]+c)
    o=[(p[0],p[2]) for p in e];z0,z1=e[0][2],e[-1][2]
    hz=[h for h in hole] if hole is not None else [];zc=np.linspace(z1,z0,max(2,int((z0-z1)/mx)+1))[1:-1];outer=np.array(o+[(0.,z) for z in zc],float)
    if len(hz): regs=regs+[R(hz,None)]
    X=np.linspace(0,e[:,0].max(),max(2,int(math.ceil(e[:,0].max()/mx))+1));Z=np.linspace(z1,z0,max(2,int(math.ceil((z0-z1)/mx))+1));g=np.stack(np.meshgrid(X,Z,indexing='ij'),-1).reshape(-1,2)
    t=Soup();patch(t,dk,outer,regs,base,tol,mx,pts=(g,np.full(len(g),mx)),lines=lines,gap=.35)
    D={(round(p[0],4),round(p[2],4)):p[1] for p in e}  # weld the rim exactly to the body shell
    for P in t.P:
        for v in P.reshape(-1,3):
            y=D.get((round(v[0],4),round(v[2],4)))
            if y is not None: v[1]=y
    so.both(t)
def sq(a,b,z,p=1): 
    t=np.clip((z-a)/(b-a),0,1);return t*t*(3-2*t)

def clipz(srf,P,z0,z1):
    """clip a domain polygon by game z limits"""
    q=[(p[0],p[1],z) for p,z in zip(P,srf.P(P[:,0],P[:,1])[:,2])]
    for lim,sg in((z0,1),(z1,-1)):
        o=[]
        for i in range(len(q)):
            a,b=q[i-1],q[i];ia,ib=(a[2]-lim)*sg>=0,(b[2]-lim)*sg>=0
            if ia!=ib: t=(lim-a[2])/(b[2]-a[2]);o.append(tuple(a[k]+(b[k]-a[k])*t for k in range(3)))
            if ib: o.append(b)
        q=o
    return A([(a,b) for a,b,_ in q])
def snap(regs,Um):
    for r in regs:
        for p in(r.poly,r.hole):
            if p is not None and len(p): p[np.abs(p[:,0])<.052,0]=0;p[np.abs(p[:,0]-Um)<.052,0]=Um
def ghnet(gb,gt,bulge=.036,cz=-.35,roll=.09,lift=.012):
    """greenhouse cage from base/top outlines [(x,z,y)]"""
    G=[]
    for b,t in zip(gb,gt):
        b=A([b[0],b[2],b[1]],float);t=A([t[0],t[2],t[1]],float);c=A([0,t[1],cz]);o=nz((t+b)/2*[1,0,1]-[0,0,cz]);r=[b+(t-b)*f+o*bl*bulge for f,bl in((0,0),(.3,.78),(.62,1),(.90,.45))];r+=[t,t+(c-t)*roll+A([0,lift,0])];G.append(r)
    return G
def halfpane(P,ins,rad): 
    """inner glass of a pane that touches the centreline"""
    return fillet(offset(P,-ins),rad,2)
def passenger(sp,lod):
    so=Soup();L0=lod==0;tol=sp.get('tol',.0045) if L0 else .05;mx=.45 if L0 else 2.6;mat=sp.get('mat',PAINT);col=sp.get('col',WHITE);B=(mat,col)
    zf,zr,yw,rw,ra=sp['zf'],sp['zr'],sp['yw'],sp['rw'],sp['ra'];yl=sp['yl'];fa=sp.get('flare',.012)
    mods=[flare(zf,yw,ra,fa,.075),flare(zr,yw,ra,fa,.08)]
    if sp.get('cr'): mods.append(crease(yl,sp['cr'],sp.get('cw',.09),*sp['cz']))
    s=Loft(netof(sp['cols'],sp['secs']),L=sp['L'],W=sp['W'],mod=chain(*mods));um=s.Um;ys=sp.get('ysill',.20)
    af=arch(s,zf,yw,ra,ys,16 if L0 else 5);ar=arch(s,zr,yw,ra,ys,16 if L0 else 5);regs=[];lines=[]
    if L0:
        regs+=[R([(0,-.01),(um,-.01),(um,sp.get('val',.045)),(0,sp.get('val',.045))],FIX,DK)];regs+=sp['regs'](s,um)
        if sp.get('clad'): # dark arch cladding
            for z in(zf,zr): regs+=[R(arch(s,z,yw,ra+sp['clad'],ys,16),FIX,DK,.006)]
        else: lines+=[arch(s,z,yw,ra+.05,ys+.1,12)[1:-1] for z in(zf,zr)]
        if sp.get('cr'): lines+=[s.map([(z,yl(z)+d) for z in np.linspace(sp['cz'][0]+.1,sp['cz'][1]-.1,9)]) for d in(0,-.05)]
    else: regs+=sp['regs1'](s,um)
    lip=.035
    regs+=[R(q,None,d=-lip if L0 else 0,wm=FIX if sp.get('clad') else mat,wc=DK if sp.get('clad') else col) for q in(af,ar)];snap(regs,um)
    h=Soup();Uk=shell(h,s,regs,B,tol,mx,lines=lines,rows=sp.get('rows',.07) if L0 else 0);so.both(h)
    if L0:
        for a,z in((af,zf),(ar,zr)): well(so,s,a,lip,sp.get('xin',.52),z,yw)
    else: inner(so,sp['W']*.38,zr-ra-.1,zf+ra+.1,ys,yw+ra+.12)
    g=Loft(ghnet([tuple(A(b)+(A(b)-A(t))*.14) for b,t in zip(sp['gb'],sp['gt'])],sp['gt'],**sp.get('gk',{})));dlo=g.map(sp['dlo']);ws=g.map(sp['ws']);bl=g.map(sp['bl']);n=len(ws);gr=[]
    if L0:
        dlo=fillet(dlo,sp.get('dr',.02),2)
        if sp.get('trim',1): gr+=[R(offset(dlo,sp.get('tw',.016)),CHR,sp.get('trimc',CRM),.003)]
        gr+=[R(dlo,FIX,BLK,-.003)];P=offset(dlo,-.013)
        for a,b in sp['panes']: gr+=[R(clipz(g,P,a,b),GLASS,GL,-.009,FIX,BLK)]
        for w,rd,ins,ch in((ws,sp.get('wr',.035),.026,sp.get('wtrim')),(bl,sp.get('br',.035),.028,sp.get('wtrim'))):
            q=[0]+[rd]*(len(w)-2)+[0]
            if ch: gr+=[R(fillet(offset(w,.016),q,2),CHR,CRM,.003)]
            gr+=[R(fillet(w,q,2),FIX,BLK,-.004),R(halfpane(w,ins,q),GLASS,GL,-.004)]
        gr+=sp['gregs'](g) if 'gregs' in sp else []
    else: gr+=[R(dlo[sp['dlo1']] if 'dlo1' in sp else dlo,GLASS,GL),R(ws,GLASS,GL),R(bl,GLASS,GL)]
    snap(gr,g.Um);h=Soup();Ug=shell(h,g,gr,B,tol,mx);so.both(h)
    top=g.P(Ug,np.full(len(Ug),g.Vm));z0,z1=top[0][2],top[-1][2];rc=sp.get('roofc',.045);rf=Deck(top,lambda z:rc*sq(z0,z0-.45,z)*sq(z1,z1+.45,z),2.2);deck_with_hole(so,rf,None,sp['roofr'](rf) if 'roofr' in sp and L0 else [],B,tol,mx)
    e=s.P(Uk,np.full(len(Uk),s.Vm));dk=Deck(e,sp['hoodc'],sp.get('hoodp',2.6),ext=sp.get('hoodx'))
    # the hole follows the line where the greenhouse really meets the deck
    vs=np.linspace(0,g.Vm*.45,46);GP=np.array([g.P(Ug,np.full(len(Ug),v)) for v in vs]);b=[]
    for j in range(len(Ug)):
        hd=np.array([q[1]-dk.P(abs(q[0]),q[2])[1] for q in GP[:,j]]);k=np.where((hd[:-1]<=0)&(hd[1:]>0))[0]
        if len(k): k=k[0];f=-hd[k]/(hd[k+1]-hd[k]);b.append(GP[k,j]*(1-f)+GP[k+1,j]*f)
        else: b.append(GP[1,j])
    hole=offset([(p[0],p[2]) for p in b],-.035);hole[0,0]=hole[-1,0]=0
    deck_with_hole(so,dk,hole,sp['deckr'](dk) if L0 else [],B,tol,mx)
    W=[];tw=sp['tw_'];hw=sp.get('track',sp['W']/2-.012)
    for z in(zf,zr):
        for sd in(1,-1): x=sd*(hw-tw/2);wheel(so,x,yw,z,rw,tw,sp['style'],lod,sd,rr=sp.get('rr'),col=sp.get('rimc',SIL));W.append((round(x,3),yw,z,rw))
    if L0:
        for z,y in sp['handles']:
            p,_=s.at('s',z,y);h=Soup();hm=sp.get('hmat',(mat,col));V,F=box((0,0,0),(.022,.024,.19),.009);h.mesh(V+p+[.018,0,0],F,*hm,60);h.mesh(*box(p+[.004,0,.0],(.012,.040,.17)),FIX,BLK);so.both(h)
        if sp.get('wip',1):
            for x0,x1 in sp.get('wipx',((-.02,.50),(-.60,-.05))):
                p=[]
                for q,x in enumerate(np.linspace(x0,x1,3)): r=g.P(*g.inv('f',abs(x),sp['wy']+.02*q));p.append((x,r[1]+.012,r[2]+.012))
                so.mesh(*tube(p,.007,3),FIX,BLK,60)
    mirror_pair(so,*sp["mir"],lod=lod,**({} if len(sp["mir"])>4 else dict(mat=mat,col=col)))
    sp['extra'](so,s,g,dk,rf,lod)
    w=sp['W']*.43;ys+=.10;so.mesh([(-w,ys,zr-.5),(w,ys,zr-.5),(w,ys,zf+.5),(-w,ys,zf+.5)],[(0,1,2,3)],FIX,BLK)
    return so,W
def zon(s,y,back=False): 
    q=s.inv('b' if back else 'f',0,y);return s.P(*q)[2]
def spoiler(so,g,x1,dz=.13,dy=-.006,th=.045,mat=PAINT,col=WHITE,lamp=True):
    """lip that continues the rear roof edge"""
    U=np.linspace(0,g.Um,400);e=g.P(U,np.full(400,g.Vm*.965));k=np.where((e[:,2]<e[:,2].min()+.3)&(e[:,0]<x1))[0];U=np.linspace(U[k[0]],g.Um,8);e=g.P(U,np.full(8,g.Vm*.985));f=np.sin(np.linspace(.35,math.pi/2,8))
    a=e+A([0,.004,.05]);a[:,1]+=.004;b=e+np.stack([0*f,dy+0*f,-dz*f],1);c=b-[0,.018,0];d=e-np.stack([0*f,th*f,.01*f],1);a[0]=b[0]=c[0]=d[0]=e[0];G=np.stack([a,b,c,d],1);h=Soup();grid(h,G,mat,col,30);P,N,C,M=h.arr()
    if (np.cross(P[0,1]-P[0,0],P[0,2]-P[0,0]))[1]<0: P=P[:,::-1];N=-N[:,::-1]
    o=Soup();o.tris(P,mat,col,N);so.both(o)
    if lamp: z=c[-1][2];so.mesh(*box((0,b[-1][1]-.009,z),(.24,.012,.006)),TAIL,RED)
def fin(so,rf,z,mat=PAINT,col=WHITE):
    y=rf.P(0,z)[1];o=Soup();o.mesh([(-.022,y-.01,z+.07),(.022,y-.01,z+.07),(.018,y-.01,z-.07),(-.018,y-.01,z-.07),(0,y+.048,z-.07)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat,col,40);so.add(o)
def text(o,s,x,y,h,w,sw,mat,col,gap=.25):
    """blocky stroke letters as regions"""
    G={'T':[[(0,1),(1,1)],[(.5,0),(.5,1)]],'A':[[(0,0),(.5,1.02),(1,0)],[(.22,.36),(.78,.36)]],'X':[[(0,0),(1,1)],[(0,1),(1,0)]],'I':[[(.5,0),(.5,1)]]}
    r=[]
    for ch in s:
        if ch in G: r+=[R(strip([(x+a*w,y+b*h) for a,b in l],sw),mat,col) for l in G[ch]]
        x+=w*(1+gap) if ch!='I' else w*(.75+gap)
    return r

def rdp(P,e):
    P=A(P);a,b=P[0],P[-1];d=nz(b-a);q=P-a;h=np.abs(q[:,0]*d[1]-q[:,1]*d[0]);k=int(np.argmax(h))
    if h[k]<e or len(P)<3: return A([a,b])
    return np.concatenate([rdp(P[:k+1],e)[:-1],rdp(P[k:],e)])
def edgeseam(dk,ins,z0,front=1,w=.010):
    """shut line parallel to the deck edge up to z0"""
    P=dk.edge[:,[0,2]];n=400;c=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);t=np.linspace(0,c[-1],n);P=np.stack([np.interp(t,c,P[:,0]),np.interp(t,c,P[:,1])],1)
    if not front: P=P[::-1]
    T=np.gradient(P,axis=0);T=nz(T);N=np.stack([-T[:,1],T[:,0]],1);N*=np.sign(N@A([1.,0])+1e-9)[:,None]*-1;m=(P[:,0]<.35)&(np.abs(T[:,0])>.7);N[m]=np.where((N[m]@A([0,1.])*(1 if front else -1))[:,None]>0,-N[m],N[m]);Q=P+N*ins
    k=(Q[:,1]>z0) if front else (Q[:,1]<z0);k&=Q[:,0]>=0;Q=Q[k];o=[0]
    for i in range(1,len(Q)):
        if Q[i,0]>=Q[o[-1],0]-1e-3 or abs(Q[i,1]-Q[o[-1],1])>.01: o.append(i)
    Q=rdp(Q[o],.004);Q[0,0]=0;return seam(Q,w)
def onebox(so,s,rl,rr,B,tol,mx,lines=(),rows=.09,crown=lambda z:.05,arches=(),lip=.04,xin=.5,roofr=(),p=2.4,mxr=None,L0=True,ta=.4,ring=.16):
    """single shell from sill to roof edge; left (x>0) and right (x<0) line-art differ. arches: [(zc,yc,r,ysill,n)]"""
    ar=[arch(s,*a) for a in arches];Uk=None
    for sd,rg in((1,rl),(-1,rr)):
        rg=list(rg)+[R(q,None,d=-lip if L0 else 0,wm=FIX,wc=DK) for q in ar];snap(rg,s.Um);Uk=shell(so,s,rg,B,tol,mx,lines=lines,rows=rows if L0 else 0,flipx=sd<0)
    if L0:
        for q,a in zip(ar,arches): well(so,s,q,lip,xin,a[0],a[1])
    else: inner(so,xin,min(a[0]-a[2] for a in arches),max(a[0]+a[2] for a in arches),arches[0][3],arches[0][1]+arches[0][2]+.12)
    top=s.P(Uk,np.full(len(Uk),s.Vm));rf=Deck(top,crown,p);rf.ta=ta;deck_with_hole(so,rf,None,list(roofr),B,tol,mxr or mx,ring=ring if L0 else 0);return rf
def rails(cols,secs,up):
    """lower rows from sections + upper rails given as full 3D outlines (x,z,y)"""
    N=netof(cols,secs);return np.concatenate([N,np.stack([A([(x,y,z) for x,z,y in r],float) for r in up],1)],1)

def inner(so,x,z0,z1,y0,y1):
    for q in(1,-1): so.mesh([(q*x,y0,z0),(q*x,y0,z1),(q*x,y1,z1),(q*x,y1,z0)],[(3,2,1,0) if q>0 else (0,1,2,3)],FIX,BLK)
def lplate(so,y,z,sg,w=.5,h=.11):
    """far plate: one quad"""
    x=w/2*sg;so.mesh([(-x,y-h/2,z),(x,y-h/2,z),(x,y+h/2,z),(-x,y+h/2,z)],[(0,1,2,3)],FIX,WHT)
