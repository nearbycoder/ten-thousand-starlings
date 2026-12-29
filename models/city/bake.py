#!/usr/bin/env python3
"""City cards: sheet -> bloodshot (night sky pass, window light pass) -> tools/cards.py painter.
  bake.py [--scale 1.4] [--spp 64] [--raw] name ...      raw: only a quick look at the render
Set BS to a bloodshot checkout that holds target/ttscity."""
import sys, os, subprocess, json, argparse, shutil, types, time
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
import cards as T
BS = os.environ.get('BS', os.path.expanduser('~/idle8/tts-work/bs-city')); OUT = os.path.join(BS, 'target/tts')

def get(name):
    import cards_a, cards_b
    for m in (cards_a, cards_b):
        if hasattr(m, name): return getattr(m, name)()
    sys.exit('no card ' + name)

def render(s, scale, spp):
    d = os.path.join(OUT, s.name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/aov'); sheet = d + '/sheet.bin'
    s.px = int(s.px * scale); s.spp = spp or s.spp; info = s.save(sheet); ev = lambda v: int(v) // 2 * 2; w, h = ev(info['pw']), ev(info['ph'])
    env = dict(os.environ, TTS_SHEET=sheet, BLOODSHOT_AOV='albedo,normal,depth,roughness,diffuse', BLOODSHOT_AOV_DIR=d + '/aov')
    t = time.time(); r = subprocess.run([BS + '/target/ttscity', '--size', f'{w}x{h}', '--scale', '1', '--stills', d + '/st', '--at', 'f0,f1', '--negative'], cwd=BS, env=env, capture_output=True, text=True)
    if r.returncode or not os.path.exists(d + '/st/f1.exr'): print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit(1)
    print(s.name, f'{w}x{h}', f'{time.time() - t:.1f}s', len(s.w), 'parts', flush=True); json.dump(info, open(d + '/info.json', 'w')); return info

def unmix(alb, dep):
    """Bloodshot writes plain white where one pixel holds two things; give those pixels to a neighbour or every edge is drawn in chalk."""
    hit = dep < 5.9e4; white = alb.min(2) > .97
    return np.where((hit & white)[..., None], T.bleed(alb, (hit & ~white).astype(np.float32)), alb).astype(np.float32)

def bake(name, a):
    s = get(name); size = s.px; d = os.path.join(OUT, name); info = json.load(open(d + '/info.json')) if a.post else render(s, a.scale, a.spp)
    if s.opts.get('ground'): return ground(s, d)
    g = lambda t, n: T.exr(f'{d}/aov/{t}_{n}.exr')
    alb, nrm, dep, rgh, dif = g('f0', 'albedo'), g('f0', 'normal'), g('f0', 'depth')[..., 0], g('f0', 'roughness'), g('f0', 'diffuse')
    alb = unmix(alb, dep)
    # what the sky delivers with the paint divided out: open to it = 1, tucked away = 0 (from the beauty, so brass counts too)
    sky = np.maximum(T.exr(d + '/st/f0.exr'), 0); q = cv2.medianBlur(np.clip(T.lum(sky) / np.maximum(T.lum(alb), .03), 0, 1.05).astype(np.float32), 5)
    lit = np.maximum(T.exr(d + '/st/f1.exr'), 0); alpha = (dep < 5.9e4).astype(np.float32); H, W = alpha.shape
    # light, softened just enough to lose the grain in the spill but not the glazing bars
    mx = lit.max(2); lit = np.where((mx < .25)[..., None], cv2.bilateralFilter(lit.astype(np.float32), 9, .05, 4), lit); mx = lit.max(2)
    hue = lit / np.maximum(mx, 1e-4)[..., None]; k = np.clip((mx - .02) / .20, 0, 1)[..., None]
    emit = np.clip(1 - np.exp(-mx * s.opts.get('gain', 1.15)), 0, 1) * alpha
    glowcol = hue ** .85 * np.clip(.30 + .55 * np.clip(mx, 0, 1.2), 0, .95)[..., None]
    alb = alb * (1 - k) + glowcol * k
    if s.opts.get('dim'): alb = alb * s.opts['dim']
    q = q * (1 - k[..., 0]) + k[..., 0]      # a lit room is not in anybody's shade
    dif = q[..., None] * np.maximum(alb, .006) * np.array([.97, 1., 1.04], np.float32)      # finish() divides it again
    tran = np.zeros_like(alpha); ys, xs = np.where(alpha > .02); pad = 6
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(H, ys.max() + 1 + pad), max(0, xs.min() - pad), min(W, xs.max() + 1 + pad)
    if s.opts.get('keepx'): x0, x1 = 0, W
    if 'floor' in s.opts: y1 = H
    if s.opts.get('keepx'): alpha = np.where(alpha > 0, alpha, 0)
    v = [q[y0:y1, x0:x1] for q in (alb, dif, nrm, dep, rgh, alpha, emit, tran)]; h, w = y1 - y0, x1 - x0; sc = min(size / max(h, w), 1)
    tw, th = [max(4, int(np.ceil(q * sc / 4)) * 4) for q in (w, h)]; sm = T.shrink(v[5], tw, th)
    am = v[5]; pm = lambda q: T.shrink(q * (am[..., None] if q.ndim == 3 else am), tw, th) / (np.maximum(sm, 1e-3)[..., None] if q.ndim == 3 else np.maximum(sm, 1e-3))
    v = [sm if i == 5 else pm(q) for i, q in enumerate(v)]
    o = types.SimpleNamespace(gain=s.opts.get('col', 1.), sat=1.12, angle=None, seed=len(name) * 7 + ord(name[0]), stroke=s.opts.get('stroke', .62), detail=1.7, jitter=.8, ragged=s.opts.get('ragged', .7), relief=.8)
    col, al, nr, ex = T.finish(*v, o); base = os.path.join(T.CARDS, 'city', name)
    T.put(base + '_col.png', np.dstack([col, al])); T.put(base + '_nrm.png', nr); T.put(base + '_ext.png', cv2.resize(ex.astype(np.float32), (max(2, tw // 2), max(2, th // 2)), interpolation=cv2.INTER_AREA))
    q = dict(card='city/' + name, size=[tw, th], w=round(w / W * info['w'], 3), h=round(h / H * info['h'], 3), x=round(info['x0'] + (x0 + x1) / 2 / W * info['w'], 3), y=round(info['y0'] + (H - y1) / H * info['h'], 3))
    os.makedirs(os.path.join(HERE, 'info'), exist_ok=True); json.dump(q, open(os.path.join(HERE, 'info', name + '.json'), 'w')); print(json.dumps(q), flush=True)
    T.preview('city/' + name)

def ground(s, d):
    import glob
    for f in glob.glob(d + '/aov/f1_*'): os.remove(f)
    T.cmd_ground(types.SimpleNamespace(name='city/' + s.name, paint=d + '/aov', mask=None, lit=None, litmax=1, size=512, gain=1.1, sat=1., angle=None, seed=5, stroke=.7, detail=1.4, jitter=.8, ragged=0, relief=1.))

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='+'); p.add_argument('--scale', type=float, default=1.4); p.add_argument('--spp', type=int, default=0); p.add_argument('--raw', action='store_true'); p.add_argument('--post', action='store_true'); a = p.parse_args()
    for n in a.names:
        if a.raw: s = get(n); render(s, a.scale, a.spp)
        else: bake(n, a)
