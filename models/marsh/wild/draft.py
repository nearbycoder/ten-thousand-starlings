"""Seeing a Sheet without a path tracer, in seconds and on one core: every triangle's number is drawn at four times the finished size,
colours, normals and translucency are read back through it, and soft sky light comes from a grid of how thick the growth is.
Returns what wild.gather() returns, so the painter does not know the difference."""
import math
import numpy as np, cv2
import cards
from grow import unit

def flat(S):
    P, N, C, M, R, I, n = [], [], [], [], [], [], 0
    for sl, a in enumerate(S.q):
        for p, nn, c, m, i in a: P.append(p); N.append(nn); C.append(c); M.append(m[:, :2]); R.append(np.full(len(p), S.ROUGH[sl], np.float32)); I.append(i.astype(np.int64) - int(i.min()) + n); n += len(p)
    return [np.concatenate(q) for q in (P, N, C, M, R, I)]
def sky(P, N, I, cell, gain):
    """Soft light from an even sky, brighter overhead, through the thickness of everything in the way."""
    from scipy.ndimage import map_coordinates, gaussian_filter
    lo, hi = P.min(0) - cell * 2, P.max(0) + cell * 2; n = np.ceil((hi - lo) / cell).astype(int) + 1; t = P[I]; c = t.mean(1); ar = .5 * np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); g = np.zeros(n, np.float32); ix = tuple(((c - lo) / cell).astype(int).T); np.add.at(g, ix, ar / cell ** 3 * .25 * gain); g = gaussian_filter(np.minimum(g, 4 / cell), .7)
    q = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), 0).astype(np.float32); E = np.zeros(n, np.float32); W = 0.; up = np.zeros(tuple(n) + (3,), np.float32)
    for el in (8, 35, 65):
        for az in np.arange(6) * 60. + el * 1.7:
            e, a = math.radians(el), math.radians(az); d = np.array([math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)]); L = (.62 + .53 * math.sin(e)) * math.cos(e) ** .5; tau = 0; s = .9
            for k in range(11): st = .9 * 1.32 ** k; tau = tau + map_coordinates(g, [q[j] + d[j] * s for j in range(3)], order=1, mode='constant') * st * cell; s += st
            T = np.exp(-tau) * L; E += T; W += L; up += T[..., None] * d.astype(np.float32)
    v = ((P - lo) / cell).T; Ev = map_coordinates(E / W, v, order=1); dv = np.stack([map_coordinates(up[..., j] / W, v, order=1) for j in range(3)], 1); return np.clip(Ev * .62 + .75 * np.maximum((N * dv).sum(1), 0) + .06, .02, 1.3).astype(np.float32)
def look(S, W, H, k=4, cell=None, gain=1., thin=1.):
    x0, y0, x1, y1 = S.b; P, N, C, M, R, I = flat(S); N = unit(N); N = np.where(N[:, 2:3] < 0, -N, N).astype(np.float32); cell = cell or max(np.ptp(P[:, 0]), np.ptp(P[:, 1])) / 170; E = sky(P, N, I, cell, gain)
    sx, sy = W * k / (x1 - x0), H * k / (y1 - y0); q = np.stack([(P[:, 0] - x0) * sx - .5, (y1 - P[:, 1]) * sy - .5], 1).astype(np.float32); o = np.argsort(P[I][..., 2].mean(1), kind='stable'); I = I[o]; t = np.round(q[I] * 16).astype(np.int32); im = np.full((H * k, W * k), -1, np.int32); f = cv2.fillConvexPoly
    for j, a in enumerate(t): f(im, a, j, 8, 4)
    out = np.zeros((H, W, 12), np.float32); T = I; A = np.concatenate([C * 1., (C * E[:, None]), N, M, P[:, 2:3]], 1).astype(np.float32)   # 3 colour, 3 lit colour, 3 normal, emission, through, depth
    ex = np.zeros((H, W, 3), np.float32); B = np.stack([E, R], 1)
    for r in range(0, H, 48):
        b = im[r * k:(r + 48) * k]; h = b >= 0; yy, xx = np.nonzero(h); i = T[b[yy, xx]]; p = q[i]; X, Y = xx.astype(np.float32), (yy + r * k).astype(np.float32); d = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1]); d = np.where(np.abs(d) < 1e-6, 1e-6, d)
        u = np.clip(((X - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (Y - p[:, 0, 1])) / d, 0, 1); v = np.clip(((p[:, 1, 0] - p[:, 0, 0]) * (Y - p[:, 0, 1]) - (X - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1])) / d, 0, 1); w = np.clip(1 - u - v, 0, 1); s = u + v + w; w, u, v = [z / s for z in (w, u, v)]
        for src, dst in ((A, out), (B, ex)):
            z = np.zeros(b.shape + (dst.shape[2],), np.float32); c = src[i[:, 0]] * w[:, None] + src[i[:, 1]] * u[:, None] + src[i[:, 2]] * v[:, None]; z[yy, xx, :c.shape[1]] = c
            if dst is ex: z[yy, xx, 2] = 1
            dst[r:r + 48] = z.reshape(b.shape[0] // k, k, W, k, -1).mean((1, 3))
    a = ex[..., 2]; m = np.maximum(a, 1e-4)[..., None]; out /= m; e = ex[..., 0] / m[..., 0]; ok = np.clip(a, 0, 1); bl = lambda x: cards.bleed(x, ok)
    lit = bl(out[..., 3:6]); e = bl(np.dstack([e] * 3)); col = lit / np.maximum(e, .02); hit = (a > 0)
    al = 1 - (1 - np.clip(a, 0, 1)) ** thin if thin != 1 else a
    return np.clip(col, .002, .95), lit, bl(out[..., 6:9]), 3000 - bl(np.dstack([out[..., 11]] * 3))[..., 0], bl(np.dstack([ex[..., 1:2] / m] * 3)), al.astype(np.float32), np.zeros_like(a), (np.clip(out[..., 10], 0, 1) * hit).astype(np.float32)
