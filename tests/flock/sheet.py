# Contact sheets of the raw frames the harness wrote: near-black birds on a dusk sky, sized as the game would size them.   sheet.py <dir> [cols] [names...]
import sys, os, struct, numpy as np, cv2
d = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 3; names = sys.argv[3:]
SH = 'Loose Ball Ribbon Sheet Spiral Bloom'.split(); W, H = 480, 270; SS = 2
yy = np.linspace(0, 1, H * SS)[:, None, None]; sky = (np.array([[150, 128, 118]]) * (1 - yy) + np.array([[130, 178, 238]]) * yy).repeat(W * SS, 1)
def frame(b, view, cy, info):
    t, lx, ly, cx, my, shape, q, el, tight, sp = info; im = sky.copy().astype(np.uint8); k = H * SS / view; n = len(b)
    y0 = max(-view * 0.05, cy - view / 2); wing = np.interp(np.log10(max(n, 1)), [0, 1, 2.3, 3.3, 4], [1, .9, .62, .44, .38])
    order = np.argsort(-b[:, 2]); b = b[order]; z = b[:, 2]; per = 1 / (1 + z / (view * 1.866))
    X = (b[:, 0] - cx) * k * per + W * SS / 2; Y = H * SS - ((b[:, 1] - y0)) * k * per
    v = b[:, 3:6]; s = np.linalg.norm(v, axis=1) + 1e-4; f = v / s[:, None]; up = np.array([0, 1, 0.0]); r = np.cross(up, f); r /= np.linalg.norm(r, axis=1)[:, None] + 1e-4; u = np.cross(f, r); c, sn = np.cos(b[:, 6])[:, None], np.sin(b[:, 6])[:, None]; r2 = r * c + u * sn; u2 = u * c - r * sn
    flap = np.sin(b[:, 9] * 6.283)[:, None] * 0.55 * (1 - np.clip(b[:, 8], 0, 1))[:, None] + 0.1; L = wing * 0.5 * k; sh = b[:, 7]
    tipA = (r2 * np.cos(flap) + u2 * np.sin(flap)) * L; tipB = (-r2 * np.cos(flap) + u2 * np.sin(flap)) * L; nose = f * L * 0.42; F = 16
    P = lambda a, bb: np.stack([(X + a[:, 0]) * F, (Y - a[:, 1]) * F], 1).astype(np.int32)
    a, m, e, no, ta = P(tipA - f * L * .25, 0), P(nose * .5, 0), P(tipB - f * L * .25, 0), P(nose, 0), P(-nose * 1.2, 0); bk = P(-nose * .35, 0)
    base = np.array([62, 44, 44]); th = max(1, int(L * 0.16))
    for i in range(n):
        if not (-50 < X[i] < W * SS + 50 and -50 < Y[i] < H * SS + 50): continue
        col = tuple(int(q) for q in base * (1 - sh[i]) * (0.8 + 0.25 * (z[i] > 0)) + np.array([8, 4, 6]) * sh[i])
        cv2.fillPoly(im, [np.array([a[i], m[i], e[i], bk[i]])], col, cv2.LINE_AA, 4); cv2.line(im, tuple(no[i].tolist()), tuple(ta[i].tolist()), col, th, cv2.LINE_AA, 4)
    wy = int(H * SS + y0 * k)
    if wy < H * SS: im[wy:] = (im[wy:] * 0.6).astype(np.uint8)
    cv2.circle(im, (int((lx - cx) * k + W * SS / 2), int(H * SS - (ly - y0) * k)), 7, (60, 90, 255), 2, cv2.LINE_AA)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{t:.2f}s {SH[shape]} {q:.2f} el{el:.1f} ti{tight:.2f} v{sp:.0f}', (5, 11), 0, 0.33, (30, 30, 30), 1, cv2.LINE_AA); return im
def one(p):
    raw = open(p, 'rb').read(); n, shots = struct.unpack_from('ii', raw); view, cy = struct.unpack_from('ff', raw, 8); o = 16; ims = []
    for s in range(shots):
        info = struct.unpack_from('fffffiffff', raw, o); o += 40; b = np.frombuffer(raw, np.float32, n * 10, o).reshape(n, 10).astype(np.float64); o += n * 40; ims.append(frame(b, view, cy, info))
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    out = np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]); cv2.imwrite(p[:-4] + '.png', out)
if __name__ == '__main__':
    from multiprocessing import Pool
    fs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith('.raw') and (not names or f[:-4] in names)]
    with Pool(8) as p: p.map(one, fs, 1)
