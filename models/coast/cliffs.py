#!/usr/bin/env python3
"""cliffs.py [name ...] [--draft] : the chalk of act 3, sculpted as a relief seen square on, then painted.

Everything is height towards the viewer, z(x, y) in metres: buttresses and gullies first, then beds that wander and break,
then joints, falls of rubble, turf that hangs over the lip, and a foot of rocks, weed, wet and broken water.
Sky light and hollows are measured on the relief itself; tools/cards.py lays the brush strokes."""
import json, math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clouds import P, Sheet, sst, blur, ROOT
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)
def mix(a, b, t): t = t[..., None] if np.ndim(t) == 2 and (np.ndim(a) in (1, 3) or np.ndim(b) in (1, 3)) else t; return a + (np.asarray(b, np.float32) - a) * t
def ridge(n): return 1 - np.abs(n) * 2.
def cells(s, sx, sy, seed, X, Y, jit=.9):
    """worley: distance to the nearest and second stone, and the stone's own number"""
    r = np.random.default_rng(seed); G = 257; px, py, idn = [r.random((G, G), np.float32) for _ in range(3)]; u, v = X / sx + 1e3, Y / sy + 1e3; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
    d1 = np.full(X.shape, 9., np.float32); d2 = d1.copy(); who = np.zeros_like(d1)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            gx, gy = (iu + a) % G, (iv + b) % G; d = np.hypot(iu + a + .5 + jit * (px[gy, gx] - .5) - u, iv + b + .5 + jit * (py[gy, gx] - .5) - v).astype(np.float32); nr = d < d1
            d2 = np.where(nr, d1, np.minimum(d2, d)); who = np.where(nr, idn[gy, gx], who); d1 = np.where(nr, d, d1)
    return d1, d2, who
