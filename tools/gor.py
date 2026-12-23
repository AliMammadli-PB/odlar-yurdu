# hansı bina hansı Mapillary şəklində görünür: şəkildən şüalar, ilk dəydiyi bina
import sys,os,json,time;sys.path.insert(0,'ejderha/blender/abide');sys.path.insert(0,'tools');os.chdir('/home/user/baku')
import numpy as np,common as K,data as D
from PIL import Image,ImageDraw
t=time.time();S=2;W=8192*S//2*1   # 1 m xana
im=Image.new('I',(8192,8192),0);dr=ImageDraw.Draw(im)
for i,r in enumerate(D.R):
    if len(r[0])>2:dr.polygon([(x+4096,z+4096) for x,z in r[0]],fill=i+1)
G=np.asarray(im).astype(np.int32)
I=[o for o in json.load(open('raw/mly/images.json')) if o.get('camera_type')=='perspective' and o.get('computed_rotation') and o.get('camera_parameters') and o['width']]
g=np.array([(o.get('computed_geometry') or o['geometry'])['coordinates'] for o in I]);P=K.xz(g)-np.array([1396,196])
f=np.array([o['camera_parameters'][0] for o in I]);w=np.array([o['width'] for o in I],float);h=np.array([o['height'] for o in I],float);m=np.maximum(w,h)
# OpenSfM: R = dunya->kamera (ENU); kamera z oxu irəli, y aşağı
rv=np.array([o['computed_rotation'] for o in I]);th=np.linalg.norm(rv,axis=1);k=rv/np.maximum(th,1e-9)[:,None];c,s=np.cos(th),np.sin(th);O=np.zeros(len(I))
Kx=np.stack([np.stack([O,-k[:,2],k[:,1]],1),np.stack([k[:,2],O,-k[:,0]],1),np.stack([-k[:,1],k[:,0],O],1)],1);R=np.eye(3)[None]+s[:,None,None]*Kx+(1-c)[:,None,None]*(Kx@Kx)
ters=R[:,1,2]>0;print('ters telefon',ters.sum());R[ters]*=np.array([-1,-1,1])[None,:,None];fw=R[:,2,:];hd=np.degrees(np.arctan2(fw[:,0],fw[:,1]))%360;pit=np.degrees(np.arcsin(np.clip(fw[:,2],-1,1)));roll=np.degrees(np.arcsin(np.clip(R[:,0,2],-1,1)))
ca=np.array([o.get('computed_compass_angle',np.nan) for o in I]);d=(hd-ca+180)%360-180;print('basliq ferqi (median abs)',np.nanmedian(abs(d)),'pitch',np.percentile(pit,[5,50,95]).round(1),'roll',np.percentile(roll,[5,50,95]).round(1),'f',np.percentile(f,[5,50,95]).round(2))
ok=(abs(P)<4090).all(1)&(f>.3)&(f<2)&(abs(roll)<12)&(abs(pit)<25);print('yararli',ok.sum(),len(ok))
# seyrəltmə: 4 m xana x 30° istiqamət, ən yaxşı (yeni, iri)
yr=np.array([time.gmtime(o['captured_at']/1000).tm_year for o in I]);q=(yr-2013)*.35+np.log2(m/1000)
key=(np.floor((P[:,0]+4096)/4)*4096+np.floor((P[:,1]+4096)/4)).astype(np.int64)*12+(hd//30).astype(np.int64);od=np.lexsort((-q,key));od=od[ok[od]];_,u=np.unique(key[od],return_index=True);J=od[u];print('seyreldi',len(J),'%.0fs'%(time.time()-t))
NR=33;tx=(np.arange(NR)+.5)/NR-.5;ang=np.arctan2(tx[None]*(w/m)[J][:,None],f[J][:,None]);a=np.radians(hd[J])[:,None]+ang;dx,dz=np.sin(a),-np.cos(a)
hit=np.zeros((len(J),NR),np.int32);ds=np.zeros((len(J),NR),np.float32)
for r in np.arange(2,130,1.):
    x=(P[J,0][:,None]+dx*r+4096).astype(int);z=(P[J,1][:,None]+dz*r+4096).astype(int);v=(x>=0)&(z>=0)&(x<8192)&(z<8192);b=np.where(v,G[z.clip(0,8191),x.clip(0,8191)],0)*(hit==0);n=b>0;hit[n]=b[n];ds[n]=r
np.savez('raw/mly/gor.npz',J=J,hit=hit,ds=ds,P=P,hd=hd,pit=pit,roll=roll,f=f,w=w,h=h,yr=yr,R=R.astype(np.float32),ids=np.array([o['id'] for o in I]))
z=np.load('ejderha/build/bina.npz');print(z.files);b,n=np.unique(hit[hit>0]-1,return_counts=True);print('gorunen bina',len(b),'>=3 sua',(n>=3).sum(),'%.0fs'%(time.time()-t))
