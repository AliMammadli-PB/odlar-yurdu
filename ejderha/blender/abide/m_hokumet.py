# Hökumət evi (Dom Sovet, 1936-52): П-şəkilli plan, nəhəng tağlar, künc qüllələri, mərkəzi yarus
from lib import *
S1=hexc('d2b688');S2=hexc('dcc298');S3=hexc('c4a878');GL=hexc('33424c')
def halfcol(m,x,y0,y1,r,z=0,n=6):
    m.lathe([(r*1.35,y0),(r*1.1,y0+r*.9),(r*.9,y1-r*1.4),(r*1.45,y1-r*.3),(r*1.45,y1)],n,STONE,S2,x,z,a0=-.02,a1=pi+.02,crease=30)
def side(m,a,b,B=4.4,y=0,mg=0,wide=False,low=-3.,giant=20.5,skipbase=False):
    """tam hündürlük fasadı; qaytarır: karniz üstü"""
    ctx,L=m.face(a,b)
    with ctx:
        n=max(1,int(round((L-2*mg)/B)));W=(L-2*mg)/n;yb=y+9.2;yg=yb+giant;ya=yg+1.9
        m.quad((0,low,0),(L,low,0),(L,y,0),(0,y,0),STONE,S3)
        if mg:
            for X in(0,L-mg):
                for u,v in((y,yb),(yb,yg),(yg,ya),(ya,ya+8.2)):m.quad((X,u,0),(X+mg,u,0),(X+mg,v,0),(X,v,0),STONE,S1)
                if mg>1.4:   # künc sütunları əvəzinə çökük lövhə
                    c=X+mg/2;m.box(c-mg*.32,c+mg*.32,yb+1.2,yg-1.,0,.14,STONE,S2,'nb')
        for i in range(n):
            x0=mg+i*W;x1=x0+W;xc=(x0+x1)/2
            # kürsü: rustlu tağlar + ikinci mərtəbə
            aw=min(2.5,W*.55) if not wide else min(3.6,W*.6)
            m.cell(x0,x1,y,y+5.4,arch(xc,y+.15,aw,4.5,8),depth=.7,m=STONE,c=S3,pane=WIN,pc=GL,arch=.35,archp=.12,mull=1 if not wide else 2,trans=(.62,))
            m.cell(x0,x1,y+5.4,yb,rect(xc,y+6.2,1.7 if not wide else 2.6,2.0),depth=.35,m=STONE,c=S3,pc=GL,mull=1 if not wide else 2,trans=(.7,),arch=.18,archp=.08)
            # nəhəng tağ
            gw=W-1.35 if not wide else W-1.7;dp=1.15 if not wide else 2.6
            m.cell(x0,x1,yb,yg,arch(xc,yb+.55,gw,giant-1.3,10),depth=dp,m=STONE,c=S1,pane=None,rear=False,arch=.30,archp=.12)
            m.box(xc-.35,xc+.35,yg-1.05,yg-.15,0,.28,STONE,S2,'n')
            k=5;fh=(giant-.4)/k
            for j in range(k):   # arxadakı mərtəbələr
                yy=yb+.35+j*fh;top=j==k-1;ww=min(1.9,gw*.62) if not wide else gw*.66
                m.cell(x0,x1,yy,yy+fh,(arch if top else rect)(xc,yy+.95 if not top else yy+.6,ww,2.55 if not top else 2.7,*([] if not top else [6])),depth=.3,m=STONE,c=S2,z=-dp,pc=GL,mull=1 if not wide else 2,trans=(.66,),arch=0)
                if not top:m.box(xc-ww/2-.25,xc+ww/2+.25,yy+fh-.45,yy+fh+.55,-dp,-dp+.16,STONE,S1,'n')
            m.quad((x0,yb+.55,-dp),(x1,yb+.55,-dp),(x1,yb+.35,-dp),(x0,yb+.35,-dp),STONE,S2)
            if wide:   # lojiya döşəməsi/məhəccər
                m.balus([(x0+.85,-.35),(x1-.85,-.35)],yb+.55,1.05,step=.5)
            # attika qalereyası: qoşa tağlar və kiçik kvadratlar
            na=2 if not wide else 3;q=W/na
            for j in range(na):
                X=x0+(j+.5)*q;m.cell(X-q/2,X+q/2,ya,ya+4.9,arch(X,ya+.9,q-.95,3.2,6),depth=.6,m=STONE,c=S1,pc=GL,mull=1,trans=(.62,),arch=.16,archp=.08)
                m.cell(X-q/2,X+q/2,ya+4.9,ya+8.2,rect(X,ya+5.7,1.15,1.45),depth=.35,m=STONE,c=S1,pc=GL,mull=1)
        for i in range(n+1):   # yarımsütunlar (dayaqlarda)
            X=mg+i*W
            if (i in(0,n)) and mg<.5:X=.55 if i==0 else L-.55
            halfcol(m,X,yb+.5,yg,.36);halfcol(m,X,ya+.75,ya+4.6,.2,n=3)
            m.box(X-.42,X+.42,yg-.0,yg+.35,0,.62,STONE,S2,'n')
    return ya+8.2
