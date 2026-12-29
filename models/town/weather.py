#!/usr/bin/env python3
"""weather.py AOVDIR x0,y0,x1,y1 [--mask DIR] [--soot .5] [--damp 1.2] [--moss .4] [--salt .3] [--seed 1]
A hundred and fifty years of rain on a rendered card, before it is painted: soot in broad clouds and under
every ledge, tears running down from sills and copings, pale salt where water comes through brick, a wet dark
foot. Works on the albedo, diffuse and roughness EXRs in place. Lit glass is left alone."""
import argparse, glob, os, sys
import numpy as np, cv2, OpenEXR
p = argparse.ArgumentParser(); p.add_argument("dir"); p.add_argument("bounds"); p.add_argument("--mask")
for n, d in (("soot", .5), ("damp", 1.2), ("moss", .35), ("salt", .3), ("wall", .25)): p.add_argument("--" + n, type=float, default=d)
p.add_argument("--seed", type=int, default=1); p.add_argument("--wrap", action="store_true", help="both ends alike, whatever the seed: the card stands next to itself"); a = p.parse_args()
x0, y0, x1, y1 = [float(q) for q in a.bounds.split(",")]; rng = np.random.default_rng(a.seed); ends = np.random.default_rng(77)
def path(d, n):
    h = sorted(glob.glob(os.path.join(d, f"*{n}.exr")), key=os.path.getmtime); return h[-1] if h else None
def read(f):
    ch = OpenEXR.File(f).channels()
    q = ch["RGB"].pixels if "RGB" in ch else ch["RGBA"].pixels if "RGBA" in ch else np.dstack([ch[c].pixels for c in "RGB" if c in ch] or [next(iter(ch.values())).pixels] * 3)
    q = np.nan_to_num(np.asarray(q, np.float32), posinf=0, neginf=0); return q[..., :3].copy() if q.ndim == 3 else np.dstack([q] * 3)
def write(f, q):
    t = f + ".tmp"; OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": q.astype(np.float32)}).write(t); os.replace(t, f)
fa, fd, fn, fz, fr = [path(a.dir, n) for n in ("albedo", "diffuse", "normal", "depth", "roughness")]
if not fa or not fn or not fz: sys.exit("weather.py: no passes in " + a.dir)
if os.path.exists(os.path.join(a.dir, "weathered")): sys.exit(0)
alb, nrm, dep = read(fa), read(fn), read(fz)[..., 0]; H, W = dep.shape; ppm = W / (x1 - x0)
def noise(sx, sy, octv=3):
    """soft noise with features sx by sy metres"""
    out = np.zeros((H, W), np.float32); amp = 1.; tot = 0
    for o in range(octv):
        gw, gh = max(2, int((x1 - x0) / sx * 2 ** o) + 2), max(2, int((y1 - y0) / sy * 2 ** o) + 2)
        g = rng.uniform(0, 1, (gh, gw)).astype(np.float32)
        if a.wrap and gw > 2: e = ends.uniform(0, 1, (gh, 1)).astype(np.float32); g[:, :1] = e; g[:, -1:] = e
        out += amp * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= .55
    return np.clip(out / tot, 0, 1)
