# yol kənarındakı real obyektlərin lövhələri: Overture places -> build/tabela.json
import sys,os;sys.argv=['x'];src=open('/home/user/baku/tools/bina.py').read();exec(src.split('# tarixi mərkəz zonası')[0])
z=np.load(B+'bina.npz');ly,fl=z['ly'],z['f'];hid=set(b for q in json.load(open(B+'abide.json')).get('hide',[]) for b in ([q] if isinstance(q,int) else q)) if 'hide' in json.load(open(B+'abide.json')) else set()
aj=json.load(open(B+'abide.json'))
def walk(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in('hide','hid'):hid.update(int(q) for q in v)
            else:walk(v)
    elif isinstance(o,list):
        for v in o:walk(v)
walk(aj);print('gizli',len(hid))
OKC=re.compile('store$|restaurant|cafe|coffee|eatery|^bar$|lounge|market|pharmacy|^bank_|beauty|shopping|hotel|lodging|dental_clinic|gym|^hospital$|optic|travel_service|auto_dealer|electronics|fast_food|real_estate|specialty_school|dance_club|beverage|clinic|fitness|automotive|vision|printing|diagnostics|movie|bakery|college|high_school|middle_school')
def style(c):
    if re.search('pharm|clinic|dental|hospital|diagn|vision',c):return 0
    if re.search('bank|travel|real_est|college|school|print',c):return 1
    if re.search('food_and_bev|market|convenience|fast',c):return 2
    if re.search('restaurant|cafe|coffee|eatery|bar|lounge|bever|bakery|dance',c):return 3
    if re.search('beauty|flower|fashion|apparel|cosm',c):return 4
    if re.search('hotel|lodg',c):return 5
    if re.search('electr|auto|hardware|sport|gym|fit',c):return 6
    return 7
nm_=[(v or {}).get('primary') or '' for v in pt['names'].to_pylist()];nm_=np.array(nm_,object)[ins];pbr=0
rs_=[];rwid=[]
for l,c,w in ln:
    if c>7:continue
    d=np.arange(0,l.length+1,5.);q=shapely.get_coordinates(shapely.line_interpolate_point(l,d));rs_.append(q);rwid+= [(c,w)]*len(q)
rs_=np.concatenate(rs_);rk=cKDTree(rs_) if 'cKDTree' in globals() else __import__('scipy.spatial',fromlist=['x']).cKDTree(rs_)
def clean(n):
    n=re.sub(r'\s*[\(\[|/\\•–—:].*$','',n).strip();n=re.sub(r'\s+-\s+.*$','',n);n=re.sub(r'\b(MMC|LLC|ASC|QSC|OJSC|LTD|Ltd|Baku|Bakı|Azerbaijan|Azərbaycan)\b\.?','',n).strip(' ,.-"\'«»“”');n=re.sub(r'\s+',' ',n);return n
order=np.argsort(-pcf);slot=collections.defaultdict(list);out=[];seen=set()
for k in order:
    if not OKC.search(pcat[k]) or pcf[k]<.5:continue
    n=clean(nm_[k])
    if not 2<len(n)<=26 or not re.fullmatch(r"[\w\s&'’.,+\-!№]+",n) or re.search('[\u0600-\u06ff\u4e00-\u9fff\u0590-\u05ff\u10a0-\u10ff]',n):continue
    key=(n.lower(),round(pc[k][0]/60),round(pc[k][1]/60))
    if key in seen:continue
    p=pc[k];cand=pg.query(shapely.Point(p),'dwithin',distance=22);bst=None
    for i in cand:
        if i in hid or ly[i] in(15,31) or fl[i]<1:continue
        R_=D.R[i][0];m=len(R_);sa=np.sum(R_[:,0]*np.roll(R_[:,1],-1)-np.roll(R_[:,0],-1)*R_[:,1])
        for e in range(m):
            a,b_=R_[e],R_[(e+1)%m];d=b_-a;l=np.hypot(*d)
            if l<3.6:continue
            d=d/l;nr=np.array([d[1],-d[0]])*(1 if sa>0 else -1);u=np.clip((p-a)@d,1.6,l-1.6);ft=a+d*u;dr,ri=rk.query(ft+nr*2,k=1)
            if dr>34:continue
            v=rs_[ri]-ft;co=(v@nr)/(np.hypot(*v)+1e-6)
            if co<.35:continue
            sc=np.hypot(*(p-ft))*.8+dr*.6-co*4+(rwid[ri][0]>=7)*3+shapely.distance(P[i],shapely.Point(p))*.8
            if bst is None or sc<bst[0]:bst=(sc,i,e,u,l,a,d,nr)
    if not bst:continue
    _,i,e,u,l,a,d,nr=bst;put=None;S_=slot[(i,e)];SH=ly[i] in(1,2,7,8,14,17)
    if SH:  # vitrin gözlərinə otur
        bw=[3.3,3.2,3.1,3.5,3.0,3.2,3.2,3.3,3.4,1.5,3.0,4.8,3.0,3.4,4.2,3.4,3.2,3.0][ly[i]];nb=max(1,int(np.floor(l/bw+.35)));cw=l/nb;kk=min(nb,int(np.clip(np.ceil((.27*len(n)+.9)/cw-.15),1,3)));w=kk*cw-.3;js=sorted(range(nb-kk+1),key=lambda j:abs((j+kk/2)*cw-u))
        for j in js:
            c=(j+kk/2)*cw
            if abs(c-u)<28 and all(abs(c-c2)>(w+w2)/2+.1 for c2,w2,r in S_):put=(c,0);break
    else:w=min(l-.3,float(np.clip(.30*len(n)+1.1,2.4,7.2)))
    for row in range(0 if SH else 2 if fl[i]>1 else 1):
        for du in(0,.5,-.5,1,-1,2,-2,3,-3,4.5,-4.5,6,-6,8,-8,11,-11,15,-15,20,-20,26,-26):
            c=u+du
            if c-w/2<.1 or c+w/2>l-.1:continue
            if all(r!=row or abs(c-c2)>(w+w2)/2+.35 for c2,w2,r in S_):put=(c,row);break
        if put:break
    if not put:continue
    f0=a+d*put[0]+nr*4  # qarşısında başqa bina olmasın
    if any(q!=i and P[q].contains(shapely.Point(f0)) for q in pg.query(shapely.Point(f0))):continue
    S_.append((put[0],w,put[1]));seen.add(key);c=a+d*put[0];out.append([n,int(i),round(float(c[0]),2),round(float(c[1]),2),round(float(nr[0]),3),round(float(nr[1]),3),round(w,2),style(pcat[k])+8*put[1]])
json.dump(out,open(B+'tabela.json','w'),ensure_ascii=False,separators=(',',':'));print('lövhə',len(out),'bina',len({o[1] for o in out}),collections.Counter(o[7] for o in out));print([o[0] for o in out[::60]][:60]);print('fasad',collections.Counter(ly[o[1]] for o in out))
