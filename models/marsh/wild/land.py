"""The far country and the ground underfoot."""
import numpy as np, math
from grow import *
from reeds import blade, across, turn, mixc, clumped, stand, plumes
from trees import twigs, tuft, bank

def crown(S, rng, x, z, h, w, kind, col, scale=1., g0=-.35):
    """A whole winter tree for a mile away: real branching, twigs drawn just thick enough to be mist. kind: oak ash poplar thorn pine"""
    T = np.array(col, float) * np.exp(rng.normal(0, .12)); tip = T * np.array([1.35, 1.12, 1.02]) + .012; r = h * .026; k = 14; lean = rng.normal(.03, .05)
    if kind == 'poplar':
        P = march(rng, np.array([[x, g0, z]]), np.array([[lean * .4, 1, 0]]), np.array([h]), k, up=.2, wander=.02); R = (r * .8 * np.linspace(1, .1, k))[None]; tubes(S, 0, P, R, T, 0, 5)
        A, Ra, La, pa = shoots(rng, P, R, np.array([h]), int(h * 7.5), u=(.09, .96), angle=(17, 34), ratio=(.13, .27), rr=.40, k=8, taper=.25, rmin=.016, shape=.0, plane=1., up=.30, wander=.09)
        q = np.clip((A[:, 0, 1] - g0) / h, 0, 1); f = .42 + .75 * np.sin(np.clip(q * 1.12, 0, 1) * math.pi) ** .7 * (1 - .35 * q); A = A[:, :1] + (A - A[:, :1]) * (f * rng.uniform(.7, 1.15, len(q)))[:, None, None]; La = La * f; tubes(S, 0, A, Ra, T, 0, 3)
        twigs(S, rng, A, Ra, La, [dict(n=9, u=(.12, .99), angle=(12, 34), ratio=(.22, .55), rr=.55, k=6, taper=.4, rmin=.0095, shape=.3, up=.25, wander=.12), dict(n=4, u=(.15, .98), angle=(12, 34), ratio=(.3, .6), rr=.7, k=4, taper=.6, rmin=.0070, up=.2, wander=.12)], T, tip, sides=(3, 3)); return
    m = {'oak': 7, 'ash': 5, 'thorn': 6, 'pine': 1}[kind]; f = {'oak': .22, 'ash': .30, 'thorn': .08, 'pine': .55}[kind]
    B = march(rng, np.array([[x, g0, z]]), np.array([[lean, 1, 0]]), np.array([h * f]), 5, wander=.03); R0 = np.linspace(1.25, .95, 5)[None] * r; tubes(S, 0, B, R0, T * .9, 0, 6)
    a = np.linspace(-1, 1, m) * {'oak': 1.05, 'ash': .62, 'thorn': 1.1, 'pine': 0.}[kind] + rng.normal(0, .13, m); L = np.full(m, h * (1 - f)) * rng.uniform(.74, 1.02, m) * np.cos(a * .62); P = march(rng, B[0, -1][None].repeat(m, 0), np.stack([np.sin(a) * w / h * 1.9, np.cos(a), rng.normal(0, .4, m)], 1), L, k, up=.10, wander=.13); R = rng.uniform(.55, .8, m)[:, None] * r * np.linspace(1, .16, k)[None]; tubes(S, 0, P, R, T, 0, 5)
    if kind == 'pine':
        A, Ra, La, _ = shoots(rng, P, R, L, 13, u=(.25, .98), angle=(55, 95), ratio=(.22, .5), rr=.5, k=7, taper=.4, rmin=.03, shape=.5, up=.1); tubes(S, 0, A, Ra, T, 0, 3); Q, Rq, Lq, _ = shoots(rng, A, Ra, La, 26, u=(.3, 1.), angle=(30, 80), ratio=(.18, .34), rmin=.03, k=3, up=.3); tubes(S, 0, Q, np.maximum(Rq, .035), np.array((.040, .048, .034)), 0, 3); return
    twigs(S, rng, P, R, L, [dict(n=11, u=(.10, .98), angle=(30, 66), ratio=(.24, .52), keep=.80, rr=.5, k=8, taper=.25, rmin=.017, shape=.35, up=.03, wander=.17), dict(n=8, keep=.85, u=(.12, .98), angle=(28, 58), ratio=(.28, .52), rr=.55, k=6, taper=.4, rmin=.0100, shape=.3, up=.05, wander=.18), dict(n=7, keep=.85, u=(.08, .99), angle=(24, 56), ratio=(.30, .70), rr=.6, k=5, taper=.5, rmin=.0070, shape=.3, up=.14, wander=.18)], T, tip, sides=(4, 3, 3))
    if rng.uniform() < .22 and kind != 'thorn':
        n = 900; i = rng.integers(0, min(m, 2), n); p, _ = at(P[i], rng.beta(1, 1.6, (n, 1))); s = rng.uniform(.03, .08, n); beads(S, 0, p[:, 0] + rng.normal(0, .14, (n, 3)), np.stack([s * 1.3, s, s], 1), tone(rng, (.030, .040, .024), n, .4))
