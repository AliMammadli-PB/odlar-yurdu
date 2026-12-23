// ===================== EJDERHA: model, malzeme, iskelet =====================
async function unpack(b64){if(/\.bin$/.test(b64))return new Uint8Array(await new Response((await fetch(b64)).body.pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());const s=atob(b64),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer())}
const DU={uFire:{value:0},uChargeZ:{value:0},uTime:{value:0},uSunV:{value:new T.Vector3(0,1,0)},uSunC:{value:new T.Color(1,1,1)},uWind:{value:0},uSkyC:{value:new T.Color(.3,.4,.6)},uFill:{value:0}};
const GLSL_HASH=`
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.03+7.)*.25+vn(p*4.1+3.)*.15+vn(p*8.3)*.1;}`;
const SKIN_F=`
uniform float uFire,uChargeZ,uTime,uFill;uniform vec3 uSunV,uSunC,uSkyC;uniform vec4 uTint;
varying vec2 vSu;varying vec4 vM;varying vec3 vR;flat varying float vKind;
float gRough,gMetal;vec3 gEmit,gN;
float scl(vec2 p,out float id,out float edge){p.y*=1.12;float best=-1.;id=0.;edge=0.;
 for(int j=0;j<2;j++){vec2 q=p+.5*float(j),c=floor(q),f=q-c-.5;float w=1.02-.35*smoothstep(-.1,-.62,f.y);float d=length(vec2(f.x/w,f.y*.86+.06));
  float h=(1.-smoothstep(.1,.6,d))*.42+(.5-f.y)*.55-.07*smoothstep(.06,.0,abs(f.x))*step(f.y,.2);if(d<.6&&h>best){best=h;id=h21(c+float(j)*37.);edge=smoothstep(.36,.58,d);}}
 return best;}
vec3 bumpN(vec3 N,vec3 vp,vec2 uv,vec2 dh,float k){vec3 a=dFdx(vp),b=dFdy(vp);vec2 ux=dFdx(uv),uy=dFdy(uv);vec3 r1=cross(b,N),r2=cross(N,a);float dt=dot(a,r1);dt=abs(dt)<1e-9?1e-9:dt;
 vec3 gu=(ux.x*r1+uy.x*r2)/dt,gv=(ux.y*r1+uy.y*r2)/dt;float s=1./max(length(gu),1e-3);return normalize(N-clamp(k*s,0.,1.)*(dh.x*gu+dh.y*gv));}
`;
function dragonMaterial(tint=[1,1,1],amt=0){
  const m=new T.MeshStandardMaterial({roughness:.5,metalness:.1,side:T.DoubleSide});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,DU,{uTint:{value:new T.Vector4(...tint,amt)}});if(m.userData.hook)m.userData.hook(s);
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
attribute vec2 aU;attribute vec4 aM;varying vec2 vSu;varying vec4 vM;varying vec3 vR;flat varying float vKind;uniform float uTime,uWind;`)
    .replace('#include <begin_vertex>',`vec3 transformed=position;vSu=aU;vM=aM;vR=position;vKind=floor(aM.z*255./20.+.5);
if(vKind>7.5){float v=aU.y;float w=uTime*(5.+uWind*7.);transformed.y+=v*v*(sin(w-v*5.+aU.x*1.3)*.16+sin(w*1.7-v*8.-aU.x*2.)*.07+uWind*.25);transformed.x+=v*sin(w*.8-v*4.)*.12;}
else if(vKind>1.5&&vKind<2.5&&aU.x<4.7){float t=fract(aU.x);float e=sin(min(t,1.)*3.1416)*aU.y*aU.y;transformed.y+=e*sin(uTime*(9.+uWind*9.)+aU.x*5.-aU.y*4.)*(.012+.035*uWind);}`);
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+GLSL_HASH+SKIN_F)
    .replace('#include <map_fragment>',`gRough=.5;gMetal=0.;gEmit=vec3(0.);gN=vec3(0.);float ao=vM.x,bel=vM.y,ext=vM.w;vec3 C;vec2 dh=vec2(0.);float bk=0.;float topS=smoothstep(-.35,.75,(vR.y-.05)*.9-abs(vR.x)*.35);
