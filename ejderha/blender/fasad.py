# Bakı fasad modulları: 4 oxa 4 mərtəbə (0 zəmi, 1-2 orta, 3 üst). Blender/Cycles ortoqrafik buferlər -> numpy dirt/daş -> webp
import bpy,sys,math,random,numpy as np,os
OUT='/home/user/baku/ejderha/blender/fasad/';RES=int(os.environ.get('RES','1024'));SPP=int(os.environ.get('SPP','16'))
V=[];F=[];C=[];M=[]  # təpə, üz, rəng, maska(divar,şüşə,lövhə)
WALL=(1,0,0);GL=(0,1,0);SG=(0,.5,0);NO=(0,0,0);TR=(.6,0,0)
def quad(a,b,c,d,col,m=NO):
    n=len(V);V.extend([a,b,c,d]);F.append((n,n+1,n+2,n+3));C.append(col);M.append(m)
def box(x0,x1,y0,y1,z0,z1,col,m=NO):
    # y0 kameraya yaxın (mənfi)
    p=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];n=len(V);V.extend(p)
    for f in((0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5),(1,5,7,3),(0,2,6,4)):F.append(tuple(n+i for i in f));C.append(col);M.append(m)
def cyl(x,z0,z1,y,r,col,m=NO,s=8):
    n=len(V)
    for i in range(s):
        a=2*math.pi*i/s;V.append((x+r*math.cos(a),y+r*math.sin(a),z0));V.append((x+r*math.cos(a),y+r*math.sin(a),z1))
    for i in range(s):
        j=(i+1)%s;F.append((n+2*i,n+2*j,n+2*j+1,n+2*i+1));C.append(col);M.append(m)
def tube(p,r,col,m=NO):
    for a,b in zip(p,p[1:]):
        if abs(a[0]-b[0])<1e-4:cyl(a[0],min(a[2],b[2]),max(a[2],b[2]),a[1],r,col,m)
        else:box(min(a[0],b[0]),max(a[0],b[0]),a[1]-r,a[1]+r,a[2]-r,a[2]+r,col,m)
arch=lambda x0,x1,zs,k=1:(lambda x:zs+k*math.sqrt(max(0,((x1-x0)/2)**2-(x-(x0+x1)/2)**2)))
oge=lambda x0,x1,zs,h:(lambda x:zs+h*(1-abs((x-(x0+x1)/2)/((x1-x0)/2))**1.7))  # çatma tağ
flat=lambda z:(lambda x:z)
def cell(x0,x1,z0,z1,ox0,ox1,oz0,top,dep=.22,col=(200,200,200),m=WALL,y=0,N=18,rc=None):
    rc=rc or col
    quad((x0,y,z0),(ox0,y,z0),(ox0,y,z1),(x0,y,z1),col,m);quad((ox1,y,z0),(x1,y,z0),(x1,y,z1),(ox1,y,z1),col,m)
    if oz0>z0+1e-3:quad((ox0,y,z0),(ox1,y,z0),(ox1,y,oz0),(ox0,y,oz0),col,m);quad((ox0,y,oz0),(ox1,y,oz0),(ox1,y+dep,oz0),(ox0,y+dep,oz0),rc,m)
    X=[ox0+(ox1-ox0)*i/N for i in range(N+1)] if abs(top(ox0)-top((ox0+ox1)/2))>1e-4 else [ox0,ox1]
    for a,b in zip(X,X[1:]):
        quad((a,y,top(a)),(b,y,top(b)),(b,y,z1),(a,y,z1),col,m);quad((a,y+dep,top(a)),(b,y+dep,top(b)),(b,y,top(b)),(a,y,top(a)),rc,m)
    quad((ox0,y,oz0),(ox0,y+dep,oz0),(ox0,y+dep,top(ox0)),(ox0,y,top(ox0)),rc,m);quad((ox1,y+dep,oz0),(ox1,y,oz0),(ox1,y,top(ox1)),(ox1,y+dep,top(ox1)),rc,m)
def solid(x0,x1,z0,z1,col=(200,200,200),m=WALL,y=0):quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),col,m)
def band(x0,x1,z0,top,y,w,d,col,m=WALL,N=20):
    # açırıma haşiyə (arxivolt / nalikniq)
    X=[x0+(x1-x0)*i/N for i in range(N+1)];cx=(x0+x1)/2;hw=(x1-x0)/2
    def off(x):
        k=(x-cx)/hw;return cx+k*(hw+w),top(x)+w*(1 if abs(top(x0)-top(cx))<1e-4 else math.sqrt(max(0,1-k*k*.55)))
    P=[(x0,z0)]+[(x,top(x)) for x in X]+[(x1,z0)];Q=[(x0-w,z0)]+[off(x) for x in X]+[(x1+w,z0)]
    for i in range(len(P)-1):
        a,b,c,e=P[i],P[i+1],Q[i+1],Q[i];quad((e[0],y-d,e[1]),(a[0],y-d,a[1]),(b[0],y-d,b[1]),(c[0],y-d,c[1]),col,m);quad((e[0],y,e[1]),(e[0],y-d,e[1]),(c[0],y-d,c[1]),(c[0],y,c[1]),col,m)
def window(x0,x1,z0,top,y,fr=(235,235,232),mull=1,tran=.3,w=.055,curt=None):
    # çərçivə + şüşə
    N=16;X=[x0+(x1-x0)*i/N for i in range(N+1)]
    for a,b in zip(X,X[1:]):quad((a,y+.04,z0),(b,y+.04,z0),(b,y+.04,top(b)),(a,y+.04,top(a)),(60,70,80),GL)
    box(x0,x0+w,y-.02,y+.05,z0,top(x0),fr);box(x1-w,x1,y-.02,y+.05,z0,top(x1),fr);box(x0,x1,y-.02,y+.05,z0,z0+w,fr)
    for a,b in zip(X,X[1:]):quad((a,y-.02,top(a)-w),(b,y-.02,top(b)-w),(b,y-.02,top(b)),(a,y-.02,top(a)),fr)
    for i in range(mull):
        x=x0+(x1-x0)*(i+1)/(mull+1);box(x-w*.45,x+w*.45,y-.02,y+.05,z0,top(x),fr)
    if tran:zt=z0+(top(x0)-z0)*(1-tran) if abs(top(x0)-top((x0+x1)/2))<1e-4 else top(x0);box(x0,x1,y-.02,y+.05,zt-w*.4,zt+w*.4,fr)
