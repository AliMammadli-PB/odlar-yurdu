# ADE20K seqmentasiyası: hədəf sütunda bina/ağac/səma payı, dam xətti, divar rəngi -> raw/mly/seg_N.jsonl
import os,sys,json,time,glob;os.environ['TF_CPP_MIN_LOG_LEVEL']='3';os.environ['CUDA_VISIBLE_DEVICES']='-1'
import numpy as np;from PIL import Image
K,N=int(sys.argv[1]),int(sys.argv[2]);LIM=float(os.environ.get('LIM','40'));os.chdir('/home/user/baku');t=time.time()
import tensorflow as tf;tf1=tf.compat.v1
gd=tf1.GraphDef();gd.ParseFromString(open('/tmp/odlar/mm/ade/deeplabv3_mnv2_ade20k_train_2018_12_03/frozen_inference_graph.pb','rb').read());g=tf.Graph()
with g.as_default():tf.import_graph_def(gd,name='')
S=tf1.Session(graph=g,config=tf1.ConfigProto(intra_op_parallelism_threads=1,inter_op_parallelism_threads=1))
BLD=[1,2,9,15,26,49,44,87,43,39];TREE=[5,18,73,10+0];VEH=[21,81,84,103,13,128];SOL=[2,26,49,1]
F=f'raw/mly/seg_{K}.jsonl';done=set()
for f in glob.glob('raw/mly/seg_*.jsonl'):done|={tuple(json.loads(l)['k']) for l in open(f)}
out=open(F,'a');n=0;pos=0;idle=0;src='raw/mly/kes2.jsonl'
def one(q,a,p):
    W=p.shape[1];x0=int(np.clip(q['x0'],0,.97)*W);x1=max(x0+3,int(np.clip(q['x1'],0.02,1)*W));r=p[:,x0:x1];c=a[:,x0:x1];B=np.isin(r,BLD);sk=r==3;fr=lambda s:round(float(np.isin(r,s).mean()),3);H=p.shape[0]
    top=[];ts=0
    for x in range(0,r.shape[1],max(1,r.shape[1]//24)):
        y=np.nonzero(B[:,x])[0]
        if len(y)>.06*H:top.append(y[0]/H);ts+=(y[0]>2 and sk[max(0,y[0]-6):y[0],x].any())
    nt=max(1,len(range(0,r.shape[1],max(1,r.shape[1]//24))));m=np.isin(r,SOL);v=c[m];col=None
    if len(v)>80:
        lu=v@np.array([.3,.59,.11]);lo,hi=np.percentile(lu,[45,85]);w=v[(lu>=lo)&(lu<=hi)];col=np.median(w,0).round().astype(int).tolist()
    sp=a[p==3];sky=np.median(sp,0).astype(int).tolist() if len(sp)>200 else None;rd=a[np.isin(p,[7,12])];road=np.median(rd,0).astype(int).tolist() if len(rd)>200 else None
    out.write(json.dumps(dict(k=[q['b'],q['o']],bl=round(float(B.mean()),3),tr=fr([5,18,73]),gr=fr([10,14,30]),sk=fr([3]),ve=fr(VEH),wi=fr([9]),fe=fr([33]),top=round(float(np.median(top)),3) if top else None,tn=round(len(top)/nt,2),ts=round(ts/nt,2),col=col,sky=sky,road=road,all=round(float(np.isin(p,BLD).mean()),3)))+'\n')
while time.time()-t<LIM:
    L=open(src).readlines() if os.path.exists(src) else [];new=[]
    for l in L[pos:]:
        try:q=json.loads(l)
        except ValueError:break
        pos+=1
        if 'x' not in q and q['o']<int(os.environ.get('OMAX','3')) and (q['b']*7+q['o'])%N==K and (q['b'],q['o']) not in done:new.append(q)
    if not new:
        if not os.environ.get('WAIT') or idle>8:break
        idle+=1;time.sleep(6);continue
    idle=0
    for k0 in range(0,len(new),4):
        if time.time()-t>LIM:break
        M=np.full((513,513,3),127,np.uint8);Q=[]
        for j,q in enumerate(new[k0:k0+4]):
            im=Image.open(f"raw/mly/w/{q['b']}_{q['o']}.jpg").convert('RGB');im.thumbnail((256,256),Image.BILINEAR);a=np.asarray(im);oy,ox=(j//2)*257,(j%2)*257;M[oy:oy+a.shape[0],ox:ox+a.shape[1]]=a;Q.append((q,a,oy,ox))
        PR=S.run('SemanticPredictions:0',{'ImageTensor:0':M[None]})[0]
        for q,a,oy,ox in Q:one(q,a,PR[oy:oy+a.shape[0],ox:ox+a.shape[1]]);n+=1
    out.flush()
print(K,'seg',n,'%.0fs'%(time.time()-t))
