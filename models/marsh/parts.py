"""The joiner's drawer: parts the marsh buildings are made of. Everything takes plain (x, y, z) tuples and draws into a kit.Kit."""
import math
import numpy as np
from kit import *
from kit import _vn
from scipy.ndimage import map_coordinates
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
GREY, DARK, STRAW, PLUME, TAR = v(.235, .195, .150), v(.120, .092, .066), v(.360, .255, .105), v(.330, .215, .135), v(.070, .062, .056)
ROPE, WEED, RUST = v(.36, .28, .17), v(.045, .070, .020), v(.16, .070, .032)
def T(p): return p if isinstance(p, V) else V(*p)
def B(k, i, a, b, side, hw, hh, warp=.02): k.bar(i, T(a), T(b), T(side), hw, hh, warp)
def R(k, a, b, sag=.05, r=.018, c=ROPE, i=PLAIN):
    """A rope: laid strands show as a twist of light and dark."""
    k.shade(c, .12); u = np.linspace(0, 1, 40)[:, None]; P = T(a).np() * (1 - u) + T(b).np() * u; P[:, 1] -= sag * 4 * (u * (1 - u))[:, 0]; rope(k, P, r, i)
def rope(k, P, r, i=PLAIN):
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = int(min(900, max(6, L[-1] / (r * 1.3)))); s = np.linspace(0, L[-1], n); Q = np.stack([np.interp(s, L, P[:, j]) for j in range(3)], 1); k._sweep(i, Q, r * (1 + .13 * np.sin(s / r * 1.55)), 7, True, 1 + .28 * np.sin(s / r * 1.55 + .6))
def wrap(k, x, y, z, r, turns=5, rr=.018, c=ROPE):
    """Rope wound round an upright post."""
    k.shade(c, .15); a = np.linspace(0, turns * math.tau, turns * 26); rope(k, np.stack([x + (r + rr * .6) * np.cos(a), y + a / math.tau * rr * 1.95 + .006 * np.sin(a * 2.3), z + (r + rr * .6) * np.sin(a)], 1), rr)
def weed(k, x, z, r, y0, y1, n=16, far=False):
    for _ in range(n):
        a = k.rr(-1.7, 1.7); k.shade(WEED if k.r() < .7 else v(.085, .062, .022), .5); y = k.rr(y0, y1); L = k.rr(.12, .42) * (1.2 - .5 * (y - y0) / max(y1 - y0, .01)); k.blade(LEAF, V(x + r * sinf(a), y, z + r * cosf(a)), V(k.rr(-.18, .18) + .1 * sinf(a), -1, .22), L, k.rr(.008, .020), .1, k.rr(-.6, .6))
    for _ in range(n * 2): a = k.rr(-1.6, 1.6); k.c = v(.40, .38, .31).mul(k.rr(.6, 1.15)); s = k.rr(.006, .017); k.el(PLAIN, x + r * sinf(a), y0 + (y1 - y0) * k.r() ** .7 + .05, z + r * cosf(a), s, s * .8, s)
def pile(k, x, z, top, r=.13, dx=0., dz=0., foot=-1.6, tide=.5, band=False, lash=0, kelp=14, c=DARK, wander=.05):
    """A driven pile: leans, tapers, wears a waist where the tide works, weed below."""
    k.shade(c, .28); k.tide = tide; k.pole(BARK, V(x - dx * .7, foot, z - dz * .7), V(x + dx, top, z + dz), r * k.rr(1.02, 1.16), r * k.rr(.80, .94), wander); k.tide = -99.
    q = lambda y: (x - dx * .7 + (y - foot) / (top - foot) * dx * 1.7, z - dz * .7 + (y - foot) / (top - foot) * dz * 1.7)
    if kelp: a = q(tide); weed(k, a[0], a[1], r * .98, .02, tide + .10, kelp)
    if band: a = q(top - .1); k.shade(RUST, .3); k.turn(METAL, [pf(r * .93, 0), pf(r * 1.06, .008), pf(r * 1.06, .05), pf(r * .93, .058)], a[0], top - .13, a[1], 20)
    if lash: a = q(lash); wrap(k, a[0], lash, a[1], r * .95, 5)
