import json,os
from PIL import Image,ImageDraw,ImageFont
J=json.load(open('/home/user/baku/ejderha/build/abide.json'));Q=[q for q in J['items'] if os.path.exists(f"png/s_{q['n']}_0.png")];W,H=480,330;co=3;rw=(len(Q)+co-1)//co;S=Image.new('RGB',(co*(2*W+8),rw*(H+26)),(24,26,30));d=ImageDraw.Draw(S)
try:f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
except OSError:f=ImageFont.load_default()
for i,q in enumerate(Q):
    x=i%co*(2*W+8);y=i//co*(H+26);d.text((x+8,y+4),f"{q['n']}   {q['ni']//3:,} üçbucaq   {q['y1']-q['y0']:.0f} m",(235,235,235),f)
    for k in(0,1):S.paste(Image.open(f"png/s_{q['n']}_{k}.png").convert('RGB').resize((W,H),Image.LANCZOS),(x+k*W,y+26))
os.makedirs('/tmp/odlar/shot',exist_ok=True);S.save('/tmp/odlar/shot/abide.tmp.png');os.replace('/tmp/odlar/shot/abide.tmp.png','/tmp/odlar/shot/abide.png');print(S.size)
