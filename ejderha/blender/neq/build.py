# builds every model + LOD, writes ../../build/neq.bin/json. usage: build.py [names]  (cached per item in cache/)
import sys,os,time,importlib,json;from lib import *
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('cache',exist_ok=True)
IT=[('sedan','sedan'),('hatch','hatch'),('suv','suv'),('jiquli','jiquli'),('taxi','taxi'),('bus','bus'),('van','van'),('truck','truck'),('ship_big','tanker'),('ship_big','ferry'),('ship_small','yacht'),('ship_small','sailer'),('ship_mid','tour'),('ship_tug','tug'),('ship_mid','fishing'),('ship_big','cranship')]
NM=dict(sailer='sail',cranship='crane',fishing='fisher')
AO=dict(tanker=8,ferry=8,cranship=8,yacht=3,sailer=2.5,tour=3,tug=3.5,fishing=1.2,bus=2.4,truck=2.2)
only=sys.argv[1:]
for mod,fn in IT:
    for lod in(0,1):
        f=f'cache/{fn}{lod}.npz'
        if (only and fn not in only and os.path.exists(f)): continue
        t=time.time();ship=mod.startswith('ship');so,W=getattr(importlib.import_module(mod),fn)(lod);d=finish(so,dist=AO.get(fn,1.6),rays=64,ground=not ship,eps=.02 if ship else .014,floor=.16);np.savez(f,W=np.array(W if W else np.zeros((0,4))),**d);print(fn,lod,len(d['i']),len(d['p']),round(time.time()-t,1),flush=True)
items=[]
for mod,fn in IT:
    for lod in(0,1):
        d=dict(np.load(f'cache/{fn}{lod}.npz'));items.append((dict(n=NM.get(fn,fn),k='ship' if mod.startswith('ship') else 'car',lod=lod,wheels=d.pop('W').tolist()),d))
print('bytes',write(items,'/home/user/baku/ejderha/build/neq'))
