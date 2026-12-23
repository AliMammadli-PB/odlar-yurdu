// yalnız WASD: kamera personajın arxasına keçirmi, divara girirmi
const fs=require('fs');const s=fs.readFileSync('tools/shot.js','utf8').split(" for(const a of process.argv.slice(2))")[0];
eval(s+`
 await p.evaluate(()=>{DBG.set(15,0);DBG.begin('walk');DBG.P.x=239;DBG.P.z=-750;DBG.P.yaw=DBG.P.hd=1.2;DBG.third(true)});
 const run=(s,keys)=>p.evaluate(async([s,keys])=>{const D=DBG,P=D.P;for(const k of keys)D.K[k]=true;const w=a=>Math.atan2(Math.sin(a),Math.cos(a));const x0=P.x,z0=P.z,y0=P.yaw;let inside=0,mj=0,py=P.yaw,px=D.cam.position.clone(),mc=0,dist=0,lx=P.x,lz=P.z;const n=s*60|0;for(let i=0;i<n;i++){D.tick(1/60,i/60+performance.now()/1000);if(i%30===0)await new Promise(r=>setTimeout(r,8));mj=Math.max(mj,Math.abs(w(P.yaw-py)));py=P.yaw;mc=Math.max(mc,px.distanceTo(D.cam.position));px.copy(D.cam.position);dist+=Math.hypot(P.x-lx,P.z-lz);lx=P.x;lz=P.z;const q={x:D.cam.position.x,z:D.cam.position.z};if(D.collide(q,.05,D.cam.position.y-.1,D.cam.position.y+.1))inside++}for(const k of keys)D.K[k]=false;return{keys:keys.join('+'),yaw:+w(P.yaw-y0).toFixed(2),headVsCam:+w((P.hd??P.yaw)-P.yaw).toFixed(2),dist:+dist.toFixed(1),maxYawStep:+mj.toFixed(3),maxCamStep:+mc.toFixed(2),camInside:inside+'/'+n}},[s,keys]);
 await run(5,[]);const o=[];for(const[t,k]of[[3,['KeyW']],[1.5,['KeyW','KeyA']],[2,['KeyD']],[2,['KeyS']],[3,['KeyW','ShiftLeft']]])o.push(await run(t,k));
 const snap=async n=>{await p.evaluate(()=>DBG.render());await p.screenshot({path:'/tmp/odlar/shot/'+n+'.png'})};
 await p.evaluate(()=>{DBG.K.KeyW=DBG.K.KeyA=true;for(let i=0;i<22;i++)DBG.tick(1/60,performance.now()/1000)});await snap('k1');await p.evaluate(()=>{DBG.K.KeyW=DBG.K.KeyA=false});
 for(const m of['car','dragon','fly']){await p.evaluate(m=>DBG.mode(m,true),m);o.push({m,...await run(4,['KeyW'])},{m,...await run(2,['KeyW','KeyA'])});if(m!=='fly')await snap('k_'+m)}
 for(const l of o)console.log(JSON.stringify(l));await b.close();srv.close()})();`);
