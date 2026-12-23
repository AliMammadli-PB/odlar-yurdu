// ===================== ÇEKİRDEK =====================
const $=i=>document.getElementById(i),clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,lerp=(a,b,k)=>a+(b-a)*k,sst=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},damp=(a,b,l,dt)=>lerp(a,b,1-Math.exp(-l*dt)),wrap=a=>{a=(a+Math.PI)%(2*Math.PI);if(a<0)a+=2*Math.PI;return a-Math.PI},{sin,cos,PI,abs,min,max,sqrt,floor,exp,pow,hypot,atan2,random}=Math;
const V3=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),V2=(x=0,y=0)=>new T.Vector2(x,y),V4=(x=0,y=0,z=0,w=0)=>new T.Vector4(x,y,z,w);
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const QS=new URLSearchParams(location.search),MOB=matchMedia('(pointer:coarse)').matches&&!matchMedia('(pointer:fine)').matches;
const TIERS=[{pr:1,cs:.25,cst:24,fft:128,refl:.25,sh:1024,ms:2,ls:3},{pr:1,cs:.36,cst:38,fft:128,refl:.33,sh:1536,ms:2,ls:4},{pr:1,cs:.45,cst:52,fft:256,refl:.42,sh:2048,ms:2,ls:5},{pr:1,cs:.5,cst:68,fft:256,refl:.5,sh:4096,ms:4,ls:6}];
let QL=QS.has('q')?+QS.get('q'):(()=>{try{const v=localStorage.getItem('odlar.keyfiyyet');if(v!==null&&v!=='')return clamp(+v|0,0,3)}catch(_){}return MOB?0:3})();const Q={...TIERS[QL]};
const canvas=$('c');let R;
try{R=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',alpha:false,stencil:false,depth:false})}catch(e){$('ld').textContent='Bu brauzerdə WebGL2 açılmadı. Aparat sürətləndirməsini yandırıb yenidən yoxla.';throw e}
R.autoClear=false;R.toneMapping=T.NoToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;R.info.autoReset=false;
const gl=R.getContext(),F32=!!gl.getExtension('EXT_color_buffer_float')&&!!gl.getExtension('OES_texture_float_linear');
const scene=new T.Scene(),cam=new T.PerspectiveCamera(60,1,.6,24000);
// ortak uniformlar
const U={uTime:{value:0},uSun:{value:V3(0,1,0)},uSunC:{value:new T.Color()},uMoon:{value:V3(0,1,0)},uKey:{value:V3(0,1,0)},uKeyC:{value:new T.Color()},uEs:{value:V2(20,.0)},uCam:{value:V3()},uSky:{value:null},uTr:{value:null},uMS:{value:null},uFog:{value:1/8500},uWx:{value:null},uN3:{value:null},uWind:{value:V2()},uCov:{value:.5},uH:{value:null},uTS:{value:null},uCSh:{value:null},uB:{value:Array.from({length:7},()=>V4(0,0,0,0))},uEnv:{value:null},uAmbUp:{value:new T.Color()},uAmbDn:{value:new T.Color()},uNight:{value:0},uExp:{value:1},uAur:{value:0},uCity:{value:0},uNe:{value:1}};
const fsS=new T.Scene(),fsC=new T.OrthographicCamera(-1,1,1,-1,0,1),tri=new T.Mesh(new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3)));tri.frustumCulled=false;fsS.add(tri);
function pass(fs,u,o={}){const m=new T.RawShaderMaterial({glslVersion:T.GLSL3,vertexShader:'precision highp float;in vec3 position;out vec2 vUv;void main(){vUv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;in vec2 vUv;\n'+(o.mrt?'layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;\n':'out vec4 o;\n')+fs,uniforms:u,depthTest:false,depthWrite:false,blending:o.blend||T.NoBlending,defines:o.defines||{},...(o.x||{})});
  const f=(rt,layer=0)=>{tri.material=m;R.setRenderTarget(rt,layer);R.render(fsS,fsC)};f.m=m;f.u=u;return f}
