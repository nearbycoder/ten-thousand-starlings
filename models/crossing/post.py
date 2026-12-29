#!/usr/bin/env python3
"""post.py <card> <folder> <x0> <y0> <x1> <y1> : sign-writing, rust, curtains and people, painted in world
metres onto the albedo and mask passes before cards.py lays the brush strokes. Works from kept originals."""
import glob, os, shutil, sys, math
import numpy as np, cv2, OpenEXR
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
name, t = sys.argv[1], sys.argv[2]; x0, y0, x1, y1 = map(float, sys.argv[3:7])
def load(p): return np.nan_to_num(np.asarray(OpenEXR.File(p).channels()["RGBA"].pixels, np.float32))
def save(p, a): OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGBA": a.astype(np.float16)}).write(p)
def keep(d):
    p = sorted(glob.glob(f"{t}/{d}/*_albedo.exr"))[-1]; o = f"{t}/{d}_albedo.orig"
    if not os.path.exists(o) or os.path.getmtime(p) > os.path.getmtime(o) + 1 and not os.path.exists(f"{t}/{d}.done"): shutil.copy2(p, o)
    open(f"{t}/{d}.done", "w").close(); return p, load_exr(o)
def load_exr(o):
    q = o + ".exr"; shutil.copy2(o, q); a = load(q); os.remove(q); return a
pa, A = keep("a"); pm, M = keep("m")
H, W = A.shape[:2]; S = W / (x1 - x0)
if M[0, 0, :3].min() > .98:                         # traced on the processor: a miss is white. Take the white back out of the edges
    cov = np.clip(1 - np.minimum(M[..., 0], M[..., 1]), 0, 1); w1 = (1 - cov)[..., None]; q = np.maximum(cov, .02)[..., None]
    M[..., :3] = np.clip((M[..., :3] - w1) / q, 0, 1) * cov[..., None]; A[..., :3] = np.where(q > .06, np.clip((A[..., :3] - w1) / q, 0, 1), 0); M[..., :2] /= q
    M[..., :2] = np.where(cov[..., None] > .06, np.clip(M[..., :2], 0, 1), 0)
X = (np.arange(W) + .5) / S + x0; Y = y1 - (np.arange(H) + .5) / S
XX, YY = np.meshgrid(X.astype(np.float32), Y.astype(np.float32))
rng = np.random.default_rng(1971)
def noise(sx, sy, seed=0, oct=4):
    """fractal noise with feature size sx, sy metres"""
    r = np.random.default_rng(seed); o = np.zeros((H, W), np.float32); a = 1.; tot = 0.
    for k in range(oct):
        w, h = max(2, int((x1 - x0) / sx * 2 ** k) + 2), max(2, int((y1 - y0) / sy * 2 ** k) + 2)
        o += a * cv2.resize(r.random((h, w), np.float32), (W, H), interpolation=cv2.INTER_CUBIC); tot += a; a *= .55
    return o / tot
def sst(a, b, v): u = np.clip((v - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def near(c, tol=.09):
    """soft mask of pixels whose hue is that of colour c"""
    c = np.array(c, np.float32); a = A[..., :3]; n = a / (a.sum(2, keepdims=True) + 1e-4); d = np.abs(n - c / c.sum()).sum(2)
    return (1 - sst(tol * .6, tol * 1.4, d)) * (M[..., 0] < .1)
def mix(mask, col): A[..., :3] = A[..., :3] * (1 - mask[..., None]) + np.array(col, np.float32) * mask[..., None]
def mul(mask, f): A[..., :3] *= (1 - mask[..., None] * (1 - np.array(f, np.float32)))
FONT = next((f for f in ("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", "/usr/share/fonts/liberation/LiberationSerif-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf") if os.path.exists(f)), None)
if FONT is None: FONT = os.popen("fc-match -f '%{file}' 'serif:bold'").read().strip()
def text(s, x, y, h, col, space=0., slope=0., wear=.25, on=None, curve=0.):
    f = ImageFont.truetype(FONT, max(8, int(h * S * 1.38))); im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); px = (x - x0) * S; py = (y1 - y) * S
    for ch in s: d.text((px, py), ch, 255, font=f, anchor="ls"); px += d.textlength(ch, font=f) + space * S; 
    m = np.asarray(im, np.float32) / 255
    if slope or curve:
        dy = ((XX - x) * slope + curve * (XX - x) ** 2) * S; m = cv2.remap(m, np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))[0], np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))[1] + dy, cv2.INTER_LINEAR)
    m = m * (1 - wear * sst(.52, .66, noise(.35, .35, 5)))
    if on is not None: m = m * on
    mix(np.clip(m, 0, 1), col); return m
