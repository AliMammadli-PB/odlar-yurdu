// işçi testi: node tools/tw.js
const fs=require('fs'),z=require('zlib');const D='site/data/';
const src=fs.readFileSync('site/lib/earcut.min.js','utf8').replace(/^!function\(.*?\)\{.*?\}\(/,m=>m)+'';
global.self=global;let out;global.postMessage=(m)=>{out=m};
const vm=require('vm');global.module=undefined;global.exports=undefined;vm.runInThisContext(src);vm.runInThisContext(fs.readFileSync('site/worker.js','utf8'));
const b=z.inflateRawSync(fs.readFileSync(D+'terrain.bin')),n=1651*1276,H=new Int16Array(n);for(let j=0,k=0;j<1276;j++)for(let i=0;i<1651;i++,k++){const d=((b[k]|b[n+k]<<8)<<16>>16);H[k]=d+(i?H[k-1]:j?H[k-1651]:0)}
onmessage({data:{cmd:'init',H}});
const seen={};for(const[i,j]of[[20,33],[19,33],[21,32],[18,35],[34,25],[25,27],[30,20]]){const k=(i>>3)+'_'+(j>>3);if(!seen[k]){seen[k]=1;const f=z.inflateRawSync(fs.readFileSync(D+'r'+k+'.bin'));onmessage({data:{cmd:'region',key:k,buf:f.buffer.slice(f.byteOffset,f.byteOffset+f.length)}})}
 for(const lod of[0,1]){const t=performance.now();onmessage({data:{cmd:'tile',i,j,lod,id:1}});const r=out.r;if(!r){console.log(out.err);continue}console.log(i,j,lod,(performance.now()-t|0)+'ms verts',r.b.n,'tris',r.b.i.length/3,'trees',r.tr.length/5,'marks',r.mi.length/6,'lamps',r.lamps.length/4,'cars',r.cars.length/5,'seg',r.S.length,'signs',r.P.length)}}
