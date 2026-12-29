#!/usr/bin/env bash
# bake.sh [card names or numbers...]   renders and paints the marsh cards listed in bake.tsv (all of them by default)
here="$(cd "$(dirname "$0")" && pwd)"; bs="${BS:-$HOME/idle8/tts-work/bs-lead}"
while IFS=$'\t' read -r n name b size opt; do
  if [ $# -gt 0 ]; then ok=; for q in "$@"; do [ "$q" = "$n" ] || [ "$q" = "$name" ] && ok=1; done; [ -n "$ok" ] || continue; fi
  case "$name" in mud|wetmud|turf) export CMD=ground ;; *) export CMD=card ;; esac
  SIZE=${SZ:-$size} "$here/../lib/bake.sh" "$bs" ${FILM:-marsh} "$n" "marsh/$name" "$b" $opt 2>&1 | grep -v '^$'
done < "$here/bake.tsv"
