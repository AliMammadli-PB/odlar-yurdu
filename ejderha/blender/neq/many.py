# several items of the exported binary in one scene grid: many.py out lod az el names... (BF=1 marks back faces)
import sys,os,render,bpy,numpy as np;from render import *
P='/home/user/baku/ejderha/build/neq';out,lod,az,el=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]);render.BF=int(os.environ.get('BF','0'));w,h=[int(q) for q in os.environ.get('WH','480x300').split('x')];spp=int(os.environ.get('SPP','8'));cols=int(os.environ.get('COLS','4'))
T=dict(sedan=(.02,.022,.027),hatch=(.75,.76,.78),suv=(.05,.13,.30),jiquli=(.62,.46,.22),van=(.85,.85,.85),truck=(.75,.16,.02));fs=[]
ZM=float(os.environ.get('ZM','1.75'))
for k,n in enumerate(sys.argv[5:]):
    p,N,c,i=load(P,n,lod);s=scene(w,h,spp,n in('tanker','ferry','yacht','sail','tour','tug','fisher','crane'));mesh(p,N,c,i,mats(T.get(n,(.5,.5,.5))));q=p[p[:,1]>-.5];a,b=q.min(0),q.max(0);camera(s,(a+b)/2,az,el,np.linalg.norm(b-a)*1.9/(ZM if n!='sail' else .95),50);f=f'/home/user/baku/ejderha/blender/neq/shot/_{k}.png';s.render.filepath=f;bpy.ops.render.render(write_still=True);fs.append(f)
sheet(fs,out,cols)
