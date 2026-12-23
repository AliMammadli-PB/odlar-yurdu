from view import *
import m_alov
ms=m_alov.build();m=Mesh('hamisi')
for x in ms:print(x.name,x.ntri(),x.nv,len(x.hide));m.merge(x);m.hide+=x.hide
t1=A(-879-1396,262,771-196);t2=A(-968-1396,250,686-196)
look(m,[(80,2,430,.5),(200,5,90,.5,dict(tar=t1)),(60,10,70,.5,dict(tar=t2)),(80,10,120,.5,dict(tar=A(-870-1396,112,720-196)))],'png/alov.png',ctx=250)
