#!/usr/bin/env python3
"""clouds.py [name ...] [--draft] : sculpts and paints the storm clouds of coast/ and sky/.

A cloud is grown, not modelled: a few big masses, puffs on their skins, smaller puffs on those (cauliflower), seen square on.
Its optical depth gives the alpha (crisp on the rising tops, torn at the foot and the lee side) and the light that comes through
the rim; tools/cards.py lays the brush strokes. Writes <name>_col, _nrm, _ext and the placing notes in build/cards."""
import json, math, os, sys
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools"))
import cards as P
cv2.setNumThreads(4)
sst, blur = P.sst, P.blur

class Sheet:
    """The canvas: w by h metres, x centred, y = 0 the foot of the cloud."""
    def __init__(s, w, h, px, low=0., seed=1):
        s.w, s.h, s.low, s.seed = w, h, low, seed; s.W = int(math.ceil(px / 4)) * 4; s.k = s.W / w; s.H = int(math.ceil(h * s.k / 4)) * 4
        s.X, s.Y = np.meshgrid((np.arange(s.W, dtype=np.float32) + .5) / s.k - w / 2, h - (np.arange(s.H, dtype=np.float32) + .5) / s.k + low)
        s.Z = np.full((s.H, s.W), -1e3, np.float32); s.T = np.zeros((s.H, s.W), np.float32)
    def noise(s, sx, sy, seed, octv=5, gain=.55, X=None, Y=None):
        """fractal value noise, features sx by sy metres, mean 0, about -1..1, at warped places if given"""
        r = np.random.default_rng(seed * 7919 + s.seed); o = np.zeros((s.H, s.W), np.float32); a, tot = 1., 0.
        x = np.float32((s.X if X is None else X) + s.w); y = np.float32((s.Y if Y is None else Y) + s.h)
        for k in range(octv):
            fx, fy = 2 ** k / sx, 2 ** k / sy
            if fx * 1.6 > s.k and fy * 1.6 > s.k: break
            nw, nh = int(3 * s.w * fx) + 8, int(3 * s.h * fy) + 8; g = r.random((min(nh, 4000), min(nw, 4000)), np.float32)
            o += a * cv2.remap(g, x * fx % (g.shape[1] - 4) + 1.5, y * fy % (g.shape[0] - 4) + 1.5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); tot += a; a *= gain
        return (o / tot - .5) * 3.2
    def warp(s, amp, size, seed, oct_=4):
        return amp * s.noise(size, size, seed, oct_), amp * s.noise(size, size, seed + 1, oct_)

