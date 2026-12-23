// ===================== ƏJDAHALAR, BİRLİKDƏ OYUN, BAS-DANIŞ =====================
const DRG=[
 {n:'Alovsaç',d:'qırmızı od',t:null,f:0,sc:1,v:1,tr:1,pw:1,pit:1,c:'#c0391b'},
 {n:'Şaxta',d:'gümüşü, mavi alov, sürətli',t:[.20,.30,.42],f:1,sc:.98,v:1.12,tr:1.05,pw:.95,pit:1.08,c:'#7fb4e6'},
 {n:'Zümrüd',d:'yaşıl alov, çevik',t:[.10,.36,.26],f:2,sc:.9,v:1.05,tr:1.22,pw:.9,pit:1.2,c:'#35b06f'},
 {n:'Zülmət',d:'nəhəng, bənövşəyi alov',t:[.07,.075,.09],f:3,sc:1.22,v:.92,tr:.86,pw:1.35,pit:.8,c:'#7a43c9'},
 {n:'Günəş',d:'qızılı, ağ alov',t:[.62,.44,.14],f:4,sc:1.04,v:1,tr:1,pw:1.1,pit:.95,c:'#e3b341'}];
const FCOL=[[1,.35,.08],[.16,.5,1],[.16,1,.3],[.62,.2,1],[1,.72,.3]];
const mkDragon=i=>{const b=QL<2&&LT?LT:DR0,d=DRG[i].t?b.clone(DRG[i].t,.86):b===DR0&&!DR0.used?DR0:b.clone([1,1,1],0);if(d===DR0)DR0.used=1;if(d!==DR0||!DR0.hk){dragonHook(d.mat);if(d===DR0)DR0.hk=1}d.g.scale.setScalar(DRG[i].sc);return d};
function setDragon(i){i=clamp(i|0,0,DRG.length-1);if(DR){scene.remove(DR.g);if(DR===DR0)DR0.used=0}P.dr=i;DR=mkDragon(i);DG=2.72*DRG[i].sc;scene.add(DR.g);ST.set('ejdaha',i);document.querySelectorAll('#drs button').forEach((b,k)=>b.setAttribute('aria-pressed',k==i));const e=$('drn');if(e)e.textContent=DRG[i].n+': '+DRG[i].d}
const hasNet=()=>typeof NET!=='undefined',netOn=()=>hasNet()&&NET.state=='on';
// ---- bas-danış
let pttOn=0;function PTT(v){if(!hasNet())return;v=v&&netOn()?1:0;if(v==pttOn)return;pttOn=v;NET.talk(!!v);SN.beep(v?920:640,.05)}
// ---- yoldaşın əjdahası
const PEER={d:null,dr:-1,s:null,p:V3(),v:V3(),yaw:0,g:0,roll:0,ph:0,amp:0,fold:0,brake:0,land:0,gr:0,mouth:0,fire:0,ly:0,lp:0,wk:0,wa:0,cr:0,mo:0,aim:V3(0,0,1),t:0,snd:0,age:9,guest:false,
 recv(f,age){if(f.length<32)return;this.s=f;this.age=(age||0)/1000;if(this.guest){const t=f[0]+this.age;if(abs(t-G.t)>.35)G.t=t}if(this.dr!=(f[27]|0)){this.dr=clamp(f[27]|0,0,DRG.length-1);if(this.d)scene.remove(this.d.g);this.d=mkDragon(this.dr);scene.add(this.d.g);this.p.set(f[1],f[2],f[3])}if(this.p.distanceTo(t3.set(f[1],f[2],f[3]))>90)this.p.copy(t3)},
 send(dt){if((this.t-=dt)>0||!netOn())return;this.t=.045;const a=[G.t,P.p.x,P.p.y+P.hy,P.p.z,P.vel.x,P.vel.y,P.vel.z,P.yaw,DR.g.rotation.x,P.roll,P.ph,P.amp,P.fold,P.brake,P.land,G.mode=='fly'?P.gr:1,P.mouth,P.fire,P.ly,P.lp,P.wk,P.wa,P.crouch,G.mode=='title'?0:G.mode=='ground'?1:2,md.x,md.y,md.z,P.dr,P.v,P.g,G.lit,0];NET.sendState(new Float32Array(a))},
 step(dt){this.send(dt);if(!this.s||!netOn()){if(this.d)this.d.g.visible=hasNet()&&NET.state=='lost';return}const f=this.s,d=this.d;d.g.visible=true;this.age=min(.6,this.age+dt);const k=1-exp(-11*dt),L=(a,b)=>a+(b-a)*k;t3.set(f[1]+f[4]*this.age,f[2]+f[5]*this.age,f[3]+f[6]*this.age);this.v.set(f[4],f[5],f[6]);this.p.addScaledVector(this.v,dt).lerp(t3,k);this.yaw+=wrap(f[7]-this.yaw)*k;this.g=L(this.g,f[8]);this.roll=L(this.roll,f[9]);for(const[q,i]of[['amp',11],['fold',12],['brake',13],['land',14],['gr',15],['mouth',16],['fire',17],['ly',18],['lp',19],['wa',21],['cr',22]])this[q]=L(this[q],f[i]);const p0=this.ph,tp=f[10]+this.age*2*PI*.8*(f[23]>1?1:0);this.ph+=abs(tp-this.ph)>3?tp-this.ph:(tp-this.ph)*k+0;this.wk=L(this.wk,f[20]);this.mo=f[23];
   d.g.position.copy(this.p);d.g.rotation.set(this.g,this.yaw,-this.roll,'YXZ');const D=this.p.distanceTo(P.p);if(floor(p0/(2*PI))<floor(this.ph/(2*PI))&&this.amp>.2&&D<150&&f[23]>1)SN.flap(this.amp*.5*(1-D/150),clamp((this.p.x-P.p.x)*cos(P.yaw)-(this.p.z-P.p.z)*sin(P.yaw),-30,30)/-40);
   d.pose({t:G.t,dt,ph:this.ph,amp:this.amp,fold:this.fold,ground:this.gr,turn:clamp(this.roll,-1,1),pitch:f[29],speed:f[28],look:[this.ly,this.lp],mouth:this.mouth,land:this.land,brake:this.brake,crouch:this.cr,wind:clamp(f[28]/50),walk:this.wk,walkA:this.wa});d.g.updateMatrixWorld(true);if(this.fire>.05){t2.set(0,-.16,2.05);d.b.head.localToWorld(t2);this.aim.lerp(t3.set(f[24],f[25],f[26]),k).normalize();flame(this,t2.clone(),this.aim,this.v,this.fire,dt,DRG[this.dr].f)}},
 ev(e){if(!e||!YX)return;const o=e;switch(o.k){case'bl':YX.blast(+o.x,+o.y,+o.z,clamp(+o.r,1,20),clamp(+o.pw,1,60),{small:o.s==1,ram:o.s==2,net:1});break;case'ig':YX.ignite(o.b|0,.25,1);break;case'co':{const S=YX.frac(o.b|0);if(S){YX.collapse(S,clamp(o.l|0,0,S.nl-1),0,0,1);YX.ras(S)}break}case'sh':{const s=VEH.ships[o.i|0];if(s){s.hp=min(s.hp,+o.h);s.fr=1}break}case'to':if(!G.on[o.i|0]&&LD.bea[o.i|0])ignite(o.i|0);break;case'ro':SN.roar(.7,0,DRG[max(0,this.dr)].pit,.6);break;case'fb':shoot(0,V3(...o.p),V3(...o.d),V3(...o.v),max(0,this.dr));break;
   case'sy':for(const b of o.c||[])YX.quiet(b);for(const[b,u]of o.u||[])setBS(b,0,u);for(const i of o.l||[])if(!G.on[i])ignite(i);break}},
 sync(){const c=[...YX.fallen],u=[];for(let b=0;b<LD.B.length;b++)if(BS.a[b*4]>90&&!YX.fallen.has(b))u.push([b,+(BS.a[b*4]/255).toFixed(2)]);NET.sendEvent({k:'sy',c,u,l:G.on.map((v,i)=>v?i:-1).filter(i=>i>=0)})}};
