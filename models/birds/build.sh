#!/bin/bash
# Compile the bird maker inside a private bloodshot checkout. BS=<checkout> models/birds/build.sh
R="$(cd "$(dirname "$0")" && pwd)"; BS="${BS:-$HOME/idle8/tts-work/bs-birds}"; D="$BS/src/examples/flagship/birds"
mkdir -p "$D"; rm -f "$D/birds.blood"; for f in "$R"/*.blood; do cmp -s "$f" "$D/$(basename "$f")" || cp "$f" "$D/"; done
export WGPU_HOME="$HOME/.local/opt/wgpu-29"; cd "$BS" && ./scripts/bloodshot build birds