const RT=(w,h,o={})=>new T.WebGLRenderTarget(max(1,w|0),max(1,h|0),{type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter,...o});

// ===================== GÖKYÜZÜ (Hillaire tarzı atmosfer) =====================
const G_ATM=`
const float PI=3.14159265;const float Rg=6360.,Rt=6460.;const vec3 bR=vec3(5.802,13.558,33.1)*1e-3;const float bMs=3.996e-3,bMe=4.44e-3;const vec3 bO=vec3(.65,1.881,.085)*1e-3;
uniform sampler2D uTr,uMS;
void med(float h,out vec3 sR,out float sM,out vec3 ex){float r=exp(-h/8.),m=exp(-h/1.2)*1.7;sR=bR*r;sM=bMs*m;ex=sR+bMe*m+bO*max(0.,1.-abs(h-25.)/15.);}
vec2 trUv(float r,float mu){float H=sqrt(Rt*Rt-Rg*Rg),rho=sqrt(max(0.,r*r-Rg*Rg));float d=max(0.,-r*mu+sqrt(max(0.,r*r*(mu*mu-1.)+Rt*Rt)));float a=Rt-r;return vec2((d-a)/(rho+H-a),rho/H);}
vec3 Tr(float r,float mu){float mh=-sqrt(max(0.,1.-(Rg/r)*(Rg/r)));return texture(uTr,trUv(r,mu)).rgb*smoothstep(mh-.012,mh+.008,mu);}
float sph(vec3 o,vec3 d,float R){float b=dot(o,d),c=dot(o,o)-R*R,q=b*b-c;if(q<0.)return -1.;q=sqrt(q);float t0=-b-q,t1=-b+q;return t0>0.?t0:t1>0.?t1:-1.;}
float pR(float c){return 3./(16.*PI)*(1.+c*c);}float pM(float c){const float g=.8;return 3./(8.*PI)*((1.-g*g)*(1.+c*c))/((2.+g*g)*pow(1.+g*g-2.*g*c,1.5));}`;
const G_SKY=`uniform sampler2D uSky;
vec3 sky(vec3 d){float l=asin(clamp(d.y,-1.,1.));return texture(uSky,vec2(atan(d.z,d.x)/6.2831853+.5,.5+.5*sign(l)*sqrt(abs(l)/1.5707963))).rgb;}`;
const G_FOG=`uniform float uFog;
vec3 fogT(float d,float y0,float y1){const float hs=520.;float a=exp(-max(y0,0.)/hs),b=exp(-max(y1,0.)/hs),q=y1-y0;float m=abs(q)>2.?hs*(a-b)/q:a;return exp(-d*max(m,.02)*uFog*vec3(.72,.95,1.3));}
vec3 fogC(vec3 d){return sky(normalize(vec3(d.x,max(d.y,0.)*.6+.035,d.z)));}`;
class Sky{constructor(){
  const o={type:T.HalfFloatType};this.tr=RT(256,64,o);this.ms=RT(32,32,o);this.lut=RT(256,144,{...o,wrapS:T.RepeatWrapping});U.uTr.value=this.tr.texture;U.uMS.value=this.ms.texture;U.uSky.value=this.lut.texture;
  pass(G_ATM.replace('uniform sampler2D uTr,uMS;','uniform sampler2D uX,uY;\n#define uTr uX\n')+`void main(){float H=sqrt(Rt*Rt-Rg*Rg),rho=H*vUv.y,r=sqrt(rho*rho+Rg*Rg),a=Rt-r,d=a+vUv.x*(rho+H-a);float mu=d<=0.?1.:(H*H-rho*rho-d*d)/(2.*r*d);mu=clamp(mu,-1.,1.);vec3 s=vec3(0.);float dt=d/40.;for(int i=0;i<40;i++){float t=(float(i)+.5)*dt;float h=sqrt(r*r+t*t+2.*r*mu*t)-Rg;vec3 sR,e;float sM;med(h,sR,sM,e);s+=e*dt;}o=vec4(exp(-s),1.);}`,{uX:{value:null}})(this.tr);
  pass(G_ATM+`void main(){float mu=vUv.x*2.-1.,r=Rg+.01+vUv.y*(Rt-Rg-.02);vec3 S=vec3(0.,mu,sqrt(max(0.,1.-mu*mu))),O=vec3(0.,r,0.),L2=vec3(0.),F=vec3(0.);
   for(int i=0;i<8;i++)for(int j=0;j<8;j++){float th=PI*2.*(float(i)+.5)/8.,ph=acos(1.-2.*(float(j)+.5)/8.);vec3 d=vec3(sin(ph)*cos(th),cos(ph),sin(ph)*sin(th));float tg=sph(O,d,Rg),tt=sph(O,d,Rt);float tm=tg>0.?tg:tt,dt=tm/20.;vec3 th3=vec3(1.),l=vec3(0.),f=vec3(0.);
    for(int k=0;k<20;k++){vec3 p=O+d*(float(k)+.3)*dt;float rr=length(p);vec3 sR,e;float sM;med(rr-Rg,sR,sM,e);vec3 sT=exp(-e*dt),sc=sR+sM;vec3 si=sc*Tr(rr,dot(p,S)/rr)/(4.*PI);l+=th3*(si-si*sT)/e;f+=th3*(sc-sc*sT)/e;th3*=sT;}
    if(tg>0.){vec3 p=normalize(O+d*tg);l+=th3*Tr(Rg+.01,dot(p,S))*max(dot(p,S),0.)*.18/PI;}L2+=l/64.;F+=f/64.;}
   o=vec4(L2/(1.-F),1.);}`,{uTr:U.uTr,uMS:{value:null}})(this.ms);
  this.view=pass(G_ATM+`uniform vec3 uSun,uMoon;uniform vec2 uEs;uniform float uAlt;
   void main(){float az=(vUv.x-.5)*2.*PI,q=vUv.y*2.-1.,el=sign(q)*q*q*PI*.5;vec3 d=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az)),O=vec3(0.,Rg+uAlt,0.);float tg=sph(O,d,Rg),tt=sph(O,d,Rt),tm=tg>0.?tg:tt;vec3 T3=vec3(1.),L=vec3(0.);float cs=dot(d,uSun),cm=dot(d,uMoon);float t0=0.;
    for(int i=0;i<30;i++){float f=(float(i)+1.)/30.;float t1=tm*f*f,dt=t1-t0;vec3 p=O+d*(t0+dt*.4);t0=t1;float r=length(p);vec3 up=p/r;vec3 sR,e;float sM;med(r-Rg,sR,sM,e);vec3 sT=exp(-e*dt);
     float ms=dot(up,uSun),mm=dot(up,uMoon),hv=(r-Rg)/(Rt-Rg);
     vec3 S=uEs.x*((sR*pR(cs)+sM*pM(cs))*Tr(r,ms)+(sR+sM)*texture(uMS,vec2(ms*.5+.5,hv)).rgb);
     S+=uEs.y*vec3(.55,.75,1.)*((sR*pR(cm)+sM*pM(cm))*Tr(r,mm)+(sR+sM)*texture(uMS,vec2(mm*.5+.5,hv)).rgb);
     L+=T3*(S-S*sT)/e;T3*=sT;}
    o=vec4(min(L,vec3(60.)),1.);}`,{uTr:U.uTr,uMS:U.uMS,uSun:U.uSun,uMoon:U.uMoon,uEs:U.uEs,uAlt:{value:.2}})}
  // güneş ışığının yerdeki rengi (CPU)
  trans(mu,h=.05){const Rg=6360,Rt=6460,r=Rg+h,d=-r*mu+sqrt(max(0,r*r*(mu*mu-1)+Rt*Rt)),N=50;let a=[0,0,0];const mh=-sqrt(max(0,1-(Rg/r)**2));if(mu<mh-.02)return[0,0,0];for(let i=0;i<N;i++){const t=(i+.5)*d/N,q=max(0,sqrt(r*r+t*t+2*r*mu*t)-Rg),R_=exp(-q/8),M=exp(-q/1.2)*1.7*4.44e-3,O=max(0,1-abs(q-25)/15);a[0]+=(5.802e-3*R_+M+.65e-3*O)*d/N;a[1]+=(13.558e-3*R_+M+1.881e-3*O)*d/N;a[2]+=(33.1e-3*R_+M+.085e-3*O)*d/N}const s=sst(mh-.012,mh+.012,mu);return a.map(x=>exp(-x)*s)}
  update(){this.view.u.uAlt.value=max(.02,cam.position.y/1000);this.view(this.lut)}
}

