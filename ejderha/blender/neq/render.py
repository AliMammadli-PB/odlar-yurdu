# renders items straight from the exported binary (or a single .npz)
import bpy,numpy as np,json,math,sys
from mathutils import Vector
TINT=(.30,.02,.02)
def load(path,name,lod=0):
    if path.endswith('.npz'): d=np.load(path);return d['p'],d['n'],d['c'],d['i']
    J=json.load(open(path+'.json'));b=open(path+'.bin','rb').read();o=J['off'];it=[q for q in J['items'] if q['n']==name and q['lod']==lod][0];v,n=it['v0'],it['nv']
    p=np.frombuffer(b,'<f4',n*3,o['p']+v*12).reshape(-1,3);N=np.frombuffer(b,'i1',n*4,o['n']+v*4).reshape(-1,4);c=np.frombuffer(b,'u1',n*4,o['c']+v*4).reshape(-1,4);i=np.frombuffer(b,'<u4',it['ni'],o['i']+it['i0']*4).reshape(-1,3);return p,N,c,i
MATS={};BF=0
def mats(tint):
    out=[]
    spec={0:(.28,.0,1.),1:(.42,0,.15),2:(.04,.0,0),3:(.8,0,0),4:(.16,1.,0),5:(.05,0,.5),6:(.1,0,.6),7:(.06,0,0),8:(.6,0,0),9:(.75,0,0),10:(.3,0,0)}
    for k in range(11):
        m=bpy.data.materials.new(f'm{k}');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='col';src=a.outputs['Color']
        if k==0:
            x=nt.nodes.new('ShaderNodeVectorMath');x.operation='MULTIPLY';x.inputs[1].default_value=tint;nt.links.new(src,x.inputs[0]);src=x.outputs[0]
        nt.links.new(src,b.inputs['Base Color']);r,me,cc=spec[k];b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me;b.inputs['Coat Weight'].default_value=cc;b.inputs['Coat Roughness'].default_value=.03
        if BF:
            o=nt.nodes['Material Output'];mx=nt.nodes.new('ShaderNodeMixShader');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,0,1,1);em.inputs[1].default_value=1;gg=nt.nodes.new('ShaderNodeNewGeometry');nt.links.new(gg.outputs['Backfacing'],mx.inputs[0]);nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
        out.append(m)
    return out
def mesh(p,n,c,i,M,loc=(0,0,0),yaw=0):
    q=np.stack([p[:,0],-p[:,2],p[:,1]],1);N=n[:,:3]/127.;N=np.stack([N[:,0],-N[:,2],N[:,1]],1);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)
    me=bpy.data.meshes.new('m');me.from_pydata(q.tolist(),[],i.tolist())
    for m in M: me.materials.append(m)
    me.polygons.foreach_set('material_index',c[i[:,0],3].astype(np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(i),bool))
    a=me.color_attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([(c[:,:3]/255.)**2,np.ones((len(c),1))],1).astype('f4').ravel())
    me.validate();me.normals_split_custom_set_from_vertices(N.tolist())
    o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);o.location=(loc[0],-loc[2],loc[1]);o.rotation_euler=(0,0,yaw);return o
def scene(w,h,spp,ship=False,ground=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.samples=spp;s.cycles.use_denoising=True
    s.cycles.max_bounces=0 if BF else 3;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.05;s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes['Background'];g=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mr=nt.nodes.new('ShaderNodeMapRange')
    mr.inputs[1].default_value=-1;nt.links.new(g.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(.08,.08,.08,1);e[1].position=1;e[1].color=(.16,.33,.72,1)
    for p,c in((.485,(.12,.115,.11,1)),(.505,(.75,.78,.80,1)),(.60,(.45,.60,.85,1))): q=e.new(p);q.color=c
    bg.inputs[1].default_value=.9
    l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.angle=.02;l.color=(1,.93,.82);o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(48),0,math.radians(48));bpy.context.collection.objects.link(o)
    if ground:
        m=bpy.data.materials.new('g');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.015,.06,.08,1) if ship else (.13,.13,.135,1);b.inputs['Roughness'].default_value=.18 if ship else .85
        me=bpy.data.meshes.new('g');k=4000;me.from_pydata([(-k,-k,0),(k,-k,0),(k,k,0),(-k,k,0)],[],[(0,1,2,3)]);me.materials.append(m);bpy.context.collection.objects.link(bpy.data.objects.new('g',me))
    return s
def camera(s,tgt,az,el,dist,lens=50):
    """az measured from +Z (front) towards +X, game axes"""
    a,e=math.radians(az),math.radians(el);p=Vector((tgt[0]+dist*math.cos(e)*math.sin(a),-(tgt[2]+dist*math.cos(e)*math.cos(a)),tgt[1]+dist*math.sin(e)));t=Vector((tgt[0],-tgt[2],tgt[1]))
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=5000;c.clip_start=.02;o=bpy.data.objects.new('c',c);o.location=p;o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);s.camera=o
def shot(path,name,out,views,w=620,h=380,spp=10,ship=False,lod=0,tint=TINT,lens=50):
    p,n,c,i=load(path,name,lod);fs=[]
    for k,(az,el,zm,*t) in enumerate(views):
        s=scene(w,h,spp,ship);mesh(p,n,c,i,mats(tint));a,b=p.min(0),p.max(0);ct=(a+b)/2;L=np.linalg.norm(b-a)
        if t: ct=A3(t[0])
        camera(s,ct,az,el,L*1.9/zm,lens);f=f'{out}_{k}.png';s.render.filepath=f;bpy.ops.render.render(write_still=True);fs.append(f)
    return fs
def A3(t): return np.array(t,float)
def sheet(fs,out,cols=2):
    from PIL import Image
    im=[Image.open(f).convert('RGB') for f in fs];w,h=im[0].size;r=(len(im)+cols-1)//cols;S=Image.new('RGB',(w*cols,h*r))
    for k,q in enumerate(im): S.paste(q,((k%cols)*w,(k//cols)*h))
    S.save(out)
if __name__=='__main__':
    # render.py path name out ship lod views(json)
    a=sys.argv;v=json.loads(a[6]) if len(a)>6 else [[35,14,1.25],[215,18,1.25]];ship=a[4]=='1';tint=json.loads(a[7]) if len(a)>7 else TINT
    fs=shot(a[1],a[2],a[3],v,ship=ship,lod=int(a[5]),tint=tint);sheet(fs,a[3]+'.png',2 if len(fs)>1 else 1)