def sky(s, z, on, dirs=14, reach=9.):
    """how much of the sky each spot sees: horizon sampling over the relief, the upper half of the sky brighter"""
    k = s.k; f = max(1, int(round(s.W / 900))); small = lambda q: cv2.resize(q, (s.W // f, s.H // f), interpolation=cv2.INTER_AREA); zz = small(z.astype(np.float32)); h, w = zz.shape; kk = k / f
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); tot = np.zeros_like(zz); ws = 0
    for i in range(dirs):
        a = 2 * math.pi * (i + .5) / dirs; c, q = math.cos(a), math.sin(a); wt = .55 + .45 * q; hz = np.zeros_like(zz)
        for t in (.18, .4, .8, 1.5, 2.8, 5., reach):
            y = gy - q * t * kk; x = gx + c * t * kk; o = cv2.remap(zz, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); hz = np.maximum(hz, (o - zz) / t * (1 - .5 * t / reach))
        tot += wt * (1 - hz / np.sqrt(1 + hz * hz)); ws += wt
    return cv2.resize(tot / ws, (s.W, s.H), interpolation=cv2.INTER_CUBIC)

def turf_ink(s, X, Y, seed): a = np.clip(.5 + .5 * s.noise(7, 4, seed), 0, 1); b = np.clip(.5 + .5 * s.noise(1.2, .8, seed + 1, 4), 0, 1); return mix(mix(np.array([.095, .135, .040], np.float32) * np.ones(X.shape + (3,), np.float32), (.27, .255, .085), a * .9), (.40, .33, .15), sst(.62, .9, b) * .7) * (.75 + .5 * b)[..., None]

def chalk(px, name, w, h, lip, seed, ends, dip=.055, fall=(), hole=None, taper=None, foot=1., low=-1.0, stroke=1.0, bold=1., rocks=None, plates=1.):
    """lip(X): height of the turf edge. ends: x of both ends of the rock at the water (None: runs on). hole: signed distance of an arch, metres, > 0 inside the rock."""
    s = Sheet(w, h, px, low, seed); X, Y = s.X, s.Y; N = s.noise; w1, w2 = s.warp(1.6, 9, 3); Xa, Ya = X + w1, Y + w2 * .7
    L = lip(X) + .55 * N(3.2, 3.2, 5, 4) * 1.0 + .22 * N(.9, .9, 6, 3)
    # ---- the big shape: buttresses with gullies between, leaning back as they rise
    bt = ridge(N(17, 60, 11, 3, .5, Xa + .12 * Y, Y)); b2 = ridge(N(6.5, 26, 12, 3, .5, Xa + .10 * Y, Y)); z = bold * (3.6 * bt + 1.5 * b2) - .15 * Y + .7 * N(5, 5, 13, 4)
    # ---- beds of chalk: thick and thin, dipping, bent, stepping back; each bed breaks where it likes
    yb = Y + dip * X + 1.5 * N(46, 46, 21, 3) + .42 * N(7, 7, 22, 3) + .10 * N(1.6, 1.6, 23, 2); r = np.random.default_rng(seed + 77); e = np.cumsum(r.choice((.55, .8, 1.15, 1.7, 2.4), 90, p=(.2, .25, .25, .2, .1)) * r.uniform(.8, 1.2, 90)) - 20
    i = np.clip(np.searchsorted(e, yb.ravel()).reshape(yb.shape), 1, 88); a0, a1 = e[i - 1], e[i]; t = (yb - a0) / (a1 - a0); jut = r.uniform(-1, 1, 91).astype(np.float32); hard = r.random(91).astype(np.float32)
    step = jut[i] + (jut[np.minimum(i + 1, 90)] - jut[i]) * sst(.80, 1., t); near = np.minimum(yb - a0, a1 - yb); show = np.clip(.30 + .9 * N(11, 5, 25, 4), 0, 1.25)          # some faces show their beds, some are scoured clean
    z += .55 * step * show - .20 * show * sst(.14, .0, near) * (.4 + .6 * hard[i])
    # ---- joints: upright cracks that stop at the beds, so blocks lean out of the wall; then small flaking
    wj = r.uniform(1.5, 4.6, 91).astype(np.float32)[i]; oj = r.uniform(0, 9, 91).astype(np.float32)[i]; uj = (Xa + .5 * w2 + .5 * N(1.7, 2.6, 30, 4) + oj) / wj; ij = np.floor(uj); fj = uj - ij; who = np.modf(np.abs(np.sin(ij * 12.9898 + i * 78.233) * 43758.547))[0].astype(np.float32); dj = np.minimum(fj, 1 - fj) * wj
    f1, f2, wh2 = cells(s, .95, 1.35, seed + 2, Xa + .25 * N(2, 2, 31, 3), Ya); rough = np.clip(.40 + .9 * N(9, 7, 33, 3), 0, 1.1); crack = sst(.16, .0, dj) * sst(-.1, .5, N(3.5, 5, 36, 3))
    z += (.50 * (who - .5) - .22 * crack) * rough + .17 * (wh2 - .5) * rough + .24 * N(1.8, 2.6, 34, 5, .6) + .07 * N(.45, .5, 35, 3)
    for cx, cy, rx, ry, dp in fall: q = np.hypot((X - cx + .6 * w1) / rx, (Y - cy + .6 * w2) / ry); z -= dp * sst(1.1, .35, q + .10 * N(2.4, 2.4, 41, 4))     # where a piece has come away
    # ---- outline
    on = L - Y
    if taper is not None: on = smin(on, taper(X, Y) + plates * (.42 * step * show + .22 * (who - .5)) + .55 * N(3.5, 3.5, 43, 4) + .16 * N(.8, .8, 47, 3), 1.2)
    if ends[0] is not None: on = smin(on, X - ends[0] - .20 * Y + .40 * step * show + 1.1 * N(4.5, 6, 44, 4) + .25 * (who - .5) + .16 * N(.8, .8, 47, 3), 2.2)
    if ends[1] is not None: on = smin(on, ends[1] - X - .20 * Y + .40 * step * show + 1.1 * N(4.5, 6, 45, 4) + .25 * (who - .5) + .16 * N(.8, .8, 47, 3), 2.2)
    if hole is not None: hd = hole(X + .35 * w1, Y + .2 * w2) + plates * .24 * step * show + .40 * N(2.6, 2.6, 46, 4) + .12 * (who - .5) + .10 * N(.7, .7, 48, 3); on = smin(on, hd, .8)
    z -= 2.6 * np.exp(-np.maximum(on, 0) / .9) + 1.4 * np.exp(-np.maximum(on, 0) / 3.2)                   # it turns away from us at every edge
    # ---- turf: hangs over the lip in tongues, soft
    tg = L - Y - (1.0 + 1.5 * np.clip(N(4.2, 2, 51, 4), -.6, 1.6) + .7 * np.clip(N(1.1, .8, 52, 3), 0, 2)); green = sst(.25, -.15, tg); z = np.where(green > 0, z + green * (.45 + .25 * N(1.3, .5, 53, 4)) + green * (L - Y) * .15, z)
    ledgeg = sst(.55, .95, N(5, 1.2, 54, 4)) * sst(.10, .45, step * show) * sst(L - 10, L - 2, Y) * .85                                          # thrift and grass on the broad ledges
    # ---- fallen chalk in cones under the gullies, then boulders, then the sea's own rocks
    r1, r2, rw = cells(s, 1.5, 1.05, seed + 3, X + .2 * w1, Y); q1, q2, qw = cells(s, .62, .45, seed + 4, X + .1 * w1, Y); cone = foot * (1.15 + 2.5 * np.clip(-N(13, 40, 55, 2) + .15, 0, 1.2) + .7 * N(3, 9, 56, 3) + 1.1 * np.clip((r1 * 0 + rw - .55), 0, 1)); rub = sst(.28, -.18, Y - cone + .5 * (r1 - .4))
    zr = 4.2 * bold - (Y - low) * 1.05 + .95 * np.sqrt(np.clip(1 - (r1 / .78) ** 2, 0, 1)) * (.4 + .8 * rw) + .32 * np.sqrt(np.clip(1 - (q1 / .75) ** 2, 0, 1)) + .10 * N(.5, .5, 57, 3); rub *= sst(-.4, .5, on) if hole is not None or taper is not None else 1.; zr = zr + bold * 1.2 * bt; z = z * (1 - rub) + np.maximum(z, zr) * rub
    al = sst(-.03, .05, on)
    # rocks stand clear of the wall at the foot, so nothing ends in a straight cut
    rk = np.zeros_like(z); R = np.random.default_rng(seed + 9); x0, x1 = rocks or (ends[0], ends[1]); spots = []
    for j in range(int((x1 - x0) * 1.5)):
        u = R.random(); x = x0 - 2.6 + (x1 - x0 + 5.2) * u; rr = (.35 + 1.25 * R.random() ** 2.2) * (1. if x0 + 1 < x < x1 - 1 else .8)
        if hole is not None and hole(np.array([[x - rr * .8]]), np.array([[1.2]]))[0, 0] < .1: continue
        if hole is not None and hole(np.array([[x + rr * .8]]), np.array([[1.2]]))[0, 0] < .1: continue
        spots.append((x, low + .75 + .4 * R.random(), rr, rr * R.uniform(.55, .95), R.random()))
    zz = z.copy(); tone = np.zeros_like(z)
    for x, y, rx, ry, g in spots:
        a = R.uniform(-.35, .35); dx = (X - x) * math.cos(a) + (Y - y) * math.sin(a); dy = -(X - x) * math.sin(a) + (Y - y) * math.cos(a); q = 1 - (np.abs(dx / rx) ** 2.6 + np.abs(dy / ry) ** 2.4) - .30 * (r1 - .4) * 0 - .22 * N(.9, .9, 61, 3); hit = q > 0
        zt = 5.4 * bold + ry * np.sqrt(np.clip(q, 0, 1)) - .5 * (Y - low) + .10 * N(.35, .35, 62, 3); up = hit & (zt > zz); zz = np.where(up, zt, zz); tone = np.where(up, g + .01, tone); al = np.maximum(al, sst(0, .10, q) * (Y > low))
    z = zz
    # ---- measure
    k = s.k; seen = al > .4; zf = P.bleed(np.dstack([np.where(seen, z, 0)] * 3), seen.astype(np.float32))[..., 0]; vis = sky(s, zf, seen); ao = np.clip((vis - .10) / .66, 0, 1) ** .85
    def nrm(q, a): g = blur(q, a * k) if a else q; return -cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) * k / 8, cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) * k / 8
    a1, a2 = nrm(zf, 0); c1, c2 = nrm(zf, .22); nx, ny = .5 * a1 + .5 * c1, .5 * a2 + .5 * c2; ny = ny + .10; ny += .55 * green + .4 * ledgeg; q = np.sqrt(nx * nx + ny * ny); g = np.where(q > 1e-4, (q / np.sqrt(1 + q * q)) / np.maximum(q, 1e-4), 1); nx, ny = nx * g, ny * g
    # ---- colour: chalk is never white: cream, grey and blue, stained by what runs down it
    big = np.clip(.5 + .6 * N(14, 10, 71, 4), 0, 1); col = mix(np.ones(X.shape + (3,), np.float32) * np.array([.93, .885, .77], np.float32), (.66, .685, .72), big); col *= (.90 + .18 * hard[i] * show + .20 * (who - .5) * rough + .12 * (wh2 - .5) * rough + .12 * N(2.2, 1.2, 72, 5))[..., None]
    st = np.clip(N(1.5, 26, 73, 4, .6, Xa, Y), -1, 1.5); col = mix(col, (.60, .43, .21), .55 * sst(.18, .85, st) * sst(L - 16, L - 2, Y + 3 * N(4, 30, 74, 3))); col = mix(col, (.38, .405, .45), .48 * sst(.22, .9, N(1.1, 20, 75, 4, .6, Xa, Y)))
    col = mix(col, (.58, .53, .36), .32 * sst(.2, .9, N(6, 6, 76, 4))); flint = sst(.085, .02, np.abs(near - .10)) * sst(.05, .5, N(3.2, .7, 77, 4)) * (hard[i] > .35) * show; col = mix(col, (.085, .095, .125), .85 * np.clip(flint, 0, 1))
    col = mix(col, (.36, .35, .34), .45 * crack * rough); wet = foot * 1.7 + .7 * N(5, 9, 78, 3); col = mix(col, (.205, .195, .125), .80 * sst(wet + 1.5, wet - .3, Y)); col = mix(col, (.050, .062, .042), .92 * sst(1.15, .1, Y + .35 * N(1.6, 1, 79, 4)))
    fresh = np.zeros_like(z)
    for cx, cy, rx, ry, dp in fall: fresh = np.maximum(fresh, sst(1.05, .5, np.hypot((X - cx + .6 * w1) / rx, (Y - cy + .6 * w2) / ry) + .10 * N(2.4, 2.4, 41, 4)))
    col = mix(col, (.98, .96, .90), .60 * fresh * sst(1.5, 3, Y)); rc = mix(np.ones_like(col) * np.array([.84, .81, .72], np.float32), (.50, .52, .53), rw) * (.8 + .4 * qw)[..., None]; rc = mix(rc, (.17, .17, .10), .8 * sst(2.0, .5, Y + .5 * N(3, 3, 80, 3))); col = mix(col, rc, rub * .9)
    kelp = np.clip(.5 + .7 * N(.8, .5, 81, 4), 0, 1); rk_ = mix(np.ones_like(col) * np.array([.115, .120, .125], np.float32), (.10, .105, .030), kelp) * (.7 + .7 * tone)[..., None]; rk_ = mix(rk_, (.42, .41, .37), .35 * sst(.5, 1.3, Y) * sst(.1, .8, N(.7, .7, 82, 3))); col = np.where((tone > 0)[..., None], rk_, col)
    G_ = turf_ink(s, X, Y, 83); gm = np.clip(green + ledgeg, 0, 1) * (tone == 0); col = mix(col, G_, gm); tr = .42 * green * np.exp(-np.maximum(L - Y, 0) / .7) + .10 * gm
    rough_ = np.where(tone > 0, .42, .90) - .35 * sst(1.6, .2, Y); occ = (.36 + .64 * ao)[..., None] ** np.array([1.05, 1., .93], np.float32); col = np.clip(col * occ * (1 + ny[..., None] * .12), 0, 1)
    # ---- grass standing up along the edge: blades, one by one
    al, col, nx, ny, tr = blades(s, al, col, nx, ny, tr, L, on, seed)
    # ---- the sea at its foot: it breaks white against the rock and drains back in lace
    F = N(1.1, .42, 91, 5, .62, X + .5 * w1, Y); line = .12 + .26 * N(4, 9, 92, 3) + .30 * np.clip(N(1.3, 3, 93, 3), 0, 2); fo = sst(.30, -.22, Y - line - .30 * F) * sst(-.55, .25, F + .55 * sst(line, line - .8, Y)); near_ = cv2.dilate(al, np.ones((int(k * .5) | 1, int(k * 2.2) | 1), np.uint8)); near_ = blur(near_, .5 * k); fo = fo * sst(.15, .8, near_)
    jets = np.zeros_like(z)
    for x, y, rx, ry, g in spots:                                                        # where a swell has just hit: a heap of thrown water with torn edges
        if g < .78: continue
        hgt = .7 + 1.5 * R.random() * (.5 + .5 * rx); wd = hgt * R.uniform(.7, 1.1); q = np.hypot((X - x) / wd * (1.25 - .25 * np.clip(Y / hgt, 0, 1)), np.maximum(Y, 0) / hgt); jets = np.maximum(jets, sst(.30, -.30, q - .62 + .42 * N(.55, .75, 95, 5, .62) + .16 * N(.16, .30, 96, 3)) * sst(1.6, .5, q))
    jets *= .9; fo = np.clip(np.maximum(fo, jets), 0, 1); fcol = mix(np.ones_like(col) * np.array([.80, .84, .84], np.float32), (.40, .56, .56), np.clip(.5 - .7 * F, 0, 1) * .6)
    col = mix(col, fcol, fo); al2 = np.maximum(al * sst(low - .02, low + .30, Y + .18 * F), fo); nx = nx * (1 - fo) + fo * .25 * F; ny = ny * (1 - fo) + fo * .35; tr = np.maximum(tr * (1 - fo), fo * .55); ao = ao * (1 - fo) + fo; rough_ = rough_ * (1 - fo) + .8 * fo
    return lay(s, name, al2, nx, ny, ao, tr, rough_, col, zf, stroke, seed)

