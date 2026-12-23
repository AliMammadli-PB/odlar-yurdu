# mərtəbə (mertebe.npz) + ətraf məlumatı -> city.bin: bh (hündürlük), bs (tərz+dam), bl (fasad növü)
import sys,os;sys.path.insert(0,'/home/user/baku/ejderha/blender/abide');sys.path.insert(0,'/home/user/baku/tools');os.chdir('/home/user/baku')
import numpy as np,shapely,zlib,json,collections,shutil,re,pyarrow.parquet as pq,common as K
B='ejderha/build/'
if not os.path.exists(B+'city0.bin'):shutil.copy(B+'city.bin',B+'city0.bin');shutil.copy(B+'city.json',B+'city0.json')
raw=np.frombuffer(zlib.decompress(open(B+'city0.bin','rb').read(),-15),np.uint8);J=json.load(open(B+'city0.json'));S=collections.OrderedDict();o=0
for n,l in J['S']:S[n]=raw[o:o+l];o+=l
import data as D
N=len(D.bh);bs=S['bs']&15;hip=S['bs']>>4;h0=D.bh
z=np.load(B+'mertebe.npz');best=np.load('/tmp/odlar/match.npz')['best'];t=pq.read_table('raw/building.parquet',columns=['geometry','num_floors','height','class','subtype','names','bbox'])
b=t['bbox'].combine_chunks();x0,y0=b.field('xmin').to_numpy(),b.field('ymin').to_numpy();t=t.filter((x0>49.75)&(x0<49.93)&(y0>40.31)&(y0<40.43))
mb=np.load('/tmp/odlar/mb.npz');ok=best>=0;G=lambda a,d:np.where(ok,a[best],d)
f=G(z['fp'],1).astype(int);kn=G(z['known'],False).astype(bool);H=G(mb['H'],0);gh=np.nan_to_num(G(mb['h'],0));cl=np.array([v or '' for v in t['class'].to_pylist()],object);su=np.array([v or '' for v in t['subtype'].to_pylist()],object);nm=np.array([(v or {}).get('primary') or '' for v in t['names'].to_pylist()],object);cl=G(cl,'');su=G(su,'');nm=G(nm,'')
P=[shapely.Polygon(r[0]).buffer(0) if len(r[0])>2 else shapely.Point(r[0][0]).buffer(1) for r in D.R];A=np.array([p.area for p in P]);C=np.array([p.centroid.coords[0] for p in P]);nv=np.array([len(r[0]) for r in D.R])
wl=[]
for p in P:
    m=shapely.get_coordinates(shapely.minimum_rotated_rectangle(p));wl.append(sorted((np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1])))) if len(m)>4 else (1,1))
