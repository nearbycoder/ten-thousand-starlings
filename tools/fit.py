#!/usr/bin/env python3
"""tools/fit.py <source project> <target project> <web|desktop|android>
Copies the painted pictures into a build copy at their final size, every side a power of two: Unity 7 only compresses pictures with mipmaps when they are, everything else goes into the build raw.
The true proportions go into Assets/Resources/cards.txt, where Game/Flow/Art.cs reads them.
Works from many cores, remembers what it did (Library/fit.json in the target), removes pictures that are gone."""
import sys, os, math, json, struct, hashlib
from concurrent.futures import ProcessPoolExecutor
src, dst, kind = sys.argv[1:4]
MAX = {"web": dict(col=1024, nrm=512, ext=256, bird=512, birdn=256), "android": dict(col=1024, nrm=512, ext=256, bird=512, birdn=256), "desktop": dict(col=2048, nrm=1024, ext=1024, bird=1024, birdn=1024)}[kind]
BIG = ("tree/oak",)                                     # stands in front for the whole game
def limit(rel):
    n = os.path.splitext(os.path.basename(rel))[0]; data = n.endswith(("_nrm", "_normal")); ext = n.endswith(("_ext", "_orm"))
    if "/Birds/" in rel: return MAX["birdn" if data or ext else "bird"]
    m = MAX["nrm" if data else "ext" if ext else "col"]; return min(2048, m * 2) if any(b in rel for b in BIG) and not ext else m
def size(w, h, m):
    k = min(1, m / max(w, h)); f = lambda v: 1 << max(2, math.floor(math.log2(v * k) + 0.58)); return min(m, f(w)), min(m, f(h))
def one(a):
    rel, m = a; import numpy as np; from PIL import Image; s, d = os.path.join(src, rel), os.path.join(dst, rel); im = Image.open(s); w, h = size(im.width, im.height, m)
    if (w, h) == im.size: data = open(s, "rb").read()
    else:
        rgb = np.asarray(im.convert("RGBA" if "A" in im.getbands() else "RGB")).astype(np.float32); out = []
        for c in range(rgb.shape[2]): out.append(np.asarray(Image.fromarray(rgb[..., c]).resize((w, h), Image.LANCZOS if im.width > w * 1.001 or im.height > h * 1.001 else Image.BICUBIC)))
        o = np.clip(np.stack(out, -1) + .5, 0, 255).astype(np.uint8); im = Image.fromarray(o)      # colour stays unmultiplied: the cards carry their paint past the edge
        im.save(d + ".part", "PNG", compress_level=1); os.replace(d + ".part", d); return rel, w, h
    open(d + ".part", "wb").write(data); os.replace(d + ".part", d); return rel, w, h
def main():
    mem = os.path.join(dst, "fit.json"); old = json.load(open(mem)) if os.path.exists(mem) else {}; new, todo = {}, []
    for base in ("Assets/Resources/Cards", "Assets/Resources/Birds"):
        for r, _, fs in os.walk(os.path.join(src, base)):
            for f in fs:
                if not f.endswith(".png"): continue
                rel = os.path.relpath(os.path.join(r, f), src); m = limit(rel); key = hashlib.sha1(open(os.path.join(r, f), "rb").read()).hexdigest() + f":{m}:2"; new[rel] = key; os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
                if old.get(rel) != key or not os.path.exists(os.path.join(dst, rel)): todo.append((rel, m))
        for r, _, fs in os.walk(os.path.join(dst, base)):
            for f in fs:
                rel = os.path.relpath(os.path.join(r, f), dst)
                if f.endswith(".png") and rel not in new: os.remove(os.path.join(r, f))
    with ProcessPoolExecutor(8) as ex:
        for _ in ex.map(one, todo, chunksize=4): pass
    with open(os.path.join(dst, "Assets/Resources/cards.txt"), "w") as o:
        for rel in sorted(new):
            if rel.startswith("Assets/Resources/Cards/") and rel.endswith("_col.png"): b = open(os.path.join(src, rel), "rb").read(24); w, h = struct.unpack(">II", b[16:24]); o.write(f"{rel[23:-8]} {w} {h}\n")
    json.dump(new, open(mem, "w")); print(f"fit {kind}: {len(todo)} of {len(new)} pictures made")
if __name__ == "__main__": main()
