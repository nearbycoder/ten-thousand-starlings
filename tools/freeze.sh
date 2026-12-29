#!/bin/bash
# tools/freeze.sh [web|desktop|android]   a frozen copy of unity/ in $WORK/frozen-<kind> (without a kind: $WORK/frozen) for builds and captures, so that people may keep editing.
# With a kind the pictures are brought to their final size for it (tools/fit.py). Refuses when the scripts do not compile (FORCE=1 overrules).
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"; K="${1:-}"; D="$WORK/frozen${K:+-$K}"
[ "${FORCE:-0}" = 1 ] || { O="$("$R/tools/check.sh" "${CHECK:-all}" 2>&1)"; case "$O" in *"game ok"*) ;; *"core ok"*) [ "${CHECK:-}" = core ] || { echo "$O" | grep error | head; exit 1; };; *) echo "$O" | grep error | head; exit 1;; esac; }
X=(); [ -n "$K" ] && X=(--exclude '/Assets/Resources/Cards/**/*.png' --exclude '/Assets/Resources/Birds/*.png' --exclude /fit.json)
mkdir -p "$D"; rsync -a --delete "${X[@]}" --exclude /Library --exclude /Temp --exclude /Logs --exclude /UserSettings --exclude /obj --exclude '*.csproj' --exclude '*.slnx' --exclude /NuGet.config "$R/unity/" "$D/" || exit 1
[ -z "$K" ] || "$WORK/py/bin/python" "$R/tools/fit.py" "$R/unity" "$D" "$K" || exit 1
echo "frozen${K:+ for $K} $(date +%T)"
