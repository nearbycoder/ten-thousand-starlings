#!/usr/bin/env bash
# build.sh <bloodshot copy> <film> <part.inc>...   joins kit, parts and tail into one Blood film and compiles it.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; bs="$1"; film="$2"; shift 2
{ sed "s/NSNAME/$film/" "$here/kit.inc"; cat "$@" "$here/tail.inc"; } > "$bs/src/examples/flagship/$film.blood"
cd "$bs" && ./scripts/bloodshot build "$film"
