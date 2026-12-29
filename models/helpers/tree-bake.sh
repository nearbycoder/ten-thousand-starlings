#!/bin/bash
# bake.sh BIN part name WxH finalsize spp "opts"
B=$1; P=$2; N=$3; S=$4; F=$5; Q=$6; O=$7; cd ~/idle8/tts-work/bs-tree; R=$HOME/Sites/ten-thousand-starlings
rm -rf r/a$P r/m$P; mkdir -p r/a$P r/m$P
BLOODSHOT_AOV=albedo,diffuse,normal,depth,roughness BLOODSHOT_AOV_DIR=r/a$P timeout 280 $B --set part=$P --set pass=0 --set spp=$Q --size $S --scale 1 --still r/a$P.png --at f0 2>&1 | grep -v wrote | tail -2
BLOODSHOT_AOV=albedo,depth BLOODSHOT_AOV_DIR=r/m$P timeout 200 $B --set part=$P --set pass=1 --set spp=32 --size $S --scale 1 --still r/m$P.png --at f0 2>&1 | grep -v wrote | tail -2
W=${S%x*}; H=${S#*x}
read X0 Y0 X1 Y1 < <(python3 -c "
f={0:(3.1,7.75,17.4),1:(0,2.05,5.0),2:(0,1.0,2.3),3:(0,.76,1.75),4:(0,.42,1.5),5:(0,.2,3.4),6:(0,.22,1.1),7:(0,.75,2.0),8:(0,5.3,11.4)}[$P];w=f[2]*$W/$H
print(f[0]-w/2,f[1]-f[2]/2,f[0]+w/2,f[1]+f[2]/2)")
~/idle8/tts-work/py/.venv/bin/python $R/tools/cards.py card tree/$N --paint r/a$P --mask r/m$P --size $F --bounds="$X0,$Y0,$X1,$Y1" $O
rm -rf r/a$P r/m$P