def hang(k, i, P, tone=None): k.lattice(i, P, tone=tone)
def decking(k, x0, x1, z0, z1, h, w=.078, holes=.03, c=GREY, over=.10, th=.028):
    """Boards laid across, each its own age, width and length; silver where feet go. h(x) is the height."""
    x = x0 + w
    while x < x1:
        q = w * k.rr(.80, 1.12)
        if k.r() > holes:
            k.shade(c.mul(k.rr(.72, 1.18)), .30); a = k.rr(-.3, 1.) * over; b = k.rr(-.3, 1.) * over; y = h(x) + k.rr(-.008, .012); tilt = k.rr(-.010, .010)
            if k.r() < .05: b -= (z1 - z0) * k.rr(.15, .45)     # snapped off
            B(k, WOOD, (x + k.rr(-.012, .012), y - tilt, z0 - a), (x + k.rr(-.012, .012), y + tilt, z1 + b), X, q, th * k.rr(.8, 1.2), .007)
            for zz in (z0 + .16, z1 - .14):
                for s in (-.4, .4): k.c = v(.035, .026, .022); k.el(PLAIN, x + s * q, y + th + .001, zz + k.rr(-.02, .02), .009, .004, .009)
        x += q + w * k.rr(.98, 1.10)
def shakes(k, A, Bp, C, D, rows=16, w=.17, c=v(.150, .128, .105), lose=.02, moss=.25, sag=.06, i=SLATE, lift=.036, holes=()):
    """Shingles, one by one, on a slope: A to Bp along the eaves, D to C along the ridge. holes = (u, w, ru, rw) places where they have gone."""
    A, Bp, C, D = [np.asarray(q, float) for q in (A, Bp, C, D)]; n = _unit3(np.cross(Bp - A, D - A)); n = n if n[1] > 0 else -n; L = np.linalg.norm(Bp - A); S = np.linalg.norm(D - A); s0 = k.r() * 40; t = uvs(i)
    def at(u, q, o=0.): u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float)); e, r = A + (Bp - A) * u[..., None], D + (C - D) * u[..., None]; P = e + (r - e) * q[..., None]; P[..., 1] -= sag * np.sin(np.clip(u, 0, 1) * PI) * (.35 + .65 * q) + .025 * nfbm(u * L * .6 + s0, q * 2, 3, 2); return P + n * np.asarray(o + .012 * nfbm(u * L * 1.3 + s0, q * S * 1.3, 7, 2))[..., None]
    k.c = c.mul(.34); u, q = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 1, 7))
    if not holes: k.lattice(WOOD, at(u, q, -.02))
    else:
        k.c = v(.020, .016, .014); k.lattice(PLAIN, at(u, q, -.19))
        for r in range(9): k.shade(DARK, .3); k._sweep(WOOD, at(np.linspace(0, 1, 14), (r + .5) / 9., -.045), .019, 5)
        for r in range(int(L / .6) + 1): k.shade(DARK, .3); z = min(1, r * .6 / L); k._sweep(WOOD, at(z, np.linspace(0, 1, 6), -.11), .036, 6)
    for r in range(rows):
        w0, w1 = r / rows - .012, min(1.01, (r + 1.55) / rows); x = -w * k.r()
        while x < L:
            e = x + w * k.rr(.62, 1.30); a, b = max(x, k.rr(-.05, .02)), min(e - .008, L + k.rr(-.02, .05)); m = (a + b) / 2 / L; gone = k.r() < lose
            for hu, hw, ru, rw in holes: gone = gone or ((m - hu) / ru) ** 2 + ((r + .5) / rows - hw) ** 2 / rw ** 2 < 1 + .5 * (k.r() - .5)
            if b - a > .02 and not gone:
                g = nfbm(m * L * .9 + s0, r * .32, 2, 2); q = k.r(); base = c.mul(k.rr(.55, 1.5)); k.c = base.lerp(v(.085, .100, .030), c01(moss * (1.4 * g + .5 + .5 * k.r()) * (1.1 - r / rows * .5))) if moss else base
                if q < .05: k.c = c.mul(1.9)
                dr = k.rr(-.012, .014); dl = k.rr(-.010, .010); lo = lift * k.rr(.7, 1.5); sk = k.rr(-.012, .012) / L
                P = at([[a / L, b / L], [a / L + sk, b / L + sk]], [[w0 - dr, w0 + dr], [w1, w1]], np.array([[lo - dl, lo + dl], [0, 0]])); uu = k.r() * 4; k.lattice(i, P, np.array([[(uu, 0), (uu + (b - a) * t, 0)], [(uu, S / rows * t), (uu + (b - a) * t, S / rows * t)]])); k.c = k.c.mul(.42); k.lattice(i, np.stack([P[0] - n * (lo * .75 + .008), P[0]]))
            x = e
    return at
