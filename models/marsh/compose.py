#!/usr/bin/env python3
"""Places the marsh cards along the 170 units and writes unity/Assets/Resources/Acts/marsh.json.
Every card knows where its model stood (build/cards/marsh/<name>.json from cards.py), so P() places by the model's own origin."""
import json, os, random
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = {l.split("\t")[1]: [float(q) for q in l.split("\t")[2].split(",")] for l in open(os.path.join(R, "models/marsh/bake.tsv")) if l.strip()}
def info(n):
    p = os.path.join(R, "models/marsh/info.json"); d = json.load(open(p)) if os.path.exists(p) else {}
    q = os.path.join(R, "build/cards/marsh", n + ".json")
    if os.path.exists(q):
        d[n] = {k: v for k, v in json.load(open(q)).items() if k in "xywh"}; json.dump(d, open(p, "w"), indent=0, sort_keys=True)
    if n in d and "w" in d[n]: return d[n]
    x0, y0, x1, y1 = SPEC[n]; return {"x": (x0 + x1) / 2, "y": y0, "w": x1 - x0}
L = []
def have(n): return os.path.exists(os.path.join(R, 'unity/Assets/Resources/Cards/marsh', n + '_col.png'))
def P(n, X, z, s=1., Y=0., flip=False, **k):
    if not have(n): return      # only cards that exist
    i = info(n); m = -1 if flip else 1
    d = {"card": "marsh/" + n, "x": round(X + m * i["x"] * s, 3), "y": round(Y + i["y"] * s, 3), "z": z, "w": round(i["w"] * s, 3), "flip": flip, "sway": 0, "shadow": True, "glow": 1, "tint": "#ffffff", "repeat": 0, "gap": 0, "jitter": 0, "tag": ""}
    d.update(k); L.append(d)
def row(n, X, z, s, count, gap=0., jitter=0., **k): P(n, X, z, s, repeat=count, gap=gap, jitter=jitter, **k)