def grow(masses, rng, spec, up=.65):
    """masses: x, y, z, r. spec: per level (children per parent, smallest, largest share of the parent's radius)."""
    out = [np.array(masses, np.float32)]
    for n, lo, hi in spec:
        par = out[-1]; kids = []
        for x, y, z, r in par:
            c = max(1, int(n * rng.uniform(.7, 1.3))); d = rng.normal(0, 1, (c * 3, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
            keep = (d[:, 2] > -.25) & (rng.random(c * 3) < (1 - up) + up * np.clip(d[:, 1] * .8 + .45, 0, 1)); d = d[keep][:c]
            q = r * rng.uniform(lo, hi, len(d)) * np.where(d[:, 1] < -.2, .8, 1.)
            kids.append(np.column_stack([x + d[:, 0] * r * .86, y + d[:, 1] * r * .82, z + d[:, 2] * r * .80, q]))
        out.append(np.concatenate(kids).astype(np.float32))
    return out

def cast(s, levels, warp, soft=.55, squash=.9):
    """Lay the puffs on the sheet: height of the front skin, soft-creased normals, optical depth."""
    wx, wy = warp; H, W = s.H, s.W; XW, YW = s.X + wx, s.Y + wy; m = max(np.abs(wx).max(), np.abs(wy).max())
    Z = np.full((H, W), -1e3, np.float32); T = np.zeros((H, W), np.float32)
    def patches(lv):
        for x, y, z, r in lv:
            x0, x1 = int((x - r - m + s.w / 2) * s.k), int((x + r + m + s.w / 2) * s.k) + 2; y0, y1 = int((s.h + s.low - y - r - m) * s.k), int((s.h + s.low - y + r + m) * s.k) + 2
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x1 <= x0 or y1 <= y0: continue
            sl = (slice(y0, y1), slice(x0, x1)); dx = (XW[sl] - x) / r; dy = (YW[sl] - y) / (r * squash); q = 1 - dx * dx - dy * dy; hit = q > 0
            if hit.any(): yield sl, dx, dy, np.sqrt(np.maximum(q, 0)), hit, z, r
    for li, lv in enumerate(levels):
        for sl, dx, dy, q, hit, z, r in patches(lv):
            Z[sl] = np.where(hit, np.maximum(Z[sl], z + r * q), Z[sl]); T[sl] += np.where(hit, 2 * r * q, 0) * (.5 if li else 1.)
    N = np.zeros((H, W, 3), np.float32); w_ = np.zeros((H, W), np.float32)
    for lv in levels:
        for sl, dx, dy, q, hit, z, r in patches(lv):
            w = np.where(hit, np.exp(np.clip((z + r * q - Z[sl]) / (soft * r), -30, 0)) * q ** .5, 0) + 0; w_[sl] += w
            for i, c in enumerate((dx, dy, q)): N[sl][..., i] += w * c
    N /= np.maximum(w_, 1e-6)[..., None]
    return Z, T, N

def flat(a, seen):                                # carry values out past the edge so blurs do not pull in nothing
    return P.bleed(np.dstack([a] * 3), seen.astype(np.float32))[..., 0]

def finish(s, name, Z, T, N, base, rag, crisp, ink, stroke=1.6, seed=3, edge=1., core=7., lobes=1., ice=None, lee=0., torn=1., detail=.9, angle=None):
    """base: height of the flat foot. rag: how far it hangs in rags. crisp(x, y) 0..1: hard cauliflower or mist.
    ink: (foot, body, crown) colours. ice: (alpha, normal x, y) of a fibrous sheet laid behind or over."""
    X, Y, k = s.X, s.Y, s.k; seen = Z > -900
    gap = (~seen).astype(np.uint8); n_, lab, st_, _c = cv2.connectedComponentsWithStats(gap); bad = np.zeros(n_, bool)      # no windows through a cloud
    for i in range(1, n_): x0, y0, w0, h0, ar = st_[i]; bad[i] = x0 > 0 and y0 > 0 and x0 + w0 < s.W and y0 + h0 < s.H
    seen |= bad[lab]; q = int(9 * k) | 1; shut = cv2.morphologyEx(np.pad(seen.astype(np.uint8), q), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q)))[q:-q, q:-q] > 0; seen |= shut & (Y < base + 40); Zf = flat(np.where(Z > -900, Z, 0), Z > -900); cr = np.clip(crisp(X, Y), 0, 1).astype(np.float32)
    # ---- where it is: optical depth, eaten by torn air
    dist = cv2.distanceTransform(seen.astype(np.uint8), cv2.DIST_L2, 5) / k
    w1, w2 = s.warp(5., 26., 41); air = s.noise(17, 6.5, 43, 6, .62, X + w1, Y + w2); fine = s.noise(5.2, 2.0, 47, 5, .62, X + w1, Y + w2)
    foot = base + rag * (.55 * s.noise(30, 30, 51, 3) + .45 * s.noise(9, 6, 52, 4))
    comb = s.noise(26, 2.6, 57, 4, .6); hang = sst(-rag * .9, rag * 1.1, Y - foot + rag * (.75 * air + .45 * comb))                                   # the foot tears off in rags
    tear = (1 - cr) * (3.2 + 2.6 * np.clip(air, -1, 1.4)) * torn + .35 * edge                      # how deep the air bites into a soft side
    d2 = dist - tear * sst(9 * edge, 0, dist) - (1 - cr) * 1.1 * np.maximum(fine, 0) * sst(6, 0, dist)
    a = sst(-.15, .55 + 5.2 * (1 - cr) * edge, d2) * hang
    # ---- form: big masses first, lumps on the crowns, nothing much in the shade
    def nrm(h, q): return -cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * k / 8 * q, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * k / 8 * q
    zb = blur(Zf, 6.0 * k); zm = blur(Zf, 2.4 * k); b1, b2 = nrm(zb, .60); m1, m2 = nrm(zm, .34); n1, n2 = [flat(np.where(Z > -900, N[..., i], 0), Z > -900) for i in (0, 1)]
    # mist lies in the hollows: whatever stands behind its neighbours loses its edges
    deep = np.maximum(blur(np.maximum(Zf, zb), 2.0 * k) - Zf, 0); mist = 1 - np.exp(-deep / 3.4); mist = np.maximum(mist, .85 * sst(base + 22, base, Y)); mist = blur(mist, .5 * k); hi = cr * lobes * (1 - .85 * mist)
    n1s, n2s = blur(n1, .8 * k), blur(n2, .8 * k)
    nx = b1 + m1 * .7 + n1s * (.10 + .34 * hi) + n1 * .20 * hi; ny = b2 + m2 * .7 + n2s * (.10 + .34 * hi) + n2 * .20 * hi
    low = sst(base + 13, base - 1, Y); ny = ny * (1 - .8 * low) - .45 * low; nx *= 1 - .6 * low
    # ---- hollows: wide and soft, never a crack
    dip = np.maximum(blur(Zf, 2.2 * k) - blur(Zf, .6 * k), 0) / 2.2 * .45 + np.maximum(zb - blur(Zf, 1.2 * k), 0) / 6 * 1.1 + np.maximum(blur(Zf, 14 * k) - zm, 0) / 14 * .9
    ao = np.exp(-dip * .95); ao = np.clip(ao * (.66 + .34 * sst(base - 2, base + 26, Y)), .2, 1)
    # ---- light through: the rim, and the crest of every lobe that stands before thinner air
    thick = np.minimum(blur(T, .4 * k), dist * 3.2 + .2); rim = np.exp(-np.maximum(d2, 0) / 1.5) * .8 + np.exp(-thick / core) * .4
    crest = np.clip(blur(Zf, .3 * k) - blur(Zf, 1.6 * k), 0, 2.2) / 2.2 * np.clip(n2s * 1.1 + .35, 0, 1)
    tr = np.clip(rim + crest * .55 * hi, 0, 1) * (.40 + .60 * sst(base - 3, base + 16, Y)) + .05
    # ---- colour
    t = np.clip((Y - base) / (s.h * .86 + s.low - base) + .10 * air, 0, 1)[..., None]; f, b, c = [np.array(q, np.float32) for q in ink]
    lit = np.clip(.36 + .62 * ny + .55 * crest - .25 * mist, 0, 1)[..., None]
    col = f + (b - f) * sst(-.05, .40, t); col = col + (c - col) * np.clip(lit ** 1.5 * (.30 + .75 * t) + .30 * np.clip(rim, 0, 1)[..., None], 0, 1)
    veil = np.clip(.5 + .5 * s.noise(34, 11, 61, 5, .55, X + w1, Y + w2), 0, 1)[..., None]; col *= .90 + .20 * veil; col *= (.72 + .28 * ao)[..., None]
    if ice is not None:                                                                            # the anvil and the scud: thin fibres
        ia, ix, iy, ic, over = ice; ia = np.clip(ia, 0, 1); q = ia * (1 - a * (1 - over)); keep = a * (1 - ia * over); tot = np.maximum(q + keep, 1e-4)
        mix = (q / tot); nx = nx * (1 - mix) + ix * mix; ny = ny * (1 - mix) + iy * mix; ao = ao * (1 - mix) + .92 * mix; tr = tr * (1 - mix) + np.clip(.28 + .5 * (1 - ia), 0, .8) * mix
        col = col * (1 - mix[..., None]) + ic * mix[..., None]; a = 1 - (1 - a) * (1 - ia)
    return paintup(s, name, a, nx, ny, ao, tr, col, Zf, cr, stroke, seed, detail, angle)

