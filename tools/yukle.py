# şəkil -> bina fasadı (düzləndirilmiş, metrlə) + ətraf kəsimi. Tam şəkil saxlanmır.
import sys,io,json,time,urllib.request;sys.path.insert(0,'/home/user/baku/tools')
from proj import *;import mlyurl as M,os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
z={k:v for k,v in np.load('raw/mly/gor.npz').items()};s=np.load(os.environ.get('SEC','raw/mly/sec.npz'));_s='/tmp/odlar/';_b=np.load(_s+'match.npz')['best'];_g=np.nan_to_num(np.load(_s+'mb.npz')['H']);HG=np.where(_b>=0,_g[_b],8);HG=np.where(HG>2.5,HG,8);LIM=float(os.environ.get('LIM','60'));t0=time.time()
def wall(C,r,W,Hh,l=0,h=1e9):   # ən yaxşı görünən divar: (a,b) uclar
    n=len(r);best=None;E=[]
    ar=sum(r[i][0]*r[(i+1)%n][1]-r[(i+1)%n][0]*r[i][1] for i in range(n));sg=1 if ar>0 else -1
    for i in range(n):
        a,b=r[i],r[(i+1)%n];L=np.hypot(*(b-a))
        if L<1.5:continue
        d=(b-a)/L;nr=np.array([d[1],-d[0]])*sg;mid=(a+b)/2;v=C.p-mid;co=(v@nr)/np.hypot(*v)
        if co<.08:continue
        x,y,q=C.px([a[0],b[0]],[a[1],b[1]],[C.g]*2)
        if (q<=1).all():continue
        t=np.linspace(0,1,13);p=a+(b-a)*t[:,None];x,y,q=C.px(p[:,0],p[:,1],np.full(13,C.g+2));ok=(q>1.5)&(x>max(0,l))&(x<min(W,h))
        if ok.sum()<1:continue
        E.append(((np.ptp(x[ok])+2)*min(1,co*2.5),i,d,nr,a,b,co))
    if not E:return None
    e=max(E,key=lambda e:e[0]);d,nr,a0=e[2],e[3],e[4];lo,hi=1e9,-1e9
    for q in E:
        if q[3]@nr>.96 and abs((q[4]-a0)@nr)<1.6:
            for p in(q[4],q[5]):u=(p-a0)@d;lo,hi=min(lo,u),max(hi,u)
    # kadrda və kameranın qarşısında olan hissə
    u=np.linspace(lo,hi,121);p=a0+d*u[:,None];x,y,q=C.px(p[:,0],p[:,1],np.full(121,C.g+2));ok=(q>2)&(x>-.02*W)&(x<1.02*W)
    if ok.sum()<4:return None
    return a0+d*u[ok].min(),a0+d*u[ok].max(),nr,e[6]
def homog(src,dst):
    A=[];B=[]
    for(x,y),(u,v) in zip(dst,src):A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float))