// ===================== BULUTLAR =====================
const CB=470,CT=1180;
const G_NOISE3=`vec3 h33(vec3 p){uvec3 q=uvec3(ivec3(p))*uvec3(1597334673u,3812015801u,2798796415u);q=(q.x^q.y^q.z)*uvec3(1597334673u,3812015801u,2798796415u);return vec3(q)/4294967295.;}
float wor(vec3 p,float f){p*=f;vec3 i=floor(p),r=p-i;float m=1.;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){vec3 o=vec3(x,y,z);vec3 d=o+h33(mod(i+o,f)+.5)-r;m=min(m,dot(d,d));}return 1.-sqrt(m);}
float gn(vec3 p,float f){p*=f;vec3 i=floor(p),r=p-i,u=r*r*r*(r*(r*6.-15.)+10.);float s=0.;for(int k=0;k<8;k++){vec3 o=vec3(k&1,(k>>1)&1,k>>2);vec3 g=h33(mod(i+o,f)+.5)*2.-1.;vec3 w=mix(1.-u,u,o);s+=w.x*w.y*w.z*dot(g,r-o);}return s;}`;
const G_CLOUD=`uniform highp sampler3D uN3;uniform sampler2D uWx;uniform vec2 uWind;uniform float uCov;
const float CB=${CB}.,CT=${CT}.;
float rm(float x,float a,float b){return clamp((x-a)/(b-a),0.,1.);}
float cdens(vec3 p,bool hi){float h=(p.y-CB)/(CT-CB);if(h<=0.||h>=1.)return 0.;vec2 q=p.xz+uWind;vec4 w=textureLod(uWx,q/11000.,0.);float c=clamp(w.r+(uCov-.5)*1.3,0.,1.);if(c<.02)return 0.;float top=.28+.72*w.g*smoothstep(.1,.75,c);float pr=smoothstep(0.,.09,h)*smoothstep(top,top*.45,h);
 vec3 s=vec3(q.x,p.y*1.25,q.y);float b=textureLod(uN3,s/1650.,0.).r;float d=rm(b*pr,1.-c*.93,1.);if(d<=0.)return 0.;
 if(hi){vec3 e=textureLod(uN3,(s+vec3(uWind.x*.6,0.,0.))/310.,0.).rgb;float n=mix(e.g,1.-e.g,clamp(h*4.,0.,1.));d=rm(d,(1.-n)*.42*(1.-d*.6),1.);float n2=textureLod(uN3,s/83.,0.).b;d=rm(d,(1.-n2)*.16*(1.-d),1.);}
 return d*c;}`;
