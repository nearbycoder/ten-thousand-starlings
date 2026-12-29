"""Winter trees: alder, pollard willow, scrub, and the far tree line."""
import numpy as np, math
from grow import *
from reeds import blade, across, turn, mixc, clumped

def tuft(S, rng, x0, x1, n, H=(.25, .9), z=(-.5, .95), y=-.35, env=None, cols=((.27, .20, .085), (.105, .110, .042), (.17, .12, .06)), w=(.006, .012), lean=.12, dark=.45, droop=(.2, 1.4), tr=.45):
    """Dead grass and rush at the foot of something: thin, uneven, never a mound."""
    X = rng.uniform(x0, x1, n); e = env(X) if env else np.ones(n); q = rng.uniform(0, 1, n) < np.clip(e * 1.3, 0, 1); X, e = X[q], e[q]; n = len(X); ln = rng.uniform(*H, n) * (.45 + .55 * e) + .25
    P = march(rng, np.stack([X, np.full(n, y), rng.uniform(*z, n)], 1), np.stack([rng.normal(lean, .42, n), np.ones(n), rng.normal(0, .3, n)], 1), ln, 8, droop=rng.uniform(*droop, n), wind=.10, wander=.06)
    c = np.array(cols)[rng.integers(0, len(cols), n)] * np.exp(rng.normal(0, .3, (n, 1))); ribbons(S, 0, P, rng.uniform(*w, n)[:, None] * blade(8)[None], across(rng, P), c[:, None] * lerp(dark, 1.05, np.linspace(0, 1, 8))[None, :, None], tr)
def bank(S, rng, x0, x1, top, z=(-.7, .9), col=(.060, .050, .030), nx=140, nz=26, seed=5, y0=-.75, rough=.10):
    """A low lumpy foot of earth with soft ends, mostly hidden by grass."""
    x = np.linspace(x0, x1, nx); q = np.linspace(0, 1, nz)[:, None]; e = sst(x0, x0 + (x1 - x0) * .3, x) * sst(x1, x1 - (x1 - x0) * .3, x); zz = lerp(z[1], z[0], q); Y = lerp(y0, top, np.sin(q * math.pi * .5) ** .8 * e[None]) + rough * fbm(x[None] * 2.2, zz * 3, 0, 4, seed) * (.3 + e[None])
    V = np.stack([np.broadcast_to(x, Y.shape), Y, np.broadcast_to(zz, Y.shape)], -1); g = .75 + .5 * vnoise(x[None] * 6, zz * 6, 0, seed + 3); surface(S, 0, V, np.asarray(col)[None, None] * g[..., None])

def twigs(S, rng, P, R, L, spec, col, tip, sides=(5, 4, 3, 3), light=None, slot=0, trans=0.):
    """Branches off branches. spec: one dict of shoots() options per order. Colour runs from bark to young wood."""
    out = [(P, R, L)]; lt = np.ones(len(P)) if light is None else light; n = len(spec)
    for i, sp in enumerate(spec):
        P, R, L, par = shoots(rng, P, R, L, **sp); lt = lt[par] * np.exp(rng.normal(0, .10, len(par))); t = (i + 1) / n; v = np.linspace(0, 1, P.shape[1])[None, :, None]; a = np.asarray(col) * (1 - t) + np.asarray(tip) * t; b = np.asarray(col) * (1 - min(1, t + .3)) + np.asarray(tip) * min(1, t + .3)
        tubes(S, slot, P, R, (a * (1 - v) + b * v) * lt[:, None, None], trans * t, sides[min(i, len(sides) - 1)]); out.append((P, R, L))
    return out

