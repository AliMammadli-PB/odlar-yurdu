# geometric checks on the exported binary: winding vs normals, outward facing, degenerate, ranges
import bpy,numpy as np,json,math;from mathutils.bvhtree import BVHTree;from mathutils import Vector;import render
P='/home/user/baku/ejderha/build/neq';J=json.load(open(P+'.json'));H=[]
from lib import _hemi,frame
H=_hemi(24)
for it in J['items']:
    p,n,c,i=render.load(P,it['n'],it['lod']);T=p[i].astype(float);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(g,axis=1)/2;gn=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12);N=n[i][:,:,:3].astype(float).sum(1);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    dot=(gn*N).sum(1);bad=(dot<0)&(ar>1e-6)
    b=BVHTree.FromPolygons(p.tolist(),i.tolist());big=np.argsort(-ar)[:1500];fl=0;fa=0.;ex=[]
    D=max(it['L'],it['H'])
    for k in big:
        ct=T[k].mean(0);a_,b_,_=frame(gn[k]);op=[]
        for s in(1,-1):
            q=0
            for h in H[::2]:
                d=(a_*h[0]+b_*h[1]+gn[k]*h[2]*s);r=b.ray_cast(Vector(ct+d*1e-3+gn[k]*s*2e-3),Vector(d),D*2);q+=r[0] is None
            op.append(q)
        if op[0]==0 and op[1]>=4: fl+=1;fa+=ar[k];ex.append((np.round(ct,1).tolist(),int(c[i[k,0],3]),round(float(ar[k]),2)))
    print(f"{it['n']:8}{it['lod']} tri {it['ni']//3:6} v {it['nv']:6} L{it['L']} W{it['W']} H{it['H']} winding!=normal {bad.sum()} ({ar[bad].sum():.2f} m2) inward {fl} ({fa:.2f} m2) idxmax ok {i.max()<len(p)} mats {sorted(set(c[:,3].tolist()))}",ex[:4])
