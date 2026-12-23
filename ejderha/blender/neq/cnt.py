import sys;from lib import *;import lib,importlib
names={}
import inspect
def wrap(cls,fn):
    o=getattr(cls,fn)
    def f(s,*a,**k):
        r=o(s,*a,**k)
        return r
    return f
mod,fn,lod=sys.argv[1],sys.argv[2],int(sys.argv[3])
so,W=getattr(importlib.import_module(mod),fn)(lod)
# chunks in the final soup with sizes
tot=0;L=[]
for p,m in zip(so.P,so.M):
    L.append((len(p),np.bincount(m,minlength=11).tolist(),p.reshape(-1,3).mean(0).round(1).tolist()));tot+=len(p)
for l in sorted(L,key=lambda x:-x[0])[:int(sys.argv[4]) if len(sys.argv)>4 else 16]: print(l)
print(tot)
