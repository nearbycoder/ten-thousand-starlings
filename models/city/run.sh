#!/usr/bin/env bash
# run.sh <jobs> <scale> <spp> name ... : bake several city cards side by side
J=$1; S=$2; P=$3; shift 3; cd "$(dirname "$0")"
printf '%s\n' "$@" | xargs -P "$J" -I{} sh -c '"${PY:-$HOME/idle8/tts-work/py/.venv/bin/python}" bake.py {} --scale '"$S"' --spp '"$P"' > "${BS:-$HOME/idle8/tts-work/bs-city}/target/tts_hq_{}.log" 2>&1 || echo "FAIL {}"'
echo done
