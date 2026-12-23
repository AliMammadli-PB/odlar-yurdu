# iri/hündür binalar: alçaq evlərin üstündən görünmə də sayılır -> ən yaxşı 5 namizəd görünüş (sec2.npz)
import sys,os,time,json;sys.path.insert(0,'ejderha/blender/abide');os.chdir('/home/user/baku')
import numpy as np,data as D,shapely
from PIL import Image,ImageDraw
t=time.time();z=np.load('raw/mly/gor.npz');J=z['J'];P,hd,f,w,h,yr=[z[k] for k in('P','hd','f','w','h','yr')];m=np.maximum(w,h);B=np.load('ejderha/build/bina.npz');HB=B['h'];NB=len(HB)
A=np.array([shapely.Polygon(r[0]).buffer(0).area if len(r[0])>2 else 0 for r in D.R]);_s='/tmp/odlar/';_b=np.load(_s+'match.npz')['best'];_g=np.nan_to_num(np.load(_s+'mb.npz')['H']);HG=np.where(_b>=0,_g[_b],0)
T=((A>=110)|(B['f']>=3)|(HG>=8.5))&(B['ly']!=31)|((A>=60)&(B['f']>=3));print('hedef bina',T.sum());HT=np.maximum(np.maximum(HB*1.1,HG),np.where(A>200,17,13))
im=Image.new('I',(8192,8192),0);dr=ImageDraw.Draw(im)
for i,r in enumerate(D.R):
    if len(r[0])>2:dr.polygon([(x+4096,q+4096) for x,q in r[0]],fill=i+1)
G=np.asarray(im).astype(np.int32);HH=np.r_[0,HB].astype(np.float32);TT=np.r_[False,T]
NR=33;tx=(np.arange(NR)+.5)/NR-.5;a=np.radians(hd[J])[:,None]+np.arctan2(tx[None]*(w/m)[J][:,None],f[J][:,None]);dx,dz=np.sin(a).ravel(),-np.cos(a).ravel();px=np.repeat(P[J,0],NR)+4096;pz=np.repeat(P[J,1],NR)+4096;mx=np.full(len(dx),-1.,np.float32);last=np.zeros(len(dx),np.int32);rec=[];act=np.arange(len(dx))
for r in np.arange(3,190,1.3):
    x=(px[act]+dx[act]*r).astype(int);y=(pz[act]+dz[act]*r).astype(int);v=(x>=0)&(y>=0)&(x<8192)&(y<8192);act=act[v];b=G[y[v],x[v]];n=(b>0)&(b!=last[act]);i=act[n];b=b[n];el=(HH[b]-1.7)/r;k=el>mx[i]*1.35+.03;q=k&TT[b];rec.append((i[q],b[q]-1,np.full(q.sum(),r,np.float32),np.clip(1-np.maximum(mx[i[q]],0)/np.maximum(el[q],.01),0,1)));last[i]=b;mx[i]=np.maximum(mx[i],el)
ray,b,ds,vis=[np.concatenate(c) for c in zip(*rec)];r=ray//NR;c=ray%NR;key=b.astype(np.int64)*len(J)+r;u,inv,n=np.unique(key,return_inverse=True,return_counts=True);pb=u//len(J);pi=u%len(J);dm=np.bincount(inv,ds)/n;vs=np.bincount(inv,vis)/n;c0=np.full(len(u),99);np.minimum.at(c0,inv,c);c1=np.zeros(len(u),int);np.maximum.at(c1,inv,c)
I=J[pi];up=(h/m)[I]/2/f[I]+np.tan(np.radians(z['pit'][I]));top=(HT[pb]-1.7)/dm;frac=np.clip(up*.95/np.maximum(top,.02),0,1);pxh=top*f[I]*1920;wp=n/NR*1920
sc=frac**4*np.clip(pxh/260,0,1)**.8*np.clip(wp/260,0,1)**.7*vs**1.5*(1+.05*np.clip(yr[I]-2015,0,6))*np.where((dm>6)&(n>=2),1,.05)/(1+(dm/(4*HT[pb]+35))**4)
_q={o['id']:o['sequence'] for o in json.load(open('raw/mly/images.json'))};SQ=np.unique([_q[i] for i in z['ids']],return_inverse=True)[1][I]
o=np.lexsort((-sc,pb));pb,I,dm,sc,c0,c1,n,frac,vs,sq=[q[o] for q in(pb,I,dm,sc,c0,c1,n,frac,vs,SQ)];st=np.r_[0,np.nonzero(np.diff(pb))[0]+1];S=[]
for s,e in zip(st,np.r_[st[1:],len(pb)]):
    if sc[s]<.06:continue
    g=[s]
    for j in range(s+1,min(e,s+200)):
        if len(g)>=6:break
        if sc[j]>.3*sc[s] and sc[j]>.06 and all(np.hypot(*(P[I[j]]-P[I[x]]))>(10 if sq[j]==sq[x] else 4) for x in g) and sum(sq[j]==sq[x] for x in g)<4:g.append(j)
    S+=g
S=np.array(S);np.savez('raw/mly/sec2.npz',b=pb[S],im=I[S],d=dm[S],sc=sc[S],c0=c0[S],c1=c1[S],n=n[S],frac=frac[S],vs=vs[S])
q=np.unique(pb[S]);print('gorunen hedef',len(q),'namized',len(S),'sekil',len(np.unique(I[S])),'%.0fs'%(time.time()-t));print('F',np.unique(np.minimum(B['f'][q],20),return_counts=True),'melum',B['kn'][q].sum())
np.savez('raw/mly/hedef.npz',T=T,A=A,HG=HG)
