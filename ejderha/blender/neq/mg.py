import sys;from PIL import Image
a=[Image.open(f'/home/user/baku/ejderha/blender/neq/shot/{n}.png') for n in sys.argv[1:]];S=Image.new('RGB',(max(q.size[0] for q in a),sum(q.size[1] for q in a)));y=0
for q in a:S.paste(q,(0,y));y+=q.size[1]
S.save('/home/user/baku/ejderha/blender/neq/shot/m.png')
