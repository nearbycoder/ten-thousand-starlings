#!/usr/bin/env bash
# bake.sh <name>...  Renders both passes of each card in cards.tsv and paints it. DRAFT=1 is half size.
here="$(cd "$(dirname "$0")" && pwd)"; root="$here/../.."; bs="${BS:-$HOME/idle8/tts-work/bs-coast}"; PY="$HOME/idle8/tts-work/py/.venv/bin/python"
one() {
  local name="$1"; IFS=$'\t' read -r _ film card x0 y0 x1 y1 size opts <<<"$(grep -P "^$name\t" "$here/cards.tsv")"
  [ -z "$film" ] && { echo "no $name"; return 1; }
  local over=1.5; [ -n "$DRAFT" ] && over=0.75
  read -r W H cx cy h <<<"$(python3 -c "
x0,y0,x1,y1,s,o=$x0,$y0,$x1,$y1,$size,$over
w,h=x1-x0,y1-y0; k=min(s*o,2600)/max(w,h); W,H=int(w*k/8+.5)*8,int(h*k/8+.5)*8
print(W,H,(x0+x1)/2,(y0+y1)/2,h)")"
  local a="$bs/target/${name}_a" m="$bs/target/${name}_m"; rm -rf "$a" "$m"
  local cmdline=(--set card=$card --set cx=$cx --set cy=$cy --set h=$h --size ${W}x${H} --scale 1 --at f0)
  cd "$bs"
  BLOODSHOT_AOV=albedo,diffuse,normal,depth,roughness BLOODSHOT_AOV_DIR="$a" "./target/$film" "${cmdline[@]}" --set pass=0 --still "$bs/target/$name.png" >"$bs/target/$name.log" 2>&1 || { tail -5 "$bs/target/$name.log"; return 1; }
  BLOODSHOT_AOV=albedo,depth BLOODSHOT_AOV_DIR="$m" "./target/$film" "${cmdline[@]}" --set pass=1 --still "$bs/target/$name.png" >>"$bs/target/$name.log" 2>&1 || { tail -5 "$bs/target/$name.log"; return 1; }
  $PY "$root/tools/cards.py" card "coast/$name" --paint "$a" --mask "$m" --size $size --bounds=$x0,$y0,$x1,$y1 $opts | tee "$here/.place_$name"
  rm -rf "$a" "$m" "$bs/target/$name.png"
}
for n in "$@"; do ( one "$n" ) & while [ "$(jobs -r | wc -l)" -ge "${JOBS:-3}" ]; do sleep 0.3; done; done; wait
