#!/usr/bin/env bash
# post.sh <jobs> name ... : paint again from the renders already on disk
J=$1; shift; cd "$(dirname "$0")"; printf '%s\n' "$@" | xargs -P "$J" -I{} sh -c '"${PY:-$HOME/idle8/tts-work/py/.venv/bin/python}" bake.py {} --post > "${BS:-$HOME/idle8/tts-work/bs-city}/target/tts_{}.log" 2>&1 || echo "FAIL {}"'
