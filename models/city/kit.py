"""Sheet writer for ttscity.blood: where the masons, glaziers and tenants put things."""
import math, random, struct
import numpy as np

W_AMB = [(1.0, .52, .17), (1.0, .60, .24), (1.0, .68, .33), (1.0, .46, .12)]
W_WHT = [(1.0, .80, .55), (1.0, .74, .44)]
C_FLU = [(.78, .93, 1.0), (.86, 1.0, .93), (.92, .97, 1.0)]
C_TV = [(.25, .50, 1.0), (.36, .66, 1.0)]
CURT = [(.90, .20, .10), (1.0, .44, .13), (.95, .62, .28), (.32, .55, .42), (.95, .36, .30), (.55, .34, .75), (1.0, .72, .42)]

def fmq(s): return s.mat((.30, .20, .08), .4, .7)

class Sheet:
    def __init__(s, name, px=1536, seed=1, spp=64):
        s.name, s.px, s.spp = name, px, spp
        s.w = []; s.mats = {}; s.n = 0; s.r = random.Random(seed)
        s.bb = [1e9, 1e9, -1e9, -1e9]; s.opts = {}
    def _o(s, op, a):
        s.w.append((op, len(a), a))
    def _b(s, *pts):
        for x, y in pts:
            s.bb[0] = min(s.bb[0], x); s.bb[1] = min(s.bb[1], y); s.bb[2] = max(s.bb[2], x); s.bb[3] = max(s.bb[3], y)
    def mat(s, c, rough=.75, metal=0., e=(0, 0, 0), tex=0, bump=1., trans=0.):
        k = tuple(round(float(q), 3) for q in (*c, rough, metal, *e, tex, bump, trans))
        if k not in s.mats:
            s.mats[k] = s.n; s.n += 1; s._o(2, list(k))
        return s.mats[k]
    # solids ---------------------------------------------------------------
    def box(s, m, x0, y0, z0, x1, y1, z1, uv=.25):
        if x1 <= x0 or y1 <= y0 or z1 <= z0: return
        s._o(3, [m, x0, y0, z0, x1, y1, z1, uv]); s._b((x0, y0), (x1, y1))
    def bev(s, m, x0, y0, z0, x1, y1, z1, r=.04):
        if x1 <= x0 or y1 <= y0 or z1 <= z0: return
        r = min(r, .45 * min(x1 - x0, y1 - y0, z1 - z0)); s._o(4, [m, x0, y0, z0, x1, y1, z1, r]); s._b((x0, y0), (x1, y1))
    def tube(s, m, a, b, r0, r1=None, seg=12):
        r1 = r0 if r1 is None else r1; s._o(5, [m, *a, *b, r0, r1, seg]); r = max(r0, r1)
        s._b((min(a[0], b[0]) - r, min(a[1], b[1])), (max(a[0], b[0]) + r, max(a[1], b[1])))
    def quad(s, m, x0, y0, x1, y1, z, uv=(0, 0, 1, 1)):
        s._o(6, [m, x0, y0, z, x1, y0, z, x1, y1, z, x0, y1, z, *uv]); s._b((x0, y0), (x1, y1))
    def quad4(s, m, p, uv=(0, 0, 1, 1)):
        s._o(6, [m, *p[0], *p[1], *p[2], *p[3], *uv]); s._b(*[(q[0], q[1]) for q in p])
    def strut(s, m, a, b, hw, hh=None):
        s._o(7, [m, *a, *b, hw, hw if hh is None else hh]); s._b((a[0], a[1]), (b[0], b[1]))
    def cable(s, m, a, b, sag, r=.03, steps=24):
        s._o(8, [m, *a, *b, sag, r, steps]); s._b((a[0], a[1]), (b[0], b[1]), ((a[0] + b[0]) / 2, min(a[1], b[1]) - sag))
    def poly(s, m, pts, z, depth, bev=0.):
        s._o(9, [m, z, depth, bev, len(pts), *[q for p in pts for q in p]]); s._b(*pts)
    def ball(s, m, x, y, z, r, sub=1, sx=1, sy=1, sz=1):
        s._o(10, [m, x, y, z, r, sub, sx, sy, sz]); s._b((x - r * sx, y - r * sy), (x + r * sx, y + r * sy))
    def lathe(s, m, x, y, z, prof, seg=32):
        s._o(11, [m, x, y, z, seg, len(prof), *[q for p in prof for q in p]]); R = max(p[0] for p in prof)
        s._b((x - R, y + min(p[1] for p in prof)), (x + R, y + max(p[1] for p in prof)))
    def rbox(s, m, c, size, yaw=0., pitch=0., r=.02):
        s._o(12, [m, *c, *size, yaw, pitch, r]); d = max(size) * .5; s._b((c[0] - d, c[1] - min(d, size[1])), (c[0] + d, c[1] + min(d, size[1])))
    def rock(s, m, c, r, sub=1, sx=1, sy=1, sz=1, yaw=0, pitch=0):
        s._o(13, [m, *c, r, sub, sx, sy, sz, yaw, pitch]); s._b((c[0], c[1]))
    def ring(s, m, x, y, z, R, r, a0=0., a1=math.tau, n=48, seg=8):
        p = [(x + R * math.cos(a0 + (a1 - a0) * i / n), y + R * math.sin(a0 + (a1 - a0) * i / n), z) for i in range(n + 1)]
        for a, b in zip(p, p[1:]): s.tube(m, a, b, r, seg=seg)
    def pipe(s, m, pts, r, seg=8, joints=True):
        for a, b in zip(pts, pts[1:]): s.tube(m, a, b, r, seg=seg)
        if joints:
            for a in pts[1:-1]: s.ball(m, *a, r, 0)
    # finishes ---------------------------------------------------------------
    def glow(s, c, p, tex=0):
        return s.mat([min(1, .15 + .75 * q) for q in c], .14, 0, [q * p for q in c], tex)
    @property
    def black(s): return s.mat((.018, .016, .020), .8)
    @property
    def glass(s): return s.mat((.030, .042, .060), .10)
    @property
    def frame(s): return s.mat((.05, .055, .065), .45, .3)
    # tenants ------------------------------------------------------------------
    def person(s, x, y, z, h, facing=0, m=None):
        m = s.black if m is None else m; k = h; r = s.r; f = facing or r.choice((-1, 1)); lean = r.uniform(-.02, .05) * f; P = lambda pts: [(x + (a + lean * b) * f * k, y + b * k) for a, b in pts]
        o = [(-.055, 0), (.0, 0), (.005, .30), (.02, .30), (.03, 0), (.085, 0), (.095, .30), (.105, .46), (.10, .60), (.125, .72), (.10, .79), (.045, .825), (.04, .87), (-.035, .87), (-.04, .825), (-.105, .79), (-.135, .70), (-.11, .58), (-.10, .46), (-.095, .30)]
        if r.random() < .45: o = [(-.075, 0), (-.02, 0), (-.01, .06), (.02, .06), (.03, 0), (.085, 0), (.10, .10), (.135, .24), (.12, .44), (.08, .58), (.115, .70), (.095, .78), (.04, .815), (.035, .87), (-.035, .87), (-.04, .815), (-.10, .78), (-.12, .68), (-.085, .57), (-.12, .42), (-.14, .22), (-.09, .10)]   # a coat
        q = P(o); q = q if f > 0 else q[::-1]; s.poly(m, q, z - .02, .04)
        hx = x + (lean * .93 + .012) * f * k; s.ball(m, hx, y + .935 * k, z, .062 * k, 1, .92, 1.18, .5)
        q = r.random()
        if q < .25: s.ball(m, hx - .035 * f * k, y + .96 * k, z, .048 * k, 0, 1, 1, .5)                                   # hair up
        elif q < .45: s.poly(m, [(hx - .10 * k, y + .955 * k), (hx + .10 * k, y + .955 * k), (hx + .055 * k, y + 1.03 * k), (hx - .055 * k, y + 1.03 * k)], z - .02, .04)   # a hat
        if r.random() < .35: e = P([(.10, .74), (.22, .60), (.17, .56), (.07, .66)]); s.poly(m, e[::-1] if f > 0 else e, z - .015, .03); e = P([(.22, .60), (.19, .80), (.15, .79), (.17, .57)]); s.poly(m, e if f > 0 else e[::-1], z - .01, .03)
    def room(s, x, y, z, w, h, lit=.55, kind='home', power=1.):
        """One window: glass at z, everything behind it squeezed into 12 cm of theatre."""
        r = s.r; x1, y1 = x + w, y + h
        if r.random() > lit:
            s.quad(s.glass, x, y, x1, y1, z)
            q = r.random()
            if q < .30:   # closed curtains in the dark
                c = [v * .22 + .03 for v in r.choice(CURT)]; n = max(3, int(w / .11))
                for i in range(n):
                    a = x + w * i / n; s.box(s.mat([v * (1. if i % 2 else .72) for v in c], .9), a, y, z, a + w / n, y1, z + .03 + .02 * (i % 2))
            elif q < .52:   # a blind left down
                d = h * r.uniform(.3, 1.); n = int(d / .07); m = s.mat((.34, .33, .30), .7)
                for i in range(n): s.box(m, x, y1 - .07 * i - .05, z + .02, x1, y1 - .07 * i, z + .045)
            return
        t = r.random(); uv = (r.uniform(0, .38), r.uniform(0, .30), r.uniform(.62, 1), r.uniform(.72, 1))
        if kind == 'office':
            c = r.choice(C_FLU if r.random() < .72 else W_WHT); p = power * r.uniform(.45, 1.)
            s.quad(s.glow(c, round(p * .75, 2), 1), x, y, x1, y1, z, uv)
            s.box(s.glow(c, p * 2.6), x + w * .08, y1 - h * .10, z + .01, x1 - w * .08, y1 - h * .055, z + .03)
            if r.random() < .5: s.box(s.glow(c, p * 2.), x + w * .2, y1 - h * .20, z + .01, x1 - w * .2, y1 - h * .175, z + .03)
            q = r.random()
            if q < .55:   # desks and screens
                yy = y + h * .20; s.box(s.black, x, y, z + .01, x1, yy, z + .03)
                for i in range(max(1, int(w / .7))):
                    xx = x + r.uniform(.05, max(.06, w - .4)); s.box(s.black, xx, yy, z + .01, xx + .26, yy + .2, z + .03)
                    if r.random() < .4: s.quad(s.glow(r.choice(C_TV), p * 1.3), xx + .03, yy + .04, xx + .23, yy + .18, z + .035)
            if q < .25: s.person(x + w * r.uniform(.25, .75), y, z + .05, h * r.uniform(.62, .76))
            if r.random() < .30:
                d = h * r.uniform(.2, .7); n = int(d / .075); m = s.glow([v * .8 for v in c], p * .42)
                for i in range(n): s.box(m, x, y1 - .075 * i - .05, z + .05, x1, y1 - .075 * i, z + .07)
            return
        if t < .20:     # drawn curtains, glowing
            c = r.choice(CURT); p = power * r.uniform(.35, .85); n = max(4, int(w / .10))
            for i in range(n):
                a = x + w * i / n; k = (1., .62, .84, .5)[i % 4]; s.quad(s.glow(c, round(p, 1) * k), a, y, a + w / n, y1, z + .02)
            if r.random() < .5:
                g = x + w * r.uniform(.4, .6); s.quad(s.glow((1, .82, .55), p * 2.4), g, y, g + .035, y1, z + .035)
            return
        if t < .28:     # a television
            c = r.choice(C_TV); s.quad(s.glow(c, round(power * r.uniform(.22, .5), 2), 1), x, y, x1, y1, z, uv)
            if r.random() < .7: s.ball(s.black, x + w * r.uniform(.3, .7), y + h * .12, z + .05, h * .13, 1, 1, 1.1, .4)
            return
        c = r.choice(W_AMB if t < .84 else W_WHT); p = power * r.uniform(.40, 1.1)
        s.quad(s.glow(c, round(p, 2), 1), x, y, x1, y1, z, uv)
        q = r.random()
        if q < .34:     # a table lamp
            lx = x + w * r.uniform(.25, .75); lh = h * .30; ls = min(.16, w * .2)
            s.box(s.black, x, y, z + .01, x1, y + h * .10, z + .03); s.box(s.black, lx - .012, y + h * .1, z + .02, lx + .012, y + lh, z + .04)
            s.poly(s.glow(c, p * 4.6), [(lx - ls, y + lh), (lx + ls, y + lh), (lx + ls * .55, y + lh + ls * 1.25), (lx - ls * .55, y + lh + ls * 1.25)], z + .03, .02)
        elif q < .52:   # pendant
            lx = x + w * r.uniform(.35, .65); s.box(s.black, lx - .01, y1 - h * .24, z + .02, lx + .01, y1, z + .04)
            s.ball(s.glow((1, .85, .6), p * 5), lx, y1 - h * .30, z + .05, min(.10, w * .12), 1, 1, 1, .4)
        elif q < .66:   # shelves and pictures
            for i in range(3):
                yy = y + h * (.18 + .24 * i); s.box(s.black, x + w * .1, yy, z + .01, x + w * .6, yy + .025, z + .04); a = x + w * .12
                while a < x + w * .55:
                    b = r.uniform(.025, .06); s.box(s.mat(r.choice([(.2, .04, .03), (.04, .08, .12), (.25, .18, .08), (.02, .02, .02)]), .8), a, yy, z + .01, a + b, yy + r.uniform(.09, .18), z + .03); a += b
        elif q < .78: s.box(s.mat((.22, .10, .05), .8), x + w * .58, y + h * .45, z + .005, x + w * .86, y + h * .75, z + .02)
        if r.random() < .13: s.person(x + w * r.uniform(.3, .7), y - h * .02, z + .06, h * r.uniform(.66, .8))
        if r.random() < .16:
            px = x + w * r.uniform(.2, .8); g = s.mat((.02, .035, .015), .8)
            for i in range(7): s.rock(g, (px + r.uniform(-.13, .13), y + r.uniform(.06, .34), z + .07), r.uniform(.04, .08), 0, 1, 1.5, .3)
        q = r.random()
        if q < .42:     # curtains tied back
            cc = r.choice(CURT); k = w * r.uniform(.13, .24)
            for sd in (0, 1):
                for i in range(3):
                    a = (x + k * i / 3) if sd == 0 else (x1 - k * (i + 1) / 3); s.quad(s.glow(cc, .1 * round(p * (4.5, 2.6, 3.4)[i])), a, y, a + k / 3, y1, z + .075)
        elif q < .66:   # a blind part way
            d = h * r.uniform(.12, .75); n = int(d / .065); m = s.glow((1, .74, .44), .1 * round(p * 5)); m2 = s.glow((.9, .55, .28), .1 * round(p * 2.5))
            for i in range(n): s.quad(m if i % 2 else m2, x, y1 - .065 * (i + 1), x1, y1 - .065 * i, z + .08)
        elif q < .74:   # a net curtain
            n = max(6, int(w / .07)); [s.quad(s.glow((1, .70, .42), .1 * round(p * (6, 4, 5, 3)[i % 4])), x + w * i / n, y, x + w * (i + 1) / n, y + h * .52, z + .08) for i in range(n)]; s.box(fmq(s), x, y + h * .52, z + .08, x1, y + h * .535, z + .10)
    def window(s, x, y, z, w, h, lit=.55, kind='home', fm=None, cross=(1, 1), ft=.035, sill=None, power=1.):
        s.room(x, y, z, w, h, lit, kind, power); fm = s.frame if fm is None else fm; x1, y1 = x + w, y + h; f = ft
        for a, b, c, d in ((x, y, x1, y + f), (x, y1 - f, x1, y1), (x, y, x + f, y1), (x1 - f, y, x1, y1)): s.box(fm, a, b, z + .09, c, d, z + .15)
        for i in range(1, cross[0] + 1): a = x + w * i / (cross[0] + 1); s.box(fm, a - f * .4, y, z + .09, a + f * .4, y1, z + .13)
        for i in range(1, cross[1] + 1): a = y + h * i / (cross[1] + 1); s.box(fm, x, a - f * .4, z + .09, x1, a + f * .4, z + .135)
        if sill is not None: s.box(sill, x - .07, y - .08, z, x1 + .07, y, z + .42)
    def facade(s, x0, y0, x1, y1, z, nx, ny, ww, wh, wall, deep=.28, lit=.55, kind='home', cross=(1, 1), fm=None, sill=None, lintel=None, back=3., yoff=None, uv=.25, skip=None, litf=None, power=1., each=None):
        """Wall with real holes: piers and spandrels stand `deep` in front of the glass."""
        dx = (x1 - x0) / nx; dy = (y1 - y0) / ny; px = (dx - ww) / 2; py = (dy - wh) * .42 if yoff is None else yoff
        s.box(s.black, x0 + .02, y0, z - back, x1 - .02, y1 - .02, z - deep - .02)
        for i in range(nx + 1):
            a = x0 if i == 0 else x0 + dx * i - px; b = x1 if i == nx else x0 + dx * i + px; s.box(wall, a, y0, z - deep, b, y1, z, uv)
        for j in range(ny + 1):
            a = y0 if j == 0 else y0 + dy * (j - 1) + py + wh; b = y1 if j == ny else y0 + dy * j + py
            for i in range(nx): s.box(wall, x0 + dx * i + px, a, z - deep, x0 + dx * i + px + ww, b, z, uv)
        for j in range(ny):
            for i in range(nx):
                x, y = x0 + dx * i + px, y0 + dy * j + py
                if skip and skip(i, j): s.box(wall, x, y, z - deep, x + ww, y + wh, z - .06, uv); continue
                L = litf(i, j) if litf else lit
                s.window(x, y, z - deep, ww, wh, L, kind, fm, cross, sill=sill, power=power)
                if lintel is not None: s.box(lintel, x - .08, y + wh, z - .02, x + ww + .08, y + wh + .13, z + .05)
                if each: each(i, j, x, y)
        s.box(wall, x0, y0, z - back, x0 + .05, y1, z - deep); s.box(wall, x1 - .05, y0, z - back, x1, y1, z - deep)
    def lamp(s, x, y, z, r=.12, c=(1, .62, .26), p=9.):
        s.ball(s.glow(c, p), x, y, z, r, 1)
    def save(s, path, margin=.15):
        x0, y0, x1, y1 = s.opts.get('view', s.bb); m = 0 if 'view' in s.opts else margin
        x0 -= m; x1 += m; y0 -= m if 'floor' not in s.opts else 0; y1 += m
        if 'floor' in s.opts: y0 = s.opts['floor']
        W, H = x1 - x0, y1 - y0; k = s.px / max(W, H); pw, ph = [max(64, int(round(q * k / 4)) * 4) for q in (W, H)]
        head = (1, 4, [(x0 + x1) / 2, (y0 + y1) / 2, ph / k, s.spp]); out = []
        for op, n, a in [head] + s.w: out += [op, n] + list(a)
        np.asarray(out, '<f4').tofile(path)
        return dict(name=s.name, x0=(x0 + x1) / 2 - pw / k / 2, y0=(y0 + y1) / 2 - ph / k / 2, w=pw / k, h=ph / k, pw=pw, ph=ph, opts={k: v for k, v in s.opts.items() if k != 'view'})
