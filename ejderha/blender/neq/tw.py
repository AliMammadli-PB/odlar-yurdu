import bpy,numpy as np,lib,sea,ship_big
o=lib.tube;seen=[]
def t(path,r,n=5,closed=False,caps=True):
    P=np.array(path,float)
    if closed:
        a=np.roll(P,1,0);b=np.roll(P,-1,0);d=b-a;L=np.linalg.norm(d,axis=1);s=np.linalg.norm(b-P,axis=1);u=(P-a);v=(b-P);c=(u*v).sum(1)/np.maximum(np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1),1e-9)
        if L.min()<1e-3 or s.min()<1e-3 or c.min()<-.5: k=int(np.argmin(c));seen.append((len(P),L.min().round(3),s.min().round(3),c.min().round(2),P[[k-1,k,(k+1)%len(P)]].round(2).tolist()))
    return o(path,r,n,closed,caps)
for m in(lib,sea,ship_big):
    if hasattr(m,'tube'): m.tube=t
for f in('tanker','ferry'):
    seen.clear();getattr(ship_big,f)(0);print(f,len(seen));[print('  ',q) for q in seen[:6]]