wl=np.array(wl);W,L=wl[:,0]+.1,wl[:,1]+.1;fill=A/(W*L)
# yollar
u16=lambda a:a[:len(a)//2].astype(int)|(a[len(a)//2:].astype(int)<<8)
def pts(a):
    n=len(a)//4;r=[np.cumsum((a[i*n:(i+1)*n].astype(int)|a[(i+1)*n:(i+2)*n].astype(int)<<8).astype(np.uint16).astype(np.int16).astype(int)).astype(np.uint16).astype(np.int16)/8 for i in(0,2)];return np.stack(r,1)
rp=pts(S['rp']);rn=u16(S['rn']);rc=S['rc'];o=np.r_[0,np.cumsum(rn)];ln=[(shapely.LineString(rp[o[i]:o[i+1]]),int(rc[i]),S['rw'][i]/10) for i in range(len(rn)) if rn[i]>1]
print('yol sinifləri',collections.Counter(rc.tolist()))
pg=shapely.STRtree(P)
def droad(cs):
    q=[l for l,c,w in ln if c in cs];T=shapely.STRtree(q);i,d=T.query_nearest(np.array(P,object),return_distance=True,all_matches=False);r=np.full(N,1e9);r[i[0]]=d;return r
dm=droad({0,1,2,3});da=droad({0,1,2,3,4})
# obyektlər (Overture places)
pt=pq.read_table('raw/place.parquet',columns=['geometry','names','basic_category','confidence']);pg_=shapely.from_wkb(pt['geometry'].to_numpy(zero_copy_only=False));pc=K.xz(shapely.get_coordinates(pg_))-np.array([1396,196]);pcat=np.array([v or '' for v in pt['basic_category'].to_pylist()],object);pcf=np.array(pt['confidence'].to_pylist(),float);ins=(abs(pc)<4090).all(1)&(pcf>.55);pc,pcat,pcf=pc[ins],pcat[ins],pcf[ins]
i,j=pg.query(shapely.points(pc),'dwithin',distance=5);PO=collections.defaultdict(list)
for a,b_ in zip(i,j):PO[b_].append(pcat[a])
SHOP=re.compile('store|restaurant|cafe|coffee|eatery|bar$|market|pharmacy|bank|beauty|salon|shopping|food|flower|optic|electronics|service$|dental|gym')
SCH=re.compile('^(high_school|middle_school|elementary_school|preschool|college_university|campus_building|place_of_learning)$')
R=lambda i,k=0:(np.sin(C[i,0]*12.9898+C[i,1]*78.233+k*3.7)*43758.5453)%1
RC=lambda i,k=0:(np.sin(np.floor(C[i,0]/170)*12.9898+np.floor(C[i,1]/170)*78.233+k*5.1)*43758.5453)%1   # məhəllə: bir kompleks bir üslub
HIST=bs==1;OLD=bs==6
cx=np.array([-1396+0,-196+0]);dc=np.hypot(C[:,0]-(-900),C[:,1]-(-1100))  # mərkəz (Fəvvarələr–28 May arası)
FFH=[3.1,4.3,4.2,4.3,3.0,2.9,3.0,3.4,3.3,3.9,3.6,4.2,3.1,3.7,3.9,2.8,3.6,3.0]
# tarixi mərkəz zonası: sıx tarixi binaların ətrafı
from scipy.spatial import cKDTree
hk=cKDTree(C[HIST]);dh=hk.query(C)[0]
ly=np.full(N,31);hh=h0.copy();fl=f.copy();src=collections.Counter()
# ---- küçə şəkillərindən: mərtəbə (göz + ölçü), növ, rəng, sökülmüş evlər
import pickle
_m='/tmp/odlar/mly/';EY=pickle.load(open(_m+'son.pkl','rb')) if os.path.exists(_m+'son.pkl') else {};TU=np.load(_m+'tur.npz') if os.path.exists(_m+'tur.npz') else None
TP=TU['P'] if TU is not None else None;TK=list(TU['K']) if TU is not None else [];gz=collections.Counter()
def novden(t,F,a,l0,r,rc_,shop,main,hist):   # hərf + mərtəbə -> fasad qatı
    if t=='h' and F>=7:t='p'
    if t=='p' and F<=5:t='h'
    if t=='e' and F>=4:t='h' if F<=5 else 'n'
    if t=='d' and F>=5:t='f'
    if t=='q' and (F>1 or a>260):t='d' if main else 'i' if a>400 else 'e'
    if t=='s' and F>=8:t='n'
    if t=='t' and F>=8:t='n'
    if t=='c' and F>=5:t='t'
    if t=='e':return 0
    if t=='t':return l0 if l0 in(1,2) else 1 if r<.6 else 2
    if t=='s':return 3
    if t=='h':return 17 if (l0==17 or shop or (main and r<.6)) else 4
    if t=='H':return 17
    if t=='p':return 5 if F<=9 else 6
    if t=='m':return 6
    if t=='n':return 7
    if t=='w':return 8
    if t=='g':return 9
    if t=='f':return l0 if l0 in(10,16) else 16 if r<.55 else 10
    if t=='k':return 13
    if t=='d':return 14
    if t=='i':return 11 if a>140 else 15
    if t=='q':return 15
    if t=='c':return 12
    return l0
SOK=set()
for i in range(N):
    if bs[i] in(7,8):continue
    a,c,s,n,q=A[i],cl[i],su[i],nm[i].lower(),PO.get(i,[]);F=int(f[i]);shop=sum(bool(SHOP.search(x)) for x in q);sch=any(SCH.search(x) for x in q)
    if F>45:F=9
    slab=L[i]/W[i]>2.1 and 8.5<W[i]<18 and fill[i]>.72;r=R(i);rc_=RC(i);main=dm[i]<22;road=da[i]<16
    school=s=='education' or c in('school','kindergarten','college','university','library') or (sch and shop==0 and a>300 and F<=5)
    if OLD[i]:F=min(F,3) if not kn[i] else F;l=12
    elif c in('garages','garage','carport'):l=15;F=1
    elif bs[i]==5 or s in('industrial','agricultural') or c in('warehouse','hangar','industrial','manufacture'):l=11 if a>140 else 15 if a>18 else 0
    elif c in('mosque','temple','church') or s=='religious':l=2
    elif school:l=13;F=F if kn[i] else min(max(F,2 if a>350 else 1),5)
    elif c=='hotel' or 'hotel' in n or ('hotel' in q and F>=5 and q.count('hotel')*2>=len(q)):l=10 if not HIST[i] else 3
    elif c in('hospital','clinic') or s=='medical':l=13 if F<=5 and r<.6 else 16
    elif c in('office','commercial','government','public') or 'biznes' in n or 'business' in n or 'plaza' in n or 'tower' in n:l=(9 if r<.55 else 16) if F>=8 else 3 if HIST[i] and F<=6 else 16
    elif c in('supermarket','retail','kiosk') or s=='commercial' or 'mall' in n or 'market' in n:l=14 if F<=3 else 16
    elif HIST[i]:
        l=0 if a<110 and F<=2 and not shop else 7 if F>=9 else (3 if (a>700 and r<.55) or F>=6 else 1 if r<.62 else 2)
    elif F>=10:
        sov=nv[i]<=8 and a<700 and F<=16 and rc_<.45
        l=6 if sov else 9 if F>=22 and r<.12 else 7 if rc_<.62 else 8
    elif F==9 or F==8:l=5 if slab else 6 if nv[i]<=12 and a<1100 else 7 if rc_<.6 else 8
    elif F in(6,7):l=3 if dh[i]<350 and r<.6 else 7 if rc_<.65 else 8
    elif F in(4,5):
        if slab or (a>420 and fill[i]>.6 and L[i]>24 and W[i]<20 and dh[i]>250):l=17 if (shop or main) and r<.8 else 7 if main and r<.95 else 4
        elif dh[i]<700 and r<.6:l=3
        elif a>300:l=7 if rc_<.7 else 8
        else:l=0 if F<5 and a<260 else 7
    elif F==3:l=1 if dh[i]<120 else 14 if shop>=2 else 7 if a>240 and (shop or road) else 0
    else:l=14 if (shop and (a>60 or road)) or (a>380 and (main or shop)) else 13 if a>1500 and r<.3 else 11 if a>900 and gh[i]>5 else 14 if a>420 and road else 0
    e=EY.get(i)
    if e and e[1]=='x' and not kn[i]:SOK.add(i);gz['sökülüb']+=1
    if not OLD[i] and c not in('mosque','temple','church') and s!='religious':
        if e and e[0]>0:
            F=int(e[0]);t=e[1]
            if t not in '-r':l=novden(t,F,a,l,r,rc_,shop,main,HIST[i]);gz['göz']+=1
        elif TP is not None:
            q_=TP[i];j_=int(q_.argmax())
            if q_[j_]>.5 and l not in(13,10) and not(kn[i] and l==15) and a>45:l=novden(TK[j_],F,a,l,r,rc_,shop,main,HIST[i]);gz['model']+=1
    if l==12:F=max(1,min(F,3))
    fh=FFH[l]
    if l==11:F=max(1,round(np.clip(max(gh[i]*.9,4.4 if a<600 else 6.5),4.2,15)/fh))
    if a<40 and not kn[i]:F=1
    h=F*fh+(.45 if F>2 else .25)
    if H[i]>2.5:
        k=H[i]/(F*fh);h=H[i] if F-.38<=H[i]/fh<F+.55 else np.clip(H[i],(F-.38)*fh,(F+.55)*fh)
    if bs[i]==4 and h0[i]>60 and h0[i]>h:h=h0[i];F=int(h/fh+.4)
    h=np.clip(h*(1+(r-.5)*.012),(F-.36)*fh,(F+.55)*fh);assert int(np.floor(round(h,1)/fh+.4))==F or F==0,(i,l,F,h)
    ly[i]=l;hh[i]=h;fl[i]=F;src['məlum' if kn[i] else 'model']+=1
sty={0:0,1:1,2:1,3:1,4:2,5:2,6:2,17:2,7:3,8:3,9:4,10:4,16:4,11:5,15:5,12:6,13:9,14:9};nb=np.array([sty.get(int(l),b_) for l,b_ in zip(ly,bs)],np.uint8)
U16=lambda a:np.r_[(a&255).astype(np.uint8),(a>>8).astype(np.uint8)]
S['bh']=U16(np.round(hh*10).astype(int));S['bs']=(nb|(hip<<4)).astype(np.uint8);
# rənglər: ölçülən bina -> özününkü (növ rənginə azca yaxınlaşdırılır); görünməyən -> yaxın eyni növlü ölçülənlərdən
_r=np.load('raw/mly/reng.npz');RG=np.zeros((N,3));ok_=_r['w']>.12;rb,rv=_r['b'][ok_],_r['rgb'][ok_].astype(float);Y_=rv@np.array([.3,.59,.11]);ch=rv-Y_[:,None];cool=(rv[:,2]>=rv[:,0]*.99)|(rv[:,1]>rv[:,0]*1.0);ch[cool]*=.45;ch*=np.minimum(1,46/np.maximum(np.abs(ch).max(1),1))[:,None];rv=np.clip(Y_[:,None]+ch*.92,70,246)
MU=np.array([226,210,180.]);m9=np.isin(ly[rb],[9,31]);rv=rv*.84+MU*.16;RG[rb[~m9]]=rv[~m9];sr=set(rb[~m9].tolist());grp={0:0,1:1,2:1,3:1,12:1,4:2,17:2,5:3,6:3,7:4,8:5,10:6,16:6,13:7,14:8,11:9,15:0};gk=np.array([grp.get(int(q),99) for q in ly])
for g_ in range(10):
    src_=rb[~m9][gk[rb[~m9]]==g_];dst=np.array([i for i in np.nonzero(gk==g_)[0] if i not in sr],int)
    if len(src_)<8 or not len(dst):continue
    kd_=cKDTree(C[src_]);D_,I_=kd_.query(C[dst],k=min(8,len(src_)))
    for q,i in enumerate(dst):
        k_=int(abs(np.sin(C[i,0]*.731+C[i,1]*1.317)*1e4)%I_.shape[1]);j=src_[I_[q][k_]];jt=.96+.08*((abs(np.sin(C[i,0]*2.1+C[i,1]*.77)*1e4))%1);RG[i]=np.clip(RG[j]*jt,70,248)
RG=RG.round().astype(np.uint8)
if os.path.exists(_m+'xeyal.npy'):
    gx_=set(np.load(_m+'xeyal.npy').tolist())|set(np.load(_m+'goz_x.npy').tolist());SOK={i for i in gx_ if not kn[i] and ly[i]!=31 and bs[i] not in(7,8) and not(EY.get(i) and EY[i][0]>0)}
SOK-={27780,23657,19678,10037,17763,17224,8705,20794,22507}   # üstündə işləyən müəssisə var
for i in SOK:ly[i]=99
# sökülmüş məhəllənin yerində park: ağaclar
_dc=lambda a:(lambda n:np.stack([np.cumsum((a[i*n:(i+1)*n].astype(int)|a[(i+1)*n:(i+2)*n].astype(int)<<8)).astype(np.uint16).astype(np.int16) for i in(0,2)],1))(len(a)//4)
def _en(p):
    o=[]
    for k in(0,1):d=np.diff(np.r_[0,p[:,k].astype(int)]).astype(np.int64).astype(np.uint16);o+=[(d&255).astype(np.uint8),(d>>8).astype(np.uint8)]
    return np.concatenate(o)
_t=_dc(S['tp']);assert (_en(_t)==S['tp']).all()
_bg=[P[i].buffer(0) for i in SOK if bs[i]!=8]
if _bg:
    U_=shapely.unary_union([p.buffer(13) for p in _bg]).buffer(-4);x0_,y0_,x1_,y1_=U_.bounds;_g=np.random.default_rng(7);xx,yy=np.meshgrid(np.arange(x0_,x1_,10.5),np.arange(y0_,y1_,10.5));q=np.c_[xx.ravel(),yy.ravel()]+_g.uniform(-4,4,(xx.size,2));q=q[_g.random(len(q))<.72];pt_=shapely.points(q);shapely.prepare(U_);m_=shapely.contains(U_,pt_);q,pt_=q[m_],pt_[m_]
    al_=[P[i] for i in range(N) if i not in SOK];d_=shapely.STRtree(al_).query_nearest(pt_,return_distance=True,all_matches=False)[1];lt=shapely.STRtree([l for l,c,w in ln]);ij,dd=lt.query_nearest(pt_,return_distance=True,all_matches=False);wd=np.array([w for l,c,w in ln])[ij[1]];k_=(d_>4)&(dd>wd/2+2.6)&(abs(q)<4085).all(1);q=q[k_]
    S['tp']=_en(np.r_[_t,np.round(q*8).astype(np.int16)]);S['tk']=np.r_[S['tk'],_g.choice([0,2,2,1],len(q)).astype(np.uint8)];print('parka əlavə ağac',len(q))
S['bl']=ly.astype(np.uint8);S['bc']=RG.reshape(-1);print('küçə şəkli ilə',dict(gz),'rəngli',int((RG.sum(1)>0).sum()),'öz rəngi',len(sr),'silinən',len(SOK));J['S']=[[n,len(v)] for n,v in S.items()]
co=zlib.compressobj(9,8,-15);out=co.compress(b''.join(v.tobytes() for v in S.values()))+co.flush();open(B+'city.bin','wb').write(out);json.dump(J,open(B+'city.json','w'));np.savez(B+'bina.npz',ly=ly,h=hh,f=fl,kn=kn)
NM='ev tarixi tarixi2 stalin xrus panel mikro yeniA yeniB glass grid sanaye icheri mekteb dukan qaraj ofis xrusD'.split();print(src,{NM[k] if k<18 else k:v for k,v in collections.Counter(ly.tolist()).most_common()});print('mərtəbə',sorted(collections.Counter(fl.tolist()).items()));print('orta hünd. fərqi',np.abs(hh-h0).mean(),'dəyişən',(np.abs(hh-h0)>1.5).sum(),len(out))
m=kn&(z['known'][best]);print('məlum binalarda dəqiq mərtəbə %.1f%%'%(100*np.mean(fl[m]==np.minimum(f[m],45))))