def streaks(on, col, amount, seed, w=.16, top=None, length=1.6):
    s = noise(w, 6., seed, 3); q = sst(.60, .80, s) * (.4 + .6 * noise(.5, 1.2, seed + 1))
    if top is not None: q = q * np.exp(-np.maximum(top - YY, 0) / length) * (YY < top + .05)
    mix(np.clip(q * amount * on, 0, .95), col)
def patches(on, col, amount, seed, size=1.1, lo=.56, hi=.66):
    n = noise(size, size * .7, seed, 6); mix(sst(lo, hi, n) * amount * on, col); mul(sst(lo - .045, lo, n) * (1 - sst(lo, hi, n)) * on * amount, (.55, .5, .5))
RUSTC, RUSTD = (.27, .095, .030), (.13, .045, .022)

# ------------------------------------------------ every lit window gets a room behind it
lit = (M[..., 0] > .30) & (M[..., 2] > .5) & (A[..., 0] > .2)
lab, n = ndimage.label(lit); people = {"crossing/ferry": .30, "crossing/village": .05, "crossing/tallship": .2, "crossing/coaster": .34, "crossing/trawler": .5}.get(name, 0.)
for i, sl in enumerate(ndimage.find_objects(lab)):
    if sl is None: continue
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if h < 7 or w < 6 or h * w < 60: continue
    m = (lab[sl] == i + 1); fill = m.mean()
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None]; u = np.linspace(0, 1, w, dtype=np.float32)[None]
    if A[sl][m][:, 1].mean() > .66 or A[sl][m][:, 1].mean() < .16: continue          # bare bulbs and red lamps
    g = 1.12 - .50 * v ** 1.2 - .25 * np.abs(u - .5 - .3 * (rng.random() - .5))
    em = np.clip(1.02 - .42 * v, 0, 1) * np.ones_like(u)
    warm = np.array([1, 1, 1], np.float32) * (1 + (rng.random(3) - .5) * np.array([.05, .16, .34]))
    k = np.ones((h, w), np.float32)
    if fill > .88 and h > 10:
        c = rng.random()
        if c < .55:                                                                     # curtains
            cw = .16 + .14 * rng.random(); e = np.minimum(u, 1 - u); f = .72 + .28 * np.sin(u * w * 1.1 + v * 2)
            k *= np.where(e < cw * (1 - .35 * v), .50 * f, 1)
        elif c < .72: k *= np.where(v < .25 + .35 * rng.random(), .58, 1)               # a blind half down
        if rng.random() < people and h > 14:                                            # somebody
            cx = .3 + .4 * rng.random(); hs = .13 * min(1, h / w * 1.1); by = .52 + .12 * rng.random(); ar = w / h
            head = ((u - cx) / (hs / ar)) ** 2 + ((v - by) / (hs * 1.15)) ** 2 < 1; body = (np.abs(u - cx) < (hs * 1.9 / ar) * np.sqrt(np.clip((v - by - hs * .9) / .14, 0, 1))) & (v > by + hs * .7)
            k = np.where(head | body, .16, k)
    A[sl][..., :3][m] = (A[sl][..., :3] * (g * k)[..., None] * warm)[m]; M[sl][..., 0][m] = (M[sl][..., 0] * em * np.clip(k * 1.05, 0, 1))[m]

