import bpy,sys,numpy as np,render,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
# where do rays that end on a back face enter? list nearest front geometry around the ray entry (project onto the car's rear upper shell)
nm,l,az,el=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
p,n,c,i=render.load('/home/user/baku/ejderha/build/neq',nm,l);b=BVHTree.FromPolygons([tuple(map(float,v)) for v in p],[tuple(map(int,t)) for t in i])
a,e=math.radians(az),math.radians(el);d=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]);r=np.cross([0,1,0],d);r/=np.linalg.norm(r);u=np.cross(d,r);C=(p.min(0)+p.max(0))/2;R=np.linalg.norm(p.max(0)-p.min(0))/2;H=[]
for s in np.arange(-R,R,R/260):
    for t in np.arange(-R,R,R/260):
        q=C+r*s+u*t+d*R*2;o=b.ray_cast(Vector(q),Vector(-d))
        if o[0] is not None and o[1].dot(Vector(-d))>1e-4:
            f=[]  # point on the ray closest to any other surface before the hit
            for k in np.arange(0,o[3],.04):
                w=q-d*k;z=b.find_nearest(Vector(w));f.append((z[3],k)) 
            f=[x for x in f if x[1]<o[3]-.35]
            if f: m=min(f);H.append(np.append(q-d*m[1],m[0]))
H=np.array(H);print(len(H));H=H[H[:,3]<.06];print('entry points',len(H),'min',H.min(0).round(2),'max',H.max(0).round(2),'median',np.median(H,0).round(2))
