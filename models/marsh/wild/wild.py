#!/usr/bin/env python3
"""The wild cards of the marsh: grown here, seen by bloodshot (marshwild.blood), painted by tools/cards.py.
  wild.py [-s .5 size] [--over 3] [--peek] [-j 2] name ...
BS=<bloodshot checkout with target/marshwild built>. HEAVY=<command put before every trace>."""
import argparse, os, shlex, shutil, subprocess, sys, time, zlib, json
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..'); sys.path[:0] = [HERE, ROOT + '/tools']
WORK = os.path.expanduser('~/idle8/tts-work'); BS = os.environ.get('BS', WORK + '/bs-wild'); HEAVY = shlex.split(os.environ.get('HEAVY', WORK + '/heavy.sh' if os.path.exists(WORK + '/heavy.sh') else ''))
import cards, grow
# name: bounds, longest side, module, brush options
CARDS = {
 'reeds_a': ((-3.8, -.4, 4.1, 3.7), 1280, 'reeds', dict(stroke=.55, detail=1.5, ragged=.25)),
 'reeds_b': ((-2.6, -.4, 3.2, 3.4), 1024, 'reeds', dict(stroke=.55, detail=1.5, ragged=.25)),
 'alder': ((-4.6, -.6, 4.6, 9.6), 1408, 'trees', dict(gain=1.7, stroke=.6, detail=1.5, ragged=.35, over=2., thin=1.12)),
 'willow': ((-4.8, -.6, 4.8, 7.6), 1408, 'trees', dict(gain=1.6, stroke=.6, detail=1.5, ragged=.35, over=2., thin=1.35)),
 'reeds_c': ((-4., -.4, 4.3, 2.4), 1280, 'reeds', dict(stroke=.55, detail=1.5, ragged=.25)),
 'reeds_far': ((-10, -.4, 10, 2.9), 2048, 'reeds', dict(stroke=.55, detail=1.5, ragged=.3, over=2., thin=1.1)),
 'sedge_a': ((-3.2, -.5, 3.4, 2.6), 1024, 'reeds', dict(stroke=.6, detail=1.5, ragged=.3)),
 'sedge_b': ((-3., -.5, 3.4, 2.9), 1024, 'reeds', dict(stroke=.6, detail=1.5, ragged=.3)),
 'treeline': ((-30, -.3, 30, 11.5), 2048, 'land', dict(gain=1.3, stroke=.6, detail=1.4, ragged=.4, over=2., thin=.92)),
 'hills': ((-80, -.5, 80, 20), 2048, 'land', dict(stroke=.9, detail=1.1, ragged=.6, over=2., thin=1.3)),
 'turf': ((-2.9, -2.9, 2.9, 2.9), 768, 'land', dict(ground=1, stroke=.7, detail=1.4, over=2.)),
 'mud': ((-2.9, -2.9, 2.9, 2.9), 768, 'land', dict(ground=1, stroke=.8, detail=1.3, over=2.)),
 'wetmud': ((-2.9, -2.9, 2.9, 2.9), 768, 'land', dict(ground=1, stroke=.8, detail=1.3, over=2.)),
 'scrub': ((-4.4, -.6, 4.4, 3.6), 1280, 'trees', dict(gain=1.6, stroke=.6, detail=1.5, ragged=.35, over=2., thin=1.3)),
}
def options(kw):
    d = dict(stroke=1., detail=1., relief=1., ragged=1.1, jitter=1., angle=None, gain=1., sat=1.06, seed=1); d.update({k: v for k, v in kw.items() if k in d}); return argparse.Namespace(**d)
def trace(d, w, h):
    """Both passes under the same soft sky: 0 is the paint, 1 the same shapes coloured (light given off, light let through, 1). One visit to the queue for the two."""
    sh = ' && '.join(f'TTS_WILD="$D/{m}.bin" BLOODSHOT_AOV={"diffuse" if m else "diffuse,normal,depth,roughness"} BLOODSHOT_AOV_DIR="$D/{"am"[m]}" ./target/marshwild --size {w}x{h} --scale 1 --still "$D/{m}.png" --at f0' for m in (0, 1))
    r = subprocess.run(HEAVY + ['bash', '-c', sh], cwd=BS, env=dict(os.environ, D=d), capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout[-800:] + r.stderr[-1500:])