b = name.split("/")[1]
if b == "ferry":
    hull = near((.030, .036, .050), .16) * (YY < 7.2) * (YY > .6)
    streaks(hull, (.17, .075, .035), .55, 3, .22, 3.35, 1.5); streaks(hull, (.17, .075, .035), .35, 8, .2, 1.75, .9)
    mix(sst(1.5, .55, YY) * noise(.8, .3, 4) * .5 * hull, (.10, .11, .09))
    text("NIGHTINGALE", 14.6, 3.92, .92, (.74, .64, .42), .16, .085, .2, None, .0035)
    wh = near((.62, .61, .57), .07); streaks(wh, (.33, .20, .11), .5, 12, .25); mix(sst(.60, .75, noise(1.5, .6, 14)) * .22 * wh, (.42, .36, .28))
    red = near((.48, .075, .035), .10) * (YY > 12.5); streaks(red, (.12, .03, .025), .5, 21, .3)
elif b == "coaster":
    hull = near((.040, .17, .18), .24) * (YY < 6.5)
    patches(hull, RUSTC, .92, 5, 1.7, .53, .60); patches(hull, RUSTD, .8, 6, .55, .62, .70)
    streaks(hull, RUSTC, .9, 7, .22); streaks(hull, RUSTD, .7, 9, .13, 1.8, 1.2); mix(sst(1.35, .45, YY) * noise(.7, .25, 4) * .6 * hull, (.16, .12, .08))
    cr = near((.56, .42, .23), .10) + near((.62, .61, .57), .07); streaks(np.clip(cr, 0, 1), RUSTC, .75, 15, .24); patches(np.clip(cr, 0, 1), RUSTC, .8, 16, .8, .60, .67)
    text("PERSEVERE", 11.7, 3.02, .62, (.66, .62, .50), .10, .115, .55, None, .006)
elif b == "trawler":
    hull = near((.040, .17, .18), .24) * (YY < 4.5); patches(hull, (.17, .12, .07), .7, 5, .9, .585, .64); streaks(hull, RUSTC, .55, 7, .12)
    text("TS 1971", 4.2, 1.62, .40, (.80, .76, .62), .04, .22, .25); text("MARGARET ANN", -7.6, 1.06, .26, (.80, .76, .62), .03, -.01, .3)
    wh = near((.62, .61, .57), .07) * (YY > 1.4); streaks(wh, (.36, .20, .10), .6, 9, .13)
elif b == "buoy":
    r = near((.48, .075, .035), .12); patches(r, (.62, .57, .50), .55, 5, .30, .635, .68); streaks(r, (.62, .60, .55), .6, 6, .09, 4.3, 3.); streaks(r, RUSTD, .7, 7, .08); mix(sst(.42, -.1, YY) * noise(.2, .12, 4) * .75, (.06, .10, .05))
    text("7", -.17, 3.09, .42, (.05, .05, .06), 0, 0, .3)
elif b == "lightfloat":
    r = near((.48, .075, .035), .12); hull = r * (YY < 3.2); streaks(hull, RUSTD, .7, 7, .16); patches(hull, (.33, .04, .025), .5, 5, 1.2, .56, .66)
    text("DAYBREAK", -4.9, .55, .92, (.86, .84, .78), .22, .0, .15); streaks(near((.62, .61, .57), .07), (.40, .20, .10), .55, 9, .14)
elif b == "fort":
    st = near((.33, .25, .18), .06) * (YY < 12.6); mix(st * .55, (.24, .22, .195)); streaks(st, (.12, .10, .08), .8, 5, .35); streaks(st, RUSTC, .55, 6, .25, 11.5, 5.); mix(sst(3.2, .4, YY + 1.4 * noise(.9, .9, 3)) * .8 * st, (.055, .075, .04))
    ru = near((.24, .095, .036), .13); patches(ru, (.30, .27, .235), .85, 11, 2.2, .50, .60); patches(ru, RUSTD, .75, 12, .8, .60, .68); streaks(ru, (.10, .04, .025), .85, 13, .3); streaks(ru, (.42, .19, .07), .5, 14, .18)
    text("II", -16.0, 17.55, .85, (.62, .58, .48), .1, 0, .6); text("III", 14.6, 17.55, .85, (.62, .58, .48), .1, 0, .6)
