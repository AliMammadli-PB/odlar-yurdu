# abide.bin -> Cycles ilə hər obyekt üçün iki baxış; png/s_<n>_<k>.png
import bpy,json,sys,os,math,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));H=os.path.dirname(os.path.abspath(__file__))
B='/home/user/baku/ejderha/build/';J=json.load(open(B+'abide.json'));b=open(B+'abide.bin','rb').read();o=J['off'];nv,ni=J['nv'],J['ni']
P=np.frombuffer(b,'<f4',nv*3,o['p']).reshape(-1,3);N=np.frombuffer(b,'i1',nv*4,o['n']).reshape(-1,4)[:,:3]/127.;C=np.frombuffer(b,'u1',nv*4,o['c']).reshape(-1,4);I=np.frombuffer(b,'<u4',ni,o['i'])
import data as D
V=dict(alov1=[(120,3,330,.45),(60,25,330,.4)],alov2=[(200,4,300,.45),(-60,25,300,.4)],alov3=[(60,4,300,.45),(150,25,300,.4)],alovpodium=[(150,14,260,.3),(70,48,300,.3)],qiz=[(20,5,62,.45),(110,35,70,.45)],hokumet=[(24,4,165,.5),(-20,28,190,.4)],qala=[(178,16,40,.5,(-78,18,-297)),(-60,35,430,.5,(-250,20,-50))],saray=[(25,16,110,.4),(215,35,115,.4)],siniq=[(30,8,50,.5),(200,30,50,.4)],cume=[(200,24,60,.5),(60,35,62,.4)],ham=[(-25,8,190,.35),(-30,40,250,.3)],aypara=[(-20,4,310,.45),(45,20,320,.45)],crescentcity=[(160,6,330,.5),(70,20,320,.55)],portbaku=[(20,6,290,.45),(100,22,290,.45)],marriott=[(20,6,170,.45),(100,25,175,.45)],hilton=[(90,8,200,.45),(20,25,200,.45)],fourseasons=[(60,8,115,.45),(150,30,125,.45)],ritz=[(20,6,240,.45),(-70,20,240,.45)],ismailiyye=[(205,6,75,.5),(150,25,80,.5)],filarmoniya=[(-70,20,95,.45),(135,25,110,.4)],opera=[(20,6,72,.5),(60,30,85,.45)],nizami=[(5,8,75,.45,(-187,30,-420)),(-30,25,110,.45)],tezepir=[(80,8,75,.5),(130,28,80,.5)],vagzal=[(25,6,85,.4,(1073,27,-1505)),(60,30,150,.4)],kukla=[(200,8,55,.5),(20,28,62,.5)],kristal=[(0,6,210,.4),(40,28,210,.4)],xalca=[(-15,17,130,.45),(-140,28,135,.4)],denizmall=[(-20,8,180,.4),(30,35,190,.4)],tv=[(0,2,330,.5),(30,12,110,.62)],venesiya=[(-90,32,95,.4),(20,45,150,.3)],funikulyor=[(100,18,60,.4,(-370,28,660)),(60,20,300,.4)],sehidler=[(20,5,34,.45,(-644,105,1167)),(200,28,50,.4)])
only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
S=bpy.context.scene;[bpy.data.objects.remove(x) for x in list(bpy.data.objects)];S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=20;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=640;S.render.resolution_y=440;S.view_settings.view_transform='AgX';S.render.image_settings.file_format='PNG'
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.42,.60,.90,1);bg.inputs[1].default_value=.75
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sun.data.energy=3.4;sun.data.angle=.02;sun.data.color=(1,.93,.82);S.collection.objects.link(sun)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;cam.data.lens=32;cam.data.clip_end=6000
def mat(k):
    m=bpy.data.materials.new(f'm{k}');m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='c';t.links.new(a.outputs[0],p.inputs['Base Color']);r,me=dict([(1,(.35,0)),(2,(.08,.0)),(3,(.12,0)),(7,(.10,0)),(5,(.25,1)),(12,(.25,0)),(14,(.05,0))]).get(k,(.85,0));p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
    if k==8:p.inputs['Emission Color'].default_value=(1,.7,.35,1);p.inputs['Emission Strength'].default_value=2.
    return m
