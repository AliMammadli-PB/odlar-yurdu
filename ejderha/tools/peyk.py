# Sentinel-2 (Copernicus) -> peyk.webp (daxili 8 km), peyk2.webp (xarici 36 km), ndvi.webp. dəyər = sqrt(əks olunma*2.2)
import numpy as np;from PIL import Image,ImageFilter
S='/tmp/odlar/s2/';O='/home/user/baku/ejderha/build/'
a=np.load(S+'in.npy');m=np.median(a,0)/10000.;nd=(m[3]-m[0])/(m[3]+m[0]+1e-4)
def enc(v,n,p,q):
    v=np.sqrt(np.clip(v*2.2,0,1));I=[Image.fromarray((c*65535).astype(np.uint16).astype(np.int32),'I').convert('F').resize((n,n),Image.BICUBIC) for c in v];A=np.stack([np.asarray(i)/65535 for i in I],-1)
    if n>1500:
        B=np.stack([np.asarray(Image.fromarray((A[...,k]*255).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)))/255. for k in range(3)],-1);A=A+(A-B)*.55
    Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8)).save(p,quality=q,method=6)
enc(m[:3],2048,O+'peyk.webp',82)
o=np.load(S+'out.npy')/10000.;bad=o[0]<=0;land=(o[0]>.09)&~bad;print('quru',land.mean(),'boş',bad.mean());mean=o[:,land].mean(1)
for k in range(3):o[k][bad]=mean[k]
enc(o,1024,O+'peyk2.webp',80);Image.fromarray((np.clip(nd,0,1)*255).astype(np.uint8)).save(O+'ndvi.webp',quality=70)
print(mean)
