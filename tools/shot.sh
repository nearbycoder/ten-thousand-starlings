#!/bin/bash
# Pictures of the real game, without opening the project.
#
#   tools/shot.sh <name> "<capture line>" ["<capture line>" ...]      writes shots/<name>.png, or <name>-1.png, <name>-2.png ... and prints errors and timings
#
#   tools/shot.sh marsh1 "act=marsh flock=1 dusk=0.1 t=6 lead=circle" "act=city flock=8000 dusk=0.9 hud=1"
#
#   act=marsh|town|coast|city|crossing     flock=1..10000        dusk=0..1 (0 golden hour, 1 night)
#   phase=title|evening|settling|roost|migration|ending|credits (default evening)
#   t=4          seconds of play before the picture       size=1920x1080 (portrait: 390x844, ultrawide: 2560x1080)
#   x=60 y=8     put the flock here                       cam=60,8,20  hold the camera: focus x, focus y, view height
#   lead=still|circle|sweep|figure8|flick|gather|none|X,Y the hand that leads       gather=1 hold it tight
#   frames=12 every=0.1   a contact sheet for motion (640x360 cells unless size= is given)
#   crop=0.4,0.3,0.2,0.2  keep only this part (left, bottom, width, height, 0..1)
#   hud=1        with the HUD       quality=low|medium|high|ultra       text=1.3 text size    calm=1 reduced motion
#   lab=6:0,4:0  switch techniques off (0 Noise 1 NormalMap 2 Roughness 3 AO 4 SoftShadows 5 Subsurface 6 PlanarReflection 7 Caustics 8 FresnelRim 9 VolumetricFog 10 Bloom 11 ACES), lab=none
#   time=1       also measure drawing time                speed=4 faster clock       seed=7
#
# How it works: your request joins a queue; whoever gets one of the two project copies takes everything that is waiting, so ask for all you want in ONE call.
# If the C# in unity/Assets does not compile, the last good scripts are used with your newest art and shaders, and you are told. Unity log: build/logs/shot-u1.log or -u2.log
# Debug.Log lines that start with DBG are shown in the output.
set -uo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; W="$HOME/idle8/tts-work"; Q="$W/shotq"; MAXJ=10; mkdir -p "$Q" "$R/shots" "$R/build/logs"
case "${1:---help}" in -h|--help) sed -n '2,/^set /p' "$0" | sed '$d;s/^# \{0,1\}//'; exit 0;; esac
N="${1//[^A-Za-z0-9._-]/_}"; shift; [ $# -gt 0 ] || set -- "act=marsh"
J="$Q/$(date +%s%N)-$N.job"; { echo "$R/shots/$N"; for a in "$@"; do echo "$a"; done; } > "$J.tmp"; rm -f "$R/shots/$N.png" "$R/shots/$N"-[0-9].png "$R/shots/$N"-[0-9][0-9].png; mv "$J.tmp" "$J"
cleanup(){ rm -f "$J" "$J.out" "$J.done" "$J.taken"; }

group(){ # files of one owner below the current folder
  case "$1" in core) find Core -name '*.cs';; flockview) find Game/Birds -name 'FlockView*.cs' -o -name 'Bird*.cs' -path 'Game/Birds/*';; tree) find Game/Birds -name 'Tree*.cs';; things) find Game/Birds -name '*.cs' ! -name 'FlockView*' ! -name 'Bird*' ! -name 'Tree*';; *) find "$1" -name '*.cs';; esac 2>/dev/null; }