MT=[mat(k) for k in range(17)]
def mesh(n,p,i,nn=None,c=None,mi=None,cl=None):
    m=bpy.data.meshes.new(n);p=np.stack([p[:,0],-p[:,2],p[:,1]],1);m.vertices.add(len(p));m.vertices.foreach_set('co',p.ravel());m.loops.add(i.size);m.loops.foreach_set('vertex_index',i.ravel().astype(np.int32));m.polygons.add(len(i));m.polygons.foreach_set('loop_start',np.arange(0,i.size,3,dtype=np.int32));m.polygons.foreach_set('loop_total',np.full(len(i),3,np.int32))
    if mi is not None:
        for x in MT:m.materials.append(x)
        m.polygons.foreach_set('material_index',mi.astype(np.int32));a=m.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel())
    m.update();m.validate()
    if nn is not None:m.polygons.foreach_set('use_smooth',np.ones(len(i),bool));m.normals_split_custom_set_from_vertices(np.stack([nn[:,0],-nn[:,2],nn[:,1]],1).tolist())
    ob=bpy.data.objects.new(n,m);S.collection.objects.link(ob)
    if cl is not None:
        x=bpy.data.materials.new('g');x.use_nodes=True;x.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*cl,1);x.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95;m.materials.append(x)
    return ob
from mathutils.geometry import tessellate_polygon
hid=set(h for q in J['items'] for h in q['hide'])
for q in J['items']:
    if only and q['n'] not in only:continue
    if q['n'] not in V:continue
    obs=[];cx,cy,cz=q['c'];R=min(q['r'],240)
    for z in J['items']:
        if z is q or math.hypot(z['c'][0]-cx,z['c'][2]-cz)<R+z['r']*.6+60:
            p=P[z['v0']:z['v0']+z['nv']];i=I[z['i0']:z['i0']+z['ni']].reshape(-1,3);c=C[z['v0']:z['v0']+z['nv']];obs.append(mesh(z['n'],p,i,N[z['v0']:z['v0']+z['nv']],(c[:,:3]/255.)**2,c[i[:,0],3]))
    s=R*1.4+260;n=90;gx,gz=np.meshgrid(np.linspace(cx-s,cx+s,n),np.linspace(cz-s,cz+s,n));gp=np.c_[gx.ravel(),D.h(gx.ravel(),gz.ravel())-.02,gz.ravel()];k=np.arange(n*n).reshape(n,n);a,b_,c_,d=k[:-1,:-1].ravel(),k[:-1,1:].ravel(),k[1:,1:].ravel(),k[1:,:-1].ravel();obs.append(mesh('yer',gp,np.vstack([np.c_[a,d,c_],np.c_[a,c_,b_]]),cl=(.33,.31,.27)))
    vv=[];ii=[];o0=0   # ətraf binalar (sadə qutular)
    for j in D.near(cx,cz,R+130):
        r=np.asarray(D.R[j][0],float)
        if j in hid or len(r)<3:continue
        t=np.array(tessellate_polygon([[Vector((a,c,0)) for a,c in r]]),int).reshape(-1,3);u=r[t];fl=((u[:,1]-u[:,0])[:,0]*(u[:,2]-u[:,0])[:,1]-(u[:,1]-u[:,0])[:,1]*(u[:,2]-u[:,0])[:,0])>0;t[fl]=t[fl][:,::-1];g=D.h(r[:,0],r[:,1]);y1=g.min()+D.bh[j];m_=len(r);vv.append(np.vstack([np.c_[r[:,0],np.full(m_,g.min()-1),r[:,1]],np.c_[r[:,0],np.full(m_,y1),r[:,1]]]));e=np.arange(m_);f=(e+1)%m_;ii.append(np.vstack([t+m_,np.c_[e,f,f+m_],np.c_[e,f+m_,e+m_]])+o0);o0+=2*m_
    if vv:obs.append(mesh('bina',np.vstack(vv),np.vstack(ii),cl=(.45,.42,.37)))
    for k,vw in enumerate(V[q['n']]):
        az,el,ds,ty=vw[:4];t=np.array([vw[4][0]-1396,vw[4][1],vw[4][2]-196.]) if len(vw)>4 else np.array([cx,q['y0']+(q['y1']-q['y0'])*ty,cz]);A=math.radians(az);L=math.radians(el);e=t+ds*np.array([math.sin(A)*math.cos(L),math.sin(L),math.cos(A)*math.cos(L)]);e[1]=max(e[1],float(D.h(e[0],e[2]))+2.5);bl=lambda v:Vector((v[0],-v[2],v[1]))
        cam.location=bl(e);cam.rotation_euler=(bl(t)-bl(e)).to_track_quat('-Z','Y').to_euler();sd=A+math.radians(-48);sv=np.array([math.sin(sd)*.75,.75,math.cos(sd)*.75]);sun.rotation_euler=bl(sv).to_track_quat('Z','Y').to_euler();S.render.filepath=f"{H}/png/s_{q['n']}_{k}.png";bpy.ops.render.render(write_still=True)
    for x in obs:m=x.data;bpy.data.objects.remove(x);bpy.data.meshes.remove(m)
    print('SHEET',q['n'],flush=True)
