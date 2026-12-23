// ===================== SİMVOL TİKİLİLƏR (real yer və ölçülər) =====================
// Əl ilə qurulmuş simvol tikililər (real koordinatlar, real hündürlüklər)
const LMU={uT:U.uTime,uNight:{value:0}};const std=o=>new T.MeshStandardMaterial(o);
const mergeGeometries=(L,names=['position','normal','uv'])=>{let n=0;L=L.map(g=>g.index?g.toNonIndexed():g);for(const g of L)n+=g.attributes.position.count;const o=new T.BufferGeometry();for(const k of names){const f=L[0].attributes[k];if(!f)continue;const a=new Float32Array(n*f.itemSize);let p=0;for(const g of L){a.set(g.attributes[k].array,p);p+=g.attributes.position.count*f.itemSize}o.setAttribute(k,new T.BufferAttribute(a,f.itemSize))}return o};
const glow=(m,col,k)=>{m.userData.night=k;m.emissive=new T.Color(col);m.emissiveIntensity=0;nightMats.push(m);return m};
const nightMats=[];
const ticks=[];
const canvasTex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
// parametrik səth
function surf(nu,nv,f,closed){const p=[],uv=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const q=f(i/nu,j/nv);p.push(q[0],q[1],q[2]);uv.push(i/nu,j/nv)}
  for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;ix.push(a,b,c,b,d,c)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g}
