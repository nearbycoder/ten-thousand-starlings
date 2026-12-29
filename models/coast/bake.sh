#!/usr/bin/env bash
# bake.sh <name>...  Renders both passes of each card in cards.tsv and paints it. DRAFT=1 is half size, KEEP=1 keeps the renders in $BS/target/bake.
here="$(cd "$(dirname "$0")" && pwd)"; root="$here/../.."; bs="${BS:-$HOME/idle8/tts-work/bs-coast}"; PY="${PY:-$HOME/idle8/tts-work/py/.venv/bin/python}"; [ -x "$PY" ] || PY=python3
export BLOODSHOT_TRACE="${BLOODSHOT_TRACE:-auto}"; TMP="${TMPD:-$bs/target/bake}"; mkdir -p "$TMP"
one() {
  local name="$1"; IFS=$'\t' read -r _ film card x0 y0 x1 y1 size opts <<<"$(grep -E "^$name[[:space:]]" "$here/cards.tsv")"
  [ -z "$film" ] && { echo "no $name"; return 1; }
  local over=1.25 spp="${SPP:-20}"; [ -n "$DRAFT" ] && over=0.6 && spp=8
  read -r W H cx cy h <<<"$($PY -c "
x0,y0,x1,y1,s,o=$x0,$y0,$x1,$y1,$size,$over
w,h=x1-x0,y1-y0; k=min(s*o,2600)/max(w,h); W,H=int(w*k/8+.5)*8,int(h*k/8+.5)*8
print(W,H,(x0+x1)/2,(y0+y1)/2,h)")"
  local a="$TMP/${name}_a" m="$TMP/${name}_m"; rm -rf "$a" "$m"
  local cmdline=(--set card=$card --set cx=$cx --set cy=$cy --set h=$h --size ${W}x${H} --scale 1 --at f0)
  cd "$bs"
  BLOODSHOT_SPP=$spp BLOODSHOT_AOV=albedo,diffuse,normal,depth,roughness BLOODSHOT_AOV_DIR="$a" "./target/$film" "${cmdline[@]}" --set pass=0 --still "$TMP/$name.png" >"$TMP/$name.log" 2>&1 || { tail -5 "$TMP/$name.log"; return 1; }
  BLOODSHOT_SPP=8 BLOODSHOT_AOV=albedo,depth BLOODSHOT_AOV_DIR="$m" "./target/$film" "${cmdline[@]}" --set pass=1 --still "$TMP/$name.png" >>"$TMP/$name.log" 2>&1 || { tail -5 "$TMP/$name.log"; return 1; }
  if [ "${opts%% *}" = ground ]; then $PY "$root/tools/cards.py" ground "coast/$name" --paint "$a" --mask "$m" --size $size ${opts#ground}
  else $PY "$root/tools/cards.py" card "coast/$name" --paint "$a" --mask "$m" --size $size --bounds=$x0,$y0,$x1,$y1 $opts | tee "$here/.place_$name"; fi
  [ -n "$KEEP" ] || rm -rf "$a" "$m" "$TMP/$name.png"
}
for n in "$@"; do ( one "$n" ) & while [ "$(jobs -r | wc -l)" -ge "${JOBS:-1}" ]; do sleep 0.3; done; done; wait
