#!/bin/bash
# go.sh film card name W H scale
cd ~/idle8/tts-work/bs-crossing; mkdir -p out
f=$1;c=$2;n=$3;W=$4;H=$5
rm -rf out/$n; mkdir -p out/$n/a0 out/$n/a1
BLOODSHOT_AOV=albedo,normal,depth,roughness,diffuse,id BLOODSHOT_AOV_DIR=out/$n/a0 ./target/$f --still out/$n/beauty.png --at f0 --set card=$c --set pass=0 --size ${W}x${H} --scale 1 >out/$n/log0 2>&1 || tail -5 out/$n/log0
BLOODSHOT_AOV=albedo,depth BLOODSHOT_AOV_DIR=out/$n/a1 ./target/$f --still out/$n/mask.png --at f0 --set card=$c --set pass=1 --size ${W}x${H} --scale 1 >out/$n/log1 2>&1 || tail -5 out/$n/log1
ls out/$n/a0 out/$n/a1
