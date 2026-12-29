#!/bin/bash
# go.sh kind name  -> export + pack
cd $HOME/idle8/tts-work/bs-birds; export WGPU_HOME="$HOME/.local/opt/wgpu-29"; mkdir -p out
R=$HOME/Sites/ten-thousand-starlings; k=$1; n=$2; shift 2
${BIN:-./target/birds} --export-glb out/$n.glb --at f0 --set kind=$k --set view=0 >out/$n.log 2>&1 || { tail -5 out/$n.log; exit 1; }
~/idle8/tts-work/py/.venv/bin/python $R/models/birds/pack.py out/$n.glb $n $R/unity/Assets/Resources/Birds "$@"
