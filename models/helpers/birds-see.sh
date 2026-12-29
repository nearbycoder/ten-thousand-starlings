#!/bin/bash
# see.sh out.png kind view [--set ...]
cd $HOME/idle8/tts-work/bs-birds; export WGPU_HOME="$HOME/.local/opt/wgpu-29"; o=$1; k=$2; w=$3; shift 3
${BIN:-./target/birds} --size 960x540 --scale ${SC:-1.5} --still out/$o --at f0 --set kind=$k --set view=$w "$@" 2>&1 | tail -3
