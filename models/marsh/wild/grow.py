"""Growing things as curves. Everything here ends up in a Sheet: painted triangles that marshwild.blood reads.
Strands are arrays: P (m, k, 3) places, R (m, k) radii. One unit is a metre, y up, z towards the viewer."""
import math, struct
import numpy as np

def lerp(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def _lat(ix, iy, iz, s):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (s * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177 & 0x7fffffff; h = h ^ (h >> 16)
    return (h & 0xffff) / 65535.0
def vnoise(x, y, z=0., s=0, px=None, py=None):
    """Smooth lattice noise 0..1, tiling every px, py cells when given."""
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    xi, yi, zi = np.floor(x), np.floor(y), np.floor(z); a, b, c = x - xi, y - yi, z - zi
    a, b, c = [q * q * q * (q * (q * 6 - 15) + 10) for q in (a, b, c)]; out = 0.
    for k in (0, 1):
        wc = c if k else 1 - c
        for j in (0, 1):
            wb = b if j else 1 - b
            for i in (0, 1):
                wa = a if i else 1 - a; X, Y = xi + i, yi + j
                if px: X = np.mod(X, px)
                if py: Y = np.mod(Y, py)
                out = out + wa * wb * wc * _lat(X, Y, zi + k, s)
    return out
def fbm(x, y, z=0., o=4, s=0, px=None, py=None, g=.5):
    """-1..1 or so."""
    a, t, r = 1., 0., 0.
    for i in range(o):
        f = 2 ** i; r = r + a * (vnoise(np.asarray(x) * f, np.asarray(y) * f, np.asarray(z) * f + i * 7.3, s + i, px and px * f, py and py * f) * 2 - 1); t += a; a *= g
    return r / t * 1.6

class Sheet:
    ROUGH = (.92, .74, .52, .10)
    def __init__(s, bounds): s.b = bounds; s.q = [[] for _ in s.ROUGH]; s.n = [0] * len(s.ROUGH)
    def add(s, slot, P, N, C, M, I):
        """P N (n,3), C colour (n,3), M (n,2) light given off and light let through, I (t,3)"""
        n = len(P)
        if n == 0: return
        s.q[slot].append((np.asarray(P, np.float32), np.asarray(N, np.float32), np.clip(np.broadcast_to(C, (n, 3)), .003, .97).astype(np.float32), np.broadcast_to(M, (n, 2)).astype(np.float32), np.asarray(I, np.uint32) + s.n[slot])); s.n[slot] += n
    def tris(s): return sum(len(q[4]) for a in s.q for q in a)
    def save(s, path, spp, mask):
        out = []; k = 0
        for i, a in enumerate(s.q):
            if not a: continue
            P, N, C, M, I = [np.concatenate([q[j] for q in a]) for j in range(5)]; k += 1
            col = np.concatenate([M, np.ones((len(M), 1), np.float32)], 1) if mask else C
            out += [struct.pack('<3f', 1. if mask else s.ROUGH[i], len(P), I.size), np.concatenate([P, unit(N).astype(np.float32), col], 1).astype('<f4').tobytes(), I.astype('<u4').tobytes()]
        with open(path, 'wb') as f: f.write(struct.pack('<7f', *s.b, spp, mask, k)); [f.write(q) for q in out]
    def peek(s, path, width=1200, bg=(.80, .62, .50), sel=None):
        """A quick flat look without bloodshot."""
        import cv2
        x0, y0, x1, y1 = s.b; k = width * 2 / (x1 - x0); H = int((y1 - y0) * k); im = np.ones((H, width * 2, 3), np.float32) * np.array(bg, np.float32); T = []; D = []; K = []
        for a in s.q:
            for P, N, C, M, I in a:
                I = I - I.min(); t = P[I]; T.append(np.stack([(t[..., 0] - x0) * k, (y1 - t[..., 1]) * k], -1)); D.append(t[..., 2].mean(1)); nz = np.abs(unit(N)[I][..., 2].mean(1)); K.append(C[I].mean(1) * (.45 + .55 * nz[:, None]))
        T, D, K = np.concatenate(T), np.concatenate(D), np.concatenate(K); o = np.argsort(D); T = np.round(T[o] * 16).astype(np.int32); K = np.clip(K[o], 0, 1) ** (1 / 2.2)
        for t, c in zip(T, K.tolist()): cv2.fillConvexPoly(im, t, c, cv2.LINE_AA, 4)
        im = cv2.resize(im, (width, H // 2), interpolation=cv2.INTER_AREA); cv2.imwrite(path, (np.clip(im[..., ::-1], 0, 1) * 255).astype(np.uint8))

def _wide(C, m, k): C = np.asarray(C, float); return np.broadcast_to(C[:, None, :] if C.ndim == 2 else C, (m, k, 3))
def _w1(a, m, k): a = np.asarray(a, float); return np.broadcast_to(a[:, None] if a.ndim == 1 else a, (m, k))

def tubes(S, slot, P, R, C, trans=0., sides=4, emit=0.):
    P = np.asarray(P, float); m, k = P.shape[:2]
    if m == 0: return
    R = _w1(R, m, k); T = unit(np.gradient(P, axis=1)); ref = np.broadcast_to(np.array([.05, .02, 1.]), T.shape); Sx = np.cross(T, ref); bad = np.linalg.norm(Sx, axis=-1) < .15
    Sx[bad] = np.cross(T[bad], np.array([0., 1., .1])); Sx = unit(Sx); B = np.cross(Sx, T); a = (np.arange(sides) + .5) / sides * math.tau
    d = np.cos(a)[None, None, :, None] * Sx[:, :, None] + np.sin(a)[None, None, :, None] * B[:, :, None]; V = P[:, :, None] + d * R[:, :, None, None]
    j, i, q = np.meshgrid(np.arange(m), np.arange(k - 1), np.arange(sides), indexing='ij'); q2 = (q + 1) % sides; o = lambda i, q: (j * k + i) * sides + q
    A, Bb, Cc, D = o(i, q), o(i, q2), o(i + 1, q2), o(i + 1, q); I = np.concatenate([np.stack([A, Bb, Cc], -1).reshape(-1, 3), np.stack([A, Cc, D], -1).reshape(-1, 3)])
    col = np.repeat(_wide(C, m, k)[:, :, None], sides, 2).reshape(-1, 3); M = np.zeros((m * k * sides, 2)); M[:, 1] = np.repeat(_w1(trans, m, k)[:, :, None], sides, 2).ravel(); M[:, 0] = emit
    S.add(slot, V.reshape(-1, 3), d.reshape(-1, 3), col, M, I)

def ribbons(S, slot, P, W, D, C, trans=.6, fold=.35):
    """Leaves: a spine, half widths, the direction across, a fold along the middle."""
    P = np.asarray(P, float); m, k = P.shape[:2]
    if m == 0: return
    W = _w1(W, m, k)[..., None]; T = unit(np.gradient(P, axis=1)); D = np.broadcast_to(D[:, None] if np.ndim(D) == 2 else D, (m, k, 3)); D = unit(D - (D * T).sum(-1, keepdims=True) * T); N = np.cross(T, D); N = np.where(N[..., 2:3] < 0, -N, N)
    V = np.stack([P - D * W + N * W * fold, P, P + D * W + N * W * fold], 2); nn = np.stack([N + D * fold * 1.3, N, N - D * fold * 1.3], 2)
    j, i, q = np.meshgrid(np.arange(m), np.arange(k - 1), np.arange(2), indexing='ij'); o = lambda i, q: (j * k + i) * 3 + q; A, B, Cc, E = o(i, q), o(i, q + 1), o(i + 1, q + 1), o(i + 1, q)
    I = np.concatenate([np.stack([A, B, Cc], -1).reshape(-1, 3), np.stack([A, Cc, E], -1).reshape(-1, 3)]); cc = _wide(C, m, k); col = np.stack([cc * 1.06, cc * .86, cc * .98], 2).reshape(-1, 3)
    M = np.zeros((m * k * 3, 2)); M[:, 1] = np.repeat(_w1(trans, m, k)[:, :, None], 3, 2).ravel(); S.add(slot, V.reshape(-1, 3), nn.reshape(-1, 3), col, M, I)

_OV = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]], float); _OI = np.array([[0, 1, 2], [1, 3, 2], [3, 4, 2], [4, 0, 2], [1, 0, 5], [3, 1, 5], [4, 3, 5], [0, 4, 5]])
def beads(S, slot, P, r, C, trans=0., stretch=None):
    """Berries, cones, seed: tiny eight-sided drops. r (m,) or (m,3)"""
    P = np.asarray(P, float); m = len(P)
    if m == 0: return
    r = np.asarray(r, float); r = r[:, None].repeat(3, 1) if r.ndim == 1 else r; V = P[:, None] + _OV[None] * r[:, None]; I = (np.arange(m)[:, None, None] * 6 + _OI[None]).reshape(-1, 3)
    M = np.zeros((m * 6, 2)); M[:, 1] = trans; C = np.broadcast_to(C, (m, 3)); S.add(slot, V.reshape(-1, 3), np.broadcast_to(_OV[None], (m, 6, 3)).reshape(-1, 3), np.repeat(C, 6, 0), M, I)

def surface(S, slot, V, C, trans=0., N=None, wrap=False):
    """A grid (a, b, 3) with normals worked out from the grid. b runs across, a runs up."""
    a, b = V.shape[:2]
    if N is None:
        if wrap: W = np.concatenate([V[:, -2:-1], V, V[:, 1:2]], 1); du = (W[:, 2:] - W[:, :-2])
        else: du = np.gradient(V, axis=1)
        N = unit(np.cross(du, np.gradient(V, axis=0)))
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); o = lambda i, j: i * b + j
    I = np.concatenate([np.stack([o(i, j), o(i, j + 1), o(i + 1, j + 1)], -1).reshape(-1, 3), np.stack([o(i, j), o(i + 1, j + 1), o(i + 1, j)], -1).reshape(-1, 3)]); M = np.zeros((a * b, 2)); M[:, 1] = np.asarray(trans).ravel() if np.ndim(trans) else trans
    S.add(slot, V.reshape(-1, 3), N.reshape(-1, 3), np.broadcast_to(C, V.shape).reshape(-1, 3), M, I)

