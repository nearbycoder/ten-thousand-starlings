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

CHALK = dict(a=(.93, .885, .77), b=(.66, .685, .72), s1=(.60, .43, .21), s2=(.38, .405, .45), s3=(.58, .53, .36), flint=1., fresh=(.98, .96, .90), r1=(.84, .81, .72), r2=(.50, .52, .53), g1=(.095, .135, .040), g2=(.27, .255, .085), foam=(.80, .84, .84))
WARM = dict(a=(.86, .66, .47), b=(.62, .50, .43), s1=(.58, .29, .13), s2=(.36, .31, .32), s3=(.66, .44, .24), flint=.25, fresh=(.93, .76, .58), r1=(.74, .57, .42), r2=(.44, .37, .34), g1=(.070, .100, .040), g2=(.19, .19, .075), foam=(.80, .80, .82))
GREY = dict(a=(.60, .56, .54), b=(.38, .38, .43), s1=(.40, .29, .20), s2=(.70, .69, .65), s3=(.33, .32, .27), flint=.3, fresh=(.68, .63, .58), r1=(.42, .40, .39), r2=(.26, .27, .30), g1=(.075, .105, .055), g2=(.17, .18, .09), foam=(.72, .78, .84))
def turf_ink(s, X, Y, seed, pal=CHALK): a = np.clip(.5 + .5 * s.noise(7, 4, seed), 0, 1); b = np.clip(.5 + .5 * s.noise(1.2, .8, seed + 1, 4), 0, 1); return mix(mix(np.array(pal['g1'], np.float32) * np.ones(X.shape + (3,), np.float32), pal['g2'], a * .9), (.40, .33, .15), sst(.62, .9, b) * .7) * (.75 + .5 * b)[..., None]

