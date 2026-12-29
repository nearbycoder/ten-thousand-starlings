#!/usr/bin/env python3
"""compose.py : lays out act 5, The Crossing, and writes Resources/Acts/crossing.json.
Places each model by its own origin (metres, y = 0 the water), using what cards.py measured."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
META = os.path.join(ROOT, "build/cards")
FALL = {"crossing/containership": (0, -1.4, 96, 27), "crossing/pilot": (0, -.7, 14.5, 8), "crossing/seaarch": (0, -2, 44, 27), "crossing/cliffs": (0, -1.5, 66, 34), "crossing/headland": (0, -1.5, 94, 21), "crossing/village": (0, -1.5, 68, 33),
        "crossing/quay": (0, -1.5, 47, 14), "crossing/reeds": (0, -.4, 20, 3.6), "crossing/fartree": (.5, -.8, 21, 18), "crossing/pine": (0, 0, 13, 14), "crossing/cypress": (0, 0, 9, 13), "crossing/palm": (.6, 0, 9, 12), "crossing/swell_a": (0, -.5, 24, 2.4), "crossing/swell_b": (0, -.4, 24, 1.7), "crossing/lightfloat": (.3, -.9, 19, 15), "crossing/whale_back": (0, -.515, 20, 6.415), "crossing/skerry": (-.38, -1.303, 76.8, 5.48),
        "sky/heap": (-1.5, -3.5, 161.8, 96), "sky/shelf": (0, 0, 204.4, 30.6), "sky/torn": (0, 0, 228.5, 57), "sky/bank": (0, 0, 291.3, 38.8), "sky/anvil": (0, 0, 171.5, 100.3)}
def meta(c):
    p = os.path.join(META, c + ".json")
    if os.path.exists(p): m = json.load(open(p)); return m["x"], m["y"], m["w"], m["h"]
    return FALL[c]
L, G, A, P = [], [], [], []
def put(c, X, z, s=1., flip=False, y=0., **k):
    mx, my, w, h = meta(c); o = dict(card=c, x=round(X + (-mx if flip else mx) * s, 2), y=round(y + my * s, 2), z=z, w=round(w * s, 2), flip=flip, sway=0, shadow=True, glow=1, tint="#ffffff", repeat=0, gap=0, jitter=0, tag="")
    o.update(k); L.append(o); return o
def lamp(x, y, z, r=5, warm=1, tag=""): P.append(dict(x=round(x, 2), y=round(y, 2), z=z, r=r, warm=warm, tag=tag))
def arch(x, y, hw, hh, tag): A.append(dict(x=x, y=y, hw=hw, hh=hh, tag=tag))

# the sky: long quiet banks at the edge of the sea, a few high shelves, one tower standing in the moon road. The clouds are made
# at the size they stand (models/coast/clouds.py), so the scale is about 1.
put("sky/bank", 0, 396, 1.05, y=-3, repeat=4, gap=-60, jitter=.5, shadow=False, tag="cloud")
for c, X, z, s, y, f in (("sky/shelf", 40, 380, 1.05, 72, 0), ("sky/heap", 175, 372, 1.0, 10, 0), ("sky/torn", 300, 384, 1.1, 84, 1), ("sky/shelf", 430, 380, .95, 52, 1), ("sky/anvil", 560, 372, 1.08, 8, 0), ("sky/torn", 668, 384, 1.0, 88, 0), ("sky/heap", 745, 376, .92, 6, 1), ("sky/shelf", 850, 380, 1.1, 66, 0), ("sky/torn", 960, 384, .95, 90, 1)):
    put(c, X, z, s, bool(f), y, shadow=False, tag="cloud")
# the sea: a long low swell under the moon, each hill of water by itself with flat sea between
for c, z, s, n, X, g in (("crossing/swell_a", 22, .95, 19, -30, .52), ("crossing/swell_b", 38, 1.35, 15, -10, .45), ("crossing/swell_a", 62, 1.6, 13, -52, .40), ("crossing/swell_b", 88, 2.3, 10, -40, .30), ("crossing/swell_a", 140, 2.9, 7, 0, .35)):
    w = meta(c)[2] * s; put(c, X, z, s, y=-.12 * s, repeat=n if z < 90 else 5, gap=round(g * w, 2), jitter=round(.42 * g * w, 2), shadow=False, tag="swell")
for X, s in ((62, .8), (205, .9), (352, .8), (455, .95), (610, .85), (715, .9)): put("crossing/swell_b", X, -5, s, y=-.35, shadow=False, tag="swell")
# leaving: the last buoy, a fishing light, then nothing much
put("crossing/buoy", 30, 5, 1.0, tag="buoy"); lamp(30, 4.7, 5, 5, 1, "red")
put("crossing/coaster", 92, 30, 1.0, tag="ship"); lamp(85.8, 11, 29, 9); lamp(98, 11, 29, 9); lamp(79, 8, 29, 7)
put("crossing/trawler", 150, 7, 1.0, tag="boat"); lamp(152.2, 7.6, 6.6, 7); lamp(149.6, 3.8, 5.6, 4); lamp(151.7, 3.2, 5.4, 4)
put("crossing/buoy", 196, 11, 1.05, True, tag="buoy"); lamp(196, 4.9, 11, 5, 1, "red")
# the fort: fly between its legs
put("crossing/fort", 236, 9, 1.0); arch(236, 7, 7, 7, "rig"); arch(220.5, 5.5, 4, 5.5, "rig"); arch(251.5, 5.5, 4, 5.5, "rig")
lamp(228.1, 13, 8, 7); lamp(243.9, 13, 8, 7); lamp(219.5, 28.7, 9, 8, 1, "red"); lamp(248.2, 25.2, 9, 7)
put("crossing/ferry", 292, 150, .8, True, tag="ship", shadow=False)
put("crossing/containership", 320, 16, 1.0, tag="ship"); lamp(290, 17, 15, 8, .2); lamp(352, 9, 15, 7, .2); lamp(320, 13, 15, 6, .2)
put("crossing/buoy", 372, 6, 1.0, tag="buoy"); lamp(372, 4.7, 6, 5, 1, "red")
put("crossing/whale_back", 390, 14, 1.0, tag="whale"); put("crossing/whale_tail", 405, 16, 1.1, tag="whale")
put("crossing/tallship", 436, 24, 1.0, tag="ship"); lamp(449, 11.3, 23, 7); lamp(435, 11.3, 23, 7); lamp(421, 11.3, 23, 7); lamp(464.6, 9.4, 23, 5)
# the night ferry, and somebody in a yellow coat
put("crossing/ferry", 490, 11, 1.0, tag="ship"); put("crossing/maud", 508.2, 4.9, 1.0, y=7.98, tag="maud ship")
for x in (471, 480, 489, 498, 506): lamp(x, 7.5, 5.6, 4.5)
lamp(500.9, 22.4, 10.5, 6); lamp(472, 18.6, 10.5, 6)
put("crossing/buoy", 548, 7, 1.0, True, tag="buoy"); lamp(548, 4.7, 7, 5, 1, "red")
put("crossing/seaarch", 575, 10, 1.0); arch(575, 9, 8, 9, "berg"); lamp(568.96, 29.0, 9.4, 7)
put("crossing/whale_tail", 622, 30, 1.3, True, tag="whale"); put("crossing/tallship", 640, 170, .9, True, tag="ship", shadow=False)
put("crossing/lightfloat", 660, 6, 1.0, tag="ship"); lamp(659.6, 10.6, 5.6, 12); lamp(665.1, 6.3, 5.8, 4)
put("crossing/coaster", 716, 44, 1.0, True, tag="ship"); lamp(722, 11, 43, 9); lamp(710, 11, 43, 9)
put("crossing/buoy", 752, 6, 1.0, tag="buoy"); lamp(752, 4.7, 6, 5, 1, "red")
# landfall
put("crossing/headland", 800, 235, 2.1, False, shadow=False, tint="#cfd0e6"); put("crossing/headland", 935, 210, 2.3, True, shadow=False, tint="#d6cfe0")
put("crossing/headland", 868, 120, 1.25, True, shadow=False, tint="#e6d8dc")
put("crossing/pilot", 800, 6, 1.0, tag="boat"); lamp(799.6, 5.4, 5.6, 5)
put("crossing/cliffs", 836, 44, 1.0); put("crossing/cliffs", 912, 52, 1.15, True)
put("crossing/village", 876, 34, 1.0)
# low rocks with the sea breaking on them, so nothing at the landfall ends in a straight cut
put("crossing/skerry", 874, 32.5, 1.0); put("crossing/skerry", 806, 60, .8, True); put("crossing/skerry", 948, 30, .9, True)
put("crossing/quay", 872, 14, 1.0); 
for i in range(5): lamp(872 - 16.4 + i * 8.2 + .8, 5.15, 12.6, 4.5)
put("crossing/pine", 846, 20, .95, sway=.12); put("crossing/cypress", 904, 26, 1.0, sway=.08); put("crossing/pine", 912, 18, 1.1, True, sway=.12); put("crossing/palm", 900, 12, 1.05, sway=.25)
put("crossing/fartree", 893, 4.5, .92, True, sway=.12)
REED = "#9a9fa0"
for X, z, s, f in ((843, 4.4, .62, 0), (858, 3.2, .95, 1), (869, 6.0, .75, 0), (884, 6.5, 1.1, 1), (900, 3.6, .9, 0), (917, 5.2, 1.05, 1), (936, 3.4, .8, 0)): put("crossing/reeds", X, z, s, bool(f), y=-.1, sway=.75, tint=REED)
for X, s, f in ((852, 1.0, 0), (889, 1.35, 1), (924, 1.2, 0)): put("crossing/reeds", X, -4.2, s, bool(f), y=-1.2, sway=.85, shadow=False, tint=REED)
G += [dict(tex="marsh/mud", x0=884, x1=940, z0=1.5, z1=9, y=.10, tile=5, edge=1.4, wet=.65), dict(tex="marsh/mud", x0=842, x1=940, z0=12.5, z1=40, y=.14, tile=6, edge=1.6, wet=.4)]
out = os.path.join(ROOT, "unity/Assets/Resources/Acts/crossing.json"); os.makedirs(os.path.dirname(out), exist_ok=True)
assert len(P) <= 48, len(P)
with open(out, "w") as f:
    f.write('{ "act": "crossing",\n')
    for i, (n, v) in enumerate((("layers", L), ("grounds", G), ("arches", A), ("lamps", P))):
        f.write(f' "{n}": [\n' + ",\n".join("  " + json.dumps(o) for o in v) + "\n ]" + ("," if i < 3 else "") + "\n")
    f.write("}\n")
print(len(L), "layers", len(P), "lamps")