def tone(rng, base, m, a=.3, hue=.08):
    """m shades of one colour."""
    q = np.exp(rng.normal(0, a * .55, m)); w = rng.normal(0, hue, m); b = np.asarray(base, float)
    return b[None] * q[:, None] * np.stack([1 + w, np.ones(m), 1 - w], 1)

def at(P, u):
    """Points and tangents at u (m, c) in 0..1 along strands P (m, k, 3) -> (m, c, 3) twice."""
    m, k = P.shape[:2]; q = np.clip(u, 0, 1) * (k - 1); i = np.minimum(q.astype(int), k - 2); f = (q - i)[..., None]; j = np.arange(m)[:, None]
    return P[j, i] * (1 - f) + P[j, i + 1] * f, unit(P[j, i + 1] - P[j, i])
def at1(R, u): m, k = R.shape; q = np.clip(u, 0, 1) * (k - 1); i = np.minimum(q.astype(int), k - 2); f = q - i; j = np.arange(m)[:, None]; return R[j, i] * (1 - f) + R[j, i + 1] * f

def march(rng, p, d, L, k, up=0., wind=0., wander=.1, droop=0., flat=1.):
    """Walk m strands of k points from p along d. up: how much they turn to the light, droop grows towards the tip."""
    m = len(p); P = np.empty((m, k, 3)); P[:, 0] = p; d = unit(d); st = (np.asarray(L) / (k - 1))[:, None]; w = rng.normal(0, 1, (m, 3)) * wander * .6
    for i in range(1, k):
        u = i / (k - 1); w = w * .6 + rng.normal(0, 1, (m, 3)) * wander; g = np.zeros((m, 3)); g[:, 1] = np.asarray(up) - np.asarray(droop) * u * u * 2; g[:, 0] = wind
        d = unit(d + (g * 2.2 + w * 1.4) / (k - 1) * 2.2); d[:, 2] *= flat; P[:, i] = P[:, i - 1] + d * st
    return P

