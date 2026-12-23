# exe üçün oyun qovluğu: index.html + data/
import os,shutil,subprocess,glob,zlib
os.chdir(os.path.dirname(os.path.abspath(__file__)));rd=lambda p:open(p,encoding='utf8').read();O='exe/oyun/';D=O+'data/'
os.makedirs(D+'fasad',exist_ok=True)
h=rd('src/index.html');src='\n'.join(rd(f'src/{f}.js') for f in['core','dragon','ocean','nishan','fasad','land','tabela','uzaq','fx','yix','abide','neq','mahni','audio','net','coop','ayar','main'])
src="(()=>{'use strict';\n"+src+"\n})();"
# böyütmə üçün tekstura meyli: üç.js-in istifadə olunmayan toneMappingExposure dəyişəni bütün materiallara mip bias kimi çatır
T3=rd('build/three2.iife.js');a3='"#define texture2D texture","#define textureCube texture"';assert T3.count(a3)==1
T3=T3.replace(a3,'"uniform highp float toneMappingExposure;\\nhighp vec4 mbT(highp sampler2D s,highp vec2 u){return texture(s,u,toneMappingExposure);}highp vec4 mbT(highp sampler2D s,highp vec2 u,highp float b){return texture(s,u,b+toneMappingExposure);}","#define texture2D mbT","#define textureCube texture"')
open(O+'three.js','w').write(T3+';window.T=T;');shutil.copy('build/rapier.iife.js',O+'rapier.js');shutil.copy('exe/vendor/net-lib.js',O+'net-lib.js');open(O+'oyun.js','w',encoding='utf8').write(src)
i=h.index('<script>');h=h[:i]+f'''<script src="three.js"></script><script src="rapier.js"></script><script src="net-lib.js"></script>
<script>const DRAGON_H={rd('build/dragon.json')},DRAGON_B='data/dragon.bin',LITE_H={rd('build/lite.json')},LITE_B='data/lite.bin',CITY_H={rd('build/city.json')},CITY_B='data/city.bin';</script><script src="oyun.js"></script></body></html>'''
open(O+'index.html','w',encoding='utf8').write(h)
for f in['dragon.bin','lite.bin','city.bin','dragon.json','lite.json','city.json','neq.bin','neq.json','abide.bin','abide.json','tabela.json','uzaq.bin','peyk.webp','peyk2.webp','ndvi.webp']:
    if os.path.exists('build/'+f):shutil.copy('build/'+f,D+f)
for f in['neq.bin','abide.bin']:# böyük modellər: xam deflate, oyunda açılır
    c=zlib.compressobj(9,zlib.DEFLATED,-15);open(D+f,'wb').write(c.compress(open('build/'+f,'rb').read())+c.flush())
os.makedirs(D+'musiqi',exist_ok=True)
for f in glob.glob(D+'musiqi/*')+glob.glob(D+'musiqi.ogg'):os.remove(f)
for f in glob.glob('build/musiqi/*.ogg'):shutil.copy(f,D+'musiqi/')
for f in glob.glob('build/fasad/*.webp'):shutil.copy(f,D+'fasad/')
print('oyun',sum(os.path.getsize(os.path.join(r,f)) for r,_,F in os.walk(O) for f in F)/1e6,'MB')
