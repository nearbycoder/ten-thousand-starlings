#!/bin/bash
# Puts the marketing page together:   tools/site.sh [--play <web build folder>] [--out build/site] [--version 1.0.0] [--online]
#   site/                          the page itself, copied as it is
#   site/assets/hero.mp4           silent loop of real play for the top of the page (1920x1080, 10 to 20 s, under 6 MB). hero-tall.mp4 (720x1280) is optional, for phones
#   site/assets/trailer.mp4        the trailer. Posters (hero.jpg, trailer.jpg) are cut from the videos
#   docs/graphics/<nn>-on|off.*    the before and after pairs (or site/assets/graphics/<nn>-on|off.jpg)
#   press/places/<act>.jpg|png     real captures for the postcards: marsh town coast city. Without them, the painted ones stay
#   dist/*.zip|apk                 true file sizes for downloads.json. --online reads them from the GitHub release instead
# The page shows a video, a slider or a size only if the file for it exists, so it is never broken, only shorter.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; N=ten-thousand-starlings; REPO="nearbycoder/$N"; OUT="$ROOT/build/site"; PLAY=""; V=""; ONLINE=0
while [ $# -gt 0 ]; do case "$1" in --play) PLAY="$2"; shift;; --out) OUT="$2"; shift;; --version) V="$2"; shift;; --online) ONLINE=1;; -h|--help) sed -n 2,10p "$0"; exit;; *) echo "what is $1?"; exit 1;; esac; shift; done
[ -n "$V" ] || V=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("version","1.0.0"))' "$ROOT/unity/kit.json" 2>/dev/null || echo 1.0.0)
[ -n "$PLAY" ] || for d in "$ROOT/build/out/web" "$ROOT/build/web"; do [ -f "$d/index.html" ] && { PLAY="$d"; break; }; done
mkdir -p "$OUT"; rsync -a --delete --exclude '_*' --exclude /play "$ROOT/site/" "$OUT/"; A="$OUT/assets"; mkdir -p "$A/graphics" "$A/places"
still() { ffmpeg -nostdin -loglevel error -y -ss "$3" -i "$1" -frames:v 1 -q:v 3 "$2"; }
if [ -f "$A/hero.mp4" ]; then still "$A/hero.mp4" "$A/hero.jpg" 0; fi
if [ -f "$A/trailer.mp4" ] && [ ! -f "$A/trailer.jpg" ]; then still "$A/trailer.mp4" "$A/trailer.jpg" 4; fi
for p in marsh town coast city; do for e in jpg png webp; do f="$ROOT/press/places/$p.$e"; [ -f "$f" ] && magick "$f" -resize 1200x800^ -gravity center -extent 1200x800 -strip -quality 78 "$A/places/$p.webp"; done; done
shopt -s nullglob; for f in "$ROOT"/docs/graphics/[01][0-9]*; do b=$(basename "$f"); s=; [[ "$b" =~ [-_.]on[-_.] ]] && s=on; [[ "$b" =~ [-_.]off[-_.] ]] && s=off; [ -n "$s" ] && magick "$f" -resize '1600x>' -strip -interlace Plane -quality 84 "$A/graphics/${b:0:2}-$s.jpg" & done; wait
if [ -n "$PLAY" ]; then rsync -a --delete "$PLAY/" "$OUT/play/"; else echo "no web build yet: Play will be a dead link"; fi
[ $ONLINE = 0 ] || gh release view -R "$REPO" --json tagName,assets > "$OUT/.release.json"
python3 - "$OUT" "$ROOT/dist" "$V" "$REPO" "$N" <<'P'
import json,os,sys,glob
out,dist,v,repo,n=sys.argv[1:]; A=out+'/assets/'; have=lambda f:os.path.exists(A+f)
g=[f'{i:02}' for i in range(1,13) if have(f'graphics/{i:02}-on.jpg') and have(f'graphics/{i:02}-off.jpg')]
import subprocess
lum=0.
if have('hero.mp4'): lum=float(subprocess.run(['magick',A+'hero.jpg','-gravity','NorthWest','-crop','55%x60%+0+0','-colorspace','Gray','-format','%[fx:mean]','info:'],capture_output=True,text=True).stdout or 1)
json.dump({'heroDark':have('hero.mp4') and lum<.42,'hero':have('hero.mp4'),'heroTall':have('hero-tall.mp4'),'trailer':have('trailer.mp4'),'graphics':g},open(A+'media.json','w'))
r=out+'/.release.json'; files={}; sizes={}
if os.path.exists(r):
    j=json.load(open(r)); v=j['tagName'].lstrip('v'); sizes={a['name']:a['size'] for a in j['assets']}; os.remove(r)
else: sizes={os.path.basename(f):os.path.getsize(f) for f in glob.glob(f'{dist}/{n}-{v}-*')}
for k,e in (('windows','zip'),('mac','zip'),('linux','zip'),('android','apk')):
    f=f'{n}-{v}-{k}.{e}'
    if f in sizes: files[k]={'url':f'https://github.com/{repo}/releases/download/v{v}/{f}','bytes':sizes[f]}
json.dump({'version':v,'files':files},open(out+'/downloads.json','w'),indent=1)
# press/game.json carries the same sizes, for the page that lists all eight games
g2=os.path.join(os.path.dirname(dist),'press/game.json')
if files and os.path.exists(g2): j=json.load(open(g2)); j['version']=v; j['downloads']=files; open(g2,'w').write(json.dumps(j,indent=2,ensure_ascii=False)+'\n')
# the plain links in the page work without JavaScript too
h=open(out+'/index.html').read()
for k,f in files.items():
    kind=f['url'].rsplit('.',1)[1]; a=f'<a data-os="{k}" href="https://github.com/{repo}/releases/latest">'; i=h.index(a); j=h.index('</li>',i); part=h[i:j].replace(a,f'<a data-os="{k}" href="{f["url"]}">').replace(f'<span>{kind}</span>',f'<span>{kind}, {f["bytes"]/1e6:.0f} MB</span>'); h=h[:i]+part+h[j:]
open(out+'/index.html','w').write(h)
print('hero video' if have('hero.mp4') else 'no hero video (the live painting stands in)','| trailer' if have('trailer.mp4') else '| no trailer (section hidden)',f'| {len(g)} of 12 graphics pairs | downloads: {", ".join(files) or "none yet"}')
P
touch "$OUT/.nojekyll"; ! grep -rIlF "$HOME/" "$OUT" --include='*.html' --include='*.js' --include='*.json' --include='*.css' | grep . || { echo "a folder name of this computer is in the page"; exit 1; }
first=$(cat "$OUT"/{index.html,style.css,main.js,flock.js,sky.js,brush.webp,favicon.svg,downloads.json} "$OUT"/fonts/{goudy,spectral,spectral-semibold,maud}.woff2 "$A/media.json" | wc -c); echo "page before pictures: $((first / 1024)) KB. Whole site: $(du -sh --apparent-size "$OUT" | cut -f1). Now: tools/pages.sh $OUT"
