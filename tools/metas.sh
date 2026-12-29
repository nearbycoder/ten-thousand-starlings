#!/bin/bash
# tools/metas.sh [project copy]   brings the .meta files (and settings) that Unity made in a copy back into unity/, for files that exist there.
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/tools/env.sh"; P="${1:-$WORK/u1}"; n=0
while IFS= read -r m; do f="${m%.meta}"; [ -e "$R/unity/$f" ] && [ ! -e "$R/unity/$m" ] && { mkdir -p "$(dirname "$R/unity/$m")"; cp "$P/$m" "$R/unity/$m"; n=$((n+1)); }; done < <(cd "$P" && find Assets -name '*.meta')
# metas whose file is gone
while IFS= read -r m; do [ -e "${m%.meta}" ] || { rm "$m"; echo "removed $m"; }; done < <(find "$R/unity/Assets" -name '*.meta')
echo "$n metas added"
