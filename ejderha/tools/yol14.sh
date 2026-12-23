# yol14.sh ad gecə x z dx dz h : 12 kadr, bir nöqtə
cd /home/user/baku/ejderha
J="FLY S.night=S.to=$2;S.tod=\$N;S.redo=10;S.amb='';G.cam=0;G.mode='x';const h=LD.h($3,$4);P.p.set($3+60,h+300,$4);step(.02);const VC=()=>{cam.position.set($3,h+$7,$4);cam.lookAt($3+$5*40,h+$7+${8:-2.5},$4+$6*40);cam.updateMatrixWorld()};VC();step(.001);VC();step(.001);for(let i=0;i<12;i++){VC();render(.0005)};return [LD.nStreet,LD.nTree,LD.lampA.length/4,LD.posts.geometry.instanceCount]"
N=9.6;[ $2 = true ] && N=21;J="${J//\$N/$N}";TT=${TT:-110} bash tools/run2.sh ${WH:-960 540} ${Q:-2} "$1" "$J" 2>&1 | cut -c1-700
