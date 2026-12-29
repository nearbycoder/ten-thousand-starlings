#!/usr/bin/env python3
"""Lays out act 3 and writes unity/Assets/Resources/Acts/coast.json.
Places are given in model units (where the model's own origin stands); the trimmed card's true
centre, bottom and width come from build/cards/coast/<name>.json, which cards.py writes."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INFO = os.path.join(ROOT, "build/cards/coast"); L = []; missing = set()
FALL = {}
for r in open(os.path.join(ROOT, "models/coast/cards.tsv")):
    if r[0] == "#" or not r.strip(): continue
    q = r.split("\t"); x0, y0, x1, y1 = map(float, q[3:7]); FALL[q[0]] = dict(x=(x0 + x1) / 2, y=y0, w=x1 - x0, h=y1 - y0)
def put(name, x, y, z, s=1., flip=False, sway=0, tag="", tint="#ffffff", glow=1, shadow=True, repeat=0, gap=0, jitter=0):
    p = os.path.join(INFO, name + ".json")
    if os.path.exists(p): i = json.load(open(p))
    else: i = FALL[name]; missing.add(name)
    L.append(dict(card="coast/" + name, x=round(x + s * i["x"] * (-1 if flip else 1), 3), y=round(y + s * i["y"], 3), z=z, w=round(s * i["w"], 3),
        flip=flip, sway=sway, shadow=shadow, glow=glow, tint=tint, repeat=repeat, gap=round(gap, 2), jitter=jitter, tag=tag))
far = dict(shadow=False)
# ---- sky: the storm, and the slot of light under it. The clouds are made at the size they stand (clouds.py), so s is about 1
for n, x, y, z, q, f in (("cloud_wall", -232, 14, 398, 1.15, 1), ("cloud_wall", 492, 14, 396, 1.12, 1), ("cloud_wall", 138, 15, 390, 1.0, 0), ("cloud_tower", -52, 17, 372, 1.02, 0), ("cloud_tower", 334, 16, 368, 1.08, 1),
        ("cloud_roll", 226, 13, 350, .86, 1), ("cloud_roll", -176, 12, 346, .9, 0), ("cloud_roll", 46, 74, 338, .62, 0)): put(n, x, y, z, q, flip=bool(f), **far, tag="cloud")
# ---- headlands in three depths
put("head_c", -190, -1, 320, 3.6, **far, repeat=3, gap=26, jitter=10)
put("head_b", -70, -1, 215, 2.7, **far); put("head_b", 250, -1, 225, 2.9, flip=True, **far)
put("head_a", 120, -1, 128, 1.9, **far); put("head_a", -60, -1, 140, 1.9, flip=True, **far); put("head_a", 300, -1, 120, 2.0, **far)
# ---- cliffs that carry the middle of the act
put("cliff_a", 128, 0, 22, .92); put("cliff_b", 190, 0, 26, 1.08); put("cliff_a", 14, 0, 84, 1.12, flip=True); put("cliff_b", 70, 0, 72, .98, flip=True)
put("cliff_b", -30, 0, 40, 1.05)
put("stack", 212, 0, 46, 0.95, flip=True)
def top(cliff, x, half, sink=.35):
    """the lowest turf under something half metres wide each side, read from the finished picture of the n-th cliff"""
    import cv2, numpy as np
    l = [q for q in L if q["card"] == "coast/" + cliff[0]][cliff[1]]; a = cv2.imread(os.path.join(ROOT, "unity/Assets/Resources/Cards", l["card"] + "_col.png"), -1)[..., 3]; a = a[:, ::-1] if l["flip"] else a
    k = a.shape[1] / l["w"]; c = [int(np.clip((q - l["x"] + l["w"] / 2) * k, 0, a.shape[1] - 1)) for q in (x - half, x + half)]; m = a[:, c[0]:c[1] + 1] > 140; m[:2] = False
    solid = cv2.erode(m.astype(np.uint8), np.ones((int(.5 * k) | 1, 1), np.uint8), borderValue=1); return l["y"] + (a.shape[0] - solid.argmax(0).max()) / k - sink
A, B = ("cliff_a", 0), ("cliff_b", 0)
put("cottage", 189.2, top(B, 189, 5.5), 28, .82); put("thorn", 180, top(B, 180, .5, .1), 27, .9, sway=0.35); put("mast", 121.5, top(A, 121.5, .8), 23, .9, sway=0.1); put("thorn", 131, top(A, 131, .5, .1), 23, .95, sway=0.35); put("gorse", 113, top(A, 113, 2), 23, .8, sway=0.25); put("gorse", 203, top(B, 203, 2), 27, .85, flip=True, sway=0.25)
# ---- harbour, home end
put("mole", 13.5, 0, 12, 1.0); put("crane", 17.5, 3.86, 14, 1.0); put("boat_a", 8.5, 0.05, 6.5, 1.0, tag="boat"); put("boat_b", 20.5, 0.05, 8.5, 1.0, flip=True, tag="boat"); put("boat_b", 113, 0.05, 40, 1.1, tag="boat"); put("boat_a", 171, 0.05, 34, 1.1, flip=True, tag="boat")
# ---- the old pier head: fly through it
put("pier", 30, 0, 3.0, 1.0)
# ---- the front
W = 14.0
for i, x in enumerate((47, 61, 75)): put("seawall_b" if i == 1 else "seawall", x, 0, 8.0, 1.0, flip=(i == 2))
put("huts", 54.5, 2.36, 12.0, 1.0); put("shelter", 70.8, 2.36, 11.0, 1.0)
put("wheel_frame", 61, 2.2, 27, 1.0, tag="wheelframe"); put("wheel_rim", 61, 2.2, 26, 1.0, tag="wheel")
for x in (44.4, 64.6, 78.4): put("lamp", x, 2.36, 9.4, 1.0)
put("maud", 63.0, 2.38, 8.5, 1.0, sway=0.12, tag="maud")
put("groyne", 44.5, 0, 3.4, 1.0); put("groyne", 72.5, -0.1, 4.6, 0.95, flip=True)
# ---- the arch in the stack
put("stack", 96 - 3.0 * 1.42, 0, 7.0, 1.42)
put("ledge", 111, -0.15, 6.0, 1.1); put("ledge", 80.5, -0.3, 4.4, 0.8, flip=True)
# ---- the wreck
put("wreck_arch", 150, 0.1, 4.0, 1.0); put("wreck", 164, 0.1, 8.0, 1.0); put("groyne", 138.5, 0, 6.2, 1.0, flip=True)
put("ledge", 180, -0.15, 7.0, 1.15, flip=True); put("ledge", 201, -0.2, 5.0, 1.0)
# ---- the sea coming in
for n, x, z, s, r, g in (("wave_b", -40, 60, 2.6, 8, 3), ("wave_a", -36, 36, 2.0, 10, 0), ("wave_b", -8, 18.5, 1.5, 4, 5), ("wave_b", 236, 22, 1.6, 3, 4), ("wave_a", 246, 9, 1.3, 2, 11), ("wave_a", 101, 14, 1.4, 2, 5), ("wave_a", 4, 1.8, 1.0, 2, 9), ("wave_b", 108, 2.6, 1.05, 2, 7), ("wave_b", 176, 2.4, 1.05, 2, 6), ("wave_a", 86, 2.0, 1.0, 1, 0)):
    put(n, x, -0.05, z, s, repeat=r, gap=g, jitter=1.6, tag="wave", **far)
# ---- close to the eye: few, big, dark
D = "#8b8f9c"
put("gorse", 3, -1.5, -4.5, 1.0, sway=0.4, tint=D); put("thrift", 38.5, -1.35, -3.0, 1.0, sway=0.5, tint=D); put("groyne", 58, -1.7, -4.2, 0.9, tint=D); put("thorn", 86, -2.0, -5.0, 0.85, sway=0.4, tint=D); put("thrift", 104, -1.35, -3.2, 1.1, flip=True, sway=0.5, tint=D)
put("gorse", 123, -1.6, -4.6, 1.05, flip=True, sway=0.4, tint=D); put("groyne", 159, -1.7, -4.4, 0.9, flip=True, tint=D); put("thorn", 192, -2.0, -5.2, 0.9, sway=0.4, tint=D); put("thrift", 208, -1.35, -3.0, 1.0, sway=0.5, tint=D)
grounds = [
    dict(tex="coast/shingle", x0=38, x1=83, z0=1.6, z1=8.2, y=0.10, tile=4, edge=1.6, wet=0.45),
    dict(tex="coast/sand", x0=134, x1=174, z0=0.8, z1=11, y=0.08, tile=5, edge=1.8, wet=0.85),
    dict(tex="coast/shingle", x0=104, x1=136, z0=8, z1=20, y=0.12, tile=4, edge=1.6, wet=0.5),
    dict(tex="coast/shingle", x0=172, x1=216, z0=8.5, z1=24, y=0.12, tile=4, edge=1.6, wet=0.5),
    dict(tex="coast/turf", x0=-24, x1=232, z0=-9, z1=-5.4, y=-1.4, tile=4, edge=1.4, wet=0.1)]
arches = [dict(x=30, y=5, hw=4, hh=4, tag="pier"), dict(x=96, y=8, hw=6, hh=7, tag="seaarch"), dict(x=150, y=6, hw=4, hh=5, tag="wreck")]
lamp = lambda x, y, z, r, tag="": dict(x=x, y=y, z=z, r=r, warm=1, tag=tag)
lamps = [lamp(x, 6.3, 9.2, 5, "prom") for x in (44.4, 64.6, 78.4)] + [lamp(25.5, 7.3, 11.6, 5, "mole"), lamp(36.7, 13.2, 2.6, 4.5, "pier"), lamp(56.9, 4.0, 11.6, 3, "hut"), lamp(70.8, 4.75, 10.6, 4, "shelter"), lamp(184.6, 17.6, 30, 5, "cottage"), lamp(6.9, 2.3, 6.2, 2.5, "boat")]
L.sort(key=lambda q: -q["z"])
json.dump(dict(act="coast", layers=L, grounds=grounds, arches=arches, lamps=lamps), open(os.path.join(ROOT, "unity/Assets/Resources/Acts/coast.json"), "w"), indent=1)
print(len(L), "layers; not painted yet:", sorted(missing))