def _unit3(a): return a / max(np.linalg.norm(a), 1e-9)
def cladding(k, a, b, y0, top, openings=(), up=True, w=.105, c=TAR, z=0., vary=.55, gone=.02, foot=.14, i=WOOD, thick=.016):
    """A boarded wall from a to b (x, z on the ground). top is a height or a function of the distance along. openings: (s0, s1, y0, y1).
    up: boards stand; otherwise clapboard, each course lapping the one below."""
    ax, az = a; bx, bz = b; L = math.hypot(bx - ax, bz - az); d = ((bx - ax) / L, (bz - az) / L); n = (-d[1], d[0]); n = n if n[1] > 0 or (n[1] == 0 and n[0] > 0) else (-n[0], -n[1]); f = top if callable(top) else (lambda s: top)
    P = lambda s, y, o=0.: (ax + d[0] * s + n[0] * (z + o), y, az + d[1] * s + n[1] * (z + o)); N = (n[0], 0, n[1])
    if up:
        s = 0.
        while s < L:
            q = w * k.rr(.75, 1.2); c0 = s + q; o = k.rr(-.006, .012); yy = [(y0 - k.rr(0, foot), f(min(c0, L)))]
            for s0, s1, h0, h1 in openings:
                if s0 < c0 < s1: yy = [z2 for a2, b2 in yy for z2 in ((a2, min(b2, h0)), (max(a2, h1), b2)) if z2[1] - z2[0] > .03]
            if k.r() > gone:
                k.shade(c, vary); tilt = k.rr(-.014, .014)
                for a2, b2 in yy: B(k, i, P(c0, a2, o), P(c0 + tilt, b2, o), (d[0], 0, d[1]), q, thick, .02)
                if yy: 
                    for h in (y0 + .22, f(min(c0, L)) - .18): k.c = v(.10, .045, .022); q2 = P(c0, h, o + thick + .001); k.el(PLAIN, *q2, .008, .008, .004)
            s += 2 * q + .005
    else:
        y = y0; H = max(f(L * q / 8) for q in range(9))
        while y < H:
            q = w * k.rr(.9, 1.1); m = y + q; ss = [(0., L)]; lo = [L * j / 40 for j in range(41) if f(L * j / 40) > m - q * .3]
            if not lo: break
            ss = [(lo[0], lo[-1])]
            for s0, s1, h0, h1 in openings:
                if h0 < m < h1: ss = [z2 for a2, b2 in ss for z2 in ((a2, min(b2, s0)), (max(a2, s1), b2)) if z2[1] - z2[0] > .04]
            for a2, b2 in ss:
                cut = [a2] + [a2 + (b2 - a2) * t for t in ([k.rr(.3, .7)] if b2 - a2 > 2.2 else [])] + [b2]
                for e0, e1 in zip(cut, cut[1:]):
                    if k.r() < gone: continue
                    k.shade(c, vary); B(k, i, P(e0 + .003, m + k.rr(-.007, .007), .012), P(e1 - .003, m + k.rr(-.007, .007), .012), (n[0] * .22, 1, n[1] * .22), q * 1.08, thick, .025)
            y += 2 * q * .90
    return P
