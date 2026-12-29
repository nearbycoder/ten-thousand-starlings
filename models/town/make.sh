#!/bin/sh
# Join the parts into the two films: make.sh <bloodshot checkout> a|b     (a: streets and landmarks, b: canal, small things, ground)
cd "$(dirname "$0")" || exit 1
case "$2" in
  a) parts="00_kit 10_paint 20_rooms 30_parts 40_cards_a 50_cards_b 60_cards_c index_a 90_tail";;
  b) parts="00_kit 10_paint 20_rooms 30_parts 70_cards_d index_b 90_tail";;
  *) echo "make.sh <checkout> a|b"; exit 1;;
esac
out="$1/src/examples/flagship/town_$2.blood"; : > "$out"
for p in $parts; do cat "$p.inc" >> "$out"; done
sed -i "s/^namespace bloodshot.town$/namespace bloodshot.town_$2/" "$out"
cd "$1" && exec ./scripts/bloodshot build "town_$2"
