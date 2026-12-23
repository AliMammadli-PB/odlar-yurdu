from t import *
import m_klassik as K
V=dict(ismailiyye=[(205,6,62,.5),(150,25,75,.5)],filarmoniya=[(-80,8,85,.5),(35+100,22,95,.45)],opera=[(20,6,62,.5),(60,28,80,.5)],nizami=[(15,6,80,.4),(-30,22,80,.45)],tezepir=[(80,6,70,.5),(130,28,75,.5)],vagzal=[(25,5,75,.4,dict(tar=A(1073-1396,20,-1505-196))),(60,28,130,.4)],kukla=[(20,8,52,.5),(200,25,60,.5)])
from PIL import Image
for k in sys.argv[1:]:run('m_klassik',k,V[k],k,cols=2,rays=20)
I=[Image.open(f'png/{k}.png') for k in sys.argv[1:]];S=Image.new('RGB',(1600,600*len(I)))
for i,x in enumerate(I):S.paste(x,(0,600*i))
S.resize((1300,int(487.5*len(I)))).save('png/kl.png')