def ivy(S, rng, p, n, r, col=(.040, .054, .026), size=(.035, .085)):
    """Leaves in a sleeve round a stem given by points p (k,3) with sleeve r (k,)."""
    u = rng.beta(1.0, 1.5, n) * (len(p) - 1); i = np.minimum(u.astype(int), len(p) - 2); f = (u - i)[:, None]; c = p[i] * (1 - f) + p[i + 1] * f; a = rng.uniform(-.3, math.pi + .3, n); bump = vnoise(u * 1.9, a * 1.3, 0, 77); rr = np.interp(u, np.arange(len(p)), r) * rng.uniform(.75, 1.2, n) * (.55 + 1.1 * bump); go = bump > rng.uniform(.12, .45, n); u, i, f, c, rr, a = u[go], i[go], f[go], c[go], rr[go], a[go]; n = len(u)
    q = c + np.stack([np.cos(a) * rr, rng.normal(0, .05, n), np.sin(a) * rr], 1); d = unit(np.stack([np.cos(a) * .6 + rng.normal(0, .5, n), rng.normal(-.5, .4, n), np.full(n, .35)], 1)); L = rng.uniform(*size, n); P = np.stack([q, q + d * L[:, None] * .5, q + d * L[:, None]], 1); P[:, 1, 2] += .01
    ribbons(S, 2, P, L[:, None] * np.array([.10, .42, .04])[None], unit(np.cross(d, np.stack([rng.normal(0, .5, n), rng.normal(.3, .5, n), np.ones(n)], 1))), tone(rng, col, n, .55, .12), .22, .25)

def alder(rng, S):
    """Three grown stems and two poles off one stool: straight leaders, long level limbs, crowns thin enough to see dusk through; cones and catkins; ivy up one."""
    bark = (.078, .063, .053); young = (.118, .068, .056)
    stems = [(-.42, .0, -.105, 7.9, .150), (.22, .25, .035, 9.0, .170), (.62, -.25, .20, 7.2, .120), (-.80, .15, -.31, 5.6, .080), (.05, -.4, -.02, 6.2, .085)]
    for j, (x, z, l, h, r) in enumerate(stems):
        k = 30; P = march(rng, np.array([[x, -.55, z]]), np.array([[l * 1.7, 1., rng.normal(0, .04)]]), np.array([h + .45]), k, up=.30, wander=.075); v = np.linspace(0, 1, k); R = (r * (1 - v) ** 1.05 + .009)[None]; R[0, :3] *= [1.6, 1.25, 1.06]; lt = np.array([[1., 1.1, .85, .9, .7][j]])
        bole(S, 0, P[0, :19], R[0, :19], np.array(bark) * lt[0], 26, 150, 11 + j, .05, .16, lambda c, V, a, Y, l_, rd: c * (1 + .75 * np.clip(fbm(np.cos(a)[None] * 2 + 9, Y * 1.6, np.sin(a)[None] * 2, 3, 40 + j) - .2, 0, 1)[..., None] * np.array([1.1, 1.2, 1.0])), 14.); tubes(S, 0, P[:, 17:], R[:, 17:], np.array(bark) * lt[0], 0, 8)
        L = np.array([h]); n1 = int(9 + h * 4.4)
        o = twigs(S, rng, P, R, L, [dict(n=n1, u=(.22, .985), angle=(48, 84), ratio=(.24, .43), rr=.36, k=14, taper=.16, rmin=.008, shape=.80, plane=.85, jitter=.7, up=.13, wander=.16),
                                    dict(n=11, u=(.14, .98), angle=(30, 62), ratio=(.24, .50), rr=.5, k=9, taper=.3, rmin=.0050, shape=.55, plane=.85, up=.10, wander=.17),
                                    dict(n=6, u=(.12, .98), angle=(28, 60), ratio=(.30, .60), rr=.65, k=6, taper=.5, rmin=.0036, shape=.4, plane=.9, up=.12, wander=.2, keep=.93),
                                    dict(n=3, u=(.2, .97), angle=(26, 55), ratio=(.32, .62), rr=.8, k=4, taper=.6, rmin=.0030, shape=.3, up=.12, wander=.2, keep=.8)], bark, young, sides=(6, 4, 3, 3), light=lt, trans=.10)
        T = o[3][0]; m = len(T); q = np.where(rng.uniform(0, 1, m) < .17)[0]; p = T[q, -1]; c = np.repeat(p, 3, 0) + rng.normal(0, .020, (len(q) * 3, 3)) - [0, .018, 0]; s = rng.uniform(.008, .0135, len(c)); beads(S, 0, c, np.stack([s, s * 1.4, s], 1), tone(rng, (.060, .042, .032), len(c), .3))
        q = np.where(rng.uniform(0, 1, m) < .12)[0]; q = np.repeat(q, 3); p = T[q, -1]; C = march(rng, p, np.stack([rng.normal(.1, .3, len(q)), -np.ones(len(q)), rng.normal(0, .2, len(q))], 1), rng.uniform(.05, .10, len(q)), 4, wander=.05); tubes(S, 0, C, np.full((len(q), 4), .0050) * np.array([.7, 1, 1, .6])[None], tone(rng, (.21, .105, .080), len(q), .3), .25, 4)
        if j == 1: ivy(S, rng, P[0, 1:15], 2100, R[0, 1:15] + np.linspace(.075, .02, 14))
        if j == 0: ivy(S, rng, P[0, 1:8], 420, R[0, 1:8] + .025)
    m = 26; X = rng.normal(0, .55, m); P = march(rng, np.stack([X, np.full(m, -.4), rng.normal(.1, .3, m)], 1), np.stack([X * .35 + rng.normal(0, .1, m), np.ones(m), rng.normal(0, .2, m)], 1), rng.uniform(.8, 2.4, m), 12, up=.2, wander=.08); R = np.linspace(.010, .0036, 12)[None] * rng.uniform(.8, 1.3, (m, 1)); tubes(S, 0, P, R, np.array(young) * .9, 0, 5); twigs(S, rng, P, R, np.full(m, 1.4), [dict(n=7, u=(.3, .97), angle=(25, 45), ratio=(.14, .35), rmin=.0034, up=.2)], young, young)
    env = lambda x: np.exp(-(x / 1.7) ** 2) * (.40 + 1. * vnoise(x * 2.3, 0, 0, 3)); bank(S, rng, -2.9, 2.9, .13); tuft(S, rng, -3.2, 3.2, 1500, (.2, .75), env=env, y=-.15)
    m = 26; X = rng.normal(0, 1.2, m); P = march(rng, np.stack([X, np.full(m, -.2), rng.uniform(.2, .9, m)], 1), np.stack([rng.normal(0, .9, m), np.ones(m), rng.normal(.2, .3, m)], 1), rng.uniform(.7, 1.6, m), 20, droop=1.3, wander=.1); tubes(S, 0, P, np.linspace(.008, .0035, 20)[None].repeat(m, 0), tone(rng, (.16, .075, .06), m, .3), .05, 4)