elif b == "tallship":
    wh = near((.62, .61, .57), .05) * (YY < 5); streaks(wh, (.30, .19, .11), .5, 9, .3); cv = near((.52, .44, .32), .035) * (YY > 7.5); mix(sst(.5, .7, noise(2.2, 2.2, 3)) * .35 * cv, (.42, .33, .22)); streaks(cv, (.34, .27, .18), .35, 4, .5)
    text("MERIDIAN", -22.4, 5.15, .55, (.68, .50, .20), .08, -.075, .1)
elif b in ("whale_back", "whale_tail"):
    hd = near((.050, .060, .075), .25); n1 = noise(.55, .55, 3, 6); mix(sst(.60, .68, n1) * .55 * hd, (.24, .25, .25)); mix(sst(.66, .70, noise(.9, .10, 7, 3)) * .5 * hd, (.33, .33, .32)); mix(sst(.45, .75, noise(1.8, .8, 9)) * .3 * hd, (.02, .035, .055))
    if b == "whale_back": l_, n_ = ndimage.label(M[..., 2] > .3); M[..., :3] *= ndimage.binary_dilation(l_ == 1 + np.argmax(ndimage.sum(M[..., 2] > .3, l_, range(1, n_ + 1))), iterations=2)[..., None]      # the whale, and nothing hanging over it
    if b == "whale_tail": q = np.abs(XX / 3.05); mix(sst(.50, .62, noise(.7, .5, 13, 5) + .22 * np.exp(-((q - .45) / .22) ** 2)) * .72 * hd * (YY > 2.3), (.50, .50, .48))
elif b == "containership":
    hull = near((.040, .17, .18), .24) * (YY < 9.2) * (YY > 1.) * (1 - sst(6.9, 7.2, YY) * (XX < 31)); streaks(hull, RUSTC, .75, 7, .22); patches(hull, RUSTC, .75, 5, 1.6, .58, .65)
    box = (YY > 7.3) * (XX > -26.5) * (XX < 33) * 1.; streaks(box, (.14, .08, .05), .55, 31, .2); patches(box, RUSTC, .5, 32, .9, .61, .67); text("TEN HUNDRED LINE", -24, 2.35, 1.9, (.72, .72, .66), .5, 0, .3)
    wh = near((.62, .61, .57), .07); streaks(wh, (.36, .20, .10), .5, 9, .2)
elif b == "pilot":
    hu = (YY > .3) * (YY < 1.0) * near((.030, .036, .050), .16); text("PILOT", -4.2, .42, .62, (.88, .86, .78), .2, 0, .15); streaks(near((.60, .36, .045), .12), (.30, .13, .03), .5, 7, .12)
elif b == "seaarch":
    st = near((.33, .25, .18), .06); mix(st * .5, (.20, .185, .17)); mix(sst(.45, .7, noise(9., .8, 3, 5)) * .5 * st, (.34, .29, .23)); mix(sst(3.4, .3, YY + 1.6 * noise(1.4, .9, 4)) * .85 * st, (.045, .062, .035)); streaks(st, (.62, .61, .56), .7, 8, .3, 15.5, 5.)
elif b in ("village", "quay"):
    li = near((.74, .65, .52), .07); streaks(li, (.42, .30, .19), .5, 9, .22); patches(li, (.55, .40, .26), .55, 10, 1.3, .60, .67); mix(sst(.5, .72, noise(2., 2., 12)) * .25 * li, (.70, .50, .36))
elif b == "maud":
    co = near((.60, .36, .045), .10); f = noise(.05, .16, 3, 4); mul(sst(.40, .66, f) * .55 * co, (.62, .55, .55)); mix(sst(.62, .75, noise(.10, .06, 5)) * .25 * co, (.72, .52, .14))
