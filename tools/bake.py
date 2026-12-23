import pickle,json,shapely
from common import *
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
m=pickle.load(open('raw/map.pkl','rb'));H=np.load('raw/H.npy');SD=np.load('raw/sd.npy')
MW,MH=4096,round(4096*TH/TW);S=2;w,h=MW*S,MH*S;k=w/(TW*TILE)
rng=np.random.default_rng(3)
def img(): im=Image.new('L',(w,h));return im,ImageDraw.Draw(im)
f=lambda r:[((x-MINX)*k,(z-MINZ)*k) for x,z in shapely.get_coordinates(r)]
def fill(L):
    im,d=img()
    for a in L:
        for p in shapely.get_parts(a):
            if p.geom_type=='Polygon':
                d.polygon(f(p.exterior),fill=255)
                for q in p.interiors:d.polygon(f(q),fill=0)
    return np.asarray(im.resize((MW,MH),Image.BOX)).astype(np.float32)/255
yy,xx=np.mgrid[0:MH,0:MW].astype(np.float32);gx=xx/MW*(GW-1);gy=yy/MH*(GH-1)
el=nd.map_coordinates(H,[gy,gx],order=1);sd=nd.map_coordinates(SD,[gy,gx],order=1)
def noise(s):return nd.zoom(nd.gaussian_filter(rng.standard_normal((MH//s+2,MW//s+2)),1),s,order=1)[:MH,:MW].astype(np.float32)
n=noise(32)+.6*noise(8)+.3*noise(3)
C=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)
b=fill(m['b']);dens=nd.gaussian_filter(b,14)
base=C('#b3a180')+n[...,None]*13
dry=np.clip((nd.gaussian_filter(el,6)-20)/120,0,1)[...,None]*.5;base=base*(1-dry)+C('#9a9266')*dry
u=np.clip(dens*7,0,1)[...,None]*.75;base=base*(1-u)+C('#a39b8c')*u
ins=fill(m['indus'])[...,None]*.5;base=base*(1-ins)+C('#968c7d')*ins
v=fill(m['veg']);sa=fill(m['sand'])
mix=lambda A,c,a:A*(1-a[...,None])+C(c)*a[...,None]
base=mix(base,'#6f7a45',v*np.clip(.82+n*.2,.4,1));base=mix(base,'#d8c69a',sa);base=mix(base,'#a5a09a',fill(m['paved'])*.8);base=mix(base,'#4f8a4a',fill(m['pitch'])*.8)
full=base.copy()
gy2,gx2=np.gradient(nd.gaussian_filter(el,1.2));sh=np.clip(1-(gx2*.5+gy2*.5)*.22,.72,1.25)[...,None]
for lo,hi,c,wd in((7,9,'#8d8880',.8),(5,6,'#77736e',1.0),(1,4,'#5d5a58',1.15)):
    im,d=img()
    for g,cl,rw in m['roads']:
        if lo<=cl<=hi:d.line(f(g),fill=255,width=max(1,round(rw*wd*k)))
    full=mix(full,c,np.asarray(im.resize((MW,MH),Image.BOX)).astype(np.float32)/255)
ish=np.roll(b,(1,1),(0,1));full=full*(1-.35*np.clip(ish-b,0,1)[...,None])
tint=C('#d3c6ad')+rng.standard_normal((MH//3+1,MW//3+1)).repeat(3,0).repeat(3,1)[:MH,:MW,None]*14
full=full*(1-b[...,None])+tint*b[...,None]
im,d=img()
for l in json.load(open('raw/lakes.json')):
    d.polygon([((x-MINX)*k,(z-MINZ)*k) for x,z in l['p'][0]],fill=255)
    for q in l['p'][1:]:d.polygon([((x-MINX)*k,(z-MINZ)*k) for x,z in q],fill=0)
lk=np.asarray(im.resize((MW,MH),Image.BOX)).astype(np.float32)/255
def fin(A,name,size,q):
    A=A*sh;A=mix(A,'#4f7f86',lk);t=np.clip(-sd/400,0,1);se=C('#4f98a3')*(1-t)[...,None]+C('#1f5d74')*t[...,None];s=np.clip(.5-sd/8,0,1)[...,None]
    A=A*(1-s)+se*s;im=Image.fromarray(np.clip(A,0,255).astype(np.uint8))
    if size!=MW:im=im.resize((size,round(size*TH/TW)),Image.LANCZOS)
    im.save(f'site/data/{name}',quality=q,method=6)
fin(full,'map.webp',MW,72);fin(base,'base.webp',1024,78)
Image.open('site/data/map.webp').crop((900,1700,2300,2500)).save('/tmp/odlar/crop.png')
