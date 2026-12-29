#!/usr/bin/env python3
"""waves.py [name ...] [--draft] : the sea standing up. Breakers for act 3, long swell for act 5.

A wave is a wall of green glass seen from the front: light comes through where it is thin, under the crest; water drawn up the
face pulls the old foam into lace; the lip goes over in one place and falls white; the wind takes the top off in spray."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clouds import P, Sheet, sst, blur
import cliffs as K
mix, cells = K.mix, K.cells

def drops(s, seed, spots, n, wind, dark=None):
    """thrown water: single flicks of a small brush, denser near the crest"""
    R = np.random.default_rng(seed); m = np.zeros((s.H, s.W), np.uint8); k = s.k; tot = sum(q[3] for q in spots)
    for x, y, r, wt in spots:
        for _ in range(int(n * wt / max(tot, 1e-6))):
            d = R.exponential(.30) * r; a = R.normal(.5 * math.pi, .62); px, py = x + R.normal(0, .35) * r + math.cos(a) * d + wind * d * 1.1, y + math.sin(a) * d * .95; q = R.random(); rad = (.007 + .026 * q ** 5) * (1.15 - .3 * min(d / r, 2)); c = ((px + s.w / 2) * k, (s.h + s.low - py) * k); L = rad * k * R.uniform(1., 3.2); t = R.normal(.5, .5) + wind
            cv2.line(m, (int((c[0] - math.sin(t) * L) * 16), int((c[1] + math.cos(t) * L * .6) * 16)), (int((c[0] + math.sin(t) * L) * 16), int((c[1] - math.cos(t) * L * .6) * 16)), 255, max(1, int(rad * k * 2)), cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255

def sea(px, name, w, h, seed, tall, crest, brk, glass, foam=(.86, .90, .89), night=0., wind=.7, taper=2.6, spray=1., low=-.35, keep=False, stroke=.8, apron=1., web=1.):
    """crest(x): height of the water. brk(x): 0 green .. 1 all white, falling."""
    s = Sheet(w, h, px, low, seed); X, Y, N, k = s.X, s.Y, s.noise, s.k; hx = np.maximum(crest(X) + tall * (.05 * N(1.1, 9, 3, 3) + .025 * N(.35, 9, 4, 3)), .02); b = np.clip(brk(X) + .35 * N(1.6, 4, 5, 3) * sst(.02, .2, brk(X)), 0, 1.25)
    v = np.clip((Y - 0) / hx, -1, 1.6); w1, w2 = s.warp(.10, .7, 7)
    # ---- the lip: a rope of white along the crest that thickens where it goes over, its lower edge in fingers
    fing = N(.20, 1.5, 11, 4, .6, X + w1, Y); big = N(.75, 1.2, 12, 4); t = tall * (.030 * sst(-.2, .5, N(1.3, 9, 18, 3) + 2.5 * b) + .10 * sst(.05, .35, b) + .34 * sst(.3, .8, b) + 1.2 * sst(.75, 1.1, b)) * (1 + .55 * big) + tall * (.10 + .22 * b) * np.clip(fing, -.6, 1.2) * sst(.05, .4, b)
    d1, d2, who = cells(s, .34, .27, seed + 1, X + 2 * w1, Y + 2 * w2); e1, e2, whe = cells(s, .13, .11, seed + 2, X + w1, Y + w2); r1, r2, _r = cells(s, .95, .62, seed + 3, X + 3.5 * w1, Y + 3.5 * w2 + .25 * X * 0); roll = np.sqrt(np.clip(1 - (r1 / .85) ** 2, 0, 1)); fall_ = N(.16, 1.3, 19, 4, .6, X + 1.2 * w1, Y); puff = np.sqrt(np.clip(1 - (d1 / .8) ** 2, 0, 1)) * .16 + np.sqrt(np.clip(1 - (e1 / .8) ** 2, 0, 1)) * .055
    top = hx + tall * b * (.05 + .10 * N(.5, .6, 14, 4)) + (puff - .10) * sst(.1, .5, b) * .9; depth = top - Y; lip = sst(-.02, .05, t - depth + .10 * N(.16, .22, 15, 3) * b)
    # ---- the foot: white water running ahead, thinning into lace
    ft = tall * (.05 + .46 * sst(.25, .95, b)) * (1 + .7 * N(1.0, .6, 16, 4)) ; foot = sst(.04, -.05, Y - ft + .06 * N(.25, .15, 17, 4)) * sst(.08, .42, b * (1 if apron else .55) + .22 * apron * N(1.4, 3, 20, 3))
    # ---- lace: old foam stretched up the face
    yy = np.log(np.maximum(Y / np.maximum(hx, .05) + .28, .05)) * 1.15; l1, l2, _w = cells(s, .55, .36, seed + 5, X + 2.2 * w1 + .25 * N(.5, .4, 21, 3), yy * tall * .9 + w2); m1, m2, _x = cells(s, .20, .14, seed + 6, X + 1.6 * w1, yy * tall * .9 + w2); patch = np.clip(.35 + .9 * N(2.6, .9, 22, 4), 0, 1.2)
    lace = np.maximum(sst(.12, .02, (l2 - l1) - .05 * patch) * sst(.15, .6, patch), .8 * sst(.13, .03, m2 - m1) * sst(.55, 1., patch)) * sst(-.3, .25, N(.3, .25, 23, 3)); lace *= sst(1., .80, v) * .9 * web
    white = np.clip(np.maximum(np.maximum(lip, foot), lace * .92), 0, 1); solid = np.maximum(lip, foot)
    # ---- the glass itself
    c0, c1, c2 = [np.array(q, np.float32) for q in glass]; thin = sst(.30, 1.0, v) ** 1.3; streak = N(.22, 2.4, 31, 4, .6, X + 1.5 * w1, Y); hump = N(1.7, .5, 32, 4); g = np.clip(thin + .13 * streak + .10 * hump, 0, 1); col = mix(mix(np.ones(X.shape + (3,), np.float32) * c0, c1, sst(0, .55, g)), c2, sst(.45, 1.05, g)); col *= (1 + .12 * streak + .10 * hump)[..., None]
    under = np.exp(-np.maximum(depth - t, 0) / (tall * .13)) * sst(.2, .6, b); col *= (1 - .62 * under)[..., None]
    fc = np.array(foam, np.float32) * (1 - .0 * v)[..., None]; shade = np.clip(.10 + .62 * roll + 1.9 * (puff - .10) + .20 * N(.5, .5, 33, 4) + .30 * sst(.55, 1.05, v) + .16 * fall_ * sst(.15, .5, v) - .30 * np.exp(-((Y - ft * .9) / (.10 * tall)) ** 2) * sst(.5, .9, b), .02, 1.05); fc = mix(np.array([.16, .33, .37], np.float32) * (1 - .55 * night) * np.ones_like(col), fc, shade); col = mix(col, fc, white)
    # ---- how it is turned: hollow in the middle, over at the top, flat at the foot
    zr = blur((puff + .34 * roll + .05 * fall_ + .05 * N(.25, .25, 34, 4)) * solid, .010 * k) + .035 * lace; zx, zy = -cv2.Sobel(zr, cv2.CV_32F, 1, 0, ksize=3) * k / 8, cv2.Sobel(zr, cv2.CV_32F, 0, 1, ksize=3) * k / 8; zg = blur(.045 * streak + .06 * hump + .02 * N(.18, .10, 35, 3), .012 * k); gx, gy = -cv2.Sobel(zg, cv2.CV_32F, 1, 0, ksize=3) * k / 8, cv2.Sobel(zg, cv2.CV_32F, 0, 1, ksize=3) * k / 8
    ny = (.62 * (1 - sst(0, .5, v)) - .10 * sst(.4, .9, v) + .55 * sst(.90, 1.02, v)) * (1 - solid) + .32 * solid + zy * .9 + gy * .8; nx = zx * .9 + gx * .8 - .25 * np.gradient(hx[0])[None] * k * sst(0, 1, v); q = np.sqrt(nx * nx + ny * ny); gg = np.where(q > 1e-4, np.tanh(q) * .92 / np.maximum(q, 1e-4), 1); nx, ny = nx * gg, ny * gg
    tr = np.clip((.10 + .85 * sst(.40, .98, v)) * (1 - under * .8) * (1 - solid) + solid * (.08 + .14 * shade + .38 * np.exp(-np.maximum(depth, 0) / .10)), 0, 1); ao = np.clip(1 - .55 * under - .25 * (1 - shade) * solid - .15 * (1 - v), .2, 1); rough = mix(np.full_like(X, .14), .85, white)
    al = sst(-.012, .018, depth)
    # ---- the wind takes the crest
    if spray > 0:
        up = -depth; mist = np.exp(-np.maximum(up, 0) / (tall * (.10 + .34 * np.clip(b, 0, 1)))) * sst(.12, .6, b); st = N(.55, .20, 41, 5, .62, X - wind * up * 1.2, Y + .35 * wind * X * 0); mist = np.where(up > 0, sst(.30, 1.0, mist * 1.25 + .42 * st) * sst(.06, .22, mist), 0) * .8 * spray
        xs = np.linspace(-w / 2, w / 2, 120); bb = np.interp(xs, X[0], b[0]); hh = np.interp(xs, X[0], hx[0]); dr = drops(s, seed + 40, [(x, y, tall * (.16 + .5 * q), max(q - .12, 0) ** 1.2) for x, y, q in zip(xs, hh, bb)], int(900 * w / 16 * spray), wind); m = np.maximum(mist, dr * (depth < .05)); a0 = al; al = np.maximum(al, m); q = np.clip(m - a0, 0, 1) / np.maximum(al, .02); col = mix(col, np.array(foam, np.float32) * np.ones_like(col), q); tr = np.maximum(tr, q * .75); nx = nx * (1 - q); ny = ny * (1 - q) + .3 * q; ao = np.maximum(ao, q)
    # ---- it comes out of flat water and goes back into it
    out = sst(low, low + .28, Y + .10 * N(.8, .2, 51, 4))
    if not keep: e = (w / 2 - np.abs(X)); out = out * sst(.0, taper, e + .5 * N(.7, .16, 52, 4) * taper * .5)
    return K.lay(s, name, al * out, nx, ny, ao, tr, rough, np.clip(col, 0, 1), blur(solid * .3 + v * .2, 2), stroke * 1.05, seed, detail=1.25, relief=1.2, sat=1.08, keep=keep)

DAY = ((.020, .076, .092), (.050, .185, .195), (.235, .455, .405)); DARK = ((.026, .056, .105), (.045, .115, .175), (.105, .30, .34))
def env(x, w, p=.55): return np.clip(1 - (np.abs(x) / (w / 2)) ** 2.6, 0, 1) ** p
def wave_a(px, n): sea(px, n, 17, 3.4, 5, 1.75, lambda x: 1.75 * env(x, 16.6, .8) * (.74 + .26 * np.exp(-((x + 1.5) / 3.6) ** 2)), lambda x: 1.15 * np.exp(-((x + 2.6) / 2.1) ** 2) + .34 * np.exp(-((x - 1.8) / 2.4) ** 2) + .30 * np.exp(-((x + 6) / 1.4) ** 2), DAY)
def wave_b(px, n): sea(px, n, 17, 2.6, 9, 1.20, lambda x: 1.20 * env(x, 16.6, .8) * (.80 + .20 * np.sin(x * .7 + 1)), lambda x: .75 * np.exp(-((x - 3.2) / 2.6) ** 2) + .95 * np.exp(-((x + 4.2) / 1.7) ** 2) + .22, DAY, spray=.75)
NIGHTSEA = ((.018, .030, .056), (.030, .056, .092), (.070, .130, .175))
def swell_a(px, n): sea(px, n, 30, 2.6, 14, 1.25, lambda x: 1.25 * env(x, 29.4, 1.1) * (.80 + .16 * np.sin(x * .33 + .4) + .06 * np.sin(x * .9)), lambda x: .40 * np.exp(-((x + 4.0) / 1.7) ** 2) + .12 * np.exp(-((x - 6) / 2.5) ** 2), NIGHTSEA, (.62, .69, .78), night=.6, wind=.5, low=-.45, stroke=.95, spray=.35, apron=0, web=.35)
def swell_b(px, n): sea(px, n, 30, 1.9, 22, .85, lambda x: .85 * env(x, 29.4, 1.2) * (.80 + .15 * np.sin(x * .30 + 2.4) + .07 * np.sin(x * .8)), lambda x: .22 * np.exp(-((x - 5.0) / 1.6) ** 2), NIGHTSEA, (.62, .69, .78), night=.6, wind=.5, low=-.40, stroke=.95, spray=.25, apron=0, web=.25)
def whale_back(px, n):
    """a humpback rolling over to breathe: wet black slate, a nub of a fin, the sea pouring off, and its breath hanging over it"""
    s = Sheet(20, 6.4, px, -.5, 77); X, Y, N, k = s.X, s.Y, s.noise, s.k; u = (X + 7.6) / 15.2; w1, w2 = s.warp(.1, .8, 7); arch = np.clip(4 * u * (1 - u), 0, 1); top = -.42 + 2.25 * arch ** .62 * (1 - .22 * u) + .20 * np.exp(-((X + 4.7) / .55) ** 2) + .05 * N(2.4, 9, 1, 3)
    fin = .62 * np.clip(1 - np.abs((X - 2.3 - .10 * (Y - 1.4)) / .95), 0, 1) ** 1.25 * np.where(X > 2.3, .85, 1); knob = sum(.07 * np.exp(-((X - c) / .16) ** 2) for c in (3.6, 4.2, 4.8, 5.4, 5.9)); top = top + fin + knob; depth = top - Y; al = sst(-.010, .016, depth)
    v = np.clip(depth / np.maximum(top + .5, .2), 0, 1); ny = 1 - 1.15 * v ** .55; nx = -np.gradient(blur(top, .15 * k)[0])[None] * k * .8 * (1 - v) + 0 * X; sk = .10 * N(.55, .30, 11, 5) + .05 * N(.16, .09, 12, 3); sx, sy = -cv2.Sobel(blur(sk, 1), cv2.CV_32F, 1, 0) * k / 8 * .35, cv2.Sobel(blur(sk, 1), cv2.CV_32F, 0, 1) * k / 8 * .35
    col = mix(np.ones(X.shape + (3,), np.float32) * np.array([.062, .072, .092], np.float32), (.135, .155, .185), np.clip(.5 + .6 * N(1.5, .5, 13, 5), 0, 1)); col = mix(col, (.40, .41, .41), .55 * sst(.45, .75, N(.42, .20, 14, 4)) * sst(.35, .8, v)); d1, d2, who = cells(s, .33, .22, 5, X, Y); col = mix(col, (.50, .49, .45), .8 * sst(.17, .10, np.abs(d1 - .10) * 2.2) * (who > .86) * sst(-3, -5, X)); scar = sst(.05, .015, np.abs(N(2.2, .5, 15, 2) - .3)) * sst(.4, .7, N(1.6, 1.2, 16, 2)); col = mix(col, (.42, .43, .43), .5 * scar)
    run = sst(.35, .9, N(.13, 1.1, 17, 4, .6, X + w1 - nx * .3, Y)) * sst(.10, .45, v) * np.clip(.35 + .8 * N(1.6, 2, 18, 2), 0, 1); F = N(.8, .28, 21, 5, .62, X + w1, Y); foam = sst(.24, -.18, Y - .10 - .12 * N(2, 4, 22, 3) - .30 * F) * sst(-1.05, -.35, np.minimum(7.9 - np.abs(X), 0) + .5 * F) * sst(-.6, .15, F + .7 * sst(.3, -.2, Y)); white = np.clip(np.maximum(run * .75 * al, foam), 0, 1); col = mix(col, (.72, .78, .83), white)
    # the blow: a bush of mist, leaning with the wind
    bx, by = -4.75, 1.40; q = np.clip((Y - by) / 4.1, 0, 1.4); mid = bx + .9 * q ** 1.3; wd = .10 + 1.05 * np.clip(q, 0, 1) ** .75; bl = sst(1.1, .1, np.abs(X - mid) / wd + .30 * N(.6, .8, 31, 5)) * sst(1.1, .45, q + .22 * N(.7, .6, 32, 4)) * (Y > by - .05); bl = sst(.10, .95, bl * (.95 - .35 * q) + .28 * N(.28, .55, 33, 4, .6, X - .3 * q, Y) * sst(0, .3, bl)) * .85; dr = drops(s, 41, [(-4.6, 2.2, 2.6, 1.), (-4.2, 3.4, 2., .7)], 260, .25); bl = np.maximum(bl, dr * .9) * (1 - al)
    a = np.maximum(np.maximum(al * sst(-.42, -.15, Y + .15 * F), foam), bl); m = np.clip(bl / np.maximum(a, .02), 0, 1) * (al < .5); col = mix(col, (.80, .85, .90), m); nx = (nx + sx) * (1 - white * .6) * (1 - m); ny = np.clip(ny + sy, -1, 1) * (1 - m) * (1 - .5 * white) + .3 * m + .2 * white; g = np.sqrt(nx * nx + ny * ny); z = np.where(g > .93, .93 / np.maximum(g, 1e-4), 1)
    K.lay(s, n, a, nx * z, ny * z, np.clip(1 - .5 * v * al * (1 - white), .3, 1), np.clip(.8 * m + .45 * white, 0, 1), np.clip(.20 + .25 * np.abs(sk) * 4 + .6 * np.maximum(white, m), 0, 1), col, blur(al * (1 - v), 2), .8, 77, detail=1.2)
CARDS = {"crossing/whale_back": (whale_back, 1408), "coast/wave_a": (wave_a, 1536), "coast/wave_b": (wave_b, 1536), "crossing/swell_a": (swell_a, 1792), "crossing/swell_b": (swell_b, 1792)}
if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q[0] != "-"]; dr = "--draft" in sys.argv
    for n in a or CARDS: fn, px = CARDS[n]; fn(px * (.6 if dr else 1), n)
