#!/usr/bin/env python3
"""places.py: reads the skeleton that `roost dump` prints and chooses where birds sit.
  places.py nodes.txt cards.json out.json [oak_col.png]
Everything is in units from the foot of the trunk, y up. A place is the TOP of a real twig, never empty air."""
import sys, json, numpy as np, cv2
nodes, cards, out = sys.argv[1:4]; pic = sys.argv[4] if len(sys.argv) > 4 else None
rows = [l.split()[1:] for l in open(nodes) if l.startswith("N ")]
A = np.array([[float(v) for v in r] for r in rows]); par = A[:, 1].astype(int); P = A[:, 2:5]; R = A[:, 5]; br = A[:, 6].astype(int); order = A[:, 7].astype(int)
D = P - P[par]; L = np.linalg.norm(D, axis=1); ok = L > 1e-4; D[ok] /= L[ok][:, None]
flat = 1 - np.abs(D[:, 1])                                    # 1 = level twig
top = P[:, 1] + R * 0.9
rng = np.random.default_rng(1971)
C = json.load(open(cards)); oak = next(c for c in C if c["name"] == "oak")
seen = np.ones(len(P), bool); front = np.ones(len(P), bool)
if pic:
    im = cv2.imread(pic, cv2.IMREAD_UNCHANGED); h, w = im.shape[:2]; al = im[..., 3]
    u = ((P[:, 0] - oak["x"]) / oak["w"] * w).astype(int); v = ((1 - (P[:, 1] - oak["y"]) / oak["h"]) * h).astype(int)
    seen = (u > 2) & (u < w - 3) & (v > 2) & (v < h - 3); a2 = cv2.dilate(al, np.ones((3, 3), np.uint8)); s2 = seen.copy(); seen[s2] = a2[v[s2], u[s2]] > 70
    # is there open air just over it? a roost against the sky reads best
    sky = cv2.blur((al < 40).astype(np.float32), (41, 41)); air = np.zeros(len(P)); vv = np.clip(v - 34, 0, h - 1); air[s2] = sky[vv[s2], u[s2]]
else: air = np.full(len(P), .5)
# ---- roosts: about 60 places on boughs strong enough to be somebody's branch
def pick(cand, score, n, gap, taken=()):
    got = list(taken); res = []
    for i in cand[np.argsort(-score[cand])]:
        p = np.array([P[i, 0], top[i]])
        if all((p[0] - q[0]) ** 2 + ((p[1] - q[1]) * 1.15) ** 2 > gap * gap for q in got): got.append(p); res.append(i)
        if len(res) >= n: break
    return res
score = flat * 1.1 + air * .9 + np.clip(P[:, 2], -2, 2.5) * .12 + rng.random(len(P)) * .55 - np.abs(np.log(np.clip(R, .012, 1) / .045)) * .28
good = np.where(seen & (R > .022) & (R < .19) & (flat > .32) & (P[:, 1] > 3.0) & ok)[0]
hi = np.where(seen & (P[:, 1] > np.quantile(P[:, 1], .93)) & (R > .012) & (R < .06) & ok)[0]
lead = pick(hi, P[:, 1] * .8 + flat * .9 + air * .6 + rng.random(len(P)) * .3, 5, 1.75)
tl = [np.array([P[i, 0], top[i]]) for i in lead]
gap = 1.62
while True:
    roost = pick(good, score, 66, gap, tl)
    if len(roost) >= 62 or gap < .9: break
    gap -= .04
# ---- everywhere: blue noise over every twig, best seen first
tw = np.where(seen & (R > .0105) & (R < .16) & (P[:, 1] > 2.6) & ok & (flat > .10))[0]
pts, zs, bs = [], [], []
for lap, g in enumerate((.42, .30, .215, .155, .11)):
    cell = {}
    for q in pts: cell.setdefault((int(q[0] // g), int(q[1] // g)), []).append(q)
    for i in rng.permutation(tw):
        x = P[i, 0] - D[i, 0] * L[i] * rng.random() * .8; y = np.interp(0, [0, 1], [0, 0]) + top[i] - D[i, 1] * L[i] * .4 * rng.random(); k = (int(x // g), int(y // g))
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < g * g for a in (-1, 0, 1) for b in (-1, 0, 1) for q in cell.get((k[0] + a, k[1] + b), ())): continue
        q = (x, y); cell.setdefault(k, []).append(q); pts.append(q); zs.append(-.09 if P[i, 2] > -.7 or rng.random() < .35 else .10); bs.append(int(br[i]))
        if len(pts) >= 8200: break
    if len(pts) >= 8200: break
pts = np.array(pts); zs = np.array(zs); bs = np.array(bs)
# the very first birds: together, on one bough out in the light, then the boughs round it
c0 = np.array([P[lead[0], 0], top[lead[0]]]) if lead else np.array([4., 13.]); d = np.linalg.norm((pts - c0) * [1, 1.5], axis=1); first = np.argsort(d)[:14]; second = [i for i in np.argsort(d)[14:260] if rng.random() < .4][:80]
rest = [i for i in range(len(pts)) if i not in set(first) | set(second)]; o = np.array(list(first) + list(second) + rest); pts, zs, bs = pts[o], zs[o], bs[o]
f = lambda a: [round(float(v), 3) for v in a]
# low places: bench back (2), lantern bail, sign, a root, the notebook, the swing seat
fx = [-5.35, -3.65, 1.95, 0.72, 3.15, -1.6, 5.75]; fy = [2.08, 2.05, 1.88, 2.92, 1.12, 0.52, 1.30]
json.dump({"cards": C, "ax": f(P[roost, 0]), "ay": f(top[roost]), "az": [-.10] * len(roost), "ab": [int(b) for b in br[roost]], "fx": fx, "fy": fy,
           "lx": f(P[lead, 0]), "ly": f(top[lead]), "px": f(pts[:, 0]), "py": f(pts[:, 1]), "pz": f(zs), "pb": [int(b) for b in bs]}, open(out, "w"), separators=(",", ":"))
print("roosts", len(roost), "gap", round(gap, 2), "leaders", len(lead), "perches", len(pts), "nodes", len(P), "tallest", P[:, 1].max(), "x", P[:, 0].min(), P[:, 0].max())