def thicket(S, rng, x0, x1, n, H, z, col, r=.016):
    """Hedge and scrub: a scribble of upright stems, never a wall."""
    X = rng.uniform(x0, x1, n); h = H(X) * rng.uniform(.45, 1.1, n); P = march(rng, np.stack([X, np.full(n, -.35), z + rng.normal(0, .5, n)], 1), np.stack([rng.normal(.05, .38, n), np.ones(n), rng.normal(0, .3, n)], 1), h + .3, 6, up=.1, wander=.16); R = r * rng.uniform(.8, 1.7, n)[:, None] * np.linspace(1, .55, 6)[None]; c = tone(rng, col, n, .3, .10); tubes(S, 0, P, R, c, 0, 3)
    twigs(S, rng, P, R, h, [dict(n=6, u=(.25, .98), angle=(25, 55), ratio=(.22, .5), rr=.8, k=4, taper=.6, rmin=r * .85, up=.15, wander=.2)], col, np.array(col) * 1.2, sides=(3,))

def treeline(rng, S):
    # sixty metres: a wood edge, a gap with one thorn, two poplars that do not match, a long hedge going down to nothing at both ends
    far, near = (.098, .086, .080), (.072, .058, .049)
    base = lambda x: np.interp(x, [-30, -26, -18, -9, -4, 3, 8, 16, 24, 30], [.62, .85, 1.7, 2.0, .75, .62, 1.5, 1.9, .9, .62]) * (.7 + .7 * vnoise(x * .55, 0, 0, 2))
    T = [(-24.6, 4.4, 4., 'thorn'), (-21.6, 7.0, 5.4, 'oak'), (-18.4, 9.2, 5.6, 'ash'), (-15.2, 8.1, 6.8, 'oak'), (-12.6, 10.0, 5.2, 'ash'), (-10.4, 6.6, 5., 'oak'), (-7.6, 4.2, 4., 'thorn'),
         (-.9, 3.1, 3.2, 'thorn'), (5.0, 10.5, 1.6, 'poplar'), (6.9, 8.7, 1.5, 'poplar'), (10.1, 5.6, 5., 'oak'), (13.4, 7.6, 6.4, 'oak'), (16.3, 6.2, 4.4, 'ash'), (18.9, 7.9, 4.6, 'ash'), (21.4, 4.8, 4.4, 'oak'), (25.4, 3.2, 3.2, 'thorn')]
    for x, h, w, k in T: crown(S, rng, x + rng.normal(0, .2), rng.uniform(-2., 1.), h, w, k, near if rng.uniform() < .6 else far)
    for i in range(4): x = rng.choice([rng.uniform(-23, -9), rng.uniform(9, 22)]); crown(S, rng, x, -4., rng.uniform(4.2, 7.), rng.uniform(3, 5), rng.choice(['oak', 'ash']), np.array(far) * 1.25)
    thicket(S, rng, -30.6, 30.6, 3000, base, -.2, (.078, .062, .050)); thicket(S, rng, -30.6, 30.6, 1700, lambda x: base(x) * .55, 1.4, (.105, .082, .054), .014)
    # sedge along the foot, and the bank itself
    n = 3400; X = rng.uniform(-30.6, 30.6, n); P = march(rng, np.stack([X, np.full(n, -.35), rng.uniform(1.6, 3., n)], 1), np.stack([rng.normal(.15, .3, n), np.ones(n), np.zeros(n)], 1), .38 + .75 * rng.uniform(0, 1, n) * (.35 + vnoise(X * .8, 0, 0, 9)), 4, droop=.5); tubes(S, 0, P, np.linspace(.024, .012, 4)[None].repeat(n, 0), tone(rng, (.215, .160, .088), n, .4, .1), .25, 3)
    x = np.linspace(-31, 31, 500); q = np.linspace(0, 1, 14)[:, None]; Y = -.6 + (.70 + .22 * fbm(x * .3, 0, 0, 3, 4) + .07 * fbm(x * 2.1, 3, 0, 3, 6)) * np.sin(q * 1.57); V = np.stack([np.broadcast_to(x, Y.shape), Y, np.broadcast_to(1.5 - 3 * q, Y.shape)], -1); surface(S, 0, V, np.array((.082, .072, .046))[None, None] * (.75 + .5 * vnoise(x * .9, q * 3, 0, 8))[..., None])

