#!/bin/bash
# Compile the bird maker inside a private bloodshot checkout: models/birds/build.sh   Prints "built" when target/birds is new.
# BS=<your own copy of bloodshot>   HEAVY=<command that waits for a free place, optional>
main() {
  R="$(cd "$(dirname "$0")" && pwd)"; [ -d "$HOME/idle8/tts-work" ] && export WORK="${WORK:-$HOME/idle8/tts-work}" PY="${PY:-$HOME/idle8/tts-work/py/.venv/bin/python}"; . "$R/../../tools/env.sh"
  BS="${BS:-$WORK/bs-birds}"; D="$BS/src/examples/flagship/birds"; HEAVY="${HEAVY-$([ -x "$WORK/heavy.sh" ] && echo "$WORK/heavy.sh")}"
  mkdir -p "$D"; for f in "$R"/*.blood; do cmp -s "$f" "$D/$(basename "$f")" || cp "$f" "$D/"; done
  if [ "$(uname)" = Darwin ]; then cd "$BS" && $HEAVY ./scripts/bloodshot build birds && echo "built $(date +%T)"; exit; fi
  RAM="${RAM:-/dev/shm/tts-birds}"; mkdir -p "$RAM/tmp"; mkdir -m 700 -p "$RAM/cache"; exec 9>"$RAM/lock"; flock 9
  export WGPU_HOME="$HOME/.local/opt/wgpu-29" BLOOD_CC="$BS/target/wgpu-cc" _BS_WGPU_REAL_CC=clang LIBRARY_PATH="$BS/target/wgpu-link" CPATH="$HOME/.local/opt/wgpu-29/include" LD_LIBRARY_PATH="$HOME/.local/opt/wgpu-29/lib"
  BLOOD="$(ls "$BS"/.toolchain/blood-*/bin/blood | head -1)"; export BLOOD_STD_STORE="$(dirname "$BLOOD")/std-store" BLOOD_CACHE_DIR="$RAM/cache" TMPDIR="$RAM/tmp"
  cd "$BS" && $HEAVY "$BLOOD" build ${BLOOD_FLAGS:-} bloodshot.birds.main -o "$RAM/birds.new" && mv -f "$RAM/birds.new" "$BS/target/birds" && echo "built $(date +%T)"
}
main "$@"; exit
