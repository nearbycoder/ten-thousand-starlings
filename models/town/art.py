#!/usr/bin/env python3
"""art.py OUTDIR : paints what stands behind the glass and over the doors of the town.
OUTDIR/rooms, shops, signs, stain hold one albedo.png each; the film loads them (90_tail.inc). Colours are linear inside, sRGB on disk.
rooms 2048x1536, 4 x 2 upstairs windows. shops 2048x2560, 2 x 5 interiors. signs 2048x2048, 2 x 16 boards (top half), pictures below.
stain 1280x640, 5 lancets of church glass."""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
here = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(here, "../../unity/Assets/Resources/Fonts")
out = sys.argv[1]; R = np.random.default_rng(5)
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055)
def noise(h, w, sx, sy, o=3):
    q = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(o): q += a * cv2.resize(R.uniform(0, 1, (max(2, int(h / sy * 2 ** i) + 2), max(2, int(w / sx * 2 ** i) + 2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
    return q / t
def curve(p, n=10, closed=True):
    p = np.asarray(p, np.float32); m = len(p); o = []
    for i in range(m if closed else m - 1):
        g = lambda j: p[j % m] if closed else p[min(max(j, 0), m - 1)]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: o.append(p[-1])
    return np.array(o)
class Cv:
    """A picture with a light above it: every shape is rounded by its own edge."""
    def __init__(s, w, h, ss=2): s.w, s.h, s.k = w, h, ss; s.a = np.zeros((h * ss, w * ss, 3), np.float32)
    def roi(s, x0, y0, x1, y1, pad): k = s.k; return max(0, int(x0 * k) - pad), max(0, int(y0 * k) - pad), min(s.w * k, int(x1 * k) + pad + 1), min(s.h * k, int(y1 * k) + pad + 1)
    def lay(s, m, box, col, form=.35, r=6, soft=0, alpha=1., grain=.12, light=(-.35, -1.)):
        x0, y0, x1, y1 = box
        if soft: m = cv2.GaussianBlur(m, (0, 0), soft * s.k)
        c = np.asarray(col, np.float32)
        if form:
            b = cv2.GaussianBlur(m, (0, 0), r * s.k * .5); gx = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3); q = np.sqrt(gx * gx + gy * gy).max() + 1e-5
            sh = 1 - form * (gx * light[0] + gy * light[1]) / q * -1.4 - form * .25
        else: sh = np.ones_like(m)
        if grain and min(m.shape) > 6: sh = sh * (1 - grain * .5 + grain * noise(*m.shape, 26, 9, 2))
        c = c[None, None] * sh[..., None] if c.ndim == 1 else c * sh[..., None]
        A = (m * alpha)[..., None]; d = s.a[y0:y1, x0:x1]; d[:] = d * (1 - A) + np.maximum(c, 0) * A
    def poly(s, p, col, **k):
        p = np.asarray(p, np.float32); pad = int((k.get("r", 6) + 3 * k.get("soft", 0)) * s.k) + 2; b = s.roi(p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max(), pad)
        if b[2] <= b[0] or b[3] <= b[1]: return
        m = np.zeros((b[3] - b[1], b[2] - b[0]), np.uint8); cv2.fillPoly(m, [np.round((p * s.k - (b[0], b[1])) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); s.lay(m.astype(np.float32) / 255, b, col, **k)
    def blob(s, p, col, **k): s.poly(curve(p), col, **k)
    def rect(s, x0, y0, x1, y1, col, **k): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, **k)
    def ell(s, x, y, rx, ry, col, ang=0, **k):
        t = np.linspace(0, 2 * math.pi, 40, endpoint=False); a = math.radians(ang); X, Y = rx * np.cos(t), ry * np.sin(t); s.poly(np.stack([x + X * math.cos(a) - Y * math.sin(a), y + X * math.sin(a) + Y * math.cos(a)], 1), col, **k)
    def line(s, p, w, col, **k):
        p = np.asarray(p, np.float32); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1); w = np.broadcast_to(np.asarray(w, np.float32), (len(p),))[:, None] / 2; s.poly(np.concatenate([p + n * w, (p - n * w)[::-1]]), col, **{**dict(form=.25, r=3), **k})
    def wall(s, near, away, lamps, r=.5):
        H, W = s.a.shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32) / (s.h * s.k); q = 0
        for lx, ly in lamps: q = q + 1 / (1 + ((x - lx * s.w / s.h) ** 2 + (y - ly) ** 2) / (r * r))
        q = np.clip(q, 0, 1.15)[..., None]; s.a[:] = (np.array(away, np.float32) * (1 - q) + np.array(near, np.float32) * q) * (.9 + .2 * noise(H, W, 90, 60))[..., None]
    def light(s, lamps, r=.5, floor=.35, gain=1.):
        H, W = s.a.shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32) / (s.h * s.k); q = 0
        for lx, ly in lamps: q = q + 1 / (1 + ((x - lx * s.w / s.h) ** 2 + (y - ly) ** 2) / (r * r))
        s.a *= (floor + (1 - floor) * np.clip(q, 0, 1.3) * gain)[..., None]
    def glow(s, x, y, r, col): H, W = s.a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / s.k; q = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r)); s.a += q[..., None] * np.array(col, np.float32)
    def text(s, t, x, y, h, col, font="Spectral-SemiBold.ttf", anchor="ls", track=0., shade=None, drop=0, grad=.35, width=None):
        k = s.k; f = ImageFont.truetype(font if "/" in font else os.path.join(FONTS, font), int(h * k)); tw = sum(f.getlength(c) for c in t) + track * h * k * (len(t) - 1); W = int(tw) + 8; Hh = int(h * k * 1.7)
        im = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(im); X = 2.
        for c in t: d.text((X, h * k * 1.25), c, font=f, fill=255, anchor="ls"); X += f.getlength(c) + track * h * k
        m = np.asarray(im, np.float32) / 255; 
        if width: m = cv2.resize(m, (max(4, int(width * k)), Hh), interpolation=cv2.INTER_AREA if width * k < W else cv2.INTER_CUBIC)
        W = m.shape[1]; x0 = int(x * k - {"l": 0, "m": W / 2, "r": W}[anchor[0]]); y0 = int(y * k - h * k * 1.25)
        def put(m, x0, y0, c):
            a0, b0 = max(0, -x0), max(0, -y0); a1, b1 = min(m.shape[1], s.w * k - x0), min(m.shape[0], s.h * k - y0)
            if a1 <= a0 or b1 <= b0: return
            D = s.a[y0 + b0:y0 + b1, x0 + a0:x0 + a1]; q = m[b0:b1, a0:a1, None]; c = np.asarray(c, np.float32); D[:] = D * (1 - q) + (c if c.ndim == 1 else c[b0:b1, a0:a1]) * q
        if shade is not None:
            for i in range(1, int(drop * k) + 1): put(m, x0 + i, y0 + i, shade)
        g = np.linspace(1 + grad, 1 - grad, m.shape[0], dtype=np.float32)[:, None, None] * np.array(col, np.float32)[None, None]; put(m, x0, y0, np.broadcast_to(g, m.shape + (3,)))
    def done(s): return cv2.resize(s.a, (s.w, s.h), interpolation=cv2.INTER_AREA)
SKIN = (.60, .30, .17)
def person(c, x, y, s, coat, hair=(.10, .05, .03), arms="down", apron=None, hat=None, turn=0., skin=SKIN, scarf=None):
    """Head and shoulders to the hip. y is the crown, s the height of the head."""
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]; t = turn
    c.blob(P((-.20 + t * .1, .85), (-.24, 1.12), (-.62, 1.28), (-.98, 1.50), (-1.06, 2.2), (-.90, 3.2), (-.92, 4.6), (.92, 4.6), (.90, 3.2), (1.06, 2.2), (.98, 1.50), (.62, 1.28), (.24, 1.12), (.20 + t * .1, .85)), coat, r=.5 * s, form=.45)
    if apron: c.blob(P((-.42, 1.9), (.42, 1.9), (.62, 3.0), (.70, 4.6), (-.70, 4.6), (-.62, 3.0)), apron, r=.2 * s, form=.2); c.line(P((-.40, 1.95), (-.22, 1.2)), .10 * s, apron); c.line(P((.40, 1.95), (.22, 1.2)), .10 * s, apron)
    dk = [q * .72 for q in coat]
    for g in (-1, 1):
        if arms == "down": c.line(curve(P((g * .92, 1.62), (g * 1.10, 2.4), (g * 1.02, 3.2), (g * .80, 3.7)), 8, False), np.linspace(.50, .34, 25) * s, dk, form=.35, r=.2 * s); c.ell(x + g * .78 * s, y + 3.75 * s, .17 * s, .20 * s, skin)
        elif arms == "busy": c.line(curve(P((g * .92, 1.62), (g * 1.12, 2.4), (g * .86, 2.95), (g * .30, 2.80)), 8, False), np.linspace(.50, .32, 25) * s, dk, form=.35, r=.2 * s); c.ell(x + g * .26 * s, y + 2.78 * s, .17 * s, .15 * s, skin)
        elif arms == "mug": e = (g * .30, 1.95) if g > 0 else (g * .55, 3.0); c.line(curve(P((g * .92, 1.62), (g * 1.12, 2.5), (g * .80, 2.7), e), 8, False), np.linspace(.48, .30, 25) * s, dk, form=.35, r=.2 * s); c.ell(x + e[0] * s, y + e[1] * s, .16 * s, .15 * s, skin)
    c.poly(P((-.17 + t * .1, .7), (.17 + t * .1, .7), (.21, 1.22), (-.21, 1.22)), [q * .7 for q in skin], r=2)
    if scarf: c.blob(P((-.36, 1.02), (0, .96), (.36, 1.02), (.40, 1.26), (0, 1.36), (-.40, 1.26)), scarf, r=.1 * s)
    h = lambda *q: [(x + (a + t * .12) * s, y + b * s) for a, b in q]
    c.blob(h((0, .03), (.30, .14), (.375, .45), (.30, .78), (.10, .99), (-.10, .99), (-.30, .78), (-.375, .45), (-.30, .14)), skin, r=.35 * s, form=.4)
    c.blob(h((0, -.05), (.33, .06), (.42, .40), (.36, .62), (.31 + t * .1, .36), (.14 + t * .2, .24), (-.20 + t * .2, .26), (-.31 + t * .1, .38), (-.36, .62), (-.42, .40), (-.33, .06)), hair, r=.2 * s, form=.4)
    c.line(h((-.17 + t * .15, .50), (-.05 + t * .15, .50)), .05 * s, [q * .35 for q in skin], form=0); c.line(h((.07 + t * .15, .50), (.19 + t * .15, .50)), .05 * s, [q * .35 for q in skin], form=0); c.line(h((.01 + t * .22, .52), (.03 + t * .26, .68)), .05 * s, [q * .62 for q in skin], form=0)
    if hat == "paper": c.blob(h((-.38, .16), (-.36, -.22), (0, -.28), (.36, -.22), (.38, .16), (0, .20)), (.80, .74, .60), r=.1 * s)
    elif hat == "cap": c.blob(h((-.42, .18), (-.38, -.06), (0, -.16), (.40, -.02), (.62, .20), (.30, .22), (0, .20)), [q * .8 for q in coat], r=.12 * s)
    elif hat == "bun": c.ell(x, y - .12 * s, .19 * s, .17 * s, hair)
