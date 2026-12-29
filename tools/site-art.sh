#!/bin/bash
# Repaints the site's own still pictures from its live painting: postcards, the hero still, the share image and the README cover.
# Real captures replace them: press/places/<act>.jpg for the cards (tools/site.sh), site/assets/hero.mp4 for the top of the page, docs/cover.jpg and press/card.jpg by hand.
#   tools/site-art.sh [--cover]      --cover also writes docs/cover.jpg and press/card.jpg, only if they do not exist yet
set -euo pipefail; R="$(cd "$(dirname "$0")/.." && pwd)"; T="$R/build/site-art"; mkdir -p "$T" "$R/site/assets/places"; rm -f "$T"/*
TT="'Ten Thousand<br>Starlings'"
node "$R/tools/webtest.mjs" "$R" "$T/a" --sub "" --path tools/site-art.html --ready 'window.ok' --timeout 150 --sizes 1800x1200 --jpg --do "\
js go({q:.03,x:.05,n:1500,px:.6,py:.34,at:330,area:50}); wait .2; shot marsh; \
js go({q:.27,x:2.32,n:2600,px:.42,py:.36,at:420,run:.3,wave:.1}); wait .2; shot town; \
js go({q:.4,x:3.75,n:3600,px:.36,py:.32,at:520,run:-.25}); wait .2; shot coast; \
js go({q:.6,x:5.75,n:7000,px:.46,py:.34,at:460,run:.2}); wait .2; shot city; \
size 1920x1080; wait .3; js go({q:0,x:0,n:0}); wait .2; shot hero; \
size 1200x630; wait .3; js go({q:.03,x:-.12,n:2300,px:.76,py:.5,at:430,area:46,run:.16,title:$TT}); wait .4; shot share; \
size 1600x900; wait .3; js go({q:.03,x:0,n:3000,px:.7,py:.47,at:430,area:44,run:.16,title:$TT}); wait .4; shot cover; js go({q:.03,x:0,n:4200,px:.55,py:.36,at:430,area:44,run:.2}); wait .3; shot card"
for p in marsh town coast city; do magick "$T/a-1800-$p.jpg" -resize 1200x800 -strip -quality 74 "$R/site/assets/places/$p.webp" & done
magick "$T/a-1800-hero.jpg" -strip -quality 74 "$R/site/assets/hero.jpg" & magick "$T/a-1800-share.jpg" -strip -quality 86 "$R/site/assets/share.jpg" & wait
if [ "${1:-}" = --cover ]; then [ -f "$R/docs/cover.jpg" ] || magick "$T/a-1800-cover.jpg" -strip -quality 86 "$R/docs/cover.jpg"; [ -f "$R/press/card.jpg" ] || magick "$T/a-1800-card.jpg" -strip -quality 88 "$R/press/card.jpg"; fi; ls -la "$R/site/assets" "$R/site/assets/places"
