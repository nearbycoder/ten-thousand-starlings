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
#   video=8 fps=30       also a film (<name>.mp4) of that many seconds after t
#   crop=0.4,0.3,0.2,0.2  keep only this part (left, bottom, width, height, 0..1)
#   hud=1        with the HUD       quality=low|medium|high|ultra       text=1.3 text size    calm=1 reduced motion
#   lab=6:0,4:0  switch techniques off (0 Noise 1 NormalMap 2 Roughness 3 AO 4 SoftShadows 5 Subsurface 6 PlanarReflection 7 Caustics 8 FresnelRim 9 VolumetricFog 10 Bloom 11 ACES), lab=none
#   falcon=1     bring the falcon now        spawn=Midges,Straggler,Thermal  put things beside the flock (amount=5)
#   time=1       also measure drawing time                speed=4 faster clock       seed=7
#
# How it works: your request joins a queue. One or two editors work it off and close by themselves when nothing has been asked for three minutes,
# so the first picture is slow and the next ones are quick. Ask for all you want in ONE call.
# If the C# in unity/Assets does not compile, the last good scripts are used with your newest art and shaders, and you are told. Unity log: build/logs/shot-u1.log or -u2.log
# Debug.Log lines that start with DBG are shown in the output.
. "$(dirname "$0")/os.sh"
set -uo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"; W="$WORK"; Q="$W/shotq"; MAXJ=10; mkdir -p "$Q" "$R/shots" "$R/build/logs"
case "${1:---help}" in -h|--help) sed -n '2,/^\. /p' "$0" | sed '$d;s/^# \{0,1\}//'; exit 0;; esac
N="${1//[^A-Za-z0-9._-]/_}"; shift; [ $# -gt 0 ] || set -- "act=marsh"
J="$Q/$(date +%s%N)-$N.job"; { echo "$R/shots/$N"; for a in "$@"; do echo "$a"; done; } > "$J.tmp"; rm -f "$R/shots/$N.png" "$R/shots/$N"-[0-9].png "$R/shots/$N"-[0-9][0-9].png; mv "$J.tmp" "$J"
cleanup(){ rm -f "$J" "$J.out" "$J.done" "$J.taken"; }
trap 'cleanup; exit 130' INT TERM

worker(){ # start one for this copy if nobody holds it
  ( exec 9>>"$W/$1.lock"; flock -n 9 || exit 1 ) 2>/dev/null && { nohup "$R/tools/shot_worker.sh" "$1" >>"$R/build/logs/shot-worker-$1.log" 2>&1 </dev/null & disown; sleep 0.3; }; }
T0=$(date +%s)
while :; do
  [ -f "$J.done" ] && { cat "$J.out"; echo "shot: $(($(date +%s) - T0)) s"; cleanup; exit 0; }
  if [ -f "$J" ] && [ ! -f "$W/shot.pause" ]; then worker u1; [ "${SHOT_TWO:-0}" = 1 ] && worker u2; fi
  if [ -f "$J.taken" ] && ! pgrep -f shot_worker.sh >/dev/null; then mv "$J.taken" "$J" 2>/dev/null; fi        # its worker died
  [ $(($(date +%s) - T0)) -gt "${SHOT_WAIT:-900}" ] && { echo "shot: gave up after $(($(date +%s) - T0)) s (see build/logs/shot-worker-*.log)"; cleanup; exit 75; }
  sleep 1
done