def window(k, P, s, y, w, h, lit=True, frame=v(.36, .34, .30), bars=(2, 2), sill=True, o=.03, broken=0):
    """A window in a wall made by cladding(): P(s, y, out) is its surface."""
    g = lambda s0, y0, s1, y1, o0: np.array([[P(s0, y0, o0), P(s1, y0, o0)], [P(s0, y1, o0), P(s1, y1, o0)]]); nx, ny = bars; fr = min(w, h) * .075
    k.c = v(.03, .022, .016); k.lattice(PLAIN, g(s - w / 2 - .02, y - .02, s + w / 2 + .02, y + h + .02, -.10))
    for a in range(nx):
        for b in range(ny):
            q = k.r(); k.c = v(1., .56, .20).mul(k.rr(.72, 1.05)) if lit else v(.045, .055, .070).mul(k.rr(.6, 1.6)); 
            if broken and q < broken: continue
            k.lattice(GLOW if lit else GLASS, g(s - w / 2 + w * a / nx, y + h * b / ny, s - w / 2 + w * (a + 1) / nx, y + h * (b + 1) / ny, -.045 + k.rr(-.004, .004)))
    def bar(p, q, side, a, b, i=PAINT): k.shade(frame, .18); B(k, i, p, q, side, a, b, .008)
    e = np.array(P(1, 0)) - np.array(P(0, 0)); e = tuple(e)
    for a in range(nx + 1): q = s - w / 2 + w * a / nx; m = fr if a in (0, nx) else fr * .42; bar(P(q, y - fr, o - .02), P(q, y + h + fr, o - .02), e, m, .022 if a in (0, nx) else .014)
    for b in range(ny + 1): q = y + h * b / ny; m = fr if b in (0, ny) else fr * .42; bar(P(s - w / 2 - fr, q, o - .012), P(s + w / 2 + fr, q, o - .012), Y, m, .024 if b in (0, ny) else .014)
    if sill: bar(P(s - w / 2 - fr * 2.2, y - fr * 1.7, o + .03), P(s + w / 2 + fr * 2.2, y - fr * 1.9, o + .03), Y, fr * .5, .07); bar(P(s - w / 2 - fr * 1.8, y + h + fr * 1.7, o + .01), P(s + w / 2 + fr * 1.8, y + h + fr * 1.6, o + .01), Y, fr * .55, .04)
def net(k, f, nu, nv, r=.005, c=v(.055, .085, .075), i=CLOTH, tear=.03):
    """A net over any surface f(u, w), knotted on the slant."""
    G = np.array([[f((a + .5 * (b % 2)) / nu, b / nv) for a in range(nu + 1)] for b in range(nv + 1)])
    for b in range(nv):
        for a in range(nu):
            for q in ((a, a - (b + 1) % 2), (a, a - (b + 1) % 2 + 1)):
                if 0 <= q[1] <= nu and k.r() > tear: k.shade(c, .3); k._sweep(i, [G[b, q[0]], (G[b, q[0]] + G[b + 1, q[1]]) / 2 - (0, .006, 0), G[b + 1, q[1]]], r, 4, False)
def grass(k, x0, x1, y, z0, z1, n, h=(.25, .7), c=v(.115, .120, .042), dry=.4, w=.014, f=None):
    for _ in range(n):
        x, z = k.rr(x0, x1), k.rr(z0, z1); m = .55 + .8 * c01(.5 + _vn(x * 1.7, z, 3.)); k.shade(v(.27, .195, .080) if k.r() < dry else c, .5); L = k.rr(*h) * m; k.blade(LEAF, V(x, (f(x, z) if f else y) - .03, z), V(k.rr(-.45, .65), 1, k.rr(-.1, .4)), L, w * k.rr(.6, 1.3), k.rr(.2, 1.4), k.rr(-.8, .8))
def coil(k, x, y, z, r=.24, n=6, rr=.02, c=ROPE): k.shade(c, .1); a = np.linspace(0, n * math.tau, n * 30); q = a / a[-1]; rope(k, np.stack([x + (r - .05 * np.sin(q * 9)) * np.cos(a), y + rr + q * n * rr * 1.5, z + (r - .05 * np.sin(q * 9)) * np.sin(a)], 1), rr)
def drum(k, x, y, z, r, h, c=v(.17, .11, .06), hoop=RUST, seg=16, i=WOOD):
    """A cask of staves with iron hoops."""
    for q in range(seg):
        a = math.tau * (q + .5) / seg; k.shade(c, .3); P = [(x + (r * (.86 + .14 * math.sin(PI * t))) * math.sin(a), y + h * t, z + (r * (.86 + .14 * math.sin(PI * t))) * math.cos(a)) for t in (0, .5, 1)]
        for p, o in zip(P, P[1:]): B(k, i, p, o, (math.cos(a), 0, -math.sin(a)), r * math.pi / seg * .98, .012, .0)
    for t in (.10, .32, .70, .92): k.shade(hoop, .3); m = r * (.86 + .14 * math.sin(PI * t)) + .012; k.turn(METAL, [pf(m, 0), pf(m + .006, .004), pf(m + .006, .03), pf(m, .034)], x, y + h * t - .015, z, 24)
    k.shade(c.mul(.8), .1); k.turn(WOOD, [pf(0, 0), pf(r * .87, 0)], x, y + h * .97, z, 24)
