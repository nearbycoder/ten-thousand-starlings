#!/bin/bash
# Started by tools/shot.sh, never by hand: works off the capture queue in one project copy (u1 or u2) with one editor that stays open between captures.
# Ends by itself after IDLE seconds without work.     touch $WORK/shot.pause   stops new work (for builds)
. "$(dirname "$0")/os.sh"
set -uo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"; W="$WORK"; Q="$W/shotq"; U="$1"; P="$W/$U"; B="$W/$U.box"; L="$R/build/logs/shot-$U.log"; IDLE="${IDLE:-600}"; MAXJ=6; N=(); BROKEN=""
exec 9>>"$W/$U.lock"; flock -n 9 || exit 0; mkdir -p "$Q" "$B"; rm -f "$B"/*; echo "$(date +%T) $U starts"

group(){ # files of one owner below the current folder
  case "$1" in core) find Core -name '*.cs';; flockview) find Game/Birds -name 'FlockView*.cs' -o -name 'Bird*.cs' -path 'Game/Birds/*';; tree) find Game/Birds -name 'Tree*.cs';; things) find Game/Birds -name '*.cs' ! -name 'FlockView*' ! -name 'Bird*' ! -name 'Tree*';; *) find "$1" -name '*.cs';; esac 2>/dev/null; }
restore(){ ( cd "$1" && group "$3" | xargs -r rm -f ); ( cd "$2" && group "$3" ) | rsync -a --files-from=- "$2/" "$1/"; }
sync_copy(){ # $1 = project copy
  local P="$1" X=(--exclude='*.meta' --exclude='*.csproj' --exclude='*.slnx')
  mkdir -p "$P/Assets"
  rsync -a --delete --inplace "${X[@]}" --exclude='*.cs' "$R/unity/Assets/" "$P/Assets/" 2>/dev/null
  rsync -a --include='*/' --include='*.meta' --exclude='*' --prune-empty-dirs "$R/unity/Assets/" "$P/Assets/" 2>/dev/null
  rsync -a --exclude packages-lock.json "$R/unity/Packages/" "$P/Packages/"; rsync -a "$R/unity/ProjectSettings/" "$P/ProjectSettings/"
  # Scripts: only a set that compiles goes in.
  local C="$P.cand" G="$W/scripts-good" S=(--include='*/' --include='*.cs' --exclude='*' --prune-empty-dirs --delete --delete-excluded)
  mkdir -p "$C/unity" "$C/tools" "$G"; rsync -a "${S[@]}" "$R/unity/Assets/" "$C/unity/Assets/"; cp "$R/tools/check.sh" "$R/tools/env.sh" "$C/tools/"; export SA="$P/Library/ScriptAssemblies"
  # Whoever is in the middle of an edit gets their last good files, everybody else their newest. One owner at a time, by the paths in the errors.
  BROKEN=""; local E g i; for i in 1 2 3 4 5 6; do
    E="$("$C/tools/check.sh" 2>&1)"; if grep -q '^game ok' <<<"$E"; then ( flock 8; rsync -a "${S[@]}" "$C/unity/Assets/" "$G/" ) 8>"$W/locks-good"; break; fi
    BROKEN+="$(grep 'error' <<<"$E" | head -4)"$'\n'; if [ "$i" = 5 ]; then rsync -a "${S[@]}" "$G/" "$C/unity/Assets/"; continue; fi
    for g in $(grep -o 'unity/Assets/[A-Za-z0-9_/.]*\.cs([0-9,]*): error' <<<"$E" | sed 's/(.*//;s#unity/Assets/##' | sort -u | while read -r f; do case "$f" in Core/*) echo core;; Game/Birds/FlockView*|Game/Birds/Bird*) echo flockview;; Game/Birds/TreeView*|Game/Birds/Tree*) echo tree;; Game/Birds/*) echo things;; Game/*/*) echo "$f" | cut -d/ -f1,2;; *) echo "$f" | cut -d/ -f1;; esac; done | sort -u); do restore "$C/unity/Assets" "$G" "$g"; done
  done
  # Take scripts out that are gone, put the good ones in (metas stay).
  rsync -a --delete --include='*/' --include='*.cs' --exclude='*' "$G/" "$P/Assets/" 2>/dev/null
}

