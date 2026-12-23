import sys;from PIL import Image
o,c,*n=sys.argv[1:];c=int(c);I=[Image.open(f'/tmp/odlar/shot/{k}.png').convert('RGB') for k in n];w,h=I[0].size;r=(len(n)+c-1)//c;O=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(I):O.paste(m.resize((w,h)),((i%c)*w,(i//c)*h))
s=min(1,2000/O.width);O.resize((int(O.width*s),int(O.height*s))).save(f'/tmp/odlar/shot/{o}.png')
