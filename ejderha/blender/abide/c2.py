import json,numpy as np,data as D
J=json.load(open(D.B+'abide.json'));b=open(D.B+'abide.bin','rb').read();o=J['off'];nv,ni=J['nv'],J['ni']
P=np.frombuffer(b,'<f4',nv*3,o['p']).reshape(-1,3).astype(float);N=np.frombuffer(b,'i1',nv*4,o['n']).reshape(-1,4);C=np.frombuffer(b,'u1',nv*4,o['c']).reshape(-1,4);I=np.frombuffer(b,'<u4',ni,o['i'])
def it(n):
    q=next(q for q in J['items'] if q['n']==n);return P[q['v0']:q['v0']+q['nv']],I[q['i0']:q['i0']+q['ni']].reshape(-1,3),N[q['v0']:q['v0']+q['nv'],:3]/127.,C[q['v0']:q['v0']+q['nv']],q
# açıq alt kənarlar: bir üçbucağa aid kənarlar, yerdən hündürlük
for n in [q['n'] for q in J['items']]:
    p,i,_,_,q=it(n);_,w=np.unique(np.round(p*50).astype(np.int64),axis=0,return_inverse=True);w=w.ravel();t=w[i];e=np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);bd=u[c==1];rep=np.zeros(w.max()+1,int);rep[w]=np.arange(len(w));A=p[rep[bd[:,0]]];B=p[rep[bd[:,1]]];M=(A+B)/2;h=M[:,1]-D.h(M[:,0],M[:,2]);
    hz=np.abs(A[:,1]-B[:,1])<.6;s=hz&(h>-.6)&(h<1.2);print(f"{n:13s} yerə yaxın açıq kənar {s.sum():5d}  ən hündür {h[s].max() if s.any() else 0:.2f}",end=' ; ')
    if n in('ham','venesiya','sehidler'):print([ (round(float(M[k,0])),round(float(M[k,2])),round(float(h[k]),2)) for k in np.nonzero(s)[0][:6]],end='')
    print()
p,i,n,c,q=it('tv');x=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]);d=(x*n[i].mean(1)).sum(1);k=np.nonzero(d<0)[0];print('tv ters',np.unique(p[i[k]].mean(1)[:,1].round(0)),np.unique(c[i[k],3]))
D.plan(1310,-855,80,'png/a.png',px=700);D.plan(-925,690,120,'png/b.png',px=700)
from PIL import Image
S=Image.new('RGB',(1400,700));S.paste(Image.open('png/a.png'),(0,0));S.paste(Image.open('png/b.png'),(700,0));S.save('png/v.png')
