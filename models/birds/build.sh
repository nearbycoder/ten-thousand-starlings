#!/bin/bash
# Compile the bird maker inside a private bloodshot checkout.
# BS=<checkout> RAM=<folder on a fast disk for cache, temporary files and the program> models/birds/build.sh
main() {
  R="$(cd "$(dirname "$0")" && pwd)"; BS="${BS:-$HOME/idle8/tts-work/bs-birds}"; RAM="${RAM:-$BS/target/birds-work}"; D="$BS/src/examples/flagship/birds"
  mkdir -p "$RAM/out" "$RAM/tmp"; mkdir -m 700 -p "$RAM/cache"; exec 9>"$RAM/lock"; flock 9
  mkdir -p "$D"; for f in "$R"/*.blood; do cmp -s "$f" "$D/$(basename "$f")" || cp "$f" "$D/"; done
  export WGPU_HOME="$HOME/.local/opt/wgpu-29" BLOOD_CC="$BS/target/wgpu-cc" _BS_WGPU_REAL_CC=clang LIBRARY_PATH="$BS/target/wgpu-link" CPATH="$HOME/.local/opt/wgpu-29/include" LD_LIBRARY_PATH="$HOME/.local/opt/wgpu-29/lib"
  BLOOD="$(ls "$BS"/.toolchain/blood-*/bin/blood | head -1)"; export BLOOD_STD_STORE="$(dirname "$BLOOD")/std-store" BLOOD_CACHE_DIR="$RAM/cache" TMPDIR="$RAM/tmp"
  cd "$BS" && "$BLOOD" build bloodshot.birds.main -o "$RAM/birds.new" && mv -f "$RAM/birds.new" "$RAM/birds" && echo "built $(date +%T)"
}
main "$@"; exit
