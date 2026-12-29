#!/usr/bin/env python3
"""Places the marsh cards along the 170 units and writes unity/Assets/Resources/Acts/marsh.json.
Every card knows where its model stood (build/cards/marsh/<name>.json from cards.py), so P() places by the model's own origin."""
import json, os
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
row("hills", -300, 380, 2.5, 3, shadow=False)
row("treeline", -170, 210, 2.1, 5, gap=-6, shadow=False)
row("treeline", -88, 120, 1.25, 5, gap=-3, jitter=5, shadow=False, tint="#e8e4e6")
P("church", 62, 150, 1.55, shadow=False)
# middle: reed belts with open water between, copses, the mill
row("reeds_far", -40, 62, 1.7, 3, gap=-3, jitter=2, sway=.25); row("reeds_far", 96, 66, 1.7, 4, gap=-3, jitter=2, sway=.25)
row("reeds_far", -22, 38, 1.25, 2, gap=-2, jitter=2, sway=.3); row("reeds_far", 66, 34, 1.2, 2, gap=-1.5, jitter=2, sway=.3); row("reeds_far", 134, 40, 1.3, 3, gap=-2, jitter=2, sway=.3)
P("alder", 36, 44, 1.5, sway=.2); P("willow", -8, 30, 1.35, sway=.35); P("alder", 114, 48, 1.7, flip=True, sway=.2); P("willow", 120, 36, 1.2, sway=.35, flip=True); P("scrub", 28, 40, 1.6, sway=.2); P("scrub", 57, 28, 1.5, sway=.2, flip=True); P("alder", 168, 38, 1.5, sway=.2); P("scrub", 146, 34, 1.6, sway=.2)
P("windmill", 78, 17, 1.22); P("sails", 78, 16.2, 1.22, Y=11.2 * 1.22, tag="sails")
P("fence", 55.5, 13, 1.15, Y=-.1); P("fence", 66, 13.6, 1.15, Y=-.15, flip=False)
# home: the pier, and Maud
P("scrub", -3.5, 5.5, 1.25, sway=.2); P("reeds_a", -5.5, 3.2, 1.15, sway=.6, flip=True)
P("pier", 0, 2.6); P("pier", 10, 2.6); P("pier_end", 20, 2.6)
P("maud", 27.1, 2.2, Y=1.47, tag="maud")
P("reeds_b", 3.2, 5.6, 1.0, sway=.6); P("reeds_c", 9.8, 6.4, 1.1, sway=.6, flip=True); P("reeds_a", 15.6, 7.5, .95, sway=.6); P("reeds_c", 1.5, 1.0, .85, sway=.6)
P("boat_a", 16.4, 1.35, tag="boat")
# boathouse bay
P("reeds_a", 36.2, 6.5, 1.1, sway=.6); P("reeds_c", 38.5, 4.2, 1.0, sway=.6, flip=True)
P("boathouse", 47, 8.5, 1.12); P("boat_b", 41.4, 5.2, 1.1, tag="boat"); P("reeds_b", 54.2, 7.0, 1.15, sway=.6)
P("reeds_c", 57.6, 4.6, 1.1, sway=.6); P("gate", 63.2, 5.4, 1.2); P("fence", 65.8, 5.8, 1.1, Y=-.05); P("reeds_b", 69.8, 3.8, 1.0, sway=.6, flip=True)
# mill water: open, then the bridge
P("reeds_a", 71.4, 13, 1.35, sway=.55, flip=True); P("reeds_c", 85.8, 9, 1.3, sway=.55); P("alder", 91.5, 13, 1.12, sway=.2)
P("reeds_a", 92.8, 3.0, 1.2, sway=.6); P("footbridge", 102, 4.0, 1.3); P("reeds_b", 111.2, 3.2, 1.15, sway=.6, flip=True); P("willow", 113.4, 10, 1.1, sway=.35)
# the old workings: wreck, eel traps, the hide
P("wreck", 119.2, 3.4, 1.25); P("reeds_c", 123.4, 5.2, 1.2, sway=.6); P("eeltraps", 127.4, 3.8, 1.35); P("reeds_a", 131.6, 6.0, 1.15, sway=.6, flip=True)
P("hide", 139.5, 8.0, 1.25); P("reeds_b", 134.6, 3.0, 1.1, sway=.6); P("fence", 144.0, 4.6, 1.1, Y=-.1, flip=True)
P("scrub", 151.5, 7.5, 1.35, sway=.2, flip=True); P("alder", 157.2, 5.0, 1.05, sway=.2, flip=True); P("reeds_a", 160.4, 3.0, 1.3, sway=.6); P("willow", 165.6, 6.0, 1.15, sway=.35); P("reeds_c", 168.5, 2.6, 1.2, sway=.6, flip=True); P("reeds_a", 174, 4.0, 1.3, sway=.6)
# foreground, big and dark and sparse
for X, z, n, s, f in ((-6, -3.2, "sedge_a", 1.25, 0), (11.5, -4.4, "sedge_b", 1.15, 1), (33.4, -3.6, "sedge_a", 1.35, 1), (51.5, -5.0, "sedge_b", 1.3, 0), (68, -3.4, "sedge_a", 1.2, 0), (87.5, -4.6, "sedge_b", 1.4, 1), (108, -3.4, "sedge_a", 1.3, 1), (125, -5.2, "sedge_b", 1.35, 0), (146.5, -3.6, "sedge_a", 1.4, 0), (163, -4.6, "sedge_b", 1.3, 1)):
    P(n, X, z, s, flip=bool(f), sway=.7, shadow=False, tint="#8d8a92", Y=.05)