def willow(rng, S):
    """An old pollard: a leaning, split, knuckled bole and a season or six of whips, olive at the foot, burnt orange at the tips."""
    bk = (.150, .125, .092)
    moss = lambda c, V, a, Y, l, rd: c * (1 - sst(.15, .6, fbm(np.cos(a)[None] * 1.5 + 2, Y * .9, np.sin(a)[None] * 1.5, 4, 71) + .35 * np.cos(a - 2.6)[None])[..., None] * np.array([.46, .34, .60]))
    P = np.array([[-.42, -.6, 0], [-.36, .0, 0], [-.22, .8, .02], [-.04, 1.55, .0], [.06, 2.15, 0], [.10, 2.55, 0], [.12, 2.85, 0]], float); R = np.array([.80, .56, .46, .45, .54, .60, .30]); bole(S, 0, P, R, bk, 140, 320, 21, .15, .16, moss, 26.)
    knots = []
    for q, (x, y, z, r, h, l) in enumerate(((-.42, 2.5, .15, .25, .55, -.55), (.02, 2.7, .25, .27, .62, -.05), (.52, 2.55, .1, .27, .6, .5), (.78, 2.25, .2, .19, .42, .8), (-.68, 2.2, -.05, .18, .4, -.85), (.3, 2.75, -.3, .22, .55, .22), (-.2, 2.7, -.35, .22, .55, -.3))):
        d = unit(np.array([l, 1., z])); p0 = np.array([x * .28, y - .42, z * .3]); p = np.stack([p0 + d * h * t * 1.12 + np.array([x * .42 * min(1, t * 1.6), -.03, 0]) for t in np.linspace(0, 1, 5)]); bole(S, 0, p, np.array([r * 1.15, r * 1.02, r * 1.18, r * .95, r * .30]), np.array(bk) * .92, 60, 90, 30 + q, .16, .42, moss, 22.); knots.append((p[3], d, r, l))
    # a hollow with a dark mouth, and a torn limb
    a = np.linspace(0, math.tau, 40); V = np.stack([np.stack([-.16 + np.cos(a) * .115 * s * (1 + .2 * np.sin(3 * a + 1)), 1.22 + np.sin(a) * .29 * s, np.full(40, .475 - .10 * (1 - s))], -1) for s in np.linspace(.02, 1, 8)]); surface(S, 0, V, np.array([.020, .015, .012])[None, None] * np.linspace(.6, 2.3, 8)[:, None, None], N=np.broadcast_to(np.array([0, 0, 1.]), V.shape))
    W = []
    for q, (p, d, r, l) in enumerate(knots):                          # the poles of older cuts, then this year's whips
        m = 36; a = rng.normal(0, .36, m) + l * .72; b = rng.normal(0, .4, m); dd = np.stack([np.sin(a), np.cos(a) * np.cos(b * .5), np.sin(b)], 1); s = p + np.stack([np.sin(a) * r * .8, np.cos(a) * r * .55, np.sin(b) * r * .8], 1); L = (1.5 + 2.65 * rng.beta(2., 1.5, m)) * (1 - .22 * np.abs(a)) * (.86 + .28 * vnoise(a * 3.1, q, 0, 5)); old = rng.uniform(0, 1, m) < .16; W.append((s, dd, np.where(old, L * 1.08, L), np.where(old, rng.uniform(.022, .038, m), rng.uniform(.0085, .015, m)), old))
    s, dd, L, r, old = [np.concatenate([w[i] for w in W]) for i in range(5)]; m = len(s); k = 18; P = march(rng, s, dd, L, k, up=.10, droop=np.abs(dd[:, 0]) * .42 + .05, wind=.05, wander=.05); v = np.linspace(0, 1, k); R = np.maximum(r[:, None] * (1 - .88 * v)[None], .0030); lt = np.exp(rng.normal(0, .16, m)) * (.78 + .30 * sst(-.4, .4, s[:, 2]))
    foot = np.array((.150, .112, .062)); hue = rng.uniform(0, 1, (m, 1)); tip = (np.array((.38, .150, .045)) * (1 - hue) + np.array((.31, .195, .062)) * hue)[:, None]; t = sst(.0, .75, v)[None, :, None] * np.where(old, .55, 1.)[:, None, None]; tubes(S, 1, P, R, (foot * (1 - t) + tip * t) * lt[:, None, None], .16 * sst(.2, .8, v)[None].repeat(m, 0), 5)
    twigs(S, rng, P, R, L, [dict(n=15, u=(.18, .985), angle=(12, 30), ratio=(.14, .40), rr=.55, k=10, taper=.35, rmin=.0032, shape=.55, plane=.9, up=.08, droop=.14, wind=.05, wander=.07, keep=.85), dict(n=5, u=(.15, .97), angle=(12, 32), ratio=(.24, .60), rr=.75, k=6, taper=.5, rmin=.0028, shape=.3, up=.05, droop=.1, wander=.08, keep=.75)], (.36, .155, .050), (.47, .205, .060), light=lt, slot=1, trans=.30)
    # last leaves, hanging on
    q = rng.integers(0, m, 260); u = rng.uniform(.35, 1, (260, 1)); p = at(P[q], u)[0][:, 0]; Q = march(rng, p, np.stack([rng.normal(.4, .5, 260), rng.normal(-.8, .3, 260), rng.normal(0, .4, 260)], 1), rng.uniform(.07, .13, 260), 5, droop=.6); ribbons(S, 1, Q, rng.uniform(.007, .011, 260)[:, None] * blade(5)[None], across(rng, Q), tone(rng, (.42, .28, .075), 260, .4), .6)
    env = lambda x: np.exp(-((x + .3) / 1.7) ** 2) * (.45 + .9 * vnoise(x * 2.3, 0, 0, 8)); bank(S, rng, -3.0, 2.6, .13, seed=9); tuft(S, rng, -3.3, 2.9, 1700, (.2, .85), env=env, y=-.15)
    m = 34; X = rng.normal(-.3, 1.1, m); P = march(rng, np.stack([X, np.full(m, -.3), rng.uniform(.3, .9, m)], 1), np.stack([rng.normal(0, 1., m), np.ones(m), rng.normal(.2, .3, m)], 1), rng.uniform(.8, 2.1, m), 14, droop=1.6, wander=.1); tubes(S, 0, P, np.linspace(.009, .004, 14)[None].repeat(m, 0), tone(rng, (.17, .070, .058), m, .3), .05, 4)
    q = np.repeat(np.arange(m), 7); p = at(P[q], rng.uniform(.2, 1, (len(q), 1)))[0][:, 0]; Q = march(rng, p, np.stack([rng.normal(0, .8, len(q)), rng.normal(-.2, .5, len(q)), rng.normal(.4, .3, len(q))], 1), rng.uniform(.05, .10, len(q)), 5, droop=.5); ribbons(S, 0, Q, rng.uniform(.014, .024, len(q))[:, None] * blade(5, .5, .5)[None], across(rng, Q, .8), tone(rng, (.17, .085, .05), len(q), .6, .2), .4)

