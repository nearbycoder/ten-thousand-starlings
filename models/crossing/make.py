#!/usr/bin/env python3
"""make.py [name ...] : renders and paints the crossing and sky cards. Needs the films built by build.sh.
make.py --paint name ... : only repaints from the last render."""
import os, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BS = os.environ.get("BS", os.path.expanduser("~/idle8/tts-work/bs-crossing")); PY = sys.executable
SS = float(os.environ.get("SS", "1.5"))
# name: film, card, centre x, centre y, frame height, frame width, finished size, options for cards.py
C = {
 "crossing/ferry": ("xships", 0, 0.6, 11.0, 27.0, 65.0, 2048, "--stroke 0.7 --detail 1.3"),
 "crossing/coaster": ("xships", 1, 0.0, 7.0, 18.0, 46.0, 1536, "--stroke 0.75 --detail 1.2"),
 "crossing/trawler": ("xships", 2, -0.1, 5.2, 13.2, 19.6, 1280, "--stroke 0.75 --detail 1.2"),
 "crossing/buoy": ("xships", 3, 0.2, 2.45, 7.2, 4.6, 768, "--stroke 0.9"),
 "crossing/lightfloat": ("xships2", 0, 0.4, 6.4, 16.2, 21.6, 1024, "--stroke 0.8 --detail 1.2"),
 "crossing/fort": ("xships2", 1, 0.0, 13.6, 32.4, 49.0, 2048, "--stroke 1.0 --detail 1.1"),
 "crossing/tallship": ("xships2", 2, 3.0, 20.4, 47.6, 66.0, 2048, "--stroke 0.7 --detail 1.3"),
 "crossing/whale_back": ("xships2", 3, 0.0, 0.55, 3.4, 16.0, 1024, "--stroke 1.0"),
 "crossing/whale_tail": ("xships2", 4, 0.0, 1.9, 5.6, 7.2, 1024, "--stroke 0.9"),
 "crossing/maud": ("xships2", 5, -0.04, 0.90, 1.96, 1.4, 640, "--stroke 0.6 --detail 1.3"),
}
def env(**k): e = dict(os.environ); e.update(k); return e
def one(n, paint_only=False):
    f, c, cx, cy, h, w, size, opt = C[n]
    s = size * SS / max(w, h); W, H = round(w * s / 2) * 2, round(h * s / 2) * 2
    t = os.path.join(BS, "out", n.replace("/", "_"))
    if not paint_only:
        shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
        for p, a, names in ((0, "a", "albedo,diffuse,normal,depth,roughness"), (1, "m", "albedo,depth")):
            r = subprocess.run([f"./target/{f}", "--still", f"{t}/{a}.png", "--at", "f0", "--set", f"card={c}", "--set", f"pass={p}", "--size", f"{W}x{H}", "--scale", "1"], cwd=BS, env=env(BLOODSHOT_AOV=names, BLOODSHOT_AOV_DIR=f"{t}/{a}"), capture_output=True, text=True)
            if r.returncode: return n + " RENDER FAILED " + r.stderr[-400:]
    post = os.path.join(ROOT, "models/crossing/post.py")
    if os.path.exists(post): subprocess.run([PY, post, n, t, str(cx - w / 2), str(cy - h / 2), str(cx + w / 2), str(cy + h / 2)], check=False)
    r = subprocess.run([PY, os.path.join(ROOT, "tools/cards.py"), "card", n, "--paint", f"{t}/a", "--mask", f"{t}/m", "--size", str(size), f"--bounds={cx-w/2},{cy-h/2},{cx+w/2},{cy+h/2}", *opt.split()], capture_output=True, text=True)
    return n + " " + r.stdout.strip()[-300:] + r.stderr[-500:]
if __name__ == "__main__":
    a = sys.argv[1:]; po = "--paint" in a; a = [x for x in a if x != "--paint"] or list(C)
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as ex:
        for r in ex.map(lambda n: one(n, po), a): print(r, flush=True)
