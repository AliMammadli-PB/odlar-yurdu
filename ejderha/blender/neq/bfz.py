import sys,json,render;render.BF=1
fs=[]
for k,a in enumerate(json.loads(sys.argv[1])): fs+=render.shot('/home/user/baku/ejderha/build/neq',a[0],f'/home/user/baku/ejderha/blender/neq/shot/z{k}',[a[1:]],w=440,h=290,spp=2,ship=a[0] in('tanker','ferry','fisher','crane','tug','yacht','tour','sail'))
render.sheet(fs,sys.argv[2],3)
