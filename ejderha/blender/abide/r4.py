from t import *
a=sys.argv[1]
if 'c' in a:run('m_muasir','crescent',[(-20,4,330,.45),(45,20,330,.45)],'cres',cols=2,rays=16)
if 't' in a:run('m_muasir','citytower',[(0,4,330,.5),(70,20,300,.55)],'city',cols=2,rays=16,ctx=150)
if 'p' in a:run('m_muasir','portbaku',[(20,5,290,.45),(100,20,280,.45)],'port',cols=2,rays=16,ctx=200)
if 'm' in a:run('m_muasir','marriott',[(20,5,170,.45),(100,25,170,.45)],'marr',cols=2,rays=16,ctx=100)
if 'h' in a:run('m_muasir','hilton',[(90,8,190,.45),(20,25,190,.45)],'hil',cols=2,rays=16,ctx=100)
if 'f' in a:run('m_muasir','fourseasons',[(60,10,110,.45),(150,30,120,.45)],'four',cols=2,rays=16,ctx=100)
from PIL import Image
I=[Image.open(f'png/{n}.png') for n in('cres','city','port','marr','hil','four') if os.path.exists(f'png/{n}.png')]
S=Image.new('RGB',(1600,600*((len(I)+0))))
for i,x in enumerate(I):S.paste(x,(0,600*i))
S.resize((1200,450*len(I))).save('png/muasir.png')