NR=33;SC=(16,32,64)
def cut(im,C,j,o):
    b=int(s['b'][j]);r=D.R[b][0];W,Hi=im.size;l,h=s['c0'][j]/NR*W-W/NR*.8,(s['c1'][j]+1)/NR*W+W/NR*.8;q=wall(C,r,W,Hi,l,h)
    if q is None:return
    a,e,nr,co=q;L=np.hypot(*(e-a));d=(e-a)/L;u=np.linspace(0,L,161);p=a+d*u[:,None];x,y,qq=C.px(p[:,0],p[:,1],np.full(161,C.g+2))
    ok=(qq>2)&(x>l)&(x<h)
    if ok.sum()<3:return
    xm=np.median(x[ok]);k=np.argmin(np.where(ok,abs(x-(x[ok].min()+x[ok].max())/2),1e9));cu=u[k];pc=p[k];gb=float(D.h(*pc));V=float(np.ptp(u[ok]));out=Image.new('RGB',(256*3,256))
    for m,S in enumerate(SC):
        A,E=pc-d*S/2,pc+d*S/2;top=S-1.;X,Y,Q=C.px([A[0],E[0],E[0],A[0]],[A[1],E[1],E[1],A[1]],[gb+top,gb+top,gb-1,gb-1])
        if (Q<.8).any():   # kameranın arxasına düşür: daralt
            w=S/2
            while (Q<.8).any() and w>1:w*=.8;A,E=pc-d*w,pc+d*w;X,Y,Q=C.px([A[0],E[0],E[0],A[0]],[A[1],E[1],E[1],A[1]],[gb+top,gb+top,gb-1,gb-1])
            if w<=1:continue
        else:w=S/2
        pts=list(zip(X,Y));
        if X[0]>X[1]:pts=[pts[1],pts[0],pts[3],pts[2]]
        ww=max(8,int(round(256*w*2/S)));rc=im.transform((ww,256),Image.PERSPECTIVE,homog(pts,[(0,0),(ww,0),(ww,256),(0,256)]),Image.BICUBIC);out.paste(rc,(m*256+(256-ww)//2,0))
    out.save(f'raw/mly/v/{b}_{o}.jpg',quality=88)
    # baxış üçün ətraf kəsimi
    lo,hi=u[ok].min(),u[ok].max();pp=np.array([a+d*lo,a+d*hi]);X,Y,Q=C.px(np.r_[pp[:,0],pp[:,0]],np.r_[pp[:,1],pp[:,1]],[gb-1]*2+[gb+max(1.5*HG[b]+5,18)]*2);x0,x1=max(0,X.min()),min(W,X.max());y0,y1=max(0,Y.min()),min(Hi,Y.max());mx=(x1-x0)*.15+20;bx=[int(v) for v in(max(0,x0-mx),max(0,y0-10),min(W,x1+mx),min(Hi,y1+16))]
    if bx[2]-bx[0]<20 or bx[3]-bx[1]<20:return
    k=im.crop(bx);n=k.size;k.thumbnail((448,448));k.save(f'raw/mly/v/{b}_{o}k.jpg',quality=86)
    v=pc-C.p;ds=float(np.hypot(*v));return dict(b=b,o=o,i=int(s['im'][j]),L=round(float(L),1),V=round(V,1),d=round(ds,1),co=round(float(abs(v@nr)/ds),2),pm=round(C.f*max(C.w,C.h)*C.k/ds,1),y=int(z['yr'][s['im'][j]]),x0=round((x0-bx[0])/n[0],3),x1=round((x1-bx[0])/n[0],3),up=round(float((max(C.w,C.h)*0+C.h/2/max(C.w,C.h)/C.f)*ds),1))
st=np.r_[True,np.diff(s['b'])!=0];od=np.zeros(len(st),int)
for j in range(1,len(st)):od[j]=0 if st[j] else od[j-1]+1
LOG=os.environ.get('LOGF','raw/mly/kes.jsonl');done=set()
if os.path.exists(LOG):done={json.loads(l)['i'] for l in open(LOG)}
G={}
for j in range(len(st)):G.setdefault(int(s['im'][j]),[]).append(j)
pr=sorted((i for i in G if i not in done),key=lambda i:(min(od[j] for j in G[i]),i));f=open(LOG,'a');BAD=[0]
def work(i,u):
    if time.time()-t0>LIM:return
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=30).read())).convert('RGB')
    except Exception as e:BAD[0]+=1;return
    C=Cam(z,i,im.width);R=[]
    for j in G[i]:
        try:q=cut(im,C,j,int(od[j]))
        except Exception as e:q=None
        R.append(q or dict(b=int(s['b'][j]),o=int(od[j]),i=i,x=1))
    f.write(''.join(json.dumps(q)+'\n' for q in R))
def url(k):
    if time.time()-t0>LIM:return {}
    r=M.one([str(z['ids'][i]) for i in k],'id,thumb_2048_url');return {i:r[str(z['ids'][i])]['thumb_2048_url'] for i in k if str(z['ids'][i]) in r and 'thumb_2048_url' in r[str(z['ids'][i])]}
n=0
with ThreadPoolExecutor(int(os.environ.get('TH','14'))) as ex:
    B=[pr[k:k+100] for k in range(0,len(pr),100)]
    for k in range(0,len(B),4):
        if time.time()-t0>LIM:break
        U={}
        for r in ex.map(url,B[k:k+4]):U.update(r)
        list(ex.map(lambda x:work(*x),U.items()));n+=len(U);f.flush()
print('sekil',len(done)+n,'/',len(G),'xeta',BAD[0],'%.0fs'%(time.time()-t0))