def crown(m,P,y,h=1.7,p=1.15,bal=True,step=1.47):
    """əsas karniz: konsollar, məhəccər"""
    m.sweep(P,[(0,y-.45),(.18,y-.45),(.18,y-.2),(.3,y),(.3,y+.5),(p*.8,y+.62),(p*.8,y+1.05),(p,y+1.2),(p,y+h),(-.4,y+h),(-.4,y+h-.4)],True,STONE,S2)
    q=np.vstack([P,P[:1]])
    for a,b in zip(q[:-1],q[1:]):
        ctx,L=m.face(a,b)
        with ctx:
            k=max(1,int(L/step))
            for i in range(k):X=(i+.5)*L/k;m.box(X-.17,X+.17,y+.05,y+.62,.28,p*.78,STONE,S1,'nt')
    if bal:
        i=cw(ringxz(shapely.Polygon(P).buffer(-.25,join_style='mitre')));m.balus(i,y+h,1.25,True,STONE,S2,step=1.05,t=.36,post=4.4)
def vase(m,x,z,y,s=1.):m.box(x-.42*s,x+.42*s,y,y+.9*s,z-.42*s,z+.42*s,STONE,S2,'b');m.lathe([(.22*s,y+.9*s),(.14*s,y+1.1*s),(.45*s,y+1.6*s),(.5*s,y+2.*s),(.3*s,y+2.15*s),(.12*s,y+2.5*s),(0,y+2.9*s)],8,STONE,S2,x,z)
def obelisk(m,x,z,y,h=4.2,w=.8):
    m.box(x-w*.75,x+w*.75,y,y+h*.22,z-w*.75,z+w*.75,STONE,S2,'b');m.lathe([(w*.62,y+h*.22),(w*.38,y+h*.86),(0,y+h)],4,STONE,S2,x,z,flat=True,ph=pi/4);m.lathe([(0,y+h-.1),(.2,y+h+.1),(0,y+h+.4)],6,STONE,S2,x,z)