def chalk(px, name, w, h, lip, seed, ends, dip=.055, fall=(), hole=None, taper=None, foot=1., low=-1.0, stroke=1.0, bold=1., rocks=None, plates=1., pal=CHALK, scrub=0, plants=(), unit=1., wild=1., surf=1., turf=1.):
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
    tg = L - Y - (1.0 + 1.5 * np.clip(N(4.2, 2, 51, 4), -.6, 1.6) + .7 * np.clip(N(1.1, .8, 52, 3), 0, 2)); green = sst(.25, -.15, tg) * turf; z = np.where(green > 0, z + green * (.45 + .25 * N(1.3, .5, 53, 4)) + green * (L - Y) * .15, z)
    ledgeg = sst(.55, .95, N(5, 1.2, 54, 4)) * sst(.10, .45, step * show) * sst(L - 10, L - 2, Y) * .85 * turf                                          # thrift and grass on the broad ledges
    # ---- fallen chalk in cones under the gullies, then boulders, then the sea's own rocks
    r1, r2, rw = cells(s, 1.5, 1.05, seed + 3, X + .2 * w1, Y); q1, q2, qw = cells(s, .62, .45, seed + 4, X + .1 * w1, Y); cone = foot * (1.15 + 2.5 * np.clip(-N(13, 40, 55, 2) + .15, 0, 1.2) + .7 * N(3, 9, 56, 3) + 1.1 * np.clip((r1 * 0 + rw - .55), 0, 1)); rub = sst(.28, -.18, Y - cone + .5 * (r1 - .4))
    zr = 4.2 * bold - (Y - low) * 1.05 + .95 * np.sqrt(np.clip(1 - (r1 / .78) ** 2, 0, 1)) * (.4 + .8 * rw) + .32 * np.sqrt(np.clip(1 - (q1 / .75) ** 2, 0, 1)) + .10 * N(.5, .5, 57, 3); rub *= sst(-.4, .5, on) if hole is not None or taper is not None else 1.; zr = zr + bold * 1.2 * bt; z = z * (1 - rub) + np.maximum(z, zr) * rub
    al = sst(-.03, .05, on)
    # rocks stand clear of the wall at the foot, so nothing ends in a straight cut
    rk = np.zeros_like(z); R = np.random.default_rng(seed + 9); x0, x1 = rocks or (ends[0], ends[1]); spots = []
    for j in range(int((x1 - x0) * 1.5)):
        u = R.random(); x = x0 - 2.6 + (x1 - x0 + 5.2) * u; rr = (.35 + 1.25 * R.random() ** 2.2) * (1. if x0 + 1 < x < x1 - 1 else .8); x = float(np.clip(x, .7 + 1.25 * rr - w / 2, w / 2 - .7 - 1.25 * rr))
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
    big = np.clip(.5 + .6 * N(14, 10, 71, 4), 0, 1); col = mix(np.ones(X.shape + (3,), np.float32) * np.array(pal['a'], np.float32), pal['b'], big); col *= (.90 + .18 * hard[i] * show + .20 * (who - .5) * rough + .12 * (wh2 - .5) * rough + .12 * N(2.2, 1.2, 72, 5))[..., None]
    st = np.clip(N(1.5, 26, 73, 4, .6, Xa, Y), -1, 1.5); col = mix(col, pal['s1'], .55 * sst(.18, .85, st) * sst(L - 16, L - 2, Y + 3 * N(4, 30, 74, 3))); col = mix(col, pal['s2'], .48 * sst(.22, .9, N(1.1, 20, 75, 4, .6, Xa, Y)))
    col = mix(col, pal['s3'], .32 * sst(.2, .9, N(6, 6, 76, 4))); flint = sst(.085, .02, np.abs(near - .10)) * sst(.05, .5, N(3.2, .7, 77, 4)) * (hard[i] > .35) * show; col = mix(col, (.085, .095, .125), .85 * pal['flint'] * np.clip(flint, 0, 1))
    col = mix(col, (.36, .35, .34), .45 * crack * rough); wet = foot * 1.7 + .7 * N(5, 9, 78, 3); col = mix(col, (.205, .195, .125), .80 * sst(wet + 1.5, wet - .3, Y)); col = mix(col, (.050, .062, .042), .92 * sst(1.15, .1, Y + .35 * N(1.6, 1, 79, 4)))
    fresh = np.zeros_like(z)
    for cx, cy, rx, ry, dp in fall: fresh = np.maximum(fresh, sst(1.05, .5, np.hypot((X - cx + .6 * w1) / rx, (Y - cy + .6 * w2) / ry) + .10 * N(2.4, 2.4, 41, 4)))
    col = mix(col, pal['fresh'], .60 * fresh * sst(1.5, 3, Y)); rc = mix(np.ones_like(col) * np.array(pal['r1'], np.float32), pal['r2'], rw) * (.8 + .4 * qw)[..., None]; rc = mix(rc, (.17, .17, .10), .8 * sst(2.0, .5, Y + .5 * N(3, 3, 80, 3))); col = mix(col, rc, rub * .9)
    kelp = np.clip(.5 + .7 * N(.8, .5, 81, 4), 0, 1); rk_ = mix(np.ones_like(col) * np.array([.115, .120, .125], np.float32), (.10, .105, .030), kelp) * (.7 + .7 * tone)[..., None]; rk_ = mix(rk_, (.42, .41, .37), .35 * sst(.5, 1.3, Y) * sst(.1, .8, N(.7, .7, 82, 3))); col = np.where((tone > 0)[..., None], rk_, col)
    G_ = turf_ink(s, X, Y, 83, pal); gm = np.clip(green + ledgeg, 0, 1) * (tone == 0); col = mix(col, G_, gm); tr = .42 * green * np.exp(-np.maximum(L - Y, 0) / .7) + .10 * gm
    rough_ = np.where(tone > 0, .42, .90) - .35 * sst(1.6, .2, Y); occ = (.36 + .64 * ao)[..., None] ** np.array([1.05, 1., .93], np.float32); col = np.clip(col * occ * (1 + ny[..., None] * .12), 0, 1)
    # ---- grass standing up along the edge: blades, one by one
    if scrub: al, col, nx, ny, tr, ao = bushes(s, al, col, nx, ny, tr, ao, L, on, zf, seed, scrub, pal)
    elif wild: al, col, nx, ny, tr = blades(s, al, col, nx, ny, tr, L, on, seed, wild)
    em = np.zeros_like(al)
    for q in plants:                                                                              # things that grow or stand here: card, x, height, flip
        c_ = int(np.clip((q[1] + w / 2) * k, 0, s.W - 1)); hw_ = max(1, int((.20 if 'cypress' in str(q[0]) else .11 if callable(q[0]) else .015) * q[2] * k)); tops = [(al[:, j] > .5).argmax() for j in range(max(0, c_ - hw_), min(s.W, c_ + hw_ + 1))]; plant((al, col, nx, ny, tr, ao, em), s, q[0], q[1] + (q[4] if len(q) > 4 else 0), s.h + s.low - max(tops) / k, q[2], q[3], sink=.04 * q[2] + .15)
    # ---- the sea at its foot: it breaks white against the rock and drains back in lace
    F = N(1.1, .42, 91, 5, .62, X + .5 * w1, Y); line = surf * (.02 + .26 * N(4, 9, 92, 3) + .30 * np.clip(N(1.3, 3, 93, 3), 0, 2)); fo = sst(.30, -.22, Y - line - .30 * F * surf) * sst(-.9, -.1, N(5, 5, 94, 3) + .8) * sst(.1, 2.4, w / 2 - np.abs(X) + .8 * F) * sst(-.55, .25, F + .55 * sst(line, line - .8, Y)); near_ = cv2.dilate(al, np.ones((int(k * .5) | 1, int(k * 2.2) | 1), np.uint8)); near_ = blur(near_, .5 * k); fo = fo * sst(.15, .8, near_)
    jets = np.zeros_like(z)
    for x, y, rx, ry, g in spots:                                                        # where a swell has just hit: a heap of thrown water with torn edges
        if g < .78: continue
        hgt = surf * (.6 + 1.0 * R.random() * (.5 + .5 * rx)); wd = hgt * R.uniform(1.3, 2.0); q = np.hypot((X - x) / wd * (1.25 - .25 * np.clip(Y / hgt, 0, 1)), np.maximum(Y, 0) / hgt); jets = np.maximum(jets, sst(.30, -.30, q - .62 + .36 * N(.60, .55, 95, 5, .62) + .16 * N(.16, .30, 96, 3)) * sst(1.6, .5, q))
    jets *= .9 * sst(.15, 1.5, w / 2 - np.abs(X) + .5 * F); fo = np.clip(np.maximum(fo, jets), 0, 1); fcol = mix(np.ones_like(col) * np.array(pal['foam'], np.float32), (.40, .56, .56), np.clip(.5 - .7 * F, 0, 1) * .6)
    col = mix(col, fcol, fo); al2 = np.maximum(al * sst(low - .02, low + .30, Y + .18 * F), fo); nx = nx * (1 - fo) + fo * .25 * F; ny = ny * (1 - fo) + fo * .35; tr = np.maximum(tr * (1 - fo), fo * .55); ao = ao * (1 - fo) + fo; rough_ = rough_ * (1 - fo) + .8 * fo
    return lay(s, name, al2, nx, ny, ao, tr, rough_, col, zf, stroke, seed, em=em, unit=unit)

