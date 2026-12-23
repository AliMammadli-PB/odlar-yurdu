# göz + model + ölçü birləşməsi: nəzarət binalarında yoxla, sonra hamısına tətbiq et -> scratchpad/mly/son.pkl
import sys;ARG3=sys.argv[:];sys.argv=['x']
exec(open('/home/user/baku/tools/tip2.py').read().split("if 'cv' in ARG:")[0]);from sklearn.linear_model import Ridge,HuberRegressor
E=eyes();cb=[b for b in E if ok[b]]
if not os.path.exists(S+'mly/oof.npy') or 'yeni' in ARG3:
    blk=(np.floor(C[:,0]/350).astype(int)*7919+np.floor(C[:,1]/350).astype(int)*104729)%5;pe=np.full(len(g),np.nan)
    allq=np.unique([best[b] for b in cb])
    def job(k):
        a=tag[blk[tag]!=k];q=allq[blk[allq]==k];m=lgb.train(pc_,lgb.Dataset(np.c_[base2[a],nbf(a,a,1)],cidx(f[a])),NR);P=lim(m.predict(np.c_[base2[q],nbf(q,a,0)]),q);pe[q]=np.exp(P@np.log(BN))
    with ThreadPoolExecutor(3) as ex:list(ex.map(job,range(5)))
    np.save(S+'mly/oof.npy',pe)
pe=np.load(S+'mly/oof.npy')
def ft(b):
    i=best[b];F,t_,c=E[b];hg=np.nan_to_num(h[i]);sh=SF[i,0];m=pe[i];e=max(F,1);l=np.log
    return [l(e),l(m),l(max(hg,2.5)/3.1),l(np.clip(sh,2.5,90)/3.1) if np.isfinite(sh) else l(m),float(np.isfinite(sh)),float(c==1)*(l(e)-l(m)),float(c==3)*(l(e)-l(m)),max(0,l(max(hg,2.5)/3.1)-l(e)),float(t_ in 'di')*(l(e)-l(m)),l(max(A[i],20))]
use=[b for b in cb if E[b][0]>0 and np.isfinite(pe[best[b]])];kc=np.array([b for b in use if f[best[b]]>0]);X=np.array([ft(b) for b in kc]);y=np.log(np.array([f[best[b]] for b in kc],float));r=np.random.default_rng(1).permutation(len(kc))%8
def snap(v):v=np.exp(v);return np.maximum(1,np.round(v))
def rep(n,p):e=abs(p-np.exp(y).round());print(f'{n:14s} dəqiq {100*(e<.5).mean():.0f}% ±1 {100*(e<1.5).mean():.0f}% ±2 {100*(e<2.5).mean():.0f}% səhv {e.mean():.2f}')
rep('göz',np.exp(X[:,0]));rep('model',snap(X[:,1]));rep('orta',snap((X[:,0]+X[:,1])/2))
P_=np.zeros(len(kc));
for q in range(8):a=r!=q;P_[~a]=HuberRegressor(alpha=3,epsilon=1.2,max_iter=500).fit(X[a],y[a]).predict(X[~a])
rep('birləşmə',snap(P_));
# qayda: alçaqda göz, ortada razılaşma, hündürdə model+peyk
def rule(b,e,lm):   # nəzarətdə (naməlum paylanmaya çəkili) seçilib: <=6 göz, 7-12 orta, 13+ əsasən göz
    hg=float(np.nan_to_num(h[best[b]]));m=float(np.exp(lm))
    if e<=6:return e
    if e<=12:return round(np.sqrt(e*m))
    return round(e**.7*max(m,hg/3.2,1)**.3)
pr_=np.array([rule(b,E[b][0],np.log(pe[best[b]])) for b in kc],float);rep('qayda',pr_)
lo=np.exp(y)<=6.5
def rl(n,p):e=abs(p-np.exp(y).round())[lo];print(f'  1-6 mərt. {n:8s} n={lo.sum()} dəqiq {100*(e<.5).mean():.0f}% ±1 {100*(e<1.5).mean():.0f}% səhv {e.mean():.2f}')
rl('göz',np.exp(X[:,0]));rl('model',snap(X[:,1]));rl('qayda',pr_)
print('n',len(kc))
if 'yaz' in ARG3:
    O={}
    F_=[rule(b,E[b][0],np.log(pe[best[b]])) for b in use]
    for b,F in zip(use,F_):
        k=int(f[best[b]]);t_,c=E[b][1],E[b][2]
        if k>0:O[b]=(k,t_ if c<=2 and abs(np.log(E[b][0]/k))<.6 else '-',c)
        else:O[b]=(int(F),t_ if c<=2 or t_ in 'dhHtsekc' else '-',c)
    for b in E:
        if E[b][1]=='x':O[b]=(0,'x',0)
    pickle.dump(O,open(S+'mly/son.pkl','wb'));q=[b for b in use if f[best[b]]==0];old=np.load('/tmp/odlar/bina_21.npz')['f'];d=np.array([abs(O[b][0]-old[b]) for b in q]);print('naməlum',len(q),'mərtəbəsi dəyişən',(d>0).sum(),'2+ dəyişən',(d>=2).sum());print(collections.Counter(O[b][0] for b in q).most_common(12))
