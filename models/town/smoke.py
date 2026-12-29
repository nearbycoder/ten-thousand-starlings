#!/usr/bin/env python3
"""smoke.py : paints the two smokes of the town, cards town/smoke_mill (a stack's plume) and town/smoke_house (one fire, one pot).
Both leave the picture's foot 12 % in from the left and drift right; compose.py stands them on their chimneys with tag "smoke"."""
import os, sys, numpy as np, cv2
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "../../tools")); import cards
def noise(R, h, w, cell, o=4):
    q = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for i in range(o): n = max(2, int(np.ceil(h / cell * 2 ** i)) + 2), max(2, int(np.ceil(w / cell * 2 ** i)) + 2); q += a * cv2.resize(R.uniform(-1, 1, n).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .52
    return q / t
def smoke(name, W, H, lean, r0, r1, thick, seed, stroke, count, wild=.42, soft=0):
    """Round puffs thrown along a bent path, each larger and thinner than the last; their height gives the light its form."""
    R = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W].astype(np.float32); hh = np.full((H, W), -1e3, np.float32); clear = np.ones((H, W), np.float32); wx, wy = noise(R, H, W, W * .07, 3) * W, noise(R, H, W, W * .07, 3) * W
    for s in np.sort(R.uniform(0, 1, count) ** 1.7)[::-1]:
        r = (r0 + (r1 - r0) * s ** .8) * W; q = r * R.uniform(.38, .72); g = R.normal(0, wild, 2) * r
        cx = (.12 + lean * s ** 1.35 + .02 * np.sin(s * 8 + seed) * s) * W + g[0]; cy = H * (1 - .96 * s ** .92) + g[1] * .8; m = int(q * 1.5) + 4
        x0, x1, y0, y1 = max(0, int(cx) - m), min(W, int(cx) + m), max(0, int(cy) - m), min(H, int(cy) + m)
        if x1 <= x0 or y1 <= y0: continue
        X, Y, w = x[y0:y1, x0:x1], y[y0:y1, x0:x1], .075 * min(1, q / (.05 * W)) ** 1.5; d = np.hypot(X + wx[y0:y1, x0:x1] * w - cx, Y + wy[y0:y1, x0:x1] * w - cy) / q
        z = q * np.sqrt(np.clip(1 - d * d, 0, 1)) + R.uniform(-.3, .3) * r; o = d < 1; hh[y0:y1, x0:x1] = np.where(o, np.maximum(hh[y0:y1, x0:x1], z), hh[y0:y1, x0:x1])
        clear[y0:y1, x0:x1] *= 1 - np.exp(-2.2 * d ** 2.4) * (.62 * (1 - s) ** .8 + .06)
    a = 1 - clear; a = cards.blur(a, soft * W) if soft else a; hh = np.where(hh < -900, 0, hh); h = cards.blur(hh, W / 190); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx * .7, gy * .7, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); up = cards.blur(np.clip(.48 + .55 * n[..., 1] - .30 * n[..., 0], 0, 1), 1.5)[..., None]
    col = np.array((.150, .122, .155), np.float32) * (1 - up) + np.array((.62, .53, .55), np.float32) * up; far = cards.sst(.1, 1, 1 - y / H)[..., None]; col = col * (.72 + .28 * far) * (1 - .35 * far) + .35 * far * np.array((.40, .345, .385), np.float32)
    p, hgt, _ = cards.paint(np.clip(col, 0, 1), np.ones_like(a), n, seed, stroke, .9)
    edge = cards.sst(0, .05, x / W) * cards.sst(0, .10, 1 - x / W) * cards.sst(0, .10, y / H); a = cards.sst(.03, .97, a) * thick * edge; b = os.path.join(cards.CARDS, "town", name); f = cards.blur(np.where(a > .02, 1., 0.).astype(np.float32), 2)
    cards.put(b + "_col.png", np.dstack([p, np.clip(a, 0, 1)])); cards.put(b + "_nrm.png", np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.full_like(a, .96), .5 + .5 * up[..., 0]]))
    cards.put(b + "_ext.png", cv2.resize(np.dstack([np.zeros_like(a), np.full_like(a, .5), np.full_like(a, .5)]), (W // 2, H // 2), interpolation=cv2.INTER_AREA)); print(name, W, H, float(a.max()))
smoke("smoke_mill", 1024, 768, .66, .016, .150, .86, 4, 1.4, 620)
smoke("smoke_house", 384, 640, .46, .040, .270, .50, 9, .9, 420, .22, .022)