def bushes(s, al, col, nx, ny, tr, ao, L, on, zf, seed, much, pal):
    """the low southern scrub: round, dark, silver where it turns; along the skyline and wherever a ledge holds soil"""
    R = np.random.default_rng(seed + 51); X, Y, N, k = s.X, s.Y, s.noise, s.k; leaf = N(.42, .36, 101, 4, .62); fine = N(.16, .14, 102, 3); top = (al > .5).argmax(0); z0 = np.full_like(al, -9.); hue = np.zeros_like(al); sel = np.zeros_like(al); flat_ = cv2.GaussianBlur(ny, (0, 0), .4 * k) - .16; spots = []
    for j in range(int(s.w * 1.7 * much)): c = R.integers(4, s.W - 4); yt = s.h + s.low - top[c] / k; spots.append((X[0, c], yt - .25, R.uniform(.35, 1.15))) if al[:, c].max() > .5 and yt > 2.2 else None
    ys, xs = np.where((flat_ > .12) & (al > .9) & (Y > 2.4))
    for j in range(int(s.w * 1.0 * much)):
        if len(ys): q = R.integers(len(ys)); r = .32 + .75 * R.random() ** 1.6; spots += [(X[0, xs[q]] + r * R.normal(0, 1.6), Y[ys[q], 0] + r * R.normal(0, .3), r * R.uniform(.5, 1)) for _ in range(R.integers(2, 7))]
    at = lambda x, y: al[int(np.clip((s.h + s.low - y) * k, 0, s.H - 1)), int(np.clip((x + s.w / 2) * k, 0, s.W - 1))] > .5
    spots = [q for q in spots if at(q[0] - .7 * q[2], q[1] - .5 * q[2]) and at(q[0] + .7 * q[2], q[1] - .5 * q[2])]       # rooted in rock, never in the air
    sh_ = np.zeros_like(al)
    for x, y, r in spots: cv2.ellipse(sh_, (int((x + s.w / 2) * k), int((s.h + s.low - y + .45 * r) * k)), (max(1, int(1.7 * r * k)), max(1, int(1.0 * r * k))), 0, 0, 360, 1, -1)
    wide = np.clip(1.5 * blur(sh_, .75 * k) + .55 * leaf - .12, 0, 1) * (al > .5) * sst(1.2, 2.4, Y); tuft = np.clip(.5 + .8 * N(.18, .42, 103, 4), 0, 1); col = mix(col, mix(np.array(pal['g3'] if 'g3' in pal else (.33, .29, .14), np.float32) * np.ones_like(col), pal['g1'], tuft), .80 * sst(.15, .6, wide))     # dry grass round their feet
    nx = nx + .35 * wide * leaf; ny = ny + .25 * wide * fine; sh_ = blur(np.roll(sh_, int(.22 * k), 0), .22 * k); col *= (1 - .68 * sh_)[..., None]; ao *= 1 - .6 * sh_                       # they sit in their own shade
    for x, y, r in sorted(spots, key=lambda q: -q[1]):
        rx, ry = r * R.uniform(1., 1.7), r * R.uniform(.7, 1.); g = R.random(); sl = (slice(max(0, int((s.h + s.low - y - 1.6 * ry) * k)), max(0, int((s.h + s.low - y + 1.5 * ry) * k))), slice(max(0, int((x - 1.5 * rx + s.w / 2) * k)), max(0, int((x + 1.5 * rx + s.w / 2) * k)))); dx, dy = (X[sl] - x) / rx, (Y[sl] - y) / ry
        if dx.size == 0: continue
        q = 1 - dx * dx - dy * dy * np.where(dy < 0, 2.2, 1) + .55 * leaf[sl] + .22 * fine[sl]; hit = q > 0; sh = np.clip(.42 + .55 * dy + .30 * leaf[sl], .12, 1.1); a = sst(0, .12, q); c3 = mix(np.array(pal['g1'], np.float32) * np.ones(dx.shape + (3,), np.float32), pal['g2'], np.clip(g * .7 + .35 * leaf[sl], 0, 1)) * (.35 + .95 * sh)[..., None]
        col[sl] = mix(col[sl], c3, a); nx[sl] = nx[sl] * (1 - a) + np.clip(dx * .6 + .5 * leaf[sl], -.8, .8) * a; ny[sl] = ny[sl] * (1 - a) + np.clip(dy * .6 + .15 + .4 * fine[sl], -.6, .85) * a; al[sl] = np.maximum(al[sl], a); tr[sl] = tr[sl] * (1 - a) + (.10 + .40 * np.clip(dy, 0, 1)) * a; ao[sl] = ao[sl] * (1 - a) + np.clip(sh, .3, 1) * a
    return al, col, nx, ny, tr, ao

