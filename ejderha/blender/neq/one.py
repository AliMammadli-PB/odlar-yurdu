# build one model and preview: one.py module func lod views tint
import sys,json,time;from lib import *;import importlib,render
def main():
    mod,fn=sys.argv[1],sys.argv[2];lod=int(sys.argv[3]);ship=mod.startswith('ship');t=time.time();r=getattr(importlib.import_module(mod),fn)(lod);so,W=r
    kw=dict(dist=1.6,eps=.014,rays=int(sys.argv[6]) if len(sys.argv)>6 else 24) if not ship else dict(dist=float(__import__('os').environ.get('AD','4')),rays=24,ground=False,eps=.02)
    d=finish(so,**kw);np.savez('/home/user/baku/ejderha/blender/neq/shot/'+fn+'.npz',**d);p=d['p'];print(fn,lod,'tris',len(d['i']),'verts',len(p),'dims',np.round(p.max(0)-p.min(0),2),'miny',round(float(p[:,1].min()),2),'t',round(time.time()-t,1))
    v=json.loads(sys.argv[4]) if len(sys.argv)>4 else [[35,14,1.3],[215,18,1.3]];ti=json.loads(sys.argv[5]) if len(sys.argv)>5 else (.35,.36,.38)
    if v: render.sheet(render.shot('/home/user/baku/ejderha/blender/neq/shot/'+fn+'.npz','',f'/home/user/baku/ejderha/blender/neq/shot/{fn}',v,ship=ship,tint=ti),f'/home/user/baku/ejderha/blender/neq/shot/{fn}.png',2 if len(v)>1 else 1);print('render',round(time.time()-t,1))
if __name__=='__main__': main()