def hills(rng, S):
    """A hundred and sixty metres of quiet chalk edge, a long way off: four folds, field over field, hedges, hangers, one clump on the top."""
    S.b = (-80, -.5, 80, 12.5)
    def ridge(j, x):
        a = [lambda x: 6.6 + 2.5 * np.exp(-((x + 26) / 26) ** 2) + 1.2 * np.exp(-((x - 44) / 22) ** 2), lambda x: 4.3 + 2.2 * np.exp(-((x - 24) / 26) ** 2) - .8 * np.exp(-((x + 14) / 14) ** 2), lambda x: 2.6 + 1.5 * np.exp(-((x + 52) / 22) ** 2) + .7 * np.exp(-((x - 2) / 17) ** 2), lambda x: 1.05 + .65 * np.exp(-((x - 58) / 18) ** 2) + .35 * np.exp(-((x + 18) / 14) ** 2)][j]
        return a(x) + .35 * fbm(x * .035, j * 3.1, 0, 3, 50 + j)
    down, plough, stubble, wint, wood = np.array((.158, .154, .108)), np.array((.150, .116, .096)), np.array((.250, .212, .140)), np.array((.124, .134, .082)), np.array((.078, .066, .060)); sets = [down, stubble, wint, plough, down * 1.2, stubble * .85, wint * .85]
    for j in range(4):
        air = [1.35, 1.2, 1.05, .9][j]; x = np.linspace(-82, 82, 900); n = 70; q = np.linspace(0, 1, n)[:, None]; top = ridge(j, x); Y = -1.2 + (top + 1.2) * np.sin(q * math.pi / 2) ** .85; z = -40. * j * -1 - 30 * q
        # fields: slanting strips cut by a second set of hedges, each its own crop
        u = x[None] * .075 + q * [2.2, -1.8, 1.5, -1.][j] + .35 * fbm(x * .03, q * 2, 0, 2, 60 + j) + j * .37; w = q * [3.3, 3., 2.4, 2.][j] + .25 * np.sin(x * .05 + j) + .2 * fbm(x * .05, q, 0, 2, 70 + j); iu, iw = np.floor(u), np.floor(w); idx = ((_h(iu, iw, j)) * len(sets)).astype(int) % len(sets); C = np.array(sets)[idx] * (.86 + .28 * _h(iu, iw, j + 9))[..., None]
        furrow = np.where(np.isin(idx, (1, 3, 5)), .07 * np.sin((u * 9 + w * 22) * 2.4), 0); C = C * (1 + furrow + .16 * fbm(x[None] * .5, q * 9, 0, 3, 80 + j))[..., None]; fu, fw = u - iu, w - iw; edge = np.minimum(np.minimum(fu, 1 - fu) * 13., np.minimum(fw, 1 - fw) * 3.4 * [1, 1, .9, .7][j]); C = np.where((edge < .13)[..., None], wood * 1.15, C)
        V = np.stack([np.broadcast_to(x, Y.shape), Y, np.broadcast_to(z + 0 * x, Y.shape)], -1); surface(S, 0, V, C * air)
        # hedgerow trees where the hedges run, hangers of wood under the crest, a broken line along the top
        def put(X, q_, h, c, k=5):
            m = len(X); y = -1.2 + (ridge(j, X) + 1.2) * np.sin(q_ * math.pi / 2) ** .85; zc = 40. * j - 30 * q_ + .5; r = h * rng.uniform(.32, .6, m)
            P = march(rng, np.stack([X, y - .1, zc], 1).repeat(k * 5, 0) + np.stack([rng.normal(0, .12, m * k * 5), np.zeros(m * k * 5), np.zeros(m * k * 5)], 1), np.stack([rng.normal(0, .55, m * k * 5), np.ones(m * k * 5), rng.normal(0, .3, m * k * 5)], 1), (h.repeat(k * 5)) * rng.uniform(.5, 1.1, m * k * 5), 5, up=.1, wander=.2); tubes(S, 0, P, .035 * np.linspace(1.3, .8, 5)[None].repeat(len(P), 0), tone(rng, c, len(P), .25), 0, 3)
            c2 = np.stack([X, y + h * .45, zc - .1], 1).repeat(9, 0) + rng.normal(0, 1, (m * 9, 3)) * np.stack([r * .55, h * .20, r * .2], 1).repeat(9, 0); s = (h * .20).repeat(9) * rng.uniform(.5, 1.2, m * 9); beads(S, 0, c2, np.stack([s * 1.1, s * .8, s * .6], 1), tone(rng, np.array(c) * 1.05, m * 9, .3))
        ii, kk = np.where((edge < .13) & (q < .985)); s = rng.choice(len(ii), min(len(ii), [260, 260, 230, 170][j]), replace=False); put(x[kk[s]], q[ii[s], 0], rng.uniform(.22, .70, len(s)) * [.75, .9, 1.05, 1.2][j], wood * air)
        for cx, cq, sw, m in [[(-48, .93, 7, 130), (-24, 1., 1.5, 26), (52, .90, 6, 90)], [(30, .97, 8, 150), (-60, .95, 4, 60), (2, 1., 5, 40)], [(-42, .9, 7, 110), (14, 1., 4, 50), (70, .97, 5, 60)], [(-66, 1., 7, 90), (-8, .97, 8, 100), (40, 1., 5, 60)]][j]:
            X = rng.normal(cx, sw * .5, m); put(X, np.clip(cq - np.abs(rng.normal(0, .05, m)), 0, 1), rng.uniform(.5, 1.15, m) * [.8, .95, 1.1, 1.25][j], wood * air * .95)
        X = rng.uniform(-81, 81, 120); X = X[vnoise(X * .12, j, 0, 90) > .42]; put(X, np.full(len(X), .995), rng.uniform(.18, .55, len(X)) * [.8, 1., 1.15, 1.3][j], wood * air)
