#!/bin/bash
cp $HOME/Sites/ten-thousand-starlings/models/tree/roost.blood ~/idle8/tts-work/bs-tree/src/examples/flagship/; cd ~/idle8/tts-work/bs-tree; ./scripts/bloodshot build roost 2>&1 | head -${1:-60}
