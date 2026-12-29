#!/bin/bash
# Render town models and turn them into painted cards.
#   models/town/cards.sh <bloodshot checkout> name ...        (names from the table below; "all" for every one)
# QUICK=1 renders at half size. SS=1.5 renders larger than the final picture. KEEP=1 keeps the raw passes.
# FILM=name uses another build of the film (make.sh <checkout> name), so one can be tried while the other renders.
# FROM=paint paints again from kept passes. Every render and every paint waits for one of the machine's places (HEAVY).
here="$(cd "$(dirname "$0")" && pwd)"; root="$here/../.."; bs="$(cd "$1" && pwd)" || exit 1; shift
[ -f "$root/tools/env.sh" ] && . "$root/tools/env.sh"; py="${PY:-python3}"
for d in "$HOME/idle8/tts-work" "$HOME/idle8/tts"; do   # two machines, two layouts: take what is there
  [ -x "$py" ] || for q in "$d/py/.venv/bin/python" "$d/py/bin/python"; do [ -x "$q" ] && py="$q" && break; done
  [ -n "${HEAVY:-}" ] || { [ -x "$d/heavy.sh" ] && HEAVY="$d/heavy.sh"; }
done
heavy="${HEAVY:-nice}"
# name | model | x0 | x1 | y0 | y1 | final long side | extra options for tools/cards.py
table='
terrace|0|-0.3|25.7|-0.1|15.6|2048|--detail 1.5 --stroke .8 --bottom
pub|1|-2.1|13.6|-0.1|17.3|1536|--detail 1.5 --stroke .8 --bottom
viaduct|2|0|22|-0.6|17.3|2048|--detail 1.2 --stroke .9 --keep
viaduct2|24|0|22|-0.6|17.3|2048|--detail 1.2 --stroke .9 --keep --seed 7
train|3|-0.4|38.0|0|3.8|2048|--detail 1.7 --stroke .6 --bottom
lamp|4|-0.7|0.7|0|5.2|1024|--detail 1.6 --stroke .7 --bottom
narrowboat|5|-0.7|19.1|-0.45|3.1|2048|--detail 1.7 --stroke .6 --bottom
terrace2|6|-0.3|23.5|-0.1|16.0|2048|--detail 1.5 --stroke .8 --bottom
church|7|-0.6|20.6|0|37.4|2048|--detail 1.3 --stroke .9 --bottom
chimney|8|-2.8|2.8|0|43.6|1536|--detail 1.2 --stroke .8 --bottom
mill|9|-0.6|34.6|0|29.2|1536|--detail 1.4 --stroke .8 --bottom
gasometer|10|-14.2|14.2|0|22.2|1280|--detail 1.3 --stroke .8 --bottom
rooftops|11|0|37|-0.5|13.6|2048|--detail 1.4 --stroke .8 --bottom
terrace_houses|12|0|24|-0.1|13|2048|--detail 1.4 --stroke .8 --bottom
phonebox|13|-0.75|0.75|-0.05|2.75|1024|--detail 1.6 --stroke .7 --bottom
lockgate|14|-7|7|-0.8|5.2|1536|--detail 1.4 --stroke .8 --bottom
quay|15|0|16|-0.9|2.2|2048|--detail 1.3 --stroke .8 --keep
bench|16|-1.7|1.7|0|2.2|1024|--detail 1.6 --stroke .7 --bottom
tree|17|-5.6|5.6|0|12.6|1536|--detail 1.4 --stroke .7 --bottom
footbridge|18|-12|12|-0.5|9.6|2048|--detail 1.4 --stroke .8 --bottom
poles|19|0|18|0|9.6|1280|--detail 1.5 --stroke .7 --keep
hills|20|0|170|-0.6|40|2048|--detail 1.4 --stroke .8 --keep
railings|21|0|12|-3.2|2.4|1536|--detail 1.3 --stroke .8 --keep
branches|22|-8|8|-6|1|1280|--detail 1.3 --stroke .8
starlight|23|0|12|-2.4|0.4|1024|--detail 1.4 --stroke .7 --keep
tower|25|-2.3|2.3|-0.6|22.2|1536|--detail 1.3 --stroke .8
narrowboat2|26|-0.7|19.1|-0.45|3.1|2048|--detail 1.7 --stroke .6 --bottom
cobbles|50|0|4|0|4|512|GROUND --detail 1.2
quay_stone|51|0|4|0|4|512|GROUND --detail 1.2
'
frame() {   # sets name card size opts W H cx cy h o
  IFS='|' read -r name card x0 x1 y0 y1 size opts <<< "$(echo "$table" | grep "^$1|")"
  read -r W H cx cy h <<< "$("$py" -c "
x0,x1,y0,y1,s=$x0,$x1,$y0,$y1,$size*(0.5 if '${QUICK:-}' else ${SS:-1.0})
w,h=x1-x0,y1-y0; k=min(s/max(w,h),3072/max(w,h)); W=int(round(w*k/8))*8; H=int(round(h*k/8))*8
print(W,H,(x0+x1)/2,(y0+y1)/2,(x1-x0)*H/W)")"
  o="$bs/aov/$name"
}
render() {
  frame "$1"; rm -rf "$o"; mkdir -p "$o"/paint "$o"/mask "$o"/lit
  common="--set card=$card --set h=$h --set cx=$cx --set cy=$cy --size ${W}x${H} --scale 1 --at f0"
  cd "$bs" || exit 1
  for p in "0 paint albedo,diffuse,normal,depth,roughness" "1 mask albedo,depth" ; do
    set -- $p
    sp=${SPP:-24}; [ "$1" = 1 ] && sp=8
    BLOODSHOT_SPP=$sp BLOODSHOT_AOV=$3 BLOODSHOT_AOV_DIR=$o/$2 "./target/${FILM:-town}" --still "$o/$2.png" --set pass=$1 $common >"$o/$2.log" 2>&1 || { echo "FAIL $name $2"; tail -3 "$o/$2.log"; exit 1; }
  done
  BLOODSHOT_SPP=16 "./target/${FILM:-town}" --stills "$o/lit" --negative --set pass=2 $common >"$o/lit.log" 2>&1 || { echo "FAIL $name lit"; tail -3 "$o/lit.log"; }
}
# How each place has weathered: soot, wet foot in metres, moss, salt. See weather.py.
weather() {
  case "$1" in
    viaduct) w="--soot .62 --damp 1.6 --moss .7 --salt .55 --wall .35 --wrap";;
    tower) w="--soot .6 --damp 1.6 --moss .7 --salt .5 --wall .35";;
    viaduct2) w="--soot .66 --damp 1.6 --moss .7 --salt .6 --wall .35 --wrap --seed 4";;
    terrace|terrace2|terrace_houses) w="--soot .5 --damp .35 --moss .1 --salt .2";;
    pub) w="--soot .42 --damp .3 --moss .1 --salt .15";;
    church) w="--soot .62 --damp 1.2 --moss .4 --salt .1";;
    mill|chimney) w="--soot .7 --damp 1.5 --moss .3 --salt .3";;
    gasometer) w="--soot .6 --damp 1 --moss .2 --salt 0 --wall .4";;
    footbridge) w="--soot .5 --damp 1.3 --moss .6 --salt .3 --wall .35";;
    rooftops) w="--soot .5 --damp .4 --moss .2 --salt .15";;
    lockgate) w="--soot .45 --damp 1.2 --moss .8 --salt .1";;
    *) return;;
  esac
  "$py" "$here/weather.py" "$o/paint" " $x0,$y0,$x1,$y1" $w
}
finish() {
  frame "$1"; weather "$1"; cd "$root" || exit 1; s=$size; [ -n "${QUICK:-}" ] && s=$((size/2))
  case "$opts" in
    GROUND*) "$py" tools/cards.py ground "town/$name" --paint "$o/paint" --size $size ${opts#GROUND};;
    *) lit="$(find "$o/lit" -name '*.exr' | head -1)"
       "$py" tools/cards.py card "town/$name" --paint "$o/paint" --mask "$o/mask" ${lit:+--lit "$lit"} --litmax 1.2 --size $s --bounds="$x0,$y0,$x1,$y1" $opts;;
  esac && [ -z "${KEEP:-}" ] && rm -rf "$o"
  # where the trimmed picture sits in its model: compose.py stands it by that
  "$py" - "$root/build/cards/town/$name.json" "$here/info.json" <<'PY'
import json, os, sys
a, b = sys.argv[1:]
if os.path.exists(a):
    q = json.load(open(a)); d = json.load(open(b)) if os.path.exists(b) else {}
    if "w" in q: d[q["card"].split("/")[1]] = {k: q[k] for k in ("x", "y", "w", "h")}; json.dump(d, open(b + ".tmp", "w"), indent=0, sort_keys=True); os.replace(b + ".tmp", b)
PY
  true
}
case "$1" in --render) render "$2"; exit;; --finish) finish "$2"; exit;; esac
# what stands behind the glass is painted by art.py; paint it again when it has changed
art="$bs/target/townpaint"; [ "$art/stain/albedo.png" -nt "$here/art.py" ] || "$py" "$here/art.py" "$art" || exit 1
names="$*"; [ "$names" = all ] && names="$(echo "$table" | grep . | cut -d'|' -f1)"
for n in $names; do
  echo "$table" | grep -q "^$n|" || { echo "no card called $n"; continue; }
  if [ "${FROM:-}" != paint ]; then "$heavy" "$here/cards.sh" "$bs" --render "$n" || continue; fi
  "$heavy" "$here/cards.sh" "$bs" --finish "$n"
done