def _h(a, b, s): return vnoise(a, b, 0., 300 + int(s))

# ---------------------------------------------------------------- underfoot. The patch repeats every T metres both ways.
T = 5.8 / 1.22
def field(h, C, S, slot=0, n=560, top=.0):
    """A height field looked at from straight above: h, C made by functions of (x, y)."""
    g = np.linspace(-3., 3., n); X, Y = np.meshgrid(g, g); H = h(X, Y); V = np.stack([X, Y, H + top], -1); surface(S, slot, V, C(X, Y, H)); return X, Y, H
def per(x, y, f, o=4, s=0, z=0., g=.5):
    """Noise that repeats with the patch; f cells to a patch."""
    return fbm((x + 9.) / T * f, (y + 9.) / T * f, z, o, s, f, f, g)
def warp(x, y, f, o=4, s=0, a=.35):
    """Repeating noise with its grid bent out of sight."""
    return per(x + a * per(x, y, 4, 3, s + 40), y + a * per(x, y, 4, 3, s + 50), f, o, s)
def wrap(P):
    """Copies of points (n,3) so nothing is cut by the seam. Returns places and which one each is."""
    q = [(P + [i * T, j * T, 0]) for i in (-1, 0, 1) for j in (-1, 0, 1)]; Q = np.concatenate(q); k = np.tile(np.arange(len(P)), 9); ok = (np.abs(Q[:, 0]) < 3.25) & (np.abs(Q[:, 1]) < 3.25); return Q[ok], k[ok]
def strew(S, slot, rng, P, kind, C, trans=0., R=None, D=None, W=None):
    """Strands P (m,k,3) laid down with their copies."""
    Q, k = wrap(P[:, 0]); s = P[k] - P[k][:, :1] + Q[:, None]
    if kind == 'tube': tubes(S, slot, s, R[k], C[k], trans, 5)
    else: ribbons(S, slot, s, W[k], D[k], C[k], trans, .25)
def places(rng, n): return rng.uniform(-T / 2, T / 2, (n, 2))

