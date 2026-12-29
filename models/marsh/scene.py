#!/usr/bin/env python3
"""scene.py marsh --vh 12,22 --x 24,78 [...]: the same picture as `tools/cards.py scene`, with ground and cards painted in order of depth.
cards.py lays the grounds over every card behind the flock, so a boat in front of a mud bank comes out half buried; the game sorts them by depth."""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = os.path.join(R, "tools", "cards.py"); sys.path.insert(0, os.path.join(R, "tools"))
s = open(T).read()
def swap(a, b):
    global s
    if a not in s: sys.exit("scene.py: tools/cards.py has changed, use it directly (missing: %s)" % a.strip()[:60])
    s = s.replace(a, b, 1)
swap('''    for z, x, l, fl in inst:
        if z > 0 and l["y"] <= 1.5: draw_front(draw, img, z, x, l, fl, waterline(z), H)
        elif z > 0: draw(img, z, x, l, fl, False)
    for g in d.get("grounds", []): ground(img, g, look, W, H, cx, ey, ppu, dist)
''', '''    gs, last = d.get("grounds", []), 1e9
    for z, x, l, fl in inst:
        if z <= 0: continue
        for g in gs: ground(img, g, look, W, H, cx, ey, ppu, dist, z, last)
        last = z
        if l["y"] <= 1.5: draw_front(draw, img, z, x, l, fl, waterline(z), H)
        else: draw(img, z, x, l, fl, False)
    for g in gs: ground(img, g, look, W, H, cx, ey, ppu, dist, -1e9, last)
''')
swap("def ground(img, g, look, W, H, cx, ey, ppu, dist):\n", "def ground(img, g, look, W, H, cx, ey, ppu, dist, za=-1e9, zb=1e9):\n    if g['z1'] < za or g['z0'] >= zb: return\n")
swap('if not g["z0"] <= z <= g["z1"]: continue', 'if not (g["z0"] <= z <= g["z1"] and za <= z < zb): continue')
sys.argv = [T, "scene"] + sys.argv[1:]
exec(compile(s, T, "exec"), {"__name__": "__main__", "__file__": T})
