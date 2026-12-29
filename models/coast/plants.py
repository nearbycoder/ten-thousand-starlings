#!/usr/bin/env python3
"""plants.py [name...] [--draft] : gorse and thrift for act 3, laid stroke by stroke at twice the size, then handed to the painter."""
import math, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cliffs as K
from clouds import Sheet, sst, blur
class Pad:
    """colour, normal, light through, cover: every stroke goes on all four"""
    def __init__(p, s): p.s = s; p.C = np.zeros((s.H, s.W, 3), np.float32); p.M = np.zeros((s.H, s.W, 3), np.float32); p.A = np.zeros((s.H, s.W), np.float32)
    def xy(p, x, y): return np.stack([(np.asarray(x) + p.s.w / 2) * p.s.k, (p.s.h + p.s.low - np.asarray(y)) * p.s.k], -1).astype(np.float32)
    def line(p, x, y, w, c, n, t):
        q = [np.int32(np.atleast_2d(p.xy(x, y)) * 8)]; w = max(1, int(round(w * p.s.k)))
        for m, v in ((p.C, tuple(map(float, c))), (p.M, (float(n[0]), float(n[1]), float(t))), (p.A, 1.)): cv2.polylines(m, q, False, v, w, cv2.LINE_8, 3)
    def dab(p, x, y, rx, ry, a, c, n, t):
        o = p.xy(x, y); o = (int(o[0] * 8), int(o[1] * 8)); r = (max(4, int(rx * p.s.k * 8)), max(4, int(ry * p.s.k * 8)))
        for m, v in ((p.C, tuple(map(float, c))), (p.M, (float(n[0]), float(n[1]), float(t))), (p.A, 1.)): cv2.ellipse(m, o, r, a, 0, 360, v, -1, cv2.LINE_8, 3)
    def grass(p, R, n, x0, x1, tall, foot, warm=.4, lean=.35, dark=1.):
        """a stand that thins to nothing at both ends; the back blades first and darker"""
        for j in range(n):
            u = R.uniform(-1, 1); e = max(0, 1 - abs(u) ** 2.6) ** .7; x = (x0 + x1) / 2 + (x1 - x0) / 2 * u; h = tall * e * R.uniform(.45, 1.15); y = foot(x) + R.uniform(-.06, .04); f = j / n
            l = R.normal(lean, .28) * h; q = np.array([0, .35, .7, 1.]); xs = x + l * q ** 1.8; ys = y + h * (q - .16 * abs(l) / max(h, .01) * q ** 2)
            g = np.array([.115, .150, .045]) if R.random() > warm else np.array([.40, .31, .13]); g = g * (.35 + .75 * f) * R.uniform(.7, 1.25) * dark
            for i in range(3): p.line(xs[i:i + 2], ys[i:i + 2], .020 * (1 - .28 * i), g * (.62 + .30 * i), (R.normal(0, .35), .10 + .22 * i), .12 + .22 * i)
    def done(p, name, px, seed, stroke=.7):
        s = Sheet(p.s.w, p.s.h, px, p.s.low, seed); f = lambda m: cv2.resize(m, (s.W, s.H), interpolation=cv2.INTER_AREA); A = f(p.A); q = np.maximum(A, .02)[..., None]; C, M = f(p.C) / q, f(p.M) / q; ao = np.clip(.45 + .55 * sst(s.low + .05, s.low + .9, s.Y), 0, 1)
        return K.lay(s, name, A, M[..., 0], M[..., 1], ao, M[..., 2], np.full_like(A, .85), np.clip(C, 0, 1), blur(A, 3) * .2, stroke, seed, detail=1.25, relief=.8)