def turf(rng, S):
    # grazed marsh grass: cropped cushions, longer dead tussocks laid one way by the wind, moss and wet gaps, a few droppings and leaves
    h = lambda x, y: .10 * per(x, y, 4, 4, 1) + .035 * per(x, y, 16, 3, 2)
    field(h, lambda x, y, H: mixc((.055, .042, .026), (.085, .088, .036), sst(-.06, .06, H))[..., :] * (1 + .35 * per(x, y, 30, 2, 5))[..., None], S)
    def grass(n, ln, lay, w, cols, wt, up=1., lift=0.):
        p = places(rng, n); hh = h(p[:, 0], p[:, 1]); dens = np.clip(wt(p[:, 0], p[:, 1]), 0, 1); q = rng.uniform(0, 1, n) < dens; p, hh = p[q], hh[q]; m = len(p); a = lay + 1.1 * per(p[:, 0], p[:, 1], 3, 2, 8) + rng.normal(0, .75, m)
        P = march(rng, np.stack([p[:, 0], p[:, 1], hh + lift], 1), np.stack([np.cos(a), np.sin(a), rng.uniform(.3, 1.1, m) * up], 1), rng.uniform(*ln, m), 6, wander=.12); P[:, :, 2] -= np.linspace(0, 1, 6)[None] ** 2 * rng.uniform(.0, .08, m)[:, None]
        c = np.array(cols)[rng.integers(0, len(cols), m)] * np.exp(rng.normal(0, .3, (m, 1))) * (.75 + .5 * vnoise(p[:, 0] * 1.3, p[:, 1] * 1.3, 0, 7) * 1.)[:, None]; D = unit(np.cross(P[:, 3] - P[:, 0], np.array([0, 0, 1.]) + rng.normal(0, .3, (m, 3)))); strew(S, 0, rng, P, 'leaf', c[:, None] * lerp(.45, 1.12, np.linspace(0, 1, 6))[None, :, None], .35, D=D, W=rng.uniform(*w, m)[:, None] * blade(6)[None])
    low = lambda x, y: .45 + .9 * sst(-.35, .25, per(x, y, 5, 3, 21)); tall = lambda x, y: np.clip(.10 + .62 * sst(-.25, .65, per(x, y, 7, 4, 33)), 0, 1)
    grass(26000, (.05, .13), .4, (.004, .008), [(.120, .135, .046), (.150, .150, .058), (.095, .110, .046), (.180, .152, .074)], low); grass(20000, (.14, .34), .55, (.005, .009), [(.265, .212, .110), (.215, .168, .082), (.300, .245, .138), (.150, .142, .066)], tall, .8, .02)
    p = places(rng, 1500); q = per(p[:, 0], p[:, 1], 6, 2, 44) > .28; p = p[q]; Q, k = wrap(np.stack([p[:, 0], p[:, 1], h(p[:, 0], p[:, 1]) + .01], 1)); s = rng.uniform(.012, .035, len(p))[k]; beads(S, 0, Q, np.stack([s, s, s * .8], 1), tone(rng, (.100, .125, .030), len(p), .4)[k])
    n = 42; p = places(rng, n); a = rng.uniform(0, 6.28, n); P = np.stack([np.stack([p[:, 0] + np.cos(a) * t, p[:, 1] + np.sin(a) * t, h(p[:, 0], p[:, 1]) + .10 + .02 * math.sin(t * 60)], 1) for t in np.linspace(0, .065, 6)], 1); strew(S, 1, rng, P, 'leaf', tone(rng, (.20, .115, .055), n, .5)[:, None] * np.ones((1, 6, 1)), .4, D=np.stack([-np.sin(a), np.cos(a), rng.normal(0, .3, n)], 1), W=rng.uniform(.010, .018, n)[:, None] * blade(6, .5, .5)[None])

def wrack(rng, n):
    """Places along two wandering tide lines, thinning out below them."""
    p = places(rng, n); k = rng.integers(0, 3, n); x = p[:, 0]; w = .30 * per(x, k * 1.0, 2, 3, 91) + .16 * per(x, k * 1.0, 7, 2, 92); on = rng.uniform(0, 1, n) < .84; p[:, 1] = np.where(on, np.array([-1.55, .35, 1.25])[k] + w - rng.gamma(1.2, np.array([.045, .07, .16])[k]), p[:, 1]); return p
