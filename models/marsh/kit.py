"""The marsh joiner's shop: the same verbs as models/lib/kit.inc, written out as a sheet for the bloodshot sheet film.
Boards, piles, ropes, reeds and leaves each get their own shade; two finishes per piece, one for paint and one for the mask."""
import math, os, re, struct, random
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
v = V
def c01(x): return 0. if x < 0 else 1. if x > 1 else x
def mixf(a, b, t): return a + (b - a) * t
minf, maxf, absf, sinf, cosf = min, max, abs, math.sin, math.cos
def sst(a, b, x): t = c01((x - a) / (b - a)); return t * t * (3 - 2 * t)
def idiv(a, b): return float(int(a) // b)
_R = random.Random(1971); _T = [_R.uniform(-1, 1) for _ in range(4096)]
def _h(x, y, z): return _T[(x * 73856093 ^ y * 19349663 ^ z * 83492791) & 4095]
def _vn(x, y, z):
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z); a, b, c = x - xi, y - yi, z - zi
    a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); q = 0.
    for k, wk in ((zi, 1 - c), (zi + 1, c)):
        if wk: q += wk * ((_h(xi, yi, k) * (1 - a) + _h(xi + 1, yi, k) * a) * (1 - b) + (_h(xi, yi + 1, k) * (1 - a) + _h(xi + 1, yi + 1, k) * a) * b)
    return q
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
#        rough  emit trans tile  tex bump gain
LOOK = [(.82, 0, 0, 1.0, 7, 1.6, 1.25), (.55, 0, 0, 1.3, 4, .9, 1.2), (.88, 0, 0, 1.8, 2, 1.1, 1.25), (.90, 0, 0, 2.6, 3, 1.2, 1.2), (.66, 0, 0, 1.0, 5, .8, 1.2), (.95, 0, .05, 1.2, 7, 1.4, 1.2),
        (.45, 0, 0, 2.6, 5, 1.2, 1.2), (.50, 0, 0, .9, 7, .6, 1.15), (.75, 0, 0, 1, 0, 0, 1), (.40, 1, 0, 1, 0, 0, 1), (.60, 0, .62, 1, 0, 0, 1), (.78, 0, .60, 1, 0, 0, 1), (.92, 0, .45, 1, 0, 0, 1),
        (.12, 0, .10, 1, 0, 0, 1), (.92, 0, 0, .7, 7, 1.8, 1.25), (.95, 0, 0, 6.0, 5, .5, 1.2)]
class Pose:
    def __init__(s, m=((1, 0, 0), (0, 1, 0), (0, 0, 1)), o=(0, 0, 0)): s.m, s.o = m, o
    @staticmethod
    def at(p): return Pose(o=(p.x, p.y, p.z))
    def rotated_about(s, ax, a):   # post-multiply: turn the piece about its own origin
        x, y, z = ax.x, ax.y, ax.z; c, q = math.cos(a), math.sin(a); t = 1 - c
        r = ((t * x * x + c, t * x * y - q * z, t * x * z + q * y), (t * x * y + q * z, t * y * y + c, t * y * z - q * x), (t * x * z - q * y, t * y * z + q * x, t * z * z + c))
        return Pose(tuple(tuple(sum(s.m[i][k] * r[k][j] for k in range(3)) for j in range(3)) for i in range(3)), s.o)
    def pt(s, p): m, o = s.m, s.o; return (m[0][0] * p.x + m[0][1] * p.y + m[0][2] * p.z + o[0], m[1][0] * p.x + m[1][1] * p.y + m[1][2] * p.z + o[1], m[2][0] * p.x + m[2][1] * p.y + m[2][2] * p.z + o[2])
