const fs=require('fs');const s=fs.readFileSync('tools/shot.js','utf8').split(" for(const a of process.argv.slice(2))")[0];
eval(s.replace("(async()=>{","(async()=>{")+`
 await p.evaluate(()=>{DBG.begin('walk')});await p.waitForTimeout(500);
 console.log(JSON.stringify(await p.evaluate(async()=>{const t=performance.now();while(performance.now()-t<5000){DBG.tick(.05,performance.now()/1000);await new Promise(r=>setTimeout(r,25))}const P=DBG.P,o=[];const x=P.x,z=P.z;for(const T of DBG.tiles.values()){if(!T.col)continue;for(const b of T.col){if(x-T.X>b.a-38&&x-T.X<b.b+38&&z-T.Z>b.c-38&&z-T.Z<b.d+38)o.push([+(b.top-DBG.ground(x,z)).toFixed(1),+(b.a+T.X).toFixed(0),+(b.b+T.X).toFixed(0),+(b.c+T.Z).toFixed(0),+(b.d+T.Z).toFixed(0)])}}return{x,z,g:DBG.ground(x,z),o}})));
 await b.close();srv.close()})();`);
