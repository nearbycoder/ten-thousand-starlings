#!/bin/bash
# places.sh nodes.txt : gathers the finished cards' frames and picks the perches. Writes Cards/tree/places.json
R="$(cd "$(dirname "$0")/../.." && pwd)"; PY=~/idle8/tts-work/py/.venv/bin/python; T="$R/build/cards/tree"
$PY - "$T" <<'P'
import json,glob,os,sys
out=[]
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    n=os.path.basename(f)[:-5]
    if n=="_cards": continue
    d=json.load(open(f)); 
    if "w" in d: out.append({"name":n,"x":round(d["x"]-d["w"]/2,3),"y":d["y"],"w":d["w"],"h":d["h"]})
json.dump(out,open(sys.argv[1]+"/_cards.json","w"))
P
$PY "$R/models/tree/places.py" "$1" "$T/_cards.json" "$R/unity/Assets/Resources/Cards/tree/places.json" "$R/unity/Assets/Resources/Cards/tree/oak_col.png"
