#!/usr/bin/env python3
"""Marsh cards: model (kit.py) -> sheet -> bloodshot film cardsheet (true colour, soft sky, mask) -> tools/cards.py.
  bake.py [-s .5 for a quick look] [-j jobs] [--spp 64] [card names or numbers ...]
BS is the bloodshot checkout whose target/cardsheet is built (default ~/idle8/tts-work/bs-marsh). See NOTES.md."""
import argparse, glob, os, shlex, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE]
BS = os.path.abspath(os.environ.get('BS', os.path.expanduser('~/idle8/tts-work/bs-marsh')))
GROUND = ('mud', 'wetmud', 'turf')
def trace(sheet, d, wh):
    """Draws a sheet: d/a gets albedo, normal, depth, roughness (frame 0) and diffuse (frame 1); d/m gets the mask (frame 2)."""
    a, m = f'{d}/a', f'{d}/m'; os.makedirs(a, exist_ok=True); os.makedirs(m, exist_ok=True)
    def shot(frame, aov, to):
        env = dict(os.environ, TTS_SHEET=sheet, BLOODSHOT_AOV=aov, BLOODSHOT_AOV_DIR=to)
        r = subprocess.run([f'{BS}/target/cardsheet', '--size', wh, '--scale', '1', '--still', f'{d}/f{frame}.png', '--at', f'f{frame}'], cwd=BS, env=env, capture_output=True, text=True)
        if r.returncode: raise RuntimeError((r.stdout[-800:] + r.stderr[-1500:]).strip())
    shot(0, 'albedo,normal,depth,roughness', a); shot(1, 'diffuse', a); shot(2, 'albedo,depth', m); return a, m
def one(row, sc, spp, over):
    import kit
    n, name, b, size, opt = row; bd = [float(q) for q in b.split(',')]; size = int(int(size) * sc) // 4 * 4; t = time.time(); d = f'{BS}/target/bk/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    c = kit.new(int(n), bd).save(f'{d}/sheet.bin', spp); W, H = bd[2] - bd[0], bd[3] - bd[1]; s = size * over / max(W, H); wh = f'{round(W * s / 2) * 2}x{round(H * s / 2) * 2}'; t1 = time.time()
    a, m = trace(f'{d}/sheet.bin', d, wh); t2 = time.time()
    r = subprocess.run([sys.executable, f'{ROOT}/tools/cards.py', 'ground' if name in GROUND else 'card', f'marsh/{name}', '--paint', a, '--mask', m, '--size', str(size), '--bounds=' + b, *shlex.split(opt)], capture_output=True, text=True)
    if not os.environ.get('KEEP'): shutil.rmtree(d)
    return f'{name} {wh} {c} triangles, model {t1 - t:.0f}s trace {t2 - t1:.0f}s paint {time.time() - t2:.0f}s {r.stdout.strip()[-200:]} {r.stderr[-800:]}'
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='*'); p.add_argument('-s', type=float, default=1.); p.add_argument('-j', type=int, default=3); p.add_argument('--spp', type=int, default=64); p.add_argument('--over', type=float, default=1.5); a = p.parse_args()
    rows = [l.rstrip('\n').split('\t') for l in open(f'{HERE}/bake.tsv') if l.strip()]; rows = [r for r in rows if not a.names or r[0] in a.names or r[1] in a.names]; bad = 0
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(a.j) as ex:
        fs = {ex.submit(one, r, a.s, a.spp, a.over): r[1] for r in rows}
        for f in as_completed(fs):
            try: print(f.result(), flush=True)
            except Exception as e: bad = 1; print(fs[f], 'FAILED', str(e)[-1500:], flush=True)
    sys.exit(bad)
