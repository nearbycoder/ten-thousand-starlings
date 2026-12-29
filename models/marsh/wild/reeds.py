"""Reed beds, sedge, rush: everything on the marsh that is a stalk."""
import numpy as np, math
from grow import *

STRAW = (.52, .375, .185); GREY = (.40, .335, .235); RUST = (.40, .225, .100); LEAF = (.56, .425, .215)
def mixc(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def turn(P, j, a, tilt=0.):
    """Snap strand P (k,3) at point j: everything past it swings by a (radians, + is clockwise, to the right and down)."""
    q = P[j + 1:] - P[j]; c, s = math.cos(a), math.sin(a); P[j + 1:, 0] = P[j, 0] + q[:, 0] * c + q[:, 1] * s; P[j + 1:, 1] = P[j, 1] - q[:, 0] * s + q[:, 1] * c; P[j + 1:, 2] = P[j, 2] + q[:, 2] + tilt * np.linspace(0, 1, len(q))
def across(rng, P, spread=1.1):
    """A direction for the width of a leaf: mostly showing its face, never all the same way."""
    m = len(P); T = unit(P[:, 2] - P[:, 0]); s = unit(np.cross(T, np.array([.02, .01, 1.]))); r = rng.uniform(-spread, spread, m)[:, None]; return s * np.cos(r) + np.array([0, 0, 1.]) * np.sin(r)
def blade(k, a=.45, b=.75):
    u = np.linspace(0, 1, k); w = np.maximum(u, .02) ** a * (1 - u) ** b; return w / w.max()

def leaves(S, rng, P, H, n, L=(.24, .48), W=(.007, .013), u=(.12, .93), light=1., wind=.35, col=LEAF, keep=1., tr=.55, k=9, droop=(.3, 1.5), hang=.18, slot=1):
    m = len(P); uu = np.clip(rng.uniform(u[0], u[1], (m, n)), 0, .98); p, t = at(P, uu); p, t = p.reshape(-1, 3), t.reshape(-1, 3); q = rng.uniform(0, 1, m * n) < keep; p, t = p[q], t[q]; par = np.repeat(np.arange(m), n)[q]; c = len(p)
    if c == 0: return
    side = np.where(rng.uniform(0, 1, c) < .68, 1., -1.); d = unit(t * rng.uniform(.8, 1.5, c)[:, None] + np.stack([side * rng.uniform(.35, .9, c), np.zeros(c), rng.normal(0, .35, c)], 1)); ln = rng.uniform(*L, c); dr = rng.uniform(*droop, c)
    dead = rng.uniform(0, 1, c) < hang; d[dead] = unit(np.stack([rng.normal(0, .35, dead.sum()), -np.ones(dead.sum()), rng.normal(0, .3, dead.sum())], 1)); dr[dead] = .2
    Q = march(rng, p, d, ln, k, wind=wind, droop=dr, wander=.07)
    for i in np.where(rng.uniform(0, 1, c) < .16)[0]: turn(Q[i], int(rng.integers(2, k - 3)), rng.uniform(.7, 1.9) * (1 if Q[i, -1, 0] > Q[i, 0, 0] else -1))
    C = np.minimum(tone(rng, col, c, .38, .07), np.array(col) * 1.45) * (light[par] if np.ndim(light) else light)[:, None] if np.ndim(light) else tone(rng, col, c, .38, .07) * light
    v = np.linspace(0, 1, k); C = C[:, None] * (1.08 - .28 * v[None, :, None]) * np.array([1, .98, .94])[None, None]; ribbons(S, slot, Q, rng.uniform(*W, c)[:, None] * blade(k)[None], across(rng, Q), C, tr * (.75 + .25 * v)[None].repeat(c, 0))

def plumes(S, rng, p, t, size, light, n=24, fine=4, r=.0019, wind=.55, tr=.5, tint=None, sides=3):
    """Phragmites heads: a nodding rachis, side sprays swept downwind, spikelets as a haze of short hairs."""
    m = len(p); k = 9; P = march(rng, p, t, size, k, wind=wind * rng.uniform(.1, 1.1, m) ** 1.3, droop=rng.uniform(0., .75, m) ** 1.4, wander=.05); R = np.linspace(1.5, .7, k)[None].repeat(m, 0) * r
    base = tint if tint is not None else mixc((.225, .145, .112), (.47, .36, .245), np.clip(rng.beta(1.5, 1.7, m), 0, 1)); c0 = base * light[:, None]
    tubes(S, 0, P, R, c0 * .8, tr * .5, sides)
    A, Ra, La, pa = shoots(rng, P, R, size, n, u=(.0, .97), angle=(12, 44), ratio=(.26, .50), rr=.9, k=5, taper=.5, rmin=r * .8, shape=.62, plane=.8, wind=wind * .7, droop=.25, wander=.12)
    ca = c0[pa] * rng.uniform(.8, 1.25, len(pa))[:, None]; tubes(S, 0, A, Ra, ca, tr * .8, sides)
    B, Rb, Lb, pb = shoots(rng, A, Ra, La, fine, u=(.18, 1.), angle=(10, 34), ratio=(.28, .55), rr=.95, k=3, taper=.55, rmin=r * .78, shape=.3, plane=.9, wind=wind * .5, droop=.3, wander=.16)
    cb = np.clip(ca[pb] * rng.uniform(.9, 1.6, len(pb))[:, None] + np.array([.035, .030, .024]), 0, .8); tubes(S, 0, B, Rb, cb, tr, sides)

def stand(S, rng, X, Z, H, lean, thick=1., leaf=4, head=.86, broken=.07, size=(.17, .33), n=24, fine=4, hair=.0019, y0=-.45, back=.62, wind=.05, tall=None, lw=(.007, .013), sides=5, leafL=(.24, .48), k=15):
    """m whole reeds. lean is dx per unit of height."""
    m = len(X); X, Z, H, lean = [np.asarray(q, float) for q in (X, Z, H, lean)]
    z01 = np.clip((Z - Z.min()) / max(np.ptp(Z), 1e-3), 0, 1); light = lerp(back, 1.08, z01 ** .8) * np.exp(rng.normal(0, .10, m))
    P = march(rng, np.stack([X, np.full(m, y0), Z], 1), np.stack([lean, np.ones(m), rng.normal(0, .05, m)], 1), H - y0, k, wind=wind * rng.uniform(.3, 1.8, m), wander=.028)
    ok = np.ones(m, bool)
    for i in np.where(rng.uniform(0, 1, m) < broken)[0]: turn(P[i], int(rng.integers(k // 3, k - 3)), rng.choice([1, 1, 1, -1]) * rng.uniform(.8, 2.5), rng.uniform(-.1, .3)); ok[i] = rng.uniform() < .45
    v = np.linspace(0, 1, k); R = thick * rng.uniform(.0052, .0088, m)[:, None] * (1 - .55 * v)[None]; w = rng.uniform(0, 1, m); c = np.where((w < .60)[:, None], STRAW, np.where((w < .85)[:, None], GREY, RUST)); c = c * np.exp(rng.normal(0, .22, (m, 1))) * light[:, None]
    wet = sst(-.1, .75, P[..., 1])[..., None]; C = c[:, None] * (.50 + .50 * wet) * (1 - .22 * v[None, :, None]) * np.array([1, 1, 1.])
    tubes(S, 1, P, R, C, .10, sides)
    if leaf: leaves(S, rng, P, H, leaf, light=light, W=(lw[0] * thick ** .5, lw[1] * thick ** .5), L=leafL)
    q = ok & (rng.uniform(0, 1, m) < head)
    if q.any(): plumes(S, rng, P[q, -1], unit(P[q, -1] - P[q, -2]), rng.uniform(*size, q.sum()) * np.clip(H[q] / 2.2, .55, 1.25), light[q], n, fine, hair)
    return P, light

def litter(S, rng, x0, x1, n, top=.55, z=(-.7, .9), thick=1., dark=.55, env=None):
    """Fallen stalks and old leaf at the waterline."""
    X = rng.uniform(x0, x1, n); a = rng.normal(0, .75, n) + .35; H = rng.uniform(.25, 1., n); Y = rng.uniform(-.35, top * .55, n)
    if env is not None: q = rng.uniform(0, 1, n) < env(X); X, a, H, Y = X[q], a[q], H[q], Y[q]
    n = len(X); P = march(rng, np.stack([X, Y, rng.uniform(*z, n)], 1), np.stack([np.sin(a) * 1.3, np.abs(np.cos(a)) * .8, rng.normal(0, .3, n)], 1), H, 6, droop=.35, wander=.06)
    tubes(S, 1, P, thick * rng.uniform(.004, .0075, n)[:, None] * np.linspace(1, .6, 6)[None], tone(rng, GREY, n, .5) * dark, .05, 4)
    m = n * 2; X = rng.uniform(x0, x1, m); 
    if env is not None: X = X[rng.uniform(0, 1, m) < env(X)]; m = len(X)
    P = march(rng, np.stack([X, np.full(m, -.42), rng.uniform(*z, m)], 1), np.stack([rng.normal(.1, .5, m), np.ones(m), rng.normal(0, .3, m)], 1), rng.uniform(.3, top + .55, m), 8, droop=rng.uniform(.2, 1.4, m), wander=.06, wind=.1)
    ribbons(S, 0, P, rng.uniform(.005, .010, m)[:, None] * thick ** .5 * blade(8)[None], across(rng, P), tone(rng, (.34, .255, .125), m, .5, .12)[:, None] * lerp(.42, 1., np.linspace(0, 1, 8))[None, :, None], .35)

def clumped(rng, n, dens, x0, x1):
    """n places drawn from a density made of clumps."""
    out = []; 
    while len(out) < n: x = rng.uniform(x0, x1, n * 4); out += list(x[rng.uniform(0, 1, n * 4) < dens(x)])
    return np.array(out[:n])

def reeds_b(rng, S):
    # a tall stand with the wind in it: heavy on the left, a notch you can see the sky through, a thinner clump, stragglers
    top = lambda x: np.interp(x, [-2.55, -2.1, -1.4, -.7, -.1, .35, .75, 1.3, 1.9, 2.5, 3.05], [1.05, 1.75, 2.45, 2.62, 2.25, 1.55, 1.50, 1.95, 1.85, 1.25, .75])
    den = lambda x: np.interp(x, [-2.5, -2.1, -1.5, -.8, -.2, .3, .62, 1.1, 1.7, 2.2, 2.8], [.05, .35, .9, 1., .75, .22, .14, .62, .60, .24, .03]) * (.55 + .9 * vnoise(x * 3.1, 0., 0., 4))
    n = 300; X = clumped(rng, n, den, -2.4, 2.6); H = top(X) * rng.uniform(.74, 1.06, n); H[rng.uniform(0, 1, n) < .10] *= .6
    stand(S, rng, X, rng.uniform(-.9, .9, n), H, .035 + .05 * (X + .3) / 2.5 + rng.normal(0, .055, n), broken=.09)
    litter(S, rng, -2.45, 2.7, 130, .6, env=lambda x: np.clip(den(x) * 1.6, 0, 1))
def reeds_a(rng, S):
    top = lambda x: np.interp(x, [-3.7, -3.0, -2.2, -1.5, -.6, .2, 1.0, 1.7, 2.4, 3.1, 3.9], [.8, 1.5, 1.9, 1.65, 2.35, 2.95, 2.8, 2.15, 2.3, 1.7, .9])
    den = lambda x: np.interp(x, [-3.7, -3., -2.3, -1.6, -.9, 0, .9, 1.55, 2.2, 3.0, 3.8], [.04, .4, .72, .2, .7, 1., .95, .26, .66, .4, .03]) * (.5 + 1. * vnoise(x * 2.7, 3., 0., 7))
    n = 430; X = clumped(rng, n, den, -3.6, 3.45); H = top(X) * rng.uniform(.72, 1.06, n); H[rng.uniform(0, 1, n) < .10] *= .6
    stand(S, rng, X, rng.uniform(-1., 1., n), H, .025 + .025 * X / 3.5 - .05 * sst(2.4, 3.4, X) + rng.normal(0, .05, n), broken=.08)
    litter(S, rng, -3.6, 3.3, 190, .6, env=lambda x: np.clip(den(x) * 1.6, 0, 1))

def reeds_far(rng, S):
    # twenty metres to repeat: seen from far off, so stalks are drawn thick and heads loose; the top wanders, and both ends thin out to be overlapped
    e = lambda x: sst(10.1, 7.6, np.abs(x)); top = lambda x: (1.55 + .62 * np.sin(x * .62 + .8) * np.sin(x * .23 + 1.9) + .55 * (vnoise(x * .9, 0, 0, 12) - .5)) * (.62 + .38 * e(x))
    den = lambda x: (.30 + .62 * vnoise(x * .75, 5., 0, 14)) * (.30 + .70 * e(x)) * (.35 + 1.1 * vnoise(x * 2.9, 1, 0, 15) * (.5 + vnoise(x * 7., 2, 0, 16)))
    n = 980; X = clumped(rng, n, den, -9.7, 9.3); H = top(X) * rng.uniform(.62, 1.14, n) * (.86 + .28 * vnoise(X * 2.3, 0, 0, 19)); H[rng.uniform(0, 1, n) < .07] *= 1.16
    stand(S, rng, X, rng.uniform(-1.4, 1.4, n), np.minimum(H, 2.45), .05 + rng.normal(0, .06, n), thick=1.75, leaf=3, broken=.07, size=(.20, .36), n=15, fine=3, hair=.0036, sides=3, lw=(.011, .019), leafL=(.28, .55), k=9, back=.60)
    litter(S, rng, -9.6, 9.4, 420, .55, z=(-1.2, 1.5), thick=1.7, env=lambda x: np.clip(den(x) * 1.2, .12, 1))

def bulrush(S, rng, X, Z, H, lean, light):
    """Reedmace: a stiff stem, a brown velvet club, some of them bursting into down; long flat leaves."""
    m = len(X); k = 12; P = march(rng, np.stack([X, np.full(m, -.45), Z], 1), np.stack([lean, np.ones(m), rng.normal(0, .05, m)], 1), H + .45, k, wind=.03, wander=.018); c = np.array(STRAW) * .82 * light[:, None]; tubes(S, 1, P, np.linspace(.0088, .0050, k)[None].repeat(m, 0), c[:, None] * lerp(.5, 1., np.linspace(0, 1, k))[None, :, None], .05, 5)
    t = unit(P[:, -1] - P[:, -2]); L = rng.uniform(.13, .21, m); a = P[:, -1] - t * .02; j = 9; u = np.linspace(0, 1, j); C = a[:, None] + t[:, None] * (L[:, None] * u[None])[..., None]; R = rng.uniform(.017, .025, m)[:, None] * np.clip(np.sin(u * math.pi) ** .28, .25, 1)[None]; worn = rng.uniform(0, 1, m) < .42
    tubes(S, 0, C, R * np.where(worn, .8, 1)[:, None], tone(rng, (.115, .060, .036), m, .25)[:, None] * lerp(1.15, .85, u)[None, :, None], .06, 10); s = C[:, -1]; tubes(S, 1, np.stack([s, s + t * .07, s + t * .15], 1), np.array([.004, .003, .0015])[None].repeat(m, 0), c, .1, 4)
    w = np.where(worn)[0]
    if len(w):                                                       # down, coming away on the wind side
        q = np.repeat(w, 520); u = rng.beta(1.6, 1.0, len(q)); p = C[q, 0] + (C[q, -1] - C[q, 0]) * u[:, None]; g = rng.uniform(0, 6.28, len(q)); p = p + np.stack([np.cos(g), 0 * g, np.sin(g)], 1) * .014; d = np.stack([np.cos(g) + .5, rng.normal(.1, .5, len(q)), np.sin(g)], 1); F = march(rng, p, d, rng.uniform(.012, .050, len(q)), 3, wind=.4, wander=.2); tubes(S, 0, F, np.array([.0014, .0011, .0007])[None].repeat(len(q), 0), tone(rng, (.50, .42, .31), len(q), .25), .55, 3)
    n = 5; q = np.repeat(np.arange(m), n); c2 = len(q); F = march(rng, np.stack([X[q] + rng.normal(0, .035, c2), np.full(c2, -.45), Z[q] + rng.normal(0, .03, c2)], 1), np.stack([lean[q] + rng.normal(0, .16, c2), np.ones(c2), rng.normal(0, .1, c2)], 1), (H[q] + .45) * rng.uniform(.65, 1.12, c2), 16, wind=.04, wander=.03, droop=rng.uniform(0, .45, c2))
    for i in np.where(rng.uniform(0, 1, c2) < .30)[0]: turn(F[i], int(rng.integers(6, 13)), rng.uniform(1., 2.6) * rng.choice([1, 1, -1]))
    v = np.linspace(0, 1, 16); cc = np.where((rng.uniform(0, 1, c2) < .75)[:, None], tone(rng, (.44, .335, .175), c2, .3), tone(rng, (.27, .235, .105), c2, .3)) * light[q][:, None]; ribbons(S, 1, F, rng.uniform(.008, .013, c2)[:, None] * np.minimum(1, (1 - v) * 3.2 + .05)[None], across(rng, F, .9), cc[:, None] * lerp(.45, 1.08, v)[None, :, None], .5)

def reeds_c(rng, S):
    # the low ragged edge of a bed: beaten down by the wind, half of it snapped, a stand of reedmace, open water showing between
    top = lambda x: np.interp(x, [-3.9, -3.1, -2.3, -1.5, -.7, .1, .9, 1.7, 2.5, 3.3, 4.2], [.55, 1.0, 1.45, 1.35, .85, .70, 1.05, 1.5, 1.72, 1.2, .6]); den = lambda x: np.interp(x, [-3.8, -3.1, -2.3, -1.4, -.75, -.1, .6, 1.3, 2.2, 3.1, 4.0], [.05, .45, .9, .8, .22, .10, .30, .75, 1., .5, .04]) * (.5 + 1. * vnoise(x * 3.3, 8., 0, 17))
    n = 330; X = clumped(rng, n, den, -3.7, 3.6); H = top(X) * rng.uniform(.62, 1.08, n); stand(S, rng, X, rng.uniform(-1., .9, n), H, .10 + rng.normal(0, .10, n), broken=.24, leaf=4, wind=.09, size=(.15, .28), head=.80)
    m = 15; x = np.concatenate([rng.normal(-1.45, .33, 7), rng.normal(1.05, .30, 5), rng.normal(3.0, .2, 3)]); bulrush(S, rng, x, rng.uniform(.1, 1., m), np.array([1.75, 1.95, 1.5, 1.85, 1.3, 1.62, 1.1, 1.8, 1.55, 1.92, 1.25, 1.4, 1.35, 1.1, 1.5]), rng.normal(.05, .07, m), rng.uniform(.8, 1.1, m))
    litter(S, rng, -3.6, 3.5, 260, .5, env=lambda x: np.clip(den(x) * 1.7, .15, 1))

def tussock(S, rng, x, z, n, L, spread, green=.35, y=-.35, w=(.0045, .0085), light=1., lean=0.):
    """One sedge: hundreds of arching blades out of a stool, dead skirts under them."""
    a = rng.uniform(0, math.tau, n); t = rng.beta(1.5, 1.7, n) * spread; r = .13 * np.sqrt(rng.uniform(0, 1, n)); d = np.stack([np.cos(a) * t + lean, np.ones(n), np.sin(a) * t], 1); p = np.stack([x + np.cos(a) * r, y + rng.uniform(0, .10, n), z + np.sin(a) * r], 1); ln = rng.uniform(.55, 1.05, n) * L; k = 13
    P = march(rng, p, d, ln, k, wind=.05 + lean * .2, droop=rng.uniform(.5, 1.7, n) * (.35 + t), wander=.035); v = np.linspace(0, 1, k); g = rng.uniform(0, 1, n) < green; c = np.where(g[:, None], tone(rng, (.135, .150, .058), n, .35, .1), tone(rng, (.36, .27, .125), n, .4)) * light * (.72 + .28 * sst(-.6, .5, np.sin(a)))[:, None]
    for i in np.where(rng.uniform(0, 1, n) < .10)[0]: turn(P[i], int(rng.integers(4, 9)), rng.uniform(.5, 1.6) * np.sign(P[i, -1, 0] - P[i, 0, 0] + 1e-6))
    col = c[:, None] * lerp(.38, 1.05, v ** .7)[None, :, None] + (np.array((.36, .235, .10)) * .5)[None, None] * (g[:, None] * sst(.75, 1., v)[None])[..., None]; ribbons(S, 1, P, rng.uniform(*w, n)[:, None] * blade(k, .22, .8)[None], across(rng, P, 1.2), col, .5)
    m = int(n * .8); a = rng.uniform(0, math.tau, m); u = rng.uniform(0, 1, m); P = march(rng, np.stack([x + np.cos(a) * (.10 + .08 * u), y + .02 + .30 * L * rng.beta(1.2, 2.2, m), z + np.sin(a) * (.10 + .08 * u)], 1), np.stack([np.cos(a) * rng.uniform(.5, 1.5, m) + lean, rng.uniform(-.1, 1.1, m), np.sin(a) * 1.1], 1), rng.uniform(.22, .72, m) * L, 10, droop=rng.uniform(.6, 2.4, m), wander=.09)
    for i in np.where(rng.uniform(0, 1, m) < .22)[0]: turn(P[i], int(rng.integers(3, 7)), rng.uniform(.5, 1.6) * np.sign(P[i, -1, 0] - P[i, 0, 0] + 1e-6))
    ribbons(S, 0, P, rng.uniform(.004, .009, m)[:, None] * blade(10)[None], across(rng, P), tone(rng, (.235, .160, .080), m, .6, .1)[:, None] * lerp(.42, 1.05, np.linspace(0, 1, 10))[None, :, None] * light, .4)
def spikes(S, rng, x, z, n, H, y=-.3):
    """Sedge flower stems: thin, higher than the leaves, with dark hanging catkins."""
    P = march(rng, np.stack([x + rng.normal(0, .10, n), np.full(n, y), z + rng.normal(0, .1, n)], 1), np.stack([rng.normal(.06, .20, n), np.ones(n), rng.normal(0, .15, n)], 1), rng.uniform(.7, 1.05, n) * H, 14, droop=rng.uniform(.1, .55, n), wind=.04, wander=.02); tubes(S, 1, P, np.linspace(.0042, .0022, 14)[None].repeat(n, 0), tone(rng, (.27, .215, .105), n, .25), .15, 4)
    q = np.repeat(np.arange(n), 5); u = np.tile(np.linspace(.72, .985, 5), n)[:, None]; p, t = at(P[q], u); p, t = p[:, 0], t[:, 0]; C = march(rng, p, t * .7 + np.stack([rng.normal(.25, .3, len(q)), -.3 * np.ones(len(q)), rng.normal(0, .3, len(q))], 1), rng.uniform(.035, .075, len(q)), 6, droop=1.0); tubes(S, 0, C, .0066 * np.array([.4, 1, 1.05, 1, .8, .25])[None].repeat(len(q), 0), tone(rng, (.115, .070, .042), len(q), .3), .25, 6)
def rushes(S, rng, x, z, n, H, spread=.35, y=-.35):
    """Soft rush: round green needles, brown at the tip, a small tuft of seed on one side."""
    a = rng.normal(0, spread, n); P = march(rng, np.stack([x + rng.normal(0, .10, n), np.full(n, y), z + rng.normal(0, .09, n)], 1), np.stack([a + .05, np.ones(n), rng.normal(0, spread * .8, n)], 1), rng.uniform(.55, 1.05, n) * H, 10, droop=rng.uniform(0, .35, n), wander=.02); v = np.linspace(0, 1, 10)[None, :, None]; c = tone(rng, (.120, .150, .066), n, .3)[:, None] * (1 - sst(.55, .95, v)) + tone(rng, (.30, .205, .10), n, .3)[:, None] * sst(.55, .95, v)
    for i in np.where(rng.uniform(0, 1, n) < .14)[0]: turn(P[i], int(rng.integers(3, 8)), rng.uniform(.8, 2.2) * rng.choice([1, -1]))
    tubes(S, 1, P, np.linspace(.0048, .0020, 10)[None].repeat(n, 0), c * lerp(.45, 1.05, v), .2, 4); q = np.where(rng.uniform(0, 1, n) < .5)[0]; p = np.repeat(at(P[q], np.full((len(q), 1), .80))[0][:, 0], 14, 0); F = march(rng, p, rng.normal(0, 1, (len(p), 3)) + [.5, .4, 0], rng.uniform(.015, .038, len(p)), 3); tubes(S, 0, F, np.array([.0022, .0026, .0014])[None].repeat(len(p), 0), tone(rng, (.17, .105, .06), len(p), .3), .3, 3)
def umbel(S, rng, x, z, H, lean=0., y=-.4, r=1.):
    """A dead hogweed: ribbed hollow stem, a few bowls of rays, most of the seed gone."""
    k = 18; P = march(rng, np.array([[x, y, z]]), np.array([[lean, 1, 0]]), np.array([H - y]), k, wander=.03); R = (np.linspace(.0135, .0060, k) * r)[None]; c = np.array((.225, .150, .092)); tubes(S, 1, P, R, c * lerp(.55, 1.1, np.linspace(0, 1, k))[None, :, None], .08, 8)
    for u in (.34, .58, .80): p = at(P, np.array([[u]]))[0][0]; beads(S, 1, p, np.array([[.016, .012, .016]]) * r, c * .8)
    B, Rb, Lb, _ = shoots(rng, P, R, np.array([H]), 5, u=(.40, .86), angle=(24, 42), ratio=(.20, .34), rr=.62, k=10, taper=.6, rmin=.0042, shape=.35, up=.45, wander=.05); tubes(S, 1, B, Rb, c, .08, 6)
    ends = [(P[0, -1], unit(P[0, -1] - P[0, -2]), .23 * r)] + [(b[-1], unit(b[-1] - b[-2]), rng.uniform(.10, .19) * r) for b in B]
    for p, d, s in ends:
        n = int(rng.integers(17, 27)); d = unit(d + rng.normal(0, .16, 3)); a = np.arange(n) * 2.4; q = np.sqrt((np.arange(n) + .6) / n) * .98; s1 = unit(np.cross(d, [0, .1, 1.])); s2 = np.cross(s1, d); D = d * .62 + (s1 * np.cos(a)[:, None] + s2 * np.sin(a)[:, None]) * q[:, None] * 1.05; go = rng.uniform(0, 1, n) < .84; D = D[go]; n = len(D); W = march(rng, p[None].repeat(n, 0), D, np.full(n, s) * rng.uniform(.86, 1.12, n), 7, up=.10, wander=.05); tubes(S, 1, W, np.linspace(.0030, .0019, 7)[None].repeat(n, 0), tone(rng, c * .95, n, .2), .15, 4)
        e = np.repeat(W[:, -1], 11, 0); de = np.repeat(unit(W[:, -1] - W[:, -2]), 11, 0); F = march(rng, e, de * .8 + rng.normal(0, .55, e.shape), rng.uniform(.12, .24, len(e)) * s, 3); tubes(S, 1, F, np.array([.0014, .0013, .0011])[None].repeat(len(e), 0), np.array((.21, .14, .085)), .2, 3); g = rng.uniform(0, 1, len(e)) < .62; w = F[g, -1]; beads(S, 0, w, np.stack([np.full(len(w), .0048), np.full(len(w), .0060), np.full(len(w), .003)], 1), tone(rng, (.30, .205, .115), len(w), .35), .45)
def dock(S, rng, x, z, H, lean=0., y=-.4):
    """Curled dock: a rusty candle of seed."""
    k = 16; P = march(rng, np.array([[x, y, z]]), np.array([[lean, 1, 0]]), np.array([H - y]), k, wander=.04); R = np.linspace(.0085, .0030, k)[None]; c = np.array((.24, .095, .052)); tubes(S, 1, P, R, c * lerp(.5, 1, np.linspace(0, 1, k))[None, :, None], .05, 6); B, Rb, Lb, _ = shoots(rng, P, R, np.array([H]), 9, u=(.38, .92), angle=(14, 28), ratio=(.14, .30), rr=.6, k=8, taper=.6, rmin=.0028, shape=.5, up=.3); tubes(S, 1, B, Rb, c, .05, 4)
    for q, n in ((B, 95), (P[:, k // 2:], 420)): m = len(q); u = rng.uniform(.12, 1, (m, n)); p = at(q, u)[0].reshape(-1, 3) + rng.normal(0, .0095, (m * n, 3)); s = rng.uniform(.0045, .0082, m * n); beads(S, 0, p, np.stack([s, s * 1.1, s * .7], 1), tone(rng, (.285, .105, .050), m * n, .45, .1), .4)

def sedge_a(rng, S):
    # in front of everything, so few and big: two great tussocks and a small one, flower stems, a dock
    for x, z, n, L, s, w, l in ((-1.45, .0, 620, 1.75, 1.05, .30, -.05), (.95, .25, 480, 1.45, 1.0, .42, .10), (2.35, -.1, 210, .95, .95, .35, .15), (-2.65, .3, 130, .80, .9, .5, -.15), (-.25, -.4, 170, 1.05, .8, .3, .0)): tussock(S, rng, x, z, n, L, s, w, y=-.42, lean=l)
    spikes(S, rng, -1.4, 0, 22, 2.45, -.4); spikes(S, rng, 1.0, .2, 13, 2.0, -.4); dock(S, rng, .05, .5, 1.75, .10); dock(S, rng, .22, .4, 1.25, .22)
    n = 230; X = rng.uniform(-2.9, 3.0, n); P = march(rng, np.stack([X, np.full(n, -.45), rng.uniform(-.4, .6, n)], 1), np.stack([rng.normal(.1, .5, n), np.ones(n), rng.normal(0, .3, n)], 1), rng.uniform(.3, .75, n), 9, droop=rng.uniform(.3, 1.4, n)); ribbons(S, 0, P, rng.uniform(.004, .008, n)[:, None] * blade(9)[None], across(rng, P), tone(rng, (.22, .17, .075), n, .5, .12)[:, None] * lerp(.4, 1, np.linspace(0, 1, 9))[None, :, None], .4)
def sedge_b(rng, S):
    # the taller one: dead hogweed standing out of rush and sedge
    umbel(S, rng, -.55, .3, 2.58, -.03); umbel(S, rng, .35, .1, 2.12, .09, r=.9); umbel(S, rng, 1.75, .2, 1.62, .05, r=.8); umbel(S, rng, -1.5, -.1, 1.45, -.10, r=.75)
    rushes(S, rng, -1.75, .1, 190, 1.55); rushes(S, rng, 1.25, -.1, 150, 1.35); rushes(S, rng, 2.45, .2, 90, .95); rushes(S, rng, -2.45, .0, 60, .8); tussock(S, rng, .25, .0, 420, 1.35, 1.0, .35, y=-.42, lean=.06); tussock(S, rng, -.95, .35, 240, 1.0, .95, .4, y=-.42, lean=-.08); tussock(S, rng, 2.05, .3, 160, .85, 1., .3, y=-.42, lean=.2); dock(S, rng, 2.75, .2, 1.2, .16)
    n = 230; X = rng.uniform(-2.7, 3.1, n); P = march(rng, np.stack([X, np.full(n, -.45), rng.uniform(-.4, .6, n)], 1), np.stack([rng.normal(.1, .5, n), np.ones(n), rng.normal(0, .3, n)], 1), rng.uniform(.3, .75, n), 9, droop=rng.uniform(.3, 1.4, n)); ribbons(S, 0, P, rng.uniform(.004, .008, n)[:, None] * blade(9)[None], across(rng, P), tone(rng, (.22, .17, .075), n, .5, .12)[:, None] * lerp(.4, 1, np.linspace(0, 1, 9))[None, :, None], .4)
