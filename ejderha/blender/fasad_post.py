# EXR buferləri -> alb/nrm/msk webp (RGB). alb: divarda yalnız nisbi ton (rəngi oyunda verilir)
import OpenEXR,numpy as np,sys,os
from PIL import Image
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib.util
src=open('/home/user/baku/ejderha/blender/fasad.py').read();ST=eval(src[src.index('ST=[')+3:src.index('def render')].replace('s_','"s_').replace(',3.3,3.1',',3.3,3.1') if 0 else 'None')
import re
ST=[(m[0],float(m[1]),float(m[2]),eval(m[3]),float(m[4])) for m in re.findall(r"\('(\w+)',s_\w+,([\d.]+),([\d.]+),(\([\d.,]+\)|None),([\d.]+)\)",src)]
D='/home/user/baku/ejderha/blender/fasad/';O='/home/user/baku/ejderha/build/fasad/';os.makedirs(O,exist_ok=True)
rs=np.random.RandomState(5)
def noise(n,f,ax=1,ay=1):
    # təkrarlanan (x üzrə) fraktal səs
    r=np.zeros((n,n),np.float32);a=1;s=0
    for o in range(5):
        gx,gy=max(1,int(f*ax*2**o)),max(1,int(f*ay*2**o))
        if gx>n or gy>n:break
        g=rs.rand(gy,gx).astype(np.float32);x=np.arange(n)/n*gx;y=np.arange(n)/n*gy;i=x.astype(int);j=y.astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=(v*v*(3-2*v))[:,None]
        A=g[j%gy][:,i%gx];B=g[j%gy][:,(i+1)%gx];C=g[(j+1)%gy][:,i%gx];E=g[(j+1)%gy][:,(i+1)%gx];r+=a*((A*(1-u)+B*u)*(1-v)+(C*(1-u)+E*u)*v);s+=a;a*=.55
    return r/s
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def go(k,prev):
    nm,bw,fh,blk,dirt=ST[k]
    with OpenEXR.File(D+nm+'.exr') as f:
        ch={}
        for p in f.parts:
            for c,v in p.channels.items():ch[c]=v.pixels
    K=list(ch);g=lambda s:next(ch[c] for c in K if s in c)
    col=g('.col')[...,:3] if g('.col').ndim==3 else None
    msk=g('.msk')[...,:3];N=np.stack([ch[[c for c in K if c.endswith('Normal.'+q)][0]] for q in 'XYZ'],-1);AO=g('AO') if any('AO' in c for c in K) else g('Ambient');Z=g('Depth');AO=AO[...,0] if AO.ndim==3 else AO;Z=Z[...,0] if Z.ndim==3 else Z
    n=col.shape[0];W,H=4*bw,4*fh;wall=np.clip(msk[...,0],0,1);gl=msk[...,1];ppm=n/H;y=(1-(np.arange(n)+.5)/n)*H;x=(np.arange(n)+.5)/n*W;X,Y=np.meshgrid(x,y)
    a=col.astype(np.float32).copy();nx=N[...,0].copy();nz=N[...,2].copy();n1=noise(n,3);n2=noise(n,14);n3=noise(n,60)
    t=np.ones((n,n),np.float32)*(.80+.24*n1+.12*(n2-.5)+.10*(n3-.5));
    if blk:
        nb=max(1,round(W/blk[0]));bx=W/nb;nr=max(1,round(H/blk[1]));by=H/nr;row=np.floor(Y/by);u=X/bx+(row%2)*.5;c=np.floor(u)%nb;R=rs.rand(nr+2,nb+2);var=R[row.astype(int),c.astype(int)];fx=np.abs(u-np.floor(u)-.5)*bx;fy=np.abs(Y/by-row-.5)*by;jt=np.maximum(ss(bx/2-.016,bx/2-.004,fx),ss(by/2-.016,by/2-.004,fy));k_=.9 if nm in('xrus','icheri','ev','sanaye') else .45
        flatw=ss(.93,.99,-N[...,1])*(np.abs(msk[...,0]-1)<.05);t*=1+(var-.5)*.22*k_*flatw;t*=1-.30*jt*k_*flatw
    # sil altı axıntı: AO və üfüqi çıxıntılardan aşağı ləkə
    up=ss(.25,.8,N[...,2])*1.;st=np.zeros((n,n),np.float32);acc=np.zeros(n,np.float32);nv=noise(n,70,1,.05);dec=np.exp(-1/(ppm*1.1))
    ed=np.zeros_like(Z);ed[1:]=np.clip((Z[1:]-Z[:-1])/.12,0,1)  # aşağı düşəndə geri çəkilən kənar = sil altı
    for j in range(n):acc=np.maximum(acc*dec,ed[j]*(.35+.9*nv[j]));st[j]=acc
    base=np.exp(-Y/.55)*(.5+n2);t*=1-dirt*(.34*st*ss(.35,.75,nv)+.30*base+.16*ss(.55,.8,noise(n,6,1,.3)))
    t=np.clip(t,.15,1.25)
    w3=wall[...,None];cw=(a*.0+a)*t[...,None];oth=a*(1-.28*dirt*(.5*st+.25*base+.3*(1-n2)))[...,None]
    alb=np.where(w3>.02,oth*(1-w3)+cw*w3/.86,oth);dirtc=np.array([1,.965,.90]);alb*=1-(1-dirtc)*np.clip(1-t,0,1)[...,None]*w3*2
    ao=np.clip(AO,0,1)**1.15
    dep=np.clip((Z-18.5)/3,0,1)  # 0 = 1.5 m qabaq, .5 = divar, 1 = 1.5 m içəri
    if blk:nz=nz;  # derz normalı üçün sadə qabarıqlıq
    hgt=(n3-.5)*.010+(n2-.5)*.012
    if blk:hgt=hgt-jt*.012*k_*flatw
    gy,gx=np.gradient(hgt*ppm);nx=nx-gx*wall*1.4*(gl<.1);nz=nz+gy*wall*1.4*(gl<.1)
    sv=lambda A,s,q,h=0:(lambda I:(I.resize((n//2,n//2),Image.BOX) if h and n>1100 else I).save(O+f'{nm}_{s}.webp',quality=q,method=4))(Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8)))
    sv(alb,'a',80);sv(np.stack([nx*.5+.5,nz*.5+.5,ao],-1),'n',88,1);sv(np.stack([gl,wall,dep],-1),'m',86,1)
    # önizləmə
    tint=np.array([[.86,.78,.62],[.88,.80,.64],[.83,.75,.60],[.87,.78,.58],[.72,.68,.60],[.70,.69,.66],[.76,.73,.67],[.88,.80,.66],[.86,.86,.84],[1,1,1],[.84,.80,.72],[.66,.60,.50],[.80,.66,.46],[.84,.74,.58],[.86,.84,.80],[.76,.70,.62],[.88,.89,.90],[.80,.76,.68]][k]);v=alb*(1-w3)+alb*tint*w3;L=np.array([-.5,.62,.6]);nn=np.stack([nx,-N[...,1],nz],-1);dl=np.clip(nn@np.array([-.45,.72,.53]),0,1)
    im=(v**2.2)*(dl[...,None]*1.5+.55)*ao[...,None]*(1-.6*gl[...,None]);prev.append(Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)).resize((int(360*W/H) if W<H*1.6 else 500,360)))
P=[]
if __name__=='__main__':ks=range(len(ST)) if len(sys.argv)<2 else map(int,sys.argv[1].split(','))
for k in(ks if __name__=='__main__' else []):go(k,P)
w=1500;x=y=0;S=Image.new('RGB',(w,360*((sum(p.width for p in P)//1400)+1)));
for p in P:
    if x+p.width>w:x=0;y+=360
    S.paste(p,(x,y));x+=p.width+4
S.crop((0,0,w,min(S.height,y+360))).save('/tmp/odlar/shot/fas.png')
