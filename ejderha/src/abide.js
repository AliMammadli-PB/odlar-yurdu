// ===================== SİMVOL BİNALAR (Blender modelləri) =====================
const ABD={it:[],hid:new Set(),
  async load(){const jr=await fetch('data/abide.json').catch(()=>null);if(!jr||!jr.ok)return;const j=await jr.json(),b=(await unpack('data/abide.bin')).buffer,o=j.off,mk=(A,s,k,off,e,n)=>new T.BufferAttribute(new A(b,off+e.v0*s*A.BYTES_PER_ELEMENT,e.nv*s),s,n);
    for(const e of j.items){const g=new T.BufferGeometry();g.setAttribute('position',mk(Float32Array,3,0,o.p,e));g.setAttribute('normal',mk(Int8Array,4,0,o.n,e,true));g.setAttribute('aC',mk(Uint8Array,4,0,o.c,e,true));g.setAttribute('aU',mk(Uint16Array,4,0,o.u,e));g.setIndex(new T.BufferAttribute(new Uint32Array(b,o.i+e.i0*4,e.ni),1));g.computeBoundingSphere();e.g=g;for(const h of e.hide||[])this.hid.add(h);this.it.push(e)}},
  // köhnə sadə model bu yerdədirsə qurulmasın
  has(x,z,r=48){return this.it.some(e=>e.n!='qala'&&e.r>10&&hypot(e.c[0]-gx(x),e.c[2]-gz(z))<r)},
  tip(n){const e=this.it.find(e=>e.n==n);if(!e)return null;const p=e.g.attributes.position;let k=0;for(let i=1;i<p.count;i++)if(p.getY(i)>p.getY(k))k=i;return V3(p.getX(k),p.getY(k)-.6,p.getZ(k))},
  build(L){const m=this.mat();for(const e of this.it){const o=new T.Mesh(e.g,m);o.name=e.n;o.castShadow=o.receiveShadow=true;L.g.add(o);LMK.add(o);for(const s of e.solids||[])L.OB.push({x:s[0],z:s[1],r:s[2],y0:s[3]-8,y1:s[4]})}},
  mat(){const m=new T.MeshStandardMaterial({roughness:.8,metalness:0,side:T.DoubleSide});return world(m,'abide','attribute vec4 aC,aU;varying vec4 vC,vU;varying vec3 vWp,vNw;','vec3 transformed=position;vWp=(modelMatrix*vec4(position,1.)).xyz;vNw=normal;vC=aC;vU=vec4(aU.xy/50.,aU.zw/65535.);',`varying vec4 vC,vU;varying vec3 vWp,vNw;float gR,gM;vec3 gE;uniform sampler2D uSc;${G_FIRE}
   float ln1(float x,float w,float p){return smoothstep(w+p,w,abs(fract(x)-.5)<0.?0.:.5-abs(fract(x)-.5))*clamp(1.4-p*3.,0.,1.);}`,{
   '#include <map_fragment>':`int id=int(vC.a*255.+.5);vec3 C=vC.rgb*vC.rgb;gE=vec3(0.);gR=.8;gM=0.;float nt=uNight*uNe,u=vU.x,v=vU.y,pp=max(fwidth(u),fwidth(v))+1e-4;bool up=vNw.y>.7;vec2 q=up?vWp.xz:vec2(u,v);float dc=distance(vWp,cameraPosition);
   float n1=fbm(q*.16+3.),lum=dot(C,vec3(.3,.6,.1));
   if(id==0||id==16){vec2 s=vec2(.86,.40);float r=floor(q.y/s.y);vec2 g=vec2(q.x/s.x+mod(r,2.)*.5,q.y/s.y);float f=clamp(1.3-pp*5.,0.,1.);float b=h21(floor(g)+.3);C*=mix(1.,.86+.26*b,f)*(.84+.30*n1);float jn=max(ln1(g.x,.012,pp/s.x),ln1(g.y,.026,pp/s.y));C*=1.-.34*jn*f;C*=1.-.16*smoothstep(.55,.8,fbm(vec2(q.x*1.1,q.y*.08)+7.));gR=.86;}
   else if(id==15){vec2 s=vec2(.74,.42);float r=floor(q.y/s.y+.35*vn(vec2(q.x*.5,3.)));vec2 g=vec2(q.x/s.x+h21(vec2(r,4.))+.4*vn(vec2(q.x*.7,r)),q.y/s.y+.35*vn(vec2(q.x*.5,3.)));float f=clamp(1.3-pp*4.,0.,1.);float b=h21(floor(g));C*=mix(1.,.66+.62*b,f)*(.72+.52*n1);C=mix(C,C*vec3(.92,.86,.78),h21(floor(g)+9.)*f);float jn=max(ln1(g.x,.03,pp/s.x),ln1(g.y,.05,pp/s.y));C*=1.-.5*jn*f;C*=.86+.28*vn(q*5.)*f+.07*(1.-f);gR=.95;}
   else if(id==1){vec2 g=q/vec2(3.,1.5);float jn=max(ln1(g.x,.006,pp/3.),ln1(g.y,.012,pp/1.5));C*=(1.-.20*jn)*(.95+.08*n1);gR=.34;}
   else if(id==2){vec2 g=vec2(u/1.5,v/3.6);float f=clamp(1.5-pp*1.1,0.,1.),mu=max(ln1(g.x,.03,pp/1.5),ln1(g.y,.07,pp/3.6)*1.);float b=h21(floor(g)),b2=h21(vec2(floor(u/6.),floor(v/3.6))+5.);C=mix(C*(.55+.5*b*f),vec3(.30,.32,.34),mu*.8);gR=mix(.05,.35,mu);gM=mix(.82,.5,mu);
     float on=step(b2,.34)*step(.12,b);vec3 lc=mix(vec3(1.,.72,.40),vec3(.85,.93,1.),step(.6,h21(floor(vec2(u/6.,v/3.6))+2.)));gE+=lc*(1.-mu)*mix(.27,on,clamp(1.5-pp*.35,0.,1.))*nt*1.5*(.6+.4*(1.-fract(g.y)));}
   else if(id==3){vec2 g=vec2(u/1.6,v/3.9);float mu=max(ln1(g.x,.03,pp/1.6)*.7,ln1(g.y,.09,pp/3.9));float b=h21(floor(g));C=mix(vec3(.10,.17,.22)*(.8+.45*b),vec3(.42,.46,.48),mu*.75);gR=mix(.06,.3,mu);gM=mix(.86,.6,mu);
     float ph=mod(uTime,60.);float a=vU.z,h=vU.w;vec2 w=vec2(a*13.,h*5.);float n=vn(vec2(w.x+.5*vn(w*1.7+vec2(0.,-uTime*.9)),w.y-uTime*1.15))*.62+vn(vec2(w.x*2.3,w.y*2.1-uTime*2.2))*.38;float f=smoothstep(.18,.95,n*1.35-h*.62+.24);vec3 fl=mix(vec3(.85,.05,.0),vec3(1.,.36,.02),f);fl=mix(fl,vec3(1.,.78,.26),smoothstep(.72,1.,f));fl*=.06+f*f*2.2;
     vec3 fg=h>.66?vec3(0.,.42,.95):h>.33?vec3(.95,.03,.07):vec3(.03,.62,.12);fg*=.55+.45*vn(vec2(a*7.+uTime*.6,h*6.));float wf=smoothstep(40.,42.,ph)*smoothstep(58.,56.,ph);vec3 c=mix(fl,fg,wf);
     vec2 d=abs(fract(vec2(u/1.6,v/1.3))-.5);float px=mix(1.,.35+1.1*step(max(d.x,d.y),.34),clamp(1.6-pp*2.2,0.,1.));gE+=c*px*nt*1.5;}
   else if(id==4){gR=.38;gM=.75;}
   else if(id==5){gR=.28;gM=.9;C=max(C,vec3(.40,.25,.07));}
   else if(id==6){C*=.8+.4*fbm(vec2(q.x*7.,q.y*.7));gR=.7;}
   else if(id==7){vec2 g=vec2(floor(u/3.2),floor(v/3.6));float b=h21(g+2.),b2=h21(g+7.);C=mix(vec3(.018,.024,.030),vec3(.05,.06,.07),b);gR=.07;gM=.25;vec3 lc=mix(vec3(1.,.58,.25),vec3(1.,.80,.55),b2);gE+=lc*mix(.42,step(b,.46),clamp(1.5-pp*.5,0.,1.))*nt*1.5;}
   else if(id==8){gE+=vec3(1.,.70,.36)*nt*7.;C=vec3(.7);gR=.4;}
   else if(id==9){float r=ln1(q.x/.24,.16,pp/.24),r2=ln1(q.y/.36,.10,pp/.36);C*=(1.-.4*r)*(1.-.25*r2)*(.8+.35*n1);gR=.8;}
   else if(id==10){C*=.8+.36*n1;C*=1.-.2*smoothstep(.5,.8,fbm(vec2(q.x*1.2,q.y*.1)));gR=.9;}
   else if(id==11){vec2 g=q/vec2(.9,.6);C*=(1.-.28*max(ln1(g.x,.02,pp/.9),ln1(g.y,.03,pp/.6)))*(.84+.22*h21(floor(g))*clamp(1.-pp*2.,0.,1.)+.14*n1);gR=.82;}
   else if(id==12){vec2 g=q/.3;C*=.88+.24*h21(floor(g))*clamp(1.-pp*4.,0.,1.);gR=.16;}
   else if(id==13){C*=.55+.9*vn(vWp.xz*2.6+vWp.y*1.7);gR=.9;}
   else if(id==14){C=vec3(.02,.09,.10);gR=.05;gM=.1;}
   {float sc=texture2D(uSc,vWp.xz/8192.+.5).r;if(sc>.01){sc=smoothstep(.02,.7,sc+.4*(n1-.5)*sc);C=mix(C,vec3(.020,.017,.015),sc*.86);gE*=1.-sc*(id==3?.75:.97);gM*=1.-sc*.7;gR=mix(gR,.95,sc);}}
   // memarlıq işıqlandırması: aşağıdan isti işıq
   if(id==0||id==15||id==16||id==1||id==5||id==9||id==10||id==12){float sd=1.-abs(vNw.y)*.55,vv=max(v,0.);float sp=.62+.38*cos(u*6.2832/6.5)*exp(-vv*.05);vec3 fc=id==1?vec3(.86,.93,1.):id==15?vec3(1.,.55,.22):vec3(1.,.66,.32);float k=id==1?1.5:2.1;gE+=C*fc*nt*k*(sd*sp*(1.25*exp(-vv*.10)+.55*exp(-vv*.018))+(id==1?.16:.03));}
   gE+=C*fireGl(vWp,vNw)*uNe;diffuseColor.rgb=C;`,
   '#include <roughnessmap_fragment>':'float roughnessFactor=gR;','#include <metalnessmap_fragment>':'float metalnessFactor=gM;','#include <emissivemap_fragment>':'totalEmissiveRadiance+=gE;'})}};
