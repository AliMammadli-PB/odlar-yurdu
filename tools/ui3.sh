cd /home/user/baku
(T=d timeout 100 node tools/ui3.js 2>&1|grep -v FAILED)& (T=r timeout 100 node tools/ui3.js 2>&1|grep -v FAILED)& (T=mob MOB=1 W=390 H=800 timeout 100 node tools/ui3.js 2>&1|grep -v FAILED)& wait
bash tools/sheet.sh d1 d2 d3 r1 r2 r3 r4; cd /tmp/odlar/shot; python3 -c "
from PIL import Image
o=Image.new('RGB',(1560,800))
for i in range(4):o.paste(Image.open(f'm{i}.png').convert('RGB'),(i*390,0))
o.save('mm.png')"