def ac(x,z,rnd):
    c=rnd.choice([(226,226,220),(214,212,204),(200,198,190)]);box(x-.42,x+.42,-.36,-.06,z,z+.56,c);n=14
    for i in range(n):
        a=2*math.pi*i/n;b=2*math.pi*(i+1)/n;V.extend([(x-.1,-.365,z+.28),(x-.1+.22*math.cos(a),-.365,z+.28+.22*math.sin(a)),(x-.1+.22*math.cos(b),-.365,z+.28+.22*math.sin(b))]);F.append((len(V)-3,len(V)-2,len(V)-1));C.append((70,72,74));M.append(NO)
    box(x-.36,x-.32,-.3,0,z-.06,z,(90,90,90));box(x+.32,x+.36,-.3,0,z-.06,z,(90,90,90));tube([(x+.46,-.05,z+.3),(x+.46,-.05,z-.9)],.018,(210,210,205))
def dish(x,z,rnd):
    n=14;r=.36
    for i in range(n):
        a=2*math.pi*i/n;b=2*math.pi*(i+1)/n;V.extend([(x,-.42,z),(x+r*math.cos(a),-.56,z+r*math.sin(a)*.9),(x+r*math.cos(b),-.56,z+r*math.sin(b)*.9)]);F.append((len(V)-3,len(V)-2,len(V)-1));C.append((206,206,202));M.append(NO)
def rail(x0,x1,y,z0,z1,col=(38,38,40),step=.12,orn=0):
    box(x0,x1,y-.02,y+.02,z1-.05,z1,col);box(x0,x1,y-.015,y+.015,z0+.05,z0+.09,col);n=max(2,int((x1-x0)/step))
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;box(x-.011,x+.011,y-.011,y+.011,z0,z1,col)
        if orn and i<n:
            xm=x+(x1-x0)/n/2;box(xm-.035,xm+.035,y-.012,y+.012,z0+.42,z0+.49,col);box(xm-.03,xm+.03,y-.012,y+.012,z0+.6,z0+.66,col)
def sign(x0,x1,z0,z1,txt,bg,fg,y=-.16):
    box(x0,x1,y,0,z0,z1,bg,SG);TX.append((txt,(x0+x1)/2,(z0+z1)/2,(z1-z0)*.62,(x1-x0)*.86,y-.02,fg))
SHOP=['APTEK','MARKET','ÇÖRƏK','ÇAY EVİ','DÖNƏR','GÜL','OPTİKA','BƏRBƏR','MEBEL','KİTAB','LOMBARD','TƏMİR','ŞİRNİYYAT','QƏNNADI','PALTAR','BANK','KAFE','ƏT','SALON','AYAQQABI']
SC=[((24,110,64),(250,250,245)),((178,32,34),(255,250,240)),((26,60,120),(250,250,250)),((240,238,232),(30,30,34)),((36,34,36),(244,200,110)),((216,150,30),(40,20,10)),((90,24,60),(250,236,220))]
def shopfront(x0,x1,z0,h,rnd,fr=(48,46,46)):
    bg,fg=rnd.choice(SC);cell(x0,x1,z0,z0+h,x0+.22,x1-.22,z0+.12,flat(z0+h-.95),.3);x=x0+.22;W=x1-x0-.44;dw=.95;dx=rnd.choice([0,W-dw]);window(x0+.22,x1-.22,z0+.12,flat(z0+h-.95),.28,fr,2,0,.06);box(x+dx,x+dx+.07,.2,.3,z0+.05,z0+2.3,fr);box(x+dx+dw-.07,x+dx+dw,.2,.3,z0+.05,z0+2.3,fr);box(x+dx+.1,x+dx+.14,.14,.2,z0+.8,z0+1.3,(180,170,140))
    sign(x0+.16,x1-.16,z0+h-.9,z0+h-.32,rnd.choice(SHOP),bg,fg)
    if rnd.random()<.45:
        k=rnd.choice([(150,34,30),(34,84,60),(196,180,150)]);n=8
        for i in range(n):a=x0+.2+(x1-x0-.4)*i/n;b=x0+.2+(x1-x0-.4)*(i+1)/n;quad((a,-1.0,z0+h-1.45),(b,-1.0,z0+h-1.45),(b,-.02,z0+h-.95),(a,-.02,z0+h-.95),k if i%2 else (232,226,212));quad((a,-1.0,z0+h-1.62),(b,-1.0,z0+h-1.62),(b,-1.0,z0+h-1.45),(a,-1.0,z0+h-1.45),k if i%2 else (232,226,212))
W0=(200,200,200);W1=(226,226,226);W2=(172,172,172)
def cornice(X,z,d=.5,dent=1,h=.7):
    for i,(k,t) in enumerate([(.25,.12),(.55,.14),(1,.18),(.86,.1)]):pass
    box(0,X,-d*.25,0,z,z+h*.3,W1,WALL);box(0,X,-d*.6,0,z+h*.42,z+h*.62,W1,WALL);box(0,X,-d,0,z+h*.62,z+h*.86,W1,WALL);box(0,X,-d*.8,0,z+h*.86,z+h,W2,WALL)
    if dent:
        n=int(X/.42)
        for i in range(n):x=(i+.5)*X/n;box(x-.09,x+.09,-d*.5,0,z+h*.2,z+h*.44,W1,WALL)
# ------------------------------------------------ tərzlər
def s_house(rnd,bw,fh):  # alçaq həyət evi
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh
            if r==0 and b==1:
                c=rnd.choice([(44,82,70),(98,46,36),(52,62,84)]);cell(x,x+bw,z,z+fh,x+.35,x+bw-.35,z,flat(z+2.35),.16);box(x+.35,x+bw-.35,.06,.14,z,z+2.35,c)
                for i in range(1,6):box(x+.35+(bw-.7)*i/6-.02,x+.35+(bw-.7)*i/6+.02,.03,.06,z+.1,z+2.25,c)
                box(x+bw/2-.012,x+bw/2+.012,.02,.06,z,z+2.35,(20,20,20))
            else:
                w=1.25;a=x+bw/2-w/2;cell(x,x+bw,z,z+fh,a,a+w,z+.95,flat(z+2.3),.2);window(a,a+w,z+.95,flat(z+2.3),.16,rnd.choice([(236,236,234),(118,78,48),(230,228,220)]),1,.0);box(a-.08,a+w+.08,-.07,0,z+.87,z+.95,W1,WALL)
                if r==0:
                    for i in range(1,9):xx=a+w*i/9;box(xx-.009,xx+.009,-.05,-.03,z+.95,z+2.3,(46,44,42))
                    for q in(1.3,1.9):box(a,a+w,-.05,-.03,z+q-.01,z+q+.01,(46,44,42))
                if rnd.random()<.4:ac(a+w+.62 if b<3 else a-.6,z+1.5,rnd)
        box(0,4*bw,-.05,0,(r+1)*fh-.2,(r+1)*fh-.05,W1,WALL)
    tube([(0,-.09,2.62),(4*bw,-.09,2.62)],.03,(214,176,48))