def debris(S, rng, h, n, stones, shells):
    p = wrack(rng, n); a = rng.normal(.10, .42, n); P = march(rng, np.stack([p[:, 0], p[:, 1], h(p[:, 0], p[:, 1]) + .012], 1), np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1), rng.uniform(.08, .5, n), 7, wander=.05, flat=.2); P[..., 2] = np.maximum(P[..., 2], h(P[..., 0], P[..., 1]) + .004); strew(S, 1, rng, P, 'tube', tone(rng, (.235, .180, .108), n, .6)[:, None] * np.ones((1, 7, 1)), .05, R=rng.uniform(.0035, .0070, n)[:, None] * np.ones((1, 7)))
    m = int(n * 2.2); p = wrack(rng, m); a = rng.normal(.10, .7, m); P = march(rng, np.stack([p[:, 0], p[:, 1], h(p[:, 0], p[:, 1]) + .012], 1), np.stack([np.cos(a), np.sin(a), rng.uniform(0, .4, m)], 1), rng.uniform(.08, .32, m), 7, wander=.16, flat=.4); P[..., 2] = np.maximum(P[..., 2], h(P[..., 0], P[..., 1]) + .003); strew(S, 1, rng, P, 'leaf', tone(rng, (.205, .150, .085), m, .7)[:, None] * np.ones((1, 7, 1)), .35, D=unit(np.stack([-np.sin(a), np.cos(a), rng.normal(0, .4, m)], 1)), W=rng.uniform(.006, .013, m)[:, None] * blade(7)[None])
    p = places(rng, stones); s = rng.gamma(1.6, .010, stones) + .007; z = h(p[:, 0], p[:, 1]) + s * .15; Q, k = wrap(np.stack([p[:, 0], p[:, 1], z], 1)); c = tone(rng, (.21, .195, .175), stones, .6, .1); g = np.linspace(0, math.tau, 13)
    for b in range(0, len(Q), 1): i = k[b]; e = 1 + .25 * np.sin(g * 2 + i) + .12 * np.sin(g * 3 + i * 2.); e[-1] = e[0]; V = np.stack([np.stack([Q[b, 0] + np.cos(g) * s[i] * math.cos(f) * e, Q[b, 1] + np.sin(g) * s[i] * .8 * math.cos(f) * e, np.full(13, Q[b, 2] + s[i] * .62 * math.sin(f))], -1) for f in np.linspace(-.4, 1.57, 7)]); surface(S, 2, V, c[i], wrap=True)
    p = places(rng, shells); Q, k = wrap(np.stack([p[:, 0], p[:, 1], h(p[:, 0], p[:, 1]) + .006], 1)); s = rng.uniform(.010, .021, shells); th = rng.uniform(0, 6.28, shells); c = tone(rng, (.50, .46, .40), shells, .35)
    for b in range(len(Q)): i = k[b]; f = np.linspace(-1.35, 1.35, 11)[None]; r = np.linspace(.03, 1, 7)[:, None] * s[i]; x, y = r * np.sin(f), r * np.cos(f); V = np.stack([Q[b, 0] + x * math.cos(th[i]) - y * math.sin(th[i]), Q[b, 1] + x * math.sin(th[i]) + y * math.cos(th[i]), Q[b, 2] + s[i] * .35 * np.sqrt(np.clip(1 - (r / s[i]) ** 2, 0, 1)) + .0012 * np.sin(f * 22)], -1); surface(S, 2, V, c[i] * (1 - .35 * np.linspace(0, 1, 7)[:, None, None] * (np.linspace(0, 1, 7)[:, None, None] < .7)))
def tracks(rng, runs, step=.085, size=.036):
    """Waders have been across. Returns toe strokes: centres, directions, lengths."""
    out = []
    for _ in range(runs):
        p, a = places(rng, 1)[0], rng.uniform(0, 6.28)
        for i in range(int(rng.integers(14, 34))):
            a += rng.normal(0, .10); p = p + step * np.array([math.cos(a), math.sin(a)]); s = (-1) ** i * .020; c = p + s * np.array([-math.sin(a), math.cos(a)])
            for t in (-.62, 0, .62): out.append((*c, a + t, size * (1.1 if t == 0 else .95)))
            out.append((*c, a + math.pi + .1, size * .35))
    return np.array(out)
