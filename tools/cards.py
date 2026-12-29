#!/usr/bin/env python3
"""cards.py: bloodshot renders in, relightable painted cards out.

  cards.py card <act>/<name> --paint AOVDIR [--mask AOVDIR] [--lit AOVDIR] [--size 1024] [options]
  cards.py ground <act>/<name> --paint AOVDIR [--mask AOVDIR] [--size 512]
  cards.py scene <act> [--vh 9,20,58] [--x 20,60] [--out picture.png]
  cards.py sheet out.png <act>/<name> ...      lit previews side by side

AOVDIR is a BLOODSHOT_AOV_DIR holding *_albedo.exr, *_diffuse.exr, *_normal.exr, *_depth.exr, *_roughness.exr.
The mask pass is the same view with every material flat: albedo = (light emitted, translucency, 1).
Run with ~/idle8/tts-work/py/.venv/bin/python. See models/lib/README.md.
"""
import argparse, glob, json, math, os, sys
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "unity/Assets/Resources/Cards")
ACTS = os.path.join(ROOT, "unity/Assets/Resources/Acts")
PREV = os.path.join(ROOT, "build/cards")
cv2.setNumThreads(4)

# ---------------------------------------------------------------- reading

def exr(path):
    import OpenEXR
    ch = OpenEXR.File(path).channels()
    if "RGBA" in ch: a = ch["RGBA"].pixels
    elif "RGB" in ch: a = ch["RGB"].pixels
    else: a = np.dstack([ch[c].pixels for c in "RGB" if c in ch] or [next(iter(ch.values())).pixels])
    a = np.nan_to_num(np.asarray(a, np.float32), posinf=0, neginf=0)
    return a[..., :3] if a.ndim == 3 else a[..., None].repeat(3, 2)

def aov(folder, name, need=False):
    if folder is None: return None
    if os.path.isfile(folder) and name == "beauty": return exr(folder)
    hits = sorted(glob.glob(os.path.join(folder, f"*_{name}.exr")) + glob.glob(os.path.join(folder, f"{name}.exr")), key=os.path.getmtime)
    if not hits:
        if need: sys.exit(f"cards.py: no {name} EXR in {folder}")
        return None
    return exr(hits[-1])

def lum(a): return a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055).astype(np.float32)
def linear(x): return np.where(x <= .04045, x / 12.92, np.power((x + .055) / 1.055, 2.4)).astype(np.float32)
def blur(a, s, wrap=False): return cv2.GaussianBlur(a, (0, 0), max(s, .05), borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT_101)
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def bleed(rgb, a, steps=9):
    """Pull colour out under the transparent pixels (push and pull pyramid)."""
    lv = [(rgb * a[..., None], a)]
    while min(lv[-1][1].shape) > 2 and len(lv) < steps:
        c, w = lv[-1]
        lv.append((cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(w, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)))
    c, w = lv[-1]
    out = c / np.maximum(w, 1e-4)[..., None]
    m = w.sum()
    if m > 0: out = np.where((w < 1e-4)[..., None], (c.sum((0, 1)) / m), out)
    for c, w in reversed(lv[:-1]):
        up = cv2.resize(out, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR)
        k = np.clip(w, 0, 1)[..., None]
        out = np.where(k > 1e-3, (c / np.maximum(w, 1e-3)[..., None]) * k + up * (1 - k), up)
    return out.astype(np.float32)

# ---------------------------------------------------------------- the painter

_bank = {}
def brush(w, l, ai, var, n_ang=32):
    """A loaded bristle brush: soft ragged ends, streaks along its length, a ridge of paint at the sides."""
    key = (w, l, ai, var)
    if key in _bank: return _bank[key]
    r = np.random.default_rng(1000 * var + 7 * w + l)
    half = int(math.ceil(math.hypot(w, l) / 2)) + 2
    y, x = np.mgrid[-half:half + 1, -half:half + 1].astype(np.float32)
    t = math.pi * ai / n_ang
    u = x * math.cos(t) + y * math.sin(t); v = -x * math.sin(t) + y * math.cos(t)
    v = v + (r.uniform(-.5, .5) * w * .5) * (u / (l * .5)) ** 2
    nb = max(5, int(w * 1.6))
    streak = np.convolve(r.uniform(0, 1, nb + 8), [.25, .5, .25], "same")[4:4 + nb]
    ends = r.uniform(.55, 1.0, nb)
    q = np.clip((v / w + .5) * (nb - 1), 0, nb - 1.001); qi = q.astype(int); qf = q - qi
    st = streak[qi] * (1 - qf) + streak[np.minimum(qi + 1, nb - 1)] * qf
    en = ends[qi] * (1 - qf) + ends[np.minimum(qi + 1, nb - 1)] * qf
    side = np.clip((w * .5 - np.abs(v)) / max(w * .16, .8), 0, 1)
    cap = np.clip((l * .5 * en - np.abs(u)) / max(l * .10, 1.), 0, 1)
    m = side * cap
    dry = np.clip(1.15 - .5 * (u / l + .5) * (1.4 - st), 0, 1)
    m = (m * dry).astype(np.float32)
    ridge = np.exp(-((np.abs(v) - w * .40) / max(w * .13, .7)) ** 2)
    h = (m * (.35 + .75 * st + .55 * ridge) * (.8 + .4 * (u / l + .5))).astype(np.float32)
    _bank[key] = (m, h, half)
    return _bank[key]

