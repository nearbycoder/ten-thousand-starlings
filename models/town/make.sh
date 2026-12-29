#!/bin/sh
# Join the parts into one film and compile it: make.sh <bloodshot checkout> [film name, else town]
cd "$(dirname "$0")" || exit 1
[ -d "$1/src" ] || { echo "make.sh <bloodshot checkout>"; exit 1; }
name="${2:-town}"; out="$1/src/examples/flagship/$name.blood"
for p in 00_kit 10_paint 20_rooms 30_parts 40_cards_a 50_cards_b 60_cards_c 70_cards_d index 90_tail; do cat "$p.inc"; done | sed "s/^namespace bloodshot.town$/namespace bloodshot.$name/" > "$out"
cd "$1" && exec ./scripts/bloodshot build "$name"