def plant(maps, s, card, x, y, h, flip=False, sink=.3, behind=True, tint=1.):
    """stand another finished card in this one, x and foot y in metres, h tall"""
    al, col, nx, ny, tr, ao, em = maps; b = os.path.join(P.CARDS, str(card)); g = lambda q, c: cv2.cvtColor(cv2.imread(b + q, -1), c).astype(np.float32) / 255
    C, M, E = card() if callable(card) else (g("_col.png", cv2.COLOR_BGRA2RGBA), g("_nrm.png", cv2.COLOR_BGRA2RGBA), g("_ext.png", cv2.COLOR_BGR2RGB)); hh = max(4, int(h * s.k)); ww = max(4, int(hh * C.shape[1] / C.shape[0]))
    rs = lambda q: cv2.resize(q[:, ::-1] if flip else q, (ww, hh), interpolation=cv2.INTER_AREA if hh < q.shape[0] else cv2.INTER_LINEAR); C, M, E = rs(C), rs(M), rs(E); r0 = int((s.h + s.low - y + sink) * s.k) - hh; c0 = int((x + s.w / 2) * s.k - ww / 2); a0, b0 = max(0, -r0), max(0, -c0); a1, b1 = min(hh, s.H - r0), min(ww, s.W - c0)
    if a1 <= a0 or b1 <= b0: return
    sl = (slice(r0 + a0, r0 + a1), slice(c0 + b0, c0 + b1)); C, M, E = C[a0:a1, b0:b1], M[a0:a1, b0:b1], E[a0:a1, b0:b1]; A = C[..., 3]; w = A * (1 - al[sl]) if behind else A; t = np.clip(w / np.maximum(w + al[sl] * (1 if behind else 1 - A), 1e-3), 0, 1); f = -1 if flip else 1
    col[sl] = mix(col[sl], (np.clip(C[..., :3], 0, 1) ** 2.2) * tint, t); nx[sl] = nx[sl] * (1 - t) + f * (M[..., 0] * 2 - 1) * t; ny[sl] = ny[sl] * (1 - t) + (M[..., 1] * 2 - 1) * t; tr[sl] = tr[sl] * (1 - t) + E[..., 1] * t; ao[sl] = ao[sl] * (1 - t) + M[..., 3] * t; em[sl] = np.maximum(em[sl], E[..., 0] * t); al[sl] = 1 - (1 - al[sl]) * (1 - A)

