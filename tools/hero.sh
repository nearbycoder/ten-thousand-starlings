#!/bin/bash
# tools/hero.sh   cuts the two silent films behind the title of the site, wide and tall, from shots/tr-8.mp4 (the ending: tools/trailer.sh says how to film it). They end where they began.
set -euo pipefail; cd "$(dirname "$0")/.."; A=site/assets
L="split[a][b];[b]trim=0:0.8,setpts=PTS-STARTPTS[h];[a]trim=0.8:9,setpts=PTS-STARTPTS[m];[m][h]xfade=duration=0.8:offset=7.4,format=yuv420p"
one() { ffmpeg -nostdin -y -loglevel error -i shots/tr-8.mp4 -vf "trim=0:9,setpts=PTS-STARTPTS,$1,fps=30,settb=AVTB,$L" -an -c:v libx264 -preset slow -crf 28 -maxrate "$2" -bufsize 8M -movflags +faststart "$A/$3"; }
one scale=1920:1080 5200k hero.mp4; one "crop=ih*9/16:ih:iw*0.22:0,scale=720:1280" 3000k hero-tall.mp4; ls -la $A/hero*.mp4
