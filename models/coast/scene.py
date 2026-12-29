#!/usr/bin/env python3
"""scene.py out.png act t vh x[,x..] [width] : a whole act without Unity, lit and fogged like the game (models/preview/gamelook.py),
clouds blended soft. One picture per x, stacked."""
import json, math, os, sys
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "models/preview"))
import gamelook as G
_c = {}
def card(n):
    if n not in _c: _c[n] = G.load(n) if os.path.exists(G.C + n + "_col.png") else None
    return _c[n]
def insts(d, width):
    o = []
    for l in d["layers"]:
        n = max(1, l.get("repeat", 0)); st = max(.5, l["w"] + l.get("gap", 0)); a, b = 0, n
        if n > 1 and l["z"] > 90:
            half = 74 * (1 + l["z"] / 108)
            while l["x"] + a * st > -half and a > -40: a -= 1
            while l["x"] + b * st < width + half and b < 60: b += 1
        r = np.random.default_rng(int(abs(l["x"]) * 31 + l["z"] * 7 + 99))
        for i in range(a, b): o.append((l["z"], l["x"] + i * st + (r.random() - .5) * l.get("jitter", 0), l, bool(l["flip"]) ^ bool(i & 1)))
    return sorted(o, key=lambda q: -q[0])
def view(act, t, vh, cx, W=1600):
    H = W * 9 // 16; L = G.at(act.capitalize(), t); d = json.load(open(G.R + f"Resources/Acts/{act}.json")); dist = vh * 1.866; ppu = H / vh; ey = vh * .5 - min(2.2, vh * .12); hz = H * .5
    y = np.arange(H, dtype=np.float32); up = np.clip((hz - y) / H * 1.1, 0, 1)[:, None]; q = np.where(up < .22, L["Hor"] * (1 - up / .22) + L["Mid"] * up / .22, L["Mid"] * (1 - (up - .22) / .78) + L["Zen"] * (up - .22) / .78); img = q[:, None, :].repeat(W, 1).astype(np.float32)
    S = G.sun(L); sx, sy = W / 2 + S[0] / S[2] * dist * ppu, hz - S[1] / S[2] * dist * ppu; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - sx, yy - sy) / H; img += L["Sun"] * (np.exp(-(r / .028) ** 2) * 1.2 + np.exp(-r * 7) * .22)[..., None]
    I = insts(d, max(l["x"] for l in d["layers"]))
    def draw(dst, z, x, l, fl):
        c3 = card(l["card"]); 
        if c3 is None or dist + z < .5: return
        s = ppu * dist / (dist + z); w = l["w"] * s; c, m, e = c3; h = w * c.shape[0] / c.shape[1]; X0 = W / 2 + (x - cx) * s - w / 2; Y1 = hz - (l["y"] - ey) * s; Y0 = Y1 - h
        a0, a1, b0, b1 = max(0, int(X0)), min(W, int(X0 + w) + 1), max(0, int(Y0)), min(H, int(Y1) + 1)
        if a1 <= a0 or b1 <= b0 or w < 2: return
        k = c.shape[1] / w; mp = np.meshgrid((np.arange(a0, a1) + .5 - X0) * k - .5, (np.arange(b0, b1) + .5 - Y0) * k - .5); mx = c.shape[1] - 1 - mp[0] if fl else mp[0]; lv = max(0, int(math.floor(math.log2(max(k, 1)))))
        def smp(q): 
            q2 = cv2.resize(q, (max(1, q.shape[1] >> lv), max(1, q.shape[0] >> lv)), interpolation=cv2.INTER_AREA) if lv else q; f = q2.shape[1] / q.shape[1]; return cv2.remap(q2, (mx * f).astype(np.float32), (mp[1] * f).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        C, M, E = smp(c), smp(m), smp(e); al = np.clip(C[..., 3], 0, 1); C = np.dstack([np.clip(C[..., :3] / np.maximum(al, .02)[..., None] if False else C[..., :3], 0, 1), al]); tint = G.lin(np.array([int(l["tint"][i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
        if z < -.5: tint = tint * .72
        o = G.shade(C, M, E, L, z, fl, fog=False, tint=tint); wy = np.maximum(ey + (hz - np.arange(b0, b1)) / s, 0); f = 1 - np.exp(-max(0, z - L["FogStart"]) * L["FogDens"] * (.32 + .95 * np.exp(-wy * L.get("FogFall", .05))) * .92); f = np.minimum(f, L["FogMax"])[:, None, None]; o = o * (1 - f) + L["Fog"] * f
        A = al if l["tag"] == "cloud" or z < -.5 else np.clip((al - .42) * max(1.25, 1.4 * k) + .5, 0, 1) if k < 1 else np.clip((al - .42) * 1.6 + .5, 0, 1); dst[b0:b1, a0:a1] = dst[b0:b1, a0:a1] * (1 - A[..., None]) + o * A[..., None]
    wl = lambda z: hz + ey * ppu * dist / (dist + z)
    def water(img, za, zb):
        a, b = int(max(hz, wl(zb))), int(min(H, wl(za)))
        if b <= a: return
        rng = np.random.default_rng(int(abs(za) * 10) + 5)
        for r_ in range(a, b):
            z = dist * ey * ppu / max(r_ - hz, 1e-3) - dist; m = int(np.clip(2 * wl(zb) - r_, 0, H - 1)); fr = .75 - .5 * (r_ - hz) / (H - hz); sh = int(rng.normal(0, 1.5 + 3 * (r_ - hz) / H)); img[r_] = np.roll(img[m], sh, 0) * fr * .85 + L["Water"] * (1 - fr) * .8 + L["Hor"] * .05
    cuts = sorted({z for z, *_ in I if z > 0 and True}, reverse=True); prev = 4000.
    for z, x, l, fl in I:
        if z > 0 and z != prev: water(img, z, prev); ground(img, d, L, cx, ey, ppu, dist, hz, W, H, z, prev); prev = z
        if z <= 0 and prev > 0: water(img, -dist + .6, prev); ground(img, d, L, cx, ey, ppu, dist, hz, W, H, -dist, prev); prev = -1
        draw(img, z, x, l, fl)
    b = cv2.GaussianBlur(np.maximum(img - 1, 0), (0, 0), W / 90); return (G.aces(img + b * .6, L["Exposure"])[..., ::-1] * 255).astype(np.uint8)
def ground(img, d, L, cx, ey, ppu, dist, hz, W, H, za, zb):
    for g in d["grounds"]:
        q = card(g["tex"])
        if q is None: continue
        c = G.lin(q[0][..., :3]); N = c.shape[0]
        for r_ in range(int(hz) + 1, H):
            s = (r_ - hz) / max(ey - g["y"], 1e-3); z = ppu * dist / s - dist
            if not za <= z < zb: continue
            if not g["z0"] <= z <= g["z1"]: continue
            wx = cx + (np.arange(W) - W / 2) / s; e = np.minimum(np.minimum(wx - g["x0"], g["x1"] - wx), min(z - g["z0"], g["z1"] - z)) / max(g["edge"], .01); iu, iv = ((wx / g["tile"]) % 1 * N).astype(int) % N, int((z / g["tile"]) % 1 * N) % N; a = np.clip(e * 2, 0, 1)[:, None]; img[r_] = img[r_] * (1 - a) + c[iv, iu] * (L["AmbTop"] * 1.1 + L["Sun"] * .12) * a
if __name__ == "__main__":
    out, act, t, vh, xs = sys.argv[1:6]; W = int(sys.argv[6]) if len(sys.argv) > 6 else 1600; cv2.imwrite(out, np.concatenate([view(act, float(t), float(vh), float(x), W) for x in xs.split(",")], 0)); print(out)
