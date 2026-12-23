# «Bakı axşamı»: oyun üçün yazılmış orijinal vals (60-cı illər estrada ruhunda). MIDI -> FluidSynth -> ogg
import struct,random,subprocess,sys
random.seed(7);TPQ=480;BPM=100;ev=[]
def on(ch,t,n,v,d,h=.012):
    t0=max(0,t+random.gauss(0,h));ev.append((t0,1,bytes([0x90|ch,n,max(1,min(127,int(v+random.gauss(0,3))))])));ev.append((t0+d,0,bytes([0x80|ch,n,0])))
def cc(ch,t,c,v):ev.append((t,-1,bytes([0xB0|ch,c,max(0,min(127,int(v)))])))
def pg(ch,p,vol,pan,rev,cho=0):
    ev.append((0,-2,bytes([0xC0|ch,p])))
    for c,v in((7,vol),(10,pan),(91,rev),(93,cho)):ev.append((0,-1,bytes([0xB0|ch,c,v])))
PNO,GTR,BAS,STR,ACC,CLA,VLN,VIB,CEL,DR=0,1,2,3,4,5,6,7,8,9
pg(PNO,0,84,54,62);pg(GTR,24,80,84,50);pg(BAS,32,96,62,20);pg(STR,48,70,64,80,20);pg(ACC,21,86,58,56,24);pg(CLA,71,92,74,66);pg(VLN,40,84,46,76);pg(VIB,11,66,90,80);pg(CEL,42,74,40,60);pg(DR,40,74,64,40)
C={'Am':(45,[57,60,64]),'Am/G':(43,[57,60,64]),'Dm/F':(41,[57,62,65]),'Dm':(38,[57,62,65]),'G7':(43,[59,62,65]),'C':(36,[55,60,64]),'Cj':(36,[55,59,64]),'F':(41,[57,60,65]),'Bo':(47,[57,62,65]),'E7':(40,[56,62,64]),'G':(43,[55,59,62]),'Em':(40,[55,59,64]),'C7':(36,[58,60,64]),'Fm':(41,[56,60,65]),'C/E':(40,[55,60,64]),'A7':(45,[55,61,64]),'E7s':(40,[57,59,64])}
HA='Am Am/G Dm/F Dm G7 G7 Cj C F Dm Bo E7 Am F E7 Am'.split();HB='F G Em Am Dm G7 C C7 F Fm C/E A7 Dm E7 Am E7'.split()
A=[[(76,1.5),(74,.5),(72,1)],[(71,1),(72,1),(69,1)],[(77,2),(76,.5),(74,.5)],[(69,3)],[(74,1.5),(72,.5),(71,1)],[(69,1),(71,1),(67,1)],[(76,2),(74,.5),(72,.5)],[(67,3)],[(69,1),(72,1),(77,1)],[(81,1.5),(79,.5),(77,1)],[(77,1),(76,.5),(74,.5),(71,1)],[(76,2),(68,1)],[(69,1),(71,.5),(72,.5),(76,1)],[(74,1.5),(72,.5),(69,1)],[(71,1),(72,.5),(71,.5),(68,1)],[(69,3)]]
B=[[(72,.5),(77,.5),(81,2)],[(79,1.5),(77,.5),(74,1)],[(71,.5),(76,.5),(79,2)],[(76,1.5),(74,.5),(72,1)],[(74,.5),(77,.5),(81,1),(84,1)],[(83,1.5),(81,.5),(79,1)],[(76,3)],[(79,1),(82,1),(81,1)],[(81,2),(84,1)],[(80,2),(79,.5),(77,.5)],[(79,1.5),(76,.5),(72,1)],[(73,1),(76,1),(79,1)],[(77,1.5),(76,.5),(74,1)],[(76,1),(74,.5),(71,.5),(68,1)],[(69,2),(72,.5),(71,.5)],[(76,3)]]
SC=[57,59,60,62,64,65,67,69,71,72,74,76,77,79,81,83,84,86,88]
def up(n):
    for s in SC:
        if s>n:return s
    return n+2
def mel(ch,t,M,v,tr=0,orn=.55,leg=1.02):
    for b,bar in enumerate(M):
        x=t+b*3
        for i,(n,d) in enumerate(bar):
            n+=tr;p=1+.10*(1 if i==0 else 0)+.12*(b%8 in(2,3,4))
            if d>=1.5 and random.random()<orn: # muğam bəzəyi: nota ətrafında sürətli dönmə
                u=up(n);on(ch,x,n,v*p*.9,.10,.004);on(ch,x+.10,u,v*p*.8,.10,.004);on(ch,x+.20,n,v*p,d*leg-.2,.004)
            else:on(ch,x,n,v*p,d*leg)
            if d>=2:
                for q in range(int(d*8)):cc(ch,x+.6+q/8,1,min(70,q*9))
                cc(ch,x+d,1,0)
            x+=d