# Editors are niced to 9 on this machine while everything else in the thread runs at -4: a scope of its own, inside the thread's slice, gives them a fair share.
share(){ command -v busctl >/dev/null || return 0; local sl p t l=(); sl=$(sed -n 's#.*/\(app-t3code-agents-[^/]*\.slice\)/.*#\1#p' /proc/self/cgroup); [ -n "$sl" ] || return 0
  for t in $(seq 20); do p=$(pgrep -f -- "-projectPath $P( |\$)" | tail -1); [ -n "$p" ] && [ "$(cat /proc/$p/comm 2>/dev/null)" != bash ] && break; sleep 0.5; done; [ -n "$p" ] || return 0
  busctl --user call org.freedesktop.systemd1 /org/freedesktop/systemd1 org.freedesktop.systemd1.Manager StartTransientUnit 'ssa(sv)a(sa(sv))' "tts-$U-$$-$(date +%s).scope" fail 3 PIDs au 1 "$p" Slice s "$sl" CPUWeight t 70 0 >/dev/null 2>&1; }
PID=""; alive(){ [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; }
stop(){ if alive; then touch "$B/quit"; for i in $(seq 60); do alive || break; sleep 0.5; done; alive && { pkill -TERM -f -- "-projectPath $P( |\$)"; sleep 3; pkill -KILL -f -- "-projectPath $P( |\$)"; }; fi; PID=""; rm -f "$B/quit"; echo "$(date +%T) $U ends"; }
trap stop EXIT
last=$(date +%s)
while :; do
  F="$(ls "$Q"/*.job 2>/dev/null | head -1)"
  if [ -z "$F" ] || [ -f "$W/shot.pause" ]; then [ $(($(date +%s) - last)) -gt "$IDLE" ] && exit 0; [ -f "$W/shot.pause" ] && exit 0; sleep 0.5; continue; fi
  sleep 0.6; T=(); for F in $(ls "$Q"/*.job 2>/dev/null | head -n "$MAXJ"); do mv "$F" "$F.taken" 2>/dev/null && { cp "$F.taken" "$F.run"; T+=("$F"); }; done; [ ${#T[@]} -gt 0 ] || continue
  t0=$(date +%s); sync_copy "$P"; echo "$(date +%T) $U: ${#T[@]} jobs, synced in $(($(date +%s) - t0)) s"; note=""
  [ -n "$BROKEN" ] && note="$(printf 'NOTE: some C# does not compile right now, so the last good files of these parts were used:\n%s' "$(tr -s '\n' <<<"$BROKEN" | awk 'NF && !s[$0]++' | sed "s#$U.cand/##" | head -8)")"
  rm -f "$B/finished"; (IFS=:; echo "${T[*]/%/.run}") > "$B/go.tmp"; mv "$B/go.tmp" "$B/go"
  if ! alive; then rm -f "$P/Temp/UnityLockfile"; TTS_DRAFT=1 TTS_SHOT_BOX="$B" PROJ="$P" LOG="$L" NOQUIT=1 "$R/tools/unity.sh" Starlings.EditorTools.Shot.Run >"$B/unity.txt" 2>&1 9>&- & PID=$!; share; fi
  t0=$(date +%s); LIMIT=$((900 + 60 * ${#T[@]}))
  while [ ! -f "$B/finished" ] && alive && [ $(($(date +%s) - t0)) -lt $LIMIT ]; do
    # hand each picture over as soon as it is made
    for F in "${T[@]}"; do [ -f "$F.run.done" ] && [ ! -f "$F.done" ] && { { [ -n "$note" ] && echo "$note"; cat "$F.run.out"; } > "$F.out"; touch "$F.done"; }; done; sleep 0.4
  done
  bad=""; [ -f "$B/finished" ] || { bad=1; echo "$(date +%T) $U: no answer after $(($(date +%s) - t0)) s"; }
  for F in "${T[@]}"; do
    if [ ! -f "$F.done" ]; then { [ -n "$note" ] && echo "$note"; if [ -f "$F.run.out" ]; then cat "$F.run.out"; else echo "Unity stopped or hung before this capture was made ($L):"; grep -aE "error CS|^SHOT|Exception|Shader error|Crash|Aborting" "$L" | awk '!s[$0]++' | tail -25; fi; } > "$F.out"; touch "$F.done"; fi
    rm -f "$F.run" "$F.run.out" "$F.run.done" "$F.taken"
  done
  [ -n "$bad" ] && stop; echo "$(date +%T) $U: answered in $(($(date +%s) - t0)) s"; last=$(date +%s)
done