if(vKind<.5){ // pullu deri
 vec2 u=vSu;float w=length(fwidth(u)),fd=smoothstep(.95,.3,w);float id,ed,i2,e2;float h=0.;
 if(fd>0.){h=scl(u,id,ed);const float E=.03;dh=(vec2(scl(u+vec2(E,0.),i2,e2),scl(u+vec2(0.,E),i2,e2))-h)/E;dh=clamp(dh,-5.,5.);}else{id=.5;ed=.3;}
 float big=fbm(vR.xz*vec2(1.6,.9)+vR.y),st=smoothstep(.35,.75,vn(vec2(vR.z*1.35+3.,abs(vR.x)*1.2+vR.y*.8))*.7+big*.45);
 vec3 side=mix(vec3(.235,.022,.014),vec3(.36,.07,.018),big),back=vec3(.03,.012,.016),bell=mix(vec3(.50,.27,.095),vec3(.62,.40,.17),big);
 float tb=smoothstep(.15,.95,topS+.35*(st-.5));C=mix(side,back,tb*.92);C*=.75+.55*mix(.5,id,fd);C=mix(C,C*vec3(1.9,1.25,.7)+.012,smoothstep(.75,1.,id)*fd*(1.-tb)*.7);
 float b2=smoothstep(.25,.7,bel+(.5-big)*.25);
 float fr=vR.z>3.?vR.z*4.6-4.5:vR.z*3.1;float gap=smoothstep(.10,.0,min(fract(fr),1.-fract(fr)))*b2*smoothstep(1.2,.3,fwidth(fr)*3.);
 C=mix(C*(1.-.62*ed*fd)*(.62+.6*mix(.6,h,fd)),bell*(.82+.25*vn(vR.xz*vec2(7.,2.)))*(1.-.6*gap),b2);bk=fd*(1.-b2*.92)*.24;gRough=mix(mix(.34,.62,ed*fd),.46,b2)+.12*big;gRough=mix(gRough,.55,1.-fd);
 float wet=ext;C=mix(C,vec3(.22,.03,.03)*(.7+.4*vn(vR.xz*22.)),wet);gRough=mix(gRough,.25,wet);bk*=1.-wet;
 float glow=uFire*exp(-pow((vR.z-uChargeZ)/1.5,2.))*smoothstep(1.2,3.2,vR.z);gEmit+=vec3(1.,.27,.04)*glow*(b2*(.35+gap*5.)+ed*fd*.7*(1.-b2))*2.2+vec3(1.,.3,.05)*wet*uFire*1.2;
}else if(vKind<1.5){float g=.75+.25*sin(ext*70.+vn(vSu*vec2(12.,30.))*3.);C=mix(vec3(.035,.026,.024),vec3(.42,.33,.22),smoothstep(.25,1.,ext))*g;gRough=.36;
}else if(vKind<2.5){ // zar
 float t=fract(vSu.x),r=vSu.y;float n=fbm(vSu*vec2(5.,6.));float v1=abs(fract(t*2.5+(n-.5)*.7+r*.25)-.5),v2=abs(vn(vSu*vec2(9.,14.)+n*2.)-.5);float vein=smoothstep(.055,.0,v1)*.8*smoothstep(1.,.2,r)+smoothstep(.05,.0,v2)*.45;
 if(r>.965&&vn(vec2(vSu.x*38.,3.))>.62&&vSu.x<4.6)discard;
 float thick=clamp(.32+.5*(1.-r)+.35*n,0.,1.);C=mix(vec3(.26,.035,.018),vec3(.075,.014,.014),thick);C*=1.-.45*vein;gRough=.52+.2*n;
 vec3 Nf=normalize(vNormal)*(gl_FrontFacing?1.:-1.);float tr=max(-dot(Nf,uSunV),0.);float ty=max(-dot(Nf,normalize(mat3(viewMatrix)*vec3(0.,1.,0.))),0.);
 gEmit+=uSunC*tr*mix(vec3(.62,.13,.03),vec3(.2,.02,.008),thick)*(1.-.7*vein)*(.55+.9*pow(max(dot(normalize(vViewPosition),-uSunV),0.),4.))*.55+uSkyC*ty*vec3(.10,.018,.01);bk=0.;
}else if(vKind<3.5){float x=vSu.x,y=vSu.y,q=length(vSu);float iris=smoothstep(.78,.7,q)*step(0.,ext);float slit=smoothstep(.0,.05,abs(x)-.17*sqrt(max(0.,1.-y*y*2.2)));vec3 ic=mix(vec3(1.,.62,.08),vec3(.75,.13,.01),smoothstep(.15,.7,q))*(.65+.6*vn(vec2(atan(y,x)*9.,q*3.)));C=mix(vec3(.02,.012,.01),ic*slit*.7,iris);gEmit+=ic*slit*iris*(.35+uFire*1.6);gRough=.06;
}else if(vKind<4.5){C=vec3(.36,.05,.05)*(.8+.3*vn(vSu*vec2(9.,40.)));gRough=.28;gEmit+=vec3(1.,.3,.05)*uFire*1.;
}else if(vKind<5.5){C=mix(vec3(.13,.02,.016),vec3(.05,.012,.012),ext)*(.7+.5*vn(vSu*vec2(6.,60.)));gRough=.5;
}else if(vKind<6.5){C=mix(vec3(.3,.22,.12),vec3(.78,.72,.58),smoothstep(0.,.5,ext));gRough=.3;
}else if(vKind<7.5){C=ext>.75?vec3(.05,.035,.03):ext>.25?vec3(.05,.045,.055):vec3(.62,.55,.42)*(.85+.25*vn(vSu*18.));gRough=.85;
}else{float hem=smoothstep(.93,.95,vSu.y)+smoothstep(.93,.95,abs(vSu.x));C=mix(vec3(.62,.55,.42),vec3(.42,.06,.03),min(hem,1.))*(.82+.2*sin(vSu.x*17.+vSu.y*3.));gRough=.9;}
if(uTint.w>0.&&vKind<2.5){float l=dot(C,vec3(.4,.4,.3));C=mix(C,uTint.rgb*l*2.2,uTint.w);gEmit=mix(gEmit,dot(gEmit,vec3(.4))*uTint.rgb*1.6,uTint.w);}if(uTint.w>0.&&vKind>6.5)discard;C*=mix(.28,1.,ao);diffuseColor.rgb=C;gEmit+=C*vec3(1.,.80,.66)*uFill*(.55+.45*topS);`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=gRough;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gMetal;')
    .replace('#include <normal_fragment_maps>','if(bk>0.)normal=bumpN(normal,-vViewPosition,vSu,dh,bk);')
    .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gEmit;')
    .replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=ao*ao;')};
  m.customProgramCacheKey=()=>'dragon';return m}

class Dragon{
  async load(b64,H){
    const u=await unpack(b64),nv=H.nv,ni=H.ni;let o=0;const u16=(c,lo,hi)=>{const a=new Float32Array(nv*c);for(let k=0;k<c;k++){let v=0;for(let i=0;i<nv;i++,o+=2){v=(v+u[o]+(u[o+1]<<8))&0xffff;a[i*c+k]=lo[k]+v/65535*(hi[k]-lo[k])}}return a};
    const pos=u16(3,H.lo,H.hi),nr=new Int8Array(nv*4);for(let k=0;k<3;k++)for(let i=0;i<nv;i++)nr[i*4+k]=u[o++]<<24>>24;const uv=u16(2,H.ul,H.uh);const pl=()=>{const a=new Uint8Array(nv*4);for(let k=0;k<4;k++)for(let i=0;i<nv;i++)a[i*4+k]=u[o++];return a};const mm=pl(),si=pl(),sw=pl();
    const ix=new(H.nv>65535?Uint32Array:Uint16Array)(ni),dv=new DataView(u.buffer,u.byteOffset);let p=0;for(let i=0;i<ni;i++,o+=4){const z=dv.getUint32(o,true);p+=z&1?-((z+1)/2):z/2;ix[i]=p}
    const g=new T.BufferGeometry(),A=(n,a,c,norm)=>g.setAttribute(n,new T.BufferAttribute(a,c,norm));A('position',pos,3);A('normal',nr,4,true);A('aU',uv,2);A('aM',mm,4,true);A('skinIndex',si,4);A('skinWeight',sw,4,true);g.setIndex(new T.BufferAttribute(ix,1));
    this.geo=g;this.H=H;return this.make(dragonMaterial())}
  clone(tint,amt){const d=new Dragon();d.geo=this.geo;d.H=this.H;return d.make(dragonMaterial(tint,amt))}
  make(mat){const g=this.geo,H=this.H;
    this.b={};const L=[];for(const[n,q,par]of H.bones){const b=new T.Bone();b.name=n;const pp=par<0?[0,0,0]:H.bones[par][1];b.position.set(q[0]-pp[0],q[1]-pp[1],q[2]-pp[2]);if(par>=0)L[par].add(b);L.push(b);this.b[n]=b}
    this.mat=mat;const m=this.mesh=new T.SkinnedMesh(g,this.mat);m.frustumCulled=false;m.castShadow=m.receiveShadow=true;this.g=new T.Group();this.g.add(m);m.add(L[0]);this.g.updateMatrixWorld(true);m.bind(new T.Skeleton(L));
    this.tail=[];for(let i=0;i<9;i++)this.tail.push({y:0,vy:0,x:0,vx:0});this.rest=L[0].position.clone();return this}
  // s: {t,dt,ph,amp,fold,ground,turn,pitch,speed,look:[y,p],mouth,land}
  pose(s){const B=this.b,S=Math.sin,Cs=Math.cos,mix=(a,b,k)=>a+(b-a)*k,cl=(x,a,b)=>Math.min(b,Math.max(a,x));const{ph,amp:A,t}=s,G=s.ground,up=Math.max(0,-S(ph)),dn=Math.max(0,S(ph));
    for(const sd of[1,-1]){const X=sd>0?'L':'R',bank=cl(s.turn*sd,-1,1);
      const fl=mix(cl(s.fold+A*.62*Math.pow(up,1.4)+Math.max(0,-bank)*.10,0,1),1,G);
      let e=mix(.17,.13,A)+.66*A*Cs(ph)-bank*.10-s.fold*.12+S(t*1.7+sd)*.012;e=mix(e,.62,G);
      const h=B['hum'+X],f=B['fore'+X],w=B['hand'+X];
      h.rotation.set(mix(.28*A*S(ph)-.05+s.brake*-.45,.15,G),sd*mix(.42*fl-.10*A*dn-.12*s.brake,.72,G),sd*e,'YZX');
      f.rotation.set(0,sd*mix(-1.05*fl,-2.05,G),sd*mix(.34*A*Cs(ph-.75)-.05-.2*s.fold,-1.15,G),'YZX');
      w.rotation.set(mix(.16*A*S(ph-.4),0,G),sd*mix(1.25*fl,2.35,G),sd*mix(.22*A*Cs(ph-1.25)-.03,.25,G),'YZX');
      for(let i=0;i<4;i++){const cls=[.98,.62,.30,.0][i],a=B[`f${i}a${X}`],b=B[`f${i}b${X}`],bend=.30*A*S(ph-.35-i*.08)*(1-.12*i)+.05;
        a.rotation.set(0,sd*(mix(cls*fl*.92,cls*1.12,G)-(1-fl)*.03*(3-i)),sd*(bend*.45));b.rotation.set(0,sd*(fl*.10+G*.05),sd*(bend*.85-.04+S(t*7+i*1.7+sd)*.012*s.wind))}
      // bacaklar
      const lk=S((s.walk||0)+(sd>0?0:Math.PI)),l2=S((s.walk||0)+(sd>0?Math.PI:0)),wk=(s.walkA||0)*G,q=cl(G+s.land,0,1),dg=(1-q);
      B['fu'+X].rotation.set(mix(.95,-.02+lk*.42*wk,q),0,sd*mix(-.32,0,q));B['fl'+X].rotation.set(mix(-1.55,Math.max(0,-lk)*-.5*wk,q),0,0);B['fp'+X].rotation.set(mix(1.35,lk*-.2*wk+s.crouch*.3,q)+dg*S(t*1.3+sd)*.05,0,0);
      B['ru'+X].rotation.set(mix(1.02,l2*.42*wk-.25*s.land*(1-G),q),0,sd*mix(-.30,0,q));B['rl'+X].rotation.set(mix(.55,Math.max(0,l2)*.3*wk-s.crouch*.5,q),0,0);B['rm'+X].rotation.set(mix(-.62,-l2*.2*wk+s.crouch*.6,q),0,0);B['rp'+X].rotation.set(mix(1.05,-Math.max(0,l2)*.3*wk,q)+dg*S(t*1.1+sd*2)*.06,0,0)}
    B.root.position.y=this.rest.y-(s.crouch||0)*.75*G+S(t*1.4)*.02*G;B.root.rotation.x=.035*A*S(ph+.6)*(1-G);B.chest.rotation.set(-.055*A*S(ph+.4)*(1-G)+S(t*1.4)*.012*G,-s.turn*.05,0);
    const hi=mix(cl(1-s.speed/26,0,1)*.75+s.brake*.35,1,G),ly=s.look[0],lp=s.look[1],hv=.07*A*S(ph+.9)*(1-G);
    const nx=[-.05,-.03,.03,.07,.10],nh=[-.24,-.20,-.05,.14,.24];for(let i=0;i<5;i++){B['n'+i].rotation.set(mix(nx[i]*1.0+[.06,.05,.02,-.02,-.04][i],nh[i],hi)+hv*(i<2?1:-.6)+lp*.12-s.pitch*.04+S(t*.9+i*.7)*.012,ly*.17+s.turn*-.07+S(t*.7+i*.5)*.014,0)}
    B.head.rotation.set(mix(.22,.34,hi)+lp*.4-hv*.9+(s.mouth||0)*-.28,ly*.28,s.turn*.12);B.jaw.rotation.x=.03+(s.mouth||0)*.62+S(t*1.4)*.012;
    const dt=Math.min(s.dt,.04);for(let i=0;i<9;i++){const q=this.tail[i],k=26-i*1.6,tx=-s.pitch*.05+S(t*1.6-i*.62)*(.022+.008*i)*(1+G*.4)-.07*A*S(ph-.5-i*.42)*(1-G)+G*(i<2?.13:i<5?.0:-.045),ty=s.turn*.085+S(t*1.05-i*.55)*(.018+.012*i)*(1+G*1.6);q.vy+=((ty-q.y)*k-q.vy*5.2)*dt;q.y+=q.vy*dt;q.vx+=((tx-q.x)*k-q.vx*5.2)*dt;q.x+=q.vx*dt;B['t'+i].rotation.set(q.x,q.y,0)}
  }
}