// ---- giriş ekranı
const CO={open:0,busy:0,st:'off',
 init(){$('drs').innerHTML=DRG.map((d,i)=>`<button type="button" aria-pressed="false" aria-label="${d.n}" style="--c:${d.c}"><i></i>${d.n}</button>`).join('');$('drs').querySelectorAll('button').forEach((b,i)=>b.addEventListener('click',()=>{setDragon(i);SN.x&&roar()}));
  if(!hasNet()){$('g2').style.display='none';return}
  $('g2').addEventListener('click',()=>{this.open=1;$('co').hidden=false;$('mn').hidden=true});$('cb').addEventListener('click',()=>{NET.leave();this.open=0;$('co').hidden=true;$('mn').hidden=false;this.code('')});
  const go=async f=>{if(this.busy)return;this.busy=1;$('co').classList.add('w');try{await f()}catch(e){this.say(e&&e.net?e.message:'Alınmadı: '+(e&&e.message||e))}this.busy=0;$('co').classList.remove('w')};
  const host=lan=>go(async()=>{PEER.guest=false;this.code('');const c=await NET.host({lan});this.code(typeof c=='string'?c:NET.code,lan)});$('ch').addEventListener('click',()=>host(false));$('cl').addEventListener('click',()=>host(true));
  const join=()=>go(async()=>{const v=$('ci').value.trim();if(!v){$('ci').focus();return}PEER.guest=true;await NET.join(v)});$('cj').addEventListener('click',join);$('ci').addEventListener('keydown',e=>{e.stopPropagation();if(e.key=='Enter')join()});
  $('cc').addEventListener('click',()=>{navigator.clipboard&&navigator.clipboard.writeText($('ck').textContent).then(()=>this.say('Kod kopyalandı. Yoldaşına göndər.')).catch(()=>{})});$('cs1').addEventListener('click',begin);
  NET.onState=(s,t)=>this.state(s,t);NET.onPeerState=(f,a)=>PEER.recv(f,a);NET.onEvent=e=>PEER.ev(e);
  $('hl').addEventListener('click',e=>{e.stopPropagation();NET.leave()})},
 code(c,lan){$('ck').textContent=c||'';$('cr').hidden=!c;$('crn').textContent=lan?'Yoldaşın bu ünvanı yazsın (eyni şəbəkə və ya Radmin VPN):':'Yoldaşın bu kodu yazsın:'},
 say(t){$('cs').textContent=t||''},
 state(s,t){const o=this.st;this.st=s;this.say(t);$('cs1').hidden=s!='on';if(s=='on'&&o!='on'){NET.micInit&&Promise.resolve(NET.micInit()).catch(()=>{});SN.beep(1180,.06);if(!PEER.guest)setTimeout(()=>PEER.sync(),400)}if(s!='on')PTT(0);if(G.mode!='title'&&t&&(s!=o||s=='on'))cap(t,4);$('hl').hidden=s=='off'},
 hide(){this.open=0;if(netOn()&&PEER.guest){P.p.x+=8;P.p.z+=5}},
 ui(){const on=netOn();$('pt').hidden=!on;if(!on){$('pm').style.opacity=0;return}const me=NET.talking,he=NET.peerTalking;$('pt').className='u'+(me?' me':'')+(he?' he':'');$('ptx').textContent=me?'Danışırsan':he?'Yoldaşın danışır':KB.name('danis')+' basılı saxla: danış'},
 mark(){if(!netOn()||!PEER.d||!PEER.mo){$('pm').style.opacity=0;return}const m=$('pm');tmp.copy(PEER.p);tmp.y+=5;const D=tmp.distanceTo(P.p);tmp.project(cam);const bh=tmp.z>1;let x=tmp.x,y=tmp.y;if(bh){x=-x;y=-y}const e=max(abs(x)/.9,abs(y)/.8);if(bh||e>1){const q=1/max(e,.001);x*=q;y*=q}m.style.opacity=D<14?0:.95;m.style.transform=`translate(${(x*.5+.5)*innerWidth|0}px,${(-y*.5+.5)*innerHeight|0}px) translate(-50%,-100%)`;m.lastElementChild.textContent=`Yoldaş, ${D<995?(D|0)+' m':(D/1000).toFixed(1).replace('.',',')+' km'}`;m.style.setProperty('--o',DRG[max(0,PEER.dr)].c)}};
