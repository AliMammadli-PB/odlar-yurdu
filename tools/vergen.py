import sys;sys.path.insert(0,'/home/user/baku/tools');from vereq import *
from multiprocessing import Pool
O='/tmp/odlar/mly/vr/';os.makedirs(O,exist_ok=True)
V=views();gz=np.load('raw/mly/gor.npz');hit=gz['hit'];cnt=np.zeros(len(H['h']));
for c in range(hit.shape[1]):u=hit[:,c];np.add.at(cnt,u[u>0]-1,1)
A=HD['A'];kn=H['kn'];bl=H['ly'];good=[b for b in V if V[b][0]['q']>.12 and bl[b]!=31];imp={b:np.log1p(cnt[b])*np.sqrt(np.minimum(A[b],3000))*min(1,V[b][0]['q']/.35)**.5 for b in good}
un=sorted([b for b in good if not kn[b]],key=lambda b:-imp[b]);kk=sorted([b for b in good if kn[b]],key=lambda b:-imp[b]);NU,NK=int(sys.argv[1]),int(sys.argv[2]);sel=un[:NU]+kk[:NK]
print('yaxsi gorunus',len(good),'namelum',len(un),'melum',len(kk),'secilen',len(sel))
# məkana görə düz: 350 m xanalar ilan sırası ilə
C=D.ctr[sel];cx=np.floor(C[:,0]/350).astype(int);cz=np.floor(C[:,1]/350).astype(int);o=np.lexsort((C[:,1],C[:,0],np.where(cz%2==0,cx,-cx),cz));sel=[int(sel[i]) for i in o];n=16;P=[sel[i:i+n] for i in range(0,len(sel),n)]
json.dump(P,open(O+'xerite.json','w'))
def f(i):sheet(P[i],V,f'{O}{i:03d}.jpg',nx=4,ny=4,W=1560,Hh=1240)
if __name__=='__main__':
    with Pool(3) as p:p.map(f,range(len(P)),4)
    print('vereq',len(P))
