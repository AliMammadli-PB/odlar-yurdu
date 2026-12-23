# baxış vərəqi: hər bina üçün 2 ən aydın görünüş; qırmızı xətt = hədəf binanın eni
import json,sys,numpy as np,os,collections
from PIL import Image,ImageDraw,ImageFont
os.chdir('/home/user/baku');H=np.load('ejderha/build/bina.npz')
def views():
    V=collections.defaultdict(list)
    for q in map(json.loads,open('raw/mly/kes2.jsonl')):
        if 'x' in q:continue
        px=max(1,(q['x1']-q['x0'])*q['w']);q['q']=q['sc']*min(1,(q['sh']/14))**1.2*min(1,max(q['lu']-25,1)/45)*min(1,px/170)**.5;V[q['b']].append(q)
    SG={}
    import glob
    for f in glob.glob('raw/mly/seg_*.jsonl'):
        for l in open(f):
            try:g=json.loads(l);SG[tuple(g['k'])]=g
            except ValueError:pass
    for b in V:
        for q in V[b]:
            g=SG.get((b,q['o']))
            if g:q['g']=g;q['q']*=(.12+g['bl'])*(1-.6*g['tr'])*(1-.7*g['ve'])*(1+.8*g['ts'])*2.2
            else:q['q']*=.8
    for b in V:V[b].sort(key=lambda q:-q['q'])
    return V
FN=ImageFont.load_default(size=17)
_src=open('tools/yukle2.py').read();_i=_src.index("def wall(");_j=_src.index("def cut(");import sys as _s;_s.path.insert(0,'/home/user/baku/tools');from proj import *
exec(_src[_i:_j]);NR=33;HD=np.load('raw/mly/hedef.npz');HT=np.maximum(np.maximum(H['h']*1.1,HD['HG']),np.where(HD['A']>200,17,13));z={k:np.load('raw/mly/gor.npz')[k] for k in('P','R','f','w','h')};s2=np.load('raw/mly/sec2.npz');s2={k:s2[k] for k in s2.files};KEY={(int(b),int(i)):j for j,(b,i) in enumerate(zip(s2['b'],s2['im']))}
def geo(q):   # kəsimin içində: yer xətti və metr xətkeşi (0-1 paylarla)
    j=KEY.get((q['b'],q['i']));w0,h0=z['w'][q['i']],z['h'][q['i']];W=int(min(2048,w0)) if w0>=h0 else int(round(min(2048,h0)*w0/h0));C=Cam(z,q['i'],W);Hi=int(round(W*h0/w0));b=q['b'];r=D.R[b][0];l,h=s2['c0'][j]/NR*W-W/NR*.8,(s2['c1'][j]+1)/NR*W+W/NR*.8;v=wall(C,r,W,Hi,l,h)
    a,e,nr,co=v;L=np.hypot(*(e-a));d=(e-a)/L;u=np.linspace(0,L,161);p=a+d*u[:,None];x,y,qq=C.px(p[:,0],p[:,1],np.full(161,C.g+2));ok=(qq>2)&(x>l)&(x<h);g=float(D.h(*p[ok].mean(0)));X,Y,Q=C.px(np.r_[p[ok][[0,-1],0],p[ok][[0,-1],0]],np.r_[p[ok][[0,-1],1],p[ok][[0,-1],1]],[g-1.5]*2+[g+HT[b]*1.2+4]*2)
    x0,x1=max(0,X.min()),min(W,X.max());y0,y1=max(0,Y.min()),min(Hi,Y.max());mx=max((x1-x0)*.22+40,(max((y1-y0)*.95,520)-(x1-x0))/2)
    if x1-x0>1.6*(y1-y0):c=(x0+x1)/2;x0,x1=c-.8*(y1-y0),c+.8*(y1-y0)
    y0=max(0,min(y0,y1-360));bx=[int(v) for v in(max(0,x0-mx),y0,min(W,x1+mx),y1)];n=(bx[2]-bx[0],bx[3]-bx[1])
    if abs(n[0]-q['w'])>3 or abs(n[1]-q['h'])>3:return None
    P0,P1=p[ok][0],p[ok][-1];f=lambda xx,yy:((xx-bx[0])/n[0],(yy-bx[1])/n[1]);gx,gy,_=C.px([P0[0],P1[0]],[P0[1],P1[1]],[float(D.h(*P0)),float(D.h(*P1))]);R=[]
    for pp in(P0,P1):
        gg=float(D.h(*pp));hs=np.arange(0,73,3.);tx,ty,_=C.px(np.full(25,pp[0]),np.full(25,pp[1]),gg+hs);R.append([f(a_,b_) for a_,b_ in zip(tx,ty)])
    return [f(gx[0],gy[0]),f(gx[1],gy[1])],R
def sheet(bs,V,out,nx=5,ny=4,W=1560,Hh=1240,two=True,show=False):
    S=Image.new('RGB',(W,Hh),(20,20,20));cw,ch=W//nx,Hh//ny;d=ImageDraw.Draw(S)
    for k,b in enumerate(bs):
        x,y=k%nx*cw,k//nx*ch;v=V[b][:2 if two else 1];w=(cw-6)//(2 if two else 1)
        for j,q in enumerate(v):
            c=Image.open(f"raw/mly/w/{b}_{q['o']}.jpg");s=min(w-2,1e9)/c.width;s=min(s,(ch-24)/c.height);c=c.resize((max(1,int(c.width*s)),max(1,int(c.height*s))),Image.LANCZOS);px=x+j*w+2;S.paste(c,(px,y+20));G=geo(q)
            if G:
                T_=Image.new('RGBA',c.size,(0,0,0,0));e=ImageDraw.Draw(T_);w_,h_=c.size;f_=lambda p:(p[0]*w_,p[1]*h_);e.line([f_(G[0][0]),f_(G[0][1])],fill=(255,30,30,255),width=3)
                for si,rl in enumerate(G[1]):
                    m=[f_(p) for p in rl];e.line([m[0],m[-1]],fill=(255,30,30,150),width=1);sg=1 if m[0][0]<f_(G[1][1-si][0])[0] else -1
                    for ti,(a_,b_) in enumerate(m):
                        if ti:big=ti%5==0;e.line([(a_,b_),(a_-sg*(11 if big else 5),b_)],fill=(255,230,0,255) if big else (255,60,60,255),width=2 if big else 1)
                S.paste(T_,(px,y+20),T_)
        d.text((x+3,y),f"{k+1}"+(f"  b{b} F{H['f'][b]}{'*' if H['kn'][b] else ''} t{H['ly'][b]}" if show else ''),fill=(255,255,0),font=FN);d.rectangle([x,y,x+cw-1,y+ch-1],outline=(90,90,90))
    S.save(out,quality=88)
if __name__=='__main__':
    V=views();b=sorted(V);print(len(b));r=np.random.default_rng(int(sys.argv[1]));b=[int(i) for i in r.choice([i for i in b if V[i][0]['q']>.05],20,False)];sheet(b,V,'/tmp/odlar/mly/sh.jpg',show='s' in sys.argv);print(b)
