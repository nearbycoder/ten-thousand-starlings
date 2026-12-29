#!/bin/bash
# tools/freeze.sh   a frozen copy of unity/ in $WORK/frozen for builds and captures, so that people may keep editing. Refuses when the scripts do not compile (FORCE=1 overrules).
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"
[ "${FORCE:-0}" = 1 ] || { O="$("$R/tools/check.sh" "${CHECK:-all}" 2>&1)"; case "$O" in *"game ok"*) ;; *"core ok"*) [ "${CHECK:-}" = core ] || { echo "$O" | grep error | head; exit 1; };; *) echo "$O" | grep error | head; exit 1;; esac; }
mkdir -p "$WORK/frozen"; rsync -a --delete --exclude /Library --exclude /Temp --exclude /Logs --exclude /UserSettings --exclude /obj --exclude '*.csproj' --exclude '*.slnx' --exclude /NuGet.config "$R/unity/" "$WORK/frozen/" && echo "frozen $(date +%T)"
