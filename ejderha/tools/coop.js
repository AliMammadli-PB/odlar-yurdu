// iki pəncərəli co-op sınağı (LAN rölesi, Linux serveri)
const {chromium}=require('playwright'),cp=require('child_process');
(async()=>{const srv=cp.spawn('./exe/dist/odlar-server',['-server','-dir','exe/oyun','-port','28555'],{stdio:'ignore'});process.on('exit',()=>srv.kill());await new Promise(r=>setTimeout(r,900));
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--autoplay-policy=no-user-gesture-required']});
 const T0=Date.now(),lg=(...a)=>console.log(((Date.now()-T0)/1000).toFixed(1),...a);
 const mk=async n=>{const c=await b.newContext({viewport:{width:560,height:320},permissions:['microphone','clipboard-read']});const p=await c.newPage();p.on('pageerror',e=>lg(n,'PE',e.stack.slice(0,500)));p.on('console',m=>{if(m.type()=='error')lg(n,m.text().slice(0,300))});await p.goto('http://127.0.0.1:28555/index.html?hold=1&q=0');await p.waitForFunction('window.__ready',null,{timeout:80000});return p};
 const[A,B]=await Promise.all([mk('A'),mk('B')]);lg('yükləndi');
 await A.click('#g2');await A.click('#cl');await A.waitForFunction("document.getElementById('ck').textContent.length>3",null,{timeout:8000});const code=await A.textContent('#ck');lg('ünvan',code.replace(/\d+\.\d+$/,'x.x'));
 await B.evaluate(()=>window.__g.setDragon(2));await B.click('#g2');await B.fill('#ci','127.0.0.1');await B.click('#cj');
 for(const p of[A,B])await p.waitForFunction("!document.getElementById('cs1').hidden",null,{timeout:15000}).catch(async()=>lg('qoşulmadı',await p.textContent('#cs')));lg('A:',await A.textContent('#cs'),'| B:',await B.textContent('#cs'));
 await A.click('#cs1');await B.click('#cs1');
 const st=(p,n,f='')=>p.evaluate(async([n,f])=>{const g=window.__g;if(f)new Function('g','with(g){'+f+'}')(g);for(let i=0;i<n;i++){g.step(.033);if(i%6==0)await new Promise(r=>setTimeout(r,16))}return{p:g.P.p.toArray().map(v=>+v.toFixed(1)),peer:g.PEER.p?g.PEER.p.toArray().map(v=>+v.toFixed(1)):0,dr:g.P.dr,pdr:g.PEER.dr,mode:g.G.mode,st:g.YX.st.size,bu:g.YX.bu.size}},[n,f]);
 const both=async(n,fa,fb)=>Promise.all([st(A,n,fa),st(B,n,fb)]);
 let r=await both(40,'P.p.set(-1300,70,-300);P.gr=0;P.land=0;G.mode="fly"','P.p.set(-1270,72,-300);P.gr=0;P.land=0;G.mode="fly"');lg(JSON.stringify(r));
 r=await both(30,'let k=LD.B.findIndex(b=>b&&b.h>14&&b.ar>400&&Math.hypot(b.cx-P.p.x,b.cz-P.p.z)<260);const b=LD.B[k];window.kb=k;YX.blast(b.cx,b.av+b.h*.5,b.cz,11,25,{})','');lg('partlayış',JSON.stringify(r));
 lg('eyni bina?',await A.evaluate(()=>[...window.__g.YX.st.keys()]),await B.evaluate(()=>[...window.__g.YX.st.keys()]));
 await A.keyboard.down('v');await new Promise(r=>setTimeout(r,1500));await both(6);lg('danışıq A:',await A.textContent('#ptx'),'| B:',await B.textContent('#ptx'));await A.keyboard.up('v');await new Promise(r=>setTimeout(r,600));await both(4);lg('buraxdı A:',await A.textContent('#ptx'),'| B:',await B.textContent('#ptx'));
 await B.evaluate(()=>{const g=window.__g;g.CC.cut=1;for(let i=0;i<3;i++){g.step(.03);g.render(.03)}});await B.screenshot({path:'/tmp/odlar/shot/coopB.png'});lg('görüntü');
 await b.close();srv.kill()})().catch(e=>{console.log('XƏTA',e.message.slice(0,500));process.exit(1)});
