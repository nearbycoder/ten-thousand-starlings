"""The marsh joiner's shop. The models are written once, in the .inc files, and run here in Python: every board, pile, rope and reed
becomes a smooth mesh with a colour on each vertex. save() writes the sheet that the bloodshot film cardsheet.blood draws; look.py draws the
same mesh roughly in a second. One unit is a metre, y = 0 is the water, the viewer is at +z."""
import math, os, re, struct, random
import numpy as np
from blood2py import convert
HERE = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
class V:
    __slots__ = ('x', 'y', 'z')
    def __init__(s, x, y, z): s.x = x; s.y = y; s.z = z
    def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)
    def sub(a, b): return V(a.x - b.x, a.y - b.y, a.z - b.z)
    def mul(a, k): return V(a.x * k, a.y * k, a.z * k)
    def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
    def cross(a, b): return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
    def length(a): return math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z)
    def unit(a): d = a.length(); return a.mul(1 / d) if d > 1e-9 else a
    def lerp(a, b, t): return V(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t)
    def np(a): return np.array((a.x, a.y, a.z), float)
v = V
def c01(x): return 0. if x < 0 else 1. if x > 1 else x
def mixf(a, b, t): return a + (b - a) * t
minf, maxf, absf, sinf, cosf, nlen = min, max, abs, math.sin, math.cos, len
def sst(a, b, x): t = c01((x - a) / (b - a)); return t * t * (3 - 2 * t)
def nst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def idiv(a, b): return float(int(a) // b)
_R = random.Random(1971); _T = [_R.uniform(-1, 1) for _ in range(4096)]; _TN = np.array(_T)
def _h(x, y, z): return _T[(x * 73856093 ^ y * 19349663 ^ z * 83492791) & 4095]
def _vn(x, y, z):
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z); a, b, c = x - xi, y - yi, z - zi
    a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); q = 0.
    for k, wk in ((zi, 1 - c), (zi + 1, c)):
        if wk: q += wk * ((_h(xi, yi, k) * (1 - a) + _h(xi + 1, yi, k) * a) * (1 - b) + (_h(xi, yi + 1, k) * (1 - a) + _h(xi + 1, yi + 1, k) * a) * b)
    return q
def nfbm(x, y, z, o=3):
    """The same noise for whole arrays."""
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)); s = 0.; w = .62
    for _ in range(min(int(o), 5)):
        xi, yi, zi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64); a, b, c = x - xi, y - yi, z - zi
        a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); X = (xi * 73856093, (xi + 1) * 73856093); Y = (yi * 19349663, (yi + 1) * 19349663); Z = (zi * 83492791, (zi + 1) * 83492791)
        h = lambda i, j, k: _TN[(X[i] ^ Y[j] ^ Z[k]) & 4095]
        q = ((h(0, 0, 0) * (1 - a) + h(1, 0, 0) * a) * (1 - b) + (h(0, 1, 0) * (1 - a) + h(1, 1, 0) * a) * b) * (1 - c) + ((h(0, 0, 1) * (1 - a) + h(1, 0, 1) * a) * (1 - b) + (h(0, 1, 1) * (1 - a) + h(1, 1, 1) * a) * b) * c
        s = s + w * q; x, y, z, w = x * 2.03 + 5.1, y * 2.03 + 1.7, z * 2.03 + 9.2, w * .5
    return s
class NZ:
    @staticmethod
    def fbm3(x, y, z, o):
        s, w = 0., .62
        for i in range(min(int(o), 4)): s += w * _vn(x, y, z); x, y, z, w = x * 2.03 + 5.1, y * 2.03 + 1.7, z * 2.03 + 9.2, w * .5
        return s
    @staticmethod
    def hash1(i): return _h(int(i), 7, 3) * .5 + .5
    @staticmethod
    def hash2(a, b): return _h(int(a), int(b), 11) * .5 + .5
class BS:
    TAU = math.tau; pow = staticmethod(lambda a, b: math.pow(max(a, 0), b)); floor = staticmethod(math.floor); round = staticmethod(round); atan2 = staticmethod(math.atan2); hypot = staticmethod(math.hypot); exp = staticmethod(math.exp)
    @staticmethod
    def UV3D(u, v): return (u, v)
class S:
    def __init__(s, **k): s.__dict__.update(k)
def pf(r, h): return (r, h)
def px(x, y): return (x, y)
WOOD, PAINT, BRICK, STONE, SLATE, THATCH, MUD, METAL, PLAIN, GLOW, LEAF, REED, CLOTH, GLASS, BARK, EARTH = range(16)
#        rough emit trans tile bump   (tile 0: no surface picture)
LOOK = [(.82, 0, 0, .8, 1.), (.55, 0, 0, 1.2, .8), (.88, 0, 0, 1.8, 1.), (.90, 0, 0, 2.4, 1.), (.72, 0, 0, 2.0, .9), (.95, 0, .05, 1.6, 1.), (.45, 0, 0, 3.0, 1.), (.50, 0, 0, 1.0, .6),
        (.75, 0, 0, 0, 0), (.40, 1, 0, 0, 0), (.60, 0, .62, 0, 0), (.78, 0, .60, 0, 0), (.92, 0, .45, 0, 0), (.12, 0, .10, 0, 0), (.92, 0, 0, .9, 1.), (.95, 0, 0, 9., .6)]