def flow(ref, nrm, hint=None, wrap=False):
    """Direction each stroke wants to go: along edges in colour and form, falling back to the turn of the surface."""
    g = cv2.cvtColor(srgb(ref), cv2.COLOR_RGB2GRAY) if ref.ndim == 3 else ref
    chans = [(g, 1.0), (nrm[..., 0] * .5, .8), (nrm[..., 1] * .5, .8)]
    E = F = G = 0
    for c, w in chans:
        c = blur(c, 1.0)
        gx = cv2.Sobel(c, cv2.CV_32F, 1, 0, ksize=3) * w; gy = cv2.Sobel(c, cv2.CV_32F, 0, 1, ksize=3) * w
        E = E + gx * gx; F = F + gx * gy; G = G + gy * gy
    s1, s2 = 2.2, 9.0
    def ten(s): return blur(E, s), blur(F, s), blur(G, s)
    e1, f1, g1 = ten(s1); e2, f2, g2 = ten(s2)
    e = e1 + .35 * e2 + 1e-7; f = f1 + .35 * f2; g_ = g1 + .35 * g2
    ang = .5 * np.arctan2(2 * f, e - g_) + math.pi / 2          # along the edge
    coh = np.sqrt((e - g_) ** 2 + 4 * f * f) / (e + g_ + 1e-6)
    return ang.astype(np.float32), coh.astype(np.float32)

def kuwahara(img, r=3):
    """Generalised Kuwahara with eight soft sectors: flat, edge-true patches of paint."""
    n = 8; y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    rad = np.hypot(x, y); th = np.arctan2(y, x); base = np.exp(-(rad / (r * .55)) ** 2 / 2) * (rad <= r + .3)
    num = 0; den = 0
    sq = img * img
    for k in range(n):
        d = np.angle(np.exp(1j * (th - 2 * math.pi * k / n)))
        w = base * np.exp(-(d / .42) ** 2 / 2); w[r, r] = base[r, r] * .3; w = (w / w.sum()).astype(np.float32)
        m = cv2.filter2D(img, -1, w, borderType=cv2.BORDER_REFLECT_101)
        v = np.maximum(cv2.filter2D(sq, -1, w, borderType=cv2.BORDER_REFLECT_101) - m * m, 0).sum(2)
        a = 1 / (1 + np.power(np.sqrt(v) * 60, 6)); a = a[..., None] + 1e-9
        num = num + m * a; den = den + a
    return (num / den).astype(np.float32)

def paint(ref, alpha, nrm, seed=1, stroke=1.0, detail=1.0, wrap=False, angle=None, jitter=1.0):
    """Lay the picture down again in strokes. Returns colour (sRGB space floats) and the relief of the paint."""
    H, W = alpha.shape
    src = srgb(ref)
    k = kuwahara(src, 3)
    ang, coh = flow(ref, nrm)
    if angle is not None:
        wa = np.clip(1.15 - coh * 1.3, 0, 1)
        z = np.exp(2j * ang) * (1 - wa) + np.exp(2j * angle) * wa; ang = (np.angle(z) / 2).astype(np.float32)
    rng = np.random.default_rng(seed)
    canvas = np.clip(blur(k, 2.0) * .5 + k * .5, 0, 1); hgt = np.zeros((H, W), np.float32)
    n_ang = 32
    layers = [(9, 34, 6.5, .92, .30), (6, 22, 4.6, .90, .16), (3, 12, 3.2, .85, .085)]
    solid = blur(alpha, 1.0)
    for li, (bw, bl, sp, op, sig) in enumerate(layers):
        bw = max(2, bw * stroke); bl = max(5, bl * stroke); sp = max(2.2, sp * stroke)
        if li == 2: bw, bl, sp = max(2, 3 * min(stroke, 1.3)), max(6, 12 * min(stroke, 1.3)), max(2.4, 3.0 * min(stroke, 1.3) / max(detail, .3))
        gy, gx = np.mgrid[sp / 2:H:sp, sp / 2:W:sp]
        py = np.clip(gy.ravel() + rng.uniform(-.5, .5, gy.size) * sp, 0, H - 1).astype(int)
        px = np.clip(gx.ravel() + rng.uniform(-.5, .5, gx.size) * sp, 0, W - 1).astype(int)
        keep = solid[py, px] > .35
        if li > 0:
            err = blur(np.abs(canvas - k).sum(2), 1.0)
            keep &= (err[py, px] > (.030 if li == 1 else .034) / max(detail, .3)) | (rng.uniform(0, 1, py.size) < (.30 if li == 1 else .05))
        py, px = py[keep], px[keep]
        o = rng.permutation(py.size); py, px = py[o], px[o]
        cc = coh[py, px]; aa = ang[py, px] + rng.normal(0, 1, py.size) * (.32 - .24 * np.clip(cc, 0, 1)) * jitter
        ai = np.round((aa % math.pi) / math.pi * n_ang).astype(int) % n_ang
        col = k[py, px]
        jv = rng.normal(0, .017 * jitter, py.size); jc = rng.normal(0, .008 * jitter, (py.size, 3))
        col = np.clip(col * (1 + jv[:, None] * 1.6) + jv[:, None] * .5 + jc, 0, 1).astype(np.float32)
        lv = rng.integers(0, 3, py.size); vv = rng.integers(0, 6, py.size)
        ls = [int(bl * f) for f in (.7, 1., 1.35)]; iw = int(round(bw)); inv = 1 / (2 * sig * sig)
        for i in range(py.size):
            m, h, hf = brush(iw, ls[lv[i]], int(ai[i]), int(vv[i]))
            y0, x0 = py[i] - hf, px[i] - hf; y1, x1 = y0 + 2 * hf + 1, x0 + 2 * hf + 1
            a0, b0 = max(0, -y0), max(0, -x0); a1, b1 = 2 * hf + 1 - max(0, y1 - H), 2 * hf + 1 - max(0, x1 - W)
            ys, xs = slice(y0 + a0, y0 + a1), slice(x0 + b0, x0 + b1)
            mm = m[a0:a1, b0:b1]; c = col[i]
            d = k[ys, xs] - c
            w = mm * np.exp(-(d[..., 0] ** 2 + d[..., 1] ** 2 + d[..., 2] ** 2) * inv) * op
            cv = canvas[ys, xs]; cv += (c - cv) * w[..., None]
            hh = hgt[ys, xs]; hh += (h[a0:a1, b0:b1] * (.6 + .25 * bw / 9) - hh * .85) * w
    # keep the small sharp truths (windows, rails, eyes)
    fine = src - blur(src, 1.6)
    canvas = np.clip(canvas + fine * .42 * detail, 0, 1)
    return canvas, hgt, ang

