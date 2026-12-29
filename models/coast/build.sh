#!/usr/bin/env bash
# build.sh <film> <part.inc>...  Joins the kit, the parts and the tail into one Blood film and compiles it.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; bs="${BS:-$HOME/idle8/tts-work/bs-coast}"
film="$1"; shift
{ sed "s/NSNAME/$film/" "$here/kit.inc"; for p in "$@"; do cat "$here/$p"; done; cat "$here/tail.inc"; } > "$bs/src/examples/flagship/$film.blood"
cd "$bs" && if [ -n "$CHECK" ]; then .toolchain/blood-*/bin/blood check "src/examples/flagship/$film.blood"; else ./scripts/bloodshot build "$film"; fi
