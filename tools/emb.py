# SigLIP ilə kəsimlərin xüsusiyyətləri: hər kəsim 3 miqyas (16/32/64 m) + ətraf -> raw/mly/emb/*.npy
import torch,timm,numpy as np,sys,os,glob,time
from PIL import Image
os.chdir('/home/user/baku');torch.set_num_threads(int(os.environ.get('NT','3')));MM='/tmp/odlar/mm/'
m=timm.create_model('vit_base_patch16_siglip_256',pretrained=False,num_classes=0)
from timm.models.vision_transformer import _load_weights
_load_weights(m,MM+'sig256.npz','params/img/' if 'params/img/embedding/kernel' in np.load(MM+'sig256.npz') else '');m.eval()
os.makedirs('raw/mly/emb',exist_ok=True);LIM=float(os.environ.get('LIM','50'));t=time.time();n=0
def im(a):return torch.from_numpy(np.asarray(a,np.float32)/127.5-1).permute(2,0,1)
while time.time()-t<LIM:
    d={os.path.basename(f)[:-4] for f in glob.glob('raw/mly/emb/*.npy')};q=[f for f in sorted(glob.glob('raw/mly/v/*.jpg')) if not f.endswith('k.jpg') and os.path.basename(f)[:-4] not in d and time.time()-os.path.getmtime(f)>3]
    if not q:
        if os.environ.get('WAIT') and time.time()-t<LIM:time.sleep(10);continue
        break
    for k in range(0,min(len(q),160),8):
        B=[];N=[]
        for f in q[k:k+8]:
            a=Image.open(f);x=[a.crop((i*256,0,i*256+256,256)) for i in range(3)];g=f[:-4]+'k.jpg'
            if os.path.exists(g):
                c=Image.open(g);s=max(c.size);p=Image.new('RGB',(s,s),(127,127,127));p.paste(c,((s-c.width)//2,(s-c.height)//2));x.append(p.resize((256,256),Image.BICUBIC))
            else:x.append(Image.new('RGB',(256,256),(127,)*3))
            B+=[im(i) for i in x];N.append(os.path.basename(f)[:-4])
        with torch.inference_mode():e=m(torch.stack(B)).numpy().astype(np.float16).reshape(len(N),4,-1)
        for a,b in zip(N,e):np.save(f'raw/mly/emb/{a}.npy',b)
        n+=len(N)
        if time.time()-t>LIM:break
print('emb',n,'%.0fs'%(time.time()-t))
