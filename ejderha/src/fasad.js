// ===================== FASADLAR: Blender modulları, otaq dərinliyi, yanıq =====================
const FAS=['ev','tarixi','tarixi2','stalin','xrus','panel','mikro','yeniA','yeniB','glass','grid','sanaye','icheri','mekteb','dukan','qaraj','ofis','xrusD'],FBW=[3.3,3.2,3.1,3.5,3.0,3.2,3.2,3.3,3.4,1.5,3.0,4.8,3.0,3.4,4.2,3.4,3.2,3.0],FFH=[3.1,4.3,4.2,4.3,3.0,2.9,3.0,3.4,3.3,3.9,3.6,4.2,3.1,3.7,3.9,2.8,3.6,3.0],FN=FAS.length;
U.uFA={value:null};U.uFN={value:null};U.uFM={value:null};U.uSat={value:null};U.uSat2={value:null};U.uBS={value:null};U.uFr={value:Array.from({length:12},()=>V4())};U.uXf={value:null};
// tərz + hündürlük + toxum -> fasad qatı
// növ məlumatın özündədir (city.bin/bl): 0-17 fasad, 31 fasadsız
// divar rəngləri: Bakının əhəngdaşı (aqlay) üstünlük təşkil edir
const FTINT=[[[232,214,178],[222,204,170],[238,226,204],[206,190,160],[226,206,172],[214,202,184]],[[232,212,170],[224,202,158],[238,222,188],[216,192,150]],[[230,214,180],[222,200,160],[238,226,200]],[[230,210,170],[222,200,158],[236,220,186]],[[206,196,176],[196,186,166],[216,204,180],[188,180,164]],[[204,200,190],[196,192,182],[214,206,190],[190,192,192],[210,196,172]],[[210,204,190],[218,212,200],[198,190,176],[214,198,170]],[[236,218,186],[228,208,174],[240,228,204],[222,198,164],[232,214,190]],[[240,238,232],[226,224,220],[212,208,200],[236,226,208]],[[255,255,255]],[[232,222,202],[222,216,206],[214,200,176]],[[196,184,160],[184,176,162],[202,190,166]],[[216,186,138],[208,176,128],[224,196,150]],[[232,216,182],[236,224,200],[222,204,168]],[[226,220,208],[208,204,196],[232,214,184],[198,204,208]],[[204,190,164],[190,180,162],[214,204,184]],[[228,230,232],[206,210,214],[236,228,212],[186,192,198]],[[214,204,182],[204,192,168],[222,212,192],[208,196,176]]];
async function loadFas(pg){const N=QL>=3?2048:QL>=2?1024:512,M=min(N,1024),n=FAS.length,cv=document.createElement('canvas'),c=cv.getContext('2d',{willReadFrequently:true});
  const arr=async(s,N,srgb)=>{const D=new Uint8Array(N*N*4*n);await Promise.all(FAS.map(async(f,i)=>{const b=await(await fetch(`data/fasad/${f}_${s}.webp`)).blob(),im=await createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'});cv.width=cv.height=N;c.drawImage(im,0,0,N,N);im.close();const q=c.getImageData(0,0,N,N).data;/* şəkil yuxarıdan aşağı, UV aşağıdan yuxarı */for(let j=0;j<N;j++)D.set(q.subarray((N-1-j)*N*4,(N-j)*N*4),(i*N+j)*N*4);pg&&pg()}));
    const t=new T.DataArrayTexture(D,N,N,n);t.format=T.RGBAFormat;t.type=T.UnsignedByteType;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=QL<1?2:QL<3?8:16;t.generateMipmaps=true;t.needsUpdate=true;R.initTexture(t);t.image.data=null;t.onUpdate=null;return t};
  U.uFA.value=await arr('a',N,1);U.uFN.value=await arr('n',M,0);U.uFM.value=await arr('m',M,0);
  const ld=u=>new T.TextureLoader().loadAsync(u);const s=U.uSat.value=await ld('data/peyk.webp');s.colorSpace=T.NoColorSpace;s.flipY=false;s.wrapS=s.wrapT=T.ClampToEdgeWrapping;s.anisotropy=8;s.needsUpdate=true;const s2=U.uSat2.value=await ld('data/peyk2.webp');s2.flipY=false;s2.colorSpace=T.NoColorSpace;s2.needsUpdate=true}
// peyk pikselləri: dam rəngi və ağacların yeri
async function loadSat(L){const g=async(f,N)=>{const im=await createImageBitmap(await(await fetch('data/'+f)).blob(),{colorSpaceConversion:'none'}),cv=document.createElement('canvas');cv.width=cv.height=N;const c=cv.getContext('2d',{willReadFrequently:true});c.drawImage(im,0,0,N,N);return c.getImageData(0,0,N,N).data};const a=await g('peyk.webp',1024),b=await g('ndvi.webp',1024);L.sat=(x,z)=>{const i=clamp((x/WS+.5)*1024|0,0,1023),j=clamp((z/WS+.5)*1024|0,0,1023),k=(j*1024+i)*4;return[a[k],a[k+1],a[k+2]]};L.ndvi=(x,z)=>{const i=clamp((x/WS+.5)*1024|0,0,1023),j=clamp((z/WS+.5)*1024|0,0,1023);return b[(j*1024+i)*4]/255}}
// binaların vəziyyəti: R hiss, G alov, B gizli, A dağıntı tozu
const BSW=256,BSH=128,BS={a:new Uint8Array(BSW*BSH*4),d:0};{const t=new T.DataTexture(BS.a,BSW,BSH,T.RGBAFormat,T.UnsignedByteType);t.minFilter=t.magFilter=T.NearestFilter;t.needsUpdate=true;U.uBS.value=t}
const setBS=(b,k,v)=>{const i=b*4+k;v=clamp(v*255|0,0,255);if(BS.a[i]!=v){BS.a[i]=v;BS.d=1}};
// yaxın yanğınların işığı bütün səthlərə
const G_FIRE=`uniform vec4 uFr[12];vec3 fireGl(vec3 p,vec3 n){vec3 c=vec3(0.);for(int i=0;i<12;i++){vec4 f=uFr[i];if(f.w<=0.)continue;vec3 d=f.xyz-p;float l=dot(d,d);c+=f.w*(.35+.65*max(0.,dot(n,d)/sqrt(l+1.)))/(l+60.);}return c*vec3(.55,.23,.07);}`;
// parçaların çevrilməsi (dağıntı): mövqe, dördlük, mərkəz
const XW=512,XH=192,XN=XW*XH/3|0,XF={a:new Float32Array(XW*XH*4),d:1,n:0};{const t=new T.DataTexture(XF.a,XW,XH,T.RGBAFormat,T.FloatType);t.minFilter=t.magFilter=T.NearestFilter;t.needsUpdate=true;U.uXf.value=t}
const G_XF=`attribute float aI;uniform highp sampler2D uXf;vec4 xfT(int k){return texelFetch(uXf,ivec2(k%${XW},k/${XW}),0);}vec3 xfR(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}vec3 xfP(vec3 p){int k=int(aI+.5)*3;vec4 a=xfT(k),q=xfT(k+1),c=xfT(k+2);return xfR(q,p-c.xyz)*a.w+a.xyz;}vec3 xfN(vec3 n){return xfR(xfT(int(aI+.5)*3+1),n);}`;
const G_ROOM=`
// pəncərə arxasında otaq: şüa qutunun divarını tapır
vec3 room(vec2 p2,vec3 rd,vec2 cw,float r1,float r2,float on,vec3 lc,out float em){vec3 b=vec3(cw,3.6+r1*2.),p=vec3(p2,0.);rd.z=max(rd.z,.08);vec3 iv=1./(abs(rd)+1e-4);vec3 t=(mix(p,b-p,step(0.,rd)))*iv;t.z=b.z*iv.z;float tm=min(t.x,min(t.y,t.z));vec3 q=p+rd*tm;
 vec3 wc=r2<.3?vec3(.62,.55,.44):r2<.5?vec3(.50,.56,.54):r2<.7?vec3(.66,.62,.58):r2<.85?vec3(.58,.42,.34):vec3(.42,.48,.58);vec3 c=wc;
 if(tm==t.y)c=rd.y>0.?vec3(.72):mix(vec3(.26,.16,.09),vec3(.34,.30,.26),step(.5,r1));
 else{float fu=tm==t.z?q.x/b.x:q.z/b.z;float k=h21(vec2(floor(fu*3.),r1*91.));float ht=mix(.35,.85,k)*cw.y*.8;if(q.y<ht&&abs(fract(fu*3.)-.5)<.42&&k>.35)c=mix(vec3(.20,.12,.07),vec3(.30,.28,.26),fract(k*7.));else if(k<.25&&abs(q.y/cw.y-.6)<.12&&abs(fract(fu*3.)-.5)<.3)c=mix(vec3(.1,.2,.3),vec3(.5,.3,.15),r2);}
 vec3 l=vec3(b.x*.5,b.y-.35,b.z*.45)-q;float d2=dot(l,l);em=on*(1.1/(.55+d2*.42)+.10);if(tm==t.y&&rd.y>0.&&length(q.xz-vec2(b.x*.5,b.z*.45))<.24)em+=on*7.;float amb=.05+.16*exp(-q.z*.55);return c*(lc*em+amb*(1.-on)*0.)+c*0.;}`;
function buildingMat(ch){const m=new T.MeshStandardMaterial({roughness:.85,metalness:0,side:T.DoubleSide,shadowSide:T.BackSide});m.userData.ch=ch;const nv=ch?'vec3 objectNormal=xfN(normal);':'#include <beginnormal_vertex>';m.userData.nv=nv;
 const o=world(m,ch?'binaP':'bina',(ch?G_XF:'')+`attribute vec4 aW,aT,aS;uniform highp sampler2D uBS;varying vec4 vW4;varying vec3 vT,vNw,vRw;flat varying vec4 vS;flat varying vec4 vB;varying vec3 vWp,vW2;`,`vec3 transformed=position;vWp=position;vNw=normal;vRw=normal;vW2=position;${ch?'transformed=xfP(position);vW2=transformed;vRw=xfN(normal);':''}vW4=vec4(aW.x,aW.y-400.,aW.zw)/20.;vT=aT.rgb*aT.rgb;vS=vec4(aT.a*255.,aS.xyz*255.);int bi_=int(aS.z*255.+.5)+int(aS.w*255.+.5)*256;vB=texelFetch(uBS,ivec2(bi_%${BSW},bi_/${BSW}),0);${ch?'':'if(vB.b>.5)transformed=vec3(0.,-500.,0.);'}`,
 `precision highp sampler2DArray;uniform sampler2DArray uFA,uFN,uFM;uniform sampler2D uSat;varying vec4 vW4;varying vec3 vT,vNw,vRw;flat varying vec4 vS;flat varying vec4 vB;varying vec3 vWp,vW2;float gR,gM;vec3 gE,gNw;${G_FIRE}
 const float FBW[${FN}]=float[${FN}](${FBW.map(v=>v.toFixed(1))}),FFH[${FN}]=float[${FN}](${FFH.map(v=>v.toFixed(1))});${G_ROOM}
 float tlN(vec2 g,float nb,float nf,float sd,out vec2 uv){vec2 i=floor(g),f=fract(g);i.x=clamp(i.x,0.,nb-1.);float rm=mod(nb,4.),c;if(nb<1.5)c=sd<.5?0.:1.;else if(nb<2.5)c=sd<.6?i.x+1.:i.x*3.;else if(nb<3.5)c=i.x<.5?0.:i.x<1.5?(sd<.5?1.:2.):3.;else c=i.x>=nb-rm?(mod(i.x,2.)<.5?0.:3.):mod(i.x,4.);float r=i.y<.5?0.:i.y>nf-1.5?3.:1.+mod(i.y,2.);uv=(vec2(c,r)+f)*.25;return r;}`,{
 '#include <map_fragment>':`int ly=int(vS.x+.5);float sd=vS.y/255.,kd=floor(vS.z+.5);gE=vec3(0.);gR=.86;gM=0.;gNw=vNw;vec3 C=vT;float u=vW4.x,y=vW4.y,L=floor(vW4.z*20.+.5)/20.,Hh=floor(vW4.w*20.+.5)/20.;float pu=fwidth(u)+1e-4,py=fwidth(y)+1e-4,pp=max(pu,py);float nt=uNight*uNe;float dc=distance(vW2,cameraPosition);float glz=0.;float burn=vB.r,heat=vB.g;float grime=1.;
 if(kd<.5&&ly<${FN}&&L>1.7&&Hh>2.2){
  vec2 cs=vec2(FBW[ly],FFH[ly]);float nf=max(1.,floor(Hh/cs.y+.4)),nb=max(1.,floor(L/cs.x+.35));vec2 cw=vec2(L/nb,Hh/nf);vec2 g=vec2(u,y)/cw;vec2 dx=vec2(dFdx(u),dFdx(y))/cw*.25*exp2(toneMappingExposure),dy=vec2(dFdy(u),dFdy(y))/cw*.25*exp2(toneMappingExposure);
  vec3 Tn=vec3(vNw.z,0.,-vNw.x),V=normalize(vW2-cameraPosition);${ch?'vec4 q_=vec4(0.);':''}vec3 rd=vec3(dot(V,vec3(vRw.z,0.,-vRw.x)),V.y,max(.12,-dot(V,vRw)));vec2 uv;float lyf=float(ly);
  // relyef: eyvan və pəncərə dərinliyi
  float pf=smoothstep(130.,60.,dc);
  if(pf>0.){vec2 sl=rd.xy/rd.z/cw;const int NS=${QL>=3?18:QL>=2?12:6};float hs=1.7/float(NS),h=0.,ph=0.,pd=0.;vec2 g0=g;for(int i=0;i<NS;i++){tlN(g0+sl*h,nb,nf,sd,uv);float d=clamp(textureGrad(uFM,vec3(uv,lyf),dx,dy).b*3.-1.5+.30,0.,1.7);if(h>=d){float a=h-d,b=pd-ph;h=mix(h,ph,a/max(a+b,1e-3));break;}ph=h;pd=d;h+=hs;}g=g0+sl*h*pf;}
  float inb=step(0.,g.x)*step(g.x,nb);g.x=clamp(g.x,.001,nb-.001);g.y=max(g.y,-.2);
  float rw=tlN(vec2(g.x,max(g.y,0.)),nb,nf,sd,uv);vec4 A=textureGrad(uFA,vec3(uv,lyf),dx,dy);vec3 Nn=textureGrad(uFN,vec3(uv,lyf),dx,dy).rgb,Mm=textureGrad(uFM,vec3(uv,lyf),dx,dy).rgb;
  float wl=clamp(Mm.g,0.,1.);C=mix(A.rgb,vec3(.60),.36*wl)*mix(vec3(1.),vT*1.42,wl);float ao=mix(1.,Nn.b,.62);C*=ao;
  {vec2 k=Nn.rg*2.-1.;k*=.9;gNw=normalize(Tn*k.x+vec3(0.,1.,0.)*k.y+vNw*sqrt(max(.05,1.-dot(k,k))));}
  C*=.88+.24*fbm(vec2(u*.11+sd*70.,y*.09));
  float gl=smoothstep(.62,.85,Mm.r),sg=smoothstep(.25,.42,Mm.r)*(1.-smoothstep(.58,.75,Mm.r))*step(rw,.5)*step(.692,fract(g.y));glz=gl;
  vec2 id=floor(g);float r1=h21(id+sd*91.+floor(L*7.)),r2=h21(id*1.7+sd*33.),bo=.40+.36*h21(vec2(sd*311.,L));if(ly==9||ly==10||ly==16)bo=mix(.08,.75,step(.55,h21(vec2(id.y,sd*77.))));if(rw<.5&&(ly==1||ly==2||ly==7||ly==8||ly==14||ly==17))bo=.82;
  float far=smoothstep(.35,1.1,max(pu/cw.x,py/cw.y)*2.2);float occ=step(r1,bo);vec3 lc=r2<.62?vec3(1.,.56,.24):r2<.84?vec3(1.,.72,.44):r2<.95?vec3(.92,.94,1.):vec3(.45,.62,1.)*(.7+.3*sin(uTime*7.+r1*60.)*sin(uTime*11.));
  if((gl>.01||far>.01)&&burn<.6){vec2 f=fract(g);float em;float on=occ*step(.02,nt);vec3 rc=vec3(0.);if(far<1.&&dc<420.){rc=room(vec2(f.x,f.y)*cw,rd,cw,r1,r2,1.,lc,em);}
    // pərdə
    float cu=step(.42,fract(r1*13.7)),op=.16+.3*fract(r2*9.1);float cm=cu*smoothstep(op-.02,op+.02,abs(f.x-.5))*step(.5,rw+.5*step(9.,float(ly)));if(ly==9)cm=0.;vec3 cc=mix(vec3(.62,.55,.45),vec3(.5,.42,.36),fract(r1*5.))*(.8+.3*sin(f.x*90.));
    vec3 inD=mix(vec3(.022,.028,.034),cc*.16,cm*.8);vec3 gt=ly==9||ly==10?mix(vec3(.03,.05,.062),vec3(.05,.07,.075),sd):inD;C=mix(C,gt*mix(1.,ao,.5),gl);gR=mix(gR,ly==9?.05:.09,gl);gM=mix(0.,ly==9||ly==10?.72:.0,gl);
    vec3 eN=mix(rc*.95,cc*lc*.42,cm);vec3 eF=lc*.42;eN=mix(eN,eF,max(far,smoothstep(300.,420.,dc)));float av=mix(occ,bo*(.6+.8*h21(floor(vec2(u/14.,y/9.))+sd*9.)),smoothstep(.9,2.4,max(pu/cw.x,py/cw.y)*2.2));gE+=eN*max(gl,Mm.r*far)*av*nt*(rw<.5?2.3:2.2)*(1.+.9*far);}
  // lövhələr və vitrinlər
  gE+=C*sg*nt*5.5*step(.25,h21(vec2(id.x,sd*17.)));
  C*=mix(.72,1.,smoothstep(-.2,2.6,y));gR=mix(gR,.75,wl*.5);
  // küçə fənərlərinin divara düşən işığı
  {vec2 q=(vW2.xz+vNw.xz*2.6)/8192.+.5;float lp=texture2D(uLm,q).r;gE+=C*vec3(1.,.60,.30)*nt*(lp*2.4*exp(-max(y,0.)*.20)+.10*exp(-max(y,0.)*.07));}
  // tarixi mərkəz: aşağıdan işıqlandırılan daş
  if(ly==1||ly==2||ly==3||ly==12){float sp=.5+.5*cos(g.x*6.2832);gE+=C*(1.-gl)*vec3(1.,.63,.30)*nt*(1.5*sp*exp(-max(y-.4,0.)*.24)+.7*exp(-max(Hh-y,0.)*.55)*sp)*step(.42,sd)*(.35+.8*sd);}
  if(Hh>50.&&(ly>6&&ly<11)&&sd>.62){vec3 l2=sd>.9?vec3(.15,.45,1.):vec3(1.,.70,.36);float tp=smoothstep(.55+py,.55-py*.5,abs(Hh-y-.6));gE+=l2*nt*tp*1.5*min(1.,1.4/max(pp*2.,.5));}
 }else if(kd<.5||kd>2.5&&kd<3.5){float n=fbm(vec2(u*.35+sd*70.,y*.25));C*=.78+.3*n;C*=1.-.22*smoothstep(.5,.8,fbm(vec2(u*1.3+sd*40.,y*.09)))*smoothstep(.6,.15,pu);{vec2 q=vW2.xz/8192.+.5;gE+=C*vec3(1.,.60,.30)*nt*(texture2D(uLm,q).r*1.4*exp(-max(y,0.)*.20)+.03);}
 }else if(kd<1.5){vec2 p=vW2.xz;float n=fbm(p*.35+sd*30.),n2=fbm(p*.09+sd*9.);C*=.74+.42*n;C*=1.-.35*smoothstep(.52,.72,n2);float px=length(fwidth(p));float sm=smoothstep(.10,.03,abs(fract(p.x*.92+p.y*.38)-.5)*1.05)*smoothstep(.25,.05,px);C*=1.-.18*sm;gR=.93;gE+=C*vec3(.9,.6,.4)*nt*.018;
 }else if(kd<2.5){float n=fbm(vec2(u*.8,y*3.)+sd*20.);C*=.72+.45*n;float rb=abs(fract(u/.34)-.5);C*=1.-.30*smoothstep(.12,.0,rb-.34)*smoothstep(.25,.06,pu);C*=1.-.12*step(.5,fract(y/.42+floor(u/.34)*.5))*smoothstep(.25,.06,pu);C=mix(C,vec3(.10,.075,.05),smoothstep(.55,.8,fbm(vW2.xz*.4))*.35);gR=.6;
 }else{// kəsik: mərtəbə plitələri, açılmış otaqlar
  float fh=ly<${FN}?FFH[ly]:3.2;float nf=max(1.,floor(Hh/fh+.4));fh=Hh/nf;float fy=fract(y/fh)*fh;float sl=step(fy,.28)+step(fh-.05,fy);vec3 V=normalize(vW2-cameraPosition);
  if(kd>4.5||y<0.){C=vec3(.36,.34,.31)*(.6+.6*fbm(vW2.xz*.8+vW2.y));float r=abs(fract(u*2.2+vWp.x*1.7)-.5);C=mix(C,vec3(.16,.07,.035),smoothstep(.06,.02,r)*.0);}
  else if(sl>.5){C=vec3(.40,.38,.35)*(.6+.6*fbm(vec2(u*2.,y*3.)));float rb=length(vec2(fract(u*4.)-.5,(fy-.14)*4.));C=mix(C,vec3(.18,.07,.03),smoothstep(.16,.1,rb));}
  else{vec3 rd=vec3(dot(V,vec3(vRw.z,0.,-vRw.x)),V.y,max(.15,-dot(V,vRw)));float cw=3.4;vec2 id=floor(vec2(u/cw,y/fh));float r1=h21(id+sd*51.),r2=h21(id*2.3+sd*13.);float em;vec3 lc=vec3(1.,.7,.4);C=room(vec2(fract(u/cw)*cw,fy),rd,vec2(cw,fh),r1,r2,1.,vec3(1.),em)*.42;if(abs(fract(u/cw)-.5)>.47)C=vec3(.50,.44,.36)*(.6+.5*fbm(vec2(u*3.,y*2.)));gE+=C*lc*nt*step(.7,r1)*.6;}
  gR=.95;C*=1.-.6*burn;}
 // yanıq: his pəncərədən yuxarı qalxır, közərti
 if(burn>.003){vec2 q=vec2(u*.35,y*.22);float n=fbm(q*1.7+sd*50.)*.6+fbm(vWp.xz*.22+vWp.y*.31+3.)*.55;float s=smoothstep(1.02-burn*1.15,1.22-burn*.95,n+.18*glz);C=mix(C,vec3(.013,.011,.010)*(.6+n),s*.96);gE*=1.-s;gR=mix(gR,.96,s);gM*=1.-s;
  if(heat>.01){float fl=fbm(vec2(u*.8+sd*9.,y*.55-uTime*1.9))*fbm(vec2(u*1.9,y*1.2-uTime*3.4));float eg=s*(1.-s)*4.;gE+=(vec3(1.,.40,.08)*smoothstep(.10,.34,fl)*glz*9.+vec3(1.,.22,.03)*eg*smoothstep(.35,.6,fl+n*.25)*1.6)*heat*uNe;}}
 if(vB.a>.01)C=mix(C,vec3(.38,.35,.30)*(.7+.5*fbm(vW2.xz*.4)),vB.a*.55*smoothstep(-.2,.6,vRw.y+fbm(vW2.xz*.7)*.6));
 gE+=C*fireGl(vW2,normalize(vRw+gNw*.5))*uNe;
 diffuseColor.rgb=C;`,'#include <roughnessmap_fragment>':'float roughnessFactor=gR;','#include <metalnessmap_fragment>':'float metalnessFactor=gM;','#include <normal_fragment_maps>':ch?'':'if(kd<.5)normal=normalize(mat3(viewMatrix)*gNw)*(gl_FrontFacing?1.:1.);','#include <emissivemap_fragment>':'totalEmissiveRadiance+=gE;'});
 const f0=o.onBeforeCompile;o.onBeforeCompile=s=>{f0(s);for(const k of['uFA','uFN','uFM','uSat','uBS','uFr','uXf'])s.uniforms[k]=U[k]};return o}
// kölgə materialı: gizli binalar kölgə salmır, parçalar öz yerində
const buildingDepth=ch=>new T.ShaderMaterial({side:T.DoubleSide,uniforms:{uBS:U.uBS,uXf:U.uXf},vertexShader:(ch?G_XF:'attribute vec4 aS;uniform highp sampler2D uBS;')+`void main(){vec3 p=position;${ch?'p=xfP(p);':`int b=int(aS.z*255.+.5)+int(aS.w*255.+.5)*256;if(texelFetch(uBS,ivec2(b%${BSW},b/${BSW}),0).b>.5)p=vec3(0.,-500.,0.);`}gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,fragmentShader:'void main(){gl_FragColor=vec4(1.);}'});
