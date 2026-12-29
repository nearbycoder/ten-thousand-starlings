#!/bin/bash
# key/build.sh <bloodshot copy> <cache folder> : joins the game's own starling with the key picture and compiles it to <copy>/target/key
main() {
  here="$(cd "$(dirname "$0")" && pwd)"; BS="$1"; C="$2"; D="$BS/src/examples/flagship/birds"; rm -rf "$D"; mkdir -p "$D"; mkdir -m 700 -p "$C/cache"; mkdir -p "$C/tmp"
  for f in bird kinds mesh paint perch; do cp "$here/../../birds/$f.blood" "$D/"; done; cp "$here/main.blood" "$D/"
  # she is seen from very close: finer wing, legs, bill and eye than the game needs
  sed -i 's/let nt = 7u64; let ns = 3u64;/let nt = 56u64; let ns = 18u64;/; s/p.bill_flat, 3, 6)/p.bill_flat, 14, 24)/; s/p.eye_r, 2, 8)/p.eye_r, 14, 32)/; s/0.0030 \* sc, 4, 1u32/0.0030 * sc, 12, 1u32/; s/0.0013 \* sc, 3, 1u32/0.0013 * sc, 10, 1u32/g; s/for i in 0..4 { for side in 0..2 { let sg = if side == 0 { 1.0 } else { -1.0 }; let t = 0.20 + 0.055/for i in 0..4 { for side in 0..2 { let sg = if side == 0 { 1.0 } else { -1.0 }; let t = 0.20 + 0.055/' "$D/perch.blood"
  export WGPU_HOME="$HOME/.local/opt/wgpu-29" BLOOD_CC="$BS/target/wgpu-cc" _BS_WGPU_REAL_CC=clang LIBRARY_PATH="$BS/target/wgpu-link" CPATH="$HOME/.local/opt/wgpu-29/include" LD_LIBRARY_PATH="$HOME/.local/opt/wgpu-29/lib"
  BLOOD="$(ls "$BS"/.toolchain/blood-*/bin/blood | head -1)"; export BLOOD_STD_STORE="$(dirname "$BLOOD")/std-store" BLOOD_CACHE_DIR="$C/cache" TMPDIR="$C/tmp"
  cd "$BS" && "$BLOOD" build bloodshot.birds.main -o "$C/key.new" && mv -f "$C/key.new" "$BS/target/key" && echo "built $(date +%T)"
}
main "$@"; exit