def shoots(rng, P, R, L, n, u=(.25, .98), angle=(35, 60), ratio=(.35, .6), rr=.6, k=5, taper=.35, rmin=.003, shape=.6, plane=.75, jitter=.5, keep=1., **w):
    """Side branches of strands P. Alternate, turning round the stem, shorter towards the tip. Returns P, R, L and the parent index."""
    m = len(P); uu = (np.arange(n)[None] + rng.uniform(-jitter, jitter, (m, n)) * .9 + .5) / n; uu = np.clip(lerp(u[0], u[1], uu), u[0] * .8, .995); p, t = at(P, uu); r = at1(R, uu)
    roll = np.arange(n)[None] * 2.4 + rng.uniform(0, 6.28, (m, 1)) + rng.normal(0, .5, (m, n)); s1 = unit(np.cross(t, np.array([.01, .02, 1.]))); s2 = np.cross(s1, t); side = s1 * np.cos(roll)[..., None] + s2 * (np.sin(roll) * plane)[..., None]; side = unit(side)
    a = np.radians(rng.uniform(*angle, (m, n)))[..., None]; d = t * np.cos(a) + side * np.sin(a); ln = L[:, None] * rng.uniform(*ratio, (m, n)) * (1 - shape * uu ** 1.5); r0 = np.maximum(np.minimum(r * rr, r * .92), rmin)
    par = np.repeat(np.arange(m), n); q = rng.uniform(0, 1, m * n) < keep; p, d, ln, r0, par = p.reshape(-1, 3)[q], d.reshape(-1, 3)[q], ln.ravel()[q], r0.ravel()[q], par[q]
    Q = march(rng, p, d, ln, k, **w); return Q, np.maximum(r0[:, None] * np.linspace(1, taper, k)[None], rmin * .7), ln, par

