# divar rəngi: şəkillərdən (ağ balansı asfalta görə) -> raw/mly/reng.npz (bina, rgb, çəki)
import sys;sys.path.insert(0,'/home/user/baku/tools');from vereq import *
import collections
def wmed(v,w):o=np.argsort(v);c=np.cumsum(w[o]);return v[o][np.searchsorted(c,c[-1]/2)]
def rengler(V):
    # hər ardıcıllıq (kamera) üçün ümumi neytral: yol piksellərinin medianı
    seq={o['id']:o['sequence'] for o in json.load(open('raw/mly/images.json'))};ids=np.load('raw/mly/gor.npz')['ids'];RD=collections.defaultdict(list)
    for b in V:
        for q in V[b]:
            g=q.get('g')
            if g and g['road'] and min(g['road'])>35 and max(g['road'])<235:r=np.array(g['road'],float);RD[seq[ids[q['i']]]].append(r/r.mean())
    N={s:np.median(v,0) for s,v in RD.items() if len(v)>=6};al=np.median(np.concatenate(list(RD.values())),0) if RD else np.ones(3);O={}
    for b in V:
        c=[];w=[]
        for q in V[b]:
            g=q.get('g')
            if not g or not g['col'] or g['bl']<.18:continue
            v=np.array(g['col'],float);n=N.get(seq[ids[q['i']]],al)*.75+.25;l=v@[.3,.59,.11]
            if l<45 or l>250:continue
            v=v/np.clip(n/np.array([1.015,1.,.975]),.8,1.25);c.append(np.r_[v/ (v@[.3,.59,.11]),l*np.clip(135/max(q['lu'],60),.75,1.35)]);w.append(g['bl']*min(q['q'],1.5)+.02)
        if c:c=np.array(c);w=np.array(w);O[b]=np.r_[[wmed(c[:,k],w) for k in range(4)],w.sum()]
    return O
if __name__=='__main__':
    V=views();O=rengler(V);b=np.array(sorted(O));X=np.array([O[i] for i in b]);Y=X[:,3];r=np.argsort(np.argsort(Y))/max(1,len(Y)-1);tg=np.interp(r,[0,.05,.25,.5,.75,.95,1],[138,158,186,203,217,232,240]);C=X[:,:3]/(X[:,:3]@np.array([.3,.59,.11]))[:,None]
    sat=1.12;C=1+(C-1)*sat;C=np.clip(C,.55,1.6);RGB=np.clip(C*tg[:,None],60,250);np.savez('raw/mly/reng.npz',b=b,rgb=RGB.round().astype(np.uint8),w=X[:,4]);print(len(b),'reng; orta',RGB.mean(0).round(),'r/b faizleri',np.percentile(C[:,0]/C[:,2],[5,25,50,75,95]).round(2))
    if len(sys.argv)>1:
        rg=np.random.default_rng(int(sys.argv[1]));k=rg.choice([i for i in range(len(b)) if V[int(b[i])][0]['q']>.8],48,False);S=Image.new('RGB',(1536,1000));d=ImageDraw.Draw(S)
        for n,i in enumerate(k):
            x,y=n%12*128,n//12*250;q=V[int(b[i])][0];c=Image.open(f"raw/mly/w/{b[i]}_{q['o']}.jpg");c.thumbnail((124,190));S.paste(c,(x,y));d.rectangle([x,y+192,x+122,y+240],fill=tuple(int(v) for v in RGB[i]))
        S.save('/tmp/odlar/mly/rg.jpg',quality=88)
