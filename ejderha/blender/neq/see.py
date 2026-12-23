# which triangles are seen from behind: rays from a camera direction, first hit with a back face
import bpy,sys,json,numpy as np,render,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
for nm,l,az,el in json.loads(sys.argv[1]):
    p,n,c,i=render.load('/home/user/baku/ejderha/build/neq',nm,l);b=BVHTree.FromPolygons([tuple(map(float,v)) for v in p],[tuple(map(int,t)) for t in i])
    a,e=math.radians(az),math.radians(el);d=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]);r=np.cross([0,1,0],d);r/=np.linalg.norm(r);u=np.cross(d,r);C=(p.min(0)+p.max(0))/2;R=np.linalg.norm(p.max(0)-p.min(0))/2;st=R/170;h=0;w=Counter();g=np.arange(-R,R,st)
    for s in g:
        for t in g:
            q=C+r*s+u*t+d*R*2;o=b.ray_cast(Vector(q),Vector(-d))
            if o[0] is not None:
                h+=1
                if o[1].dot(Vector(-d))>1e-4: w[o[2]]+=1
    print(nm,l,az,el,'back %.2f%%'%(100*sum(w.values())/max(h,1)))
    for k,v in w.most_common(5): print('    px',v,'tri',k,p[i[k]].round(2).tolist(),'mat',int(c[i[k][0]][3]))
