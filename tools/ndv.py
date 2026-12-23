# parkda qalan "xəyali" evlər: ölçülən hündürlük <3 m və üstü yaşıllıq -> scratchpad/mly/xeyal.npy
import sys;sys.argv=['x']
exec(open('/tmp/odlar/xn.py').read().split("hb=lambda")[0]);kj=lambda b:ok[b] and f[best[b]]==0
hb=np.where(ok,np.nan_to_num(h)[best],99);LY=np.load('/tmp/odlar/bina_21.npz')['ly'];c=[b for b in range(len(DD.R)) if hb[b]<3 and kj(b) and LY[b]!=31 and len(DD.R[b][0])>2];nv_={b:mean(nd,b) for b in c};g_=[b for b in c if nv_[b]>95];np.save('/tmp/odlar/mly/xeyal.npy',np.array(g_));np.save('/tmp/odlar/mly/hb.npy',hb)
ex=[b for b in E if E[b][1]=='x' and kj(b) and (hb[b]<5.5 or mean(nd,b)>110)];np.save('/tmp/odlar/mly/goz_x.npy',np.array(ex));print('h<3:',len(c),'yaşıl:',len(g_),'gözlə x:',len(ex));Ag=np.array([A[best[b]] for b in g_]);print('sahə',np.percentile(Ag,[10,50,90]).round())
import collections;print(collections.Counter((int(DD.ctr[b][0]//1000),int(DD.ctr[b][1]//1000)) for b in g_).most_common(12))
# qonşularının çoxu xəyal olan alçaq evlər də xəyaldır (eyni sökülmüş məhəllə)
from scipy.spatial import cKDTree as _T
gs=set(g_);kd1=_T(DD.ctr);cs=set(c)
for _ in range(4):
    add=[]
    for b in c:
        if b in gs:continue
        n=[j for j in kd1.query_ball_point(DD.ctr[b],55) if j!=b]
        if len(n)>=4 and sum(j in gs for j in n)>=.6*len(n):add.append(b)
    gs|=set(add);print('əlavə',len(add))
    if not add:break
np.save('/tmp/odlar/mly/xeyal.npy',np.array(sorted(gs)));print('cəmi xəyal',len(gs))
