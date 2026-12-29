#!/bin/bash
# Bakes one card of the tree from the built film, then cleans its edges.
# Use: models/tree/bake.sh PROGRAM part name WxH finalsize samples "cards.py options"    then run places.sh once for all.
# Parts: 0 oak, 1 swing, 2 bench, 3 lantern, 4 notebook, 5 bank, 6 nest, 7 feather, 8 post. WxH must be even.
B=$(realpath "$1"); P=$2; N=$3; S=$4; F=$5; Q=$6; O=$7; R=$(cd "$(dirname "$0")/../.." && pwd); T=$(mktemp -d ~/idle8/tts-work/bs-tree/r/k$P.XXXX); PY=~/idle8/tts-work/py/.venv/bin/python
cd ~/idle8/tts-work/bs-tree; mkdir -p $T/a $T/m
BLOODSHOT_AOV=albedo,diffuse,normal,depth,roughness BLOODSHOT_AOV_DIR=$T/a timeout 1500 $B --set part=$P --set pass=0 --set spp=$Q --size $S --scale 1 --still $T/a.png --at f0 >$T/a.log 2>&1 &
BLOODSHOT_AOV=albedo,depth BLOODSHOT_AOV_DIR=$T/m timeout 1500 $B --set part=$P --set pass=1 --set spp=24 --size $S --scale 1 --still $T/m.png --at f0 >$T/m.log 2>&1 &
wait
read X0 Y0 X1 Y1 < <(python3 -c "
f={0:(3.1,7.75,17.4),1:(0,2.05,5.0),2:(0,1.0,2.3),3:(0,.76,1.75),4:(0,.42,1.5),5:(0,.2,3.4),6:(0,.22,1.1),7:(0,.75,2.0),8:(0,5.3,11.4)}[$P];w=f[2]*${S%x*}/${S#*x}
print(f[0]-w/2,f[1]-f[2]/2,f[0]+w/2,f[1]+f[2]/2)")
$PY $R/tools/cards.py card tree/$N --paint $T/a --mask $T/m --size $F --bounds="$X0,$Y0,$X1,$Y1" $O && $PY $R/models/tree/defringe.py $R/unity/Assets/Resources/Cards/tree/${N}_col.png || tail -3 $T/a.log $T/m.log
rm -rf $T