def cover(S, W, H, k=5):
    """How much of every finished pixel the shapes fill, from their own outlines: thinner than a ray can say."""
    x0, y0, x1, y1 = S.b; im = np.zeros((H * k, W * k), np.uint8); sx, sy = W * k / (x1 - x0), H * k / (y1 - y0)
    for a in S.q:
        for P, N, C, M, I in a:
            t = P[I - I.min()]; T = np.round(np.stack([(t[..., 0] - x0) * sx - .5, (y1 - t[..., 1]) * sy - .5], -1) * 16).astype(np.int32)
            for q in T: cv2.fillConvexPoly(im, q, 255, cv2.LINE_8, 4)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def gather(S, d, W, H, thin=1.):
    """Finished-size pictures out of the two passes. A pixel shared by ten hairs keeps the true mean of the ten: every value is a ratio of light."""
    D, E = cards.aov(d + '/a', 'diffuse', True), cards.aov(d + '/m', 'diffuse', True); n, dep, rg = cards.aov(d + '/a', 'normal', True), cards.aov(d + '/a', 'depth', True)[..., 0], cards.aov(d + '/a', 'roughness', True)[..., 0]
    x0, y0, x1, y1 = S.b; h, w = dep.shape; c = (w - h * (x1 - x0) / (y1 - y0)) / 2      # the camera goes by height, so whole pixels leave the sides a hair too wide or too narrow: at this scale that cuts stems
    fit = lambda q: cv2.warpAffine(q, np.float32([[(w - 2 * c - 1) / (w - 1), 0, c], [0, 1, 0]]), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    near = lambda q: cv2.warpAffine(q, np.float32([[(w - 2 * c - 1) / (w - 1), 0, c], [0, 1, 0]]), (w, h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    if abs(c) > .2: D, E, n, dep, rg = fit(D), fit(E), near(n), near(dep), near(rg)
    hit = (dep < 5e4).astype(np.float32); lo = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA); n = np.where(n[..., 2:3] < 0, -n, n)
    a = cover(S, W, H); D, E, h = lo(D), lo(E), lo(hit); e = np.maximum(E[..., 2], 1e-4); w = (E[..., 2] > 2e-3).astype(np.float32); al = np.where(w > 0, a, 0)
    col = cards.bleed(np.clip(D / e[..., None] * 1.05, .002, .95), w * np.clip(al, .02, 1)); tr = np.clip(E[..., 1] / e, 0, 1) * (w > 0); em = np.clip((E[..., 0] / e - .006) * 1.01, 0, 1) * (w > 0); hh = np.maximum(h, 1e-3)
    sky = E[..., 2] / np.maximum(a, .02); sky = cards.bleed(np.dstack([sky] * 3), al)
    N = cards.bleed(lo(n * hit[..., None]) / hh[..., None], np.minimum(h, al)); dp = cards.bleed(np.dstack([lo(dep * hit) / hh] * 3), np.minimum(h, 1))[..., 0]; r = cards.bleed(np.dstack([lo(rg * hit) / hh] * 3), h)[..., 0]
    if thin != 1: al = 1 - (1 - np.clip(al, 0, 1)) ** thin
    return col, col * sky, N, dp, np.dstack([r] * 3), al.astype(np.float32), np.where(em < .02, 0, em).astype(np.float32), tr.astype(np.float32)
def info(n, b, W, H):
    q = dict(card='marsh/' + n, size=[W, H], aspect=round(H / W, 4), w=round(b[2] - b[0], 3), h=round(b[3] - b[1], 3), x=round((b[0] + b[2]) / 2, 3), y=round(b[1], 3)); json.dump(q, open(f'{cards.PREV}/marsh/{n}.json', 'w')); return q
def tuck(S):
    """A blade that would be cut by the side of the picture is drawn in, the outer part only, so every card ends in air."""
    c = (S.b[0] + S.b[2]) / 2; lim = (S.b[2] - S.b[0]) / 2 * .988; knee = lim * .72
    for s in (-1, 1):
        far = max((float((s * (a[0][..., 0] - c))[a[0][..., 1] > S.b[1]].max(initial=0.)) for q in S.q for a in q), default=0.)
        if far <= lim: continue
        for q in S.q:
            for a in q: d = s * (a[0][..., 0] - c); m = d > knee; a[0][..., 0][m] = (c + s * (knee + (d[m] - knee) * (lim - knee) / (far - knee))).astype(a[0].dtype)
def make(n, a):
    b, size, mod, kw = CARDS[n]; t = time.time(); S = grow.Sheet(b); getattr(__import__(mod), n)(np.random.default_rng(zlib.crc32(n.encode())), S); tuck(S) if mod == 'reeds' and n != 'reeds_far' else None; s = f'{n} {S.tris()} triangles, grown {time.time() - t:.1f}s'; b = S.b
    os.makedirs(cards.PREV + '/marsh', exist_ok=True)
    if a.peek: S.peek(f'{cards.PREV}/marsh/{n}_peek.png', a.wide); print(s, f'peek {time.time() - t:.1f}s', flush=True); return
    ground = kw.get('ground'); w, h = b[2] - b[0], b[3] - b[1]; k = size * a.s / max(w, h); W, H = [int(round(q * k / 4)) * 4 for q in (w, h)]; o = kw.get('over', a.over); d = f'{BS}/target/wk/{n}'
    if ground: W = H = int(round(size * a.s * 1.22))
    if a.draft: import draft; v = draft.look(S, W, H, 3 if ground else 4, thin=kw.get('thin', 1.)); t1 = t
    elif not a.again:
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d); S.save(f'{d}/0.bin', a.spp, 0)
        for i, sl in enumerate(S.q): S.q[i] = [(P, N, np.concatenate([np.clip(M, .004, .97), np.full((len(M), 1), .97, np.float32)], 1), M, I) for P, N, C, M, I in sl]
        S.save(f'{d}/1.bin', a.spp, 0); trace(d, int(W * o) // 2 * 2, int(H * o) // 2 * 2)
        for m in (0, 1): os.remove(f'{d}/{m}.bin')
    if not a.draft: t1 = time.time(); v = gather(S, d, W, H, kw.get('thin', 1.))
    op = options(kw); base = f'{cards.CARDS}/marsh/{n}'
    if ground: return print(s, ground_out(v, op, base, int(size * a.s), n), f'traced {t1 - t:.0f}s all {time.time() - t:.0f}s', flush=True)
    col, al, nr, ex = cards.finish(*v, op); ex[..., 0] = np.where(ex[..., 0] < .03, 0, ex[..., 0]) if kw.get('glow') else 0
    cut = [round(float(q.max()), 2) for q in (al[:H * 3 // 4, 0], al[:H * 3 // 4, -1], al[0])]; print('  touching the frame (left, right, top):', cut) if max(cut) > .15 and n not in ('hills', 'treeline') else None
    cards.put(base + '_col.png', np.dstack([col, al])); cards.put(base + '_nrm.png', nr); cards.put(base + '_ext.png', cv2.resize(ex.astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA)); print(s, info(n, b, W, H), f'traced {t1 - t:.0f}s all {time.time() - t:.0f}s', flush=True)
def ground_out(v, op, base, N, n):
    """The patch repeats every N pixels by its own shapes, so the overlap only has to hide the brush."""
    v = list(v); v[5] = np.ones_like(v[5]); col, al, nr, ex = cards.finish(*v, op, ground=True); m = v[5].shape[0] - N
    def one(x):
        t = cards.sst(.2, .8, np.linspace(0, 1, m, dtype=np.float32)).reshape(-1, *[1] * (x.ndim - 1)); o = x[:N].copy(); o[:m] = x[:m] * t + x[N:N + m] * (1 - t); return o
    tile = lambda x: np.swapaxes(one(np.swapaxes(one(x.astype(np.float32)), 0, 1)), 0, 1)
    cards.put(base + '_col.png', np.dstack([tile(col), np.ones((N, N), np.float32)])); cards.put(base + '_nrm.png', tile(nr)); ex[..., 0] = 0; cards.put(base + '_ext.png', cv2.resize(tile(ex), (N // 2, N // 2), interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'{cards.PREV}/marsh/{n}.png', np.tile(cv2.imread(base + '_col.png'), (2, 2, 1))); return N
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('names', nargs='*'); p.add_argument('-s', type=float, default=1., help='share of the finished size, .5 for a quick look'); p.add_argument('--over', type=float, default=2.5); p.add_argument('--spp', type=int, default=16); p.add_argument('--peek', action='store_true'); p.add_argument('--wide', type=int, default=1400); p.add_argument('--draft', action='store_true', help='no bloodshot: draft.py, seconds, no slot needed'); p.add_argument('--again', action='store_true', help='paint the last trace again'); a = p.parse_args()
    for n in a.names or CARDS: make(n, a)
