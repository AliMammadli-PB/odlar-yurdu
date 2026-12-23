# mərtəbə modeli + küçə şəkillərindən ölçülən hündürlük + gözlə oxunan etiketlər
import sys;ARG=sys.argv[:];sys.argv=['x']
exec(open('/home/user/baku/tools/tip.py').read().split("if 'cv' in sys.argv:")[0]);import pickle,glob as G_,json as js
M_=np.load(S+'match.npz');best=M_['best'];ok=best>=0;R=pickle.load(open('raw/mly/olc.pkl','rb'));SF=np.full((len(g),9),np.nan);SF[:,2]=0
for b,v in R.items():
    if not ok[b]:continue
    i=best[b];s=[r for r in v if r[1]>.4 and r[7]>.012];lo=[r[0] for r in v if r[7]<=.012]
    if s:
        w=np.array([r[1]*r[2]*(1.05-r[3])*min(1,r[5]+.1)*r[4] for r in s]);H_=np.array([r[0] for r in s]);o=np.argsort(H_);c=np.cumsum(w[o]);SF[i,0]=H_[o][np.searchsorted(c,c[-1]/2)];SF[i,1]=w.sum();SF[i,3]=H_.min();SF[i,4]=H_.max();SF[i,5]=np.average([r[4] for r in s],weights=w);SF[i,6]=np.average([r[6] for r in s],weights=w)
    SF[i,2]=len(s);SF[i,7]=max(lo) if lo else np.nan;SF[i,8]=np.mean([r[3] for r in v])
has=np.isfinite(SF[:,0]);base2=np.c_[base,SF,SF[:,0]/np.maximum(np.nan_to_num(h),2)]
# gözlə oxunanlar: oyun binası -> (mərtəbə, növ, əminlik)
def eyes():
    X=js.load(open(S+'mly/vr/xerite.json'));E={}
    for f_ in sorted(G_.glob(S+'mly/et/*.txt')):
        for l in open(f_):
            m=re.match(r'\s*(\d+)\s*:\s*(.*)',l)
            if not m or int(m[1])>=len(X):continue
            for k,a in re.findall(r'(\d+)=(\S+)',m[2]):
                if 1<=int(k)<=len(X[int(m[1])]):E[X[int(m[1])][int(k)-1]]=a
    O={}
    for b,a in E.items():
        if a in('?','x'):O[b]=(0,a,0);continue
        m=re.match(r'^(\d+)(?:-\d+)?([a-zA-Z]?)(u?)([a-zA-Z]?)([123])?$',a)
        if m:t=(m[2]+m[4]).replace('u','') or '-';O[b]=(int(m[1]),t[0],int(m[5] or 2))
    return O
if 'cv' in ARG:
    blk=(np.floor(C[:,0]/350).astype(int)*7919+np.floor(C[:,1]/350).astype(int)*104729)%5;p1=np.zeros(len(g));p2=p1.copy()
    def job(k):
        a=tag[blk[tag]!=k];q=tag[blk[tag]==k]
        for B_,p in((base,p1),(base2,p2)):m=lgb.train(pc_,lgb.Dataset(np.c_[B_[a],nbf(a,a,1)],cidx(f[a])),NR);p[q]=pick(smooth(lim(m.predict(np.c_[B_[q],nbf(q,a,0)]),q),q,0))
    with ThreadPoolExecutor(3) as ex:list(ex.map(job,range(5)))
    T_=tag[has[tag]]
    for nm,p in(('köhnə',p1),('küçə ilə',p2)):
        for s,mm in(('küçədən görünən',T_),('A>250, 3+',T_[(A[T_]>250)&(f[T_]>=3)]),('5',T_[f[T_]==5]),('9',T_[f[T_]==9]),('1-2',T_[f[T_]<3])):e=abs(p[mm]-f[mm]);print(nm,s,len(mm),'dəqiq %.0f%%'%(100*(e<.5).mean()),'±1 %.0f%%'%(100*(e<1.5).mean()),'səhv %.2f'%e.mean())
if 'yaz' in ARG or 'yoxla' in ARG:
    E=eyes();fg=f.astype(float).copy();wt=np.ones(len(g));kb={}
    kn=[(b,E[b],int(f[best[b]])) for b in E if ok[b] and f[best[b]]>0]
    for c in(1,2,3):
        q=np.array([(e[0],k) for b,e,k in kn if e[2]==c]);
        if len(q):e=abs(q[:,0]-q[:,1]);print('nəzarət əminlik',c,'n',len(q),'dəqiq %.0f%%'%(100*(e<.5).mean()),'±1 %.0f%%'%(100*(e<1.5).mean()),'orta səhv %.2f'%e.mean(),'meyl %.2f'%(q[:,0]-q[:,1]).mean())
    print('nəzarət ?',sum(e[1]=='?' for b,e,k in kn),'x',sum(e[1]=='x' for b,e,k in kn),'cəmi oxunan',len(E),collections.Counter(e[1] for e in E.values()).most_common())
if 'yaz' in ARG:
    for b,(F,t_,c) in E.items():
        if ok[b] and f[best[b]]==0 and F>0 and c<=2:fg[best[b]]=min(F,40);wt[best[b]]=.7 if c==1 else .4
    f0=f.copy();f=fg;tag=np.where(f>0)[0];u=np.unique(best[ok]);un=u[f0[u]==0];m=lgb.train(dict(pc_,num_threads=3),lgb.Dataset(np.c_[base2[tag],nbf(tag,tag,1)],cidx(f[tag]),weight=wt[tag]),NR);PR=lim(smooth(lim(m.predict(np.c_[base2[un],nbf(un,tag,0)]),un),un,0),un);fp=f0.copy().astype(float);fp[un]=pick(PR);np.savez('/home/user/baku/ejderha/build/mertebe.npz',fp=fp,cf=np.ones(len(g)),known=f0>0);np.savez(S+'mly/kuce_h.npz',h=SF[:,0],w=SF[:,1],lo=SF[:,7]);print('yazıldı',len(un))
