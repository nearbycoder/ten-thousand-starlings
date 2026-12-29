#!/bin/bash
# Export every bird and small thing. models/birds/all.sh [name...]
# Writes GLB, ext maps, then the game's own .bytes and textures through tools/birdmesh.py.
R="$(cd "$(dirname "$0")/../.." && pwd)"; BS="${BS:-$HOME/idle8/tts-work/bs-birds}"; PY="${PY:-$HOME/idle8/tts-work/py/.venv/bin/python}"
OUT="$R/unity/Assets/Resources/Birds"; W="$BS/out"; mkdir -p "$OUT" "$W"; export WGPU_HOME="$HOME/.local/opt/wgpu-29"
L="0:starling:1024:512 13:falcon:1024:512 14:falcon_stoop:1024:0 1:waxwing:1024:512 2:swift:1024:512 3:swallow:1024:512 4:goldfinch:1024:512 5:lapwing:1024:512 6:dunlin:1024:512 7:jackdaw:1024:512 8:gull:1024:512 9:goose:1024:512 10:owl:1024:1024 11:rose:1024:512 12:white:1024:512 20:prop_thistledown:256:0 21:prop_midge:256:0 22:prop_rowan:512:0 23:prop_feather:512:0 24:prop_oakleaf:512:0"
one() { IFS=: read -r k n s p <<<"$1"; e=""; [ "$p" = 0 ] && e="--only-hero"
  "$BS/target/birds" --export-glb "$W/$n.glb" --at f0 --set kind=$k --set view=0 --set px=$(( s > 512 ? 1024 : 512 )) >"$W/$n.log" 2>&1 || { echo "FAILED $n"; tail -4 "$W/$n.log"; return 1; }
  "$PY" "$R/models/birds/pack.py" "$W/$n.glb" "$n" "$OUT" --size $s --perch ${p/#0/256} $e; rm -f "$W/$n.glb"; }
export -f one; export BS PY W R OUT
for x in $L; do n="${x#*:}"; n="${n%%:*}"; if [ $# = 0 ] || [[ " $* " == *" $n "* ]]; then echo "$x"; fi; done | (cd "$BS" && xargs -P 5 -n 1 -I{} bash -c 'one {}')
"$PY" "$R/tools/birdmesh.py" "$OUT" "$OUT" 2>&1 | cut -c1-150 | tail -60