function landmarks(scene,ground,LM,quality){
  const G=new T.Group();scene.add(G);const add=(g,m,x=0,y=0,z=0,ry=0)=>{if(!m.userData.pos)m.userData.pos=[x,z];const o=new T.Mesh(g,m);o.position.set(x,y,z);o.rotation.y=ry;o.castShadow=o.receiveShadow=true;G.add(o);return o};
  const ctr=p=>{let x=0,z=0,a=0;for(let i=0,j=p.length-1;i<p.length;j=i++){const c=p[j][0]*p[i][1]-p[i][0]*p[j][1];a+=c;x+=(p[j][0]+p[i][0])*c;z+=(p[j][1]+p[i][1])*c}return[x/a/3,z/a/3]};
  const steel=std({color:0xe4e6e8,metalness:.6,roughness:.35}),white=std({color:0xf4f3ef,roughness:.45}),stone=std({color:0xc9a874,roughness:.95}),dark=std({color:0x2c3338,metalness:.5,roughness:.3});
  const solids=[];// toqquşma üçün silindrlər x,z,r,y0,y1
  /* Alov qüllələri */
  if(!ABD.has(-879,771)){const flameMat=std({color:0x5f7f92,metalness:.75,roughness:.12});
   flameMat.onBeforeCompile=s=>{Object.assign(s.uniforms,LMU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vF;varying vec3 vQ;').replace('#include <begin_vertex>','#include <begin_vertex>\nvF=uv;vQ=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform float uT,uNight;varying vec2 vF;varying vec3 vQ;float hh(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float vv(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}`)
     .replace('#include <color_fragment>',`float yy=vF.y*180.;float a=fwidth(yy);vec2 cl=vec2(vF.x*64.,yy/4.);vec2 e=abs(fract(cl)-.5);float ln=max(smoothstep(.44,.48,e.x)*.6,smoothstep(.42,.46,e.y));ln*=clamp(1.-a*.6,0.,1.);diffuseColor.rgb*=mix(.8+.3*hh(floor(cl)),.35,ln);`)
     .replace('#include <emissivemap_fragment>',`{float ph=mod(uT,48.);vec2 q=vec2(vF.x*14.,vF.y*5.);float n=vv(vec2(q.x,q.y-uT*1.5))*.6+vv(vec2(q.x*2.1,q.y*2.-uT*2.7))*.4;float f=smoothstep(.16,.95,n*1.4-vF.y*.6+.16);
      vec3 fl=mix(vec3(.9,.07,.0),vec3(1.,.45,.04),f);fl=mix(fl,vec3(1.,.85,.35),smoothstep(.75,1.,f));fl*=.12+f*1.9;
      vec3 fg=vF.y>.66?vec3(0.,.5,.95):vF.y>.33?vec3(.95,.05,.1):vec3(.05,.7,.15);fg*=.75+.25*sin(vF.x*30.+uT*2.+vF.y*6.);
      float w=smoothstep(30.,32.,ph)*smoothstep(46.,44.,ph);vec3 c=mix(fl,fg,w);vec2 dt=abs(fract(vec2(vF.x*64.,vF.y*48.))-.5);float px=mix(1.,.45+.9*step(max(dt.x,dt.y),.36),clamp(1.-fwidth(vF.y*48.)*1.4,0.,1.));totalEmissiveRadiance+=c*px*uNight*.62;}`)};
   const cx=-903,cz=690;
   for(const[x,z,H]of[[-879,771,182],[-968,686,165],[-902,608,161]]){const a0=Math.atan2(z-cz,x-cx),y0=ground(x,z)-3;
    const g=surf(72,60,(u,v)=>{const a=-u*Math.PI*2,t=v;const w=Math.pow(Math.max(0,1-t),.62)*(1+.95*t)*(1+.12*Math.sin(t*3.1));// alov profili
      const lx=Math.cos(a),lz=Math.sin(a);const r1=30*w,r2=20*w;const sharp=1-.18*Math.pow(Math.abs(lz),3);let px=lx*r1*sharp,pz=lz*r2;const lean=-10*t*t+16*Math.pow(t,3.5);px+=lean;
      const c=Math.cos(a0),s=Math.sin(a0);return[px*c*.86-pz*s,t*H+3,px*s*.86+pz*c]});add(g,flameMat,x,y0,z);solids.push([x,z,24,y0,y0+H*.8])}
  }
  /* Qız qalası */
  if(!ABD.has(1,-5)){const m=std({color:0xb99a68,roughness:1});m.onBeforeCompile=s=>{Object.assign(s.uniforms,LMU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vQ;').replace('#include <begin_vertex>','#include <begin_vertex>\nvQ=position+vec3(1.,0.,-5.);');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uNight;varying vec3 vQ;float hh(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}').replace('#include <color_fragment>',`float a=atan(vQ.z+2.,vQ.x-2.)*8.;float r=floor(vQ.y/.28);float bk=hh(vec2(floor(a/.55+mod(r,2.)*.5),r));float rib=smoothstep(.35,.5,abs(fract(vQ.y/.9)-.5));diffuseColor.rgb*=(.75+.4*bk)*mix(.78,1.05,rib);`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.6,.25)*uNight*1.1*exp(-max(vQ.y+16.,0.)/16.);')};
   const y=ground(1,-4)-1;const H=30.5;add(new T.CylinderGeometry(8.1,8.35,H,48,24),m,1,y+H/2,-5);
   const sh=new T.Shape();sh.moveTo(0,-4.6);sh.lineTo(16,-2.2);sh.quadraticCurveTo(18.6,0,16,2.2);sh.lineTo(0,4.6);const g=new T.ExtrudeGeometry(sh,{depth:H-1.5,bevelEnabled:false,steps:8});g.rotateX(-Math.PI/2);add(g,m,2,y,-3.2,-.18);
   add(new T.CylinderGeometry(8.45,8.45,1.1,48,1,true),m,1,y+H+.4,-5).material.side=T.DoubleSide;
   const wm=std({color:0x1c140c});for(let i=0;i<6;i++){const a=2.4+i*.35,o=add(new T.BoxGeometry(.5,1.1,.3),wm,1+Math.cos(a)*8.2,y+6+i*4,-5+Math.sin(a)*8.2);o.lookAt(1,o.position.y,-5)}
   solids.push([1,-5,8.6,y,y+H],[14,-3,4,y,y+H-1.5]);}
  /* Teleqüllə 310 m */
  if(!ABD.has(-1175,1632)){const x=-1175,z=1632,y=ground(x,z)-2,c=std({color:0xd6d2c8,roughness:.75}),r=std({color:0xb8352b,roughness:.6});
   add(new T.LatheGeometry([[17,0],[12,12],[8.6,45],[6.6,100],[5.4,168]].map(a=>new T.Vector2(...a)),28),c,x,y,z);
   for(let i=0;i<3;i++){const a=i*2.094;const f=add(new T.BoxGeometry(3,60,16),c,x+Math.cos(a)*7,y+26,z+Math.sin(a)*7,-a+Math.PI/2);f.scale.set(1,1,1)}
   const pod=glow(std({color:0x8fa6b2,metalness:.6,roughness:.2}),0xffd9a0,.5);add(new T.LatheGeometry([[5.4,166],[13,174],[14.6,180],[14.6,186],[12,189],[12,194],[8,199],[4,204]].map(a=>new T.Vector2(...a)),40),pod,x,y,z);
   const ring=glow(std({color:0x333333}),0x3aa0ff,3);for(const h of[176,187.5,193])add(new T.TorusGeometry(h>190?12.1:14.7,.35,6,48).rotateX(Math.PI/2),ring,x,y+h,z);
   ticks.push(t=>ring.emissive.setHSL((t*.04)%1,.9,.55));
   [[3.6,204,34,c],[2.6,238,30,r],[1.6,268,26,c],[.7,294,18,r]].forEach(([w,h,l,m])=>add(new T.CylinderGeometry(w*.8,w,l,10),m,x,y+h+l/2,z));
   const bl=glow(std({color:0x550000}),0xff2010,8);for(const h of[238,268,311])add(new T.SphereGeometry(1.1,8,6),bl,x,y+h,z);solids.push([x,z,10,y,y+200]);}
  /* Bayraq meydanı 162 m */
  {const x=670,z=2408,y=ground(x,z)+2;add(new T.CylinderGeometry(.75,1.7,162,16),steel,x,y+81,z);
   const tx=canvasTex(768,384,(c,w,h)=>{['#0092bc','#e4002b','#00ae65'].forEach((k,i)=>{c.fillStyle=k;c.fillRect(0,i*h/3,w,h/3+1)});c.fillStyle='#fff';c.beginPath();c.arc(w/2-16,h/2,48,0,7);c.fill();c.fillStyle='#e4002b';c.beginPath();c.arc(w/2-4,h/2,40,0,7);c.fill();c.fillStyle='#fff';c.beginPath();for(let i=0;i<16;i++){const a=i*Math.PI/8,r=i%2?13:27;c.lineTo(w/2+42+Math.cos(a)*r,h/2+Math.sin(a)*r)}c.fill()});
   const m=std({map:tx,side:T.DoubleSide,roughness:.8,emissiveMap:tx});m.emissive=new T.Color(0xffffff);m.emissiveIntensity=0;m.userData.night=.55;nightMats.push(m);
   m.onBeforeCompile=s=>{s.uniforms.uT=LMU.uT;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uT;').replace('#include <beginnormal_vertex>',`float k0=uv.x;float ph=position.x*.13-uT*2.6+position.y*.05;vec3 objectNormal=normalize(vec3(-cos(ph)*.55*k0,0.,1.));`).replace('#include <begin_vertex>',`vec3 transformed=position;transformed.z+=sin(ph)*4.2*k0+sin(ph*2.3+1.)*1.1*k0;transformed.y-=k0*k0*5.;`)};
   const f=add(new T.PlaneGeometry(70,35,50,16).translate(35,0,0),m,x+1,y+143,z,.5);f.frustumCulled=false;solids.push([x,z,2,y,y+162]);}
  /* Kristal zal */
  if(!ABD.has(...ctr(LM.kristal))){const [x,z]=ctr(LM.kristal),y=ground(x,z)-1;const m=std({color:0xaebfcc,metalness:.55,roughness:.22,flatShading:true});m.emissive=new T.Color(0x2080ff);m.userData.night=.28;nightMats.push(m);
   const n=44,rows=5,p=[],idx=[],R=i=>{const a=i/n*Math.PI*2;const c=Math.cos(a),s=Math.sin(a),k=Math.pow(Math.pow(Math.abs(c),3)+Math.pow(Math.abs(s),3),-1/3);return[c*k*90,s*k*70]};
   const h=[0,9,18,25,27],o=[.94,1.03,1.05,.96,.62];for(let j=0;j<rows;j++)for(let i=0;i<n;i++){const[a,b]=R(i+(j%2)*.5),q=j&&j<4?Math.sin(i*2.4+j*5)*.035:0;p.push(a*(o[j]+q),h[j]+(j>1?Math.sin(i*1.7+j)*1.6:0),b*(o[j]+q))}
   for(let j=0;j<rows-1;j++)for(let i=0;i<n;i++){const a=j*n+i,b=j*n+(i+1)%n,c=a+n,d=b+n;j%2?idx.push(a,c,d,a,d,b):idx.push(a,c,b,b,c,d)}const top=p.length/3;p.push(0,30,0);for(let i=0;i<n;i++)idx.push((rows-1)*n+i,top,(rows-1)*n+(i+1)%n);
   let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);g=g.toNonIndexed();g.computeVertexNormals();add(g,m,x,y,z);ticks.push(t=>m.emissive.setHSL((t*.03)%1,.85,.5));solids.push([x,z,72,y,y+27]);}
  /* Heydər Əliyev Mərkəzi */
  if(!ABD.has(...ctr(LM.ham))){const F=LM.ham,[x,z]=ctr(F),y=ground(x,z);let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(const[a,b]of F){x0=Math.min(x0,a);x1=Math.max(x1,a);z0=Math.min(z0,b);z1=Math.max(z1,b)}
   const ins=(a,b)=>{let c=false,d=1e9;for(let i=0,j=F.length-1;i<F.length;j=i++){const[px,pz]=F[i],[qx,qz]=F[j];if((pz>b)!==(qz>b)&&a<(qx-px)*(b-pz)/(qz-pz)+px)c=!c;const dx=qx-px,dz=qz-pz;let t=((a-px)*dx+(b-pz)*dz)/(dx*dx+dz*dz);t=Math.max(0,Math.min(1,t));d=Math.min(d,Math.hypot(a-px-dx*t,b-pz-dz*t))}return c?d:-d};
   const N=150,W=x1-x0+70,D=z1-z0+70,g=new T.PlaneGeometry(W,D,N,N).rotateX(-Math.PI/2),P=g.attributes.position,mx=(x0+x1)/2,mz=(z0+z1)/2,ss=(a,b,t)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t)};
   for(let i=0;i<P.count;i++){const a=P.getX(i)+mx,b=P.getZ(i)+mz,d=ins(a,b),s=((a-x)*.72-(b-z)*.69)/80,q=((a-x)*.69+(b-z)*.72)/80;
     const crest=56*Math.exp(-Math.pow((s-.12)*1.55,2))*Math.pow(ss(-3,34,d),.75),fold=12*Math.sin(s*4.2+q*1.7+.6)*ss(2,26,d),lip=9*Math.exp(-Math.pow((s+.75)*2.2,2))*ss(-6,16,d);
     const sk=d<0?2.6*Math.exp(d/9)*(1+Math.sin(a*.05)*.4):2.6;P.setXYZ(i,a-x,Math.max(d<-28?-3:.05,sk+Math.max(0,crest+fold+lip)-(d<0?1.2:0))+(ground(a,b)-y)*(d<0?1:.2),b-z)}
   g.computeVertexNormals();const m=std({color:0xd2d0cb,roughness:.35,side:T.DoubleSide});m.onBeforeCompile=s=>{Object.assign(s.uniforms,LMU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vQ;varying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvQ=position;vO=normal;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uNight;varying vec3 vQ;varying vec3 vO;').replace('#include <color_fragment>',`float st=1.-abs(vO.y);vec2 g=abs(fract(vQ.xz/vec2(6.,3.))-.5);float a=fwidth(vQ.x)+fwidth(vQ.z);diffuseColor.rgb*=1.-.12*smoothstep(.485,.5,max(g.x,g.y))*clamp(1.-a,0.,1.);
     float gl=smoothstep(.70,.78,st)*step(4.,vQ.y);vec2 q=abs(fract(vec2(vQ.x+vQ.z,vQ.y)/vec2(2.4,4.))-.5);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.06,.09,.11),vec3(.75),smoothstep(.46,.49,max(q.x,q.y))),gl);`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=diffuseColor.rgb*vec3(.8,.88,1.)*uNight*.38+gl*vec3(1.,.75,.45)*uNight*.7;')};
   add(g,m,x,y,z);solids.push([x,z,38,y,y+40]);
   const tx=canvasTex(512,128,(c,w,h)=>{c.font='700 96px sans-serif';c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.fillText('BAKI',w/2,h/2)})}
  /* Bakı gözü 60 m */
  {const x=30,z=1262,y=Math.max(ground(x,z),-25.5),w=new T.Group(),lm=glow(std({color:0xffffff,roughness:.4}),0xff4fa0,2.2),R=28;w.add(new T.Mesh(new T.TorusGeometry(R,.32,8,96),lm),new T.Mesh(new T.TorusGeometry(R,.32,8,96).translate(0,0,1.8),lm),new T.Mesh(new T.TorusGeometry(R-3,.2,6,96).translate(0,0,.9),lm));
   const sp=[];for(let i=0;i<30;i++){const a=i/30*Math.PI*2;const g=new T.CylinderGeometry(.09,.09,R,4).translate(0,R/2,0).rotateZ(a);g.translate(0,0,.9);sp.push(g)}w.add(new T.Mesh(mergeGeometries(sp),steel));
   const cg=[],cab=glow(std({color:0x9fc4d6,metalness:.4,roughness:.1}),0xfff0d0,.6);for(let i=0;i<30;i++){const c=new T.Mesh(new T.CapsuleGeometry(1.15,1.2,4,10),cab);cg.push(c);w.add(c)}
   w.add(new T.Mesh(new T.CylinderGeometry(1.6,1.6,5,20).rotateX(Math.PI/2).translate(0,0,.9),dark));w.traverse(o=>o.castShadow=true);
   const g=new T.Group();g.position.set(x,y+31.5,z);g.rotation.y=1.25;g.add(w);G.add(g);for(const s of[-1,1])for(const f of[-1,1]){const l=new T.Mesh(new T.CylinderGeometry(.5,.8,34,10),white);l.position.set(s*7,-15.5,.9+f*3.4);l.rotation.z=s*.44;l.castShadow=true;g.add(l)}
   add(new T.BoxGeometry(26,1.6,14),white,x,y+.6,z,1.25);
   ticks.push(t=>{const a=t*.035;w.rotation.z=a;cg.forEach((c,i)=>{const b=i/30*Math.PI*2;c.position.set(-Math.sin(b)*(R+1.6),Math.cos(b)*(R+1.6),.9);c.rotation.z=-a});lm.emissive.setHSL((t*.05)%1,.9,.55)});}
  /* Xalça muzeyi — bükülmüş xalça */
  if(!ABD.has(-140,692)){const x=-140,z=692,y=ground(x,z);const tx=canvasTex(1024,512,(c,w,h)=>{c.fillStyle='#8d2b22';c.fillRect(0,0,w,h);const B=['#e3c98f','#23344f','#b8652f','#e9ddc0','#5b2a22'];for(let k=0;k<4;k++){c.strokeStyle=B[k];c.lineWidth=10;c.strokeRect(14+k*18,14+k*18,w-28-k*36,h-28-k*36)}for(let i=0;i<7;i++)for(let j=0;j<3;j++){const X=130+i*128,Y=128+j*128;for(let r=0;r<4;r++){c.fillStyle=B[(r+i+j)%5];const s=52-r*13;c.beginPath();c.moveTo(X,Y-s);c.lineTo(X+s,Y);c.lineTo(X,Y+s);c.lineTo(X-s,Y);c.fill()}c.fillStyle='#e9ddc0';for(let q=0;q<4;q++)c.fillRect(X+(q%2?44:-56),Y+(q>1?44:-56),12,12)}});
   const m=std({map:tx,roughness:.9,side:T.DoubleSide});const L=88,g=surf(80,4,(u,v)=>{const a=u*Math.PI*2*1.32-2.3,r=13.5-u*3.6;return[(v-.5)*L,14+Math.sin(a)*r,Math.cos(a)*r]});g.attributes.uv.array.forEach((_,i,A)=>{if(i%2===0){const u=A[i];A[i]=A[i+1]*1;A[i+1]=u*2.4}});tx.wrapS=tx.wrapT=T.RepeatWrapping;add(g,m,x,y,z,-.15);
   const gl=glow(std({color:0x6f8d9b,metalness:.6,roughness:.15}),0xffd9a0,.4);add(new T.BoxGeometry(L+22,7,30),gl,x,y+3.3,z,-.15);add(new T.CylinderGeometry(9.8,9.8,L-.8,40).rotateZ(Math.PI/2),gl,x,y+14,z,-.15);solids.push([x-28,z-4,14,y,y+27],[x,z,14,y,y+27],[x+28,z+4,14,y,y+27]);}
  /* Dəniz Mall — nilufər */
  if(!ABD.has(...ctr(LM.denizmall))){const[x,z]=ctr(LM.denizmall),y=Math.max(ground(x,z),-25.8);add(new T.CylinderGeometry(76,80,11,56),glow(std({color:0xcfd6d8,metalness:.3,roughness:.3}),0xffe2b0,.35),x,y+4,z);
   const m=glow(std({color:0xf7f7f4,roughness:.4,side:T.DoubleSide}),0xbfd8ff,.10);for(let i=0;i<8;i++){const a=i*Math.PI/4;const g=surf(20,24,(u,v)=>{const s=(u-.5)*2,w=30*Math.sin(Math.min(1,v*1.02)*Math.PI*.96+.12),r=78-v*52-Math.pow(1-v,2)*4,h=9+Math.sin(v*Math.PI*.56)*27-s*s*(8+v*5);const p=s*w;return[r,Math.max(4,h),p]});add(g,m,x,y,z,a);const g2=surf(16,20,(u,v)=>{const s=(u-.5)*2,w=17*Math.sin(v*Math.PI*.93+.18),r=48-v*38,h=26+Math.sin(v*Math.PI*.55)*18-s*s*5;return[r,h,s*w]});add(g2,m,x,y,z,a+Math.PI/8)}solids.push([x,z,77,y,y+26]);}
  /* Aypara oteli */
  if(!ABD.has(...ctr(LM.aypara))){const[x,z]=ctr(LM.aypara),y=Math.max(ground(x,z),-26);const m=std({color:0x8fa9b8,metalness:.6,roughness:.15});m.userData.night=1;const tx=canvasTex(256,512,(c,w,h)=>{c.fillStyle='#000';c.fillRect(0,0,w,h);for(let j=0;j<64;j++)for(let i=0;i<32;i++)if(Math.random()<.45){c.fillStyle=Math.random()<.7?'#ffcf86':'#bcd9ff';c.fillRect(i*8+1,j*8+2,6,4)}});const dt=canvasTex(256,512,(c,w,h)=>{c.fillStyle='#fff';c.fillRect(0,0,w,h);for(let j=0;j<64;j++)for(let i=0;i<32;i++){const g=120+Math.random()*70|0;c.fillStyle=`rgb(${g*.8|0},${g*.95|0},${g})`;c.fillRect(i*8+1,j*8+2,7,5)}});dt.wrapS=dt.wrapT=T.RepeatWrapping;m.map=dt;m.emissiveMap=tx;m.emissive=new T.Color(0xffffff);m.emissiveIntensity=0;nightMats.push(m);tx.wrapS=tx.wrapT=T.RepeatWrapping;
   const g=surf(4,90,(u,v)=>{const a=Math.PI*(1.06-v*1.12),R=88,th=13+20*Math.sin(v*Math.PI),c=[[1,-1],[1,1],[0,1],[0,-1],[1,-1]][Math.round(u*4)];const r=R-(1-c[0])*th;return[Math.cos(a)*r,Math.max(-4,Math.sin(a)*r*1.62+24),c[1]*15]});const g2=g.toNonIndexed();g2.computeVertexNormals();const uv=g2.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*4,uv.getY(i)*7);m.side=T.DoubleSide;add(g2,m,x,y,z,-.35);solids.push([x-75,z-27,15,y,y+90],[x+75,z+27,15,y,y+90]);}
  /* Hökumət Evi */
  if(!ABD.has(...ctr(LM.hokumet))){const F=LM.hokumet,[x,z]=ctr(F),y=ground(x,z)-1,m=glow(std({color:0xd9bf8e,roughness:.9}),0xffb866,.13),an=-.41;const dk=std({color:0x2a2119,roughness:.4}),bx=(w,h,d,px,py,pz,mt=m)=>{const g=new T.BoxGeometry(w,h,d).translate(px,py+h/2,pz);return[g,mt]};const L=[],W=[];
   const put=([g,mt])=>(mt===m?L:W).push(g);
   put(bx(104,30,24,0,0,16));for(const s of[-1,1]){put(bx(20,34,66,s*42,0,0));put(bx(15,9,15,s*42,34,-22));put(bx(10,6,10,s*42,43,-22));put(bx(15,9,15,s*42,34,20));put(bx(10,6,10,s*42,43,20))}
   put(bx(34,44,30,0,0,12));put(bx(24,9,22,0,44,12));put(bx(14,6,14,0,53,12));
   for(let f=0;f<7;f++)for(let i=0;i<30;i++){put(bx(1.5,2.4,.4,-46+i*3.17,3+f*4,28.2,dk));if(Math.abs(-46+i*3.17)<31&&Math.abs(-46+i*3.17)>17)put(bx(1.5,2.4,.4,-46+i*3.17,3+f*4,3.8,dk))}
   for(const s of[-1,1])for(let f=0;f<8;f++)for(let i=0;i<17;i++){put(bx(.4,2.4,1.5,s*52.1,3+f*4,-29+i*3.6,dk));if(i<9)put(bx(.4,2.4,1.5,s*31.9,3+f*4,-29+i*3.6,dk))}
   for(let i=0;i<5;i++)put(bx(4,24,.6,-12+i*6,8,-3.2,dk));for(let i=0;i<6;i++)put(bx(1.6,30,1.6,-15+i*6,4,-5));
   put(bx(110,1.2,70,0,-.2,0));const gA=mergeGeometries(L),gB=mergeGeometries(W);add(gA,m,x,y,z,an+Math.PI);add(gB,glow(dk,0xffc070,.5),x,y,z,an+Math.PI);solids.push([x-38,z+16,14,y,y+40],[x+38,z-16,14,y,y+40],[x,z,16,y,y+50]);}
  return{group:G,solids}}