grounds = [{"tex": "marsh/turf", "x0": -30, "x1": 6, "z0": 1.6, "z1": 9, "y": .10, "tile": 4, "edge": 1.6, "wet": .15},
           {"tex": "marsh/mud", "x0": -30, "x1": 22, "z0": -9, "z1": -1.7, "y": .10, "tile": 4.6, "edge": 1.4, "wet": .6},
           {"tex": "marsh/wetmud", "x0": 29, "x1": 74, "z0": -9, "z1": -2.4, "y": .08, "tile": 5, "edge": 1.8, "wet": .9},
           {"tex": "marsh/wetmud", "x0": 34, "x1": 60, "z0": 6.2, "z1": 13, "y": .07, "tile": 5, "edge": 1.8, "wet": .8},
           {"tex": "marsh/turf", "x0": 66, "x1": 90, "z0": 13, "z1": 26, "y": .16, "tile": 5, "edge": 2.4, "wet": .1},
           {"tex": "marsh/mud", "x0": 82, "x1": 132, "z0": -9, "z1": -2.0, "y": .10, "tile": 4.6, "edge": 1.7, "wet": .6},
           {"tex": "marsh/wetmud", "x0": 113, "x1": 148, "z0": 2.4, "z1": 12, "y": .06, "tile": 5, "edge": 2, "wet": .9},
           {"tex": "marsh/mud", "x0": 142, "x1": 200, "z0": -9, "z1": -1.8, "y": .10, "tile": 4.6, "edge": 1.7, "wet": .55},
           {"tex": "marsh/turf", "x0": 149, "x1": 200, "z0": 3.6, "z1": 12, "y": .12, "tile": 4.4, "edge": 1.8, "wet": .2}]
arches = [{"x": 25, "y": 5.6, "hw": 3.0, "hh": 2.2, "tag": "pier lamp"}, {"x": 78, "y": 6.2, "hw": 3.4, "hh": 3.2, "tag": "mill"},
          {"x": 102, "y": 2.3, "hw": 2.9, "hh": 1.9, "tag": "bridge"}, {"x": 139.5, "y": 2.4, "hw": 2.0, "hh": 1.8, "tag": "hide"}, {"x": 161.4, "y": 4.6, "hw": 2.4, "hh": 3.4, "tag": "two trees"}]
lamps = [{"x": 28.86, "y": 3.45, "z": 2.2, "r": 5.5, "warm": 1, "tag": "pier"}, {"x": 49.2, "y": 2.7, "z": 6.6, "r": 4.5, "warm": 1, "tag": "boathouse"},
         {"x": 78, "y": 7.1, "z": 13.0, "r": 5, "warm": 1, "tag": "mill"}, {"x": 102.6, "y": 6.75, "z": 3.4, "r": 6, "warm": 1, "tag": "bridge"},
         {"x": 139.4, "y": 5.95, "z": 6.6, "r": 4, "warm": 1, "tag": "hide"}, {"x": 74, "y": 5.4, "z": 142, "r": 14, "warm": 1, "tag": "church"}]
grounds = [g for g in grounds if have(g["tex"][6:])]
out = {"act": "marsh", "layers": sorted(L, key=lambda d: -d["z"]), "grounds": grounds, "arches": arches, "lamps": lamps}
p = os.path.join(R, "unity/Assets/Resources/Acts/marsh.json")
with open(p + ".tmp", "w") as f:
    f.write('{ "act": "marsh",\n "layers": [\n  ' + ",\n  ".join(json.dumps(d) for d in out["layers"]) + '],\n "grounds": [\n  ' + ",\n  ".join(json.dumps(d) for d in grounds) + '],\n "arches": [\n  ' + ",\n  ".join(json.dumps(d) for d in arches) + '],\n "lamps": [\n  ' + ",\n  ".join(json.dumps(d) for d in lamps) + "] }\n")
os.replace(p + ".tmp", p); print(len(L), "layers")