def uvs(i): t = LOOK[int(i)][3]; return 1. / t if t > 0 else 1.

# ---------------------------------------------------------------- surfaces: tiling pictures (r g b height) made once
TX = 512; GAIN = 1.9
def _tile(px_, py_, o, seed, warp=None):
    """Tiling value noise, 0..1, with px_ by py_ cells per tile (v along the grain)."""
    g = (np.arange(TX) + .5) / TX; U, W = np.meshgrid(g, 1 - g)
    if warp is not None: U = U + warp
    s = 0.; w = .55; tot = 0.
    for q in range(o):
        r = np.random.default_rng(seed * 31 + q); T = r.uniform(0, 1, (py_, px_)); x, y = U % 1 * px_, W % 1 * py_; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - xi, y - yi; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b)
        s = s + w * ((T[yi % py_, xi % px_] * (1 - a) + T[yi % py_, (xi + 1) % px_] * a) * (1 - b) + (T[(yi + 1) % py_, xi % px_] * (1 - a) + T[(yi + 1) % py_, (xi + 1) % px_] * a) * b); tot += w; w *= .55; px_ *= 2; py_ *= 2
    return s / tot
def _course(cols, rows, joint, overlap, k):
    g = (np.arange(TX) + .5) / TX; U, W = np.meshgrid(g, 1 - g); fy = W * rows; row = np.floor(fy); r = np.random.default_rng(k); jx = r.uniform(-.06, .06, rows); fx = U * cols + (row % 2) * .5 + jx[row.astype(int) % rows]; c0 = np.floor(fx)
    ci, ri = c0.astype(int) % cols, row.astype(int) % rows; ex = np.minimum(fx - c0, 1 - fx + c0) * rows / cols; fyy = fy - row; ey = fyy if overlap else np.minimum(fyy, 1 - fyy)
    e = np.minimum(ex, ey) + (_tile(26, 26, 3, k) - .5) * joint * 1.2; face = nst(joint * .35, joint * 1.1, e); A, B = r.uniform(0, 1, (rows, cols)), r.uniform(0, 1, (rows, cols)); a, b = A[ri, ci], B[ri, ci]
    return mixf(.62, .72 + .62 * a, face), (b - .5) * face, face * (.7 + .3 * a) + ((1 - fyy) * .8 if overlap else 0)
_tex = {}
def texture(i):
    if i in _tex: return _tex[i]
    g = _tile(34, 34, 4, 3); big = _tile(3, 3, 4, 5); hue = .25 * (big - .5)
    if i == WOOD:      # open grain, checks along the length, a few knots
        w = .05 * (_tile(3, 2, 3, 9) - .5); r = np.random.default_rng(8); y, x = np.mgrid[0:TX, 0:TX] / TX; kn = 0.
        for _ in range(5):
            cx, cy = r.uniform(0, 1, 2); dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5; d = np.hypot(dx * 9, dy * 3.2); w = w + .018 * np.sign(dx) * np.exp(-d * d * 1.2); kn = np.maximum(kn, nst(.34, .16, d))
        a = _tile(26, 2, 4, 11, w); f = _tile(90, 5, 3, 12, w * .5); c = nst(.64, .74, _tile(18, 1, 3, 13, w)); t = .55 + .75 * a + .45 * (f - .5) + .5 * (big - .5) - .55 * c - .45 * kn; h = .7 * a + .5 * f - 1.1 * c + .3 * kn
    elif i == PAINT: a = _tile(30, 3, 4, 21); fl = nst(.60, .66, _tile(9, 5, 5, 22)); run = _tile(22, 1, 3, 24); t = mixf(.92 + .35 * (big - .5) + .22 * (g - .5) + .30 * (run - .5), .42 + .3 * a, fl); hue = .35 * fl; h = (1 - fl) * .9 + .25 * a
    elif i == BRICK: t, hu, z = _course(8, 24, .16, False, 1); t = t * (.72 + .55 * big) + .35 * (g - .5); hue = hu * .45; h = z + .3 * g
    elif i == STONE: t, hu, z = _course(5, 8, .09, False, 2); t = t * (.70 + .6 * big) + .4 * (g - .5); hue = hu * .25; h = z + .5 * g
    elif i == SLATE: a = _tile(40, 3, 4, 71); t = .62 + .55 * a + .4 * (big - .5) + .3 * (g - .5); h = .8 * a + .3 * g
    elif i == THATCH: a = _tile(80, 6, 3, 41); b = _tile(24, 5, 3, 42); t = .45 + .8 * a + .4 * (b - .5) + .5 * (big - .5); hue = .3 * (b - .5); h = a + .6 * b
    elif i == MUD: p = nst(.35, .75, _tile(7, 7, 5, 51)); t = .62 + .7 * p + .35 * (g - .5); hue = .3 * (big - .5); h = p + .35 * g
    elif i == METAL: ru = nst(.52, .66, _tile(6, 4, 5, 61)); t = 1.05 - .35 * ru + .3 * (g - .5); hue = .9 * ru; h = .4 * ru * g
    elif i == BARK: a = _tile(12, 3, 5, 71); r = 1 - np.abs(a - .5) * 2; q = 1 - r * r; t = .45 + .8 * q + .4 * (g - .5) + .4 * (big - .5); hue = .2 * (big - .5); h = 1.4 * q + .3 * g
    else: a = _tile(9, 14, 5, 81); t = .60 + .8 * a + .4 * (big - .5); hue = .5 * (big - .5); h = a
    t = np.maximum(t, .05); t = t / t.mean() / GAIN; _tex[i] = np.dstack([np.clip(t * (1 + hue), 0, 1), np.clip(t, 0, 1), np.clip(t * (1 - hue), 0, 1), h]).astype(np.float32); return _tex[i]