BS.at = staticmethod(Pose.at)
class Slot:
    def __init__(s, k, i): s.k, s.i, s.positions, s.normals, s.uv, s.tri = k, i, [], [], [], []
    def vertex(s, p, n, u, w): s.positions.append(p); s.normals.append(n); s.uv.append((u, w))
    def triangle(s, a, b, c): s.tri.append((a, b, c))
    def push_tube(s, a, b, o): s.k._tube(s.i, a, b, o.r0, o.r1, o.segments); s.vertex(a, a, 0, 0); s.vertex(b, b, 0, 0)
    def push_quad(s, p, a, b): s.k._quad(s.i, p, (*a, *b))
class Kit:
    def __init__(k, *b):
        k.w = []; k.fin = {}; k.fins = []; k.m = [Slot(k, i) for i in range(16)]; k.t = [[] for _ in range(16)]
        k.c = V(.5, .5, .5); k.vary = .25; k.x = Pose(); k.tide = -99.; k.n = 1; k.b = b
    def r(k): k.n += 1; return NZ.hash1(k.n * 7 + 13) if False else _R2(k)
    def rr(k, a, b): return a + (b - a) * k.r()
    def ink(k, r, g, b): k.c = V(r, g, b)
    def shade(k, c, a): q = 1 + (k.r() - .5) * 2 * a; w = 1 + (k.r() - .5) * .7 * a; k.c = V(c.x * q * w, c.y * q, c.z * q / w)
    def at(k, x, y, z, yaw): k.x = Pose(o=(x, y, z)).rotated_about(V(0, 1, 0), yaw)
    def lean(k, x, y, z, roll): k.x = Pose(o=(x, y, z)).rotated_about(V(0, 0, 1), roll)
    def home(k): k.x = Pose()
    # colour of one piece, quantised so that a card needs a few hundred finishes and no more
    def _f(k, i, p):
        x, y, z = p; q = 1 + k.vary * (.9 * NZ.fbm3(x * 1.3, y * 1.3, z * 1.3, 2) + .8 * NZ.fbm3(x * .35 + 31, y * .35, z * .35, 2)); c = [k.c.x * q, k.c.y * q, k.c.z * q]
        if k.tide > -90:
            e = k.tide + .20 * NZ.fbm3(x * 5, y * 2, z * 5, 2); wet = 1 - sst(e - .10, e + .16, y); weed = wet * sst(-.25, .35, NZ.fbm3(x * 7, y * 3, z * 7 + 9, 2) + .3 * (e - y)) * .85
            c = [a * (1 - .68 * wet) for a in c]; c = [a * (1 - weed) + b * weed for a, b in zip(c, (.042, .066, .020))]; ln = (1 - c01(abs(y - e - .10) / .10)) * .35; c = [a * (1 - ln) + b * ln for a, b in zip(c, (.40, .38, .31))]
        rough, emit, trans, tile, tex, bump, gain = LOOK[i]
        c = [min(.98, max(.004, a * gain)) for a in c]; s = .07 if len(k.fins) < 400 else .16
        key = (i, *[round(math.log(a) / s) for a in c])
        if key not in k.fin: k.fin[key] = len(k.fins); k.fins.append(([math.exp(q * s) for q in key[1:]], rough, tex, bump, emit, trans))
        return k.fin[key]
    def _o(k, op, a): k.w.append((op, a))
    def _tube(k, i, a, b, r0, r1, seg=12):
        A, B = k.x.pt(a), k.x.pt(b); k._o(5, [k._f(i, [(p + q) / 2 for p, q in zip(A, B)]), *A, *B, r0, r1, seg])
    def _quad(k, i, p, uv=(0, 0, 1, 1)):
        q = [k.x.pt(a) for a in p]; k._o(6, [k._f(i, [sum(a[j] for a in q) / 4 for j in range(3)]), *q[0], *q[1], *q[2], *q[3], *uv])
    def done(k, i, s):
        m = k.m[i]; t = m.tri; j = 0; P, U = m.positions, m.uv; g = LOOK[i][3]; g = 1.
        while j < len(t):
            a, b, c = t[j]
            if j + 1 < len(t) and t[j + 1][0] == a and t[j + 1][1] == c: d = t[j + 1][2]; j += 2
            else: d = c; j += 1
            ua, uc = U[a], U[c]
            if d == c: d = a; k._quad(i, (P[a], P[b], P[c], P[a].lerp(P[c], .5)), (*ua, *uc))
            else: k._quad(i, (P[a], P[b], P[c], P[d]), (ua[0], ua[1], uc[0] if abs(uc[0] - ua[0]) > 1e-6 else ua[0] + .2, uc[1] if abs(uc[1] - ua[1]) > 1e-6 else ua[1] + .2))
        m.tri = []
    def grid(k, i, nu, nw, f, tile=None):
        T = tile or LOOK[i][3]; P = [[f(a / nu, b / nw) for a in range(nu + 1)] for b in range(nw + 1)]
        for b in range(nw):
            for a in range(nu): p = P[b][a]; k._quad(i, (p, P[b][a + 1], P[b + 1][a + 1], P[b + 1][a]), (a / nu * T, b / nw * T, (a + 1) / nu * T, (b + 1) / nw * T))
    def bx(k, i, x0, y0, z0, x1, y1, z1):
        t = 1 / LOOK[i][3]; c = lambda *q: V(*q); nx = max(1, min(14, int((x1 - x0) / 1.4))); ny = max(1, min(10, int((y1 - y0) / 1.4)))
        for a in range(nx):
            for b in range(ny):
                xa, xb = mixf(x0, x1, a / nx), mixf(x0, x1, (a + 1) / nx); ya, yb = mixf(y0, y1, b / ny), mixf(y0, y1, (b + 1) / ny); k._quad(i, (c(xa, ya, z1), c(xb, ya, z1), c(xb, yb, z1), c(xa, yb, z1)), (xa * t, ya * t, xb * t, yb * t))
        k._quad(i, (c(x0, y1, z1), c(x1, y1, z1), c(x1, y1, z0), c(x0, y1, z0)), (x0 * t, z1 * t, x1 * t, z0 * t)); k._quad(i, (c(x0, y0, z0), c(x1, y0, z0), c(x1, y0, z1), c(x0, y0, z1)), (x0 * t, z0 * t, x1 * t, z1 * t))
        k._quad(i, (c(x1, y0, z1), c(x1, y0, z0), c(x1, y1, z0), c(x1, y1, z1)), (z1 * t, y0 * t, z0 * t, y1 * t)); k._quad(i, (c(x0, y0, z0), c(x0, y0, z1), c(x0, y1, z1), c(x0, y1, z0)), (z0 * t, y0 * t, z1 * t, y1 * t))
    def bb(k, i, x0, y0, z0, x1, y1, z1, r):
        if min(x1 - x0, y1 - y0) > .5 or LOOK[i][4]: return k.bx(i, x0, y0, z0, x1, y1, z1)
        p = k.x.o; r = min(r, .45 * min(x1 - x0, y1 - y0, z1 - z0)); k._o(4, [k._f(i, ((x0 + x1) / 2 + p[0], (y0 + y1) / 2 + p[1], z1 + p[2])), x0 + p[0], y0 + p[1], z0 + p[2], x1 + p[0], y1 + p[1], z1 + p[2], r])
    def tb(k, i, a, b, r0, r1): k._tube(i, a, b, r0, r1, 16)
    def ln(k, i, a, b, r): k._tube(i, a, b, r, r, 6)
    def cb(k, i, a, b, sag, r):
        A, B = k.x.pt(a), k.x.pt(b); k._o(8, [k._f(i, [(p + q) / 2 for p, q in zip(A, B)]), *A, *B, sag, r, 18])
    def el(k, i, x, y, z, rx, ry, rz): p = k.x.pt(V(x, y, z)); k._o(13, [k._f(i, p), *p, 1., 1 if max(rx, ry) < .06 else 3, rx, ry, rz, 0., 0.])
    def sp(k, i, x, y, z, r): k.el(i, x, y, z, r, r, r)
    def lump(k, i, c, rx, ry, rz, rough):
        big = max(rx, ry); n = 14 if big < .4 else 22 if big < 2 else 54; h = 9 if big < .4 else 14 if big < 2 else 24; f = 1.6 / max(rx, ry, rz); s = k.r() * 40
        def g(u, w):
            a, b = u * math.tau, (w - .5) * PI; d = V(cosf(b) * sinf(a), sinf(b), cosf(b) * cosf(a)); q = NZ.fbm3(cosf(a) * 1.7 * cosf(b) + s, d.y * 1.7 + c.x, sinf(a) * 1.7 * cosf(b) + c.y, 3) + .4 * NZ.fbm3(cosf(a) * 6 + s, d.y * 6, sinf(a) * 6, 2) * (big > .4)
            return c.add(V(d.x * rx, d.y * ry, d.z * rz).mul(1 + rough * q))
        k.grid(i, n, h, g)
    def ring(k, i, x, y, z, R, r):
        n = 26; p = [V(x + R * cosf(math.tau * j / n), y + R * sinf(math.tau * j / n), z) for j in range(n + 1)]
        for a, b in zip(p, p[1:]): k._tube(i, a, b, r, r, 7)
    def turn(k, i, prof, x, y, z, seg):
        p = k.x.pt(V(x, y, z)); prof = prof[::-1] if len(prof) > 2 and prof[0][1] > prof[-1][1] else prof; k._o(11, [k._f(i, p), *p, seg, len(prof), *[q for a in prof for q in a]])
    def cut(k, i, pts, holes, z, depth, bev): k._o(9, [k._f(i, (pts[0][0], pts[0][1], z)), z - depth, depth, bev, len(pts), *[q for a in pts for q in a]])
    def bar(k, i, a, b, side, hw, hh, warp):
        d = b.sub(a); L = d.length()
        if L < .001: return
        z = d.mul(1 / L); y = z.cross(side).unit(); x = y.cross(z).unit(); t = 1 / LOOK[i][3]; n = max(1, min(9, int(L / .55))) if warp > 0 or k.tide > -90 else max(1, min(4, int(L / 1.2)))
        bow, bo2 = (k.r() - .5) * warp, (k.r() - .5) * warp; tu, tv = k.r() * 5, k.r() * 5; ends = k.rr(-.02, .03), k.rr(-.02, .03); R = []
        base = k.c; T = [1., k.rr(.86, 1.0), 1., k.rr(.86, 1.0)]; vary, k.vary = k.vary, 0. if k.tide < -90 else .12; g = 3.2 if LOOK[i][4] == 7 else 1.
        for j in range(n + 1):
            u = j / n; ar = 4 * u * (1 - u); w = [1 + .07 * _T[(int(tu * 900) + j * 5 + q) & 4095] for q in range(4)]; al = u * L + (0 if 0 < j < n else ends[j > 0]) * min(1, hw * 6)
            c = a.add(z.mul(al)).add(x.mul(bow * ar)).add(y.mul(bo2 * ar)); R.append([c.add(x.mul(sx * hw * w[q])).add(y.mul(sy * hh * w[q])) for q, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))])
        for f, (p, q) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
            wd = 2 * (hw if f % 2 == 0 else hh); k.c = base.mul(T[f])
            for j in range(n):
                # break each face lengthwise in two so grain and shade shift along the board
                k._quad(i, (R[j][p], R[j][q], R[j + 1][q], R[j + 1][p]), (tu + f * .37, (tv + j / n * L) * t, tu + f * .37 + wd * t * g, (tv + (j + 1) / n * L) * t))
        k.c = base.mul(1.18); k._quad(i, tuple(R[0][::-1]), (tu, tv, tu + hw * t, tv + hh * t)); k._quad(i, tuple(R[-1]), (tu, tv, tu + hw * t, tv + hh * t)); k.c = base; k.vary = vary
    def pole(k, i, a, b, r0, r1, wander):
        d = b.sub(a); L = d.length()
        if L < .001: return
        z = d.mul(1 / L); x = z.cross(V(1, 0, 0) if abs(z.y) > .9 else V(0, 1, 0)).unit(); y = z.cross(x).unit(); n = max(2, min(22, int(L / (.13 if k.tide > -90 else .5)))); P = []; s = k.r() * 50; base = k.c; vary, k.vary = k.vary, .08
        for j in range(n + 1): u = j / n; P.append((a.add(z.mul(u * L)).add(x.mul(wander * NZ.fbm3(s, u * L * .6, 3, 2) * u)).add(y.mul(wander * NZ.fbm3(s + 9, u * L * .6, 7, 2) * u)), mixf(r0, r1, u) * (1 + .13 * NZ.fbm3(s, u * L * 1.3, 1, 2))))
        for (p, q), (e, w) in zip(P, P[1:]): k.c = base.mul(k.rr(.97, 1.03)); k._tube(i, p, e, q, w, 14); k.m[i].vertex(e, e, 0, 0)
        k.c = base.mul(1.25); p = k.x.pt(P[-1][0]); k._o(13, [k._f(i, p), *p, 1., 2, P[-1][1] * .97, P[-1][1] * .30, P[-1][1] * .97, 0., 0.]); k.c = base; k.vary = vary
    def blade(k, i, p, dr, L, wid, bend, face):
        side = V(cosf(face), 0, sinf(face)); d = dr.unit(); fall = V(d.x * 2 + .001, 0, d.z).unit(); n = 4 if L > .25 else 2; q = p; pr = None
        for j in range(n + 1):
            u = j / n; w = wid * ((.55 + 1.8 * u) if u < .25 else 1 - sst(.25, 1, u) * .92); a, b = q.sub(side.mul(w)), q.add(side.mul(w))
            if pr: k._quad(i, (pr[0], pr[1], b, a))
            pr = a, b; q = q.add(d.add(fall.mul(bend * u * u * 1.6)).sub(V(0, bend * u * u * .9, 0)).unit().mul(L / n))
    def leaf(k, p, d, L):
        d = d.unit(); s = d.cross(V(.3, .2, 1)).unit().mul(L * k.rr(.30, .46)); m = p.add(d.mul(L * .45)); t = p.add(d.mul(L)); z = V(0, 0, L * .12); k._quad(LEAF, (p, m.sub(s).add(z), t, m.add(s).add(z)))
    def limb(k, i, pts, rad):
        n = 5; m = len(pts) - 1; Q = []
        for j in range(m * n + 1):
            q = min(j / n, m - .0001); a = int(q); u = q - a; p0, p1, p2, p3 = pts[max(a - 1, 0)], pts[a], pts[a + 1], pts[min(a + 2, m)]; f = lambda A, B, C, D: .5 * (2 * B + (C - A) * u + (2 * A - 5 * B + 4 * C - D) * u * u + (3 * B - A - 3 * C + D) * u ** 3)
            Q.append((V(f(p0.x, p1.x, p2.x, p3.x), f(p0.y, p1.y, p2.y, p3.y), f(p0.z, p1.z, p2.z, p3.z)), mixf(rad[a], rad[a + 1], sst(0, 1, u)) * (1 + .10 * NZ.fbm3(q * 2.3, k.n * .7, 1, 2))))
        base = k.c
        for (a, r), (b, w) in zip(Q, Q[1:]): k.c = base.mul(k.rr(.96, 1.04)); k._tube(i, a, b, r, w, 18); p = k.x.pt(b); k._o(13, [k._f(i, p), *p, 1., 2, w, w, w, 0., 0.])
        p = k.x.pt(Q[0][0]); r = Q[0][1]; k._o(13, [k._f(i, p), *p, 1., 2, r, r, r, 0., 0.]); k.c = base
    def roof(k, i, x0, x1, ye, yr, zc, half, th):
        base = k.c; nn = V(0, half, yr - ye).unit(); sl = math.hypot(half, yr - ye); at = lambda x, w, o=0.: V(x, mixf(ye, yr, w) - .05 * sinf((x - x0) / (x1 - x0) * PI) * min(1, (x1 - x0) * .2) * w, zc + half * (1 - w)).add(nn.mul(th + o + .02 * NZ.fbm3(x * .7, w * 2, 5, 2)))
        rows = 15 if i == SLATE else 7; L = x1 - x0; sw = sl / rows * (.95 if i == SLATE else 1.6); k.c = base.mul(.55); k.grid(i, 12, 4, lambda u, w: at(mixf(x0, x1, u), w, -.03))
        for r in range(rows):
            w0, w1 = r / rows, min(1.02, (r + 1.35) / rows); x = x0 - sw * .5 * (r % 2) * (1 if i == SLATE else .6)
            while x < x1:
                e = x + sw * k.rr(.88, 1.06); a, b = max(x, x0), min(e - .006 * L / 10, x1); dr = k.rr(-.006, .012) * sl / 2.7
                if b - a > .02 and not (i == SLATE and k.r() < .012):
                    k.c = base.mul(k.rr(.62, 1.42)); lo = .030 * sl / 2.7; k._quad(i, (at(a, w0 - dr, lo), at(b, w0 + dr, lo), at(b, w1, 0), at(a, w1, 0)), (k.r() * 4, k.r() * 4, 3, 3)); k.c = k.c.mul(.42); k._quad(i, (at(a, w0 - dr, -.02), at(b, w0 + dr, -.02), at(b, w0 + dr, lo), at(a, w0 - dr, lo)))
                x = e
        k.c = base
    def save(k, path, spp, mask):
        x0, y0, x1, y1 = k.b; w = [1, 4, (x0 + x1) / 2, (y0 + y1) / 2, y1 - y0, spp]
        for c, rough, tex, bump, emit, trans in k.fins:
            w += [2, 11, *((emit, trans, 1.) if mask else c), 1. if mask else rough, 0., 0., 0., 0., 0 if mask else tex, bump, 0.]
        for op, a in k.w: w += [op, len(a), *a]
        with open(path, 'wb') as f: f.write(struct.pack(f'<{len(w)}f', *w))
        return len(k.w), len(k.fins)