if name.startswith("sky/") and b != "moon":
    dp = load(sorted(glob.glob(f"{t}/a/*_depth.exr"))[-1])[..., 0]; hit = (dp < 5.9e4) & (dp > 1); z = np.where(hit, -(dp - np.median(dp[hit])), 0); z = z - np.percentile(z[hit], 4); k = z / max(np.percentile(z[hit], 96), .01)
    inn = cv2.distanceTransform(hit.astype(np.uint8), cv2.DIST_L2, 5) / H; w = noise(5, 2.2, 3, 5); fine = noise(1.6, .5, 5, 5)
    soft = .020 + .10 * sst(.38, .70, w); al = sst(0, 1, inn / soft + (fine - .5) * 1.1 * np.exp(-inn / soft)) * sst(.0, .012, inn)
    under = np.gradient(cv2.GaussianBlur(hit.astype(np.float32), (0, 0), H * .03), axis=0); thin = np.exp(-np.maximum(inn, 0) * 9) * .75 + .25 * (1 - np.clip(k, 0, 1))
    n1 = noise(3., 1.2, 8, 5)[..., None]; A[..., :3] = np.where(hit[..., None], np.array([.80, .79, .80]) * (.90 + .16 * n1), A[..., :3])
    M[..., 0] = 0; M[..., 1] = np.clip(thin * (.8 + .4 * w), 0, 1) * hit; M[..., 2] = al * hit
elif b == "moon":
    # the seas are darker rock: painted from the named basins, softened by noise
    r = np.hypot(XX, YY) / 5.; sea = np.zeros((H, W), np.float32); nn = noise(1.6, 1.6, 3, 5) - .5
    for x, y, a, c, s in ((-.42, .42, .30, .24, 1.), (.17, .45, .17, .15, 1.), (.36, .15, .19, .16, 1.), (.52, .02, .13, .17, .9), (.62, .27, .085, .07, 1.), (-.66, .10, .20, .42, .95), (-.26, -.26, .20, .13, .8), (-.52, -.38, .12, .11, .9), (.40, -.10, .10, .09, .7), (0, .80, .42, .035, .6), (.02, .10, .10, .07, .6)):
        d = np.sqrt(((XX / 5 - x) / a) ** 2 + ((YY / 5 - y) / c) ** 2) + nn * 1.5; sea = np.maximum(sea, s * (1 - sst(.72, 1.18, d)))
    A[..., :3] = np.array([.86, .84, .80]) * (1 - .50 * sea[..., None] * np.array([.94, 1., 1.05])) * (.92 + .22 * noise(.5, .5, 9, 5)[..., None])
    for x, y, l, amt in ((-.10, -.68, .80, .55), (-.32, .17, .26, .45), (-.60, .13, .18, .40), (-.68, .38, .12, .6)):
        dx, dy = XX / 5 - x, YY / 5 - y; R = np.hypot(dx, dy); th = np.arctan2(dy, dx); rays = .5 + .5 * np.cos(th * 11 + 3 * np.sin(th * 3 + x * 9)); rays = rays ** 3 * (.6 + .8 * noise(.35, .35, 11, 4))
        q = np.clip(rays * np.exp(-R / (l * .42)) * amt + .7 * amt * np.exp(-(R / .055) ** 2), 0, 1)[..., None]; A[..., :3] = A[..., :3] * (1 - q) + np.array([.97, .96, .93]) * q
    A[..., :3] *= (1 - .18 * r[..., None] ** 6)
elif b.startswith("swell"):
    # one length of sea: melts into the flat water below, dark at the ends so that repeats meet
    hit = M[..., 2] > .5; top = np.where(hit.any(0), y1 - hit.argmax(0) / S, y0); d = top[None] - YY; f = np.array([.050, .085, .125]) if b[-1] == "a" else np.array([.045, .080, .115])
    A[..., :3] = np.where(A[..., :3].min(2, keepdims=True) > .35, A[..., :3], A[..., :3] * .55 + f * .55 * (.7 + .7 * noise(2.6, .22, 6, 5)[..., None]))
    glass = np.exp(-np.maximum(d, 0) / .30); A[..., :3] += np.array([.015, .10, .115]) * (glass * sst(.35, .65, noise(1.8, .4, 4)))[..., None]
    lace = sst(.60, .70, noise(.55, .10, 21, 5)) * np.exp(-np.maximum(d, 0) / .55) * sst(.45, .60, noise(5., 5., 22, 2)); mix(lace * .75, (.70, .76, .78))
    M[..., 1] = np.clip(.75 * glass, 0, 1) * hit; M[..., 2] = M[..., 2] * sst(1., .25, d / (y1 - y0) * 1.25)
bg = M[..., 2] < .004; M[bg] = 0
save(pa, A); save(pm, M)