# far: three folds of hill, tree lines, the church
row("hills", -300, 380, 2.5, 3, gap=-2, shadow=False)
row("treeline", -170, 210, 2.1, 5, gap=-6, shadow=False)
row("treeline", -88, 120, 1.25, 5, gap=-3, jitter=5, shadow=False, tint="#e8e4e6")
P("church", 62, 150, 1.55, shadow=False)
# middle: reed belts with open water between, copses, the mill
row("reeds_far", -40, 62, 1.7, 3, gap=-3, jitter=2, sway=.25); row("reeds_far", 96, 66, 1.7, 4, gap=-3, jitter=2, sway=.25)
row("reeds_far", -22, 38, 1.25, 2, gap=-2, jitter=2, sway=.3); row("reeds_far", 66, 34, 1.2, 2, gap=-1.5, jitter=2, sway=.3); row("reeds_far", 134, 40, 1.3, 3, gap=-2, jitter=2, sway=.3)
P("alder", 36, 44, 1.5, sway=.2); P("willow", -8, 30, 1.35, sway=.35); P("alder", 114, 48, 1.7, flip=True, sway=.2); P("willow", 120, 36, 1.2, sway=.35, flip=True); P("scrub", 28, 40, 1.6, sway=.2); P("scrub", 57, 28, 1.5, sway=.2, flip=True); P("alder", 168, 38, 1.5, sway=.2); P("scrub", 146, 34, 1.6, sway=.2)
P("windmill", 78, 17, 1.22); P("sails", 78, 16.2, 1.22, Y=10.88 * 1.22, tag="sails")
P("fence", 55.5, 13, 1.15, Y=-.1);
# home: the pier in three pieces (bank, bicycle, end), and Maud on its last boards. Deck as drawn: middle y 1.43, front edge 1.29, back edge 1.58
P("scrub", -9.5, 6.5, 1.35, sway=.2); P("alder", -14.5, 9, 1.25, sway=.2); P("reeds_a", -8.5, 1.9, 1.05, sway=.6, flip=True)
P("pier", 0, 2.6); P("pier_b", 10, 2.6); P("pier_end", 20, 2.6)
P("flags", 25, 2.75); P("maud", 27.35, 2.5, Y=1.42, tag="maud")
P("reeds_b", 4.6, 6.2, 1.05, sway=.6); P("reeds_c", 11.5, 7.4, 1.1, sway=.6, flip=True); P("reeds_a", 33.0, 9.5, 1.05, sway=.6)
P("boat_a", 17.2, 1.2, 1.05, tag="boat")
# boathouse bay: the lugger drying her sail, open water, the slip
P("boat_b", 35.4, 5.0, 1.15, tag="boat")
P("reeds_c", 41.6, 11.5, 1.15, sway=.6, flip=True); P("boathouse", 48.5, 8.5, 1.12); P("reeds_b", 55.6, 7.0, 1.2, sway=.6); P("reeds_a", 58.6, 10.0, 1.2, sway=.6, flip=True)
P("reeds_c", 56.6, 5.0, 1.0, sway=.6); P("gate", 63.4, 5.8, 1.25, Y=.05); P("fence", 66.4, 5.9, 1.1, Y=.05); P("reeds_b", 73.4, 4.2, .95, sway=.6, flip=True)
# mill water: open, then the bridge
P("reeds_a", 70.6, 13, 1.35, sway=.55, flip=True); P("reeds_c", 86.8, 9, 1.3, sway=.55); P("alder", 93.0, 15, 1.12, sway=.2)
P("reeds_a", 91.2, 3.2, 1.2, sway=.6); P("footbridge", 101.6, 4.0, 1.4); P("reeds_b", 112.6, 3.4, 1.2, sway=.6, flip=True); P("willow", 114.6, 11, 1.15, sway=.35)
# the old workings: wreck, eel traps, the hide
P("wreck", 121.0, 5.4, 1.1); P("reeds_c", 127.4, 6.6, 1.2, sway=.6); P("eeltraps", 130.6, 3.4, 1.3); P("reeds_a", 134.0, 9.0, 1.15, sway=.6, flip=True)
P("hide", 139.8, 8.0, 1.25); P("reeds_b", 145.6, 6.6, 1.15, sway=.6); P("fence", 157.4, 4.2, 1.1, Y=.05, flip=True)
P("scrub", 149.6, 9.5, 1.35, sway=.2, flip=True); P("alder", 154.9, 5.0, 1.05, sway=.2, flip=True); P("reeds_c", 161.0, 7.0, 1.2, sway=.6); P("willow", 168.2, 6.0, 1.15, sway=.35); P("reeds_a", 158.0, 2.6, 1.05, sway=.6); P("reeds_c", 169.5, 2.6, 1.2, sway=.6, flip=True); P("reeds_a", 176, 4.0, 1.3, sway=.6)
# foreground, big and dark and sparse
for X, z, n, s, f in ((-6, -3.2, "sedge_a", 1.25, 0), (11.5, -4.4, "sedge_b", 1.15, 1), (33.4, -3.6, "sedge_a", 1.35, 1), (51.5, -5.0, "sedge_b", 1.3, 0), (68, -3.4, "sedge_a", 1.2, 0), (87.5, -4.6, "sedge_b", 1.4, 1), (108, -3.4, "sedge_a", 1.3, 1), (125, -5.2, "sedge_b", 1.35, 0), (146.5, -3.6, "sedge_a", 1.4, 0), (163, -4.6, "sedge_b", 1.3, 1)):
    P(n, X, z, s, flip=bool(f), sway=.7, shadow=False, tint="#8d8a92", Y=.05)

# ground: every bank is several overlapping tongues, so that no shore runs straight along the picture
rnd = random.Random(4); grounds = []
def bank(tex, x0, x1, z0, z1, y, tile, wet, n, near=0., far=0., edge=1.5):
    """n tongues between x0 and x1. near and far: how much their edges wander on each side."""
    w = (x1 - x0) / n
    for q in range(n):
        a, b = x0 + w * q - w * .32 * rnd.uniform(.6, 1.2), x0 + w * (q + 1) + w * .32 * rnd.uniform(.6, 1.2); u = near * rnd.random() if z0 > -8 else 0
        grounds.append({"tex": "marsh/" + tex, "x0": round(max(a, x0 - w * .3), 2), "x1": round(min(b, x1 + w * .3), 2), "z0": round(z0 + u, 2), "z1": round(z1 - far * rnd.random(), 2), "y": round(y - .012 * (q % 3), 3), "tile": tile, "edge": edge, "wet": wet})