restore(){ ( cd "$1" && group "$3" | xargs -r rm -f ); ( cd "$2" && group "$3" ) | rsync -a --files-from=- "$2/" "$1/"; }
sync_copy(){ # $1 = project copy
  local P="$1" X=(--exclude='*.meta' --exclude='*.csproj' --exclude='*.slnx')
  mkdir -p "$P/Assets"
  rsync -a --delete --inplace "${X[@]}" --exclude='*.cs' "$R/unity/Assets/" "$P/Assets/" 2>/dev/null
  rsync -a --include='*/' --include='*.meta' --exclude='*' --prune-empty-dirs "$R/unity/Assets/" "$P/Assets/" 2>/dev/null
  rsync -a "$R/unity/Packages/" "$P/Packages/"; rsync -a "$R/unity/ProjectSettings/" "$P/ProjectSettings/"
  # Scripts: only a set that compiles goes in.
  local C="$P.cand" G="$W/scripts-good" S=(--include='*/' --include='*.cs' --exclude='*' --prune-empty-dirs --delete --delete-excluded)
  mkdir -p "$C/unity" "$C/tools" "$G"; rsync -a "${S[@]}" "$R/unity/Assets/" "$C/unity/Assets/"; ln -sfn "$R/unity/Library" "$C/unity/Library"; cp "$R/tools/check.sh" "$C/tools/check.sh"
  # Whoever is in the middle of an edit gets their last good files, everybody else their newest. One owner at a time, by the paths in the errors.
  BROKEN=""; local E g i; for i in 1 2 3 4 5 6; do
    E="$("$C/tools/check.sh" 2>&1)"; if grep -q '^game ok' <<<"$E"; then ( flock 8; rsync -a "${S[@]}" "$C/unity/Assets/" "$G/" ) 8>"$W/locks-good"; break; fi
    BROKEN+="$(grep 'error' <<<"$E" | head -4)"$'\n'; if [ "$i" = 5 ]; then rsync -a "${S[@]}" "$G/" "$C/unity/Assets/"; continue; fi
    for g in $(grep -o 'unity/Assets/[A-Za-z0-9_/.]*\.cs([0-9,]*): error' <<<"$E" | sed 's/(.*//;s#unity/Assets/##' | sort -u | while read -r f; do case "$f" in Core/*) echo core;; Game/Birds/FlockView*|Game/Birds/Bird*) echo flockview;; Game/Birds/TreeView*|Game/Birds/Tree*) echo tree;; Game/Birds/*) echo things;; Game/*/*) echo "$f" | cut -d/ -f1,2;; *) echo "$f" | cut -d/ -f1;; esac; done | sort -u); do restore "$C/unity/Assets" "$G" "$g"; done
  done
  # Take scripts out that are gone, put the good ones in (metas stay).
  rsync -a --delete --include='*/' --include='*.cs' --exclude='*' "$G/" "$P/Assets/"
}

run_copy(){ # $1 = u1|u2
  local P="$W/$1" L="$R/build/logs/shot-$1.log" T=() F l; sync_copy "$P"
  for F in $(ls "$Q"/*.job 2>/dev/null | head -n "$MAXJ"); do mv "$F" "$F.taken" 2>/dev/null && T+=("$F"); done
  [ ${#T[@]} -gt 0 ] || return 0
  for F in "${T[@]}"; do cp "$F.taken" "$F.run"; done
  local list; list="$(IFS=:; echo "${T[*]/%/.run}")"; [ -n "$BROKEN" ] && l=$(printf %b "NOTE: some C# does not compile right now, so the last good files of these parts were used:\n$(awk 'NF && !s[$0]++' <<<"$BROKEN" | head -8)") || l=""
  rm -f "$P/Temp/UnityLockfile"
  local S; S="$(TTS_DRAFT=1 TTS_SHOT_JOBS="$list" PROJ="$P" LOG="$L" NOQUIT=1 MAX=25 timeout -k 5 "${SHOT_LIMIT:-240}" "$R/tools/unity.sh" Starlings.EditorTools.Shot.Run 2>&1)"
  for F in "${T[@]}"; do
    { [ -n "$l" ] && echo "$l"; if [ -f "$F.run.out" ]; then cat "$F.run.out"; else echo "Unity stopped before this capture was made:"; echo "$S" | tail -25; fi; } > "$F.out"
    rm -f "$F.run" "$F.run.out" "$F.run.done" "$F.taken"; touch "$F.done"
  done
}

T0=$(date +%s); TAKEN=0
while :; do
  [ -f "$J.done" ] && { cat "$J.out"; echo "shot: $(($(date +%s) - T0)) s"; cleanup; exit 0; }
  if [ -f "$J" ] && [ ! -f "$W/shot.pause" ]; then for u in u1 u2; do
    exec 9>>"$W/$u.lock"
    if flock -n 9; then [ -f "$J" ] && run_copy "$u" 9>&-; exec 9>&-; break; fi
    exec 9>&-
  done; fi
  [ -f "$J.done" ] && continue
  # Taken by a runner that died (killed, timed out): put it back once.
  if [ -f "$J.taken" ] && [ $(($(date +%s) - $(stat -c %Z "$J.taken" 2>/dev/null || date +%s))) -gt 300 ] && [ $TAKEN = 0 ]; then TAKEN=1; mv "$J.taken" "$J" 2>/dev/null; fi
  [ $(($(date +%s) - T0)) -gt "${SHOT_WAIT:-900}" ] && { echo "shot: gave up after $(($(date +%s) - T0)) s"; cleanup; exit 75; }
  sleep 0.7
done
