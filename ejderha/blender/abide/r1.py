from t import *
if 'q' in sys.argv[1]:run('m_icheri','qiz',[(20,4,62,.45),(110,12,60,.45),(-70,3,45,.3),(150,45,60,.5)],'qiz',ctx=90)
T=lambda x,y,z:A(x-1396,y,z-196)
import m_icheri as I
if 'w' in sys.argv[1]:
    m=I.qala();print(m.hide)
    look(m,[(180,6,45,.5,dict(tar=T(-78,18,-297))),(200,25,140,.5,dict(tar=T(-130,18,-280))),(-100,8,60,.5,dict(tar=T(-415,20,150))),(-60,35,330,.5,dict(tar=T(-380,20,100)))],'png/qala.png',ctx=420)
if 's' in sys.argv[1]:run('m_icheri','saray',[(25,14,95,.4),(215,28,95,.4),(-40,35,110,.4),(95,10,70,.4,dict(tar=T(-300,36,5)))],'saray',ctx=0)
if 'c' in sys.argv[1]:
    a=I.siniq();b=I.cume();a.merge(b);a.hide+=b.hide;look(a,[(30,8,60,.5),(200,8,60,.5,dict(tar=T(-132,22,78))),(-30,20,45,.5,dict(tar=T(-199,24,70))),(60,35,70,.5,dict(tar=T(-132,20,78)))],'png/mescid.png',ctx=70)