def blades(s, al, col, nx, ny, tr, L, on, seed, wild=1.):
    """turf seen against the sky: every blade is one flick"""
    R = np.random.default_rng(seed + 31); k = s.k; W, H = s.W, s.H; A = (al * 255).astype(np.uint8); C = (np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).copy(); m = np.zeros((H, W), np.uint8)
    top = np.where((al > .5).any(0), (al > .5).argmax(0), -1); cols = np.where(top > 0)[0]; Lx = L[0] if L.ndim == 1 else None
    if len(cols):
        for j in range(int(len(cols) / k * 26)):
            x = int(cols[R.integers(len(cols))]); y = top[x]; yl = s.h + s.low - y / k
            if abs(yl - L[min(y + 2, H - 1), x]) > 1.4: continue
            hg = wild * (.18 + .45 * R.random() ** 1.6) * k; ln = R.normal(.35, .35); g = R.uniform(.5, 1.25); c = np.array([.10, .14, .045]) * g if R.random() < .6 else np.array([.36, .29, .12]) * g; c = tuple(int(q) for q in np.clip(c, 0, 1) ** (1 / 2.2) * 255); y += int(R.uniform(0, .5) * k)
            p = np.array([[x, y + 2], [x + ln * hg * .35, y - hg * .6], [x + ln * hg, y - hg]], np.float32); cv2.polylines(C, [np.int32(p * 8)], False, c, max(1, int(.045 * k)), cv2.LINE_AA, 3); cv2.polylines(m, [np.int32(p * 8)], False, 255, max(1, int(.045 * k)), cv2.LINE_AA, 3)
    q = m.astype(np.float32) / 255; al = np.maximum(al, q); col = np.where((q > .1)[..., None], (C.astype(np.float32) / 255) ** 2.2, col); return al, col, nx * (1 - q), ny * (1 - q) + .5 * q, np.maximum(tr, q * .6)