def s_tarixi(rnd,bw,fh):  # neft bumu dövrü: tağlı, oymalı
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if r==0:
                if b==2:
                    w=1.7;a=c-w/2;t=arch(a,a+w,z+2.35);cell(x,x+bw,z,z+fh,a,a+w,z,t,.45);window(a,a+w,z+2.35,t,.4,(74,44,26),2,0,.07);box(a,a+w,.36,.44,z,z+2.35,(92,54,30))
                    for k in(0,1):box(a+.1+k*w/2,a+w/2-.1+k*w/2,.32,.36,z+.2,z+1,(108,64,36));box(a+.1+k*w/2,a+w/2-.1+k*w/2,.32,.36,z+1.15,z+2.2,(108,64,36))
                    band(a,a+w,z,t,0,.26,.12,W1);box(c-.16,c+.16,-.24,0,z+3.12,z+3.62,W1,WALL)
                else:shopfront(x+.18,x+bw-.18,z,fh-.35,rnd,(58,38,26));solid(x,x+.18,z,z+fh);solid(x+bw-.18,x+bw,z,z+fh);solid(x+.18,x+bw-.18,z+fh-.35,z+fh)
                n=7
                for i in range(n):box(x-.2,x+.2,-.09,0,z+i*(fh-.4)/n+.03,z+(i+1)*(fh-.4)/n-.03,W1,WALL)
            else:
                w=1.32;a=c-w/2;h=1.55 if r<3 else 1.3;t=arch(a,a+w,z+.75+h) if r!=2 else flat(z+3.0);cell(x,x+bw,z,z+fh,a,a+w,z+(.12 if r==1 and b in(1,2) else .75),t,.3);window(a,a+w,z+(.12 if r==1 and b in(1,2) else .75),t,.26,rnd.choice([(96,58,34),(236,234,228),(86,50,30)]),1,.3,.06)
                band(a,a+w,z+.75,t,0,.2,.11,W1);box(a-.34,a+w+.34,-.2,0,z+.6,z+.75,W1,WALL);box(a-.26,a-.12,-.14,0,z+.36,z+.6,W1,WALL);box(a+w+.12,a+w+.26,-.14,0,z+.36,z+.6,W1,WALL)
                if r==2:
                    for i in range(8):f=i/8;box(a-.35+f*.88,a+w+.35-f*.88,-.22+.02*i,0,z+3.28+i*.06,z+3.35+i*.06,W1,WALL)
                    box(a-.4,a+w+.4,-.24,0,z+3.2,z+3.3,W1,WALL)
                else:box(c-.13,c+.13,-.22,0,t(c)-.05,t(c)+.42,W1,WALL)
                # oymalı panno
                for i in range(5):
                    xx=a+.12+i*(w-.24)/4;box(xx-.07,xx+.07,-.05,0,z+.4,z+.54,W2,WALL)
                # pilyastr + kapitel
                box(x-.19,x+.19,-.13,0,z+.1,z+fh-.55,W1,WALL);box(x-.25,x+.25,-.19,0,z+fh-.62,z+fh-.44,W1,WALL);box(x-.22,x+.22,-.17,0,z+fh-.8,z+fh-.7,W2,WALL);box(x-.23,x+.23,-.17,0,z+.08,z+.3,W1,WALL)
                for q in(-.08,0,.08):box(x+q-.018,x+q+.018,-.15,-.13,z+.4,z+fh-.9,W2,WALL)
                if r==3 and rnd.random()<.3:ac(c,z+.02,rnd)
        if r<3:box(0,4*bw,-.24,0,(r+1)*fh-.36,(r+1)*fh-.18,W1,WALL);box(0,4*bw,-.15,0,(r+1)*fh-.18,(r+1)*fh-.02,W2,WALL)
    x0,x1=bw*1.02,bw*2.98;box(x0,x1,-1.0,0,fh-.02,fh+.12,W1,WALL);rail(x0+.05,x1-.05,-.96,fh+.12,fh+1.1,(32,32,34),.13,1)
    for x in(x0+.3,(x0+x1)/2,x1-.3):box(x-.13,x+.13,-.75,0,fh-.5,fh-.02,W1,WALL);box(x-.11,x+.11,-.4,0,fh-.85,fh-.5,W1,WALL)
    cornice(4*bw,4*fh-.72,.62)
