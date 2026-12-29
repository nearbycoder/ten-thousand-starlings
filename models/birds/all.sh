#!/bin/bash
# Export birds and small things. models/birds/all.sh [name...]     Compile first with build.sh. SET="k_gloss=0.5 ..." tries numbers without compiling.
# bloodshot writes one GLB for each, pack.py splits and checks it into models/birds/out, tools/birdmesh.py makes the game's .bytes and pictures.
R="$(cd "$(dirname "$0")/../.." && pwd)"; [ -d "$HOME/idle8/tts-work" ] && export WORK="${WORK:-$HOME/idle8/tts-work}" PY="${PY:-$HOME/idle8/tts-work/py/.venv/bin/python}"; . "$R/tools/env.sh"; BS="${BS:-$WORK/bs-birds}"; HEAVY="${HEAVY-$([ -x "$WORK/heavy.sh" ] && echo "$WORK/heavy.sh")}"
O="$R/models/birds/out"; OUT="${OUT:-$R/unity/Assets/Resources/Birds}"; W="$BS/target/birds-out"; mkdir -p "$OUT" "$O" "$W"; [ "$(uname)" = Darwin ] || export WGPU_HOME="$HOME/.local/opt/wgpu-29"
L="0:starling:1024:512 13:falcon:1024:512 14:falcon_stoop:1024:0 1:waxwing:512:256 3:swallow:512:256 5:lapwing:512:256 4:goldfinch:512:256 2:swift:512:256 7:jackdaw:512:256 10:owl:512:512 6:dunlin:512:256 8:gull:512:256 9:goose:512:256 11:rose:512:256 12:white:512:256 20:prop_thistledown:256:0 21:prop_midge:256:0 22:prop_rowan:512:0 23:prop_feather:512:0 24:prop_oakleaf:512:0"
one() { IFS=: read -r k n s p <<<"$1"; e=""; [ "$p" = 0 ] && e="--only-hero"; sets=""; for q in $SET; do sets="$sets --set $q"; done
  (cd "$BS" && ./target/birds --export-glb "$W/$n.glb" --at f0 --set kind=$k --set view=0 --set px=$(( s > 256 ? 1024 : 512 )) $sets) >"$W/$n.log" 2>&1 || { echo "FAILED $n"; tail -4 "$W/$n.log"; return 1; }
  "$PY" "$R/models/birds/pack.py" "$W/$n.glb" "$n" "$O" --size $s --perch ${p/#0/256} $e && rm -f "$W/$n.glb"; }
run() { for x in $L; do n="${x#*:}"; n="${n%%:*}"; if [ $# = 0 ] || [[ " $* " == *" $n "* ]]; then one "$x"; fi; done; "$PY" "$R/tools/birdmesh.py" "$O" "$OUT" 2>&1 | cut -c1-150; }
if [ "$1" = --run ]; then shift; run "$@"; else SET="$SET" BS="$BS" $HEAVY "$0" --run "$@"; fi
