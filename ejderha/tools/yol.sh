# yol boyu görünüş: yol.sh ad gecə x z dx dz hündürlük ...
cd /home/user/baku/ejderha; N=$1; T=$2; shift 2; A=()
S0="FLY S.night=S.to=$T;S.tod=$([ $T = true ] && echo 21 || echo 9.6);S.redo=10;S.amb='';G.cam=0;G.mode='x';window.VV=(x,z,dx,dz,u)=>{const h=LD.h(x,z);P.p.set(x+60,h+300,z);step(.02);cam.position.set(x,h+u,z);cam.lookAt(x+dx*40,h+u+2.5,z+dz*40);cam.updateMatrixWorld();for(let i=0;i<(window.NF||3);i++)render(.0005)};"
i=0; while [ $# -gt 0 ]; do A+=("$N$i" "$S0 VV($1,$2,$3,$4,$5)"); S0="FLY "; i=$((i+1)); shift 5; done
TT=270 TO=170000 bash tools/run2.sh ${WH:-1280 720} ${Q:-2} "${A[@]}" 2>&1 | cut -c1-600