class Pose:
    def __init__(s, m=None, o=(0, 0, 0)): s.id = m is None and not any(o); s.m = np.eye(3) if m is None else m; s.o = np.array(o, float)
    @staticmethod
    def at(p): return Pose(o=(p.x, p.y, p.z))
    def rotated_about(s, ax, a):   # post-multiply: turn the piece about its own origin
        x, y, z = ax.x, ax.y, ax.z; c, q = math.cos(a), math.sin(a); t = 1 - c
        return Pose(s.m @ np.array(((t * x * x + c, t * x * y - q * z, t * x * z + q * y), (t * x * y + q * z, t * y * y + c, t * y * z - q * x), (t * x * z - q * y, t * y * z + q * x, t * z * z + c))), s.o)
    def pt(s, p): return tuple(s.m @ p.np() + s.o)
BS.at = staticmethod(Pose.at)
class Slot:
    def __init__(s, k, i): s.k, s.i, s.positions, s.normals, s.uv, s.tri = k, i, [], [], [], []; s.B = []
    def vertex(s, p, n, u, w): s.positions.append(p); s.normals.append(n); s.uv.append((u, w))
    def triangle(s, a, b, c): s.tri.append((a, b, c))
    def push_tube(s, a, b, o): s.k._tube(s.i, a, b, o.r0, o.r1, o.segments); s.vertex(a, a, 0, 0); s.vertex(b, b, 0, 0)
    def push_quad(s, p, a, b): s.k._quad(s.i, p, (*a, *b))
def _unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def _mesh(nu, nw, closed=False):
    """Triangles of a lattice with nu by nw cells, vertices row by row (nu + 1 to a row)."""
    j, q = np.mgrid[0:nw, 0:nu]; o = (j * (nu + 1) + q).ravel(); return np.concatenate([np.stack([o, o + 1, o + nu + 2], 1), np.stack([o, o + nu + 2, o + nu + 1], 1)])
_sph = {}
def _ball(nu, nw):
    if (nu, nw) not in _sph:
        w, u = np.meshgrid((np.linspace(0, 1, nw + 1) - .5) * PI, np.linspace(0, math.tau, nu + 1), indexing='ij'); _sph[nu, nw] = (np.stack([np.cos(w) * np.sin(u), np.sin(w), np.cos(w) * np.cos(u)], -1).reshape(-1, 3), _mesh(nu, nw))
    return _sph[nu, nw]