def drape(c, x0, x1, y0, y1, col, folds, seed=0., sheer=0.):
    k = c.k; X0, X1, Y0, Y1 = [int(q * k) for q in (x0, x1, y0, y1)]; X0 = max(0, X0); X1 = min(c.w * k, X1); h, w = Y1 - Y0, X1 - X0; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u /= max(w, 1); v /= max(h, 1)
    wob = cv2.resize(np.random.default_rng(int(seed * 7 + 3)).uniform(-1, 1, (4, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); f = .5 + .5 * np.sin(u * folds * 6.283 + 1.1 * wob + seed); g = (.34 + .80 * f ** 1.6) * (1.12 - .40 * v) * (1 - .35 * np.exp(-v * 18)); A = 1 - sheer * (1 - .5 * f)
    d = c.a[Y0:Y1, X0:X1]; q = g[..., None] * np.array(col, np.float32); A = A[..., None] if sheer else 1.; d[:] = d * (1 - A) + q * A
def frame(c, x0, y0, x1, y1, col=(.42, .34, .2)):
    c.rect(x0 - 5, y0 - 5, x1 + 5, y1 + 5, (.16, .07, .025), r=3); c.rect(x0, y0, x1, y1, col, form=.1, r=4); c.blob([(x0 + 3, y1 - 4), (x0 + .35 * (x1 - x0), y0 + .5 * (y1 - y0)), (x0 + .7 * (x1 - x0), y0 + .7 * (y1 - y0)), (x1 - 3, y1 - 4)], [q * .45 for q in col], r=3)
def paper(c, col, step=26):
    """wallpaper: a small repeating sprig"""
    for j in range(int(c.h / step) + 1):
        for i in range(int(c.w / step) + 1): x, y = i * step + (step / 2 if j % 2 else 0), j * step; c.ell(x, y, 3.4, 5, col, 20, form=0, grain=0, alpha=.5); c.ell(x + 4, y + 5, 3, 2, col, 0, form=0, grain=0, alpha=.4)
def shade_lamp(c, x, y, w, h, col=(1., .84, .48)): c.poly([(x - w * .32, y), (x + w * .32, y), (x + w * .5, y + h), (x - w * .5, y + h)], col, form=.12, r=5); c.line([(x - w * .5, y + h), (x + w * .5, y + h)], 3, (.6, .3, .1))
def rooms():
    A = np.zeros((1536, 2048, 3), np.float32); W, H = 256, 384; ink = (.050, .022, .012)
    def put(i, c): x, y = i % 4 * 512, i // 4 * 768; A[y:y + 768, x:x + 512] = np.clip(c.a, 0, 1.0)
    c = Cv(W, H); c.wall((1., .62, .24), (.30, .115, .035), [(.60, .60)], .40); paper(c, (.62, .30, .09)); frame(c, 92, 74, 128, 122); frame(c, 146, 60, 172, 96, (.30, .32, .26)); c.rect(96, 312, 214, 330, (.20, .085, .03)); c.rect(104, 330, 112, 384, ink); c.rect(198, 330, 206, 384, ink)
    c.line([(158, 312), (158, 262)], 7, (.46, .26, .08)); c.ell(158, 310, 17, 6, (.40, .22, .07)); shade_lamp(c, 158, 206, 74, 56); c.blob([(112, 312), (108, 290), (120, 282), (132, 290), (128, 312)], (.12, .22, .26)); [c.ell(120 + a, 268 - b, 8, 7, (.66, .14, .08)) for a, b in ((-10, 0), (2, 8), (12, -2), (-2, -8))]
    c.glow(158, 236, 60, (.34, .20, .06)); drape(c, 0, 58, 0, 384, (.52, .15, .06), 3, 1); drape(c, 204, 256, 0, 384, (.52, .15, .06), 3, 2); c.line([(0, 8), (256, 8)], 9, (.20, .09, .03)); put(0, c)
    c = Cv(W, H); drape(c, 0, 129, 0, 384, (1., .50, .13), 5, 3); drape(c, 127, 256, 0, 384, (1., .53, .15), 5, 4.2); H2 = c.a.shape[0]; yy, xx = np.mgrid[0:H2, 0:c.a.shape[1]].astype(np.float32) / c.k; c.a *= (.42 + .85 * np.exp(-(((xx - 150) / 110) ** 2 + ((yy - 190) / 130) ** 2)))[..., None]; c.poly([(126, 0), (129, 0), (132, 384), (124, 384)], (1., .84, .50), form=0); person(c, 196, 214, 44, (.40, .17, .04), (.34, .15, .04), skin=(.42, .18, .045)); c.a = cv2.addWeighted(c.a, 1, cv2.GaussianBlur(c.a, (0, 0), 8), 0, 0); m = c.a.copy(); drape(c, 129, 256, 0, 384, (1., .53, .15), 5, 4.2); c.a = c.a * .62 + m * .38; put(1, c)
    c = Cv(W, H); c.wall((1., .74, .36), (.40, .18, .055), [(.42, .2)], .5); c.line([(108, 0), (108, 52)], 3, ink); c.poly([(96, 50), (120, 50), (142, 80), (74, 80)], (.16, .22, .14)); c.ell(108, 84, 13, 9, (1., .95, .75), form=0); c.glow(108, 92, 60, (.3, .2, .07)); c.rect(160, 70, 236, 176, (.26, .12, .045)); [c.rect(166 + 11 * i, 82 + (i * 7) % 9, 175 + 11 * i, 116, [(.5, .08, .04), (.10, .18, .24), (.6, .42, .14), (.09, .2, .09)][i % 4], r=2) for i in range(6)]; [c.ell(174 + 16 * i, 154, 6, 12, (.7, .6, .44)) for i in range(4)]
    drape(c, 0, 256, 188, 384, (.86, .60, .32), 12, 5, .38); [c.line([(0, 188 + 2), (256, 190)], 4, (.45, .26, .08))]; c.poly([(176, 334), (222, 334), (216, 372), (182, 372)], (.42, .13, .05))
    for i in range(16): a = -2.9 + .175 * i + R.uniform(-.1, .1); l = R.uniform(44, 84); q = curve([(199, 336), (199 + l * .5 * math.cos(a), 336 + l * .62 * math.sin(a)), (199 + l * math.cos(a), 336 + l * .85 * math.sin(a) + 8)], 6, False); c.line(q, np.linspace(3, 1.5, len(q)), (.05, .09, .02)); c.ell(*q[-1], 11, 8, (.075, .15, .035), math.degrees(a), r=4); c.ell(*q[len(q) // 2], 9, 6, (.06, .12, .03), math.degrees(a) + 60, r=4)
    [c.ell(199 + a, 262 + b, 8, 7, (.80, .09, .05)) for a, b in ((-30, 6), (-22, -4), (24, 2), (32, 12), (4, -12))]; put(2, c)
    c = Cv(W, H); c.wall((1., .66, .28), (.34, .14, .04), [(.24, .30)], .48); paper(c, (.66, .34, .11), 30); shade_lamp(c, 62, 96, 60, 40); c.line([(62, 136), (62, 384)], 5, ink); c.glow(62, 118, 60, (.3, .18, .06)); frame(c, 176, 90, 212, 136); person(c, 140, 152, 60, (.10, .050, .045), (.055, .026, .014), "mug", skin=(.36, .16, .07), turn=-.6, scarf=(.30, .06, .03)); c.rect(150, 262, 172, 284, (.74, .62, .40), r=4); drape(c, 0, 40, 0, 384, (.25, .24, .11), 2.5, 6); drape(c, 214, 256, 0, 384, (.25, .24, .11), 3, 7); put(3, c)
    c = Cv(W, H); c.wall((1., .62, .25), (.32, .125, .038), [(.3, .3)], .42); frame(c, 28, 60, 74, 100); c.rect(16, 250, 84, 384, (.24, .10, .035)); c.blob([(24, 384), (30, 300), (50, 286), (70, 300), (76, 384)], (.70, .22, .04)); c.glow(50, 340, 40, (.6, .22, .04)); [c.rect(20 + 15 * i, 226 + (i % 3) * 4, 31 + 15 * i, 249, (.62, .54, .40), r=2) for i in range(4)]
    for j in range(15):
        q = j / 14; y = 112 + 220 * q; w = 9 + 76 * q
        for g in (-1, 1):
            for m in range(4): e = w * (1 - .22 * m); c.line(curve([(162, y - 14), (162 + g * e * .55, y - 3), (162 + g * e, y + 13 - 3 * m)], 6, False), np.linspace(13, 3, 13), np.array((.022, .070, .022)) * R.uniform(.6, 1.7), r=4)
    for i in range(46): q = R.uniform(0, 1); w = (10 + 72 * q) * R.uniform(-1, 1); k = [(1., .10, .04), (.16, .45, 1.), (1., .78, .25), (.22, .9, .22)][i % 4]; X, Y = 162 + w, 116 + 214 * q; c.ell(X, Y, 3.4, 3.8, k, form=0, grain=0); c.glow(X, Y, 8, [.30 * v for v in k])
    c.rect(154, 332, 170, 352, ink); c.blob([(140, 384), (138, 350), (186, 350), (184, 384)], (.42, .10, .05)); c.ell(162, 100, 9, 9, (1., .86, .4), form=0); c.glow(162, 100, 16, (.5, .36, .1)); put(4, c)
    c = Cv(W, H); drape(c, 0, 130, 0, 384, (.92, .20, .065), 6, 8); drape(c, 126, 256, 0, 384, (.95, .23, .075), 6, 9.1); yy, xx = np.mgrid[0:768, 0:512].astype(np.float32) / 2; c.a *= (.36 + .95 * np.exp(-(((xx - 96) / 100) ** 2 + ((yy - 150) / 120) ** 2)))[..., None]; c.poly([(124, 0), (131, 0), (129, 384), (127, 384)], (1., .72, .34), form=0); put(5, c)
    c = Cv(W, H); c.wall((1., .78, .42), (.36, .16, .048), [(.5, .33)], .40); paper(c, (.70, .42, .16), 34); frame(c, 22, 128, 62, 184); frame(c, 196, 150, 228, 188, (.24, .32, .34)); c.rect(14, 220, 92, 384, (.20, .085, .03))
    for r in range(3): [c.rect(20 + 9 * i, 232 + 50 * r + (i * 5) % 11, 27 + 9 * i, 268 + 50 * r, [(.46, .06, .04), (.08, .15, .24), (.62, .42, .15), (.07, .18, .08), (.7, .6, .4)][(i + r) % 5], r=1.5) for i in range(7)]; c.rect(16, 268 + 50 * r, 90, 272 + 50 * r, (.32, .15, .05), r=1)
    c.line([(136, 0), (136, 98)], 3, ink); c.poly([(118, 96), (154, 96), (176, 128), (96, 128)], (.52, .12, .05)); c.ell(136, 131, 16, 9, (1., .95, .74), form=0); c.glow(136, 142, 64, (.34, .24, .09)); c.blob([(120, 384), (116, 300), (124, 258), (160, 244), (204, 256), (216, 300), (214, 384)], (.15, .20, .11), r=14, form=.5); c.blob([(204, 384), (200, 318), (220, 304), (236, 320), (236, 384)], (.12, .16, .09), r=10); person(c, 162, 214, 42, (.34, .12, .07), (.42, .40, .36), turn=.3); c.blob([(120, 384), (122, 330), (160, 322), (204, 330), (206, 384)], (.13, .17, .095), r=12); put(6, c)
    c = Cv(W, H); c.wall((.30, .46, .68), (.040, .042, .075), [(.24, .66)], .30); c.rect(24, 222, 104, 284, (.03, .03, .035)); c.rect(31, 229, 97, 276, (.62, .84, 1.), form=0); c.blob([(31, 276), (40, 256), (56, 262), (70, 248), (97, 260), (97, 276)], (.12, .28, .30), form=0); c.ell(78, 240, 6, 6, (1., .95, .8), form=0); c.glow(64, 252, 70, (.10, .17, .26)); c.rect(14, 284, 114, 300, (.05, .035, .04)); person(c, 176, 226, 48, (.040, .040, .06), (.028, .025, .035), skin=(.12, .13, .18), turn=-.6); c.blob([(126, 384), (122, 316), (150, 292), (206, 292), (232, 318), (230, 384)], (.045, .032, .045), r=16, form=.5); drape(c, 0, 26, 0, 384, (.13, .09, .11), 2, 11); drape(c, 214, 256, 0, 384, (.13, .09, .11), 3, 12); put(7, c)
    return A
def shelf(c, x0, x1, y, col): c.rect(x0, y, x1, y + 8, col, r=2); c.rect(x0, y + 8, x1, y + 16, [q * .3 for q in col], form=0, alpha=.7)
def pendant(c, x, y, w=54, col=(.10, .13, .10)): c.line([(x, 0), (x, y)], 3, (.04, .02, .012)); c.poly([(x - w * .18, y), (x + w * .18, y), (x + w * .5, y + w * .42), (x - w * .5, y + w * .42)], col, r=4); c.ell(x, y + w * .44, w * .30, w * .13, (1., .96, .78), form=0); c.glow(x, y + w * .5, w * .9, (.30, .20, .08))
def shops():
    A = np.zeros((2560, 2048, 3), np.float32); W, H = 1024, 512; ink = (.045, .020, .011)
    def put(i, c): A[i // 2 * 512:i // 2 * 512 + 512, i % 2 * 1024:i % 2 * 1024 + 1024] = np.clip(c.done(), 0, 1)
    L = [(.18, .16), (.5, .16), (.82, .16)]
    # 0 chip shop
    c = Cv(W, H); c.wall((1., .90, .64), (.50, .33, .15), L, .55)
    for j in range(8):
        for i in range(27): x, y = i * 40 - (20 if j % 2 else 0), j * 34; g = R.uniform(.86, 1.06); c.rect(x + 1.5, y + 1.5, x + 38.5, y + 32.5, np.array((.98, .88, .62)) * g if j != 5 else np.array((.50, .055, .03)) * g, form=.10, r=2, grain=0, alpha=.55)
    c.rect(60, 44, 400, 214, (.10, .045, .02), r=5); c.rect(70, 54, 390, 204, (.030, .034, .030), form=0)
    for i, (n, p) in enumerate((("COD & CHIPS", "3.40"), ("HADDOCK", "3.80"), ("PIE & PEAS", "2.10"), ("SCRAPS", "free"))): c.text(n, 86, 88 + 34 * i, 27, (.95, .88, .70), track=.03); c.text(p, 376, 88 + 34 * i, 27, (1., .62, .26), anchor="rs")
    c.rect(440, 176, 1024, 350, (.40, .36, .30), r=8, form=.3); c.rect(440, 168, 1024, 182, (.92, .86, .70), r=4)
    for i in range(5):
        x = 462 + 112 * i; c.rect(x, 200, x + 98, 292, (1., .62, .20), form=.05); c.glow(x + 49, 214, 40, (.2, .12, .03))
        for r in range(2):
            c.rect(x, 242 + 44 * r, x + 98, 246 + 44 * r, (.55, .48, .38), r=1)
            for m in range(4):
                X, Y = x + 14 + 23 * m, 234 + 44 * r
                if (i + r) % 3 == 0: c.blob([(X - 13, Y), (X - 4, Y - 9), (X + 9, Y - 7), (X + 15, Y - 12), (X + 13, Y + 3), (X, Y + 6)], (.72, .36, .08), r=3)
                elif (i + r) % 3 == 1: c.ell(X, Y - 2, 11, 7, (.62, .30, .07), r=3)
                else: [c.line([(X - 9 + 5 * q, Y + 4), (X - 12 + 6 * q + R.uniform(-3, 3), Y - 12)], 4, (.92, .66, .20), r=1.5) for q in range(4)]
        c.rect(x - 4, 196, x + 102, 201, (.75, .70, .60), r=1)
    for x, s, k, h in ((250, 58, (.82, .78, .66), (.07, .035, .02)), (640, 60, (.84, .80, .68), (.26, .10, .03)), (880, 56, (.80, .76, .64), (.05, .03, .02))): person(c, x, 164 + (60 - s), s, k, h, "busy", hat="paper", turn=.3 if x < 600 else -.4, apron=(.34, .055, .035))
    c.rect(0, 388, 1024, 512, (.46, .070, .040), r=8, form=.15); [c.rect(20 + 170 * i, 412, 172 + 170 * i, 500, (.36, .050, .028), r=5) for i in range(6)]; c.rect(0, 374, 1024, 392, (.96, .84, .58), r=5)
    for x in (60, 92): c.rect(x, 330, x + 22, 376, (.52, .30, .10), r=5); c.rect(x + 6, 316, x + 16, 332, (.5, .06, .03), r=3)
    c.rect(400, 312, 452, 376, (.62, .56, .30), r=9); [c.ell(411 + 14 * (i % 3), 330 + 15 * (i // 3), 8, 6, (.94, .86, .62)) for i in range(9)]; c.rect(396, 304, 456, 315, (.52, .10, .05), r=3); c.blob([(730, 376), (726, 340), (760, 332), (800, 338), (798, 376)], (.90, .84, .68), r=6); [c.line([(740 + 6 * i, 342), (736 + 7 * i + R.uniform(-4, 4), 318 + R.uniform(-5, 8))], 5, (.94, .68, .20), r=2) for i in range(9)]
    c.light(L, .42, .26, .80); [pendant(c, 1024 * q, 34, 66, (.70, .66, .56)) for q, _ in L]; put(0, c)
    # 1 ironmonger
    c = Cv(W, H); c.wall((1., .62, .24), (.24, .095, .028), [(.24, .24), (.66, .2)], .55); [shelf(c, 0, 1024, y, (.24, .10, .035)) for y in (150, 236, 322)]
    x = 14
    while x < 1000:
        for r, y in enumerate((150, 236, 322)):
            k = R.integers(0, 6); w = R.uniform(20, 34); h = R.uniform(30, 58); g = R.uniform(.75, 1.25); C = [(.52, .075, .03), (.08, .17, .10), (.66, .44, .14), (.32, .30, .28), (.09, .14, .24), (.60, .54, .42)][R.integers(0, 6)]; C = np.array(C) * g
            if 520 < x < 660 and r == 2: continue
            if k < 3: c.rect(x, y - h, x + w, y, C, r=6, form=.45); c.rect(x + 2, y - h * .68, x + w - 2, y - h * .30, (.70, .60, .40), r=2)
            elif k == 3: c.ell(x + 15, y - 15, 16, 14, C * .8, r=8); c.line(curve([(x + 2, y - 22), (x + 15, y - 44), (x + 28, y - 22)], 6, False), 3, (.16, .14, .12)); c.line([(x + 28, y - 18), (x + 38, y - 30)], 5, C * .7)
            elif k == 4: c.poly([(x, y - 34), (x + 32, y - 34), (x + 26, y), (x + 6, y)], (.40, .39, .37), r=8); c.line([(x - 1, y - 34), (x + 33, y - 34)], 4, (.55, .53, .50))
            else: c.rect(x + 8, y - 36, x + 22, y - 8, (1., .66, .24), form=0); c.rect(x + 5, y - 9, x + 25, y, (.10, .16, .12), r=3); c.rect(x + 8, y - 46, x + 22, y - 36, (.10, .16, .12), r=3)
        x += R.uniform(38, 50)
    for i in range(18):
        x = 28 + 57 * i; l = 30 + R.uniform(0, 34); k = i % 6; c.line([(x, 0), (x, l)], 2, ink)
        if k == 0: c.poly([(x - 5, l), (x + 5, l), (x + 26, l + 62), (x - 4, l + 66)], (.48, .46, .43), r=5); c.rect(x - 9, l - 14, x + 9, l + 4, (.36, .17, .06), r=4)
        elif k == 1: [c.ell(x, l + 24, 23 - 5 * q, 23 - 5 * q, [(.46, .30, .13), (.30, .18, .07)][q % 2], r=3) for q in range(4)]
        elif k == 2: c.poly([(x - 19, l + 4), (x + 19, l + 4), (x + 14, l + 40), (x - 14, l + 40)], (.42, .41, .39), r=8); c.line(curve([(x - 18, l + 5), (x, l - 14), (x + 18, l + 5)], 6, False), 2.4, (.2, .19, .18))
        elif k == 3: c.line([(x, l), (x, l + 70)], 5, (.38, .20, .07)); c.poly([(x - 16, l + 66), (x + 16, l + 66), (x + 13, l + 96), (x, l + 104), (x - 13, l + 96)], (.40, .39, .38), r=6)
        elif k == 4: c.ell(x, l + 20, 21, 20, (.075, .070, .075), r=8); c.line([(x, l + 38), (x, l + 78)], 7, (.07, .065, .07))
        else: c.line([(x - 10, l), (x + 12, l + 60)], 6, (.42, .41, .39)); c.line([(x + 10, l), (x - 12, l + 60)], 6, (.36, .35, .34)); c.ell(x + 15, l + 68, 9, 11, (.5, .07, .03)); c.ell(x - 15, l + 68, 9, 11, (.5, .07, .03))
    person(c, 588, 206, 58, (.30, .20, .10), (.36, .34, .30), "busy", turn=-.4, hat="cap"); c.rect(0, 404, 1024, 512, (.20, .085, .032), r=6, form=.2); [c.rect(12 + 92 * i, 424 + 42 * j, 96 + 92 * i, 460 + 42 * j, (.27, .12, .045), r=5) or c.ell(54 + 92 * i, 442 + 42 * j, 5, 5, (.75, .5, .17), r=2) for i in range(11) for j in range(2)]; c.rect(0, 392, 1024, 408, (.42, .21, .08), r=4)
    c.rect(700, 334, 770, 394, (.16, .12, .09), r=8); c.rect(712, 318, 758, 336, (.72, .62, .40), r=3); [c.ell(716 + 12 * (i % 4), 354 + 12 * (i // 4), 4, 4, (.82, .74, .56), r=2) for i in range(12)]; c.rect(280, 352, 300, 394, (.8, .7, .5), r=3); c.light([(.24, .24), (.66, .2)], .46, .22, .95); pendant(c, 246, 70, 78); pendant(c, 676, 58, 78); put(1, c)
    # 2 wool
    c = Cv(W, H); c.wall((1., .80, .48), (.44, .22, .085), L, .6); c.rect(0, 0, 1024, 410, (.20, .090, .035), form=0, alpha=.85)
    K = [(.72, .06, .05), (.95, .52, .07), (.09, .25, .50), (.82, .72, .52), (.07, .29, .19), (.54, .13, .28), (.33, .15, .42), (.10, .38, .42), (.90, .36, .22), (.46, .44, .40)]
    for j in range(5):
        for i in range(14):
            x, y = 12 + 72.5 * i, 14 + 79 * j; c.rect(x, y, x + 66, y + 70, (.13, .055, .022), r=8, form=.5, light=(.2, 1.)); q = K[(i * 3 + j * 7 + (i * j) % 3) % 10]
            for bx, by in ((13, 58), (33, 58), (53, 58), (23, 41), (43, 41), (33, 25)):
                if R.uniform() < .12: continue
                X, Y = x + bx, y + by; g = R.uniform(.8, 1.2); C = np.array(q) * g; c.ell(X, Y, 11.5, 10.5, C, r=5, form=.5, grain=0); a = R.uniform(0, 3); [c.line(curve([(X + 10 * math.cos(a + 2.4 + w), Y + 9 * math.sin(a + 2.4 + w)), (X + w * 6 * math.sin(a), Y - w * 6 * math.cos(a)), (X + 10 * math.cos(a - w), Y + 9 * math.sin(a - w))], 5, False), 1.5, C * 1.8, form=0, grain=0) for w in (-.7, 0, .7)]
    c.rect(0, 420, 1024, 512, (.38, .18, .07), r=6, form=.2); c.rect(0, 410, 1024, 424, (.62, .34, .13), r=4); person(c, 806, 192, 58, (.16, .22, .30), (.55, .52, .47), "busy", hat="bun", turn=-.3, scarf=(.62, .16, .10)); c.line([(778, 352), (838, 300)], 4, (.8, .72, .5)); c.line([(836, 352), (776, 306)], 4, (.8, .72, .5)); c.blob([(780, 350), (782, 384), (812, 398), (840, 384), (836, 350)], (.62, .10, .07), r=8)
    for i, (x, a, b) in enumerate(((150, (.90, .50, .08), (.95, .86, .62)), (392, (.10, .26, .46), (.90, .82, .62)), (620, (.60, .085, .06), (.95, .80, .50)))):
        P = lambda *q: [(x + u, 286 + v) for u, v in q]; c.line([(x, 268), (x, 300)], 9, (.20, .09, .03)); c.ell(x, 262, 12, 11, (.24, .11, .04)); c.blob(P((-22, 6), (22, 6), (58, 22), (64, 60), (56, 142), (-56, 142), (-64, 60), (-58, 22)), a, r=16, form=.5)
        for g in (-1, 1): c.line(curve(P((g * 54, 28), (g * 78, 80), (g * 74, 136)), 8, False), np.linspace(32, 22, 17), np.array(a) * .82, r=9, form=.45)
        for r in range(3): c.line(curve(P((-60, 48 + 9 * r), (0, 55 + 9 * r), (60, 48 + 9 * r)), 8, False), 4, b if r != 1 else np.array(b) * .4, form=0)
        for q in range(9): X, Y = x - 48 + 12 * q, 286 + 84; c.poly([(X, Y - 6), (X + 5, Y), (X, Y + 6), (X - 5, Y)], b, form=0)
        c.line(P((-54, 136), (54, 136)), 8, np.array(a) * .7); c.ell(x, 294, 22, 8, np.array(a) * .6)
    c.light(L, .52, .30, .95); [pendant(c, 1024 * q, 22, 60) for q, _ in L]; put(2, c)
    # 3 bakery
    c = Cv(W, H); c.wall((1., .78, .40), (.42, .19, .055), L, .55); c.rect(690, 60, 1010, 330, (.30, .13, .05), r=8); c.rect(706, 76, 994, 200, (.055, .040, .035), form=.1); c.text("TODAY", 850, 108, 30, (.95, .88, .7), "LaBelleAurore.ttf", "ms"); [c.text(t, 850, 140 + 26 * i, 24, (.92, .84, .66), "LaBelleAurore.ttf", "ms") for i, t in enumerate(("cottage loaf", "parkin", "Eccles cakes"))]
    for r, y in enumerate((126, 220, 314)):
        shelf(c, 14, 676, y, (.42, .19, .07)); x = 34
        while x < 650:
            g = R.uniform(.75, 1.2); C = np.array((.68, .30, .075)) * g; k = (r + int(x) // 160) % 4
            if k == 0: c.blob([(x - 6, y), (x - 10, y - 22), (x + 6, y - 40), (x + 34, y - 40), (x + 48, y - 22), (x + 44, y)], C, r=11, form=.5); [c.line([(x + 6 + 11 * q, y - 34), (x + 12 + 11 * q, y - 22)], 3.4, C * 1.9, form=0) for q in range(3)]; x += 62
            elif k == 1: c.ell(x + 14, y - 14, 24, 15, C, r=9, form=.5); c.ell(x + 14, y - 34, 14, 10, C * 1.1, r=7, form=.5); x += 52
            elif k == 2: c.line(curve([(x + 2, y - 4), (x + 10, y - 40), (x + 20, y - 62)], 6, False), 13, C, r=5, form=.5); [c.line([(x + 4 + 4 * q, y - 16 - 12 * q), (x + 13 + 4 * q, y - 20 - 12 * q)], 2.6, C * 1.9, form=0) for q in range(4)]; x += 22
            else: c.ell(x + 10, y - 10, 15, 11, C * 1.15, r=6, form=.5); c.ell(x + 10, y - 26, 13, 9, C, r=6, form=.5); x += 32
    person(c, 830, 196, 60, (.86, .80, .66), (.22, .09, .03), "busy", hat="paper", turn=-.4); c.blob([(806, 372), (800, 346), (832, 336), (862, 348), (858, 372)], (.66, .30, .08), r=9)
    c.rect(0, 384, 1024, 512, (.66, .48, .26), r=6, form=.15); c.rect(0, 372, 1024, 388, (.90, .76, .48), r=4)
    for i in range(5):
        x = 90 + 150 * i; c.line([(x, 452), (x, 420)], 8, (.9, .86, .76)); c.ell(x, 454, 24, 5, (.86, .82, .72)); c.ell(x, 418, 58, 7, (1., .96, .86), r=3); K1 = [(.92, .60, .50), (.98, .90, .70), (.26, .085, .035), (.95, .80, .36), (.86, .78, .66)][i]
        c.rect(x - 40, 366, x + 40, 416, K1, r=9, form=.35); c.ell(x, 366, 40, 8, np.array(K1) * 1.2, r=3); [c.ell(x - 34 + 13.5 * q, 362, 6, 5, (1., .95, .86), r=2) for q in range(6)]; [c.ell(x - 22 + 15 * q, 355, 5, 5, (.72, .03, .02), r=2) for q in range(4)]
    for i in range(9): c.ell(836 + 22 * (i % 5) + 11 * (i // 5), 440 - 16 * (i // 5), 13, 9, np.array((.60, .27, .07)) * R.uniform(.8, 1.2), r=5, form=.5)
    c.light(L, .46, .26, .85); [pendant(c, 1024 * q, 20, 62, (.60, .16, .08)) for q, _ in L]; put(3, c)
    # 4 pub
    c = Cv(W, H); G = [(.12, .22), (.37, .2), (.63, .2), (.88, .22)]; c.wall((1., .58, .18), (.22, .055, .014), G, .45); c.rect(150, 40, 874, 330, (.17, .055, .018), r=8); c.rect(176, 62, 848, 316, (.62, .34, .11), form=.1); [c.rect(150 + 181 * i - 9, 34, 150 + 181 * i + 9, 334, (.24, .085, .028), r=5) for i in range(5)]
    for y in (170, 250, 322):
        c.rect(166, y, 858, y + 7, (.22, .075, .024), r=2); x = 184
        while x < 836:
            k = R.integers(0, 5); C = [(.05, .15, .035), (.62, .22, .025), (.96, .70, .30), (.22, .035, .02), (.80, .84, .74)][k]; h = R.uniform(44, 60); w = R.uniform(12, 17); c.blob([(x, y), (x, y - h * .55), (x + w * .34, y - h * .72), (x + w * .34, y - h), (x + w * .66, y - h), (x + w * .66, y - h * .72), (x + w, y - h * .55), (x + w, y)], C, r=5, form=.5, grain=0); c.rect(x + 1, y - h * .42, x + w - 1, y - h * .16, (.80, .68, .42), r=1, grain=0); x += w + R.uniform(4, 9)
    c.rect(0, 392, 1024, 512, (.18, .055, .020), r=6, form=.25); [c.rect(16 + 128 * i, 412, 130 + 128 * i, 504, (.24, .080, .028), r=7) for i in range(8)]; c.rect(0, 378, 1024, 396, (.50, .22, .075), r=5); c.line([(0, 470), (1024, 470)], 6, (.86, .52, .15))
    for i in range(4): x = 420 + 46 * i; c.rect(x - 7, 306, x + 7, 380, (.16, .05, .02), r=4); c.ell(x, 300, 8, 11, (.88, .82, .66), r=5); c.rect(x - 9, 344, x + 9, 352, (.92, .58, .18), r=3)
    person(c, 690, 172, 56, (.70, .66, .56), (.12, .055, .025), "busy", turn=-.5, apron=(.07, .10, .09)); person(c, 330, 176, 54, (.42, .08, .06), (.46, .24, .07), "busy", hat="bun", turn=.4)
    for x, s, k, h, a, t, q in ((60, 64, (.10, .13, .20), (.05, .03, .02), "mug", .6, None), (190, 60, (.22, .13, .06), (.40, .38, .34), "down", -.5, "cap"), (530, 62, (.12, .17, .11), (.09, .045, .02), "mug", .5, None), (842, 60, (.30, .075, .05), (.20, .08, .03), "mug", .5, None), (968, 64, (.15, .11, .15), (.06, .035, .02), "mug", -.6, None)): person(c, x, 228, s, k, h, a, turn=t, hat=q, skin=(.52, .24, .12)); a == "mug" and (c.rect(x + .14 * s, 228 + 1.62 * s, x + .48 * s, 228 + 2.12 * s, (.62, .30, .05), r=4), c.rect(x + .14 * s, 228 + 1.55 * s, x + .48 * s, 228 + 1.70 * s, (.92, .84, .66), r=2))
    c.light(G, .42, .22, .95); [c.line([(1024 * q, 0), (1024 * q, 44)], 4, (.5, .3, .1)) or c.ell(1024 * q, 66, 27, 25, (1., .88, .56), form=.1) or c.glow(1024 * q, 70, 70, (.34, .18, .05)) for q, _ in G]; put(4, c)
    # 5 books
    c = Cv(W, H); c.wall((1., .66, .26), (.24, .095, .030), [(.36, .30), (.8, .3)], .5); c.rect(0, 0, 1024, 430, (.15, .058, .022), form=0, alpha=.8)
    for j in range(5):
        y = 86 + 84 * j; shelf(c, 0, 1024, y, (.24, .095, .036)); x = 6
        while x < 1016:
            if R.uniform() < .05: x += R.uniform(14, 30); continue
            w = R.uniform(9, 21); h = R.uniform(46, 70); C = np.array([(.42, .045, .028), (.05, .12, .22), (.60, .38, .12), (.05, .16, .07), (.72, .58, .36), (.20, .075, .04), (.30, .09, .16), (.09, .20, .22)][R.integers(0, 8)]) * R.uniform(.7, 1.3); t = R.uniform(-4, 9) if R.uniform() < .12 else 0; c.poly([(x + t, y - h), (x + w + t, y - h), (x + w, y), (x, y)], C, r=5, form=.45, grain=0)
            if w > 11: c.rect(x + 2 + t * .8, y - h * .80, x + w - 2 + t * .8, y - h * .74, C * 2.2 + .1, form=0, grain=0); c.rect(x + 2 + t * .3, y - h * .34, x + w - 2 + t * .3, y - h * .30, C * 2.2 + .1, form=0, grain=0)
            x += w + 1.5
    c.rect(566, 60, 706, 430, (.085, .036, .016), form=.1, alpha=.7); person(c, 632, 196, 58, (.16, .15, .085), (.48, .45, .40), "busy", turn=-.4, scarf=(.42, .085, .04)); c.poly([(596, 356), (632, 366), (668, 356), (668, 392), (632, 402), (596, 392)], (.90, .82, .62), r=4)
    c.rect(0, 440, 1024, 512, (.30, .13, .05), r=5, form=.2); c.rect(0, 430, 1024, 444, (.46, .22, .08), r=3); [c.rect(110 + R.uniform(-6, 6), 418 - 13 * i, 206 + R.uniform(-6, 6), 430 - 13 * i, [(.44, .05, .03), (.62, .46, .2), (.06, .14, .22), (.08, .2, .1), (.55, .3, .1)][i % 5], r=3) for i in range(6)]
    c.line([(368, 430), (368, 330)], 7, (.60, .38, .12)); c.ell(368, 430, 26, 7, (.5, .3, .1)); shade_lamp(c, 368, 258, 104, 72, (.16, .52, .24)); c.ell(368, 332, 40, 7, (1., .94, .7), form=0); c.glow(368, 350, 90, (.36, .24, .08)); c.line([(330, 330), (406, 330)], 4, (.7, .5, .2))
    c.blob([(850, 432), (842, 398), (854, 368), (884, 356), (920, 366), (936, 400), (934, 432)], (.060, .036, .028), r=12, form=.6); c.ell(872, 344, 22, 20, (.060, .036, .028), r=8, form=.6); c.poly([(854, 334), (856, 312), (870, 326)], (.055, .032, .025), r=3); c.poly([(876, 326), (890, 312), (892, 334)], (.055, .032, .025), r=3); c.line(curve([(932, 424), (966, 430), (984, 412), (978, 392)], 8, False), np.linspace(13, 8, 25), (.055, .032, .025), r=4); c.ell(864, 344, 3, 3.4, (.75, .72, .16), form=0, grain=0); c.ell(880, 344, 3, 3.4, (.75, .72, .16), form=0, grain=0)
    c.light([(.36, .56), (.8, .16)], .44, .22, 1.); c.glow(368, 330, 80, (.3, .2, .07)); pendant(c, 820, 40, 74); put(5, c)
    # 6 tailor
    c = Cv(W, H); L6 = [(.2, .2), (.62, .18)]; c.wall((1., .70, .34), (.22, .085, .035), L6, .5); [c.rect(6 + 128 * i, 20, 122 + 128 * i, 400, (.20, .080, .030), r=8, form=.25, alpha=.7) for i in range(8)]
    c.rect(16, 60, 470, 392, (.12, .046, .018), r=8)
    for j in range(5):
        y = 118 + 66 * j; c.rect(20, y, 466, y + 7, (.28, .12, .045), r=2); x = 28
        while x < 430:
            w = R.uniform(62, 96); C = np.array([(.10, .11, .15), (.24, .23, .22), (.16, .10, .06), (.055, .085, .065), (.34, .27, .18), (.20, .045, .045), (.075, .10, .19), (.42, .38, .30)][R.integers(0, 8)]) * R.uniform(.8, 1.35)
            for q in range(2): Y = y - 14 - 24 * q; c.rect(x, Y - 11, x + w, Y + 12, C * (1 - .22 * q), r=9, form=.55); c.ell(x + w, Y, 5, 11, C * 1.5, r=3); c.line([(x + w * .2, Y - 11), (x + w * .2, Y + 12)], 2, C * .5, form=0)
            x += w + 14
    c.rect(836, 70, 1010, 470, (.34, .17, .06), r=8); c.rect(850, 84, 996, 456, (.52, .48, .38), form=.1); c.poly([(858, 440), (900, 90), (930, 90), (880, 440)], (.80, .74, .58), form=0, alpha=.5)
    person(c, 772, 178, 58, (.13, .13, .16), (.44, .42, .38), "busy", turn=-.4); c.line(curve([(746, 262), (752, 300), (748, 372)], 8, False), 7, (.90, .74, .24), r=2); c.line(curve([(800, 262), (796, 300), (802, 360)], 8, False), 7, (.90, .74, .24), r=2)
    c.rect(0, 420, 1024, 512, (.26, .11, .04), r=6, form=.2); c.rect(0, 408, 1024, 424, (.46, .22, .08), r=4)
    for x, a, tie, sh in ((150, (.060, .070, .11), (.55, .06, .05), (.86, .82, .72)), (380, (.24, .19, .13), (.08, .20, .14), (.82, .76, .62)), (596, (.14, .14, .15), (.60, .38, .08), (.86, .82, .74))):
        P = lambda *q: [(x + u, 214 + v) for u, v in q]; a = np.array(a); c.line([(x, 440), (x, 480)], 12, (.24, .10, .035)); c.ell(x, 484, 46, 8, (.22, .09, .03)); c.rect(x - 9, 194, x + 9, 220, (.62, .50, .32), r=5); c.ell(x, 192, 13, 8, (.30, .13, .05))
        c.blob(P((-26, 4), (26, 4), (66, 24), (70, 90), (54, 150), (62, 232), (-62, 232), (-54, 150), (-70, 90), (-66, 24)), a, r=18, form=.55)
        c.poly(P((-20, 2), (20, 2), (3, 104), (-3, 104)), sh, r=4); c.poly(P((-7, 8), (7, 8), (4, 22), (8, 92), (0, 104), (-8, 92), (-4, 22)), tie, r=4)
        for g in (-1, 1): c.poly(P((g * 20, 0), (g * 40, 14), (g * 34, 46), (g * 42, 52), (g * 3, 112)), a * 1.35, r=5, form=.5); c.line(curve(P((g * 62, 26), (g * 84, 96), (g * 78, 176)), 8, False), np.linspace(36, 24, 17), a * .92, r=10, form=.5); c.rect(x + g * 38 - 14, 214 + 150, x + g * 38 + 14, 214 + 158, a * 1.5, r=2)
        [c.ell(x + 4, 214 + 126 + 30 * q, 4, 4, a * 2.2, r=2) for q in range(2)]; c.poly(P((-46, 62), (-28, 60), (-30, 70), (-45, 71)), (.90, .86, .76), r=2)
    c.light(L6, .46, .26, .95); [pendant(c, 1024 * q, 30, 74) for q, _ in L6]; put(6, c)
    # 7 greengrocer
    c = Cv(W, H); c.wall((1., .86, .52), (.40, .27, .10), L, .58); c.rect(0, 0, 1024, 26, (.10, .20, .08), r=4)
    for i in range(15):
        x = 40 + 68 * i; k = i % 5; c.line([(x, 20), (x, 60)], 2, ink)
        if k in (0, 3): [c.ell(x + (9 if q % 2 else -9) * (1 - q / 14), 62 + 13 * q, 13, 11, np.array((.66, .34, .10) if k == 0 else (.80, .74, .60)) * R.uniform(.8, 1.2), r=5, form=.5) for q in range(8)]
        elif k == 1: [c.line(curve([(x, 58), (x + 9 * (q - 2.5), 84), (x + 5 * (q - 2.5), 114)], 6, False), np.array([6, 13, 14, 14, 13, 12, 12, 11, 10, 9, 8, 6, 4]), (.96, .70, .08), r=4, form=.45) for q in range(6)]
        elif k == 2: [c.ell(x + R.uniform(-15, 15), 66 + 8 * q, 13, 6, np.array((.10, .24, .06)) * R.uniform(.7, 1.4), ang=R.uniform(-50, 50), r=3) for q in range(8)]
        else: c.poly([(x - 24, 62), (x + 24, 62), (x + 17, 104), (x - 17, 104)], (.40, .21, .08), r=6); [c.line([(x - 23 + q, 70 + 11 * q), (x + 23 - q, 70 + 11 * q)], 3, (.26, .13, .05)) for q in range(3)]
    person(c, 640, 168, 58, (.84, .78, .64), (.10, .05, .03), "busy", apron=(.07, .20, .08), hat="cap", turn=.3)
    c.rect(780, 292, 900, 330, (.12, .22, .12), r=6); c.ell(840, 254, 44, 44, (.90, .86, .74), r=5); c.ell(840, 254, 36, 36, (.97, .94, .84), form=0); c.line([(840, 256), (858, 230)], 3, (.6, .06, .03), form=0); [c.line([(840 + 29 * math.sin(q / 6 * math.pi), 254 - 29 * math.cos(q / 6 * math.pi)), (840 + 34 * math.sin(q / 6 * math.pi), 254 - 34 * math.cos(q / 6 * math.pi))], 2, ink, form=0) for q in range(12)]; c.poly([(776, 206), (904, 206), (884, 216), (796, 216)], (.70, .66, .56), r=4); c.line([(840, 216), (840, 208)], 8, (.5, .46, .4))
    F = [((.92, .40, .04), 15, 0), ((.62, .06, .03), 13, 0), ((.20, .40, .08), 24, 1), ((.74, .62, .10), 14, 0), ((.42, .54, .12), 13, 0), ((.80, .74, .60), 19, 2), ((.36, .07, .16), 12, 0), ((.88, .32, .05), 0, 3), ((.46, .25, .11), 15, 0), ((.10, .34, .08), 0, 4)]
    for r in range(3):
        y = 338 + 62 * r; o = -70 * (r % 2)
        for i in range(8):
            x = o + 146 * i; C, q, k = F[(i * 3 + r * 4) % 10]; C = np.array(C); c.rect(x + 2, y - 4, x + 142, y + 52, (.12, .055, .022), r=5)
            if k < 3:
                n = int(134 / (q * 1.7))
                for a in range(3):
                    for m in range(n - a): X, Y = x + 72 + (m - (n - a - 1) / 2) * q * 1.72, y + 12 - a * q * .95 + 6; g = C * R.uniform(.78, 1.22); c.ell(X, Y, q, q * .94, g, r=6, form=.5); k == 1 and [c.line(curve([(X, Y + q * .7), (X + v * q * .5, Y), (X + v * q * .7, Y - q * .6)], 5, False), 1.6, g * 1.8, form=0) for v in (-1, 0, 1)]; k == 0 and c.ell(X - q * .3, Y - q * .4, q * .22, q * .16, np.minimum(g * 2 + .15, 1), form=0, soft=1)
            elif k == 3: [c.line([(x + 12 + 7.6 * m, y - 18 + R.uniform(-5, 5)), (x + 16 + 7.4 * m, y + 34)], np.array([13, 5]), C * R.uniform(.8, 1.2), r=4) or c.line([(x + 12 + 7.6 * m, y - 18), (x + 6 + 8 * m + R.uniform(-5, 5), y - 38)], 4, (.16, .34, .07)) for m in range(16)]
            else: [c.line([(x + 14 + 8 * m, y - 26 + R.uniform(-6, 6)), (x + 16 + 7.8 * m, y + 34)], np.array([13, 11]), C * R.uniform(.7, 1.3), r=4) or c.line([(x + 16 + 7.8 * m, y + 8), (x + 16 + 7.8 * m, y + 40)], 11, (.86, .88, .70), r=4) for m in range(15)]
            c.rect(x + 2, y + 24, x + 142, y + 56, np.array((.52, .31, .13)) * R.uniform(.8, 1.15), r=4, form=.3); c.rect(x + 50, y + 6, x + 96, y + 34, (.94, .90, .78), r=2); c.line([(x + 57, y + 15), (x + 88, y + 14)], 3, (.55, .05, .03), form=0); c.line([(x + 60, y + 25), (x + 84, y + 24)], 4, ink, form=0)
    c.light(L, .56, .34, .92); [pendant(c, 1024 * q, 26, 62, (.10, .22, .10)) for q, _ in L]; put(7, c)
    # 8 chemist
    c = Cv(W, H); c.wall((1., .82, .54), (.30, .14, .06), L, .55); c.rect(0, 30, 1024, 404, (.17, .068, .026), r=8); c.rect(0, 22, 1024, 44, (.34, .15, .055), r=6); c.rect(340, 38, 684, 78, (.030, .085, .070), r=4); c.text("DISPENSARY", 512, 69, 30, (.94, .66, .22), "SortsMillGoudy.ttf", "ms", track=.12)
    for r, y in enumerate((158, 226)):
        c.rect(8, y - 62, 1016, y, (.10, .040, .016), form=0, alpha=.8); c.rect(4, y, 1020, y + 8, (.36, .16, .06), r=3); x = 20
        while x < 990:
            k = R.integers(0, 4); w = R.uniform(24, 30); C = np.array([(.86, .84, .76), (.045, .14, .34), (.30, .11, .025), (.06, .24, .13)][k]) * R.uniform(.85, 1.15); h = R.uniform(38, 48)
            c.blob([(x, y), (x, y - h * .74), (x + w * .28, y - h * .84), (x + w * .72, y - h * .84), (x + w, y - h * .74), (x + w, y)], C, r=8, form=.5, grain=0); c.rect(x + w * .26, y - h, x + w * .74, y - h * .82, C * .8 if k else (.30, .13, .05), r=3); c.rect(x + 2, y - h * .58, x + w - 2, y - h * .24, (.94, .86, .62), r=1, grain=0); c.line([(x + 5, y - h * .41), (x + w - 5, y - h * .41)], 2.4, (.3, .05, .03), form=0); x += w + R.uniform(5, 10)
    for r in range(4):
        for i in range(14): x, y = 8 + 72.6 * i, 246 + 39 * r; c.rect(x, y, x + 66, y + 33, (.29, .125, .045), r=5, form=.3); c.rect(x + 14, y + 6, x + 52, y + 15, (.90, .82, .60), r=1); c.ell(x + 33, y + 23, 5, 5, (.86, .56, .18), r=2)
    person(c, 560, 178, 58, (.88, .86, .80), (.30, .27, .24), "busy", turn=-.35); c.rect(0, 416, 1024, 512, (.24, .10, .036), r=6, form=.2); c.rect(0, 402, 1024, 420, (.70, .66, .56), r=4); [c.rect(14 + 126 * i, 432, 128 + 126 * i, 506, (.30, .13, .05), r=6) for i in range(8)]
    for x, q in ((150, (.80, .035, .020)), (330, (.03, .46, .14)), (790, (.03, .16, .74)), (930, (.90, .46, .03))):
        q = np.array(q, np.float32); c.glow(x, 316, 74, q * .5); c.blob([(x - 18, 262), (x - 20, 282), (x - 54, 312), (x - 58, 352), (x - 34, 398), (x + 34, 398), (x + 58, 352), (x + 54, 312), (x + 20, 282), (x + 18, 262)], q, r=16, form=.45, grain=0); c.ell(x, 350, 30, 34, np.minimum(q * 1.9 + .05, 1), form=0, soft=12, alpha=.8); c.line(curve([(x - 40, 318), (x - 44, 348), (x - 32, 376)], 6, False), 6, (1., .96, .86), form=0, soft=1.5, alpha=.8)
        c.rect(x - 20, 254, x + 20, 264, (.90, .88, .80), r=3); c.blob([(x - 9, 254), (x - 14, 234), (x, 208), (x + 14, 234), (x + 9, 254)], np.minimum(q * .8 + .35, 1), r=7, form=.5); c.rect(x - 30, 396, x + 30, 406, (.80, .54, .18), r=3)
    c.line([(664, 402), (664, 320)], 6, (.86, .58, .2)); c.line([(620, 326), (708, 326)], 5, (.86, .58, .2)); [c.line([(x, 326), (x - 14, 366)], 1.6, (.6, .4, .15)) or c.line([(x, 326), (x + 14, 366)], 1.6, (.6, .4, .15)) or c.ell(x, 368, 20, 6, (.90, .62, .22), r=3) for x in (622, 706)]
    c.light(L, .50, .34, .92); [c.line([(1024 * q, 0), (1024 * q, 30)], 4, (.5, .3, .1)) or c.ell(1024 * q, 52, 30, 24, (1., .92, .70), form=.1) or c.glow(1024 * q, 56, 70, (.30, .20, .08)) for q, _ in (L[0], L[2])]; put(8, c)
    # 9 the loom floor at Albion Mill
    c = Cv(W, H); L9 = [(i / 6 + .083, .26) for i in range(6)]; c.wall((1., .72, .34), (.34, .17, .065), L9, .42)
    for i in range(9): x = 128 * i; c.rect(x - 11, 40, x + 11, 512, (.15, .17, .15), r=8, form=.5); c.poly([(x - 34, 40), (x + 34, 40), (x + 11, 72), (x - 11, 72)], (.13, .15, .13), r=6)
    c.rect(0, 26, 1024, 46, (.13, .14, .13), r=6); c.line([(0, 92), (1024, 92)], 10, (.40, .38, .35), r=5)
    for i in range(12): x = 46 + 86 * i; c.rect(x - 9, 68, x + 9, 116, (.34, .19, .08), r=6); c.line([(x - 7, 114), (x - 20, 330)], 6, (.20, .10, .045)); c.line([(x + 7, 114), (x - 2, 330)], 6, (.24, .12, .055))
    for i in range(6):
        x = 170 * i + 12; g = np.array((.07, .15, .10)) if i % 2 else np.array((.10, .13, .15)); c.rect(x, 300, x + 16, 470, g, r=5, form=.5); c.rect(x + 134, 300, x + 150, 470, g, r=5, form=.5); c.rect(x - 4, 292, x + 154, 312, g * 1.4, r=6); W1 = [(.60, .10, .06), (.80, .62, .30), (.10, .20, .36), (.74, .68, .56), (.14, .30, .16), (.50, .14, .26)][i]
        [c.line([(x + 18 + 4 * q, 312), (x + 18 + 4 * q, 376)], 1.6, np.array(W1) * (1.25 if q % 3 else .6), form=0) for q in range(29)]; c.rect(x + 16, 376, x + 134, 440, W1, r=14, form=.55); [c.line([(x + 16, 384 + 11 * q), (x + 134, 384 + 11 * q)], 3, np.array(W1) * .55, form=0) for q in range(5)]; c.ell(x + 158, 404, 25, 25, (.12, .12, .12), r=5); c.ell(x + 158, 404, 17, 17, (.30, .16, .06), form=.1); c.ell(x + 158, 404, 6, 6, (.5, .46, .4))
        [c.rect(x + 22 + 18 * q, 268, x + 34 + 18 * q, 292, np.array(W1) * R.uniform(.7, 1.4), r=4, form=.5) for q in range(6)]
    for x, s, k, h, q in ((186, 60, (.16, .22, .30), (.10, .05, .03), None), (530, 62, (.30, .13, .08), (.36, .33, .29), "cap"), (872, 58, (.22, .24, .17), (.42, .20, .06), "bun")): person(c, x, 206, s, k, h, "busy", hat=q, turn=.4)
    c.rect(0, 470, 1024, 512, (.24, .12, .05), form=0); c.light(L9, .44, .30, 1.); [pendant(c, 1024 * q, 100, 52, (.12, .16, .14)) for q, _ in L9]; put(9, c)
    return A
GOLD, CREAM, WHITE, BLK = (.80, .50, .12), (.80, .67, .44), (.80, .75, .64), (.012, .011, .013)
SER, GOU, ANT = "Spectral-SemiBold.ttf", "SortsMillGoudy.ttf", None
def signs():
    A = np.full((2048, 2048, 3), .1, np.float32)
    B = [("THE GOLDEN FRY", "Fish & chips fried to order", (.34, .028, .020), CREAM, BLK, SER), ("J. BRAITHWAITE & SONS", "Ironmongers  ·  Paraffin  ·  Keys cut", (.014, .055, .038), GOLD, BLK, GOU), ("THE WOOL SHOP", "", (.045, .066, .175), WHITE, BLK, GOU), ("HOBBS, BAKER", "Hot bread at six", (.56, .36, .17), (.11, .028, .016), (.36, .20, .08), SER),
         ("THE LOCK KEEPER", "", (.022, .042, .033), GOLD, BLK, SER), ("ALES & STOUTS", "", (.022, .042, .033), CREAM, BLK, GOU), ("TELEPHONE", "", (.80, .75, .60), (.02, .02, .02), None, SER), ("WREN & CO.", "Tailors", (.045, .024, .040), GOLD, BLK, GOU), ("MARIGOLD", "", (.040, .10, .050), (.86, .52, .08), BLK, SER), ("CANAL STREET", "", (.70, .66, .54), BLK, None, SER),
         ("ALBION MILL", "", (.34, .28, .21), (.72, .64, .50), None, SER), ("CHEMIST", "", (.022, .090, .090), CREAM, BLK, GOU), ("BOOKS", "Bought & sold", (.125, .028, .022), GOLD, BLK, GOU), ("GREENGROCER", "", (.085, .15, .040), CREAM, BLK, SER), ("KINGFISHER", "", (.022, .060, .120), (.86, .60, .20), BLK, SER), ("OPEN", "", (.70, .64, .48), (.35, .03, .02), None, SER)]
    for i, (t, small, g, ink, sh, f) in enumerate(B):
        c = Cv(1024, 128); c.a[:] = np.array(g, np.float32) * (.80 + .4 * noise(256, 2048, 300, 14, 4))[..., None]; m = 13
        for q, w, k in ((m, 3.5, .85), (m + 8, 1.4, .6)):
            C = np.array(ink) * k; [c.line([(q, y), (1024 - q, y)], w, C, form=0) for y in (q, 128 - q)]; [c.line([(x, q), (x, 128 - q)], w, C, form=0) for x in (q, 1024 - q)]
        h = 60 if small else 84; base = 68 if small else 92; n = ImageFont.truetype(os.path.join(FONTS, f), 100); tr = .10; nat = (sum(n.getlength(x) for x in t) / 100 + tr * (len(t) - 1)) * h; w = min(nat * (1.35 if len(t) < 9 else 1.18), 1024 - 104); c.text(t, 512, base, h, ink, f, "ms", tr, sh, 5 if sh else 0, .30, w)
        if small: c.text(small, 512, 100, 26, np.array(ink) * .95, GOU, "ms", .10)
        if small and i != 3 and i != 1: [c.blob([(512 + s * 330, 92), (512 + s * 300, 88), (512 + s * 262, 92), (512 + s * 300, 96)], np.array(ink) * .8, form=0) for s in (-1, 1)]
        d = c.done(); w = noise(128, 1024, 30, 90, 4); f2 = noise(128, 1024, 6, 5, 3); d *= (.86 + .26 * w)[..., None]; bare = np.clip((f2 * .6 + w * .4 - .62) * 9, 0, 1) * np.linspace(.25, 1, 128)[:, None]; d = d * (1 - .55 * bare[..., None]) + np.array((.20, .15, .10)) * .55 * bare[..., None]
        A[i // 2 * 128:i // 2 * 128 + 128, i % 2 * 1024:i % 2 * 1024 + 1024] = d
    # below the boards: the inn sign, bills and a blackboard. 256 x 384 each, from y = 1024
    def put(i, c): x = i % 8 * 256; A[1024 + i // 8 * 384:1024 + i // 8 * 384 + 384, x:x + 256] = np.clip(c.done(), 0, 1)
    c = Cv(256, 384); c.a[:] = np.linspace(.55, .16, 768)[:, None, None] * np.array((1., .62, .42)); c.a[:300] = c.a[:300] * .4 + np.array((.045, .075, .16)) * .9; c.ell(188, 84, 22, 22, (.92, .80, .48), form=.1); c.blob([(0, 210), (50, 180), (120, 198), (190, 170), (256, 196), (256, 260), (0, 260)], (.045, .060, .060)); c.rect(0, 246, 256, 384, (.055, .085, .10), form=0); [c.line([(R.uniform(100, 240), y), (R.uniform(120, 256), y)], 2.5, (.70, .50, .24), form=0, alpha=.6) for y in range(256, 330, 8)]
    c.rect(12, 236, 256, 256, (.09, .065, .045)); person(c, 112, 96, 40, (.045, .070, .12), (.60, .58, .52), "down", hat="cap", skin=(.55, .30, .18)); c.rect(78, 268, 146, 312, (.030, .035, .055)); c.line([(150, 200), (178, 238)], 11, (.72, .47, .12)); c.ell(158, 196, 17, 17, (.80, .54, .15)); c.ell(158, 196, 9, 9, (.06, .07, .10), form=0); c.rect(170, 226, 190, 236, (.72, .47, .12)); c.rect(0, 312, 256, 384, (.022, .042, .033), form=0); c.text("THE", 128, 334, 17, GOLD, SER, "ms", .1); c.text("LOCK KEEPER", 128, 364, 27, GOLD, SER, "ms", .04, BLK, 2, width=214); [c.line([(x, 6), (x, 378)], 5, GOLD, form=.2) for x in (7, 249)]; [c.line([(6, y), (250, y)], 5, GOLD, form=.2) for y in (7, 377, 310)]; put(0, c)
    def bill(i, ground, ink, lines, pic):
        c = Cv(256, 384); c.a[:] = np.array(ground, np.float32) * (.8 + .4 * noise(768, 512, 200, 160, 4))[..., None]; pic(c)
        for t, y, h, w, f in lines: c.text(t, 128, y, h, ink, f, "ms", .04, width=w)
        d = c.a; tear = noise(768, 512, 24, 24, 3); e = np.minimum.reduce(np.meshgrid(np.minimum(np.arange(512), 511 - np.arange(512)), np.minimum(np.arange(768), 767 - np.arange(768)))) / 26.; d *= np.clip(.55 + e, .55, 1)[..., None]; d *= (.75 + .5 * noise(768, 512, 60, 300, 3))[..., None]; put(i, c)
    bill(1, (.70, .54, .26), (.30, .035, .025), [("TOWN BAND", 60, 42, 210, SER), ("Winter Concert", 96, 30, 190, GOU), ("CORN EXCHANGE", 316, 26, 196, SER), ("Saturday at seven", 350, 24, 180, GOU)], lambda c: (c.ell(128, 200, 76, 76, (.30, .035, .025), form=.1), c.poly([(84, 206), (150, 180), (178, 150), (184, 246), (150, 220), (84, 214)], (.86, .60, .18)), c.ell(182, 198, 12, 50, (.62, .38, .09)), c.ell(80, 210, 8, 11, (.86, .60, .18))))
    bill(2, (.10, .17, .22), (.90, .82, .60), [("COME TO", 62, 28, 110, GOU), ("THE COAST", 104, 46, 206, SER), ("by the 9.14", 356, 30, 150, GOU)], lambda c: (c.rect(0, 210, 256, 384, (.07, .24, .28)), c.blob([(0, 240), (0, 130), (60, 126), (110, 160), (130, 236), (60, 250)], (.80, .76, .62)), c.ell(196, 176, 26, 26, (.92, .56, .14), form=.1), c.poly([(168, 232), (200, 160), (204, 232)], (.90, .86, .74)), c.poly([(156, 236), (222, 236), (210, 254), (166, 254)], (.42, .06, .04))))
    c = Cv(256, 384); c.rect(0, 0, 256, 384, (.26, .12, .05), r=8); c.rect(16, 16, 240, 368, (.028, .032, .030), form=.1); [c.text(t, 128, y, h, k, "LaBelleAurore.ttf", "ms") for t, y, h, k in (("Tonight", 74, 54, (.92, .86, .70)), ("Pie & mash", 136, 40, (.92, .62, .30)), ("Hot pot", 184, 40, (.90, .84, .70)), ("Darts 8 pm", 252, 36, (.80, .84, .84)), ("dogs welcome", 318, 34, (.90, .84, .70)))]; c.line(curve([(60, 212), (128, 204), (196, 212)], 8, False), 3, (.8, .76, .62), form=0); put(3, c)
    return A
def stain():
    A = np.zeros((640, 1280, 3), np.float32)
    P = [(.75, .045, .030), (.040, .13, .62), (.95, .55, .08), (.05, .42, .16), (.62, .74, .80), (.50, .08, .36), (.90, .74, .36)]
    for n in range(5):
        c = Cv(256, 640); rng = np.random.default_rng(40 + n); pts = rng.uniform((0, 0), (256, 640), (120, 2)); y, x = np.mgrid[0:1280, 0:512].astype(np.float32) / 2; near, o = cKDTree(pts * (1, .84)).query(np.stack([x, y * .84], -1).reshape(-1, 2), 2); near = near.reshape(1280, 512, 2); o = o.reshape(1280, 512, 2); edge = near[..., 1] - near[..., 0]; g = np.array([P[i] for i in np.where(rng.uniform(0, 1, 120) < .55, 1 if n % 2 else 3, rng.integers(0, 7, 120))], np.float32)[o[..., 0]] * rng.uniform(.6, 1.25, 120)[o[..., 0]][..., None]; c.a[:] = g * .75; lead = np.clip((edge - 2.6) / 2, 0, 1)
        k = [(.75, .045, .030), (.040, .16, .66), (.80, .36, .05), (.50, .07, .32), (.06, .36, .20)][n]; c.a *= lead[..., None]
        def s(p, col): c.blob(p, (.004, .004, .005), form=0, soft=0); q = np.asarray(p, np.float32); m = q.mean(0); c.blob(m + (q - m) * (1 - 5 / np.abs(q - m).max(0).clip(12)), col, form=.25, r=14)
        s([(128, 196), (92, 236), (66, 330), (58, 460), (66, 560), (190, 560), (198, 460), (190, 330), (164, 236)], k); s([(128, 250), (108, 300), (100, 420), (104, 548), (152, 548), (156, 420), (148, 300)], (.90, .80, .58)); c.ell(128, 168, 52, 52, (.004, .004, .005), form=0); c.ell(128, 168, 47, 47, (.98, .68, .14), form=.1); c.ell(128, 172, 27, 34, (.004, .004, .005), form=0); c.ell(128, 172, 23, 30, (.80, .52, .34), form=.2); c.line([(128, 200), (128, 548)], 3, (.01, .01, .01), form=0)
        [c.line([(0, y), (256, y)], 5, (.004, .004, .005), form=0) for y in (128, 256, 384, 512)]; yy = np.linspace(0, 1, 1280)[:, None, None]; c.a *= .55 + .75 * np.exp(-((yy - .45) / .38) ** 2); A[:, n * 256:n * 256 + 256] = np.clip(c.done(), 0, 1)
    return A
for name, f in (("rooms", rooms), ("shops", shops), ("signs", signs), ("stain", stain)):
    if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
    a = f(); d = os.path.join(out, name); os.makedirs(d, exist_ok=True); cv2.imwrite(os.path.join(d, "albedo.png"), (enc(a)[..., ::-1] * 255 + .5).astype(np.uint8)); print(name, a.shape)