def scrub(rng, S):
    """Sallow, a hawthorn with its haws, a tangle of bramble: wider than tall and nowhere closed."""
    bark = (.115, .092, .070)
    bush = [(-2.7, 1.9, 13, (.21, .125, .065), .25), (-1.25, 2.75, 17, (.24, .115, .055), .3), (1.95, 2.2, 14, (.20, .135, .060), .28), (2.95, 1.35, 9, (.23, .12, .06), .2)]
    for j, (x, h, m, tip, w) in enumerate(bush):
        X = x + rng.normal(0, w, m); sp = np.linspace(-.62, .62, m) + rng.normal(0, .12, m); P = march(rng, np.stack([X, np.full(m, -.5), rng.uniform(-.5, .5, m)], 1), np.stack([sp, np.ones(m), rng.normal(0, .3, m)], 1), (h + .5) * rng.uniform(.62, 1.05, m) * (1 - .12 * np.abs(sp)), 16, up=.30, wander=.09); R = rng.uniform(.018, .040, m)[:, None] * np.linspace(1, .22, 16)[None]; lt = np.exp(rng.normal(0, .15, m)) * rng.uniform(.65, 1.05); tubes(S, 0, P, R, np.array(bark) * lt[:, None], 0, 7)
        o = twigs(S, rng, P, R, np.full(m, h), [dict(n=9, u=(.22, .98), angle=(22, 52), ratio=(.26, .46), rr=.5, k=10, taper=.25, rmin=.0052, shape=.6, up=.18, wander=.12), dict(n=8, u=(.12, .985), angle=(20, 48), ratio=(.30, .60), rr=.6, k=7, taper=.4, rmin=.0036, shape=.45, up=.15, wander=.13), dict(n=3, u=(.2, .97), angle=(20, 45), ratio=(.35, .65), rr=.75, k=5, taper=.5, rmin=.0030, up=.12, wander=.12, keep=.8)], bark, tip, light=lt, trans=.16)
        T = o[2][0]; q = np.where(rng.uniform(0, 1, len(T)) < .22)[0]; c = T[q, -1]; s = rng.uniform(.006, .010, len(q)); beads(S, 1, c, np.stack([s, s * 1.6, s], 1), tone(rng, (.36, .30, .22), len(q), .25), .4)   # pussy willow buds
    # hawthorn: crooked, dense, leaning off the wind, red with haws
    m = 5; P = march(rng, np.stack([.55 + rng.normal(0, .12, m), np.full(m, -.5), rng.normal(0, .15, m)], 1), np.stack([np.linspace(-.35, .75, m), np.ones(m), rng.normal(0, .25, m)], 1), rng.uniform(2.6, 3.5, m), 16, up=.2, wind=.09, wander=.15); R = rng.uniform(.045, .075, m)[:, None] * np.linspace(1, .2, 16)[None]; tubes(S, 0, P, R, np.array((.105, .090, .075)), 0, 9)
    o = twigs(S, rng, P, R, np.full(m, 3.), [dict(n=15, u=(.25, .98), angle=(40, 80), ratio=(.26, .46), rr=.5, k=9, taper=.25, rmin=.007, shape=.55, up=.08, wind=.10, wander=.24), dict(n=11, u=(.10, .985), angle=(38, 75), ratio=(.26, .52), rr=.55, k=7, taper=.35, rmin=.0042, shape=.4, up=.05, wind=.08, wander=.26), dict(n=7, u=(.1, .97), angle=(38, 80), ratio=(.22, .52), rr=.7, k=5, taper=.5, rmin=.0032, wander=.24)], (.105, .090, .075), (.120, .078, .062))
    T = o[2][0]; q = rng.choice(len(T), 420); p = at(T[q], rng.uniform(.4, 1, (420, 1)))[0][:, 0]; c = np.repeat(p, 2, 0) + rng.normal(0, .022, (840, 3)) - [0, .03, 0]; s = rng.uniform(.0105, .0165, 840); balls(S, 2, c, np.stack([s, s * 1.12, s], 1), tone(rng, (.36, .042, .026), 840, .4, .06), .12)
    # bramble
    m = 120; X = np.clip(np.concatenate([rng.normal(-2.0, .8, 60), rng.normal(1.5, 1.1, 60)]), -3.3, 3.3); sg = np.where(rng.uniform(0, 1, m) < .5 - X * .16, 1, -1) * -1; sg = np.where(np.abs(X) > 2.3, -np.sign(X), sg); P = march(rng, np.stack([X, np.full(m, -.45), rng.uniform(-.2, .9, m)], 1), np.stack([sg * rng.uniform(.2, 1.1, m), np.ones(m), rng.normal(.15, .3, m)], 1), rng.uniform(1.0, 2.7, m), 16, droop=1.7, wander=.10); lt = np.exp(rng.normal(0, .25, m)); tubes(S, 1, P, np.linspace(.0095, .0045, 16)[None].repeat(m, 0), np.array((.20, .072, .062)) * lt[:, None], .05, 5)
    c = 11; q = np.repeat(np.arange(m), c); p = at(P[q], rng.uniform(.12, 1, (m * c, 1)))[0][:, 0]; n = len(q)
    for f in range(3):
        d = np.stack([rng.normal((f - 1) * .8, .3, n), rng.normal(-.15, .4, n), rng.normal(.4, .35, n)], 1); Q = march(rng, p, d, rng.uniform(.06, .115, n), 5, droop=.6); red = rng.uniform(0, 1, n)[:, None] < .35; ribbons(S, 1, Q, rng.uniform(.015, .026, n)[:, None] * blade(5, .5, .5)[None], across(rng, Q, .9), np.where(red, tone(rng, (.27, .080, .035), n, .5), tone(rng, (.115, .105, .045), n, .5, .15)), .45)
    env = lambda x: sst(4.1, 2.2, np.abs(x)) * (.35 + 1.0 * vnoise(x * 1.7, 0, 0, 6)); bank(S, rng, -3.8, 3.8, .10, seed=15); tuft(S, rng, -3.9, 3.9, 2600, (.2, .95), env=env, y=-.15)