def lamp(k, x, y, z, s=1.): k.lantern(x, y, z, s)

# ---------------------------------------------------------------- soft things: carved from distance fields
def seg(P, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1; a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((P - a) @ d) / max(d @ d, 1e-9), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)
def egg(P, c, r, rot=0.):
    q = P - np.array(c, float); r = np.array(r, float)
    if rot: co, si = math.cos(-rot), math.sin(-rot); q = np.stack([q[..., 0] * co - q[..., 1] * si, q[..., 0] * si + q[..., 1] * co, q[..., 2]], -1)
    e = np.linalg.norm(q / r, axis=-1); g = np.linalg.norm(q / (r * r), axis=-1); return e * (e - 1) / np.maximum(g, 1e-6)
def brick(P, c, h, r=.02): q = np.abs(P - np.array(c, float)) - (np.array(h, float) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def melt(*d, s=.05):
    o = d[0]
    for e in d[1:]: h = np.clip(.5 + .5 * (e - o) / s, 0, 1); o = e * (1 - h) + o * h - s * h * (1 - h)
    return o
def carve(k, i, f, lo, hi, h=.012, tone=None):
    """Skins the solid f(P) < 0 with a smooth mesh (surface nets)."""
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.maximum(((hi - lo) / h).astype(int) + 1, 4); g = np.stack(np.meshgrid(*[lo[j] + h * np.arange(n[j]) for j in range(3)], indexing='ij'), -1); F = f(g).astype(np.float32); s = F < 0; c = n - 1; acc = np.zeros((*c, 3), np.float32); cnt = np.zeros(c, np.float32)
    for ax in range(3):
        o = [q for q in range(3) if q != ax]; a = np.take(F, range(n[ax] - 1), ax); b = np.take(F, range(1, n[ax]), ax); x = (a < 0) != (b < 0); t = np.where(x, a / np.where(np.abs(a - b) < 1e-9, 1, a - b), 0)
        for u in (0, 1):
            for w in (0, 1):
                sl = [slice(None)] * 3; sl[o[0]] = slice(u, u + c[o[0]]); sl[o[1]] = slice(w, w + c[o[1]]); m = x[tuple(sl)]; cnt += m; acc[..., ax] += np.where(m, t[tuple(sl)], 0); acc[..., o[0]] += m * u; acc[..., o[1]] += m * w
    on = cnt > 0; ix = np.full(c, -1); ix[on] = np.arange(on.sum()); G = np.argwhere(on) + acc[on] / cnt[on][:, None]; T_ = []
    for ax in range(3):
        o = [(ax + 1) % 3, (ax + 2) % 3]; a = np.take(s, range(n[ax] - 1), ax); b = np.take(s, range(1, n[ax]), ax); E = np.argwhere(a != b); E = E[(E[:, o[0]] > 0) & (E[:, o[1]] > 0) & (E[:, o[0]] < c[o[0]]) & (E[:, o[1]] < c[o[1]])]
        if not len(E): continue
        d0, d1 = np.zeros(3, int), np.zeros(3, int); d0[o[0]] = 1; d1[o[1]] = 1; q = [ix[tuple((E - e).T)] for e in (0, d0, d0 + d1, d1)]; T_ += [np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]
    gr = np.gradient(F, h); N = np.stack([map_coordinates(q, G.T, order=1, mode='nearest') for q in gr], 1); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); P = lo + G * h; k.add(i, P, N, np.zeros((len(P), 2)), np.concatenate(T_), None if tone is None else tone(P, N)); return P
