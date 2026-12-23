# simvol binaları çək: lm.sh ad gecə(true/false) x y z hx hy hz ...
cd /home/user/baku/ejderha; N=$1; T=$2; shift 2; A=()
S0="FLY S.night=S.to=$T;S.tod=$([ $T = true ] && echo 21 || echo 8.8);S.redo=10;S.amb='';G.cam=0;G.mode='x';window.VV=(x,y,z,a,b,c,n=3)=>{P.p.set(x+60,y+300,z);step(.02);cam.position.set(x,y,z);cam.lookAt(a,b,c);cam.updateMatrixWorld();for(let i=0;i<n;i++)render(.03)};"
i=0; while [ $# -gt 0 ]; do A+=("$N$i" "$S0 const e=ABD.it.find(e=>e.n==\"$1\");const a=$2;VV(e.c[0]+Math.sin(a)*e.r*$3,e.y0+$4,e.c[2]+Math.cos(a)*e.r*$3,e.c[0],e.c[1],e.c[2],i_)"); S0="FLY "; i=$((i+1)); shift 4; done
A=("${A[@]//i_/3}"); TT=112 TO=90000 bash tools/run2.sh 960 540 1 "${A[@]}" 2>&1 | cut -c1-400