def bole(S, slot, P, R, C, sides=40, k=60, seed=3, ridge=.10, lump=.18, colour=None, freq=9., trans=0.):
    """A thick stem with ridged bark. P (k0,3), R (k0,) are drawn through a smooth curve."""
    from scipy.interpolate import PchipInterpolator
    t0 = np.linspace(0, 1, len(P)); t = np.linspace(0, 1, k); P = PchipInterpolator(t0, P)(t); R = PchipInterpolator(t0, R)(t); T = unit(np.gradient(P, axis=0)); sx = unit(np.cross(T, np.array([0., .05, 1.]))); b = np.cross(sx, T)
    a = np.linspace(0, math.tau, sides + 1); y = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ca, sa = np.cos(a)[None], np.sin(a)[None]; Y = y[:, None]
    l = fbm(ca * 1.2 + 5, Y * 1.1, sa * 1.2, 3, seed); rd = 1 - np.abs(fbm(ca * freq * .35 + 3, Y * freq * .22, sa * freq * .35, 3, seed + 9)) * 1.7; rr = R[:, None] * (1 + lump * l) + np.minimum(R[:, None], .5) * ridge * (rd - .6)
    V = P[:, None] + (sx[:, None] * ca[..., None] + b[:, None] * sa[..., None]) * rr[..., None]; c = np.asarray(C)[None, None] * (.42 + .85 * np.clip(rd, 0, 1))[..., None] * (1 + .35 * l)[..., None]
    if colour: c = colour(c, V, a, Y, l, rd)
    surface(S, slot, V, c, trans, wrap=True)

def _ico():
    g = (1 + 5 ** .5) / 2; V = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]; F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v) / math.hypot(1, g) for v in V]; m = {}; out = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in m: p = V[a] + V[b]; V.append(p / np.linalg.norm(p)); m[k] = len(V) - 1
        return m[k]
    for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); out += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
    return np.array(V), np.array(out)
_IV, _II = _ico()
def balls(S, slot, P, r, C, trans=0.):
    """Beads that are round enough to be looked at."""
    P = np.asarray(P, float); m = len(P); r = np.asarray(r, float); r = r[:, None].repeat(3, 1) if r.ndim == 1 else r; n = len(_IV); I = (np.arange(m)[:, None, None] * n + _II[None]).reshape(-1, 3); M = np.zeros((m * n, 2)); M[:, 1] = trans; C = np.broadcast_to(C, (m, 3)); d = C[:, None] * (1.12 + .25 * _IV[None, :, 1:2]) if True else C
    S.add(slot, (P[:, None] + _IV[None] * r[:, None]).reshape(-1, 3), np.broadcast_to(_IV[None], (m, n, 3)).reshape(-1, 3), d.reshape(-1, 3), M, I)
