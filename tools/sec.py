# hər bina üçün ən yaxşı 3 şəkil + şəkildəki çərçivə (yer, dam kənarı) -> raw/mly/sec.npz
import sys,os,time;sys.path.insert(0,'ejderha/blender/abide');os.chdir('/home/user/baku')
import numpy as np,data as D
import json;t=time.time();z=np.load('raw/mly/gor.npz');J,hit,ds=z['J'],z['hit'],z['ds'];B=np.load('ejderha/build/bina.npz');P,f,w,h,yr,R=[z[k] for k in('P','f','w','h','yr','R')];m=np.maximum(w,h);NR=hit.shape[1];_q={o['id']:o['sequence'] for o in json.load(open('raw/mly/images.json'))};SQ=np.unique([_q[i] for i in z['ids']],return_inverse=True)[1]
_s='/tmp/odlar/';_b=np.load(_s+'match.npz')['best'];_g=np.nan_to_num(np.load(_s+'mb.npz')['H']);HB=np.where(_b>=0,_g[_b],8);HB=np.where(HB>2.5,HB,8)  # yalnız ölçülmüş hündürlük (təxmin sızmasın)
# (şəkil, bina) cütləri
r,c=np.nonzero(hit);b=hit[r,c]-1;k=b.astype(np.int64)*len(J)+r;u,inv,n=np.unique(k,return_inverse=True,return_counts=True)
pb=u//len(J);pi=u%len(J);dm=np.bincount(inv,ds[r,c])/n;c0=np.full(len(u),99);np.minimum.at(c0,inv,c);c1=np.zeros(len(u),int);np.maximum.at(c1,inv,c)
im=J[pi];vh=(h/m)[im];up=vh/2/f[im];Hh=np.maximum(HB[pb],4)  # yuxarı görmə (tan)
top=(Hh-1.8)/dm;frac=np.clip(up/np.maximum(top,.02),0,1)      # dam kadrda neçə faiz
wpx=n/NR*w[im];hpx=np.minimum(top,up)*f[im]*m[im]
sc=np.minimum(frac*1.0,1)**2*np.log2(1+np.minimum(wpx,900)/60)*np.log2(1+np.minimum(hpx,600)/40)*(1+.12*np.clip(yr[im]-2015,0,4))*np.where((n>=3)&(dm>5),1,.05)/(1+(dm/(28+2.4*Hh))**3);sq=SQ[im]
o=np.lexsort((-sc,pb));pb,pi,im,dm,sc,c0,c1,n,frac,sq=[a[o] for a in(pb,pi,im,dm,sc,c0,c1,n,frac,sq)]
st=np.r_[0,np.nonzero(np.diff(pb))[0]+1];S=[]
for s,e in zip(st,np.r_[st[1:],len(pb)]):
    g=[s]
    for j in range(s+1,min(e,s+160)):
        if len(g)>=4:break
        if sc[j]>.4*sc[s] and all(np.hypot(*(P[im[j]]-P[im[x]]))>(9 if sq[j]==sq[x] else 3) for x in g) and sum(sq[j]==sq[x] for x in g)<2:g.append(j)
    S+=g
S=np.array(S);np.savez('raw/mly/sec.npz',b=pb[S],im=im[S],d=dm[S],sc=sc[S],c0=c0[S],c1=c1[S],n=n[S],frac=frac[S])
q=sc[st];print('bina',len(st),'cut',len(S),'ferqli sekil',len(np.unique(im[S])),'%.0fs'%(time.time()-t));print('en yaxsi bal',np.percentile(q,[10,25,50,75,90]).round(1),'dam kadrda',(frac[st]>.95).sum());kn=B['kn'][pb[st]];print('mertebesi melum gorunen',kn.sum());print(np.unique(yr[im[st]],return_counts=True))
