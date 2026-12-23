// real Bakı məlumatını oyun pəncərəsinə kəsib sıxır
const fs=require('fs'),z=require('zlib');const d='/home/user/baku/site/data/',B='/home/user/baku/ejderha/build/';let src=fs.readFileSync('/home/user/baku/site/worker.js','utf8');src=src.slice(0,src.indexOf('// ---- SDF'));
const parse=new Function(src+';return parse')(),c=JSON.parse(fs.readFileSync(d+'city.json')),inf=b=>{for(const f of['inflateRawSync','gunzipSync','inflateSync'])try{return z[f](b)}catch(e){}return b};
const OX=1396,OZ=196,HW=4080,Q=8,q=v=>Math.max(-32700,Math.min(32700,Math.round(v*Q)));const bl=[],rd=[],gr=[],tr=[],tk={};
const keys=Object.keys(c.regions).sort((a,b)=>{const[p,q]=a.split('_').map(Number),[r,s]=b.split('_').map(Number);return q-s||p-r});
for(const k of keys){const b=inf(fs.readFileSync(d+`r${k}.bin`)),dv=new DataView(b.buffer,b.byteOffset,b.length),[I,J]=k.split('_').map(Number);let o=0;for(let n=0;n<64;n++){const l=dv.getUint32(o,true),X=-10000+(I*8+(n&7))*500+250-OX,Z=-17000+(J*8+(n>>3))*500+250-OZ;if(l&&Math.abs(X)<HW+400&&Math.abs(Z)<HW+400){const t=parse(new DataView(b.buffer,b.byteOffset+o+4,l),X,Z),ab=p=>{const a=[];for(let i=0;i<p.length;i+=2)a.push(p[i]+X,p[i+1]+Z);return a},inn=p=>Math.abs(p[0])<HW&&Math.abs(p[1])<HW;
  for(const x of t.B){const R=x.R.map(ab);if(!inn(R[0]))continue;bl.push({h:x.h,s:x.s,r:x.r,R})}
  for(const s of t.S){const p=ab(s.p);if(!inn(p))continue;rd.push({c:s.c,f:s.f,w:s.w,p,y:s.y})}
  for(const v of t.V)if(v.k==1||v.k==4){const R=ab(v.R[0]);if(inn(R)&&R.length>5)gr.push(R)}
  for(const q of t.T){const p=[q[0]+X,q[1]+Z];if(inn(p)){tr.push([p[0],p[1],q[2],q[3]]);tk[q[2]]=(tk[q[2]]||0)+1}}}o+=4+l}}
const out={},pl=(n,a)=>out[n]=Buffer.from(a),pts=(n,L)=>{const x=[],y=[];let a=0,b=0;for(const p of L)for(let i=0;i<p.length;i+=2){const u=q(p[i]),v=q(p[i+1]);x.push((u-a)&65535);y.push((v-b)&65535);a=u;b=v}pl(n,[...x.map(v=>v&255),...x.map(v=>v>>8),...y.map(v=>v&255),...y.map(v=>v>>8)].reduce((A,v,i)=>(A[i]=v,A),new Uint8Array(x.length*4)))};
const u16=(n,a)=>{const o=new Uint8Array(a.length*2);a.forEach((v,i)=>{o[i]=v&255;o[i+a.length]=(v>>8)&255});pl(n,o)};
u16('bh',bl.map(b=>Math.round(b.h*10)));pl('bs',bl.map(b=>b.s|(b.r?16:0)));pl('br',bl.map(b=>b.R.length));u16('bn',bl.flatMap(b=>b.R.map(r=>r.length/2)));pts('bp',bl.flatMap(b=>b.R));
pl('rc',rd.map(r=>r.c));pl('rf',rd.map(r=>r.f));pl('rw',rd.map(r=>Math.round(r.w*10)));u16('rn',rd.map(r=>r.p.length/2));pts('rp',rd.map(r=>r.p));u16('ry',rd.filter(r=>r.f&1).flatMap(r=>[...r.y].map(v=>Math.round((v+27)*10)&65535)));
u16('gn',gr.map(g=>g.length/2));pts('gp',gr);let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const tt=tr.filter(()=>rnd()<Math.min(1,26000/tr.length));pts('tp',tt);pl('tk',tt.map(t=>t[2]));
out.hh=fs.readFileSync(B+'h.bin');out.oo=fs.readFileSync(B+'o.bin');
const LM={};for(const k in c.landmarks)LM[k]=c.landmarks[k].map(p=>[+(p[0]).toFixed(1),+(p[1]).toFixed(1)]);
const names=Object.keys(out),raw=Buffer.concat(names.map(n=>out[n])),cz=z.deflateRawSync(raw,{level:9});fs.writeFileSync(B+'city.bin',cz);fs.writeFileSync(B+'city.json',JSON.stringify({S:names.map(n=>[n,out[n].length]),LM,nb:bl.length,nr:rd.length,ng:gr.length,nt:tt.length}));
console.log({bina:bl.length,yol:rd.length,yashil:gr.length,agac:tr.length,tk,raw:raw.length,sixilmis:cz.length});for(const n of names)console.log(n,out[n].length,z.deflateRawSync(out[n],{level:9}).length);
