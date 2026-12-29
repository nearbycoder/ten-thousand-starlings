#!/bin/bash
# Plays the built Linux game on a private, invisible screen, driven by an autopilot script (docs/tests.md):
#   tools/play.sh "until ready; click 0.5 0.6; wait 3; shot start; state; quit" out/run1 [--size 1920x1080] [--game build/out/linux/Game.x86_64] [--limit 1800] [--fresh] [--loud] [-- more game arguments]
#   tools/play.sh @steps.txt out/run1
# A film at 60 fps with sound:   "until ready; rec start trailer 60; ...; rec stop; quit"   makes out/run1/trailer.mp4
# out/run1 gets the pictures, report.json and player.log. --fresh starts with no saves (a private home for this run only); without it the game's normal save folder is used.
# The game is silent on the speakers unless --loud; films have their sound either way. Exit 0 good, 1 errors or a failed step, 124 hung.
set -uo pipefail; T="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$T/.." && pwd)"; [ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
S="$1"; O="$(realpath -m "$2")"; shift 2; SIZE=1920x1080; G=""; L=1800; FRESH=0; LOUD=0; X=()
while [ $# -gt 0 ]; do case "$1" in --size) SIZE="$2"; shift 2;; --game) G="$2"; shift 2;; --limit) L="$2"; shift 2;; --fresh) FRESH=1; shift;; --loud) LOUD=1; shift;; --) shift; X=("$@"); break;; *) echo "unknown option $1"; exit 2;; esac; done
[ -n "$G" ] || G="$(ls -t "$R"/build/out/{linux,dev}/*.x86_64 2>/dev/null | head -1)"; [ -x "$G" ] || { echo "no Linux build: tools/build.sh Linux or --game <file>"; exit 2; }; G="$(realpath "$G")"
[ "${S:0:1}" = @ ] && S="@$(realpath "${S:1}")"; mkdir -p "$O"; rm -f "$O/report.json"; W=${SIZE%x*}; H=${SIZE#*x}; E=()
if [ $FRESH = 1 ]; then mkdir -p "$O/home/config"; E+=(XDG_CONFIG_HOME="$O/home/config"); rm -rf "$O/home/config/unity3d"; fi
# Silent: the game gets a sound card that throws everything away, so the mixer still runs at the right speed and nothing reaches the speakers.
if [ $LOUD = 0 ]; then printf 'pcm.!default { type null }\nctl.!default { type null }\n' > "$O/.silent.conf"; E+=(PULSE_SERVER=unix:/nonexistent PIPEWIRE_REMOTE=nonexistent ALSA_CONFIG_PATH="$O/.silent.conf"); fi
B=(timeout -k 10 $((L + 60)) env "${E[@]}" "$G" -screen-fullscreen 0 -screen-width "$W" -screen-height "$H" -force-vulkan -logFile "$O/player.log" -test "$S" -testout "$O" -testlimit "$L" "${X[@]}")
W=$W H=$H "$T/nested.sh" "${B[@]}"; C=$?; rm -f "$O/.silent.conf"
grep -aE "^TEST (start|FAIL|shot|state|video|log|done)" "$O/player.log" | cut -c1-600; grep -aqi "llvmpipe" "$O/player.log" && echo "WARNING software renderer: frame times mean nothing"
[ -f "$O/report.json" ] && python3 -I - "$O/report.json" <<'P' || echo "no report: the game did not finish, see $O/player.log"
import json,sys; r=json.load(open(sys.argv[1])); f=r['frames']; m=r['memory']; print(f"{'GOOD' if r['ok'] else 'BAD'}: {r['errors']} errors, {r['exceptions']} exceptions, {r['warnings']} warnings, {len(r['failed'])} failed steps in {r['seconds']:.0f} s; {r['api']} on {r['gpu']} at {r['size']}"); print(f"frames {f['count']}: {f['fps']:.0f} fps, p50 {f['p50']} p95 {f['p95']} p99 {f['p99']} worst {f['worst']} ms")
if m:
    a=m[min(len(m)-1,max(1,len(m)//5))]; z=m[-1]; print(f"memory: used {z['usedMB']} MB, gc {z['gcMB']} MB, process {z['rssMB']} MB; change since {a['t']:.0f} s: used {z['usedMB']-a['usedMB']:+.1f}, gc {z['gcMB']-a['gcMB']:+.1f}, process {z['rssMB']-a['rssMB']:+.1f} MB")
for x in r['failed']+r['messages'][:10]: print('  '+x[:400])
P
echo "exit $C, $O"; exit $C
