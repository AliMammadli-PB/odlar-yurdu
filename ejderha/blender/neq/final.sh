#!/bin/bash
# contact sheet from the exported binary: LOD0 front 3/4 (big), LOD0 rear 3/4 and LOD1 (small)
cd /home/user/baku/ejderha/blender/neq; A="sedan hatch suv jiquli taxi bus van truck tanker ferry yacht sail tour tug fisher crane"; O=/home/user/baku/ejderha/blender/neq/shot
ZM=1.45 WH=480x300 SPP=14 COLS=4 ../venv/bin/python many.py $O/f0.png 0 36 14 $A
ZM=1.45 WH=240x160 SPP=10 COLS=8 ../venv/bin/python many.py $O/f1.png 0 215 22 $A
ZM=1.45 WH=240x160 SPP=10 COLS=8 ../venv/bin/python many.py $O/f2.png 1 36 14 $A
../venv/bin/python - <<'P'
from PIL import Image,ImageDraw
a=[Image.open(f'shot/f{k}.png') for k in range(3)];W=1920;S=Image.new('RGB',(W,sum(q.size[1] for q in a)+36),(20,20,22));y=0;d=ImageDraw.Draw(S)
for q,t in zip(a,('neq.bin LOD0 front','LOD0 rear','LOD1')): d.text((6,y),t,fill=(230,230,230));y+=12;S.paste(q,(0,y));y+=q.size[1]
S.save('/tmp/odlar/shot/neq.png');print('done',S.size)
P
