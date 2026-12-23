from t import *
from PIL import Image
V=dict(kristal=[(0,5,190,.5),(40,28,190,.45)],xalca=[(5,8,105,.45),(-140,28,120,.4)],denizmall=[(-20,8,150,.4),(30,32,170,.4)],tv=[(0,-4,330,.55),(60,12,130,.62)],venesiya=[(-90,25,95,.3),(20,50,130,.3)],funikulyor=[(60,18,260,.4),(110,30,120,.1)],sehidler=[(20,4,30,.5),(200,30,45,.4)],xz=[(80,8,60,.5,dict(tar=A(-85-1396,18,712-196))),(-100,10,60,.5,dict(tar=A(-198-1396,18,690-196)))],kz=[(0,6,60,.5,dict(tar=A(1105-1396,14,2505-196))),(20,25,60,.5,dict(tar=A(1105-1396,22,2490-196)))],tz=[(20,5,60,.6,dict(tar=A(-1174.5-1396,161+195,1615-196))),(30,12,70,.6,dict(tar=A(-1174.5-1396,175,1615-196)))],dz=[(-20,6,80,.5,dict(tar=A(17-1396,18,930-196))),(60,50,110,.5)],ritz=[(20,12,170,.6),(-150,18,200,.45)],fs=[(120,12,45,.5,dict(tar=A(-349-1396,20,649-196))),(-20,14,45,.5,dict(tar=A(-725-1396,100,840-196)))],kukla=[(20,8,52,.5),(200,25,60,.5)],vagzal=[(25,5,75,.4,dict(tar=A(1073-1396,20,-1505-196))),(60,28,130,.4)])
for k in sys.argv[1:]:
    mod='m_muasir' if k=='ritz' else 'm_klassik' if k in('kukla','vagzal') else 'm_yeni'
    try:q=run(mod,dict(xz='xalca',kz='kristal',tz='tv',dz='denizmall',fs='funikulyor').get(k,k),V[k],k,cols=2,rays=16);print({a:b for a,b in q.info.items()})
    except Exception as e:
        import traceback;traceback.print_exc()
I=[Image.open(f'png/{k}.png') for k in sys.argv[1:] if os.path.exists(f'png/{k}.png')];S=Image.new('RGB',(1600,600*len(I)))
for i,x in enumerate(I):S.paste(x,(0,600*i))
S.resize((1300,int(487.5*len(I)))).save('png/yeni.png')
