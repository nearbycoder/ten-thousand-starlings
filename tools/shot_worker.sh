#!/bin/bash
# Started by tools/shot.sh, never by hand: works off the capture queue in one project copy (u1 or u2) with one editor that stays open between captures.
# Ends by itself after IDLE seconds without work.     touch $WORK/shot.pause   stops new work (for builds)
. "$(dirname "$0")/os.sh"
set -uo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"; W="$WORK"; Q="$W/shotq"; U="$1"; P="$W/$U"; B="$W/$U.box"; L="$R/build/logs/shot-$U.log"; IDLE="${IDLE:-600}"; MAXJ=6; N=(); BROKEN=""
exec 9>>"$W/$U.lock"; flock -n 9 || exit 0; mkdir -p "$Q" "$B"; rm -f "$B"/*; echo "$(date +%T) $U starts"

sync_copy(){ # $1 = project copy. Art and shaders always, scripts only when the whole set compiles (otherwise the last good ones stay).
  local P="$1" E; BROKEN=""; mkdir -p "$P/Assets"
  E="$(SA="$P/Library/ScriptAssemblies" "$R/tools/check.sh" 2>&1)"; local CS=(); grep -q '^game ok' <<<"$E" || { BROKEN="$(grep 'error' <<<"$E" | head -6)"; CS=(--exclude='*.cs'); }
  rsync -a --delete --exclude='*.meta' "${CS[@]}" "$R/unity/Assets/" "$P/Assets/" 2>&1 | grep -v 'cannot delete'
  (cd "$R/unity" && find Assets -name '*.meta' -newer "$P/.metas" 2>/dev/null || find Assets -name '*.meta') | while IFS= read -r m; do [ -d "$P/$(dirname "$m")" ] && cp -p "$R/unity/$m" "$P/$m"; done; touch "$P/.metas"
  rsync -a --exclude packages-lock.json "$R/unity/Packages/" "$P/Packages/"; rsync -a "$R/unity/ProjectSettings/" "$P/ProjectSettings/"
}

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
  if ! alive; then rm -f "$P/Temp/UnityLockfile"; TTS_DRAFT=1 TTS_SHOT_BOX="$B" PROJ="$P" LOG="$L" NOQUIT=1 "$R/tools/unity.sh" Starlings.EditorTools.Shot.Run >"$B/unity.txt" 2>&1 9>&- & PID=$!; fi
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
