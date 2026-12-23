# Alov qüllələri: 3 alov formalı şüşə qüllə + stilobat
from lib import *
def tower(key,H,prow,lean,seed):
    m=Mesh(key);poly=D.G(D.LM[key]);c=poly.mean(0);yb=float(D.h(poly[:,0],poly[:,1]).min())-2
    pr=D.G(prow);# daxili üz: prow-a ən uzaq iki künc
    e=nrm(pr-c);t=A(-e[1],e[0]);s=(poly-pr)@e;q=(poly-pr)@t;Lp=-s.min();W=q.max()-q.min();qc=(q.max()+q.min())/2
    # yerli koordinat: X (prow istiqaməti, daxili üz=0), Y yanal
    org=pr-e*Lp
    v0=[0,.08,.2,.34,.5,.64,.76,.86,.93,.975,1.];fL=[.93,.975,1.,.975,.885,.755,.60,.43,.275,.14,.02];fW=[.90,.96,1.,.985,.905,.79,.645,.47,.30,.155,.01]
    from scipy.interpolate import PchipInterpolator as PI
    F=PI(v0,fL);G_=PI(v0,fW);IN=PI([0,.25,.6,.85,1],[0,-1.2,.2,3.0,5.2])  # daxili üzün profili (+: içəri)
    LT=PI([0,.4,.7,.88,1],[0,.0,.35,1.3,3.6]);ck=PI([0,.3,.7,1],[1.2,1.6,2.4,3.])
    def plan(v,nf=20,ni=9):
        L=Lp*float(F(v));w=W/2*float(G_(v));x0=float(IN(v));ly=lean*float(LT(v));a=np.linspace(0,1,nf+1);k=float(ck(v))*min(1,w/8)
        # yanal: superellips qövs; daxili küncdən (x0-k, w) prow-a (x0+L,0)
        X=(x0-k)+(L+k)*a;ex=2.15;Y=w*np.clip(1-np.clip((X-x0-L*.16)/(L*.84),0,1)**ex,0,1)**.80;Y*=1-.055*np.clip((x0+L*.16-X)/(L*.16+k),0,1)**1.5
        A1=np.stack([X,Y],1)            # +t yanı daxili->prow
        A2=np.stack([X,-Y],1)
        b=np.linspace(-1,1,ni+1);wi=max(w*.93,.01);IN_=np.stack([x0+1.9*np.cos(b*pi/2)*min(1,w/10),b*wi],1)
        return A1,A2,IN_,ly
    fh=4.05;y0=yb;yt=yb+2+H;nfl=int((H+2)/fh);vs=[];
    def lift(P,v,ly,out=0):
        # qalxdıqca yana əyilmə prow tərəfə azca daha çox
        x=P[:,0];y=P[:,1]+ly;return org[None]+e[None]*x[:,None]+t[None]*(y+qc)[:,None]
    ys=[];y=y0
    while y<yb+2+H*.985:ys.append(y);y+=fh*(1 if y<yb+H*.9 else .75)
    ys.append(yt)
    band=.48;pro=.26
    # hər üz üçün şəbəkə: hər mərtəbədə [zolaq altı, zolaq üstü] cərgələri; zolaq çölə çıxır
    def skin(idx,flip,inner=False):
        rows=[];
        for i,y in enumerate(ys):
            v=min(1,max(0,(y-yb-2)/H));P=plan(v)
            Q=lift(P[idx],v,P[3]);rows.append((y,Q))
        # normal: plan boyunca
        for i in range(len(ys)-1):
            (ya,a),(yb_,b)=rows[i],rows[i+1];f=min(1,band/(yb_-ya));mid=a+(b-a)*f;top=i>=len(ys)-2
            def nn(q):d=np.gradient(q,axis=0);o=nrm(np.stack([-d[:,1],d[:,0]],1));return o*(-1 if flip else 1)
            o=nn((a+b)/2);wdt=np.hypot(*(a[0]-a[-1]));p=np.full((len(a),1),pro*min(1,wdt/12));p[[0,-1]]=0
            if inner and ya>yb+2+H*.90:   # yuxarıda daxili üz bitir, yalnız qanadlar
                continue
            S=lambda q,yy:np.column_stack([q[:,0],np.full(len(q),yy),q[:,1]])
            g=np.stack([S(mid,ya+(yb_-ya)*f),S(b,yb_)],1);N3=np.stack([np.column_stack([o[:,0],np.full(len(o),0),o[:,1]])]*2,1)
            sl=(np.linalg.norm(b-a,axis=1)*np.sign(((a-b)*o).sum(1)))/(yb_-ya);N3[...,1]=sl[:,None]
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(rows[4][1],axis=0).T))];U=np.stack([L,L],1)+(0 if idx==0 else 80 if idx==1 else 160)
            tone=1+.10*sin(i*1.7+seed);h_=(ya-yb)/H
            col=(hexc('566f80')*(1-h_*.25)+hexc('7f97a6')*h_*.25)*tone if not inner else hexc('4b5f6d')*tone
            m.grid(g,LED,col,flip=flip,u=U,N=N3)
            a2=a+o*p;m2=mid+o*p;bc=hexc('a9b4ba')
            z=[S(a,ya),S(a2,ya),S(m2,ya+band*(f*(yb_-ya)/band)),S(mid,ya+(yb_-ya)*f)]
            for k in range(3):m.grid(np.stack([z[k],z[k+1]],1),DARK,bc,flip=flip,u=U,smooth=(k==1),N=N3 if k==1 else np.broadcast_to(A(0,-1 if k==0 else 1,0),(len(a),2,3)))
    # +t yanı: kənardan baxanda daxili->prow istiqaməti sola? işarə yoxlanır (view-da ters=0 olmalı)
    s0=np.cross(np.r_[e[0],0,e[1]],[0,1,0]);fl=(s0@np.r_[t[0],0,t[1]])<0
    skin(0,fl);skin(1,not fl);skin(2,fl)
    # qanad kənarları (daxili üzdən çıxan nazik uclar): qalınlıq
    for sg,idx in((1,0),(-1,1)):
        E1=[];E2=[]
        for y in ys:
            v=min(1,max(0,(y-yb-2)/H));P=plan(v);q=lift(P[idx],v,P[3])[0];x=plan(v);i2=lift(P[2],v,P[3])[-1 if sg>0 else 0];
            if v>.90:i2=q+(lift(P[idx],v,P[3])[-1]-q)*.0+(-t*sg)*min(.6,W/2*float(G_(v)))
            E1.append([q[0],y,q[1]]);E2.append([i2[0],y,i2[1]])
        G2=np.stack([np.array(E1),np.array(E2)],0);m.grid(G2,DARK,hexc('8d999f'),flip=(sg>0)!=fl)
        # yuxarı daxili səth (qabığın arxası)
        R1=[];
        for y in ys:
            v=min(1,max(0,(y-yb-2)/H))
            if v<.885:continue
            P=plan(v);q=lift(P[idx],v,P[3]);w=min(.6,W/2*float(G_(v)));R1.append(np.column_stack([q[:,0]-t[0]*sg*w,np.full(len(q),y),q[:,1]-t[1]*sg*w]))
        if len(R1)>1:m.grid(np.stack(R1,1),DARK,hexc('7c888f'),flip=(sg>0)!=fl)
    m.solids=[]
    for a,b in zip(np.linspace(0,.94,6)[:-1],np.linspace(0,.94,6)[1:]):
        v=(a+b)/2;x=float(IN(v))+Lp*float(F(v))*.45;p=org+e*x+t*(qc+lean*float(LT(v)));m.solids.append([*p,.42*(Lp*float(F(v))+W*float(G_(v)))/2*1.0,yb+a*H,yb+2+b*H])
    m.info=dict(yb=yb,H=H);return m