def gorse(px, name):
    p = Pad(Sheet(7.6, 2.7, px * 2, -.35, 5)); s = p.s; R = np.random.default_rng(12); foot = lambda x: -.22 + .10 * math.sin(x * 1.3) - .06 * (abs(x) / 3.4) ** 4
    p.grass(R, 700, -3.7, 3.6, .55, foot, .5, dark=.7)
    # the bush is a heap of sprays; each spray is a fan of green spines with its flowers toward the light
    tops = [(-2.55, .50, .55), (-1.75, .85, .70), (-.70, 1.30, .90), (.25, 1.62, .85), (1.10, 1.15, .80), (1.95, .92, .72), (2.75, .48, .50)]; sprays = []
    for cx, h, r in tops:
        for j in range(int(105 * r)):
            a = R.uniform(0, math.pi); q = math.sqrt(R.random()); x = cx + r * 1.12 * q * math.cos(a) + R.normal(0, .05); y = foot(x) + .08 + (h - foot(0) * 0) * q * math.sin(a); sprays.append((x, y, q, math.cos(a) * q, math.sin(a) * q, cx))
    sprays.sort(key=lambda t: t[2] * -1 + R.random() * .55)
    for x, y, q, dx, dy, cx in sprays:
        lit = np.clip(.22 + .62 * dy + .22 * dx * .4 + .25 * q * q, .10, 1.); ang = math.atan2(.55 + dy, dx * 1.1 + .12); big = R.uniform(.15, .30); bloom = R.random() < .30 + .45 * dy * q
        for i in range(26):
            b = ang + R.normal(0, .62); l = big * R.uniform(.5, 1.15); o = R.uniform(0, .5) * l; g = np.array([.060, .105, .042]) * R.uniform(.7, 1.4) + np.array([.055, .070, .012]) * lit * R.random()
            p.line([x + o * math.cos(b), x + l * math.cos(b)], [y + o * math.sin(b), y + l * math.sin(b)], .013, g * (.45 + 1.15 * lit), (.55 * math.cos(b) + .3 * dx, .45 * math.sin(b) + .2 * dy), .08 + .25 * lit * q)
        if bloom:
            for i in range(R.integers(5, 15)):
                b = ang + R.normal(0, .5); l = big * R.uniform(.35, 1.05); c = np.array([.86, .56, .045]) * R.uniform(.72, 1.1); c = c * (.40 + .72 * lit); c[1] *= R.uniform(.88, 1.08); r = R.uniform(.014, .027)
                p.dab(x + l * math.cos(b), y + l * math.sin(b), r * 1.35, r, R.uniform(0, 180), c * .62, (.3 * dx, -.2), .1); p.dab(x + l * math.cos(b), y + l * math.sin(b) + r * .35, r * 1.0, r * .75, R.uniform(0, 180), c, (.4 * dx + R.normal(0, .2), .35), .35)
    p.grass(R, 620, -3.6, 3.5, .42, lambda x: foot(x) - .04, .55)
    return p.done(name, px, 5)
def thrift(px, name):
    p = Pad(Sheet(6.4, 2.0, px * 2, -.45, 6)); s = p.s; R = np.random.default_rng(8); foot = lambda x: -.30 + .05 * math.sin(x * 2.1) - .10 * (abs(x) / 3) ** 3
    p.grass(R, 520, -3., 3., .75, foot, .6, .5, .7); mounds = [(-2.05, .30, .62), (-1.15, .52, .80), (-.10, .42, .75), (.85, .60, .85), (1.95, .34, .72)]; heads = []
    for cx, h, r in sorted(mounds, key=lambda m: -m[1]):
        for j in range(int(900 * r)):                                                      # the cushion: tight needles, all pointing out
            a = R.uniform(.02, math.pi - .02); q = R.random() ** .5; dx, dy = q * math.cos(a), q * math.sin(a); x = cx + r * dx; y = foot(cx) + h * dy; b = math.atan2(dy + .35, dx * .9 + .1) + R.normal(0, .3); l = R.uniform(.06, .13); lit = .28 + .75 * dy
            p.line([x, x + l * math.cos(b)], [y, y + l * math.sin(b)], .012, np.array([.105, .155, .060]) * lit * R.uniform(.7, 1.35), (.5 * dx + .3 * math.cos(b), .35 * dy + .2), .10 + .2 * dy)
        for j in range(int(26 * r)):
            u = R.normal(0, .45); x = cx + r * np.clip(u, -.95, .95); y = foot(cx) + h * math.sqrt(max(0, 1 - np.clip(u, -.95, .95) ** 2)) * R.uniform(.55, .95); heads.append((x, y, R.uniform(.28, .74)))
    R.shuffle(heads)
    for x, y, l in heads:
        le = R.normal(.34, .13) * l; q = np.linspace(0, 1, 5); xs = x + le * q ** 1.6; ys = y + l * q; far = R.random(); p.line(xs, ys, .011, np.array([.21, .17, .085]) * (.6 + .6 * far), (.3, .1), .3); hx, hy = xs[-1], ys[-1]; r = R.uniform(.055, .088); tone = np.array([.70, .235, .34]) * (.62 + .45 * far)
        p.dab(hx, hy - r * .5, r * .7, r * .45, 0, np.array([.23, .15, .10]), (0, -.3), .2)
        for i in range(46):                                                               # a ball of small petals, light on top
            a = R.uniform(0, 2 * math.pi); q = math.sqrt(R.random()); dx, dy = q * math.cos(a), q * math.sin(a) * .85; c = tone * (.66 + .42 * dy + .16 * R.random()); c = c + np.array([.12, .12, .12]) * max(0, dy) * R.random(); p.dab(hx + r * dx, hy + r * dy, r * .24, r * .15, math.degrees(a), c, (.6 * dx, .5 * dy + .15), .35 + .3 * max(0, dy))
    p.grass(R, 420, -2.95, 2.9, .34, lambda x: foot(x) - .06, .55)
    return p.done(name, px, 6)
CARDS = {"coast/gorse": (gorse, 1024), "coast/thrift": (thrift, 896)}
if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q[0] != "-"]; dr = "--draft" in sys.argv
    for n in a or CARDS: fn, px = CARDS[n]; fn(px * (.6 if dr else 1), n)