class Kit:
    def __init__(k, *b):
        k.m = [Slot(k, i) for i in range(16)]; k.t = [[] for _ in range(16)]; k.c = V(.5, .5, .5); k.vary = .25; k.x = Pose(); k.tide = -99.; k.n = 1; k.b = b; k.rnd = random.Random(1); k.turned = None
    def r(k): k.n += 1; return k.rnd.random()
    def view(k, yaw=0., pitch=0., level=0.):
        """Turns the finished model, tide marks and all, towards the painter. Degrees; yaw > 0 brings its left side to the front, pitch > 0 looks down on it. level = 1 keeps a boat's water line flat in the picture."""
        a, b = math.radians(yaw), math.radians(pitch); c, s, d, e = math.cos(a), math.sin(a), math.cos(b), math.sin(b); k.turned = np.array(((1, 0, 0), (0, d, -e), (0, e, d))) @ np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))); k.turned = np.array(((1, 0, 0), (-level * math.tan(a) * e, 1, 0), (0, 0, 1))) @ k.turned
    def rr(k, a, b): return a + (b - a) * k.r()
    def ink(k, r, g, b): k.c = V(r, g, b)
    def shade(k, c, a): q = 1 + (k.r() - .5) * 2 * a; w = 1 + (k.r() - .5) * .7 * a; k.c = V(c.x * q * w, c.y * q, c.z * q / w)
    def at(k, x, y, z, yaw): k.x = Pose(o=(x, y, z)).rotated_about(V(0, 1, 0), yaw)
    def lean(k, x, y, z, roll): k.x = Pose(o=(x, y, z)).rotated_about(V(0, 0, 1), roll)
    def home(k): k.x = Pose()
    def add(k, i, P, N, U, T, tone=None):
        """Every piece ends here: points, normals, uv, triangles, and an optional shade per point on top of the colour on the brush."""
        P = np.asarray(P, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3)
        if not k.x.id: P = P @ k.x.m.T + k.x.o; N = N @ k.x.m.T
        C = np.tile((k.c.x, k.c.y, k.c.z), (len(P), 1))
        if tone is not None: tone = np.asarray(tone, float); C = C * (tone.reshape(-1, 1) if tone.ndim == 1 else tone)
        k.m[i].B.append((P.astype(np.float32), N.astype(np.float32), np.asarray(U, np.float32).reshape(-1, 2), C.astype(np.float32), np.tile(np.array((k.vary, k.tide), np.float32), (len(P), 1)), np.asarray(T, np.int64).reshape(-1, 3)))
    def done(k, i, s):
        m = k.m[i]
        if m.tri:
            f = lambda q: np.array([(a.x, a.y, a.z) for a in q]); k.add(i, f(m.positions[s:]), f(m.normals[s:]), m.uv[s:], np.array(m.tri) - s); m.tri = []
    def _sweep(k, i, P, R, seg, caps=True, tone=None, uvt=None, wob=None):
        """A round thing along points P with radii R."""
        P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), (len(P),)); D = _unit(np.gradient(P, axis=0)); ref = np.array((0, 0, 1.)) if abs(D[len(D) // 2][2]) < .9 else np.array((0, 1., 0)); X = _unit(np.cross(D, ref)); Y = np.cross(D, X)
        th = np.linspace(0, math.tau, seg + 1); c, s = np.cos(th), np.sin(th); N = X[:, None] * c[None, :, None] + Y[:, None] * s[None, :, None]; rr = R[:, None] if wob is None else R[:, None] * wob[:, np.arange(seg + 1) % seg]
        Q = P[:, None] + N * rr[..., None]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = uvs(i) if uvt is None else uvt; around = max(1., round(math.tau * R.max() * t)); o = k.r() * 3
        U = np.stack(np.broadcast_arrays(np.linspace(0, 1, seg + 1)[None] * around + o, L[:, None] * t), -1); k.add(i, Q, N, U, _mesh(seg, len(P) - 1), None if tone is None else np.repeat(tone, seg + 1))
        if caps:
            for e in (0, -1):
                if R[e] < 1e-4: continue
                n = D[e] * (1 if e else -1); k.add(i, np.vstack([P[e] + n * R[e] * .12, Q[e]]), np.vstack([n, _unit(N[e] * .35 + n)]), np.vstack([[o, 0]] + [[o + .02 * q, .02] for q in range(seg + 1)]), [(0, q + 1, q + 2) for q in range(seg)], None if tone is None else np.full(seg + 2, tone[e]))
    def _tube(k, i, a, b, r0, r1, seg=12): k._sweep(i, [a.np(), b.np()], (r0, r1), int(seg), min(r0, r1) > .012)
    def _quad(k, i, p, uv=(0, 0, 1, 1)):
        P = np.array([(a.x, a.y, a.z) for a in p]); n = _unit(np.cross(P[2] - P[0], P[3] - P[1])); n = -n if n[2] < 0 else n; a, b, c, d = uv; k.add(i, P, np.tile(n, (4, 1)), [(a, b), (c, b), (c, d), (a, d)], [(0, 1, 2), (0, 2, 3)])
    def lattice(k, i, P, U=None, wrap=False, tone=None):
        """A surface from an array of points [w, u, 3]; normals come from the shape itself."""
        P = np.asarray(P, float); nw, nu = P.shape[0] - 1, P.shape[1] - 1
        if wrap: E = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1); du = E[:, 2:] - E[:, :-2]
        else: du = np.gradient(P, axis=1)
        N = _unit(np.cross(du, np.gradient(P, axis=0)))
        if U is None: L = np.cumsum(np.concatenate([[0], np.linalg.norm(np.diff(P[nw // 2], axis=0), axis=1)])); H = np.cumsum(np.concatenate([[0], np.linalg.norm(np.diff(P[:, nu // 2], axis=0), axis=1)])); t = uvs(i); U = np.stack(np.broadcast_arrays(L[None] * t, H[:, None] * t), -1)
        k.add(i, P, N, U, _mesh(nu, nw), None if tone is None else np.asarray(tone).reshape(-1, 3) if np.size(tone) == P.size else np.broadcast_to(tone, P.shape[:2]).ravel())
    def grid(k, i, nu, nw, f, tile=None): k.lattice(i, [[f(a / nu, b / nw).np() for a in range(nu + 1)] for b in range(nw + 1)])
    def bx(k, i, x0, y0, z0, x1, y1, z1): k.bb(i, x0, y0, z0, x1, y1, z1, 0.)
    def bb(k, i, x0, y0, z0, x1, y1, z1, r):
        lo, hi = np.array((x0, y0, z0), float), np.array((x1, y1, z1), float); r = min(r, .45 * float((hi - lo).min())); t = uvs(i); C = {}
        P, N, U, T = [], [], [], []
        def face(q, n, a, b):
            o = len(P); P.extend(q); N.extend([n] * len(q)); U.extend([(p[a] * t, p[b] * t) for p in q]); T.extend([(o, o + j, o + j + 1) for j in range(1, len(q) - 1)])
        cor = lambda s, d: np.array([(hi if s[q] > 0 else lo)[q] - (0 if q == d else s[q] * r) for q in range(3)])
        for d in range(3):
            a, b = [(2, 1), (0, 2), (0, 1)][d]
            for g in (-1, 1):
                n = np.zeros(3); n[d] = g; q = []
                for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)): s = [0, 0, 0]; s[d] = g; s[a] = sa; s[b] = sb; q.append(cor(s, d))
                face(q, n, a, b)
        if r > 0:
            for d in range(3):
                a, b = [q for q in range(3) if q != d]
                for sa in (-1, 1):
                    for sb in (-1, 1):
                        s0, s1 = [0, 0, 0], [0, 0, 0]; s0[a] = s1[a] = sa; s0[b] = s1[b] = sb; s0[d] = -1; s1[d] = 1; n = np.zeros(3); n[a] = sa; n[b] = sb; face([cor(s0, a), cor(s1, a), cor(s1, b), cor(s0, b)], n / math.sqrt(2), d, b)
        k.add(i, P, N, U, T)
    def tb(k, i, a, b, r0, r1): k._sweep(i, [a.np(), b.np()], (r0, r1), 18)
    def ln(k, i, a, b, r): k._sweep(i, [a.np(), b.np()], r, 6, r > .012)
    def cb(k, i, a, b, sag, r):
        u = np.linspace(0, 1, 19)[:, None]; P = a.np() * (1 - u) + b.np() * u; P[:, 1] -= sag * 4 * (u * (1 - u))[:, 0]; k._sweep(i, P, r, 8)
    def path(k, i, pts, rad, seg=12, sub=6, wob=0., caps=True):
        """A soft tube through given points (Catmull and Rom's curve)."""
        p = np.array([a.np() for a in pts]); m = len(p) - 1; q = np.minimum(np.linspace(0, m, m * sub + 1), m - 1e-6); a = q.astype(int); u = (q - a)[:, None]; p0, p1, p2, p3 = p[np.maximum(a - 1, 0)], p[a], p[a + 1], p[np.minimum(a + 2, m)]
        Q = .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3); rad = np.asarray(rad, float); w = u[:, 0]; w = w * w * (3 - 2 * w); R = rad[a] * (1 - w) + rad[a + 1] * w; s = k.r() * 50
        th = np.linspace(0, math.tau, seg, endpoint=False); W = 1 + wob * nfbm(s + np.cos(th)[None] * 1.2, q[:, None] * 1.6, np.sin(th)[None] * 1.2, 3) if wob else None; k._sweep(i, Q, R, seg, caps, wob=W)
    def limb(k, i, pts, rad):
        k.path(i, pts, rad, 20, 8, .16, False)
        for p, r in ((pts[0], rad[0]), (pts[-1], rad[-1])): k.el(i, p.x, p.y, p.z, r, r, r)
    def el(k, i, x, y, z, rx, ry, rz):
        b = max(rx, ry, rz); D, T = _ball(*((10, 6) if b < .05 else (18, 11) if b < .3 else (28, 16))); s = np.array((rx, ry, rz), float); k.add(i, D * s + (x, y, z), _unit(D / s), np.zeros((len(D), 2)), T)
    def sp(k, i, x, y, z, r): k.el(i, x, y, z, r, r, r)
    def lump(k, i, c, rx, ry, rz, rough):
        big = max(rx, ry); n, h = (16, 10) if big < .4 else (30, 18) if big < 2 else (90, 40); D, _ = _ball(n, h); s = k.r() * 40; f = 1.7 if big < 2 else 2.6; q = nfbm(D[:, 0] * f + s, D[:, 1] * f + c.x, D[:, 2] * f + c.y, 4); P = c.np() + D * (rx, ry, rz) * (1 + rough * q)[:, None]
        t = uvs(i); k.lattice(i, P.reshape(h + 1, n + 1, 3), np.stack([P[:, 0] * t + P[:, 2] * t, P[:, 1] * t], -1), True)
    def ring(k, i, x, y, z, R, r): th = np.linspace(0, math.tau, 33); k._sweep(i, np.stack([x + R * np.cos(th), y + R * np.sin(th), np.full(33, z)], 1), r, 8, False)
    def turn(k, i, prof, x, y, z, seg):
        p = np.array(prof, float); seg = int(max(seg, 24)); d = np.diff(p, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        if (n[:, 0] * np.linalg.norm(d, axis=1)).sum() < 0: n = -n
        th = np.linspace(0, math.tau, seg + 1); c, s = np.sin(th), np.cos(th); t = uvs(i)
        for j in range(len(d)):
            if np.abs(d[j]).sum() < 1e-7: continue
            na = n[j] + (n[j - 1] if j > 0 and n[j] @ n[j - 1] > .8 else 0); nb = n[j] + (n[j + 1] if j + 1 < len(n) and n[j] @ n[j + 1] > .8 else 0); P, N, U = [], [], []
            for (r, h), q in ((p[j], na / np.linalg.norm(na)), (p[j + 1], nb / np.linalg.norm(nb))): P.append(np.stack([x + r * c, np.full(seg + 1, y + h), z + r * s], 1)); N.append(np.stack([q[0] * c, np.full(seg + 1, q[1]), q[0] * s], 1)); U.append(np.stack([th * 2.4 * t * .4, np.full(seg + 1, (y + h) * t)], 1))
            k.add(i, np.concatenate(P), np.concatenate(N), np.concatenate(U), _mesh(seg, 1))
    def bar(k, i, a, b, side, hw, hh, warp):
        """A sawn timber from a to b: it bows, its edges are worn pale, its ends are ragged, it has its own piece of grain."""
        A, B = a.np(), b.np(); d = B - A; L = float(np.linalg.norm(d))
        if L < .001: return
        z = d / L; y = _unit(np.cross(z, side.np())); x = np.cross(y, z); n = int(max(2, min(40, L / .16))); sd = k.r() * 97; tu, tv = k.r() * 5, k.r() * 5; t = uvs(i); bow, bo2 = (k.r() - .5) * warp, (k.r() - .5) * warp; e = min(hw, hh) * .30
        sx = np.array([hw, hw, hw - e, e - hw, -hw, -hw, e - hw, hw - e]); sy = np.array([e - hh, hh - e, hh, hh, hh - e, e - hh, -hh, -hh]); per = np.array([0, 2 * hh, 2 * hh, 2 * hh + 2 * hw, 2 * hh + 2 * hw, 4 * hh + 2 * hw, 4 * hh + 2 * hw, 4 * hh + 4 * hw, 4 * hh + 4 * hw])
        u = np.linspace(0, 1, n + 1); w = nfbm(sd + u[:, None] * L * 1.4, np.arange(8)[None] * 1.7, sd, 3); end = 1 + .13 * w; end[[0, -1]] = .95 + .05 * w[[0, -1]]; al = np.repeat((u * L)[:, None], 8, 1); al[0] -= .06 * w[0] * min(1, hw * 6); al[-1] += .06 * w[-1] * min(1, hw * 6); ar = (4 * u * (1 - u))[:, None]
        Q = A + z * al[..., None] + x * (sx * end + bow * ar)[..., None] + y * (sy * end + bo2 * ar)[..., None]; T = _mesh(1, n)
        for q in range(8):
            g = (q + 1) % 8; nn = _unit(x * (sy[g] - sy[q]) - y * (sx[g] - sx[q])); U = np.stack(np.broadcast_arrays((np.array((per[q], per[q + 1])) + tu)[None] * t, (al[:, [q, g]] + tv) * t), -1)
            wear = (1.32 + .5 * w[:, [q, g]]) if q % 2 else np.ones((n + 1, 2)); wear = wear * np.where((u < .001) | (u > .999), .82, 1.)[:, None]; k.add(i, Q[:, [q, g]], np.tile(nn, (2 * n + 2, 1)), U, T, wear.ravel())
        for j, s in ((0, -1), (n, 1)): k.add(i, np.vstack([Q[j].mean(0) + z * s * .004, Q[j]]), np.tile(z * s, (9, 1)), np.vstack([[tu * t, tv * t], np.stack([(tu + sx) * t, (tv + sy * .3) * t], 1)]), [(0, q + 1, (q + 1) % 8 + 1) for q in range(8)], np.full(9, 1.12))
    def pole(k, i, a, b, r0, r1, wander):
        """A round pole: driven pile, trunk, spar. It wanders, it has knots, its top is pale and split."""
        A, B = a.np(), b.np(); d = B - A; L = float(np.linalg.norm(d))
        if L < .001: return
        z = d / L; h = np.array((1., 0, 0)) if abs(z[1]) > .9 else np.array((0, 1., 0)); x = _unit(np.cross(z, h)); y = np.cross(z, x); n = int(max(3, min(60, L / max(.10, r0 * .8)))); seg = 20; s = k.r() * 91; u = np.linspace(0, 1, n + 1)
        P = A + z * (u * L)[:, None] + x * (wander * nfbm(s, u * L * .5, 3, 2) * u)[:, None] + y * (wander * nfbm(s + 9, u * L * .5, 7, 2) * u)[:, None]; th = np.linspace(0, math.tau, seg, endpoint=False); W = 1 + .16 * nfbm(s + np.cos(th)[None] * 1.6, u[:, None] * L * 1.1, np.sin(th)[None] * 1.6, 3)
        k._sweep(i, P, mixf(r0, r1, u), seg, False, wob=W)
        for e in ((-1,) if r0 < .3 else ()):
            c = P[e]; r = r1; q = 5; R = np.linspace(0, 1, q + 1)[:, None]; F = np.append(th, math.tau); D = x[None] * np.cos(F)[:, None] + y[None] * np.sin(F)[:, None]; w = W[e][np.arange(seg + 1) % seg]
            T = c + D[None] * (R * r * w)[..., None] + z * (r * .16 * (1 - R ** 3) + .02 * r)[..., None]; k.add(i, T, np.tile(z, ((q + 1) * (seg + 1), 1)) + (D[None] * (R ** 4 * .9)[..., None]).reshape(-1, 3), np.stack(np.broadcast_arrays(F[None] * .1, R * .1), -1), _mesh(seg, q), np.repeat(1.45 - .35 * R[:, 0] ** 2 + .18 * np.cos(R[:, 0] * 17), seg + 1)); k.m[i].vertex(V(*c), b, 0, 0)
        for q in P[::2]: k.m[i].vertex(V(*q), b, 0, 0)
    def blade(k, i, p, dr, L, wid, bend, face):
        side = np.array((cosf(face), 0, sinf(face))); d = dr.unit().np(); fall = _unit(np.array((d[0] * 2 + .001, 0, d[2]))); n = 6 if L > .25 else 3; u = np.linspace(0, 1, n + 1); w = wid * np.where(u < .25, .55 + 1.8 * u, 1 - nst(.25, 1, u) * .94)
        D = _unit(d + fall * (bend * u * u * 1.6)[:, None] - np.array((0, 1, 0)) * (bend * u * u * .9)[:, None]) * (L / n); Q = p.np() + np.vstack([[0, 0, 0], np.cumsum(D[:-1], 0)]); nn = _unit(np.array((-sinf(face) * .7, .15, cosf(face)))); nn = -nn if nn[2] < 0 else nn
        k.add(i, np.stack([Q - side * w[:, None], Q + side * w[:, None]], 1), np.tile(np.stack([_unit(nn - side * .35), _unit(nn + side * .35)]), (n + 1, 1)), np.stack([np.tile((0, 1), n + 1), np.repeat(u, 2)], 1), _mesh(1, n), np.repeat(.82 + .36 * u, 2))
    def leaf(k, p, d, L):
        d = d.unit(); s = d.cross(V(.3, .2, 1)).unit().mul(L * k.rr(.30, .46)); m = p.add(d.mul(L * .45)); t = p.add(d.mul(L)); z = V(0, 0, L * .12); k._quad(LEAF, (p, m.sub(s).add(z), t, m.add(s).add(z)))
    def cut(k, i, pts, holes, z, depth, bev):
        P = np.array([(a[0], a[1], z) for a in pts], float); c = P.mean(0); n = len(P); t = uvs(i); k.add(i, np.vstack([c, P]), np.tile((0, 0, 1.), (n + 1, 1)), np.vstack([c, P])[:, :2] * t, [(0, q + 1, (q + 1) % n + 1) for q in range(n)])
        for q in range(n): a, b = P[q], P[(q + 1) % n]; o = np.array((0, 0, -depth)); m = _unit(np.cross(b - a, o)); k.add(i, [a, b, b + o, a + o], np.tile(m, (4, 1)), np.array([a, b, b + o, a + o])[:, :2] * t, [(0, 1, 2), (0, 2, 3)])
    def roof(k, i, x0, x1, ye, yr, zc, half, th):
        """Gable roof seen from its front slope: shingles laid one by one, or combed thatch."""
        base = k.c; nn = _unit(np.array((0, half, yr - ye))); sl = math.hypot(half, yr - ye); L = x1 - x0; sag = lambda x, w: .05 * np.sin((x - x0) / L * PI) * min(1, L * .2) * w
        def at(x, w, o=0.): x, w = np.broadcast_arrays(np.asarray(x, float), np.asarray(w, float)); return np.stack([x, mixf(ye, yr, w) - sag(x, w), zc + half * (1 - w)], -1) + nn * (th + o + .02 * nfbm(x * .7, w * 2, 5, 2))[..., None]
        if i == THATCH:
            x, w = np.meshgrid(np.linspace(x0, x1, 70), np.linspace(0, 1, 26)); s = k.r() * 9; P = at(x, w, th * .5 * nfbm(x * 1.1 + s, w * 2.2, 3, 3) + .03 * nfbm(x * 9, w * 3, s, 3)); P[0, :, 1] += .06 * nfbm(x[0] * 5, 2, 1, 2); t = uvs(i); k.lattice(i, P, np.stack([x * t, w * sl * t], -1), tone=1 + .5 * nfbm(x * 2.2, w * 5, 7, 3)); k.c = base.mul(.6); q = np.stack([P[0] - (0, th * .9, .12), P[0]]); k.lattice(i, q)
            k.c = base; return
        k.c = base.mul(.45); x, w = np.meshgrid(np.linspace(x0, x1, 14), np.linspace(0, 1, 5)); k.lattice(i, at(x, w, -.03)); rows = 15; sw = sl / rows * .95; t = uvs(i)
        for r in range(rows):
            w0, w1 = r / rows, min(1.02, (r + 1.35) / rows); x = x0 - sw * .5 * (r % 2)
            while x < x1:
                e = x + sw * k.rr(.80, 1.12); a, b = max(x, x0), min(e - .010, x1); dr = k.rr(-.006, .012) * sl / 2.7; dl = k.rr(-.004, .004)
                if b - a > .02 and k.r() > .012:
                    k.c = base.mul(k.rr(.62, 1.42)); lo = .034 * sl / 2.7 + k.rr(0, .012); P = at([[a, b], [a, b]], [[w0 - dr, w0 + dr], [w1, w1]], np.array([[lo, lo + dl], [0, 0]])); u = k.r() * 4; k.lattice(i, P, np.array([[(u, 0), (u + (b - a) * t, 0)], [(u, sl / rows * t), (u + (b - a) * t, sl / rows * t)]])); k.c = k.c.mul(.40)
                    q = P[0]; k.lattice(i, np.stack([q - nn * (lo + .02), q]))
                x = e
        k.c = base
    def arrays(k):
        """Everything joined: {slot: (points, normals, uv, colour, triangles)} with weather on it."""
        o = {}
        for i, m in enumerate(k.m):
            if not m.B: continue
            n = np.cumsum([0] + [len(b[0]) for b in m.B]); P, N, U, C, K = [np.concatenate([b[j] for b in m.B]) for j in range(5)]; T = np.concatenate([b[5] + a for b, a in zip(m.B, n)]); x, y, z = P.T.astype(float); vy, td = K[:, 0], K[:, 1]
            a, b = nfbm(x * 1.3, y * 1.3, z * 1.3, 3), nfbm(x * .35 + 31, y * .35, z * .35, 2); q = 1 + vy * (.9 * a + .8 * b); w = 1 + vy * .35 * b; C = C * np.stack([q * w, q, q / w], 1); h = td > -90
            if h.any():
                X, Y, Z = x[h], y[h], z[h]; e = td[h] + .20 * nfbm(X * 5, Y * 2, Z * 5, 3); wet = 1 - nst(e - .10, e + .16, Y); weed = wet * nst(-.25, .35, nfbm(X * 7, Y * 3, Z * 7 + 9, 2) + .3 * (e - Y)) * .85; c = C[h] * (1 - .66 * wet)[:, None]; c = c + (np.array((.042, .066, .020)) - c) * weed[:, None]
                ln = (1 - np.clip(np.abs(Y - e - .10) / .10, 0, 1)) * .40 * nst(-.1, .3, nfbm(X * 14, Y * 14, Z * 14, 2)); C[h] = c + (np.array((.40, .38, .31)) - c) * ln[:, None]
            if k.turned is not None: P = (P @ k.turned.T).astype(np.float32); N = N @ k.turned.T
            o[i] = (P, _unit(N), U, np.clip(C, .003, .95).astype(np.float32), T)
        return o
    def save(k, path, spp):
        x0, y0, x1, y1 = k.b; A = k.arrays(); n = 0
        with open(path, 'wb') as f:
            f.write(struct.pack('<5f', (x0 + x1) / 2, (y0 + y1) / 2, y1 - y0, spp, len(A)))
            for i, (P, N, U, C, T) in A.items():
                rough, emit, trans, tile, bump = LOOK[i]; f.write(struct.pack('<7f', rough, emit, trans, bump, TX if tile else 0, len(P), T.size)); n += len(T)
                if tile: f.write(texture(i).tobytes()); C = np.clip(C * GAIN, 0, 1)
                f.write(np.hstack([P, N, U, C]).astype('<f4').tobytes()); f.write(T.astype('<f4').tobytes())
        return n
def new(card, bounds):
    g = globals()
    if 'staging' not in g:
        src = open(os.path.join(HERE, '../lib/kit.inc')).read(); own = {n: getattr(Kit, n) for n in dir(Kit) if not n.startswith('__')}; take = ('reed', 'bed', 'branch', 'win', 'lantern')
        for n in take: a = src.index(f'priv fn Kit.{n}('); b = src.index('\n}\n', a) + 3; exec(convert(src[a:b]), g)
        for f in ('a_pier.inc', 'b_land.inc', 'c_wild.inc'): exec(compile(convert(open(os.path.join(HERE, f)).read().replace('bloodshot.Transform3D.at', 'bloodshot.at')), f, 'exec'), g)
        for n, m in own.items():
            if n not in take: setattr(Kit, n, m)
    k = Kit(*bounds); k.n = card * 1000 + 1; k.rnd = random.Random(card * 77 + 5)
    if os.path.exists(os.path.join(HERE, 'made.py')):
        import made
        if card in made.CARDS: made.CARDS[card](k); return k
    src = open(os.path.join(HERE, 'z_index.inc')).read(); e = re.search(rf'^\s*{card} => (.*)$', src, re.M).group(1); exec(convert('priv fn go(mut k: Kit) { ' + e + '\n}') + '\ngo(k)', g, {'k': k} | g); return k
