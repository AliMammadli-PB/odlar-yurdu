# ortak kısaltmalar: run.sh W H Q ad "js" ... ; js içinde FLY ve RUN(n)
cd /home/user/baku/ejderha
W=$1;H=$2;QQ=$3;shift 3;A=()
FLY='G.mode="fly";document.body.classList.remove("pre");document.body.classList.add("hide");document.getElementById("title").style.display="none";P.gr=0;P.land=0;G.first=1;CC.cut=1;'
while [ $# -gt 0 ];do J="${2//FLY/$FLY}";J=$(echo "$J"|sed -E 's/RUN\(([0-9]+)\)/for(let i=0;i<\1;i++){step(.03);render(.03)};/g');A+=("$1" "$J");shift 2;done
Q=$QQ timeout ${TT:-112} node tools/shot2.js $W $H "${A[@]}"