const G_CSH=`uniform sampler2D uCSh;uniform vec3 uKey;
float cloudSh(vec3 p){float t=(${CB}.-p.y)/max(uKey.y,.10);vec2 q=(p.xz+uKey.xz*max(t,0.))/14000.;float s=texture(uCSh,q+.5).r;return p.y>${CB}.?mix(s,1.,smoothstep(${CB}.,${CT}.,p.y)):s;}`;
class Clouds{constructor(){
  const N=QL<1?64:128;this.n3=new T.WebGL3DRenderTarget(N,N,N,{type:T.UnsignedByteType,format:T.RGBAFormat,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false});const tx=this.n3.texture;tx.wrapS=tx.wrapT=tx.wrapR=T.RepeatWrapping;
  this.gen=pass(G_NOISE3+`uniform float uZ;void main(){vec3 p=vec3(vUv,uZ);float w=wor(p,5.)*.55+wor(p,10.)*.28+wor(p,20.)*.17;float g=0.,a=.5,f=5.;for(int i=0;i<4;i++){g+=a*gn(p,f);f*=2.;a*=.52;}g=clamp(g*1.05+.52,0.,1.);float pw=clamp((g-(-(1.-w)))/(1.+(1.-w))*1.,0.,1.);pw=mix(g,1.,w*.0)*0.+clamp(w+(g-.5)*.85,0.,1.);
   float w2=wor(p,6.)*.6+wor(p,12.)*.28+wor(p,24.)*.12;float w3=wor(p,8.)*.65+wor(p,16.)*.35;o=vec4(pw,w2,w3,1.);}`,{uZ:{value:0}});this.N=N;this.z=0;U.uN3.value=tx;
  this.wx=RT(512,512,{type:T.UnsignedByteType,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping});pass(G_NOISE3+`void main(){vec3 p=vec3(vUv,.37);float a=gn(p,4.)*.6+gn(p,9.)*.35+gn(p+.31,19.)*.22;float w=wor(p,7.)*.7+wor(p,15.)*.3;float c=smoothstep(.16,.74,w*.62+a*.95+.14);float t=clamp(.5+gn(p+.7,5.)*1.5+(w-.5)*.6,0.,1.);o=vec4(c,t,0.,1.);}`,{})(this.wx);U.uWx.value=this.wx.texture;
  this.sh=RT(512,512,{type:T.HalfFloatType,format:T.RGBAFormat});U.uCSh.value=this.sh.texture;
  this.shP=pass(G_CLOUD+`uniform vec3 uKey;void main(){vec2 q=(vUv-.5)*14000.;vec3 d=normalize(vec3(uKey.x,max(uKey.y,.10),uKey.z));float s=0.;float dt=(CT-CB)/6./max(d.y,.22);for(int i=0;i<6;i++){float t=(float(i)+.5)*dt;s+=cdens(vec3(q.x,CB,q.y)+d*t,false)*dt;}o=vec4(mix(.0,1.,exp(-s*.022)));}`,{uN3:U.uN3,uWx:U.uWx,uWind:U.uWind,uCov:U.uCov,uKey:U.uKey});
  const LIGHT=`uniform vec3 uKey;uniform vec3 uCK,uAmbUp,uAmbDn,uCityC;
float hg(float c,float g){return (1.-g*g)/(12.566*pow(1.+g*g-2.*g*c,1.5));}
vec3 clight(vec3 p,float d,float ct,float h){float s=0.,dt=14.;vec3 q=p;for(int i=0;i<LS;i++){q+=uKey*dt;s+=cdens(q,i<2)*dt;dt*=2.05;}float tau=s*SIG;
 float L=0.,a=1.,b=1.,g=1.;for(int k=0;k<3;k++){L+=a*exp(-tau*b)*(mix(hg(ct,.78*g),hg(ct,-.22*g),.35));a*=.52;b*=.32;g*=.55;}
 float pw=mix(1.,1.-exp(-d*SIG*60.),.55*smoothstep(.6,-.4,ct));
 return uCK*L*pw*3.4+mix(uAmbDn,uAmbUp,smoothstep(0.,.75,h))*(.55+.45*h)*(.35+.65*exp(-d*3.))+uCityC*(1.-h)*(1.-h);}
vec4 march(vec3 ro,vec3 rd,float tmax,float jit,int N,out float dm){dm=1e5;float t0,t1;if(abs(rd.y)<1e-4)rd.y=1e-4;float a=(CB-ro.y)/rd.y,b=(CT-ro.y)/rd.y;t0=max(min(a,b),0.);t1=min(max(a,b),tmax);if(t1<=t0||t0>16000.)return vec4(0.,0.,0.,1.);t1=min(t1,t0+7500.);
 float ct=dot(rd,uKey);vec3 C=vec3(0.);float Tm=1.,wd=0.,w=0.;float base=max(9.,(t1-t0)/float(N)*.55);float t=t0+jit*(base+t0*.004);int zc=0;
 for(int i=0;i<N;i++){if(t>t1||Tm<.015)break;vec3 p=ro+rd*t;float st=base+t*.009;float d=cdens(p,true);
  if(d>.003){float h=(p.y-CB)/(CT-CB);float sg=d*SIG;vec3 L=clight(p,d,ct,h);float e=exp(-sg*st);float k=Tm*(1.-e);C+=k*L;wd+=k*t;w+=k;Tm*=e;zc=0;t+=st*(Tm<.4?1.35:1.);}
  else{zc++;t+=st*(zc>2?2.1:1.);}}
 dm=w>0.?wd/w:t1;Tm=Tm<.02?0.:Tm;return vec4(C,Tm);}`;
  const u={uN3:U.uN3,uWx:U.uWx,uWind:U.uWind,uCov:U.uCov,uKey:U.uKey,uAmbUp:U.uAmbUp,uAmbDn:U.uAmbDn,uCK:{value:new T.Color()},uCityC:{value:new T.Color()},uSky:U.uSky,uFog:U.uFog,uCam:U.uCam,uCSh:U.uCSh};this.cu=u;
  this.main=pass(`#define SIG .052\n#define LS ${Q.ls}\n`+G_CLOUD+LIGHT+G_SKY+G_FOG+G_CSH.replace('uniform vec3 uKey;','')+`uniform vec3 uCam;uniform sampler2D uDepth;uniform mat4 uIV;uniform vec4 uPr;uniform float uFr;uniform int uN;uniform vec3 uKC;
  float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
  void main(){vec2 n=vUv*2.-1.;vec3 v=vec3(n*uPr.xy,-1.);vec3 rd=normalize(mat3(uIV)*v);float z=texture(uDepth,vUv).r;float lz=uPr.z*uPr.w/(uPr.w-z*(uPr.w-uPr.z));float t=z>=1.?1e6:lz*length(v);
   if(t<50.){t=rd.y<0.?uCam.y/-rd.y:1e6;}
   float j=fract(ign(gl_FragCoord.xy)+uFr*.61803399);float dm;vec4 c=march(uCam,rd,t,j,uN,dm);
   vec3 Tf=fogT(dm,uCam.y,uCam.y+rd.y*dm);c.rgb=c.rgb*Tf+fogC(rd)*(1.-Tf)*(1.-c.a);
   // ışık huzmeleri
   float te=min(t,4200.),s=0.;const int G=14;for(int i=0;i<G;i++){float f=(float(i)+j)/float(G);float q=te*f*f;vec3 p=uCam+rd*q;s+=cloudSh(p)*exp(-max(p.y,0.)/420.)*(2.*f)*te/float(G);}
   float ct=dot(rd,uKey);c.rgb+=uKC*(s*uFog*.55)*(hg(ct,.72)+.02)*mix(.35,1.,c.a);
   if(any(isnan(c))||any(isinf(c)))c=vec4(0.,0.,0.,1.);o0=vec4(min(c.rgb,vec3(40.)),c.a);o1=vec4(min(dm,3e4),0.,0.,1.);}`,{...u,uDepth:{value:null},uIV:{value:new T.Matrix4()},uPr:{value:V4()},uFr:{value:0},uN:{value:Q.cst},uKC:U.uKeyC},{mrt:true});
  this.taa=pass(`uniform sampler2D uA,uD,uP;uniform mat4 uPV,uIV;uniform vec4 uPr;uniform vec3 uCam;uniform vec2 uPx;uniform float uK;
  void main(){vec4 c=texture(uA,vUv),m=c,s=c*c;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){if(x==0&&y==0)continue;vec4 q=texture(uA,vUv+vec2(x,y)*uPx);m+=q;s+=q*q;}m/=9.;s=sqrt(max(s/9.-m*m,0.));
   float d=texture(uD,vUv).r;vec3 rd=normalize(mat3(uIV)*vec3((vUv*2.-1.)*uPr.xy,-1.));vec4 h=uPV*vec4(uCam+rd*d,1.);vec2 q=h.xy/h.w*.5+.5;vec4 p=texture(uP,q);p=clamp(p,m-s*1.6-.002,m+s*1.6+.002);float k=(h.w<=0.||q.x<0.||q.y<0.||q.x>1.||q.y>1.)?1.:uK;o=mix(p,mix(c,m,.35),k);}`,{uA:{value:null},uD:{value:null},uP:{value:null},uPV:{value:new T.Matrix4()},uIV:this.main.u.uIV,uPr:this.main.u.uPr,uCam:U.uCam,uPx:{value:V2()},uK:{value:.1}});
  // yansıma/çevre haritası: gökyüzü + bulut (üst yarıküre), şerit şerit yenilenir
  this.env=RT(512,160,{wrapS:T.RepeatWrapping,generateMipmaps:false});U.uEnv.value=this.env.texture;this.ei=0;
  this.envP=pass(`#define SIG .052\n#define LS 3\n`+G_CLOUD+LIGHT+G_SKY+G_FOG+`uniform vec3 uCam;void main(){float az=(vUv.x-.5)*6.2831853,el=vUv.y*vUv.y*1.5707963;vec3 rd=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az)),ro=vec3(uCam.x,min(uCam.y,120.),uCam.z);float dm;vec4 c=march(ro,rd,1e6,.5,30,dm);vec3 Tf=fogT(dm,ro.y,ro.y+rd.y*dm);c.rgb=c.rgb*Tf+fogC(rd)*(1.-Tf)*(1.-c.a);vec3 q=min(sky(rd)*c.a+c.rgb,vec3(30.));o=vec4(any(isnan(q))?vec3(0.):q,1.);}`,{...u});
  this.fr=0;this.pv=new T.Matrix4()}
  gen3(n){for(let i=0;i<n&&this.z<this.N;i++,this.z++){this.gen.u.uZ.value=(this.z+.5)/this.N;this.gen(this.n3,this.z)}return this.z>=this.N}
  size(w,h){this.w=max(8,w*Q.cs|0);this.h=max(8,h*Q.cs|0);[this.a,this.b,this.c].forEach(x=>x&&x.dispose());this.a=RT(this.w,this.h,{count:2});this.b=RT(this.w,this.h);this.c=RT(this.w,this.h);this.first=2;this.taa.u.uPx.value.set(1/this.w,1/this.h)}
  envStrip(all){const e=this.env;if(all){e.scissorTest=false;this.envP(e);return}e.scissorTest=true;e.scissor.set(this.ei*32,0,32,160);this.envP(e);this.ei=(this.ei+1)%16;e.scissorTest=false}
  render(depth){const u=this.main.u;u.uDepth.value=depth;u.uIV.value.copy(cam.matrixWorld);const t=Math.tan(cam.fov*PI/360);u.uPr.value.set(t*cam.aspect,t,cam.near,cam.far);u.uFr.value=(this.fr++)%64;this.main(this.a);
    const q=this.taa.u;q.uA.value=this.a.textures[0];q.uD.value=this.a.textures[1];q.uP.value=this.c.texture;q.uPV.value.copy(this.pv);q.uK.value=this.first-->0?1:.085;if(this.first<0)this.first=0;this.taa(this.b);[this.b,this.c]=[this.c,this.b];this.out=this.c.texture;this.pv.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)}
}