def blades(s, al, col, nx, ny, tr, L, on, seed):
    """turf seen against the sky: every blade is one flick"""
    R = np.random.default_rng(seed + 31); k = s.k; W, H = s.W, s.H; A = (al * 255).astype(np.uint8); C = (np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).copy(); m = np.zeros((H, W), np.uint8)
    top = np.where((al > .5).any(0), (al > .5).argmax(0), -1); cols = np.where(top > 0)[0]; Lx = L[0] if L.ndim == 1 else None
    if len(cols):
        for j in range(int(len(cols) / k * 26)):
            x = int(cols[R.integers(len(cols))]); y = top[x]; yl = s.h + s.low - y / k
            if abs(yl - L[min(y + 2, H - 1), x]) > 1.4: continue
            hg = (.18 + .45 * R.random() ** 1.6) * k; ln = R.normal(.35, .35); g = R.uniform(.5, 1.25); c = np.array([.10, .14, .045]) * g if R.random() < .6 else np.array([.36, .29, .12]) * g; c = tuple(int(q) for q in np.clip(c, 0, 1) ** (1 / 2.2) * 255); y += int(R.uniform(0, .5) * k)
            p = np.array([[x, y + 2], [x + ln * hg * .35, y - hg * .6], [x + ln * hg, y - hg]], np.float32); cv2.polylines(C, [np.int32(p * 8)], False, c, max(1, int(.045 * k)), cv2.LINE_AA, 3); cv2.polylines(m, [np.int32(p * 8)], False, 255, max(1, int(.045 * k)), cv2.LINE_AA, 3)
    q = m.astype(np.float32) / 255; al = np.maximum(al, q); col = np.where((q > .1)[..., None], (C.astype(np.float32) / 255) ** 2.2, col); return al, col, nx * (1 - q), ny * (1 - q) + .5 * q, np.maximum(tr, q * .6)

