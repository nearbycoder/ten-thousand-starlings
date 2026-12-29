#!/usr/bin/env python3
"""look.py card [card ...] [-w 1000] [-o out.png]   a rough picture of a marsh model in about a second, without bloodshot.
Left (or top): backlit, as in the game. Right (or below): plain colour. A thumbnail of the bare outline sits in the corner."""
import argparse, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import numpy as np, cv2, kit
def raster(k, W, ss=2):
    x0, y0, x1, y1 = k.b; s = W * ss / (x1 - x0); H = int((y1 - y0) * s); A = k.arrays(); Q, C, N, G, Z = [], [], [], [], []
    for i, (P, n, u, c, t) in A.items(): Q.append(P[t]); C.append(c[t].mean(1)); N.append(n[t].mean(1)); G.append(np.full(len(t), i)); Z.append(P[t][..., 2].max(1) * .5 + P[t][..., 2].mean(1) * .5)
    Q, C, N, G, Z = map(np.concatenate, (Q, C, N, G, Z)); lim = (x1 - x0) / 26
    for _ in range(9):   # big triangles sort badly: halve them
        L = np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2); b = L.max(1) > lim
        if not b.any(): break
        j = L[b].argmax(1); r = np.arange(len(j)); q = Q[b]; m = (q[r, j] + q[r, (j + 1) % 3]) / 2; q1, q2 = q.copy(), q.copy(); q1[r, (j + 1) % 3] = m; q2[r, j] = m; Q = np.concatenate([Q[~b], q1, q2]); C, N, G = [np.concatenate([a[~b], a[b], a[b]]) for a in (C, N, G)]
    Z = Q[..., 2].max(1) * .5 + Q[..., 2].mean(1) * .5; xy = np.round(np.stack([(Q[..., 0] - x0) * s, (y1 - Q[..., 1]) * s], -1) * 16).astype(np.int32); o = np.argsort(Z); I = np.zeros((H, W * ss), np.int32)
    for j in o: cv2.fillConvexPoly(I, xy[j], int(j) + 1, cv2.LINE_8, 4)
    m = I > 0; g = lambda a: np.where(m[..., None], a[np.maximum(I - 1, 0)], 0); return g(C), g(N), m, np.where(m, G[np.maximum(I - 1, 0)], -1), np.where(m, Z[np.maximum(I - 1, 0)], -99), len(C)
def picture(name, W=1000):
    rows = {r[1]: r for r in (l.rstrip('\n').split('\t') for l in open(HERE + '/bake.tsv')) if len(r) > 3}; r = rows[name]; k = kit.new(int(r[0]), [float(q) for q in r[2].split(',')]); C, N, m, G, Z, n = raster(k, W); N = np.where(N[..., 2:] < 0, -N, N)
    ao = np.clip(1 - np.maximum(cv2.GaussianBlur(np.where(m, Z, Z[m].min()).astype(np.float32), (0, 0), 9) - Z, 0) * 2.2, .25, 1)[..., None]; H = m.shape[0]; look = np.array([kit.LOOK[i][2] for i in range(16)] + [0]); em = (G == kit.GLOW)[..., None]
    sky = np.array((1., .66, .42)) * (1 - np.linspace(1, 0, H)[:, None, None] * .45); amb = np.array((.30, .30, .36)) * (.7 + .5 * N[..., 1:2]); rim = np.clip(N[..., :1] * .5 + N[..., 1:2] * .3 - N[..., 2:] * .75 + .42, 0, 1) ** 1.6 * np.array((3.2, 1.7, .8)) * .6
    L = C * (amb + rim) * ao * 1.3 + C * look[G][..., None] * np.array((3., 1.6, .7)) * .5; L = np.where(em, (1.4, .8, .3), L); f = lambda a: np.clip(a, 0, 1) ** .4545; q = m[..., None]; lit = f(np.where(q, L, sky)); flat = f(np.where(q, C * ao * (.75 + .25 * N[..., 1:2]) * 1.2, .4))
    dn = lambda a: cv2.resize(a.astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); lit, flat = dn(lit), dn(flat); t = cv2.resize(lit, (96, max(8, int(96 * H / m.shape[1]))), interpolation=cv2.INTER_AREA); lit[4:4 + t.shape[0], 4:100][:lit.shape[0] - 4] = t[:lit.shape[0] - 4]
    print(name, n, 'triangles', 'hit left %d right %d bottom %d top %d' % (m[:, 0].sum(), m[:, -1].sum(), m[-1].sum(), m[0].sum())); return np.concatenate([lit, flat], 0 if m.shape[1] > H * 1.2 else 1)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='+'); p.add_argument('-w', type=int, default=1000); p.add_argument('-o'); a = p.parse_args(); d = a.o or os.path.join(HERE, '../../build/cards/marsh'); 
    for n in a.names:
        q = a.o if a.o and a.o.endswith('.png') else f'{d}/look_{n}.png'; os.makedirs(os.path.dirname(os.path.abspath(q)), exist_ok=True); cv2.imwrite(q, (picture(n, a.w)[..., ::-1] * 255).astype(np.uint8))