def podium():
    m=Mesh('alovpodium');i=[k for k in D.near(-915-1396,700-196,60) if D.bh[k]>12 and len(D.R[k][0])>20][0];m.hide=[i]+[k for k in D.near(-876-1396,633-196,14)]
    P=shapely.Polygon(D.R[i][0]).buffer(0);full=shapely.unary_union([P]+[shapely.Polygon(D.G(D.LM[k])).buffer(.5) for k in('alov1','alov2','alov3')]).buffer(1.5).buffer(-1.5)
    if full.geom_type!='Polygon':full=max(full.geoms,key=lambda g:g.area)
    base=shapely.Polygon(full.exterior).simplify(.6);T1=base.buffer(-.5,join_style='mitre').simplify(.5);tw=shapely.unary_union([shapely.Polygon(D.G(D.LM[k])).buffer(-3) for k in('alov1','alov2','alov3')])
    r=cw(ringxz(base));y0=base_y(r)[0];top=119.
    wh='e4e0d6';gl='4a6170'
    # aşağı: daş kürsü + vitrin mərtəbələri (yamacda görünən qədər)
    m.sweep(r,[(0,y0),(0,103.2)],True,STONE,'b9ab92');m.curtain(r,103.2,top,5.27,band=1.25,rec=.45,fin=3.,find=.05,finw=.16,cb=wh,cg=gl,cf='c9ccca')
    m.sweep(r,[(-.6,top),(0,top),(.7,top),(.7,top+.55),(-.35,top+.55),(-.35,top+.0)],True,WHITE,wh);m.rail(cw(ringxz(base.buffer(-.3))),top+.5,1.1)
    def flat(g,y,mm,c):
        for q in getattr(g,'geoms',[g]):
            if q.area>2:m.poly(ringxz(q),[np.array(h.coords)[:-1] for h in q.interiors],'xz',y,mm,c)
    flat(base,top+.02,PAVE,'9d978a')
    # üst yarus: dalğavari şüşə dam (atrium) qüllələr arasında
    in2=base.buffer(-9).simplify(.8).difference(tw.buffer(6)).buffer(-2).buffer(2)
    in2=max(getattr(in2,'geoms',[in2]),key=lambda g:g.area);q=cw(resample(smoothp(ringxz(in2.simplify(3)),2),3.));m.curtain(q,top,top+5,5.,band=.5,rec=.3,fin=0,cb=wh,cg=gl,smooth=40);m.sweep(q,[(0,top+5),(1.3,top+5),(1.3,top+5.4),(0,top+5.5)],True,WHITE,wh,smooth=40);flat(shapely.Polygon(q),top+5.45,WHITE,'cfccc2')
    c=np.array(in2.centroid.coords[0]);f=nrm(A(.1,1));# atrium günbəzi
    a=np.linspace(0,2*pi,49);S=[]
    for k in np.linspace(0,1,9):S.append(np.stack([c[0]+(np.cos(-a)*13)*cos(k*pi/2),np.full(49,top+5.3+5.2*sin(k*pi/2)),c[1]+(np.sin(-a)*24)*cos(k*pi/2)],1))
    m.grid(np.stack(S,1),GLASS,'6f8794',closed=True)
    for k in range(0,48,4):
        p=np.array([s[k] for s in S]);
        for u,v in zip(p[:-1],p[1:]):
            d=nrm(np.cross(v-u,[0,1,0]));w=d*.12;up=A(0,.12,0);m.quad(u-w+up,u+w+up,v+w+up,v-w+up,DARK,'c9ccca');m.quad(u+w+up,u-w+up,v-w+up,v+w+up,DARK,'c9ccca')
    # yaşıllıq ləkələri damda
    rg=np.random.default_rng(3);gr=base.buffer(-3).difference(shapely.Polygon(q).buffer(2)).difference(tw.buffer(5))
    for g in getattr(gr,'geoms',[gr]):
        if g.area>25:flat(g.buffer(-1),top+.35,LEAF,None);[m.sweep(cw(ringxz(z)),[(0,top),(0,top+.35)],True,STONE,'b9ab92') for z in getattr(g.buffer(-1),'geoms',[g.buffer(-1)]) if z.geom_type=='Polygon' and z.area>5]
    x,z=np.array(base.centroid.coords[0]);m.solids=[[x+dx,z+dz,rr,100,top+6] for dx,dz,rr in((0,0,42),(8,45,30),(0,-40,28))];return m
def build():
    return [tower('alov1',182.,(-866.4,805.4),-1.,0),tower('alov2',165.,(-1005.8,687.2),1.,1),tower('alov3',161.,(-900.,571.9),1.,2),podium()]
