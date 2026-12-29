#!/bin/bash
# Puts the marketing page together:   tools/site.sh [--play <web build folder>] [--out build/site] [--version 1.0.0] [--online]
#   site/                          the page itself, copied as it is
#   press/loop.mp4                 silent loop of real play (1280x720, 6 to 10 s, under 4 MB) for the frame under the title. Without it, site/assets/loop.jpg stands still there
#   press/places/<act>.jpg|png     optional: newer captures for the postcards (marsh town coast city, no HUD). Without them the ones in site/assets/places stay
#   site/assets/hero.mp4           optional: real play behind the title (1920x1080, 10 to 20 s, under 6 MB). hero-tall.mp4 (720x1280) for phones
#   press/trailer.mp4              optional: the trailer. Posters (hero.jpg, loop.jpg, trailer.jpg) are cut from the videos
#   docs/graphics/<nn>-on|off.*    the before and after pairs (or site/assets/graphics/<nn>-on|off.jpg)
#   dist/*.zip|apk, SHA256SUMS.txt true sizes and SHA-256 for downloads.json. --online reads them from the GitHub release instead. Run it after the release is published: the page links to those files
# The page shows a video, a slider or a download only if the file for it exists, so it is never broken, only shorter. Until then the downloads say "Coming with v1.0.0".
. "$(dirname "$0")/os.sh"
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; N=ten-thousand-starlings; REPO="nearbycoder/$N"; OUT="$ROOT/build/site"; PLAY=""; V=""; ONLINE=0
while [ $# -gt 0 ]; do case "$1" in --play) PLAY="$2"; shift;; --out) OUT="$2"; shift;; --version) V="$2"; shift;; --online) ONLINE=1;; -h|--help) sed -n 2,11p "$0"; exit;; *) echo "what is $1?"; exit 1;; esac; shift; done
[ -n "$V" ] || V=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("version","1.0.0"))' "$ROOT/unity/kit.json" 2>/dev/null || echo 1.0.0)
[ -n "$PLAY" ] || for d in "$ROOT/build/out/web" "$ROOT/build/web"; do [ -f "$d/index.html" ] && { PLAY="$d"; break; }; done
mkdir -p "$OUT"; rsync -a --delete --exclude '_*' --exclude /play "$ROOT/site/" "$OUT/"; A="$OUT/assets"; mkdir -p "$A/graphics" "$A/places"
still() { ffmpeg -nostdin -loglevel error -y -ss "$3" -i "$1" -frames:v 1 -q:v 3 "$2"; }
if [ -f "$ROOT/press/loop.mp4" ]; then cp "$ROOT/press/loop.mp4" "$A/loop.mp4"; still "$A/loop.mp4" "$A/loop.jpg" 0; fi
[ -f "$ROOT/press/trailer.mp4" ] && cp "$ROOT/press/trailer.mp4" "$A/trailer.mp4"
if [ -f "$A/hero.mp4" ]; then still "$A/hero.mp4" "$A/hero.jpg" 0; fi
if [ -f "$A/trailer.mp4" ] && [ ! -f "$A/trailer.jpg" ]; then still "$A/trailer.mp4" "$A/trailer.jpg" 4; fi
card() { if [ -f "$1" ]; then magick "$1" -resize 1200x800^ -gravity center -extent 1200x800 -strip -quality 80 "$A/places/$2.webp"; fi; }
for p in marsh town coast city; do for e in jpg png webp; do card "$ROOT/press/places/$p.$e" $p; done; done
shopt -s nullglob; for f in "$ROOT"/docs/graphics/[01][0-9]*; do b=$(basename "$f"); s=; [[ "$b" =~ [-_.]on[-_.] ]] && s=on; [[ "$b" =~ [-_.]off[-_.] ]] && s=off; [ -n "$s" ] && magick "$f" -resize '1600x>' -strip -interlace Plane -quality 84 "$A/graphics/${b:0:2}-$s.jpg" & done; wait
if [ -n "$PLAY" ]; then rsync -a --delete "$PLAY/" "$OUT/play/"; else echo "no web build yet: Play will be a dead link"; fi
SUMS="$ROOT/dist/SHA256SUMS.txt"; REL="$OUT/.release.json"
if [ $ONLINE = 1 ]; then
  if gh release view -R "$REPO" --json tagName,assets > "$REL"; then SUMS="$OUT/.sums"; gh release download -R "$REPO" -p SHA256SUMS.txt -O "$SUMS" --clobber || true; else echo "no release on GitHub yet: the downloads stay 'coming'"; echo '{"tagName":"v'"$V"'","assets":[]}' > "$REL"; fi
