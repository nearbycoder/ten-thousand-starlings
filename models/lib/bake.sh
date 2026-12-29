#!/usr/bin/env bash
# bake.sh <bloodshot copy> <film> <card number> <act/name> <x0,y0,x1,y1> [cards.py options]
# Renders both passes at about 1.6 times the finished size and paints the card. SS=1.6 by default, SIZE=1024.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; bs="$1"; film="$2"; card="$3"; name="$4"; b="$5"; shift 5
py="$HOME/idle8/tts-work/py/.venv/bin/python"; size="${SIZE:-1024}"; ss="${SS:-1.6}"
wh="$($py - "$b" "$size" "$ss" <<'P'
import sys
x0,y0,x1,y1=map(float,sys.argv[1].split(',')); w,h=x1-x0,y1-y0; s=float(sys.argv[2])*float(sys.argv[3])/max(w,h)
print(f"{max(64,round(w*s/2)*2)}x{max(64,round(h*s/2)*2)}")
P
)"
IFS=, read -r X0 Y0 X1 Y1 <<<"$b"; fr=(--set x0=$X0 --set y0=$Y0 --set x1=$X1 --set y1=$Y1)
t="$bs/target/bake-$film-$card"; rm -rf "$t"; mkdir -p "$t"; cd "$bs"
BLOODSHOT_AOV=albedo,diffuse,normal,depth,roughness BLOODSHOT_AOV_DIR="$t/a" "./target/$film" --set card=$card --set pass=0 "${fr[@]}" --size $wh --scale 1 --still "$t/a.png" --at f0 >/dev/null
BLOODSHOT_AOV=albedo,depth BLOODSHOT_AOV_DIR="$t/m" "./target/$film" --set card=$card --set pass=1 "${fr[@]}" --size $wh --scale 1 --still "$t/m.png" --at f0 >/dev/null
$py "$here/../../tools/cards.py" "${CMD:-card}" "$name" --paint "$t/a" --mask "$t/m" --size "$size" --bounds "$b" "$@"
[ -n "$KEEP" ] || rm -rf "$t"
