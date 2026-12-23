# Xam Overture/OSM məlumatını 4 km-lik region fayllarına yığır
import json,struct,zlib,re,collections,heapq
from common import *
from scipy.spatial import cKDTree
rng=np.random.default_rng(7)
H=np.load('raw/H.npy');SD=np.load('raw/sd.npy')
def samp(A,x,z):
    u=np.clip((np.asarray(x)-MINX)/CELL,0,GW-1.001);v=np.clip((np.asarray(z)-MINZ)/CELL,0,GH-1.001)
    i=u.astype(int);j=v.astype(int);a=u-i;b=v-j
    return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
MAXX=MINX+TW*TILE;MAXZ=MINZ+TH*TILE
tiles=collections.defaultdict(lambda:dict(B=[],R=[],V=[],S=[],T=[],W=[],P=[]))
tid=lambda x,z:(int((x-MINX)//TILE),int((z-MINZ)//TILE))
ok=lambda t:0<=t[0]<TW and 0<=t[1]<TH
names=[''];nidx={'':0}
def nid(s):
    s=s or ''
    if s not in nidx: nidx[s]=len(names);names.append(s)
    return nidx[s]
prim=lambda x:(x or {}).get('primary') if x else None
P=lambda lon,lat:shapely.Point((lon-LON0)*KX,-(lat-LAT0)*KZ)
poly=lambda l:shapely.Polygon([(P(*a).x,P(*a).y) for a in l])
# ---------- yollar
g,t=load('segment');cls=t['class'].to_pylist();sub=t['subtype'].to_pylist();nm=t['names'].to_pylist()
fl=t['road_flags'].to_pylist();ar=t['access_restrictions'].to_pylist();cn=t['connectors'].to_pylist()
C=dict(motorway=1,trunk=2,primary=3,secondary=4,tertiary=5,unclassified=6,residential=7,living_street=8,service=9,pedestrian=10,footway=11,path=11,cycleway=11,steps=12,track=13,standard_gauge=20)
WD={1:14,2:12,3:11,4:9,5:8,6:6.5,7:6.5,8:5,9:4,10:5,11:2.2,12:2.5,13:3,20:3}
roads=[]
for i,a in enumerate(g):
    c=C.get(cls[i] or '',0)
    if not c or a.geom_type!='LineString':continue
    f=set(v for x in (fl[i] or []) for v in x['values'])
    if 'is_tunnel' in f or 'is_under_construction' in f:continue
    ow=any(x['access_type']=='denied' and (x.get('when') or {}).get('heading')=='backward' and not (x['when'].get('vehicle') or x['when'].get('mode')) for x in (ar[i] or []))
    w=WD[c]
    if c<=5 and not ow:w*=1.35
    if 'is_link' in f:w=6.5
    roads.append(dict(g=a,c=c,ow=ow,w=w,n=prim(nm[i]),br='is_bridge' in f,cn=[(x['connector_id'],x['at']) for x in cn[i]]))
print('roads',len(roads),'km',round(sum(r['g'].length for r in roads if r['c']<=9)/1000))
# körpü profili: körpü olmayan uca qədər məsafə
adj=collections.defaultdict(list);touch=collections.Counter();ends=set()
for r in roads:
    for c,a in r['cn']:
        if not r['br'] : ends.add(c)
br=[r for r in roads if r['br']]
for r in br:
    q=sorted(r['cn'],key=lambda x:x[1])
    for (a,x),(b,y) in zip(q,q[1:]):
        L=(y-x)*r['g'].length;adj[a].append((b,L));adj[b].append((a,L))
D={c:0 for c in adj if c in ends};pq_=[(0,c) for c in D]
while pq_:
    d,c=heapq.heappop(pq_)
    if d>D.get(c,1e9):continue
    for e,L in adj[c]:
        if d+L<D.get(e,1e9):D[e]=d+L;heapq.heappush(pq_,(d+L,e))
def bridge(r):
    ln=shapely.segmentize(r['g'],12);co=shapely.get_coordinates(ln);s=np.r_[0,np.cumsum(np.hypot(*np.diff(co,axis=0).T))]
    L=s[-1];m=np.full(len(s),1e9)
    for c,a in r['cn']: m=np.minimum(m,np.abs(s-a*L)+D.get(c,200))
    k=np.clip(m/70,0,1);k=k*k*(3-2*k);top=6.5 if r['c']<11 else 5.5
    gy=samp(H,co[:,0],co[:,1]);gl=gy[0]+(gy[-1]-gy[0])*s/L
    return co,np.maximum(gy,gl*k+gy*(1-k))+k*top
for r in br:r['co'],r['y']=bridge(r)
# split at connectors for traffic graph
def cut(ln,a,b):return shapely.ops.substring(ln,a,b,normalized=True)
import shapely.ops
use=collections.Counter(c for r in roads if r['c']<=8 for c,_ in r['cn'])
nseg=0
for r in roads:
    if r['c']>10 :continue
    at=sorted({0.0,1.0,*[a for c,a in r['cn'] if use[c]>1]})
    if r['br']:at=[0.0,1.0]
    for a,b in zip(at,at[1:]):
        L=shapely.LineString(r['co']) if r['br'] else (r['g'] if len(at)==2 else cut(r['g'],a,b)).simplify(.4)
        if L.length<2:continue
        m=L.interpolate(.5,normalized=True);k=tid(m.x,m.y)
        if not ok(k):continue
        nseg+=1;tiles[k]['S'].append((r['c'],(1 if r['br'] else 0)|(2 if r['ow'] else 0),nid(r['n']),int(r['w']*10),shapely.get_coordinates(L),r.get('y')))
print('graph segs',nseg)
def clipTiles(a,pad):
    x0,z0,x1,z1=a.bounds
    for i in range(int((x0-pad-MINX)//TILE),int((x1+pad-MINX)//TILE)+1):
        for j in range(int((z0-pad-MINZ)//TILE),int((z1+pad-MINZ)//TILE)+1):
            if 0<=i<TW and 0<=j<TH:
                X=MINX+i*TILE;Z=MINZ+j*TILE
                q=shapely.clip_by_rect(a,X-pad,Z-pad,X+TILE+pad,Z+TILE+pad)
                if not q.is_empty:yield (i,j),q
for r in roads:
    if r['br']:continue
    for k,q in clipTiles(r['g'].simplify(.25),14):
        for l in shapely.get_parts(q):
            if l.geom_type=='LineString':tiles[k]['R'].append((r['c'],2 if r['ow'] else 0,int(r['w']*10),shapely.get_coordinates(l)))
# ---------- landşaft
veg=[];paved=[];sand=[];pitch=[]
g,t=load('land_use');lcl=t['class'].to_pylist();lnm=[prim(x) for x in t['names'].to_pylist()]
indus=[];lu=list(zip(g,lcl,lnm))
park=[]
for a,c,n in lu:
    if a.geom_type not in('Polygon','MultiPolygon'):continue
    a=shapely.make_valid(a)
    if c in('grass','park','garden','golf_course','meadow','recreation_ground','cemetery','orchard','farmland','allotments','village_green'):veg.append(a)
    if c in('park','garden'):park.append((a,1/150))
    if c in('cemetery','orchard'):park.append((a,1/220))
    if c=='grass':park.append((a,1/420))
    if c=='pitch':pitch.append(a)
    if c in('pedestrian','plaza'):paved.append(a)
    if c in('industrial','works','military','farmyard','greenhouse_horticulture','quarry'):indus.append(a)
g,t=load('land');cl=t['class'].to_pylist();trees=[];rows=[]
for a,c in zip(g,cl):
    if a.geom_type in('Polygon','MultiPolygon'):
        a=shapely.make_valid(a)
        if c in('forest','wood','grassland','grass','scrub','shrub'):veg.append(a)
        if c in('forest','wood'):park.append((a,1/75))
        if c in('beach','sand'):sand.append(a)
    elif a.geom_type=='Point' and c=='tree':trees.append((a.x,a.y))
    elif a.geom_type=='LineString' and c in('tree_row',):
        for d in np.arange(0,a.length,6):q=a.interpolate(d);trees.append((q.x,q.y))
nOSM=len(trees)
g,t=load('infrastructure');cl=t['class'].to_pylist();walls=[];piers=[];lamps=[];ptow=[]
for a,c in zip(g,cl):
    if c=='parking' and a.geom_type!='Point':paved.append(shapely.make_valid(a))
    if c in('apron','helipad','platform') and a.geom_type=='Polygon':paved.append(shapely.make_valid(a))
    if c in('runway','taxiway') and a.geom_type=='LineString':
        paved.append(a.buffer(22 if c=='runway' else 9,cap_style='flat'))
    if c=='runway' and a.geom_type!='LineString':paved.append(a)
    if c in('fence','wall','retaining_wall','hedge') and a.geom_type=='LineString':walls.append((a,{'fence':1,'wall':2,'retaining_wall':2,'hedge':3}[c]))
    if c=='power_tower' and a.geom_type=='Point':ptow.append((round(a.x),round(a.y)))
    if c in('pier','breakwater'):
        piers.append(a.buffer(2.5,cap_style='flat') if a.geom_type=='LineString' else a)
for kind,L in((1,veg),(2,paved),(3,sand),(4,pitch)):
    for a in L:
        for p in shapely.get_parts(a):
            if p.geom_type!='Polygon' or p.area<12:continue
            for k,q in clipTiles(p.simplify(.5),14):
                for l in shapely.get_parts(q):
                    if l.geom_type=='Polygon' and l.area>4:tiles[k]['V'].append((kind,l))
# ---------- binalar
g,t=load('building');g=np.array([max(shapely.get_parts(a),key=lambda p:p.area) for a in g])
bn=[prim(x) for x in t['names'].to_pylist()];bh=t['height'].to_pylist();bf=t['num_floors'].to_pylist();bc=t['class'].to_pylist();bs=t['subtype'].to_pylist()
cen=shapely.get_coordinates(shapely.centroid(g));area=shapely.area(g)
mr=shapely.minimum_rotated_rectangle(g);mc=[shapely.get_coordinates(m) for m in mr]
wl=np.array([sorted((np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1])))) if len(m)>=4 else (1,1) for m in mc]);W=wl[:,0];L=wl[:,1]
OLD=poly([(49.8317,40.3663),(49.8325,40.3686),(49.8357,40.3694),(49.8373,40.3673),(49.8379,40.3659),(49.8362,40.3643),(49.8336,40.3637),(49.8323,40.3650)])
HIST=poly([(49.8300,40.3690),(49.8330,40.3755),(49.8395,40.3805),(49.8490,40.3795),(49.8515,40.3755),(49.8480,40.3705),(49.8380,40.3665),(49.8357,40.3640),(49.8310,40.3630),(49.8285,40.3660)])
LM=dict(alov1=P(49.82685,40.35916),alov2=P(49.8258,40.35992),alov3=P(49.82658,40.36062),qiz=P(49.83724,40.36614),ham=P(49.86759,40.39606),kristal=P(49.85022,40.34416),xalca=P(49.83555,40.35984),hokumet=P(49.85264,40.37384),denizmall=P(49.83741,40.35824),aypara=P(49.85843,40.3718),stadion=P(49.91953,40.42995),tv=P(49.82337,40.35156))
tr=shapely.STRtree(g);lm={};drop=set()
for k,p in LM.items():
    c=tr.query(p,'dwithin',distance=dict(stadion=170,aypara=60,ham=60).get(k,25))
    if k[:4]=='alov':
        c=[i for i in c if 1500<area[i]<4000]
    if len(c)==0:print('no footprint',k);continue
    b=max(c,key=lambda i:area[i]);lm[k]=[[round(x,2),round(z,2)] for x,z in shapely.get_coordinates(g[b].simplify(.3).exterior)[:-1]]
    drop.add(b)
    if k in('stadion','kristal','ham'):drop|=set(tr.query(g[b].buffer(3),'intersects'))
    if k=='tv':drop|=set(c)
    print(k,round(area[b]),bn[b],len(lm[k]))
hyp=lambda i:abs(hash((int(cen[i,0]*7),int(cen[i,1]*13))))%1000/1000
tag=np.array([i for i in range(len(g)) if bf[i] and bf[i]>=4 and area[i]>250]);kd=cKDTree(cen[tag]);tf=np.array([bf[i] for i in tag]);ta=np.log(area[tag]);tw=W[tag]
itree=shapely.STRtree(indus);inI=np.zeros(len(g),bool);inI[itree.query(shapely.points(cen),'within')[0]]=1
major=[r['g'] for r in roads if r['c']<=5 and not r['br']]
mt=shapely.STRtree(major);bi,ri=mt.query(g,'crosses')
il=shapely.length(shapely.intersection(g[bi],np.array(major)[ri]));bad=set(bi[(il>7)])-{i for i in bi if bn[i] or bf[i]}
print('yol üstündə düşən kontur',len(bad))
dist,nb=kd.query(cen,k=6,distance_upper_bound=700)
inOld=shapely.contains(OLD,shapely.points(cen));inHist=shapely.contains(HIST,shapely.points(cen))
NEWH={'Hilton':96,'Port Baku Towers 1':80,'Port Baku Towers 2':120,'Port Baku Towers':22,'Tower 1':182}
hts=np.zeros(len(g));sty=np.zeros(len(g),int);st=collections.Counter()
for i in range(len(g)):
    A=area[i]
    if i in drop or i in bad or A<9:sty[i]=-1;continue
    f=bf[i];h=bh[i];r=hyp(i);ind=inI[i] or bs[i] in('industrial','agricultural') or bc[i] in('warehouse','garages','garage','hangar')
    thin=A/(shapely.length(g[i])+1e-6)
    if not f and not h:
        if ind: f=1 if A<1500 else 2
        elif bs[i]=='education':f=3 if A>500 else 2
        elif A<230: f=1 if r<.62 else 2
        elif inHist[i]:f=3 if r<.4 else 4 if r<.75 else 5
        else:
            c=[k for k in range(6) if np.isfinite(dist[i,k]) and dist[i,k]<700]
            sc=[(dist[i,k]/250+abs(ta[nb[i,k]]-np.log(A))*1.6+abs(tw[nb[i,k]]-W[i])*.08,tf[nb[i,k]]) for k in c]
            if A>300 and sc and min(sc)[0]<2.4 and W[i]>9:f=min(sc)[1]
            elif A>3000:f=2
            elif A>300 and L[i]/W[i]>2.4 and 9<W[i]<18:f=5 if r<.5 else 3 if r<.7 else 1
            else:f=2 if r<.6 else 1 if r<.8 else 3
        if inOld[i]:f=min(f,3)
    if f and f>45:f=9
    if h and not f:f=max(1,round(h/3.2))
    if not h or h<2.5 or (f and h<f*2.4):h=f*(3.1 if f>3 else 3.3)+(.9 if f>2 else .5)
    f=f or max(1,round(h/3.2))
    if ind and A>600 and f<=2:h=max(h,7+3*r)
    if bn[i] in NEWH:h=NEWH[bn[i]]
    if inOld[i]:s=6
    elif ind:s=5
    elif h>75 or bc[i] in('office','commercial') and h>25 or bn[i] in NEWH:s=4
    elif inHist[i] and h<30:s=1
    elif f>=11:s=3 if r<.9 else 4
    elif f>=4:s=2 if (f in(4,5,9) and r<.85) else 3
    elif A>1800:s=9
    else:s=0
    if thin<1.8 and shapely.length(g[i])>120 and np.hypot(cen[i,0]+220,cen[i,1]+150)<330:s=7;h=9;print('qala divarı',cen[i])
    if bn[i]=='Dövlət Bayrağı Meydanı':s=8;h=2.2
    if 15000<A<15500 and np.hypot(cen[i,0]+903,cen[i,1]-717)<30:s=4;h=14
    hts[i]=h;sty[i]=s;st[s]+=1
    k=tid(*cen[i])
    if not ok(k):sty[i]=-1;continue
    p=g[i].simplify(.25 if A<3000 else .5)
    if p.geom_type!='Polygon' or p.is_empty:continue
    p=shapely.geometry.polygon.orient(p)
    hole=[q for q in p.interiors if shapely.Polygon(q).area>25][:20]
    roof=1 if (s==0 and len(p.exterior.coords)==5 and r<.75) or (s==1 and len(p.exterior.coords)==5 and r<.5) else 0
    tiles[k]['B'].append((h,s,roof,[shapely.get_coordinates(q)[:-1] for q in [p.exterior,*hole]]))
for a in piers:
    for p in shapely.get_parts(a):
        if p.geom_type!='Polygon':continue
        for k,q in clipTiles(p.simplify(.4),0):
            for l in shapely.get_parts(q):
                if l.geom_type=='Polygon' and l.area>5:tiles[k]['B'].append((1.6,8,0,[shapely.get_coordinates(shapely.geometry.polygon.orient(l).exterior)[:-1]]))
print('styles',st,'sum',sum(st.values()))
for a,kd_ in walls:
    for k,q in clipTiles(a.simplify(.3),0):
        for l in shapely.get_parts(q):
            if l.geom_type=='LineString':tiles[k]['W'].append((kd_,shapely.get_coordinates(l)))
# ---------- ağaclar
pts=[(x,z,0) for x,z in trees]
for a,d in park:
    for p in shapely.get_parts(a):
        if p.geom_type!='Polygon':continue
        n=min(int(p.area*d),9000)
        if n<1:continue
        x0,z0,x1,z1=p.bounds;m=int(n*(x1-x0)*(z1-z0)/p.area)
        q=np.c_[rng.uniform(x0,x1,m),rng.uniform(z0,z1,m)]
        q=q[shapely.contains_xy(p,q[:,0],q[:,1])];pts+= [(x,z,1) for x,z in q]
for r in roads:
    if r['c'] in(2,3,4,5,7) and not r['br']:
        G=r['g'];step=9 if r['c']<6 else 22
        for d in np.arange(4,G.length-4,step):
            if rng.random()<.45:continue
            q=G.interpolate(d);q2=G.interpolate(d+.5);dx,dz=(q2.x-q.x)*2,(q2.y-q.y)*2;s=1 if rng.random()<.5 else -1;o=r['w']/2+1.7
            pts.append((q.x-dz*o*s,q.y+dx*o*s,2))
pts=np.array(pts);sp=shapely.points(pts[:,:2])
gb=g[sty>=0];bad1=np.zeros(len(pts),bool);bad1[shapely.STRtree(gb).query(sp,'dwithin',distance=1.4)[0]]=1
drv=np.array([r['g'].buffer(r['w']/2+(.5 if r['c']<10 else .1),quad_segs=2) for r in roads if r['c']<20])
bad1[shapely.STRtree(drv).query(sp,'intersects')[0]]=1
bad1|=samp(SD,pts[:,0],pts[:,1])<4
pts=pts[~bad1];print('trees',len(pts),'osm',nOSM)
sd=samp(SD,pts[:,0],pts[:,1]);nt=0
for (x,z,s),d in zip(pts,sd):
    k=tid(x,z)
    if not ok(k):continue
    r=rng.random();sp_=3 if d<170 and r<.35 and -4500<z<3500 else 0 if s==1 and r<.45 else 1 if s==1 and r<.55 else 2
    tiles[k]['T'].append((x,z,sp_,int(rng.integers(70,140))));nt+=1
# ---------- lövhələr (real məkan adları)
gp,t=load('place');pn=[prim(x) for x in t['names'].to_pylist()];cf=t['confidence'].to_pylist();cat=t['basic_category'].to_pylist()
bidx=np.where(sty>=0)[0];bt=shapely.STRtree(g[bidx]);rt=shapely.STRtree([r['g'] for r in roads if r['c']<=10]);RG=[r['g'] for r in roads if r['c']<=10]
slot=collections.Counter();ns=0;poi=[]
for a,n,c,q in zip(gp,pn,cf,cat):
    if not n or (c or 0)<.5 or a.geom_type!='Point':continue
    if c>.8:poi.append((c,n,a.x,a.y,q))
    j=bt.query_nearest(a,max_distance=18)
    if len(j)==0:continue
    b=bidx[j[0]]
    if sty[b] in(7,8,5):continue
    ro=RG[rt.nearest(a)];rp=ro.interpolate(ro.project(a))
    co=shapely.get_coordinates(shapely.geometry.polygon.orient(g[b]).exterior)
    e=co[1:]-co[:-1];le=np.hypot(*e.T);mid=(co[1:]+co[:-1])/2
    nx,nz=e[:,1]/np.maximum(le,.01),-e[:,0]/np.maximum(le,.01)
    face=(rp.x-mid[:,0])*nx+(rp.y-mid[:,1])*nz
    sc=np.where((le>3.5)&(face>0),np.hypot(rp.x-mid[:,0],rp.y-mid[:,1]),1e9);m=int(np.argmin(sc))
    if sc[m]>45:continue
    ln=n.strip()[:30];w=min(1.2+len(ln)*.33,6.5,le[m]-.6);N=int(le[m]//(w+.5))
    k0=(b,m);u=slot[k0]
    if u+w>le[m]-.2:continue
    slot[k0]+=w+.6;f=(u+w/2+.3)/le[m];x,z=co[m]+e[m]*f
    k=tid(x,z)
    if ok(k):tiles[k]['P'].append((x,z,nx[m],nz[m],w,ln));ns+=1
print('signs',ns)
# ---------- yaz
def pts16(c,X,Z):return np.clip(np.round((c-[X,Z])*10),-32767,32767).astype('<i2').tobytes()
def enc(k):
    T=tiles[k];X=MINX+k[0]*TILE+250;Z=MINZ+k[1]*TILE+250;o=[struct.pack('<H',len(T['B']))]
    for h,s,r,R in T['B']:
        o.append(struct.pack('<HBBB',int(h*10),s,r,len(R)))
        for q in R:o.append(struct.pack('<H',len(q))+pts16(q,X,Z))
    o.append(struct.pack('<H',len(T['R'])))
    for c,f,w,q in T['R']:o.append(struct.pack('<BBBH',c,f,min(w,255),len(q))+pts16(q,X,Z))
    o.append(struct.pack('<H',len(T['V'])))
    for kd_,p in T['V']:
        R=[p.exterior,*p.interiors][:60];o.append(struct.pack('<BB',kd_,len(R)))
        for q in R:c=shapely.get_coordinates(q)[:-1];o.append(struct.pack('<H',len(c))+pts16(c,X,Z))
    o.append(struct.pack('<H',len(T['S'])))
    for c,f,n,w,q,y in T['S']:
        o.append(struct.pack('<BBHBH',c,f,n,min(w,255),len(q))+pts16(q,X,Z))
        if f&1:o.append(np.round(y*10).astype('<i2').tobytes())
    o.append(struct.pack('<H',len(T['T'])))
    for x,z,s,m in T['T']:o.append(struct.pack('<hhBB',round((x-X)*10),round((z-Z)*10),s,m))
    o.append(struct.pack('<H',len(T['W'])))
    for kd_,q in T['W']:o.append(struct.pack('<BH',kd_,len(q))+pts16(q,X,Z))
    o.append(struct.pack('<H',len(T['P'])))
    for x,z,a,b,w,n in T['P']:
        n=n.encode();o.append(struct.pack('<hhbbBB',round((x-X)*10),round((z-Z)*10),round(a*127),round(b*127),int(w*10),len(n))+n)
    return b''.join(o)
tot=0;idx={}
for I in range((TW+7)//8):
    for J in range((TH+7)//8):
        o=[]
        for j in range(8):
            for i in range(8):
                k=(I*8+i,J*8+j);b=enc(k) if k in tiles and ok(k) else b'';o.append(struct.pack('<I',len(b))+b)
        c=zlib.compressobj(9,zlib.DEFLATED,-15);r=c.compress(b''.join(o))+c.flush()
        if len(r)>200:open(f'site/data/r{I}_{J}.bin','wb').write(r);idx[f'{I}_{J}']=len(r);tot+=len(r)
print('total',tot,len(idx),max(idx.values()))
sn={}
for r in roads:
    if r['n'] and r['c']<=10:
        m=r['g'].interpolate(.5,normalized=True);v=sn.setdefault(r['n'],[0,0,0]);
        if r['g'].length>v[2]:sn[r['n']]=[round(m.x),round(m.y),round(r['g'].length)]
poi.sort(key=lambda a:-a[0]);seen=set();pl=[]
for c,n,x,z,q in poi:
    if n in seen:continue
    seen.add(n);pl.append([n[:48],round(x),round(z)])
json.dump(dict(regions=idx,names=names,streets=[[k,v[0],v[1]] for k,v in sn.items()],pois=pl[:6000],landmarks=lm,lakes=json.load(open('raw/lakes.json')),pylons=ptow,stats=dict(buildings=int((sty>=0).sum()),trees=nt,signs=ns,km=round(sum(r['g'].length for r in roads if r['c']<=9)/1000))),open('site/data/city.json','w'),ensure_ascii=False,separators=(',',':'))
# ---------- skyline: 24 m-dən hündür binalar (uzaqdan görünən sadə qutular)
sk=[]
for i in np.where((hts>=21)&(sty>=0))[0]:
    m=mc[i]
    if len(m)<4:continue
    a=m[1]-m[0];b=m[2]-m[1];f=min(1,area[i]/max(W[i]*L[i],1))**.5
    sk+= [cen[i,0],cen[i,1],np.hypot(*a)*f,np.hypot(*b)*f,hts[i],np.arctan2(a[1],a[0]),sty[i],hyp(i)]
np.array(sk,'<f4').tofile('site/data/skyline.bin');print('skyline',len(sk)//8)
import pickle;pickle.dump(dict(veg=veg,paved=paved,sand=sand,pitch=pitch,indus=indus,roads=[(r['g'],r['c'],r['w']) for r in roads],b=g[sty>=0],lakes=0),open('raw/map.pkl','wb'))