def press(tr, w=.0050):
    """Depth of the prints at (x, y), wrapped."""
    from scipy.spatial import cKDTree
    P = np.concatenate([np.stack([tr[:, 0] + np.cos(tr[:, 2]) * tr[:, 3] * t, tr[:, 1] + np.sin(tr[:, 2]) * tr[:, 3] * t], 1) for t in np.linspace(0, 1, 9)]); P = (P + T / 2) % T; tree = cKDTree(P, boxsize=T)
    def f(x, y): d, _ = tree.query(np.stack([(np.ravel(x) + T / 2) % T, (np.ravel(y) + T / 2) % T], 1) % T, distance_upper_bound=.05); d = np.where(np.isfinite(d), d, 1.).reshape(np.shape(x)); return -np.exp(-(d / w) ** 2 * .5) + .45 * np.exp(-((d - w * 2.4) / w) ** 2)
    return f

def mud(rng, S):
    # soft marsh mud above the water: long slack folds, pocked by rain and worms, a runnel or two, wader prints, tide wrack, algae
    pr = press(tracks(rng, 10), .0065)
    def run(x, y): return np.exp(-(np.abs(warp(x, y, 3, 3, 60, .5)) / (.022 + .05 * vnoise(x * 1.1 + 3, y * 1.1, 0, 5) * 0 + .030 * sst(-.3, .5, per(x, y, 5, 2, 71)))) ** 2) * sst(.02, .42, warp(x, y, 4, 2, 72))
    def h(x, y):
        fold = 1 - np.abs(warp(x, y, 5, 3, 62)) * 1.6; pit = np.clip(per(x, y, 58, 2, 68) - .42, 0, 1); return .075 * warp(x, y, 3, 4, 63) + .024 * fold + .014 * per(x, y, 15, 4, 64) - .034 * run(x, y) - .020 * pit + .015 * pr(x, y)
    def col(x, y, H):
        c = mixc((.100, .082, .062), (.188, .155, .115), np.clip(.45 + 3.4 * H + .28 * warp(x, y, 9, 3, 65), 0, 1)); c = c * (1 + .20 * per(x, y, 34, 3, 66))[..., None]; g = sst(.0, .9, warp(x, y, 6, 5, 67) + .25 * per(x, y, 24, 2, 73)); return c * (1 - g[..., None] * np.array([.20, .055, .27])) * (1 - .26 * run(x, y))[..., None]
    field(h, col, S, 2, 1100); debris(S, rng, h, 170, 90, 20)
    n = 300; p = places(rng, n); q = per(p[:, 0], p[:, 1], 4, 2, 69) > -.05; p = p[q]; n = len(p); z = h(p[:, 0], p[:, 1]); q = np.repeat(np.arange(n), 9); a = np.tile(np.linspace(0, 11, 9), n); r = np.tile(np.linspace(.013, .002, 9), n); c = np.stack([p[q, 0] + np.cos(a + q) * r, p[q, 1] + np.sin(a + q) * r, z[q] + np.tile(np.linspace(.002, .015, 9), n)], 1); Q, k = wrap(c); beads(S, 1, Q, np.full(len(Q), .0050), np.array((.165, .136, .100)))
def wetmud(rng, S):
    # the shore just after the water left: ripples, runnels, skins of water holding the sky, prints filling up
    pr = press(tracks(rng, 9), .0070); lay = .0
    def h(x, y):
        w = .22 * per(x, y, 3, 3, 81); u = (y + w) / T * 2 * math.pi; rip = np.sin(u * 21 + 1.6 * per(x, y, 6, 2, 82) + (x / T) * 2 * math.pi * 2); amp = .3 + .7 * sst(-.3, .4, per(x, y, 4, 2, 83)); run = np.abs(warp(x, y, 3, 3, 84, .5)); return .060 * warp(x, y, 3, 3, 95, .5) + .0105 * (rip - .35 * rip ** 2) * amp - .055 * np.exp(-(run / .085) ** 2) * sst(-.1, .4, warp(x, y, 4, 2, 89)) + .010 * per(x, y, 26, 3, 86) + .013 * pr(x, y)
    def col(x, y, H): c = mixc((.066, .058, .048), (.128, .110, .086), sst(-.09, .08, H)); g = sst(-.1, .9, warp(x, y, 6, 5, 87)); return c * (1 + .18 * per(x, y, 34, 3, 88))[..., None] * (1 - g[..., None] * np.array([.19, .05, .25]))
    field(h, col, S, 2, 1100); debris(S, rng, h, 90, 60, 18)
    lvl = -.034; g = np.linspace(-3., 3., 40); X, Y = np.meshgrid(g, g); surface(S, 3, np.stack([X, Y, np.full(X.shape, lvl)], -1), np.array((.062, .062, .060)))