def lay(s, name, a, nx, ny, ao, tr, rough, col, zf, stroke, seed, detail=1.15, relief=1.5, ragged=.9, ground=False, sat=1.05, keep=False, em=None, unit=1.):
    """into tools/cards.py's hands: the same painter every other card has"""
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .02, 1)); n = np.dstack([nx, ny, nz]).astype(np.float32); al = np.clip(a, 0, 1).astype(np.float32); g = P.lum(col)[..., None]; col = np.maximum(g + (col - g) * sat, 0); st = stroke * s.W / 2048
    pc, hgt, ang = P.paint(np.clip(P.bleed(col.astype(np.float32), (al > .3).astype(np.float32)), 0, 1), al, n, seed, st, detail); r = np.random.default_rng(seed + 9); bri = P.lic(blur(r.normal(0, 1, al.shape).astype(np.float32), .7), ang, 12); bri /= bri.std() + 1e-6; pc = np.clip(pc * (1 + .022 * bri[..., None]), 0, 1)
    thin = 4 * al * (1 - al); al = np.clip(al + thin * .10 * bri * ragged, 0, 1); h = hgt + bri * .055; sx, sy = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1) / 8; X_, Y_ = nx - sx * relief, ny + sy * relief; q = 1 / np.sqrt(X_ ** 2 + Y_ ** 2 + nz ** 2 + 1e-6)
    ys, xs = np.where(al > .02); p = 4; y0, y1 = max(0, ys.min() - p), s.H; x0, x1 = max(0, xs.min() - p), min(s.W, xs.max() + p); x0, x1 = (0, s.W) if keep else (x0, x1); y0 = max(0, y1 - (y1 - y0 + 3) // 4 * 4); x1 = x0 + (x1 - x0) // 4 * 4; c = (slice(y0, y1), slice(x0, x1)); m = np.clip(al, 0, 1); on = (m > .3).astype(np.float32); lo, hi = np.percentile(zf[m > .5], (1, 99))
    B = lambda v: P.bleed(np.dstack([v] * 3).astype(np.float32), on)[..., 0]; ex = np.dstack([np.zeros_like(m) if em is None else em, np.clip(B(tr), 0, 1), np.clip((zf - lo) / max(hi - lo, 1e-3), 0, 1)]).astype(np.float32)[c]; base = os.path.join(P.CARDS, name)
    P.put(base + "_col.png", np.dstack([P.bleed(pc.astype(np.float32), on), m])[c]); P.put(base + "_nrm.png", np.dstack([B(X_ * q * .5 + .5), B(Y_ * q * .5 + .5), np.clip(B(rough) + .02 * bri, .05, 1), np.clip(B(ao), 0, 1)])[c]); P.put(base + "_ext.png", cv2.resize(ex, (ex.shape[1] // 2, ex.shape[0] // 2), interpolation=cv2.INTER_AREA))
    H, W = m[c].shape; k = s.k / unit; info = dict(card=name, size=[W, H], aspect=round(H / W, 4), w=round(W / k, 3), h=round(H / k, 3), x=round((x0 + x1) / 2 / k - s.w * unit / 2, 3), y=round((s.h + s.low) * unit - y1 / k, 3)); os.makedirs(os.path.join(P.PREV, os.path.dirname(name)), exist_ok=True); json.dump(info, open(os.path.join(P.PREV, name + ".json"), "w")); print(json.dumps(info), flush=True)

def cliff_a(px, n): chalk(px, n, 57, 27, lambda x: 21.5 + 1.6 * np.sin(x * .16 + 1) + .9 * np.sin(x * .41) - 15.5 * sst(2, 25, x) ** 1.25 - 2.2 * sst(-14, -24, x), 3, (-23.4, 23.6), fall=((-9, 8.5, 3.6, 6.2, 2.2), (6.5, 4, 2.6, 4.2, 1.8), (-17, 14, 2, 3, 1.1)))
def cliff_b(px, n): chalk(px, n, 53, 21, lambda x: 15.4 + sst(6, 13, x) * (1.6 + .5 * np.sin(x * .9)) - 10.3 * sst(-7, -22, x) ** 1.2 - 2.0 * np.exp(-((x - 8.6) / 2.2) ** 2) - 1.2 * sst(17, 22, x), 17, (-21.8, 21.6), dip=-.07, fall=((13.5, 6.5, 3.2, 4.6, 2.0), (-4, 3.2, 2.2, 3.4, 1.7), (3, 11, 1.8, 2.4, 1.0)))
def stack(px, n):
    # the drum stands on two legs: the opening is 8.4 wide and 10.5 high above the water, about x = 3
    ho = lambda X, Y: (np.sqrt(((X - 3.0) / 4.65) ** 2 + (np.maximum(Y - 3.6, 0) / 7.3) ** 2) - 1) * 4.6
    chalk(px, n, 35, 27.5, lambda x: 23.2 + .7 * np.sin(x * .6) - .030 * (x + 3.5) ** 2 - 1.6 * sst(3, 9, x), 29, (None, None), dip=.09, fall=((-6.5, 12, 2.2, 4, 1.4), (7, 15, 1.6, 2.4, 1.0)), hole=ho, taper=lambda X, Y: 11.9 - .235 * Y + 1.1 * np.sin(Y * .33) - np.abs(X + .7 - .05 * Y), foot=.75, bold=.8, rocks=(-11.5, 12.5), plates=.7)
# far land: seven sisters, seen across ten miles of weather. Made half size, so their paint is as thick as the near cliffs
def sisters(x, n, ph, a): q = (x * n / 42 + ph) % 1; return a * (np.abs(np.sin(math.pi * q)) ** .7 - .5)
def head_a(px, n): chalk(px, n, 47, 9.5, lambda x: 6.6 - 3.6 * sst(-6, 21, x) + 1.7 * sisters(x, 4.5, .3, 1.) * sst(22, 12, np.abs(x)) + .3 * np.sin(x * .9), 41, (-20.6, 21.6), fall=((-12, 2.6, 1.6, 2.2, 1.2), (3, 2, 1.4, 1.6, 1.)), bold=.75, stroke=.9, foot=.55, unit=2., wild=.45, surf=.42)
def head_b(px, n): chalk(px, n, 47, 8.5, lambda x: 5.4 - 3.4 * sst(4, -21, x) + 1.3 * sisters(x, 5.5, .1, 1.) + .25 * np.sin(x * 1.1), 43, (-21.2, 20.4), dip=-.06, fall=((9, 2, 1.4, 1.8, 1.),), bold=.7, stroke=.9, foot=.5, unit=2., wild=.45, surf=.42)
def head_c(px, n): chalk(px, n, 47, 6.5, lambda x: 3.3 + .9 * sisters(x, 6.5, .6, 1.) - .9 * sst(8, 21, np.abs(x)), 47, (-21.4, 21.4), dip=.04, bold=.55, stroke=.9, foot=.4, unit=2., wild=.4, surf=.35)
# act 5
def lighthouse():
    """a small white light on a rock: tapering tower, gallery, lantern, red cap"""
    H, W = 560, 240; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); y = 1 - (Y + .5) / H; x = (X + .5 - W / 2) / W; C = np.zeros((H, W, 4), np.float32); M = np.zeros((H, W, 4), np.float32); M[..., 1] = .5; M[..., 2:] = (.8, 1); M[..., 0] = .5; E = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(3); n = blur(r.normal(0, 1, (H, W)).astype(np.float32), 5); n /= n.std()
    def part(y0, y1, w0, w1, c, em=0., ny=0., gap=None):
        t = np.clip((y - y0) / (y1 - y0), 0, 1); hw = w0 + (w1 - w0) * t; q = x / hw; a = sst(1.02, .96, np.abs(q)) * (y >= y0) * (y < y1)
        if gap is not None: a = a * gap(q, t)
        C[..., :3] = mix(C[..., :3], np.clip(np.array(c, np.float32) * (1 - .30 * q[..., None] ** 2) * (1 + .05 * n[..., None]), 0, 1), a); C[..., 3] = np.maximum(C[..., 3], a); M[..., 0] = M[..., 0] * (1 - a) + (.5 + .46 * np.clip(q, -1, 1)) * a; M[..., 1] = M[..., 1] * (1 - a) + (.5 + .5 * ny) * a; E[..., 0] = E[..., 0] * (1 - a) + em * a
    part(0, .10, .47, .44, (.56, .55, .54)); part(.10, .60, .34, .235, (.88, .87, .84)); part(.30, .40, .285, .265, (.66, .22, .15)); part(.60, .625, .33, .33, (.35, .36, .38)); part(.625, .70, .315, .315, (.22, .23, .25), gap=lambda q, t: ((np.abs((q * 5) % 1 - .5) > .42) | (t > .85)) * 1.); part(.63, .80, .175, .175, (1., .88, .60), 1.)
    part(.63, .80, .18, .18, (.20, .20, .22), gap=lambda q, t: (np.abs((np.arcsin(np.clip(q, -1, 1)) * 2.2) % 1 - .5) > .43) * 1.); part(.80, .93, .235, .03, (.62, .17, .10), ny=.5); part(.93, 1., .012, .008, (.25, .25, .27)); part(.17, .23, .045, .045, (.14, .15, .18)); part(.46, .51, .035, .035, (1., .85, .55), .9)
    C[..., :3] = np.clip(P.bleed(C[..., :3], C[..., 3]), 0, 1); return C, M, E
def cliffs5(px, n): chalk(px, n, 72, 31, lambda x: 19.5 + 2.4 * np.sin(x * .11 + .8) + 1.4 * np.sin(x * .27) - 13 * sst(12, 33, x) ** 1.2 - 6 * sst(-20, -33, x) + 1.5 * np.sin(x * .55) * .5, 53, (-31.5, 32.2), dip=-.10, pal=WARM, scrub=1.15, fall=((-12, 8, 4, 6, 2.2), (10, 5, 3, 4.6, 1.8), (-24, 6, 2.4, 4, 1.6)), plants=(("crossing/pine", -14.5, 8.6, False), ("crossing/pine", -4, 10.2, True), ("crossing/cypress", 3.5, 6.2, False), ("crossing/pine", 12, 7.4, False), ("crossing/cypress", -22.5, 5.6, True)))
def headland(px, n): chalk(px, n, 50, 13, lambda x: 7.4 * np.clip(1 - np.abs((x + 3) / 24) ** 2.4, 0, 1) ** .8 + .7 * np.sin(x * .33) + .3 * np.sin(x * .9), 59, (-22.6, 22.6), dip=.08, pal=WARM, scrub=1.0, bold=.7, stroke=.95, foot=.55, unit=2., surf=.45, plants=(("crossing/pine", -9, 3.4, False), ("crossing/pine", -5.2, 2.8, True), ("crossing/cypress", -1.5, 2.3, False), ("crossing/pine", 3.6, 3.6, False), ("crossing/pine", 7, 2.6, True), ("crossing/cypress", 10.8, 2.0, True)))
def seaarch(px, n):
    ho = lambda X, Y: (np.sqrt((X / 8.9) ** 2 + (np.maximum(Y - 7.5, 0) / 11.6) ** 2) - 1) * 9
    chalk(px, n, 52, 32, lambda x: 25.2 - .012 * (x + 4) ** 2 + 1.0 * np.sin(x * .42) + .5 * np.sin(x * 1.1) - 2.4 * sst(10, 20, x), 61, (None, None), dip=.12, pal=GREY, scrub=.8, hole=ho, taper=lambda X, Y: 21.6 - .16 * Y + 1.3 * np.sin(Y * .4 + 1) - np.abs(X + .4) - 3.6 * sst(20, 26, Y), foot=.9, rocks=(-21.5, 21.5), plates=1.1, fall=((-15, 13, 3, 5, 1.8), (15, 11, 2.6, 4, 1.5)), plants=((lighthouse, -6., 5.4, False),))
def skerry(px, n): chalk(px, n, 78, 6.4, lambda x: (1.5 + .8 * np.sin(x * .31) + .5 * np.sin(x * .77 + 1)) * sst(36, 30, np.abs(x)), 67, (-34.5, 34.5), dip=.10, pal=WARM, scrub=.35, bold=.55, foot=.8, plates=1.2, surf=.9)
SLATE = dict(GREY, a=(.30, .31, .34), b=(.17, .18, .22), s1=(.33, .25, .11), s2=(.42, .42, .40), r1=(.24, .24, .26), r2=(.13, .14, .17), fresh=(.36, .36, .38), foam=(.80, .84, .84), flint=.6)
def ledge(px, n): chalk(px, n, 21, 4.8, lambda x: 2.7 * np.clip(1 - np.abs((x - 1) / 9.2) ** 2.2, 0, 1) ** .8 + .35 * np.sin(x * 1.3) + .2 * np.sin(x * 3.1), 71, (-8.6, 8.9), dip=.24, pal=SLATE, bold=.5, foot=.6, plates=1.6, wild=0, turf=0, surf=.75, stroke=.9)
CARDS = {"coast/ledge": (ledge, 1280), "crossing/skerry": (skerry, 2048), "coast/cliff_a": (cliff_a, 2048), "coast/cliff_b": (cliff_b, 2048), "coast/stack": (stack, 1536), "coast/head_a": (head_a, 1536), "coast/head_b": (head_b, 1536), "coast/head_c": (head_c, 1280), "crossing/cliffs": (cliffs5, 2048), "crossing/headland": (headland, 1536), "crossing/seaarch": (seaarch, 1792)}
if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q[0] != "-"]; dr = "--draft" in sys.argv
    for n in a or CARDS: fn, px = CARDS[n]; fn(px * (.5 if dr else 1), n)