def paintup(s, name, a, nx, ny, ao, tr, col, Zf, cr, stroke, seed, detail, angle):
    k = s.k; q = np.sqrt(nx * nx + ny * ny); g = np.where(q > 1e-5, np.tanh(q) * .93 / np.maximum(q, 1e-5), 1); nx, ny = nx * g, ny * g; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .02, 1))
    n = np.dstack([nx, ny, nz]).astype(np.float32); al = np.clip(a, 0, 1).astype(np.float32); st = stroke * s.W / 1536
    pc, hgt, ang = P.paint(np.clip(col, 0, 1).astype(np.float32), np.clip(al * 4, 0, 1), n, seed, st, detail, angle=np.zeros_like(al) if angle is None else angle, jitter=1.2)
    r = np.random.default_rng(seed + 9); bri = P.lic(blur(r.normal(0, 1, al.shape).astype(np.float32), .8), ang, 14, 1.4); bri /= bri.std() + 1e-6
    coarse = P.lic(blur(r.normal(0, 1, al.shape).astype(np.float32), 2.2 * s.W / 1536), ang, 20, 2.0); coarse /= coarse.std() + 1e-6
    pc = np.clip(pc * (1 + .018 * bri[..., None]), 0, 1)
    # a dry brush leaves the edge in streaks: only where the paint is thin
    thin = 4 * al * (1 - al); al = np.clip(al + thin * (.17 * coarse + .09 * bri) * (1.15 - .6 * cr), 0, 1); al = sst(.03, .97, al)
    h = hgt + bri * .04; sx, sy = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1) / 8; rl = 1.15
    X_, Y_, Z_ = blur(nx, .8) - sx * rl, blur(ny, .8) + sy * rl, nz; q = 1 / np.sqrt(X_ ** 2 + Y_ ** 2 + Z_ ** 2 + 1e-6)
    # trim
    ys, xs = np.where(al > .015); p = 4; y0, y1, x0, x1 = max(0, ys.min() - p), min(s.H, ys.max() + p), max(0, xs.min() - p), min(s.W, xs.max() + p)
    y1 = y0 + (y1 - y0 + 3) // 4 * 4; x1 = x0 + (x1 - x0 + 3) // 4 * 4
    if y1 > s.H: y0 -= y1 - s.H; y1 = s.H
    if x1 > s.W: x0 -= x1 - s.W; x1 = s.W
    c = (slice(max(0, y0), y1), slice(max(0, x0), x1)); m = np.clip(al, 0, 1); lo, hi = np.percentile(Zf[al > .5], (1, 99))
    B = lambda v: P.bleed(np.dstack([v] * 3).astype(np.float32), (m > .25).astype(np.float32))[..., 0]
    colour = P.bleed(pc.astype(np.float32), (m > .25).astype(np.float32)); nr = np.dstack([B(X_ * q * .5 + .5), B(Y_ * q * .5 + .5), np.full_like(m, .97), B(np.clip(ao, 0, 1))])
    ex = np.dstack([np.zeros_like(m), np.clip(B(tr), 0, 1), np.clip((Zf - lo) / max(hi - lo, 1e-3), 0, 1)]).astype(np.float32)
    base = os.path.join(P.CARDS, name); P.put(base + "_col.png", np.dstack([colour, m])[c]); P.put(base + "_nrm.png", nr[c]); e = ex[c]; P.put(base + "_ext.png", cv2.resize(e, (e.shape[1] // 2, e.shape[0] // 2), interpolation=cv2.INTER_AREA))
    H, W = m[c].shape; info = dict(card=name, size=[W, H], aspect=round(H / W, 4), w=round(W / k, 3), h=round(H / k, 3), x=round((x0 + x1) / 2 / k - s.w / 2, 3), y=round(s.h + s.low - y1 / k, 3))
    os.makedirs(os.path.join(P.PREV, os.path.dirname(name)), exist_ok=True); json.dump(info, open(os.path.join(P.PREV, name + ".json"), "w")); print(json.dumps(info), flush=True)

STORM = ((.150, .190, .375), (.215, .258, .430), (.70, .69, .73))
NIGHT = ((.25, .29, .43), (.36, .40, .53), (.82, .81, .82))

def column(rng, x0, top, foot, w0, w1, lean=0., n=11):
    """one rising turret: masses stacked from the foot to a knuckled crown"""
    o = []
    for i in range(n):
        t = i / (n - 1); r = (w0 + (w1 - w0) * t) * rng.uniform(.82, 1.15) * (1 - .22 * max(0, t - .8) / .2); y = foot + (top - foot - r * .8) * t
        o.append((x0 + lean * t ** 1.5 + rng.normal(0, .22) * r, y, rng.normal(0, .3) * r, r))
        if t > .15: q = r * rng.uniform(.5, .75); sg = rng.choice((-1, 1)); o.append((x0 + lean * t ** 1.5 + sg * r * rng.uniform(.6, .95), y + rng.uniform(-.4, .3) * r, rng.uniform(-.1, .5) * r, q))
    return o
def row(rng, n, x0, x1, top, foot, r0, r1, z=4.):
    """a line of masses under a skyline top(x)"""
    o = []
    for i in range(n): x = x0 + (x1 - x0) * (i + rng.uniform(.1, .9)) / n; h = max(top(x) - foot, 1); r = rng.uniform(r0, r1) * min(1, .45 + h / 22); y = foot + max(h - r, 0) * rng.random() ** .7; o.append((x, y, rng.uniform(-z, z), r))
    return o
FULL = ((12, .32, .58), (11, .26, .50), (8, .28, .52)); LESS = ((11, .34, .60), (9, .28, .50), (6, .30, .52))

def fibres(s, spine, thick, x0, x1, seed, dens=.5, sharp=1., comb=(52, 5.), tilt=.05):
    """a sheet of ice: long combed fibres about spine(x), thick(x) deep, thin at both ends"""
    u = (s.X - x0) / (x1 - x0); v = (s.Y - spine(s.X)) / np.maximum(thick(s.X), .5); w1, w2 = s.warp(4., 40., seed + 5); yy = s.Y - spine(s.X) * .8
    f = s.noise(comb[0], comb[1], seed, 6, .60, s.X + w1, yy + w2 * .5); g = s.noise(comb[0] * 1.5, comb[1] * 3.2, seed + 3, 4, .5, s.X + w1, yy)
    body = sst(1.15, .05, np.abs(v) + .22 * g) * sst(-.02, .20, u + .06 * g) * sst(1.02, .62, u + .10 * g); a = np.clip(body * sst(-.75 / sharp, .85 / sharp, f + 2.2 * (body - .55) + dens - .5), 0, 1)
    h = blur(a * 2.4 + f * .45, .7 * s.k); return a, -cv2.Sobel(h, cv2.CV_32F, 1, 0) * s.k / 8 * .8, cv2.Sobel(h, cv2.CV_32F, 0, 1) * s.k / 8 * .8 + .10 + .30 * np.clip(v, -1, 1), f, v
def icecol(ink, f, v, b=.62): return ((np.array(ink[1]) * .55 + np.array(ink[2]) * .45 * b / .62) * (1 + .16 * f + .42 * np.clip(v, -1, 1))[..., None]).astype(np.float32)
def skin(s, m, r, spec=FULL, big=1.5, small=.45, sz=11, soft=.55): wp, w2 = s.warp(big, sz, 11), s.warp(small, 2.6, 13); return cast(s, grow(m, r, spec), (wp[0] + w2[0], wp[1] + w2[1]), soft)

def cloud_tower(px, name="coast/cloud_tower", seed=5, ink=STORM):
    """the thunderhead: turrets shouldering up into an anvil that the wind has combed out to the right"""
    s = Sheet(196, 122, px, -8, seed); r = np.random.default_rng(seed); m = []
    m += column(r, -14, 93, 10, 20, 15, 8, 11) + column(r, 12, 80, 9, 17, 12, 6, 9) + column(r, -40, 58, 9, 15, 9.5, 3, 8) + column(r, 36, 50, 8, 14, 9, 5, 7) + column(r, -60, 33, 8, 11, 7, 0, 5) + column(r, 58, 28, 8, 11, 6, 2, 5)
    m += row(r, 16, -72, 72, lambda x: 18, 8, 7, 11)
    Z, T, N = skin(s, m, r); sp = lambda x: 87 + .075 * (x + 6) + 5 * sst(-10, -70, x) - 3.5 * sst(10, 95, x) - 6 * np.exp(-((x + 2) / 26) ** 2); th = lambda x: 14 * sst(-86, -20, x) * (1 - .62 * sst(5, 96, x)) + 1.5 + 9 * np.exp(-((x + 2) / 24) ** 2)
    ia, ix, iy, f, v = fibres(s, sp, th, -84, 97, 70, .85, 1.0)
    crisp = lambda X, Y: sst(14, 40, Y) * (1 - .45 * sst(20, 70, X - .2 * Y)) * (1 - .4 * sst(88, 100, Y))
    over = sst(74, 90, s.Y + 5 * f) * (1 - .75 * np.exp(-((s.X + 6) / 13) ** 2 - ((s.Y - 96) / 9) ** 2)); finish(s, name, Z, T, N, 6, 4.5, crisp, ink, 1.7, seed, ice=(ia * .96, ix, iy, icecol(ink, f, v), over))

def cloud_wall(px, name="coast/cloud_wall", seed=8, ink=STORM):
    """the front itself: a shelf that comes in low and long, with the weather piled on top of it"""
    s = Sheet(262, 112, px, -12, seed); r = np.random.default_rng(seed); top = lambda x: 24 + 46 * sst(-116, 20, x) ** 1.3 + 8 * math.sin(x * .07) + 6 * math.sin(x * .16 + 1) - 34 * sst(62, 120, x)
    m = row(r, 60, -112, 114, top, 12, 9, 17, 9) + column(r, 26, 90, 14, 19, 12, 8, 9) + column(r, -10, 72, 14, 15, 10, 5, 8) + column(r, 62, 70, 14, 14, 9, 6, 7) + column(r, -52, 50, 12, 12, 8, 4, 6)
    m += [(x, 10 + 2.5 * math.sin(x * .05) + r.uniform(-1, 1), 13 + r.uniform(-1.5, 1.5), 7.5 * (1 - .5 * abs(x / 118) ** 3)) for x in np.linspace(-114, 112, 60)]
    Z, T, N = skin(s, m, r, LESS); crisp = lambda X, Y: sst(26, 50, Y) * (1 - .5 * sst(60, 110, np.abs(X)))
    lip = lambda x: 9 + 2.5 * np.sin(x * .05) + .02 * x; ia, ix, iy, f, v = fibres(s, lip, lambda x: 9.5 + 0 * x, -128, 128, 31, .72, 1.1, (64, 3.6)); ic = (np.array(ink[0]) * .55 + np.array(ink[1]) * .45) * (1 + .12 * f + .30 * np.clip(v, -1, 1))[..., None]
    finish(s, name, Z, T, N, 5, 5, crisp, ink, 1.8, seed, ice=(ia * .92, ix, iy - .1, ic.astype(np.float32), .80))

def cloud_roll(px, name="coast/cloud_roll", seed=13, ink=STORM):
    """a torn low roll, turning over as it comes"""
    s = Sheet(250, 58, px, -8, seed); r = np.random.default_rng(seed); mid = lambda x: 22 + 6 * math.sin(x * .028 + .6) + 2.5 * math.sin(x * .09)
    m = [(x, mid(x) + r.uniform(-3, 4), r.uniform(-3, 4), (4.5 + 7.5 * max(0, 1 - (x / 112) ** 2)) * r.uniform(.65, 1.15)) for x in np.linspace(-108, 106, 78)]
    Z, T, N = skin(s, m, r, LESS, 2.2); crisp = lambda X, Y: sst(17, 34, Y - 6 * np.sin(X * .028 + .6)) * (1 - .8 * sst(45, 100, np.abs(X)))
    ia, ix, iy, f, v = fibres(s, lambda x: 17 + 6 * np.sin(x * .028 + .6), lambda x: 12 + 0 * x, -124, 124, 23, .45, 1.1, (46, 3.4)); finish(s, name, Z, T, N, 7, 6, crisp, ink, 1.7, seed, torn=1.2, ice=(ia * .85, ix, iy, icecol(ink, f, v, .3), .5))

def heap(px, name="sky/heap", seed=21, ink=NIGHT):
    """a fair-weather giant: heaped, bright-crowned, flat at the foot"""
    s = Sheet(190, 100, px, -7, seed); r = np.random.default_rng(seed)
    m = column(r, -8, 84, 8, 19, 12, 7, 9) + column(r, 20, 66, 8, 16, 10, 5, 8) + column(r, -38, 54, 8, 14, 9, 4, 7) + column(r, 48, 40, 7, 12, 7, 3, 6) + column(r, -62, 28, 7, 10, 6, 0, 5) + row(r, 20, -80, 78, lambda x: 17, 7, 6, 10)
    Z, T, N = skin(s, m, r); finish(s, name, Z, T, N, 5, 4, lambda X, Y: sst(12, 34, Y) * (1 - .35 * sst(20, 80, X)), ink, 1.7, seed)

def bank(px, name="sky/bank", seed=34, ink=NIGHT):
    """the low bank at the edge of the sea"""
    s = Sheet(300, 58, px, -6, seed); r = np.random.default_rng(seed); heads = [(-104, 9, 7), (-88, 15, 8), (-60, 7, 6), (-38, 13, 7), (-22, 22, 10), (-4, 12, 7), (22, 24, 9), (38, 33, 12), (58, 20, 9), (84, 9, 6), (102, 14, 8)]
    top = lambda x: (9 + max(h * math.exp(-((x - c) / w) ** 2) for c, h, w in heads)) * max(0, 1 - (abs(x) / 150) ** 4) ** .8
    m = row(r, 210, -136, 134, top, 6, 3.2, 8, 6); Z, T, N = skin(s, m, r, PUFF if "PUFF" in globals() else LESS, 1.2, .4, 9); ia, ix, iy, f, v = fibres(s, lambda x: 7 + 1.5 * np.sin(x * .04), lambda x: 1 + 7 * np.clip(1 - np.abs(x / 150) ** 3, 0, 1), -149, 149, 9, .70, 1., (70, 3.0))
    finish(s, name, Z, T, N, 4, 3, lambda X, Y: sst(9, 24, Y) * (1 - .7 * sst(90, 145, np.abs(X))), ink, 1.6, seed, ice=(ia * .9, ix, iy, icecol(ink, f, v, .3), .75))

def shelf(px, name="sky/shelf", seed=45, ink=NIGHT):
    """a long quiet shelf: small heads on a level floor, combed away at both ends"""
    s = Sheet(250, 52, px, -8, seed); r = np.random.default_rng(seed); top = lambda x: 9 + 20 * max(0, 1 - (x / 105) ** 2) ** .7 * (.55 + .45 * math.sin(x * .10 + 2))
    m = row(r, 80, -96, 92, top, 7, 4.5, 9, 5); Z, T, N = skin(s, m, r, LESS, 1.3, .4, 8); ia, ix, iy, f, v = fibres(s, lambda x: 9 + .02 * x + 2 * np.sin(x * .03), lambda x: 9 * (1 - .5 * np.abs(x) / 125), -123, 123, 17, .75, 1.1, (60, 3.4))
    finish(s, name, Z, T, N, 4, 3.5, lambda X, Y: sst(9, 22, Y) * (1 - .85 * sst(35, 92, np.abs(X))), ink, 1.6, seed, ice=(ia * .9, ix, iy, icecol(ink, f, v, .4), .6))

def torn(px, name="sky/torn", seed=57, ink=NIGHT):
    """mares' tails and rags: what the wind leaves"""
    s = Sheet(270, 70, px, -4, seed); r = np.random.default_rng(seed); m = []
    for c, t, b, x0, x1, q in ((20, .05, 3, -78, -22, 3.6), (36, .06, 4, 22, 92, 2.9), (50, .05, 2, -26, 34, 2.6)):          # knots of thicker cloud, strung along their own streak
        m += [(x, c + t * x + b * math.sin(x * .025 + c) + r.uniform(-.8, 1.2), r.uniform(-2, 2), q * (1 - u * u) ** .7 * r.uniform(.5, 1.15) + .6) for u in np.linspace(-1, 1, 24) for x in ((x0 + x1) / 2 + (x1 - x0) / 2 * u,)]
    Z, T, N = skin(s, m, r, LESS, 2.4, .7, 8); A = [fibres(s, (lambda c, t, b: lambda x: c + t * x + b * np.sin(x * .025 + c))(c, t, b), (lambda w: lambda x: w + 0 * x)(w), a, e, sd, d, 1.15, (58, 3.0)) for c, t, b, w, a, e, sd, d in ((20, .05, 3, 10, -132, 60, 3, .5), (36, .06, 4, 9, -60, 133, 4, .45), (50, .05, 2, 6, -90, 90, 6, .3))]
    w = np.stack([q[0] for q in A]); ia = 1 - np.prod(1 - w * .85, 0); tot = np.maximum(w.sum(0), 1e-3); av = lambda i: (w * np.stack([q[i] for q in A])).sum(0) / tot
    finish(s, name, Z, T, N, 2, 3, lambda X, Y: .25 + 0 * X, ink, 1.4, seed, torn=.9, edge=.8, ice=(ia, av(1), av(2), icecol(ink, av(3), av(4), .5), .45))

def anvil(px, name="sky/anvil", seed=66, ink=NIGHT):
    """a far thunderhead over the sea, its top blown out into a blade"""
    s = Sheet(214, 112, px, -7, seed); r = np.random.default_rng(seed); m = column(r, -26, 86, 9, 17, 13, 12, 11) + column(r, 6, 70, 8, 14, 10, 8, 8) + column(r, -52, 46, 8, 12, 8, 4, 7) + column(r, 32, 38, 7, 11, 7, 3, 6) + row(r, 18, -80, 56, lambda x: 15, 7, 6, 9)
    Z, T, N = skin(s, m, r); sp = lambda x: 83 + .10 * (x + 10) - 5 * sst(20, 104, x) - 6 * np.exp(-((x + 14) / 26) ** 2); th = lambda x: 13 * sst(-92, -18, x) * (1 - .72 * sst(0, 104, x)) + 1.2 + 9 * np.exp(-((x + 14) / 24) ** 2)
    ia, ix, iy, f, v = fibres(s, sp, th, -80, 106, 90, .85, 1.05); over = sst(70, 86, s.Y + 5 * f); finish(s, name, Z, T, N, 5, 4, lambda X, Y: sst(12, 36, Y) * (1 - .4 * sst(0, 50, X)), ink, 1.7, seed, ice=(ia * .96, ix, iy, icecol(ink, f, v), over))

CLOUDS = {"coast/cloud_tower": (cloud_tower, 1920), "coast/cloud_wall": (cloud_wall, 2048), "coast/cloud_roll": (cloud_roll, 1792), "sky/heap": (heap, 1536), "sky/bank": (bank, 1792), "sky/shelf": (shelf, 1536), "sky/torn": (torn, 1536), "sky/anvil": (anvil, 1792)}
if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q[0] != "-"]; dr = "--draft" in sys.argv
    for n in a or CLOUDS: fn, px = CLOUDS[n]; fn(px * (.42 if dr else 1), n)