bank("turf", -30, 3.5, 1.4, 11, .12, 4, .15, 4, .9, 4, 1.8)
bank("mud", -30, 24, -9, -1.2, .10, 4.6, .6, 6, 0, 4.6, 1.5)
bank("wetmud", 31, 76, -9, -1.8, .08, 5, .9, 5, 0, 4.8, 1.8)
bank("wetmud", 41, 62, 6.4, 13, .07, 5, .8, 3, 1.5, 3, 1.8)
bank("turf", 60, 91, 12.4, 26, .16, 5, .1, 4, 1.8, 5, 2.2)
bank("turf", 59.5, 79, 4.5, 10.5, .12, 4.4, .2, 3, .6, 2.5, 1.6)
bank("mud", 82, 134, -9, -1.4, .10, 4.6, .6, 6, 0, 4.8, 1.7)
bank("wetmud", 115, 150, 4.6, 12, .06, 5, .9, 4, 1.8, 4, 1.9)
bank("mud", 143, 200, -9, -1.3, .10, 4.6, .55, 6, 0, 4.8, 1.7)
bank("turf", 146.5, 200, 2.9, 13, .12, 4.4, .2, 5, .9, 4, 1.8)
# the same five arches stand in Core/Content.Stage.cs: do not move one without the other
arches = [{"x": 25, "y": 5.6, "hw": 3.0, "hh": 2.2, "tag": "pier"}, {"x": 78, "y": 6.2, "hw": 3.4, "hh": 3.2, "tag": "mill"},
          {"x": 102, "y": 2.3, "hw": 2.9, "hh": 1.9, "tag": "bridge"}, {"x": 139.5, "y": 2.4, "hw": 2.0, "hh": 1.8, "tag": "hide"}, {"x": 161.4, "y": 4.6, "hw": 2.4, "hh": 3.4, "tag": "trees"}]
lamps = [{"x": 28.84, "y": 3.58, "z": 2.3, "r": 5.5, "warm": 1, "tag": "pier"}, {"x": 44.84, "y": 2.97, "z": 8.1, "r": 4.5, "warm": 1, "tag": "boathouse"},
         {"x": 78.6, "y": 6.78, "z": 16.0, "r": 5, "warm": 1, "tag": "mill"}, {"x": 102.27, "y": 7.7, "z": 3.7, "r": 6, "warm": 1, "tag": "bridge"},
         {"x": 130.07, "y": .62, "z": 3.1, "r": 3, "warm": 1, "tag": "eel traps"}, {"x": 142.4, "y": 5.6, "z": 7.6, "r": 4.5, "warm": 1, "tag": "hide"}, {"x": 71.5, "y": 4.4, "z": 146, "r": 13, "warm": 1, "tag": "church"}]
grounds = [g for g in grounds if have(g["tex"][6:])]
out = {"act": "marsh", "layers": sorted(L, key=lambda d: -d["z"]), "grounds": grounds, "arches": arches, "lamps": lamps}
p = os.path.join(R, "unity/Assets/Resources/Acts/marsh.json")
with open(p + ".tmp", "w") as f:
    f.write('{ "act": "marsh",\n "layers": [\n  ' + ",\n  ".join(json.dumps(d) for d in out["layers"]) + '],\n "grounds": [\n  ' + ",\n  ".join(json.dumps(d) for d in grounds) + '],\n "arches": [\n  ' + ",\n  ".join(json.dumps(d) for d in arches) + '],\n "lamps": [\n  ' + ",\n  ".join(json.dumps(d) for d in lamps) + "] }\n")
os.replace(p + ".tmp", p); print(len(L), "layers")
