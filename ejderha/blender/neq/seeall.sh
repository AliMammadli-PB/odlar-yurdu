cd /home/user/baku/ejderha/blender/neq
../venv/bin/python - <<'P' > shot/seeargs.json
import json;print(json.dumps([[n,l,a,e] for l in(0,1) for n in 'sedan hatch suv jiquli taxi bus van truck tanker ferry yacht sail tour tug fisher crane'.split() for a,e in((40,14),(215,20),(100,45))]))
P
../venv/bin/python see.py "$(cat shot/seeargs.json)" > shot/see.log 2>&1; echo END >> shot/see.log
