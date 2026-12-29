#!/usr/bin/env python3
"""Marsh cards: model -> sheet -> bloodshot (paint pass, mask pass) -> tools/cards.py.
  bake.py [-s scale of the finished size, .5 for a quick look] [-j jobs] [card names or numbers ...]"""
import argparse, os, shlex, subprocess, sys, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BS = os.environ.get('BS', os.path.expanduser('~/idle8/tts-work/bs-lead')); sys.path[:0] = [HERE]
def one(row, sc, spp, over):
    import kit
    n, name, b, size, opt = row; bd = [float(q) for q in b.split(',')]; size = int(int(size) * sc) // 4 * 4; t = time.time()
    k = kit.new(int(n), bd); d = f'{BS}/target/bk/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); W, H = bd[2] - bd[0], bd[3] - bd[1]; s = size * over / max(W, H); wh = f'{round(W * s / 2) * 2}x{round(H * s / 2) * 2}'; t1 = time.time()
    for m in (0, 1):
        c = k.save(f'{d}/{m}.bin', 24 if m else spp, m); env = dict(os.environ, TTS_SHEET=f'{d}/{m}.bin', BLOODSHOT_AOV='albedo,depth,diffuse' if m else 'albedo,diffuse,normal,depth,roughness', BLOODSHOT_AOV_DIR=f'{d}/{"am"[m]}')
        r = subprocess.run([f'{BS}/target/cardsheet', '--size', wh, '--scale', '1', '--still', f'{d}/{m}.png', '--at', 'f0'], cwd=BS, env=env, capture_output=True, text=True)
        if r.returncode: print(name, r.stdout[-600:], r.stderr[-1500:]); return
    t2 = time.time(); g = name in ('mud', 'wetmud', 'turf')
    r = subprocess.run([sys.executable, f'{ROOT}/tools/cards.py', 'ground' if g else 'card', f'marsh/{name}', '--paint', f'{d}/a', '--mask', f'{d}/m', '--size', str(size), '--bounds=' + b, *shlex.split(opt)], capture_output=True, text=True)
    print(name, wh, c, f'model {t1 - t:.0f}s trace {t2 - t1:.0f}s paint {time.time() - t2:.0f}s', r.stdout.strip()[-200:], r.stderr[-800:], flush=True)
    if not os.environ.get('KEEP'): shutil.rmtree(d)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='*'); p.add_argument('-s', type=float, default=1.); p.add_argument('-j', type=int, default=4); p.add_argument('--spp', type=int, default=48); p.add_argument('--over', type=float, default=1.5); a = p.parse_args()
    rows = [l.rstrip('\n').split('\t') for l in open(f'{HERE}/bake.tsv') if l.strip()]; rows = [r for r in rows if not a.names or r[0] in a.names or r[1] in a.names]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(a.j) as ex:
        for f in [ex.submit(one, r, a.s, a.spp, a.over) for r in rows]:
            try: f.result()
            except Exception as e: import traceback; print(''.join(traceback.format_exception(e))[-900:])