def lic(noise, ang, n=9, step=1.2):
    """Drag noise along the flow: bristle marks."""
    H, W = ang.shape; gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    c, s = np.cos(ang), np.sin(ang); acc = noise.copy(); tot = 1.
    for sg in (1, -1):
        x, y = gx.copy(), gy.copy(); pc, ps = c * sg, s * sg
        for i in range(n):
            x += pc * step; y += ps * step
            cc = cv2.remap(c, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT_101); ss = cv2.remap(s, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT_101)
            fl = np.sign(cc * pc + ss * ps + 1e-6); pc, ps = cc * fl, ss * fl
            w = 1 - i / (n + 1); acc += w * cv2.remap(noise, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); tot += w
    return acc / tot

# ---------------------------------------------------------------- cards

def unmix(alb, dif, alpha):
    """Where two pieces share a pixel bloodshot writes white into the albedo pass and leaves the colour in the diffuse pass.
    Borrow the light from the neighbours and take the true colour back out. Without this every joint is a white line."""
    mix = (alb.min(2) > .96) & (alpha > 0)
    if not mix.any() or dif is None: return alb
    ok = ((~mix) & (alpha > .5) & (alb.max(2) > .004)).astype(np.float32)
    irr = np.clip(dif / np.maximum(alb, .004), 0, 4) if ok.sum() > 50 else None
    if irr is None: L = np.full_like(dif, max(np.percentile(dif[mix], 99.5), .2))
    else: L = np.maximum(blur(bleed(irr, ok), 1.5), .12 * np.percentile(lum(irr[ok > 0]), 95))
    return np.where(mix[..., None], np.clip(dif / L, 0, .95), alb)

def load_views(a):
    alb = aov(a.paint, "albedo", True); dif = aov(a.paint, "diffuse"); nrm = aov(a.paint, "normal", True)
    dep = aov(a.paint, "depth", True)[..., 0]; rgh = aov(a.paint, "roughness")
    H, W = dep.shape
    mk = aov(a.mask, "albedo") if a.mask else None
    if mk is not None:
        solid = np.clip(mk[..., 2], 0, 1)
        # a miss reads as background; the mask pass has blue = 1 on every surface and red, green free
        miss = dep_miss(aov(a.mask, "depth")[..., 0] if aov(a.mask, "depth") is not None else dep)
        nm = aov(a.mask, "normal")
        cover = 1 - miss
        solid = np.where(miss > .5, 0, solid)
        emit, tran = np.clip(mk[..., 0], 0, 1) * cover, np.clip(mk[..., 1], 0, 1) * cover
        alpha = cover
        if mk[miss > .5].size and mk[miss > .5].max() < .02: alpha = np.clip(mk[..., 2], 0, 1)
        md = aov(a.mask, "diffuse")
        if md is not None and md[..., 2].max() > .05:           # lit mask pass: blue is white, so the ratio is exact even at joints
            q = md / np.maximum(md[..., 2:3], .02) * np.array([1.12, 1.08, 1], np.float32); hit = (md[..., 2] > .02) & (cover > .5)
            emit, tran = [np.where(hit, np.clip(sst(.02, .98, q[..., i]) if i == 0 else q[..., i], 0, 1), 0).astype(np.float32) for i in (0, 1)]
        else:                                                    # joints read as white here too: take the neighbour's word
            bad = (mk.min(2) > .96) & (cover > .5)
            if bad.any():
                f = bleed(np.dstack([emit, tran, tran]), ((cover > .5) & ~bad).astype(np.float32)); emit = np.where(bad, f[..., 0], emit); tran = np.where(bad, f[..., 1], tran)
    else:
        alpha = 1 - dep_miss(dep); emit = tran = np.zeros((H, W), np.float32)
    if a.lit:
        l = aov(a.lit, "beauty")
        if l is None: l = aov(a.lit, "diffuse", True) * alb
        emit = np.maximum(emit, np.clip(lum(l) / max(a.litmax, 1e-3), 0, 1) * alpha)
    alb = unmix(alb, dif, alpha)
    return alb, dif, nrm, dep, rgh, alpha.astype(np.float32), emit.astype(np.float32), tran.astype(np.float32)