fi
python3 - "$OUT" "$ROOT" "$V" "$REPO" "$N" "$SUMS" <<'P'
import glob,hashlib,json,os,subprocess,sys
out,root,v,repo,n,sumfile=sys.argv[1:]; dist=root+'/dist'; A=out+'/assets/'; have=lambda f:os.path.exists(A+f)
g=[f'{i:02}' for i in range(1,13) if have(f'graphics/{i:02}-on.jpg') and have(f'graphics/{i:02}-off.jpg')]
lum=0.
if have('hero.mp4'): lum=float(subprocess.run(['magick',A+'hero.jpg','-gravity','NorthWest','-crop','55%x60%+0+0','-colorspace','Gray','-format','%[fx:mean]','info:'],capture_output=True,text=True).stdout or 1)
json.dump({'heroDark':have('hero.mp4') and lum<.42,'hero':have('hero.mp4'),'heroTall':have('hero-tall.mp4'),'loop':have('loop.mp4'),'trailer':have('trailer.mp4'),'graphics':g},open(A+'media.json','w'))
r=out+'/.release.json'; files={}; sha={}; online=os.path.exists(r)
if online:
    j=json.load(open(r)); v=j['tagName'].lstrip('v'); sizes={a['name']:a['size'] for a in j['assets']}; os.remove(r)
    sha={a['name']:a['digest'][7:] for a in j['assets'] if (a.get('digest') or '').startswith('sha256:')}
else: sizes={os.path.basename(f):os.path.getsize(f) for f in glob.glob(f'{dist}/{n}-{v}-*')+glob.glob(f'{dist}/SHA256SUMS.txt')}
if os.path.exists(sumfile):
    for l in open(sumfile):
        p=l.split()
        if len(p)==2: sha.setdefault(p[1].lstrip('*'),p[0])
    if sumfile.startswith(out): os.remove(sumfile)
for k,f in (('windows',f'{n}-{v}-windows.zip'),('mac',f'{n}-{v}-mac.zip'),('linux',f'{n}-{v}-linux.zip'),('android',f'{n}-{v}-android.apk'),('sums','SHA256SUMS.txt')):
    if f not in sizes: continue
    files[k]={'url':f'https://github.com/{repo}/releases/download/v{v}/{f}','bytes':sizes[f]}
    if k=='sums': continue
    if not online: # what is on this disk decides, not an old list
        h=hashlib.sha256()
        with open(f'{dist}/{f}','rb') as s:
            for b in iter(lambda:s.read(1<<20),b''): h.update(b)
        if sha.get(f,h.hexdigest())!=h.hexdigest(): sys.exit(f'{f} is not the file SHA256SUMS.txt describes: run tools/release.sh again')
        sha[f]=h.hexdigest()
    if f in sha: files[k]['sha256']=sha[f]
if list(files)==['sums']: files={}
D={'version':v,'files':files}; json.dump(D,open(out+'/downloads.json','w'),indent=1)
if files: open(root+'/site/downloads.json','w').write(json.dumps(D,indent=1)+'\n')
# press/game.json carries the same sizes, for the page that lists all eight games
g2=root+'/press/game.json'
if files and os.path.exists(g2): j=json.load(open(g2)); j['version']=v; j['downloads']={k:f for k,f in files.items() if k!='sums'}; open(g2,'w').write(json.dumps(j,indent=2,ensure_ascii=False)+'\n')
# the plain links in the page work without JavaScript too
h=open(out+'/index.html').read(); size=lambda b:f'{b/1e6:.{0 if b>=1e7 else 1}f} MB' if b>=1e6 else f'{max(1,round(b/1e3))} KB'
for k,f in files.items():
    a=f'<a data-os="{k}">'; i=h.index(a); j=h.index('</li>',i); part=h[i:j]; kind=f['url'].rsplit('.',1)[1]; q=part.index('<small>'); s=f'<small class="sum">SHA-256 {f["sha256"]}</small>' if 'sha256' in f else '<small></small>'
    part=(part[:q]+s+'</a>').replace(a,f'<a data-os="{k}" href="{f["url"]}">').replace(f'<span>{kind}</span>',f'<span>{kind}, {size(f["bytes"])}</span>'); h=h[:i]+part+h[j:]
open(out+'/index.html','w').write(h)
print('loop' if have('loop.mp4') else 'no press/loop.mp4 (a still stands in)','| hero video' if have('hero.mp4') else '| no hero video (the live painting stands in)','| trailer' if have('trailer.mp4') else '| no trailer (section hidden)',f'| {len(g)} of 12 graphics pairs | downloads: {", ".join(files) or "none yet"}')
P
touch "$OUT/.nojekyll"; ! grep -rIlF "$HOME/" "$OUT" --include='*.html' --include='*.js' --include='*.json' --include='*.css' | grep . || { echo "a folder name of this computer is in the page"; exit 1; }
first=$(cat "$OUT"/{index.html,style.css,main.js,flock.js,sky.js,brush.webp,favicon.svg,downloads.json} "$OUT"/fonts/{goudy,spectral,spectral-semibold,maud}.woff2 "$A/media.json" | wc -c); echo "page before pictures: $((first / 1024)) KB. Whole site: $(du -sh --apparent-size "$OUT" | cut -f1). Now: tools/pages.sh $OUT"
