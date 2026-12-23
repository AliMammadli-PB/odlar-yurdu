import bpy,numpy as np,render
for nm in('tanker','ferry'):
    p,n,c,i=render.load('/home/user/baku/ejderha/build/neq',nm,0);T=p[i].astype(float);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=np.linalg.norm(g,axis=1)/2
    s=(g*n[i].astype(float)[:,:,:3].mean(1)).sum(1);k=np.where((s<0)&(a>1e-4))[0]
    print(nm,len(k),round(a[k].sum(),2))
    for q in k[np.argsort(-a[k])][:14]: print('  ',T[q].mean(0).round(1),'area',a[q].round(2),'g',(g[q]/(2*a[q])).round(2),'n',n[i[q]].astype(float)[:,:3].mean(0).round(2))
