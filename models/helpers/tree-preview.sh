#!/bin/bash
# rr.sh BIN SPP "part WxH" ...
B=$1; S=$2; shift 2; cd ~/idle8/tts-work/bs-tree
for q in "$@"; do set -- $q; timeout 110 $B --set part=$1 --set spp=$S --set sun=1 --size $2 --scale 1 --still r/p$1.png --at f0 2>&1 | grep -v falling | tail -1 & done; wait