def dep_miss(d):
    """1 where the ray hit nothing. Bloodshot writes 0, a constant, or a huge number for a miss."""
    m = (d <= 1e-4) | (d > 5.9e4) | ~np.isfinite(d)
    c = np.stack([d[0, 0], d[0, -1]]);
    if not m.any() and abs(c[0] - c[1]) < 1e-3 and c[0] <= 1.0 + 1e-3: m = np.abs(d - c[0]) < 1e-3
    return m.astype(np.float32)

def finish(alb, dif, nrm, dep, rgh, alpha, emit, tran, a, ground=False):
    A3 = alpha[..., None]
    op = alpha > .5
    n = nrm / np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-5)
    n = np.where(n[..., 2:3] < 0, -n, n)                         # thin things seen from behind
    n = np.where(A3 > .02, n, np.array([0, 0, 1], np.float32))
    n[..., 2] = np.maximum(n[..., 2], .02)
    if dif is not None:
        dif = dif / np.maximum(alb, .006)                        # bloodshot's diffuse pass already holds the base colour
        L = lum(dif); ref = np.percentile(L[op], 97) if op.any() else 1.
        ao = np.clip(L / max(ref, 1e-4), 0, 1)
        ao = np.where(op, ao, 1); ao = cv2.bilateralFilter(ao.astype(np.float32), 7, .12, 3)
        tint = bleed(np.clip(dif / np.maximum(L, 1e-4)[..., None], .7, 1.4), alpha * (L > 1e-3)); tint = blur(tint, 3)
    else: ao = np.ones_like(alpha); tint = np.ones_like(alb)
    ao = np.where(emit > .4, 1, ao)
    # soft even sky, a little cool above and warm below, and the dark places kept coloured rather than black
    up = n[..., 1]
    sky = 1 + up[..., None] * .10 * np.array([.7, 1., 1.35], np.float32)
    occ = (.16 + .84 * ao ** 1.1)[..., None]; occ = occ ** np.array([1.06, 1.0, .93], np.float32)
    col = bleed(alb * tint ** .6, alpha) * occ * sky
    col = np.where((emit > .4)[..., None], bleed(alb, alpha), col) * a.gain
    if a.sat != 1: g = lum(col)[..., None]; col = np.maximum(g + (col - g) * a.sat, 0)
    r = rgh[..., 0] if rgh is not None else np.full_like(alpha, .7)
    r = np.clip(bleed(np.dstack([r, r, r]), alpha)[..., 0], .04, 1)
    ang0 = None if a.angle is None else np.full(alpha.shape, math.radians(-a.angle), np.float32)
    pc, hgt, ang = paint(np.clip(col, 0, 1), alpha, n, a.seed, a.stroke, a.detail, angle=ang0, jitter=a.jitter)
    rng = np.random.default_rng(a.seed + 5)
    bristle = lic(blur(rng.normal(0, 1, alpha.shape).astype(np.float32), .7), ang, 10)
    bristle = bristle / (bristle.std() + 1e-6)
    pc = np.clip(pc * (1 + .022 * bristle[..., None]), 0, 1)
    # ragged edge: the silhouette is dragged about by the same bristles; thin things only wobble
    if not ground:
        gx, gy = np.meshgrid(np.arange(alpha.shape[1], dtype=np.float32), np.arange(alpha.shape[0], dtype=np.float32))
        slow = blur(rng.normal(0, 1, alpha.shape).astype(np.float32), 4); slow /= slow.std() + 1e-6
        d = (bristle * .75 + slow * .7) * a.ragged
        ex, ey = cv2.Sobel(blur(alpha, 1.5), cv2.CV_32F, 1, 0), cv2.Sobel(blur(alpha, 1.5), cv2.CV_32F, 0, 1)
        q = np.sqrt(ex * ex + ey * ey) + 1e-4
        al = cv2.remap(alpha, gx + ex / q * d, gy + ey / q * d, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        thick = sst(.55, .95, blur(alpha, 3.0)); al = al * thick + (alpha * .7 + al * .3) * (1 - thick)
        al = np.where(emit > .4, alpha, al); alpha = np.clip((al - .5) * 1.25 + .5, 0, 1).astype(np.float32)
    # relief of the paint onto the form
    h = hgt * 1.0 + bristle * .055
    sx, sy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    k = 1.7 * a.relief; ns = np.dstack([blur(n[..., i], .8) for i in range(3)])
    nx, ny, nz = ns[..., 0] - sx * k, ns[..., 1] + sy * k, ns[..., 2]
    q = 1 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6)
    nn = np.dstack([nx * q, ny * q])
    nn = bleed(np.dstack([nn * .5 + .5, r]), alpha)
    r2 = np.clip(nn[..., 2] - .12 * (hgt - hgt.mean()) + .02 * bristle, .05, 1)
    v = op & (dep > 0)
    if v.any(): lo, hi = np.percentile(dep[v], .5), np.percentile(dep[v], 99.5); hh = np.clip((hi - dep) / max(hi - lo, 1e-4), 0, 1)
    else: hh = np.ones_like(dep)
    hh = np.clip(bleed(np.dstack([np.where(v, hh, 0)] * 3), alpha)[..., 0] * .9 + hgt * .08, 0, 1)
    return (bleed(pc, np.clip(alpha, 0, 1)), alpha, np.dstack([nn[..., 0], nn[..., 1], r2, np.clip(bleed(np.dstack([ao] * 3), alpha)[..., 0], 0, 1)]),
            np.dstack([emit, tran, hh]))