def lay(s, name, a, nx, ny, ao, tr, rough, col, zf, stroke, seed, detail=1.15, relief=1.5, ragged=.9, ground=False, sat=1.05):
    """into tools/cards.py's hands: the same painter every other card has"""
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .02, 1)); n = np.dstack([nx, ny, nz]).astype(np.float32); al = np.clip(a, 0, 1).astype(np.float32); g = P.lum(col)[..., None]; col = np.maximum(g + (col - g) * sat, 0); st = stroke * s.W / 2048
    pc, hgt, ang = P.paint(np.clip(P.bleed(col.astype(np.float32), (al > .3).astype(np.float32)), 0, 1), al, n, seed, st, detail); r = np.random.default_rng(seed + 9); bri = P.lic(blur(r.normal(0, 1, al.shape).astype(np.float32), .7), ang, 12); bri /= bri.std() + 1e-6; pc = np.clip(pc * (1 + .022 * bri[..., None]), 0, 1)
    thin = 4 * al * (1 - al); al = np.clip(al + thin * .10 * bri * ragged, 0, 1); h = hgt + bri * .055; sx, sy = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1) / 8; X_, Y_ = nx - sx * relief, ny + sy * relief; q = 1 / np.sqrt(X_ ** 2 + Y_ ** 2 + nz ** 2 + 1e-6)
    ys, xs = np.where(al > .02); p = 4; y0, y1 = max(0, ys.min() - p), s.H; x0, x1 = max(0, xs.min() - p), min(s.W, xs.max() + p); y0 = max(0, y1 - (y1 - y0 + 3) // 4 * 4); x1 = x0 + (x1 - x0) // 4 * 4; c = (slice(y0, y1), slice(x0, x1)); m = np.clip(al, 0, 1); on = (m > .3).astype(np.float32); lo, hi = np.percentile(zf[m > .5], (1, 99))
    B = lambda v: P.bleed(np.dstack([v] * 3).astype(np.float32), on)[..., 0]; ex = np.dstack([np.zeros_like(m), np.clip(B(tr), 0, 1), np.clip((zf - lo) / max(hi - lo, 1e-3), 0, 1)]).astype(np.float32)[c]; base = os.path.join(P.CARDS, name)
    P.put(base + "_col.png", np.dstack([P.bleed(pc.astype(np.float32), on), m])[c]); P.put(base + "_nrm.png", np.dstack([B(X_ * q * .5 + .5), B(Y_ * q * .5 + .5), np.clip(B(rough) + .02 * bri, .05, 1), np.clip(B(ao), 0, 1)])[c]); P.put(base + "_ext.png", cv2.resize(ex, (ex.shape[1] // 2, ex.shape[0] // 2), interpolation=cv2.INTER_AREA))
    H, W = m[c].shape; k = s.k; info = dict(card=name, size=[W, H], aspect=round(H / W, 4), w=round(W / k, 3), h=round(H / k, 3), x=round((x0 + x1) / 2 / k - s.w / 2, 3), y=round(s.h + s.low - y1 / k, 3)); os.makedirs(os.path.join(P.PREV, os.path.dirname(name)), exist_ok=True); json.dump(info, open(os.path.join(P.PREV, name + ".json"), "w")); print(json.dumps(info), flush=True)

def cliff_a(px, n): chalk(px, n, 57, 27, lambda x: 21.5 + 1.6 * np.sin(x * .16 + 1) + .9 * np.sin(x * .41) - 15.5 * sst(2, 25, x) ** 1.25 - 2.2 * sst(-14, -24, x), 3, (-23.4, 23.6), fall=((-9, 8.5, 3.6, 6.2, 2.2), (6.5, 4, 2.6, 4.2, 1.8), (-17, 14, 2, 3, 1.1)))
def cliff_b(px, n): chalk(px, n, 53, 21, lambda x: 15.6 + 1.2 * np.sin(x * .19) + .8 * np.sin(x * .5 + 2) - 10.5 * sst(-1, -22, x) ** 1.3 - 2.4 * np.exp(-((x - 7) / 3.4) ** 2), 17, (-21.8, 21.6), dip=-.07, fall=((13.5, 6.5, 3.2, 4.6, 2.0), (-4, 3.2, 2.2, 3.4, 1.7), (3, 11, 1.8, 2.4, 1.0)))
def stack(px, n):
    # the drum stands on two legs: the opening is 8.4 wide and 10.5 high above the water, about x = 3
    ho = lambda X, Y: (np.sqrt(((X - 3.0) / 4.65) ** 2 + (np.maximum(Y - 3.6, 0) / 7.3) ** 2) - 1) * 4.6
    chalk(px, n, 35, 27.5, lambda x: 23.2 + .7 * np.sin(x * .6) - .030 * (x + 3.5) ** 2 - 1.6 * sst(3, 9, x), 29, (None, None), dip=.09, fall=((-6.5, 12, 2.2, 4, 1.4), (7, 15, 1.6, 2.4, 1.0)), hole=ho, taper=lambda X, Y: 11.9 - .235 * Y + 1.1 * np.sin(Y * .33) - np.abs(X + .7 - .05 * Y), foot=.75, bold=.8, rocks=(-11.5, 12.5), plates=.7)
CARDS = {"coast/cliff_a": (cliff_a, 2048), "coast/cliff_b": (cliff_b, 2048), "coast/stack": (stack, 1536)}
if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q[0] != "-"]; dr = "--draft" in sys.argv
    for n in a or CARDS: fn, px = CARDS[n]; fn(px * (.5 if dr else 1), n)