def tier(m,x0,x1,z0,z1,y,h,n,nz,open_=True,ob=True,aw=.62,bal=True,p=.75):
    """açıq arkadalı yuxarı yarus"""
    P=cw([(x0,z0),(x1,z0),(x1,z1),(x0,z1)]);m.sweep(P,[(.35,y-.02),(.35,y+.9),(.2,y+1.05),(0,y+1.05)],True,STONE,S2)
    for i in range(4):
        a,b=P[i],P[(i+1)%4];ctx,L=m.face(a,b);k=n if abs(a[1]-b[1])<.1 else nz;W=(L-1.6)/k
        with ctx:
            for X in(0,L-.8):
                m.quad((X,y,0),(X+.8,y,0),(X+.8,y+h,0),(X,y+h,0),STONE,S1)
                if open_:m.quad((X+.8,y,-.75),(X,y,-.75),(X,y+h,-.75),(X+.8,y+h,-.75),STONE,S1)
            for j in range(k):
                X0=.8+j*W;m.cell(X0,X0+W,y,y+h,arch(X0+W/2,y+1.05,W*aw+.0,h-2.0,10),depth=.75,m=STONE,c=S1,pane=None if open_ else WIN,pc=GL,rear=open_,arch=.2,archp=.1,mull=0 if open_ else 1,trans=() if open_ else (.6,))
                m.box(X0+W/2-.22,X0+W/2+.22,y+h-1.05,y+h-.45,0,.2,STONE,S2,'n')
            for j in range(k+1):halfcol(m,.8+j*W,y+1.05,y+h-.1,.27,n=4)
            if open_:   # içəridə geri çəkilmiş divar
                m.quad((1.9,y,-1.9),(L-1.9,y,-1.9),(L-1.9,y+h,-1.9),(1.9,y+h,-1.9),STONE,S3)
                for j in range(k):m.poly(arch(.8+(j+.5)*W,y+1.3,W*.4,h-3.2,6),(),'xy',-1.86,WIN,GL) if 2.6<.8+(j+.5)*W<L-2.6 else None
                m.quad((0,y+1.05,0),(L,y+1.05,0),(L,y+1.05,-1.9),(0,y+1.05,-1.9),STONE,S2);m.quad((0,y+h-.02,-1.9),(L,y+h-.02,-1.9),(L,y+h-.02,0),(0,y+h-.02,0),STONE,S3)
    m.sweep(P,[(0,y+h-.35),(.15,y+h-.35),(.25,y+h),(p*.8,y+h+.2),(p*.8,y+h+.55),(p,y+h+.7),(p,y+h+1.),(-.4,y+h+1.),(-.4,y+h)],True,STONE,S2);m.poly(P,(),'xz',y+h+.6,PAVE,'a99c84')
    if bal:m.balus(cw(ringxz(shapely.box(x0+.2,min(z0,z1)+.2,x1-.2,max(z0,z1)-.2))),y+h+1.,1.05,True,STONE,S2,step=1.1,t=.34,post=3.6)
    if ob:
        for x in(x0+.7,x1-.7):
            for z in(z0+.7,z1-.7):obelisk(m,x,z,y+h+1.)
    return y+h+1.
