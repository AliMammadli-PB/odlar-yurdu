// ===================== OKYANUS: FFT dalgaları + ejderhanın bıraktığı halkalar =====================
const OL=[430,71,13.1],RIP=150;
class Ocean{constructor(){
  const N=this.N=Q.fft,FT=F32?T.FloatType:T.HalfFloatType,r=rng(77);this.c=[];const g=9.81,Uw=9.5,Fe=45000,wp=22*pow(g*g/(Uw*Fe),1/3),al=.076*pow(Uw*Uw/(Fe*g),.22),wd=.7;const cut=[0,.42,3.6,1e9];let va=0;
  const gs=()=>{let u=0;while(u<1e-6)u=r();return sqrt(-2*Math.log(u))*cos(2*PI*r())};const NC=QL<1?2:3;this.nc=NC;const raw=[];
  for(let c=0;c<NC;c++){const L=OL[c],dk=2*PI/L,a=new Float32Array(N*N*2);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const kx=(x<N/2?x:x-N)*dk,kz=(y<N/2?y:y-N)*dk,k=hypot(kx,kz);if(k<1e-5||k<cut[c]||k>=(c==NC-1?1e9:cut[c+1]))continue;const w=sqrt(g*k),sg=w<=wp?.07:.09,S=al*g*g/pow(w,5)*exp(-1.25*pow(wp/w,4))*pow(3.3,exp(-((w-wp)**2)/(2*sg*sg*wp*wp))),th=atan2(kz,kx)-wd,cw=cos(th/2),D=pow(abs(cw),2*(w<wp?9:lerp(6,1.6,clamp(k/6)))) *.4+.035,A=sqrt(max(0,2*S*D*(g/(2*w))/k*dk*dk))*exp(-((k/45)**2))/sqrt(2);const i=(y*N+x)*2;a[i]=gs()*A;a[i+1]=gs()*A;va+=2*(a[i]**2+a[i+1]**2)}raw.push(a)}
  const sc=1.75/(4*sqrt(va));
  for(let c=0;c<NC;c++){const a=raw[c],b=new Float32Array(N*N*4);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=y*N+x,j=((N-y)%N)*N+(N-x)%N;b[i*4]=a[i*2]*sc;b[i*4+1]=a[i*2+1]*sc;b[i*4+2]=a[j*2]*sc;b[i*4+3]=-a[j*2+1]*sc}const t=new T.DataTexture(b,N,N,T.RGBAFormat,T.FloatType);t.needsUpdate=true;const o={count:2,type:FT,minFilter:T.NearestFilter,magFilter:T.NearestFilter},q={count:2,minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping};const mk=()=>{const x=RT(N,N,q);x.textures.forEach(t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=c<2?4:2});return x};this.c.push({t,L:OL[c],a:RT(N,N,o),b:RT(N,N,o),o:mk(),p:mk()})}
  this.spec=pass(`uniform sampler2D uH0;uniform float uL,uT,uNn;vec2 cm(vec2 a,vec2 b){return vec2(a.x*b.x-a.y*b.y,a.x*b.y+a.y*b.x);}vec2 im(vec2 a){return vec2(-a.y,a.x);}
   void main(){vec2 n=gl_FragCoord.xy-.5;vec2 k=(n-uNn*step(uNn*.5,n))*6.2831853/uL;float K=length(k);vec4 h0=texelFetch(uH0,ivec2(n),0);if(K<1e-5){o0=o1=vec4(0.);return;}float w=sqrt(9.81*K*(1.+K*K*7.4e-5))*uT;vec2 e=vec2(cos(w),sin(w));vec2 H=cm(h0.xy,vec2(e.x,-e.y))+cm(h0.zw,e);
    vec2 iH=im(H);vec2 Dx=iH*k.x/K,Dz=iH*k.y/K,hx=iH*k.x,hz=iH*k.y,xx=-H*k.x*k.x/K,zz=-H*k.y*k.y/K,xz=-H*k.x*k.y/K;
    o0=vec4(Dx+im(H),Dz+im(hx));o1=vec4(hz+im(xx),zz+im(xz));}`,{uH0:{value:null},uL:{value:1},uT:{value:0},uNn:{value:N}},{mrt:true});
  this.fft=pass(`uniform sampler2D uA,uB;uniform float uS,uNn;uniform int uV;vec4 tw(vec2 t,vec4 b){return vec4(t.x*b.x-t.y*b.y,t.x*b.y+t.y*b.x,t.x*b.z-t.y*b.w,t.x*b.w+t.y*b.z);}
   void main(){ivec2 p=ivec2(gl_FragCoord.xy);float i=float(uV==1?p.y:p.x);float e=floor(i/uS)*(uS*.5)+mod(i,uS*.5);int a=int(e+.5),b=int(e+uNn*.5+.5);ivec2 q0=uV==1?ivec2(p.x,a):ivec2(a,p.y),q1=uV==1?ivec2(p.x,b):ivec2(b,p.y);float g=6.2831853*i/uS;vec2 t=vec2(cos(g),sin(g));o0=texelFetch(uA,q0,0)+tw(t,texelFetch(uA,q1,0));o1=texelFetch(uB,q0,0)+tw(t,texelFetch(uB,q1,0));}`,{uA:{value:null},uB:{value:null},uS:{value:2},uNn:{value:N},uV:{value:0}},{mrt:true});
  this.asm=pass(`uniform sampler2D uA,uB,uP;uniform float uDt;const float l=1.15;void main(){ivec2 p=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(uA,p,0),b=texelFetch(uB,p,0);float J=(1.+l*b.y)*(1.+l*b.z)-l*l*b.w*b.w;float f=texture(uP,vUv).a;f=max(f*exp(-uDt*.55)-uDt*.03,clamp((.62-J)*1.9,0.,1.));o0=vec4(a.x*l,a.y,a.z*l,f);o1=vec4(a.w/max(1.+l*b.y,.35),b.x/max(1.+l*b.z,.35),dot(vec2(a.w,b.x),vec2(a.w,b.x)),J);}`,{uA:{value:null},uB:{value:null},uP:{value:null},uDt:{value:.016}},{mrt:true});
  // halka benzetimi
  const rs=this.rs=QL<1?192:320;this.ra=RT(rs,rs);this.rb=RT(rs,rs);this.rc=V2();this.imp=[];this.rip=pass(`uniform sampler2D uP;uniform vec2 uOff,uC;uniform float uPx,uDt;uniform vec4 uI[8];uniform float uF[8];uniform sampler2D uH;
   void main(){vec2 u=vUv+uOff;vec4 c=texture(uP,u);if(any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.))))c=vec4(0.);float n=texture(uP,u+vec2(uPx,0.)).r+texture(uP,u-vec2(uPx,0.)).r+texture(uP,u+vec2(0.,uPx)).r+texture(uP,u-vec2(0.,uPx)).r;
    float k=.42;float h=c.r*2.-c.g+k*(n-4.*c.r);h=mix(c.r,h,1.);h*=.988;float f=c.b*exp(-uDt*.5);vec2 w=uC+(vUv-.5)*${RIP}.;
    for(int i=0;i<8;i++){float d=distance(w,uI[i].xy);float r=uI[i].z;float g=exp(-d*d/(r*r));h-=uI[i].w*g*(1.-1.1*d*d/(r*r));f+=uF[i]*exp(-pow((d-r*.7)/(r*.55),2.));}
    vec2 e=smoothstep(vec2(0.),vec2(.06),vUv)*smoothstep(vec2(1.),vec2(.94),vUv);h*=mix(.9,1.,e.x*e.y);o=vec4(clamp(h,-1.6,1.6),c.r,min(f,1.2)*mix(.8,1.,e.x*e.y),1.);}`,{uP:{value:null},uOff:{value:V2()},uC:{value:this.rc},uPx:{value:1/rs},uDt:{value:.016},uI:{value:Array.from({length:8},()=>V4(0,0,1,0))},uF:{value:new Array(8).fill(0)},uH:U.uH});
  this.refl=null;this.build()}
  update(t,dt){for(const c of this.c){this.spec.u.uH0.value=c.t;this.spec.u.uL.value=c.L;this.spec.u.uT.value=t;this.spec(c.a);const f=this.fft.u;for(let v=0;v<2;v++){f.uV.value=v;for(let s=2;s<=this.N;s*=2){f.uS.value=s;f.uA.value=c.a.textures[0];f.uB.value=c.a.textures[1];this.fft(c.b);[c.a,c.b]=[c.b,c.a]}}const q=this.asm.u;q.uA.value=c.a.textures[0];q.uB.value=c.a.textures[1];q.uP.value=c.o.textures[0];q.uDt.value=dt;this.asm(c.p);[c.o,c.p]=[c.p,c.o]}
    this.c.forEach((c,i)=>{this.u['uD'+i].value=c.o.textures[0];this.u['uS'+i].value=c.o.textures[1]})}
  ripple(x,z,dt){const u=this.rip.u,px=RIP/this.rs,nx=Math.round(x/px)*px,nz=Math.round(z/px)*px;u.uOff.value.set((nx-this.rc.x)/RIP,(nz-this.rc.y)/RIP);this.rc.set(nx,nz);u.uDt.value=dt;for(let i=0;i<8;i++){const q=this.imp[i];if(q){u.uI.value[i].set(q[0],q[1],q[2],q[3]);u.uF.value[i]=q[4]||0}else{u.uI.value[i].set(0,0,1,0);u.uF.value[i]=0}}this.imp.splice(0,8);u.uP.value=this.ra.texture;this.rip(this.rb);[this.ra,this.rb]=[this.rb,this.ra];this.u.uRip.value=this.ra.texture}
  build(){const NR=QL<1?130:210,NA=QL<1?180:320,p=[],ix=[];for(let i=0;i<=NR;i++){const r=i?1.6*(pow(1.0+.0475*(210/NR),i)-1)/(.0475*(210/NR))*.62:0;for(let j=0;j<NA;j++){const a=(j+(i&1)*.5)/NA*2*PI;p.push(cos(a)*r,0,sin(a)*r)}}const last=p.length/3-NA;for(let j=0;j<NA;j++){const k=(last+j)*3,s=60000/hypot(p[k],p[k+2]);p[k]*=s;p[k+2]*=s}for(let i=0;i<NR;i++)for(let j=0;j<NA;j++){const a=i*NA+j,b=i*NA+(j+1)%NA,c=a+NA,d=b+NA;if(i&1)ix.push(a,b,c+0,b,d,c);else ix.push(a,d,c,a,b,d)}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);
    this.u={uD0:{value:null},uD1:{value:null},uD2:{value:null},uS0:{value:null},uS1:{value:null},uS2:{value:null},uRip:{value:null},uRC:{value:this.rc},uRef:{value:null},uRM:{value:new T.Matrix4()},uFire:{value:V4()},uFireC:{value:new T.Color(1,.35,.08)},uDA:{value:2*PI/NA}};
    const m=new T.ShaderMaterial({glslVersion:T.GLSL3,uniforms:{...this.u,uCam:U.uCam,uTime:U.uTime,uKey:U.uKey,uKeyC:U.uKeyC,uEnv:U.uEnv,uSky:U.uSky,uFog:U.uFog,uCSh:U.uCSh,uH:U.uH,uO:U.uO,uTS:U.uTS,uAmbUp:U.uAmbUp,uB:U.uB,uNight:U.uNight,uAur:U.uAur},defines:{NC:this.nc},
     vertexShader:`#define texture2D texture
${G_H}uniform vec3 uCam;uniform sampler2D uD0,uD1;uniform float uDA;out vec2 vP;out vec3 vW;out float vA;
      void main(){float r=length(position.xz);vec2 w=position.xz+uCam.xz;float s=max(r*uDA,.35);vec4 h=hAt(w);float a=h.a;vA=a;
       vec3 d=textureLod(uD0,w/${OL[0]}.,max(0.,log2(s*float(textureSize(uD0,0).x)/${OL[0]}.))).xyz;d+=textureLod(uD1,w/${OL[1]}.,max(0.,log2(s*float(textureSize(uD1,0).x)/${OL[1]}.))).xyz;d*=a*smoothstep(9000.,3000.,r);vP=w;vW=vec3(w.x+d.x,d.y-r*r*7.8e-8,w.y+d.z);gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
     fragmentShader:`precision highp float;precision highp sampler2D;in vec2 vP;in vec3 vW;in float vA;layout(location=0) out vec4 o;uniform sampler2D uD0,uD1,uD2,uS0,uS1,uS2,uRip,uRef,uEnv,uTS;uniform vec2 uRC;uniform mat4 uRM;uniform vec3 uCam,uKeyC,uAmbUp,uFireC;uniform vec4 uFire;uniform float uTime,uNight,uAur;uniform vec4 uB[7];
${G_H}
${G_SKY}${G_FOG}${G_CSH}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
vec3 env(vec3 d){return texture(uEnv,vec2(atan(d.z,d.x)/6.2831853+.5,sqrt(max(asin(clamp(d.y,0.,1.)),0.)/1.5707963)*.995)).rgb;}
void main(){vec3 V=uCam-vW;float dist=length(V);V/=dist;float a=vA;
 vec4 s0=texture(uS0,vP/${OL[0]}.),s1=texture(uS1,vP/${OL[1]}.);vec2 s=(s0.xy+s1.xy)*a;float fo=texture(uD0,vP/${OL[0]}.).a*a*a;float f1=texture(uD1,vP/${OL[1]}.).a*a;float va=max(0.,s0.z-dot(s0.xy,s0.xy))*a*a+max(0.,s1.z-dot(s1.xy,s1.xy))*a*a;
 #if NC>2
 vec4 s2=texture(uS2,vP/${OL[2]});vec4 s3=texture(uS2,vec2(vP.y,-vP.x)/${(OL[2]*3.7).toFixed(2)}+.3);float am=mix(.75,1.,a);s+=(s2.xy+s3.xy*.6)*am;va+=(max(0.,s2.z-dot(s2.xy,s2.xy))+max(0.,s3.z-dot(s3.xy,s3.xy))*.36)*am*am;
 #endif
 vec2 ru=(vP-uRC)/${RIP}.+.5;float rf=0.;if(all(greaterThan(ru,vec2(.01)))&&all(lessThan(ru,vec2(.99)))){float e=1./float(textureSize(uRip,0).x);vec4 r0=texture(uRip,ru);vec2 g=vec2(texture(uRip,ru+vec2(e,0.)).r-texture(uRip,ru-vec2(e,0.)).r,texture(uRip,ru+vec2(0.,e)).r-texture(uRip,ru-vec2(0.,e)).r)/(2.*${RIP}.*e);s+=g*1.6;rf=r0.b;}
 vec3 N=normalize(vec3(-s.x,1.,-s.y));if(dot(N,V)<.02)N=normalize(N+V*(.02-dot(N,V)));
 float rough=sqrt(clamp(.0016+va*.5,.0,.12));float NV=max(dot(N,V),.02);float F=.02+.98*pow(1.-NV,5.)/(1.+4.5*rough);
 vec4 H=hAt(vP);bool out_=any(greaterThan(abs(vP),vec2(4086.)));float dep=max(0.,-H.r+vW.y*.6);float ts=out_?-50.:texture(uTS,vP/8192.+.5).r;float sh=cloudSh(vW)*smoothstep(ts-5.,ts+5.,vW.y+2.);
 // yansıma
 vec3 Rr=reflect(-V,N);Rr.y=abs(Rr.y);vec3 Rb=normalize(vec3(Rr.x,Rr.y+rough*.45,Rr.z));vec3 rc=env(Rb)*.6+env(normalize(Rb+vec3(0.,rough*.5,0.)))*.4;
 vec4 pr=vec4(0.);
 {vec3 up=reflect(-V,vec3(0.,1.,0.));float L=clamp(dist*.55,20.,420.);for(int i=0;i<4;i++){float k=(float(i)+.5)/4.;vec3 d2=reflect(-V,normalize(vec3(N.x,1.,N.z)*vec3(1.,1.+rough*2.*(k-.5),1.)));d2.y=abs(d2.y);vec4 c=uRM*vec4(vW.x+(d2.x-up.x)*L*(.5+k),0.,vW.z+(d2.z-up.z)*L*(.5+k),1.);pr+=textureLod(uRef,clamp(c.xy/c.w,.002,.998),clamp(rough*9.+k,0.,4.))*.25;}}
 vec3 fr=fogT(dist*1.7,20.,60.);vec3 fc=fogC(Rr);rc=rc*(1.-pr.a)+pr.rgb*fr+fc*(1.-fr)*pr.a;
 // su gövdesi
 float day=1.;vec3 E=uKeyC*max(uKey.y,.0)*sh+uAmbUp*3.1;float path=dep*(1.+1./max(.35,NV));vec3 Tw=exp(-path*vec3(.34,.075,.055));vec3 sand=vec3(.46,.40,.29)*(.8+.35*vn(vP*.35));vec3 deep=vec3(.0035,.026,.034)*(1.+.6*vn(vP*.004));vec3 body=(sand*Tw*mix(1.,.3,uNight)+(1.-Tw)*deep*2.6)*E*.318;
 float hw=max(vW.y,0.);float ss=pow(max(dot(V,-normalize(vec3(uKey.x,-uKey.y*.2,uKey.z))),0.),3.)*(.35+hw*.9)*(1.-NV*.5);body+=vec3(.012,.115,.095)*uKeyC*ss*sh*.22;
 // güneş pırıltısı
 vec3 Hh=normalize(V+uKey);float NH=max(dot(N,Hh),0.),al=max(rough*rough*1.6,.0009);al=max(al,.0009);float a2=al;float dn=NH*NH*(a2-1.)+1.;float Dg=a2/(3.1416*dn*dn);float Fh=.02+.98*pow(1.-max(dot(V,Hh),0.),5.);float NL=max(dot(N,uKey),0.);vec3 sp=uKeyC*sh*min(Dg*Fh*.25/max(NV*.9+.1,.12),60.)*NL/max(NL*.9+.1,.12)*1.;
 vec3 c=mix(body,rc,F)+min(sp,vec3(45.));
 if(uFire.w>0.){vec3 lf=uFire.xyz-vW;float d2=dot(lf,lf);vec3 l=lf/sqrt(d2);vec3 hf=normalize(V+l);float nh=max(dot(N,hf),0.);float dd=nh*nh*(.004-1.)+1.;c+=uFireC*uFire.w*(min(.004/(3.14*dd*dd),30.)*.06+.02)*max(l.y,0.)*400./(d2+30.);}
 // köpük
 float n1=vn(vP*1.7+uTime*.1),n2=vn(vP*5.3-uTime*.15),n3=vn(vP*.23+uTime*.03);float tx=n1*.55+n2*.45;float foam=clamp(fo*1.25+f1*.35,0.,1.);
 float shore=out_?0.:smoothstep(3.2,.0,dep)*step(-40.,H.r);float wv=sin(dep*2.6+uTime*1.25+n3*5.)*.5+.5;foam=max(foam,shore*(.35+.65*wv*wv)*1.05);foam=max(foam,rf);float px=dist*.0016;foam=mix(smoothstep(1.-foam*1.12,1.35-foam*.75,tx+foam*.28),foam*foam*.8,clamp(px*2.,0.,1.));
 c=mix(c,vec3(.82,.88,.9)*E*.318,clamp(foam,0.,1.)*.9);
 if(any(isnan(c)))c=vec3(0.);o=vec4(clamp(c,0.,50.),1.);}`});
    m.side=T.DoubleSide;this.mesh=new T.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.layers.set(1)}
}
