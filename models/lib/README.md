# From .blood to a painted card

`tools/cards.py` is the pipeline. It wants two AOV folders of the **same view** and makes the three finished pictures plus a lit preview in `build/cards/<act>/<name>.png` (left or top: low sun behind right; middle: base colour; right or bottom: normals).

```sh
PY=~/idle8/tts-work/py/.venv/bin/python
# 1. two passes of one card (fresh folders, sizes up to about 2048 px)
rm -rf target/a target/m
BLOODSHOT_AOV=albedo,diffuse,normal,depth,roughness BLOODSHOT_AOV_DIR=target/a ./target/<film> --set card=3 --set pass=0 --size 1600x1200 --scale 1 --still target/a.png --at f0
BLOODSHOT_AOV=albedo,depth                          BLOODSHOT_AOV_DIR=target/m ./target/<film> --set card=3 --set pass=1 --size 1600x1200 --scale 1 --still target/m.png --at f0
# 2. paint it
$PY tools/cards.py card coast/lighthouse --paint target/a --mask target/m --size 1024 --bounds -8,-1,8,11
# 3. a whole act, without Unity (reads unity/Assets/Resources/Acts/<act>.json)
$PY tools/cards.py scene coast --vh 10,22,56 --x 20,80 --cols 2 --out build/cards/coast.png
$PY tools/cards.py sheet build/cards/all.png coast/lighthouse coast/bench
```

**Pass 0, paint.** Even overcast light only: `environment` about (0.62, 0.62, 0.64), `zenith` about (1.15, 1.15, 1.18), no lamps, no sun, `emission` 0 (give lit windows their glowing colour as plain albedo), `denoise_passes` 2 or more so the diffuse pass is written.
**Pass 1, mask.** Same geometry, every material flat: `albedo: v(emit, translucency, 1.0), roughness: 1.0, base_ior: 1.0`, `environment` and `zenith` 0, 24 spp, 1 bounce. Red says how much light it gives off, green how much light comes through (reed heads, leaves, cloth), blue is solid. Alpha comes from here, antialiased.
Instead of the red channel you may give `--lit DIR`: a pass lit only by the card's own lamps (its diffuse pass, or a `*_beauty.exr`), `--litmax` is the brightness that counts as full.

No backdrop geometry. Camera far away on +Z looking square on along -Z (`eye z` 1000 or more, `fov = 2 atan(h/2/dist)`), 1 unit = 1 m, y = 0 the water line.

| Option | What it does |
| --- | --- |
| `--size N` | longest side of the finished card (2048 hero, 1024 most, 512 small) |
| `--bounds x0,y0,x1,y1` | what the frame covers in units; prints `x`, `y`, `w` for the act file after trimming |
| `--stroke 0.6..2` | brush size. 1.5 for hills and big walls, 0.7 for people and rope |
| `--detail 0.5..1.5` | how much small truth survives the brush |
| `--angle D` | brush direction where the form gives none (0 flat, 90 upright) |
| `--ragged`, `--relief`, `--jitter`, `--gain`, `--sat`, `--seed` | silhouette wobble, paint thickness, colour play, brightness, saturation |
| `--bottom`, `--keep` | keep the frame's bottom edge, keep the whole frame |

**Ground tiles:** model a patch facing the camera like a wall, larger than the frame, then `cards.py ground marsh/mud --paint target/a --size 512`. It is made seamless.

**Shared Blood kit:** `models/lib/kit.inc` (paint box, planks, posts, rope, windows, thatch, reeds, trees, textures) and `models/lib/tail.inc` (camera, both passes, `--set card=N`). `models/lib/build.sh <bs folder> <film> part.inc...` joins and compiles; `models/lib/bake.sh <bs folder> <film> <card> <act/name> [cards.py options]` renders both passes and paints. Each card says its own bounds, so bake.sh needs nothing else.
