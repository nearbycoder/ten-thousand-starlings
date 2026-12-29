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
    C = tone(rng, col, c, .38, .07) * (light[par] if np.ndim(light) else light)[:, None] if np.ndim(light) else tone(rng, col, c, .38, .07) * light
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
    n = 300; X = clumped(rng, n, den, -2.5, 2.75); H = top(X) * rng.uniform(.74, 1.06, n); H[rng.uniform(0, 1, n) < .10] *= .6
    stand(S, rng, X, rng.uniform(-.9, .9, n), H, .035 + .05 * (X + .3) / 2.5 + rng.normal(0, .055, n), broken=.09)
    litter(S, rng, -2.45, 2.7, 130, .6, env=lambda x: np.clip(den(x) * 1.6, 0, 1))
def reeds_a(rng, S):
    top = lambda x: np.interp(x, [-3.7, -3.0, -2.2, -1.5, -.6, .2, 1.0, 1.7, 2.4, 3.1, 3.9], [.8, 1.5, 1.9, 1.65, 2.35, 2.95, 2.8, 2.15, 2.3, 1.7, .9])
    den = lambda x: np.interp(x, [-3.7, -3., -2.3, -1.6, -.9, 0, .9, 1.55, 2.2, 3.0, 3.8], [.04, .4, .72, .2, .7, 1., .95, .26, .66, .4, .03]) * (.5 + 1. * vnoise(x * 2.7, 3., 0., 7))
    n = 430; X = clumped(rng, n, den, -3.65, 3.85); H = top(X) * rng.uniform(.72, 1.06, n); H[rng.uniform(0, 1, n) < .10] *= .6
    stand(S, rng, X, rng.uniform(-1., 1., n), H, .03 + .04 * X / 3.5 + rng.normal(0, .055, n), broken=.08)
    litter(S, rng, -3.6, 3.75, 190, .6, env=lambda x: np.clip(den(x) * 1.6, 0, 1))