def put(path, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    a = cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA if a.shape[2] == 4 else cv2.COLOR_RGB2BGR)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path[:-4] + ".tmp.png"; cv2.imwrite(tmp, a, [cv2.IMWRITE_PNG_COMPRESSION, 7]); os.replace(tmp, path)

def shrink(x, w, h): return cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA if x.shape[1] >= w else cv2.INTER_CUBIC)

def cmd_card(a):
    v = list(load_views(a)); alpha = v[5]
    ys, xs = np.where(alpha > .02)
    if ys.size == 0: sys.exit(f"cards.py: {a.name}: nothing was hit")
    H, W = alpha.shape; pad = 6
    full = (ys.min(), ys.max(), xs.min(), xs.max())
    y0 = 0 if a.keep else max(0, ys.min() - pad); y1 = H if (a.keep or a.bottom) else min(H, ys.max() + 1 + pad)
    x0 = 0 if a.keep else max(0, xs.min() - pad); x1 = W if a.keep else min(W, xs.max() + 1 + pad)
    v = [None if q is None else q[y0:y1, x0:x1] for q in v]
    h, w = y1 - y0, x1 - x0; s = min(a.size / max(h, w), 1.0 if not a.up else 9)
    tw, th = max(4, int(math.ceil(w * s / 4)) * 4), max(4, int(math.ceil(h * s / 4)) * 4)
    # premultiply what must not blur across the edge
    al = v[5]; sm = shrink(al, tw, th)
    def pm(q):
        if q is None: return None
        return shrink(q * al[..., None], tw, th) / np.maximum(sm, 1e-3)[..., None] if q.ndim == 3 else shrink(q * al, tw, th) / np.maximum(sm, 1e-3)
    v2 = [pm(q) if i != 5 else sm for i, q in enumerate(v)]
    col, alpha, nr, ex = finish(*v2, a)
    base = os.path.join(CARDS, a.name)
    put(base + "_col.png", np.dstack([col, alpha])); put(base + "_nrm.png", nr)
    put(base + "_ext.png", cv2.resize(ex.astype(np.float32), (tw // 2, th // 2), interpolation=cv2.INTER_AREA))
    # where the card sits in the model: handy for the act file
    info = {"card": a.name, "size": [tw, th], "aspect": round(th / tw, 4)}
    if a.bounds:
        bx0, by0, bx1, by1 = [float(q) for q in a.bounds.split(",")]
        info["w"] = round((x1 - x0) / W * (bx1 - bx0), 3); info["x"] = round(bx0 + (x0 + x1) / 2 / W * (bx1 - bx0), 3); info["y"] = round(by1 - y1 / H * (by1 - by0), 3); info["h"] = round((y1 - y0) / H * (by1 - by0), 3)
    os.makedirs(os.path.join(PREV, os.path.dirname(a.name)), exist_ok=True)
    json.dump(info, open(os.path.join(PREV, a.name + ".json"), "w")); print(json.dumps(info), flush=True)
    preview(a.name)

def cmd_ground(a):
    v = [None if q is None else q for q in load_views(a)]
    H, W = v[3].shape; s = min(H, W); v = [None if q is None else q[(H - s) // 2:(H + s) // 2, (W - s) // 2:(W + s) // 2] for q in v]
    ov = .22; N = a.size; big = int(round(N * (1 + ov))); v = [None if q is None else shrink(q, big, big) for q in v]
    v[5] = np.ones((big, big), np.float32); col, al, nr, ex = finish(*v, a, ground=True)
    def tile(x):
        m = big - N; x = x.astype(np.float32); hgt = blur(ex[..., 2].astype(np.float32), 2)
        def one(x, h):
            r = np.linspace(0, 1, m, dtype=np.float32)[:, None]
            t = sst(.25, .75, r + (h[:m] - h[N:N + m]) * 1.2)
            t = np.where(r <= .02, 0, np.where(r >= .98, 1, t))[..., None]
            out = x[:N].copy(); out[:m] = x[:m] * t + x[N:N + m] * (1 - t); return out
        def oneh(h): return one(h[..., None], h)[..., 0]
        y = one(x, hgt); hy = oneh(hgt)
        return np.swapaxes(one(np.swapaxes(y, 0, 1), hy.T), 0, 1)
    base = os.path.join(CARDS, a.name); put(base + "_col.png", np.dstack([tile(col), np.ones((N, N), np.float32)])); put(base + "_nrm.png", tile(nr))
    put(base + "_ext.png", cv2.resize(tile(ex), (N // 2, N // 2), interpolation=cv2.INTER_AREA))
    c = cv2.imread(base + "_col.png"); os.makedirs(os.path.join(PREV, os.path.dirname(a.name)), exist_ok=True)
    cv2.imwrite(os.path.join(PREV, a.name + ".png"), np.tile(c, (2, 2, 1))); print(json.dumps({"ground": a.name, "size": [N, N]}))

# ---------------------------------------------------------------- looking without Unity

LOOK = {  # sun xyz (away from us is +z), sun, sky horizon, sky zenith, ambient top, ambient bottom, lamp, water, fog density
 "marsh":    ((.55, .20, .81), (3.4, 1.75, .85), (.98, .62, .42), (.30, .38, .52), (.36, .40, .52), (.30, .22, .20), (1.6, .8, .3), (.20, .24, .30), .0042),
 "town":     ((.60, .16, .78), (2.0, .95, .55), (.62, .40, .42), (.15, .15, .28), (.26, .25, .40), (.22, .15, .16), (2.4, 1.1, .35), (.10, .11, .18), .0055),
 "coast":    ((.55, .18, .81), (3.2, 2.5, .8), (.90, .78, .32), (.12, .13, .30), (.27, .30, .48), (.20, .24, .26), (1.8, .9, .3), (.08, .22, .26), .0040),
 "city":     ((.45, .45, .77), (.55, .65, 1.1), (.20, .20, .42), (.03, .04, .14), (.16, .18, .36), (.16, .12, .16), (2.4, 1.35, .6), (.03, .04, .10), .0040),
 "crossing": ((.35, .42, .84), (.9, 1.05, 1.4), (.22, .28, .45), (.03, .05, .13), (.18, .22, .36), (.08, .10, .16), (2.2, 1.2, .5), (.03, .06, .12), .0030)}
LOOK["tree"] = LOOK["lib"] = LOOK["marsh"]
_cache = {}
def load(name):
    if name in _cache: return _cache[name]
    b = os.path.join(CARDS, name)
    if not os.path.exists(b + "_col.png"): _cache[name] = None; return None
    g = lambda s: cv2.cvtColor(cv2.imread(b + s, -1), cv2.COLOR_BGRA2RGBA if s != "_ext.png" else cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    c, n, e = g("_col.png"), g("_nrm.png"), g("_ext.png"); e = cv2.resize(e, (c.shape[1], c.shape[0]))
    _cache[name] = (c, n, e); return _cache[name]

def light(c, n, e, look, flip=False, tint=None, glow=1., noise=1.):
    sd, sc, hor, zen, at, ab, lamp, wat, fd = [np.array(q, np.float32) for q in look]
    al = linear(c[..., :3]); nx, ny = n[..., 0] * 2 - 1, n[..., 1] * 2 - 1
    if flip: nx = -nx
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); ao = n[..., 3]; rough = n[..., 2]
    amb = (ab + (at - ab) * (ny * .5 + .5)[..., None]) * (.35 + .65 * ao)[..., None] * 1.15
    d = nx * sd[0] + ny * sd[1] - nz * sd[2]                    # the sun is behind, so only turned edges catch it
    rim = np.clip(d + .42, 0, 1) ** 1.6
    A = c[..., 3]; thin = 1 - blur(A, max(2., A.shape[1] / 90.))
    edge = np.clip(thin * 1.6, 0, 1) * np.clip((nx * .5 + ny * .5 + .6), 0, 1)
    spec = np.clip(d + .55, 0, 1) ** (2 + 14 * (1 - rough)) * (1 - rough) * .5
    out = al * amb + al * sc * (rim * .55 * (.3 + .7 * ao))[..., None] + sc * spec[..., None] * .35 * ao[..., None]
    out += (al * .7 + .03) * sc * (edge * .55)[..., None] + al * sc * (e[..., 1] * (.45 + .55 * ao))[..., None] * 1.1
    if tint is not None: out = out * tint
    out += al * lamp * (e[..., 0] * 2.2 * glow)[..., None]
    return out

def tone(x): x = np.maximum(x, 0) * .9; return srgb(np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1))
def skyimg(W, H, look, hy):
    hor, zen = np.array(look[2], np.float32), np.array(look[3], np.float32); y = np.arange(H, dtype=np.float32)
    t = np.clip((hy - y) / max(H * .9, 1), 0, 1)[:, None] ** .6; g = (hor * (1 - t) + zen * t)[:, None, :].repeat(W, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - W * .72, (yy - hy + H * .10)) / H
    return g + np.array(look[1], np.float32) * (np.exp(-r * r * 60) * .5 + np.exp(-r * 4) * .16)[..., None]

def preview(name):
    q = load(name); look = LOOK.get(name.split("/")[0], LOOK["marsh"]); c, n, e = q; H, W = c.shape[:2]
    P = 24; bg = skyimg(W + 2 * P, H + 2 * P, look, H * .8); L = light(c, n, e, look); a = c[..., 3:]
    bg[P:P + H, P:P + W] = bg[P:P + H, P:P + W] * (1 - a) + L * a
    flat = np.full((H + 2 * P, W + 2 * P, 3), .42, np.float32); flat[P:P + H, P:P + W] = flat[P:P + H, P:P + W] * (1 - a) + c[..., :3] * a
    nn = np.full_like(flat, .5); nn[P:P + H, P:P + W] = nn[P:P + H, P:P + W] * (1 - a) + n[..., :3] * a
    row = np.concatenate([tone(bg), flat, nn], 1 if H >= W * .6 else 0)
    p = os.path.join(PREV, name + ".png"); os.makedirs(os.path.dirname(p), exist_ok=True); cv2.imwrite(p, (np.clip(row[..., ::-1], 0, 1) * 255).astype(np.uint8))

def hexcol(s):
    s = (s or "#ffffff").lstrip("#"); return linear(np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32))

def compose(act, vh, cx, W=1600, H=900, cy=None):
    look = LOOK.get(act, LOOK["marsh"]); d = json.load(open(os.path.join(ACTS, act + ".json")))
    dist = vh * 1.866; ppu = H / vh; cy = vh * .5 - min(2.2, vh * .12) if cy is None else cy
    hy = H / 2 + cy * 0  # eye level is the middle of the picture
    ey = cy; horizon = H * .5
    waterline = lambda z: H * .5 + ey * ppu * dist / (dist + z)
    img = skyimg(W, H, look, horizon + H * .02); fogc = np.array(look[2], np.float32) * .92
    wat = np.array(look[7], np.float32)
    inst = []
    for l in d.get("layers", []):
        n = max(1, int(l.get("repeat", 0) or 0)); st = l["w"] + l.get("gap", 0)
        rng = np.random.default_rng(int(abs(l["x"]) * 31 + abs(l["z"]) * 7))
        for i in range(n):
            j = l.get("jitter", 0) or 0
            inst.append((l["z"], l["x"] + i * st + (rng.uniform(-j, j) if n > 1 else 0), l, bool(l.get("flip")) ^ (n > 1 and i % 2 == 1)))
    inst.sort(key=lambda t: -t[0])
    refl = img[::-1].copy()
    def draw(dst, z, x, l, fl, mirror):
        q = load(l["card"]);
        if q is None: return
        c, n, e = q; s = ppu * dist / (dist + z); 
        if dist + z < .5: return
        w = l["w"] * s; h = w * c.shape[0] / c.shape[1]; sx = W / 2 + (x - cx) * s - w / 2
        if sx > W or sx + w < 0 or w < 2: return
        yb = H * .5 - (l["y"] - ey) * s
        iw, ih = max(1, int(round(w))), max(1, int(round(h)))
        key = (l["card"], iw, ih, fl, l.get("tint"), l.get("glow", 1))
        if iw > 6000 or ih > 6000: return
        if key not in _cache:
            it = cv2.INTER_AREA if iw < c.shape[1] else cv2.INTER_LINEAR
            f = (lambda m: cv2.resize(m[:, ::-1] if fl else m, (iw, ih), interpolation=it)); C = f(np.ascontiguousarray(c))
            _cache[key] = (light(C, f(np.ascontiguousarray(n)), f(np.ascontiguousarray(e)), look, fl, hexcol(l.get("tint")), l.get("glow", 1)), C[..., 3:])
        L, a = _cache[key]
        f = 1 - math.exp(-max(0, z + dist * .25) * float(look[8])); f = min(f, .93); L = L * (1 - f) + fogc * f
        if mirror: L, a = L[::-1], a[::-1]; yt = H * .5 + (l["y"] + ey) * s
        else: yt = yb - ih
        x0, y0 = int(round(sx)), int(round(yt)); xa, ya = max(0, -x0), max(0, -y0); xb, yb2 = min(iw, W - x0), min(ih, H - y0)
        if xb <= xa or yb2 <= ya: return
        S = dst[y0 + ya:y0 + yb2, x0 + xa:x0 + xb]; aa = a[ya:yb2, xa:xb]; S[:] = S * (1 - aa) + L[ya:yb2, xa:xb] * aa
    for z, x, l, fl in inst: draw(refl, z, x, l, fl, True) if z >= -1 else None
    for z, x, l, fl in inst:
        if z > 0: draw(img, z, x, l, fl, False)
    # water covers everything under its own line, nearest first, so cards behind stand in it
    top = int(np.clip(waterline(400), 0, H)); rng = np.random.default_rng(3)
    for y in range(top, H):
        u = (y - top) / max(H - top, 1); j = int(rng.normal(0, 1 + 5 * u)); row = np.roll(refl[y], j, 0); fres = .82 - .45 * u
        zc = dist * ((ey * ppu) / max(y - H * .5, 1e-3)) - dist
        if zc < 400: img[y] = np.where(True, row * fres * .9 + wat * (1 - fres), 0)
    # redraw what stands in front of each strip of water
    back = img.copy()
    for z, x, l, fl in inst:
        if z > 0 and l["y"] <= 1.5: draw_front(draw, img, z, x, l, fl, waterline(z), H)
        elif z > 0: draw(img, z, x, l, fl, False)
    for g in d.get("grounds", []): ground(img, g, look, W, H, cx, ey, ppu, dist)
    for z, x, l, fl in inst:
        if z <= 0: draw(img, z, x, l, fl, False)
    for p in d.get("lamps", []):
        s = ppu * dist / (dist + p["z"]); X, Y = W / 2 + (p["x"] - cx) * s, H * .5 - (p["y"] - ey) * s; R = p.get("r", 4) * s
        if X < -R or X > W + R: continue
        yy, xx = np.ogrid[0:H, 0:W]; r2 = ((xx - X) ** 2 + (yy - Y) ** 2) / (R * R + 1); lc = np.array((1.5, .72, .26) if p.get("warm", 1) else (.8, .95, 1.3), np.float32)
        img += lc * (np.exp(-r2 * 4) * .22 + np.exp(-r2 * 120) * .8)[..., None].astype(np.float32)
    g = blur(np.maximum(img - 1.0, 0), 14); return tone(img + g * .7)

def draw_front(draw, img, z, x, l, fl, wl, H):
    tmp = img.copy(); draw(tmp, z, x, l, fl, False); y = int(np.clip(wl, 0, H)); img[:y] = tmp[:y]

def ground(img, g, look, W, H, cx, ey, ppu, dist):
    b = os.path.join(CARDS, g["tex"] + "_col.png")
    if not os.path.exists(b): return
    t = linear(cv2.cvtColor(cv2.imread(b, -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)[..., :3] / 255); n = cv2.cvtColor(cv2.imread(b.replace("_col", "_nrm"), -1), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    gy = g.get("y", 0); N = t.shape[0]
    for y in range(int(H * .5) + 1, H):
        s = (y - H * .5) / max(ey - gy, 1e-3); z = ppu * dist / s - dist
        if not g["z0"] <= z <= g["z1"]: continue
        wx = cx + (np.arange(W) - W / 2) / s; e = np.minimum(np.minimum(wx - g["x0"], g["x1"] - wx), min(z - g["z0"], g["z1"] - z) if g["z0"] > -8 else g["z1"] - z) / max(g.get("edge", 1), 1e-3)
        iu, iv = ((wx / g["tile"]) % 1 * N).astype(int) % N, int((z / g["tile"]) % 1 * N) % N
        a = np.clip(e + n[iv, iu, 3] - .5, 0, 1)[:, None]; c = t[iv, iu]; ny = n[iv, iu, 1] * 2 - 1
        L = c * np.array(look[4]) * 1.3 + c * np.array(look[1]) * np.clip(.35 + ny * .9, 0, 1)[:, None] * .5; wet = g.get("wet", 0) * np.clip(1.4 - n[iv, iu, 3] * 1.1, 0, 1)[:, None]
        img[y] = img[y] * (1 - a) + (L * (1 - wet * .7) + np.array(look[2]) * .55 * wet) * a

def cmd_scene(a):
    rows = []
    for vh in [float(q) for q in a.vh.split(",")]:
        for x in [float(q) for q in a.x.split(",")]: rows.append(compose(a.act, vh, x, a.width, a.width * 9 // 16))
    p = a.out or os.path.join(PREV, a.act + "_scene.png"); os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    n = a.cols; rows += [np.zeros_like(rows[0])] * (-len(rows) % n)
    im = np.concatenate([np.concatenate(rows[i:i + n], 1) for i in range(0, len(rows), n)], 0); cv2.imwrite(p, (np.clip(im[..., ::-1], 0, 1) * 255).astype(np.uint8)); print(p)

def cmd_sheet(a):
    H = 420; ims = []
    for nme in a.names:
        q = load(nme)
        if q is None: continue
        preview(nme); im = cv2.imread(os.path.join(PREV, nme + ".png")); ims.append(cv2.resize(im, None, fx=H / im.shape[0], fy=H / im.shape[0], interpolation=cv2.INTER_AREA))
    rows, cur, w = [], [], 0
    for im in ims:
        if w + im.shape[1] > 1900 and cur: rows.append(cur); cur, w = [], 0
        cur.append(im); w += im.shape[1]
    rows.append(cur); R = [np.concatenate(r, 1) for r in rows]; m = max(r.shape[1] for r in R)
    cv2.imwrite(a.out, np.concatenate([cv2.copyMakeBorder(r, 0, 4, 0, m - r.shape[1], cv2.BORDER_CONSTANT) for r in R], 0)); print(a.out)

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
    for nme, fn, size in (("card", cmd_card, 1024), ("ground", cmd_ground, 512)):
        q = s.add_parser(nme); q.set_defaults(fn=fn); q.add_argument("name"); q.add_argument("--paint", required=True); q.add_argument("--mask"); q.add_argument("--lit"); q.add_argument("--litmax", type=float, default=1.)
        q.add_argument("--size", type=int, default=size, help="longest side of the finished picture"); q.add_argument("--up", action="store_true", help="allow enlarging")
        q.add_argument("--bounds", help="x0,y0,x1,y1 of the whole frame in units; prints x, y, w for the act file"); q.add_argument("--keep", action="store_true", help="do not trim"); q.add_argument("--bottom", action="store_true", help="keep the bottom edge of the frame")
        q.add_argument("--stroke", type=float, default=1., help="brush size"); q.add_argument("--detail", type=float, default=1.); q.add_argument("--relief", type=float, default=1.); q.add_argument("--ragged", type=float, default=1.1)
        q.add_argument("--jitter", type=float, default=1.); q.add_argument("--angle", type=float, help="brush direction in degrees where the form gives none"); q.add_argument("--gain", type=float, default=1.); q.add_argument("--sat", type=float, default=1.06); q.add_argument("--seed", type=int, default=1)
    q = s.add_parser("scene"); q.set_defaults(fn=cmd_scene); q.add_argument("act"); q.add_argument("--vh", default="10,22,56"); q.add_argument("--x", default="16"); q.add_argument("--out"); q.add_argument("--width", type=int, default=1280); q.add_argument("--cols", type=int, default=1)
    q = s.add_parser("sheet"); q.set_defaults(fn=cmd_sheet); q.add_argument("out"); q.add_argument("names", nargs="+")
    a = p.parse_args(); a.fn(a)
if __name__ == "__main__": main()