def _R2(k):
    k.rnd = getattr(k, 'rnd', None) or random.Random(k.n); return k.rnd.random()
def new(card, bounds):
    g = globals()
    if 'staging' not in g:
        src = open(os.path.join(HERE, '../lib/kit.inc')).read(); own = {n: getattr(Kit, n) for n in dir(Kit) if not n.startswith('__')}
        for n in ('reed', 'bed', 'branch', 'win', 'lantern'):
            a = src.index(f'priv fn Kit.{n}('); b = src.index('\n}\n', a) + 3; exec(convert(src[a:b]), g)
        for f in ('a_pier.inc', 'b_land.inc', 'c_wild.inc'): exec(compile(convert(open(os.path.join(HERE, f)).read().replace('n = 260u64', 'n = 150u64').replace('bloodshot.Transform3D.at', 'bloodshot.at')), f, 'exec'), g)
        for n, m in own.items():
            if n not in ('reed', 'bed', 'branch', 'win', 'lantern'): setattr(Kit, n, m)
    k = Kit(*bounds); k.n = card * 1000 + 1; k.rnd = random.Random(card * 77 + 5)
    src = open(os.path.join(HERE, 'z_index.inc')).read(); e = re.search(rf'^\s*{card} => (.*)$', src, re.M).group(1); exec(convert('priv fn go(mut k: Kit) { ' + e + '\n}') + '\ngo(k)', g, {'k': k} | g); return k
