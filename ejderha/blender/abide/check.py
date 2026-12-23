import json,numpy as np,shapely,data as D
J=json.load(open(D.B+'abide.json'));b=open(D.B+'abide.bin','rb').read();o=J['off'];nv,ni=J['nv'],J['ni']
g=lambda k,t,n,w:np.frombuffer(b,t,n*w,o[k]).reshape(n,w)
P=g('p','<f4',nv,3);N=g('n','i1',nv,4);C=g('c','u1',nv,4);U=g('u','<u2',nv,4);I=np.frombuffer(b,'<u4',ni,o['i'])
print('uzunluq',len(b),o['i']+4*ni,'düzləmə',[v%4 for v in o.values()],'nan',(~np.isfinite(P)).sum(),'|n|',np.linalg.norm(N[:,:3]/127.,axis=1).min().round(3),'mat',np.bincount(C[:,3]).tolist())
print('v0/i0 ardıcıl',all(a['v0']+a['nv']==c['v0'] and a['i0']+a['ni']==c['i0'] for a,c in zip(J['items'][:-1],J['items'][1:])))
seen={}
for q in J['items']:
    p=P[q['v0']:q['v0']+q['nv']].astype(float);i=I[q['i0']:q['i0']+q['ni']].reshape(-1,3);n=N[q['v0']:q['v0']+q['nv'],:3]/127.;u=U[q['v0']:q['v0']+q['nv']];assert i.max()<q['nv']
    x=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]);a=np.linalg.norm(x,axis=1);d=(x*n[i].mean(1)).sum(1)/np.maximum(a,1e-12)
    gy=D.h(p[:,0],p[:,2]);lo=p[:,1]<np.percentile(p[:,1],100);r=np.abs(p[:,[0,2]]).max()
    # örtülən, amma gizlədilməyən binalar
    f=p[i][:,:,[0,2]];k=np.abs((f[:,1,0]-f[:,0,0])*(f[:,2,1]-f[:,0,1])-(f[:,1,1]-f[:,0,1])*(f[:,2,0]-f[:,0,0]))>.05;F=shapely.union_all(shapely.buffer(shapely.polygons(f[k]),.02));m=[]
    for j in D.near(q['c'][0],q['c'][2],q['r']+60):
        if j in q['hide'] or len(D.R[j][0])<3:continue
        s=shapely.Polygon(D.R[j][0]).buffer(0)
        if s.area>0:
            fr=s.intersection(F).area/s.area
            if fr>.15:m.append((j,round(float(D.bh[j])),round(fr,2)))
    for h in q['hide']:seen.setdefault(h,[]).append(q['n'])
    print(f"{q['n']:13s} ters {(d<-.2).sum():4d} sıfır {(a<1e-7).sum():3d} yer {gy.min():6.1f}..{gy.max():6.1f} alt {p[:,1].min():6.1f} pəncərə {r:6.0f} uv>= {(u[:,:2]==65535).sum()} rəng {C[q['v0']:q['v0']+q['nv'],:3].mean():.0f} qalan {m}")
print('təkrar hide',{k:v for k,v in seen.items() if len(v)>1})
