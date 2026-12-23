# şəhər məlumatını açır: binalar (oyun koordinatları), relyef, OSM adları
import json,zlib,numpy as np,sys,os,pickle
B='/home/user/baku/ejderha/build/';OX,OZ=1396,196;HERE=os.path.dirname(os.path.abspath(__file__))
J=json.load(open(B+'city.json'));LM={k:np.array(v,float) for k,v in J['LM'].items()}
def _load():
    raw=np.frombuffer(zlib.decompress(open(B+'city.bin','rb').read(),-15),np.uint8);S={};o=0
    for n,l in J['S']:S[n]=raw[o:o+l];o+=l
    u16=lambda a:a[:len(a)//2].astype(np.uint16)|(a[len(a)//2:].astype(np.uint16)<<8)
    def pts(a):
        n=len(a)//4;x=np.cumsum((a[:n].astype(np.uint16)|a[n:2*n].astype(np.uint16)<<8).astype(np.int16).astype(np.int64)).astype(np.int16)/8;y=np.cumsum((a[2*n:3*n].astype(np.uint16)|a[3*n:].astype(np.uint16)<<8).astype(np.int16).astype(np.int64)).astype(np.int16)/8
        return np.stack([x,y],1)
    bh=u16(S['bh'])/10;br=S['br'].astype(int);bn=u16(S['bn']).astype(int);bp=pts(S['bp']);R=[];k=0;q=0
    for b in range(len(bh)):
        L=[]
        for r in range(br[b]):L.append(bp[q:q+bn[k]]);q+=bn[k];k+=1
        R.append(L)
    d=(S['hh'][:1<<20].astype(np.uint16)|S['hh'][1<<20:].astype(np.uint16)<<8).astype(np.int16).astype(np.int64).reshape(1024,1024)
    H=np.cumsum(np.cumsum(d,0),1)*.1
    return bh,R,H
_c=HERE+'/city.pkl'
if os.path.exists(_c):bh,R,H=pickle.load(open(_c,'rb'))
else:
    bh,R,H=_load();pickle.dump((bh,R,H),open(_c,'wb'))
ctr=np.array([r[0].mean(0) for r in R])
def h(x,z):
    """relyef hündürlüyü, oyun koordinatı"""
    x=np.asarray(x,float);z=np.asarray(z,float);u=np.clip((x/8192+.5)*1024-.5,0,1022.999);v=np.clip((z/8192+.5)*1024-.5,0,1022.999)
    i=u.astype(int);j=v.astype(int);f=u-i;g=v-j
    return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
G=lambda p:np.asarray(p,float)-np.array([OX,OZ])   # local -> oyun
def near(x,z,r):return [int(i) for i in np.nonzero(np.hypot(ctr[:,0]-x,ctr[:,1]-z)<r)[0]]
def inside(poly,frac=.5):
    """poly (shapely, oyun koord.) ilə sahəsinin frac-dan çoxu örtülən binalar"""
    import shapely
    c=np.array(poly.centroid.coords[0]);b=poly.bounds;rr=np.hypot(b[2]-b[0],b[3]-b[1])/2+80;o=[]
    for i in near(c[0],c[1],rr):
        if len(R[i][0])<3:continue
        p=shapely.Polygon(R[i][0]).buffer(0)
        if p.area>0 and p.intersection(poly).area>frac*p.area:o.append(i)
    return o
_o=None
def osm():
    global _o
    if _o is None:
        f=HERE+'/osm.pkl'
        if os.path.exists(f):_o=pickle.load(open(f,'rb'))
        else:
            sys.path.insert(0,'/home/user/baku/tools');_cw=os.getcwd();os.chdir('/home/user/baku')
            import common as C,shapely
            _o=[]
            for n in('building','infrastructure','land_use','water','segment'):
                g,t=C.load(n);nm=t['names'].to_pylist();cl=t['class'].to_pylist();hh=t['height'].to_pylist() if 'height' in t.column_names else [None]*len(g);fl=t['num_floors'].to_pylist() if 'num_floors' in t.column_names else [None]*len(g)
                b=shapely.bounds(g)
                for i in range(len(g)):
                    if b[i,2]<-2700 or b[i,0]>5500 or b[i,3]<-4600 or b[i,1]>4400 or g[i].geom_type=='Point':continue
                    _o.append((n,cl[i],(nm[i] or {}).get('primary'),hh[i],fl[i],shapely.transform(g[i],lambda c:c-np.array([OX,OZ]))))
            os.chdir(_cw);pickle.dump(_o,open(f,'wb'))
    return _o
def plan(x,z,r,out,px=1100,local=True,ids=True):
    """ətrafın planı -> png (yoxlamaq üçün)"""
    from PIL import Image,ImageDraw
    if local:x-=OX;z-=OZ
    s=px/(2*r);im=Image.new('RGB',(px,px),(245,243,238));d=ImageDraw.Draw(im);T=lambda p:[((a-x+r)*s,(b-z+r)*s) for a,b in p]
    for lay,cl,nm,hh,fl,g in osm():
        b=g.bounds
        if b[2]<x-r or b[0]>x+r or b[3]<z-r or b[1]>z+r:continue
        gs=getattr(g,'geoms',[g])
        for q in gs:
            if q.geom_type=='Polygon':
                c={'building':(214,196,170),'water':(170,205,235),'land_use':None}.get(lay,(230,200,200))
                if c:d.polygon(T(q.exterior.coords),fill=c,outline=(120,90,60))
                if nm:d.text(T([q.representative_point().coords[0]])[0],f'{nm[:26]} {hh or ""}/{fl or ""}',fill=(160,0,0))
            elif q.geom_type=='LineString':d.line(T(q.coords),fill=(200,60,200) if lay=='infrastructure' else (190,190,190),width=2)
    if ids:
        for i in near(x,z,r*1.5):
            d.line(T(list(R[i][0])+[R[i][0][0]]),fill=(0,80,200));c=T([ctr[i]])[0];d.text((c[0],c[1]+9),f'{i}:{bh[i]:.0f}',fill=(0,60,180))
    st=10 if r<150 else 50
    for k in np.arange(np.ceil((x+OX-r)/st)*st,x+OX+r,st):
        X=(k-OX-x+r)*s;d.line([(X,0),(X,6)],fill=0);
        if (k/st)%2==0:d.text((X+1,4),f'{k:.0f}',fill=0)
    for k in np.arange(np.ceil((z+OZ-r)/st)*st,z+OZ+r,st):
        Y=(k-OZ-z+r)*s;d.line([(0,Y),(6,Y)],fill=0)
        if (k/st)%2==0:d.text((8,Y-5),f'{k:.0f}',fill=0)
    im.save(out)
