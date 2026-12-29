#!/usr/bin/env python3
"""clump.py : makes the crossing's reed bed thin out and sink toward both ends (once, on the finished card), so a row of them reads
as clumps standing in water and never as a fence. The card carries a mark so it is not done twice."""
import json, os, sys
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); B = os.path.join(ROOT, "unity/Assets/Resources/Cards/crossing/reeds"); J = os.path.join(ROOT, "build/cards/crossing/reeds.json")
c = cv2.imread(B + "_col.png", -1); H, W = c.shape[:2]; r = np.random.default_rng(4)
if (c[int(H * .3):, :6, 3] > 100).mean() < .05: sys.exit("already clumped")
x = np.linspace(-1, 1, W, dtype=np.float32); lump = np.interp(x, np.linspace(-1, 1, 15), r.uniform(-1, 1, 15)); fine = np.interp(x, np.linspace(-1, 1, 160), r.uniform(-1, 1, 160))
tall = np.clip((1 - np.abs(x) ** 2.4) ** .7 * (.92 + .16 * lump) + .06 * fine, .02, 1.); foot = np.clip((np.abs(x) - .80) / .2 + .25 * fine, 0, 1)
for q in ("_col", "_nrm", "_ext"):
    a = cv2.imread(B + q + ".png", -1); h, w = a.shape[:2]; t = cv2.resize(tall[None], (w, 1))[0]; f = cv2.resize(foot[None], (w, 1))[0]; yy = np.arange(h, dtype=np.float32)[:, None]; up = (h - 1 - yy) / t[None]        # shorter blades, same roots
    o = cv2.remap(a, np.broadcast_to(np.arange(w, dtype=np.float32), (h, w)).copy(), (h - 1 - up).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT if q == "_col" else cv2.BORDER_REPLICATE)
    if q == "_col":
        k = np.where(up < h, 1., 0.); rgb = cv2.remap(a[..., :3], np.broadcast_to(np.arange(w, dtype=np.float32), (h, w)).copy(), np.maximum(h - 1 - up, 0).astype(np.float32), cv2.INTER_LINEAR); o[..., :3] = rgb; o[..., 3] = (o[..., 3] * k * (1 - f[None] ** 2)).astype(np.uint8)
    cv2.imwrite(B + q + ".png", o)
print("clumped")