def build():
    m=Mesh('hokumet');y=0.;by=10.9
    with m.at(1300.85-1396,by,-881.5-196,math.atan2(.4018646,.9156991)):
        X=[(-32.6,0),(-32.6,-3.8),(-51.9,-3.8),(-51.9,14.8),(-48.6,14.8),(-48.6,42.9),(-51.9,42.9),(-51.9,63.),(-30.2,63.),(-30.2,42.9),(-33.4,42.9),(-33.4,15.1)]
        P=X+[(13.,15.1)][:0]+[(-13.2,15.1),(-13.2,17.6),(13.2,17.6),(13.2,15.1)]+[(-x,z) for x,z in X[::-1]];P=cw(P);n=len(P);yt=None
        for i in range(n):
            a,b=P[i],P[(i+1)%n];L=np.hypot(*(b-a));front=abs(a[1]-63)<.1 and abs(b[1]-63)<.1;cen=abs(a[1]-17.6)<.1 and abs(b[1]-17.6)<.1
            if L<4.4:side_plain(m,a,b)
            elif front:yt=side(m,a,b,6.2,wide=True,mg=1.7)
            elif cen:yt=side(m,a,b,7.8,wide=True,mg=1.5)
            else:yt=side(m,a,b,4.4,mg=1.5 if L<24 and L>16 else .0)
        # qurşaq karnizləri
        for yy,h,p in((5.3,.35,.18),(9.0,.75,.45),(29.6,1.95,.8)):m.sweep(P,corn(yy,h,p),True,STONE,S2)
        ytop=yt;crown(m,P,ytop);roof=ytop+1.3;m.poly(P,(),'xz',roof,PAVE,'a99c84')
        T=ytop+1.7
        # künc qüllələri
        for s in(-1,1):
            for z0,z1,xa,xb in((45.4,60.6,32.6,49.5),(-1.6,12.6,35.0,49.6)):
                x0,x1=(xa,xb) if s>0 else (-xb,-xa);t=tier(m,x0,x1,z0,z1,roof,8.6,4,3 if z0<0 else 4)
                t2=tier(m,x0+3.2,x1-3.2,z0+3.2,z1-3.2,t-.4,4.6,3,2 if z0<0 else 3,open_=False,ob=False,bal=False,p=.5);cx,cz=(x0+x1)/2,(z0+z1)/2;w,d=(x1-x0)/2-3.5,(z1-z0)/2-3.5
                # alçaq pilləli dam + şpil bünövrəsi
                for k in range(3):f=1-.24*k;m.box(cx-w*f,cx+w*f,t2-.4+.55*k,t2+.15+.55*k,cz-d*f,cz+d*f,STONE,S2,'b')
                obelisk(m,cx,cz,t2+1.2,4.4,.9)
            for zz in(1.5,): pass
        # mərkəzi yarus
        t=tier(m,-20.5,20.5,2.2,14.2,roof,8.8,9,3);t2=tier(m,-11.5,11.5,3.8,12.6,t-.4,6.0,5,2,open_=True,ob=True,bal=True,p=.6);m.box(-7.5,7.5,t2-.4,t2+1.6,5.4,11,STONE,S2,'b');m.box(-5.5,5.5,t2+1.6,t2+2.6,6.2,10.2,STONE,S2,'b')
        with m.at(0,t2+2.6,8.2):m.lathe([(.35,0),(.2,.6),(.09,1),(.06,9),(0,9.1)],8,DARK,'c8c8c4')
        # damda dekorativ vazalar (karnizdə ritm)
        for s in(-1,1):
            for z in(19,24,29,34,39):vase(m,s*48.9,z,ytop+1.7,.9);vase(m,s*33.1,z,ytop+1.7,.9)
            for x in(23,28):vase(m,s*x,14.6,ytop+1.7,.9)
        # həyət: pilləkənlər, döşəmə, giriş kürsüsü
        m.box(-33.2,33.2,-4,-.9,17.6,62.,PAVE,'b3a68e','b');
        for k in range(6):m.box(-14.5-.2*(5-k),14.5+.2*(5-k),-.9+.15*k,-.75+.15*k,17.,24.-1.*k,STONE,S3,'bn')
    # iki qoşa plan üçün bərk silindrlər
    M=np.array([[.9156991,.4018646],[-.4018646,.9156991]]);C=A(1300.85-1396,-881.5-196)
    for lx,lz,r,h in[(-42,5.5,10,60),(42,5.5,10,60),(-41,53,11,60),(41,53,11,60),(-41,24,8,46),(-41,36,8,46),(41,24,8,46),(41,36,8,46),(-26,7.5,8,46),(26,7.5,8,46),(-13,7.5,8,57),(0,7.5,8,68),(13,7.5,8,57)]:m.solids.append([*(M@A(lx,lz)+C),r,by-4,by+h])
    m.hide=D.inside(shapely.Polygon(D.G(D.LM['hokumet'])),.4);return m
def side_plain(m,a,b):
    ctx,L=m.face(a,b)
    with ctx:
        for u,v in((-3.,0),(0,5.4),(5.4,9.2),(9.2,16),(16,23),(23,29.7),(29.7,31.6),(31.6,35.7),(35.7,39.8)):m.quad((0,u,0),(L,u,0),(L,v,0),(0,v,0),STONE,S3 if v<9.3 else S1)