def comp(t,H,k=1,gt=1,pn=1,ba=1,dr=1,st=1):
    for b,h in enumerate(H):
        x=t+b*3;ro,ch=C[h]
        if ba:
            on(BAS,x,ro if ro>=36 else ro+12,78*k,1.5)
            if b%2:on(BAS,x+2,(ro+7 if ro<43 else ro-5),58*k,.8)
        if gt:
            for q,vv in((1,56),(2,50)):
                for i,n in enumerate(ch):on(GTR,x+q+i*.018,n,vv*k,.75)
            if b%4==3:
                for i,n in enumerate([ch[2],ch[1]]):on(GTR,x+2.5+i*.25,n+0,44*k,.4)
        if pn:
            if b%2==0:
                for i,n in enumerate([ro+12,ch[0],ch[1],ch[2],ch[1]+12,ch[2]]):on(PNO,x+i*.5,n,(40+4*(i%3))*k,1.1)
            else:
                for n in ch:on(PNO,x+1,n+0,38*k,.7)
                for n in ch:on(PNO,x+2,n+0,34*k,.7)
        if dr:
            on(DR,x,36,46*k,.2);on(DR,x+1,38,34*k,.2);on(DR,x+2,38,29*k,.2);on(DR,x+2.5,42,18*k,.1);on(DR,x+1,42,22*k,.1)
        if st:
            for n in ch:on(STR,x,n+12 if n<62 else n,42*k*st,3.05,.02)
            cc(STR,x,11,84+18*(b%4)/3)
def end(bars):return bars*3
t=0
# giriş: piano və vibrafon
IN='Am F Dm E7 Am F Bo E7'.split();comp(t,IN,.85,gt=0,dr=0,ba=0,st=.8)
for b,(n1,n2) in enumerate([(76,81),(77,81),(74,81),(76,80),(76,84),(81,84),(77,83),(76,80)]):on(VIB,t+b*3+1,n1,50,2);on(VIB,t+b*3+2,n2,46,2)
mel(VLN,t+12,[[(64,1),(69,1),(72,1)],[(77,2),(76,1)],[(74,1.5),(72,.5),(71,1)],[(68,2),(71,1)]],52)
t+=end(8);comp(t,HA,.92,st=.55);mel(ACC,t,A,70)
t+=end(16);comp(t,HA,1,st=.9);mel(CLA,t,A,72,0,.7)
CT=[[(60,3)],[(59,3)],[(57,1),(62,2)],[(65,3)],[(62,3)],[(59,2),(62,1)],[(60,3)],[(64,3)],[(60,3)],[(65,2),(62,1)],[(62,3)],[(59,3)],[(60,3)],[(57,3)],[(59,2),(56,1)],[(57,3)]]
mel(CEL,t,CT,56,0,0)
t+=end(16);comp(t,HB,1.08,st=1.25);mel(VLN,t,B,80,0,.35);mel(ACC,t,[[(n-12,d)for n,d in b]for b in B],48,0,.1)
t+=end(16);comp(t,HA,.95,st=.8);mel(ACC,t,A,72,0,.75)
for b in range(16):
    c=C[HA[b]][1]
    if b%4==3:
        for i,n in enumerate([c[0]+12,c[1]+12,c[2]+12,c[1]+24]):on(VIB,t+b*3+1+i*.5,n,46,1.4)
mel(VLN,t+24,[[(n+0,d)for n,d in b]for b in[[(81,3)],[(77,2),(81,1)],[(83,3)],[(80,3)],[(81,3)],[(81,1),(77,2)],[(80,2),(83,1)],[(81,3)]]],46,0,0)
# solo piano
t+=end(16);SO='F G Em Am Dm E7 Am E7'.split();comp(t,SO,.8,gt=0,dr=1,st=.6)
r=[[(81,.5),(84,.5),(88,1),(84,1)],[(83,.5),(86,.5),(83,1),(79,1)],[(79,.5),(83,.5),(88,1.5),(86,.5)],[(84,1.5),(83,.5),(81,1)],[(77,.5),(81,.5),(86,1),(84,1)],[(83,.5),(80,.5),(76,1),(80,1)],[(81,2),(84,.5),(83,.5)],[(80,3)]]
mel(PNO,t,r,74,0,.4);mel(PNO,t,[[(n-12,d)for n,d in b]for b in r],50,0,0)
t+=end(8);comp(t,HB,1.1,st=1.35);mel(VLN,t,B,84,0,.4);mel(CLA,t,[[(n-12,d)for n,d in b]for b in B],66,0,.2);mel(VLN,t,[[(n-12,d)for n,d in b]for b in B],58,0,.0)
t+=end(16);comp(t,HA,.9,st=.9);mel(CLA,t,A[:8],66,0,.7);mel(ACC,t+24,A[8:],72,0,.8)
t+=end(16);CO='F Dm Am E7s F Dm Am Am'.split();comp(t,CO,.75,dr=0,st=.9)
mel(ACC,t,[[(69,1),(72,1),(77,1)],[(76,2),(74,1)],[(72,3)],[(71,2),(68,1)],[(69,3)]],58);mel(VLN,t+12,[[(77,3)],[(74,2),(77,1)],[(76,3)],[(81,3)]],44,0,0)
for i,n in enumerate([57,64,69,72,76,81,84,88]):on(PNO,t+21+i*.22,n,44,4)
T=t+end(8)+3
ev.sort(key=lambda e:(e[0],e[1]));tr=bytearray();tr+=b'\x00\xff\x51\x03'+int(60e6/BPM).to_bytes(3,'big');last=0
def vl(n):
    b=[n&127];n>>=7
    while n:b.append(n&127|128);n>>=7
    return bytes(b[::-1])
for x,_,d in ev:
    # rubato: ifadə sonlarında yüngül ləngimə
    k=round(x*TPQ);tr+=vl(max(0,k-last))+d;last=max(last,k)
tr+=vl(TPQ*6)+b'\xff\x2f\x00'
open('bax.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,TPQ)+b'MTrk'+struct.pack('>I',len(tr))+bytes(tr));print('uzunluq',T*60/BPM)