def sst(lo, hi, q): t = np.clip((q - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
hit = dep > 1e-3; Y = (y1 - (np.arange(H, dtype=np.float32) + .5) / ppm)[:, None]
nl = np.maximum(np.linalg.norm(nrm, axis=2), 1e-5); ny, nz = nrm[..., 1] / nl, np.abs(nrm[..., 2]) / nl
face = sst(.5, .85, nz) * hit                                    # what stands upright and faces us
# a ledge is where the surface steps back below: water gathers there and drips
step = max(1, int(.05 * ppm)); near = np.where(hit, dep, 0)
back = np.zeros((H, W), np.float32); back[step:] = np.where(hit[step:] & hit[:-step], near[step:] - near[:-step], 0)
ledge = np.clip(sst(.03, .16, back) * (back < 2.5), 0, 1)
gate = sst(.50, .72, noise(.22, 30, 2)); fine = noise(.09, 2.5, 2)
run = np.zeros((H, W), np.float32); under = np.zeros((H, W), np.float32); acc = np.zeros(W, np.float32); ac2 = acc.copy()
long = np.exp(-1 / (ppm * (.5 + 1.9 * noise(.3, 60, 1)[0]))); short = np.exp(-1 / (ppm * .28))
for y in range(H):
    acc = np.where(hit[y], np.maximum(acc * long, ledge[y] * gate[y]), 0); ac2 = np.where(hit[y], np.maximum(ac2 * short, ledge[y]), 0); run[y] = acc; under[y] = ac2
run = cv2.GaussianBlur(run, (0, 0), max(.6, .012 * ppm)) * (.45 + .9 * fine); under = cv2.GaussianBlur(under, (0, 0), max(.6, .02 * ppm))
cloud = sst(.42, .74, noise(5.5, 4.0, 4)); high = sst(0, 1, (Y - y0) / (y1 - y0))
soot = np.clip(a.soot * (.62 * cloud + .55 * under * (.5 + .7 * noise(.8, .8)) + .85 * run + .22 * high * cloud), 0, .86) * (.35 + .65 * face)
foot = np.exp(-np.maximum(Y - max(y0, 0), 0) / max(a.damp, .05)) * (.55 + .8 * noise(1.1, .7)); foot = np.clip(foot, 0, 1) * (a.damp > 0) * face
moss = a.moss * sst(.45, .8, noise(1.4, .5, 4)) * np.clip(foot * 1.7, 0, 1)
salt = a.salt * sst(.62, .82, noise(.55, 1.6, 4)) * sst(.60, .74, noise(4.5, 5.0, 2)) * face * (1 - cloud * .7)
warm = 1 + a.wall * (noise(3.2, 2.4, 3) - .5)[..., None] * np.array([1.2, .75, .45], np.float32)
keep = np.ones((H, W), np.float32)
if a.mask and path(a.mask, "lit"): pass
lum = alb @ np.array([.2126, .7152, .0722], np.float32)
sat = (alb.max(2) - alb.min(2)) / np.maximum(alb.max(2), 1e-4)
keep *= 1 - sst(.42, .62, lum) * .85                             # lit rooms, white paint and lettering stay cleaner
keep *= 1 - sst(.55, .8, alb[..., 0]) * .8
def dirt(q, light=1.):
    s = (soot * keep)[..., None]; m = (moss * keep)[..., None]; f = (foot * keep)[..., None]; w = (salt * keep)[..., None]
    q = q * (1 + (warm - 1) * keep[..., None]); q = q * (1 - s * np.array([.86, .80, .74], np.float32)) + light * s * np.array([.010, .010, .013], np.float32)
    q = q * (1 - .46 * f); q = q * (1 - m * .8) + light * m * np.array([.045, .062, .022], np.float32)
    return q * (1 - w * .5) + light * w * .5 * np.array([.40, .37, .34], np.float32)
joint = alb.min(2) > .96                                         # bloodshot's white joints: cards.py sorts these out, leave them
new = np.where((joint | ~hit)[..., None], alb, dirt(alb))
if fd:
    dif = read(fd); light = np.clip(dif / np.maximum(alb, .006), 0, 4).mean(2, keepdims=True)
    light = np.where(joint[..., None], np.median(light[hit & ~joint]) if (hit & ~joint).any() else 1, light)
    write(fd, np.where(joint[..., None], np.maximum(dirt(dif, light), 0), np.where(hit[..., None], dif / np.maximum(alb, .006) * np.maximum(new, .006), dif)))
write(fa, new)
if fr:
    r = read(fr); wet = np.clip(foot * .7 + run * .5 + .25 * sst(.5, .9, ny), 0, .75) * hit; write(fr, r * (1 - wet[..., None]))
open(os.path.join(a.dir, "weathered"), "w").close()
print("weathered", os.path.basename(os.path.dirname(a.dir.rstrip("/"))), W, H)