def s_tarixi2(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2;w=1.25;a=c-w/2
            if r==0 and b!=1:shopfront(x+.1,x+bw-.1,z,fh-.3,rnd,(40,40,42));solid(x,x+.1,z,z+fh);solid(x+bw-.1,x+bw,z,z+fh);solid(x+.1,x+bw-.1,z+fh-.3,z+fh);continue
            if r==0:
                a=c-.8;t=oge(a,a+1.6,z+2.2,.95);cell(x,x+bw,z,z+fh,a,a+1.6,z,t,.5);box(a,a+1.6,.42,.5,z,z+2.2,(70,44,28));window(a,a+1.6,z+2.2,t,.44,(70,44,28),3,0);band(a,a+1.6,z,t,0,.22,.14,W1);band(a-.24,a+1.84,z,oge(a-.24,a+1.84,z+2.2,1.2),0,.1,.2,W2);continue
            tp=[None,oge(a,a+w,z+2.45,.62),flat(z+2.75),arch(a,a+w,z+2.2)][r];cell(x,x+bw,z,z+fh,a,a+w,z+.7,tp,.28);window(a,a+w,z+.7,tp,.24,rnd.choice([(236,234,230),(110,70,42)]),1,.28);band(a,a+w,z+.7,tp,0,.15,.09,W1)
            for s in(a-.27,a+w+.27):cyl(s,z+.72,z+2.35,-.08,.075,W1,WALL,10);box(s-.12,s+.12,-.2,0,z+2.35,z+2.5,W1,WALL);box(s-.12,s+.12,-.2,0,z+.56,z+.72,W1,WALL)
            box(a-.45,a+w+.45,-.18,0,z+.45,z+.56,W1,WALL)
            if r==2:box(a-.5,a+w+.5,-.26,0,z+2.98,z+3.1,W1,WALL);box(a-.42,a+w+.42,-.18,0,z+2.86,z+2.98,W2,WALL)
            if r==1 and b in(0,3):box(x+.25,x+bw-.25,-.95,0,z+.02,z+.16,W1,WALL);rail(x+.3,x+bw-.3,-.9,z+.16,z+1.12,(30,30,32),.12,1)
            # şəbəkə panno
            for i in range(6):
                for j in range(2):
                    xx=a+(i+.5)*w/6;box(xx-.06,xx+.06,-.04,0,z+.12+j*.15,z+.22+j*.15,W2,WALL)
            if rnd.random()<.25:ac(x+.42,z+1.2,rnd)
        if r<3:box(0,4*bw,-.2,0,(r+1)*fh-.3,(r+1)*fh-.16,W1,WALL)
    cornice(4*bw,4*fh-.8,.7,1,.8)
    n=int(4*bw/.55)
    for i in range(n):
        x=(i+.5)*4*bw/n;cell(x-.275,x+.275,4*fh-1.25,4*fh-.8,x-.18,x+.18,4*fh-1.25,oge(x-.18,x+.18,4*fh-1.12,.22),.1,W0,WALL,-.12,8)
def s_stalin(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if r==0:
                w=2.0;a=c-w/2;t=arch(a,a+w,z+2.5);cell(x,x+bw,z,z+fh,a,a+w,z+.25,t,.5);window(a,a+w,z+.25,t,.45,(58,42,32),2,.3,.07)
                n=8
                for i in range(n):
                    zz=z+i*fh/n
                    for u,v in((x,a-.06),(a+w+.06,x+bw)):
                        box(u+.02,v-.02,-.08,0,zz+.03,zz+fh/n-.03,W1,WALL)
                band(a,a+w,z+.25,t,0,.24,.13,W1)
            else:
                w=1.45;a=c-w/2;t=flat(z+3.05) if r<3 else arch(a,a+w,z+2.3)
                if r==2 and b in(1,2):
                    cell(x,x+bw,z,z+fh,x+.45,x+bw-.45,z+.1,arch(x+.45,x+bw-.45,z+2.4),1.1,W0);window(x+.9,x+bw-.9,z+.1,flat(z+2.6),1.05,(110,74,46),1,.3);solid(x+.4,x+.9,z+.1,z+3.9,W2,WALL,1.08);solid(x+bw-.9,x+bw-.4,z+.1,z+3.9,W2,WALL,1.08);solid(x+.9,x+bw-.9,z+2.6,z+3.9,W2,WALL,1.08);n=9
                    for i in range(n):cyl(x+.55+(bw-1.1)*i/(n-1),z+.2,z+.95,.12,.055,W1,WALL,8)
                    box(x+.4,x+bw-.4,-.02,.26,z+.95,z+1.1,W1,WALL);band(x+.45,x+bw-.45,z+.1,arch(x+.45,x+bw-.45,z+2.4),0,.2,.12,W1)
                else:
                    cell(x,x+bw,z,z+fh,a,a+w,z+.8,t,.32);window(a,a+w,z+.8,t,.28,(112,74,46),1,.3,.06);band(a,a+w,z+.8,t,0,.18,.1,W1);box(a-.3,a+w+.3,-.2,0,z+.62,z+.8,W1,WALL)
                    if r==1:box(a-.35,a+w+.35,-.28,0,z+3.3,z+3.45,W1,WALL);box(a-.25,a+w+.25,-.16,0,z+3.2,z+3.3,W2,WALL)
                    if rnd.random()<.3:ac(c,z+.02,rnd)
                box(x-.24,x+.24,-.16,0,z,z+fh,W1,WALL)
                for q in(-.1,0,.1):box(x+q-.02,x+q+.02,-.19,-.16,z+.05,z+fh-.05,W2,WALL)
        if r in(0,2):box(0,4*bw,-.34,0,(r+1)*fh-.3,(r+1)*fh-.04,W1,WALL)
    cornice(4*bw,4*fh-.95,.85,1,.95)
GLZ=[(236,236,234),(222,220,214),(126,84,54),(150,170,180),(96,64,44),(206,214,216)]
def balcony(x0,x1,z,fh,d,rnd,mode,panel=None):
    # mode 0 açıq məhəccər, 1 şüşələnmiş, 2 yarım tikilmiş
    p=panel or rnd.choice([(196,190,176),(150,172,168),(206,186,150),(176,182,186),(190,150,120),(214,212,206)]);box(x0,x1,-d,0,z-.14,z,W2,WALL)
    if mode==0:
        rail(x0,x1,-d,z,z+1.05,rnd.choice([(60,62,64),(90,110,100),(120,70,50)]),.13)
        for k in range(rnd.randint(0,4)):xx=rnd.uniform(x0+.2,x1-.6);cc=rnd.choice([(210,60,50),(240,240,236),(60,90,150),(220,180,70),(110,150,120)]);box(xx,xx+rnd.uniform(.25,.55),-d+.18,-d+.2,z+rnd.uniform(1.0,1.2),z+1.85,cc)
    else:
        fr=rnd.choice(GLZ);box(x0,x1,-d,-d+.08,z-.1,z+.98,p)
        for i in range(int((x1-x0)/.3)):xx=x0+.15+i*.3;box(xx-.012,xx+.012,-d-.015,-d,z-.08,z+.95,tuple(int(v*.82) for v in p))
        n=max(3,int((x1-x0)/.72));zt=z+fh-.3
        quad((x0,-d+.05,z+.98),(x1,-d+.05,z+.98),(x1,-d+.05,zt),(x0,-d+.05,zt),(60,70,80),GL)
        for i in range(n+1):xx=x0+(x1-x0)*i/n;box(xx-.03,xx+.03,-d,-d+.07,z+.98,zt,fr)
        box(x0,x1,-d,-d+.07,z+.98,z+1.05,fr);box(x0,x1,-d,-d+.07,zt-.06,zt,fr);box(x0,x1,-d-.05,0,zt,zt+.1,(170,168,162));box(x0,x1,-d,-d+.07,z+2.02,z+2.07,fr)
        for x in(x0,x1):quad((x,0,z+.98),(x,-d,z+.98),(x,-d,zt),(x,0,zt),(60,70,80),GL);quad((x,0,z-.1),(x,-d,z-.1),(x,-d,z+.98),(x,0,z+.98),p)
def s_xrus(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if r==0 and b==3:cell(x,x+bw,z,z+fh,c-.6,c+.6,z,flat(z+2.2),.3);box(c-.6,c+.6,.2,.28,z,z+2.2,(70,60,56));box(c-.55,c-.03,.16,.2,z+.1,z+2.1,(88,74,66));box(c-1.2,c+1.2,-1.2,0,z+2.4,z+2.56,W2,WALL);continue
            w=1.5;a=c-w/2;cell(x,x+bw,z,z+fh,a,a+w,z+.85,flat(z+2.35),.18);window(a,a+w,z+.85,flat(z+2.35),.14,rnd.choice(GLZ[:3]),rnd.choice([1,2]),0);box(a-.08,a+w+.08,-.09,0,z+.79,z+.85,(190,190,186))
            if r==0:
                for i in range(1,10):xx=a+w*i/10;box(xx-.01,xx+.01,-.06,-.04,z+.85,z+2.35,(70,70,72))
            if b in(0,2) and r>0:balcony(x+.15,x+bw-.15,z+.02,fh,.95,rnd,rnd.choice([0,1,1,1]))
            elif rnd.random()<.6:ac(a+w+.55 if b==1 else a-.55,z+rnd.uniform(.5,1.5),rnd)
            if rnd.random()<.25 and r>0 and b in(1,3):dish(x+.35,z+2.2,rnd)
    tube([(0,-.1,2.95),(4*bw,-.1,2.95)],.035,(216,178,50))
    for x in(bw*1.04,bw*3.03):tube([(x,-.1,2.95),(x,-.1,4*fh)],.028,(216,178,50))
    tube([(bw*2.02,-.12,0),(bw*2.02,-.12,4*fh)],.06,(150,150,146));box(0,4*bw,-.35,0,4*fh-.16,4*fh,W2,WALL)
def s_panel(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2;L=b in(1,2)
            if L and r>0 or L and r==0 and b==1:
                cell(x,x+bw,z,z+fh,x+.12,x+bw-.12,z+.06,flat(z+fh-.12),1.0,W0);solid(x+.1,x+bw-.1,z,z+fh,W2,WALL,.98);window(x+.5,x+1.3,z+.08,flat(z+2.2),.94,rnd.choice(GLZ[:3]),0,0);window(x+1.45,x+bw-.5,z+.9,flat(z+2.2),.94,rnd.choice(GLZ[:3]),1,0)
                m=rnd.choice([0,1,1,2]);p=rnd.choice([(196,190,176),(146,170,178),(206,176,134),(210,206,198),(180,120,96)])
                if m==0:rail(x+.12,x+bw-.12,.05,z+.06,z+1.08,(70,72,74),.13);[box(xx,xx+.4,.2,.22,z+1.1,z+1.8,rnd.choice([(150,92,84),(214,212,204),(104,122,150),(186,176,150)])) for xx in(x+.6,x+1.4) if rnd.random()<.6]
                else:
                    box(x+.12,x+bw-.12,.02,.08,z+.06,z+1.02,p)
                    if m==1:
                        fr=rnd.choice(GLZ);quad((x+.12,.06,z+1.02),(x+bw-.12,.06,z+1.02),(x+bw-.12,.06,z+fh-.12),(x+.12,.06,z+fh-.12),(60,70,80),GL)
                        for i in range(5):xx=x+.12+(bw-.24)*i/4;box(xx-.03,xx+.03,.0,.07,z+1.02,z+fh-.12,fr)
                        box(x+.12,x+bw-.12,0,.07,z+1.02,z+1.08,fr);box(x+.12,x+bw-.12,0,.07,z+fh-.18,z+fh-.12,fr)
            else:
                w=1.6;a=c-w/2;cell(x,x+bw,z,z+fh,a,a+w,z+.85,flat(z+2.3),.18);window(a,a+w,z+.85,flat(z+2.3),.14,rnd.choice(GLZ[:3]),rnd.choice([1,2]),0)
                if rnd.random()<.65:ac(a+rnd.choice([-.5,w+.5]),z+rnd.uniform(.2,1.4),rnd)
            box(x-.018,x+.018,-.004,.03,z,z+fh,(96,92,86))
        box(0,4*bw,-.004,.03,r*fh-.018,r*fh+.018,(96,92,86))
    tube([(bw*3.05,-.1,0),(bw*3.05,-.1,4*fh)],.03,(216,178,50));box(0,4*bw,-.06,0,4*fh-.45,4*fh,W1,WALL)
def s_mikro(rnd,bw,fh):  # 12-16 mərtəbə, şəbəkəli günəşlik
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if b in(0,3):
                w=1.5;a=c-w/2;cell(x,x+bw,z,z+fh,a,a+w,z+.85,flat(z+2.3),.2);window(a,a+w,z+.85,flat(z+2.3),.16,rnd.choice(GLZ[:3]),1,0);box(a-.12,a+w+.12,-.32,0,z+2.34,z+2.44,W1,WALL)
                if rnd.random()<.5:ac(c,z+.15,rnd)
            else:
                cell(x,x+bw,z,z+fh,x+.08,x+bw-.08,z+.04,flat(z+fh-.06),1.1,W0);solid(x,x+bw,z,z+fh,W2,WALL,1.08);window(x+.4,x+bw-.4,z+.1,flat(z+2.3),1.04,rnd.choice(GLZ[:3]),2,0)
                if (b+r)%2:
                    n=6
                    for i in range(n):
                        for j in range(4):
                            xx=x+.08+(bw-.16)*(i+.5)/n;zz=z+.04+1.05*(j+.5)/4;s=.105;box(xx-s-.05,xx-s,-.02,.1,zz-.13,zz+.13,W1,WALL);box(xx+s,xx+s+.05,-.02,.1,zz-.13,zz+.13,W1,WALL);box(xx-.16,xx+.16,-.02,.1,zz+.1,zz+.14,W1,WALL)
                    box(x+.08,x+bw-.08,-.03,.12,z+1.08,z+1.16,W1,WALL)
                else:balcony(x+.08,x+bw-.08,z+.14,fh-.1,.06,rnd,1)
        box(0,4*bw,-.1,0,(r+1)*fh-.12,(r+1)*fh+.02,W1,WALL)
    for x in(0,bw,3*bw):box(x-.14,x+.14,-.22,0,0,4*fh,W1,WALL)
def s_yeniA(rnd,bw,fh):  # travertin üzlük, eyvan, tünd çərçivə
    F_=(66,50,42)
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if r==0:shopfront(x,x+bw,z,fh,rnd,(36,36,38));continue
            if b in(1,2):
                cell(x,x+bw,z,z+fh,x+.2,x+bw-.2,z+.02,flat(z+fh-.25),.12);window(x+.2,x+bw-.2,z+.02,flat(z+fh-.25),.1,F_,3,.22,.06);box(x+.04,x+bw-.04,-1.15,0,z-.1,z+.06,W1,WALL)
                if b==1:
                    n=int((bw-.2)/.2)
                    for i in range(n):cyl(x+.14+(bw-.28)*(i+.5)/n,z+.06,z+.92,-1.06,.05,W1,WALL,8)
                    box(x+.04,x+bw-.04,-1.16,-.96,z+.92,z+1.05,W1,WALL)
                else:rail(x+.06,x+bw-.06,-1.1,z+.06,z+1.1,(40,38,38),.12,1)
            else:
                w=1.5;a=c-w/2;t=flat(z+2.55) if r<3 else arch(a,a+w,z+2.0);cell(x,x+bw,z,z+fh,a,a+w,z+.55,t,.22);window(a,a+w,z+.55,t,.18,F_,1,.25,.06);band(a,a+w,z+.55,t,0,.13,.06,W1);box(a-.2,a+w+.2,-.14,0,z+.43,z+.55,W1,WALL)
                if rnd.random()<.3:ac(c,z+3.3-fh+.0 if 0 else z-.14,rnd)
        box(0,4*bw,-.12,0,(r+1)*fh-.14,(r+1)*fh-.02,W1,WALL)
    for x in(0,bw,3*bw):box(x-.2,x+.2,-.2,0,fh,4*fh,W1,WALL)
    cornice(4*bw,4*fh-.6,.6,1,.6)
def s_yeniB(rnd,bw,fh):  # müasir ağ/boz, şüşə məhəccər
    D=(58,60,64)
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh
            if r==0:shopfront(x,x+bw,z,fh,rnd,(30,30,32));continue
            if b in(0,3):cell(x,x+bw,z,z+fh,x+.9,x+bw-.35,z+.35,flat(z+2.75),.16);window(x+.9,x+bw-.35,z+.35,flat(z+2.75),.12,D,1,.0,.05);box(x+.35,x+.8,-.03,0,z+.1,z+fh-.1,(112,84,60))
            else:
                cell(x,x+bw,z,z+fh,x+(.15 if b==1 else 0),x+bw-(.15 if b==2 else 0),z,flat(z+fh-.3),1.5,W0);window(x,x+bw,z+.05,flat(z+fh-.3),1.4,D,2,.0,.05);box(x,x+bw,-.12,1.5,z-.12,z+.04,W1,WALL)
                quad((x+.02,-.08,z+.04),(x+bw-.02,-.08,z+.04),(x+bw-.02,-.08,z+1.05),(x+.02,-.08,z+1.05),(120,142,148),(0,.22,0));box(x,x+bw,-.11,-.05,z+1.05,z+1.1,(200,202,204))
                if rnd.random()<.5:box(x+.5,x+1.1,.9,1.3,z+.05,z+.75,rnd.choice([(120,84,56),(200,196,190)]))
        box(0,4*bw,-.02,0,(r+1)*fh-.05,(r+1)*fh+.01,D)
    box(0,4*bw,-.3,0,4*fh-.3,4*fh,W1,WALL)
def s_glass(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;q=rnd.uniform(-.012,.012);quad((x,q,z+.55),(x+bw,-q,z+.55),(x+bw,-q,z+fh),(x,q,z+fh),(70,92,104),GL);quad((x,0,z),(x+bw,0,z),(x+bw,0,z+.55),(x,0,z+.55),(44,56,64),(0,.22,0))
            box(x-.035,x+.035,-.12,.02,z,z+fh,(120,126,130));box(x,x+bw,-.05,.02,z+.5,z+.56,(120,126,130));box(x,x+bw,-.05,.02,z-.03,z+.03,(120,126,130))
def s_grid(rnd,bw,fh):  # otel: daş şəbəkə + şüşə
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;m=.28
            cell(x,x+bw,z,z+fh,x+m,x+bw-m,z+.45,flat(z+fh-.25),.42);window(x+m,x+bw-m,z+.45,flat(z+fh-.25),.38,(52,54,58),1,0,.05)
            if r==0:box(x+m,x+bw-m,.3,.36,z+.45,z+.9,(60,62,66))
        box(0,4*bw,-.06,0,r*fh+.02,r*fh+.3,W1,WALL)
    for b in range(4):box(b*bw-.12,b*bw+.12,-.1,0,0,4*fh,W1,WALL)
def s_sanaye(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if r==0 and b==1:
                cell(x,x+bw,z,z+fh,x+.4,x+bw-.4,z,flat(z+3.6),.3);k=(96,112,120);n=16
                for i in range(n):box(x+.4,x+bw-.4,.18+(i%2)*.04,.28,z+i*3.6/n,z+(i+1)*3.6/n,k)
            elif r in(0,2):solid(x,x+bw,z,z+fh)
            else:
                cell(x,x+bw,z,z+fh,x+.6,x+bw-.6,z+1.2,flat(z+2.9),.2);window(x+.6,x+bw-.6,z+1.2,flat(z+2.9),.16,(110,112,110),5,.5,.04)
            if r==2 and rnd.random()<.6:box(c-.6,c+.6,-.1,0,z+1,z+1.8,(120,120,116))
        box(0,4*bw,-.04,0,(r+1)*fh-.12,(r+1)*fh,W2,WALL)
    for b in range(4):box(b*bw-.2,b*bw+.2,-.16,0,0,4*fh,W0,WALL)
    tube([(0,-.25,3.95),(4*bw,-.25,3.95)],.09,(160,150,130))
def s_icheri(rnd,bw,fh):  # İçərişəhər: kiçik daş, tağ qapı, taxta şüşəbənd
    wd=(104,64,38)
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;c=x+bw/2
            if r==0:
                if b in(0,2):
                    w=1.25;a=c-w/2;t=oge(a,a+w,z+1.75,.75);cell(x,x+bw,z,z+fh,a,a+w,z,t,.4);X=16
                    for i in range(X):u=a+w*i/X;v=a+w*(i+1)/X;quad((u,.36,z),(v,.36,z),(v,.36,t(v)),(u,.36,t(u)),(86,54,34))
                    for i in range(1,5):box(a+w*i/5-.015,a+w*i/5+.015,.32,.36,z,z+1.8,(60,38,24))
                    band(a,a+w,z,t,0,.2,.08,W1);box(x+.05,x+bw-.05,-.06,0,z+2.85,z+2.95,W1,WALL)
                else:
                    w=.7;a=c-w/2;cell(x,x+bw,z,z+fh,a,a+w,z+1.3,flat(z+2.2),.3);window(a,a+w,z+1.3,flat(z+2.2),.26,wd,1,0);[box(a+w*i/5-.01,a+w*i/5+.01,-.03,-.01,z+1.3,z+2.2,(40,38,36)) for i in range(6)]
            elif b in(1,2) and r in(1,2):
                solid(x,x+bw,z,z+fh)
            else:
                w=.95;a=c-w/2;t=oge(a,a+w,z+2.0,.45) if r<3 else flat(z+2.1);cell(x,x+bw,z,z+fh,a,a+w,z+.7,t,.32);window(a,a+w,z+.7,t,.28,wd,1,.3);box(a-.12,a+w+.12,-.1,0,z+.6,z+.7,W1,WALL)
                if rnd.random()<.3:ac(a+w+.5,z+1.1,rnd)
        if r:box(0,4*bw,-.05,0,r*fh-.06,r*fh+.05,W1,WALL)
    # şüşəbənd
    x0,x1=bw*1.06,bw*2.94
    for r in(1,2):
        z=r*fh;d=1.05;box(x0,x1,-d,0,z-.12,z+.02,(84,52,32));box(x0,x1,-d,-d+.05,z+.02,z+.95,wd);n=8
        for i in range(n):
            u=x0+(x1-x0)*i/n;v=x0+(x1-x0)*(i+1)/n;box(u+.07,v-.07,-d-.03,-d,z+.15,z+.82,(124,78,46));quad((u,-d+.03,z+.95),(v,-d+.03,z+.95),(v,-d+.03,z+2.55),(u,-d+.03,z+2.55),(70,78,84),GL)
            for k in(0,.33,.66):box(u+(v-u)*k-.018,u+(v-u)*k+.018,-d-.01,-d+.05,z+.95,z+2.55,wd)
            box(u-.045,u+.045,-d-.05,-d+.06,z,z+2.7,(84,52,32))
        for q in(.95,1.5,2.05,2.5):box(x0,x1,-d-.01,-d+.05,z+q-.02,z+q+.025,wd)
        box(x0-.1,x1+.1,-d-.2,0,z+2.66,z+2.78,(84,52,32))
        if r==1:
            for i in range(5):x=x0+(x1-x0)*(i+.5)/5;box(x-.06,x+.06,-.9,0,z-.32,z-.12,(70,44,28));box(x-.05,x+.05,-.5,0,z-.6,z-.32,(70,44,28))
    box(0,4*bw,-.16,0,4*fh-.3,4*fh-.12,W1,WALL)
def s_mekteb(rnd,bw,fh):
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh;w=2.0;a=x+bw/2-w/2
            if r==0 and b==2:cell(x,x+bw,z,z+fh,a-.1,a+w+.1,z+.1,flat(z+2.8),.5);window(a-.1,a+w+.1,z+.1,flat(z+2.8),.45,(70,54,44),3,.25,.07);box(x-.2,x+bw+.2,-1.6,0,z+3.05,z+3.25,W1,WALL);[cyl(q,z,z+3.05,-1.4,.14,W1,WALL,12) for q in(x+.1,x+bw-.1)];continue
            cell(x,x+bw,z,z+fh,a,a+w,z+.9,flat(z+2.9),.24);window(a,a+w,z+.9,flat(z+2.9),.2,(236,236,234),2,.3);box(a-.1,a+w+.1,-.12,0,z+.8,z+.9,W1,WALL)
            if rnd.random()<.35:ac(x+.45,z+1.3,rnd)
        box(0,4*bw,-.07,0,(r+1)*fh-.2,(r+1)*fh-.06,W1,WALL)
    for b in range(4):box(b*bw-.17,b*bw+.17,-.12,0,0,4*fh,W1,WALL)
    cornice(4*bw,4*fh-.5,.45,0,.5)
def s_dukan(rnd,bw,fh):  # yol kənarı dükan cərgəsi: vitrin, reklam kəməri, üstü alüminium panel
    for r in range(4):
        z=r*fh
        for b in range(4):
            x=b*bw
            if r==0:shopfront(x,x+bw,z,fh-.55,rnd,rnd.choice([(48,46,46),(150,152,154),(90,60,42)]));solid(x,x+bw,z+fh-.55,z+fh)
            else:
                cell(x,x+bw,z,z+fh,x+.25,x+bw-.25,z+1.0,flat(z+2.9),.2);window(x+.25,x+bw-.25,z+1.0,flat(z+2.9),.16,(70,74,78),2,0,.05)
                if rnd.random()<.4:ac(x+bw/2+rnd.uniform(-.8,.8),z+.25,rnd)
        box(0,4*bw,-.14,0,(r+1)*fh-.22,(r+1)*fh,W2,WALL)
        if r:
            for i in range(9):box(i*bw/2-.012,i*bw/2+.012,-.004,.02,z,z+1.0,(110,110,108));
def s_qaraj(rnd,bw,fh):  # dəmir qapılı qarajlar
    for r in range(4):
        for b in range(4):
            x=b*bw;z=r*fh
            if r:solid(x,x+bw,z,z+fh);continue
            k=rnd.choice([(74,98,84),(110,58,46),(82,96,116),(120,118,110),(96,78,60)]);cell(x,x+bw,z,z+fh,x+.35,x+bw-.35,z+.04,flat(z+2.25),.16)
            for q in(0,1):
                a=x+.35+q*(bw-.7)/2;w=(bw-.7)/2;box(a+.02,a+w-.02,.08,.14,z+.05,z+2.22,k);box(a+.1,a+w-.1,.05,.08,z+.15,z+.2,tuple(int(c*.8) for c in k));box(a+.1,a+w-.1,.05,.08,z+2.05,z+2.1,tuple(int(c*.8) for c in k));box(a+.1,a+w-.1,.05,.08,z+1.1,z+1.15,tuple(int(c*.8) for c in k))
            box(x+bw/2-.06,x+bw/2+.06,.02,.08,z+1.0,z+1.12,(50,50,50));box(x-.17,x+.17,-.05,0,z,z+fh,W1,WALL)
        box(0,4*bw,-.1,0,(r+1)*fh-.14,(r+1)*fh,W2,WALL)
def s_ofis(rnd,bw,fh):  # inzibati/ticarət: panel üzlük, lent pəncərə
    for r in range(4):
        z=r*fh
        for b in range(4):
            x=b*bw
            if r==0:
                cell(x,x+bw,z,z+fh,x+.14,x+bw-.14,z+.1,flat(z+3.0),.35);window(x+.14,x+bw-.14,z+.1,flat(z+3.0),.32,(56,60,64),2,.25,.06)
                if b==1:box(x-.3,x+bw+.3,-1.5,0,z+3.05,z+3.22,(210,212,214))
            else:
                cell(x,x+bw,z,z+fh,x+.02,x+bw-.02,z+.95,flat(z+2.85),.16);window(x+.02,x+bw-.02,z+.95,flat(z+2.85),.13,(70,76,82),2,0,.05)
                box(x-.05,x+.05,-.03,.12,z+.95,z+2.85,(96,102,108))
            for q in(0,.5):box(x+q*bw-.008,x+q*bw+.008,-.003,.02,z,z+(.95 if r else .1),(120,122,124));box(x+q*bw-.008,x+q*bw+.008,-.003,.02,z+2.9,z+fh,(120,122,124))
        box(0,4*bw,-.003,.02,z+3.2,z+3.216,(120,122,124))
    box(0,4*bw,-.12,0,4*fh-.3,4*fh,W1,WALL)
def s_xrusD(rnd,bw,fh):  # 5 mərtəbəli, altı mağaza
    s_xrus(rnd,bw,fh);keep=[i for i in range(len(F)) if max(V[q][2] for q in F[i])>fh+.02 or min(V[q][2] for q in F[i])>fh-.02]
    F[:]=[F[i] for i in keep];C[:]=[C[i] for i in keep];M[:]=[M[i] for i in keep]
    for b in range(4):shopfront(b*bw,(b+1)*bw,0,fh,rnd,rnd.choice([(48,46,46),(150,152,154),(96,64,44)]))
    box(0,4*bw,-.22,0,fh-.08,fh+.06,W2,WALL)
# ad, funksiya, ox eni, mərtəbə hünd., daş növü (blok ölçüsü), ləkə gücü
ST=[('ev',s_house,3.3,3.1,(.40,.20),.9),('tarixi',s_tarixi,3.2,4.3,(.62,.31),.75),('tarixi2',s_tarixi2,3.1,4.2,(.62,.31),.75),('stalin',s_stalin,3.5,4.3,(.9,.45),.6),('xrus',s_xrus,3.0,3.0,(.40,.20),1.1),('panel',s_panel,3.2,2.9,None,1.1),('mikro',s_mikro,3.2,3.0,None,.9),('yeniA',s_yeniA,3.3,3.4,(.80,.40),.45),('yeniB',s_yeniB,3.4,3.3,(1.2,.6),.35),('glass',s_glass,1.5,3.9,None,0),('grid',s_grid,3.0,3.6,(1.2,.6),.3),('sanaye',s_sanaye,4.8,4.2,(.40,.20),1.2),('icheri',s_icheri,3.0,3.1,(.45,.22),1.0),('mekteb',s_mekteb,3.4,3.7,(.8,.4),.7),('dukan',s_dukan,4.2,3.9,(1.2,.6),.6),('qaraj',s_qaraj,3.4,2.8,(.40,.20),1.2),('ofis',s_ofis,3.2,3.6,(1.6,.8),.3),('xrusD',s_xrusD,3.0,3.0,(.40,.20),1.0)]
def render(k):
    global TX;V.clear();F.clear();C.clear();M.clear();TX=[];nm,fn,bw,fh,blk,dirt=ST[k];rnd=random.Random(k*7+3);fn(rnd,bw,fh);W,H=4*bw,4*fh
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','2'))
    me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);cn=[len(f) for f in F]
    for name,D in(('col',np.array(C,np.float32)/255),('msk',np.array(M,np.float32))):
        at=me.attributes.new(name,'FLOAT_COLOR','FACE');d=np.ones((len(F),4),np.float32);d[:,:3]=D;at.data.foreach_set('color',d.ravel())
    mt=bpy.data.materials.new('a');nt=mt.node_tree
    if nt is None:mt.use_nodes=True;nt=mt.node_tree
    nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');df=nt.nodes.new('ShaderNodeBsdfDiffuse');nt.links.new(df.outputs[0],o.inputs[0]);vl=sc.view_layers[0]
    for name in('col','msk'):
        a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=name;ao=nt.nodes.new('ShaderNodeOutputAOV');ao.aov_name=name;nt.links.new(a.outputs['Color'],ao.inputs['Color']);q=vl.aovs.add();q.name=name;q.type='COLOR'
    me.materials.append(mt)
    for dx in(-W,0,W):ob=bpy.data.objects.new('o',me);ob.location.x=dx;sc.collection.objects.link(ob)
    fnt=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None
    for t,x,z,h,mw,y,col in TX:
        cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=h*1.25;cu.extrude=.02
        if fnt:cu.font=fnt
        m2=mt.copy();n2=m2.node_tree
        for nd in list(n2.nodes):
            if nd.bl_idname=='ShaderNodeAttribute':
                rgb=n2.nodes.new('ShaderNodeRGB');v=[c/255 for c in col] if nd.attribute_name=='col' else [0,.5,0];rgb.outputs[0].default_value=(*v,1);L=[l.to_socket for l in nd.outputs['Color'].links]
                for s in L:n2.links.new(rgb.outputs[0],s)
        cu.materials.append(m2);ob=bpy.data.objects.new('t',cu);sc.collection.objects.link(ob);bpy.context.view_layer.update();w=ob.dimensions.x;s=min(1,mw/max(w,.01));ob.scale=(s,s,1);ob.location=(x,y,z);ob.rotation_euler=(math.pi/2,0,0)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=max(W,H);co=bpy.data.objects.new('c',cam);co.location=(W/2,-20,H/2);co.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(co);sc.camera=co;cam.clip_end=60
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.light_settings.distance=1.6
    # kvadrat tekstur: piksel nisbəti ilə sıx
    r=sc.render;r.resolution_x=r.resolution_y=RES;r.pixel_aspect_x=max(1,W/H);r.pixel_aspect_y=max(1,H/W);cam.ortho_scale=max(W,H)
    sc.cycles.samples=SPP;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0;vl.use_pass_normal=True;vl.use_pass_z=True;vl.use_pass_ambient_occlusion=True
    r.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(r.image_settings,'media_type') else None;r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='32';r.filepath=OUT+nm+'.exr';bpy.ops.render.render(write_still=True);print('OK',nm,W,H,len(F),flush=True)
if __name__=='__main__':
    for k in(range(len(ST)) if len(sys.argv)<2 else map(int,sys.argv[1].split(','))):render(k)
