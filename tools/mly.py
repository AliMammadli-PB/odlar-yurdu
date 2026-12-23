# Mapillary: oyun ərazisindəki bütün şəkillərin siyahısı (token yalnız MLY_TOK faylından oxunur, heç yerə yazılmır)
import os,sys,json,time,urllib.request,urllib.parse,threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__));import common as K
TOK=open(os.environ['MLY_TOK']).read().strip();OUT=os.path.join(os.path.dirname(__file__),'..','raw','mly');os.makedirs(OUT,exist_ok=True)
F='id,captured_at,compass_angle,computed_compass_angle,geometry,computed_geometry,computed_rotation,camera_type,camera_parameters,is_pano,width,height,sequence'
def get(b,n=0):
    q=urllib.parse.urlencode(dict(access_token=TOK,fields=F,bbox=','.join('%.6f'%v for v in b),limit=2000))
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request('https://graph.mapillary.com/images?'+q,headers={'User-Agent':'map-client/1.0'}),timeout=25))['data']
    except Exception as e:
        if n<4:time.sleep(1.5*(n+1));return get(b,n+1)
        err.append((b,str(getattr(e,'code',e))[:80]));return []
err=[];S={}
def cell(b,d=0):
    r=get(b)
    if len(r)>=2000 and d<5:
        mx,my=(b[0]+b[2])/2,(b[1]+b[3])/2;return sum((cell(c,d+1) for c in((b[0],b[1],mx,my),(mx,b[1],b[2],my),(b[0],my,mx,b[3]),(mx,my,b[2],b[3]))),[])
    return r
R=4300;x0=K.LON0+(1396-R)/K.KX;x1=K.LON0+(1396+R)/K.KX;y0=K.LAT0-(196+R)/K.KZ;y1=K.LAT0-(196-R)/K.KZ;N=28
C=[(x0+(x1-x0)*i/N,y0+(y1-y0)*j/N,x0+(x1-x0)*(i+1)/N,y0+(y1-y0)*(j+1)/N) for i in range(N) for j in range(N)]
t=time.time();LIM=float(os.environ.get('LIM','50'));os.makedirs(OUT+'/c',exist_ok=True)
def job(k):
    f=f'{OUT}/c/{N}_{k}.json'
    if os.path.exists(f) or time.time()-t>LIM:return
    n=len(err);r=cell(C[k])
    if not any(e[0][0]>=C[k][0]-1e-9 and e[0][2]<=C[k][2]+1e-9 and e[0][1]>=C[k][1]-1e-9 and e[0][3]<=C[k][3]+1e-9 for e in err[n:]):json.dump(r,open(f+'.t','w'));os.replace(f+'.t',f)
with ThreadPoolExecutor(12) as ex:list(ex.map(job,range(len(C))))
d=0
for k in range(len(C)):
    f=f'{OUT}/c/{N}_{k}.json'
    if os.path.exists(f):
        d+=1
        for o in json.load(open(f)):S[o['id']]=o
json.dump(list(S.values()),open(OUT+'/images.json','w'));print(f'{d}/{len(C)} hisse',len(S),'sekil',len(err),'xeta',[e[1] for e in err[:3]],'%.0fs'%(time.time()-t))
