import math
from kit import *

STONE = (.50, .44, .36); STONE2 = (.40, .35, .29); DARKST = (.20, .185, .175); BRICK = (.36, .135, .085); BRICK2 = (.30, .15, .10)
CONC = (.42, .41, .39); COPPER = (.16, .36, .29); BRASS = (.62, .42, .16); TAR = (.085, .085, .095); STEEL = (.105, .125, .145); GREENST = (.10, .20, .17)

def aircraft(s, x, y, z=0, r=.12):
    s.tube(s.frame, (x, y - .35, z), (x, y, z), .035); s.ball(s.glow((1., .10, .05), 9.), x, y + r * .7, z, r, 1)

def antenna(s, x, y, z, h, n=5):
    m = s.mat((.16, .17, .18), .5, .6); s.tube(m, (x, y, z), (x, y + h, z), .03, .015, 6)
    for i in range(n):
        yy = y + h * (.55 + .42 * i / n); w = .5 * (1 - .12 * i); s.tube(m, (x - w, yy, z), (x + w, yy, z), .014, seg=5)

def tank(s, x, y, z, r=1.05, h=1.7, legs=1.5, seed=0):
    wood = s.mat((.20, .125, .075), .85, tex=6, bump=1.); iron = s.mat((.10, .09, .09), .6, .4)
    for a in (-1, 1):
        for b in (-1, 1): s.strut(iron, (x + a * r * .85, y, z + b * r * .7), (x + a * r * .7, y + legs, z + b * r * .6), .055)
    s.strut(iron, (x - r * .84, y + .1, z + r * .7), (x + r * .72, y + legs, z + r * .6), .025); s.strut(iron, (x + r * .84, y + .1, z + r * .7), (x - r * .72, y + legs, z + r * .6), .025)
    s.box(iron, x - r, y + legs - .1, z - r * .8, x + r, y + legs + .06, z + r * .8)
    n = 26
    for i in range(n):
        a = math.tau * i / n; s.rbox(wood, (x + math.cos(a) * r, y + legs + .06 + h / 2, z + math.sin(a) * r), (math.tau * r / n * .94, h, .07), math.pi / 2 - a, 0, .015)
    for k in range(5):
        yy = y + legs + .25 + k * (h - .35) / 4; s.lathe(iron, x, yy, z, [(r + .02, 0), (r + .065, .01), (r + .065, .045), (r + .02, .055)], 40)
    roof = s.mat((.13, .12, .125), .7, .2, tex=7); s.lathe(roof, x, y + legs + h + .02, z, [(r + .14, 0), (r + .15, .04), (r * .55, r * .42), (.09, r * .74), (0, r * .80)], 40)
    s.tube(iron, (x, y + legs + h + r * .78, z), (x, y + legs + h + r * .78 + .28, z), .03)
    for i in range(12): s.box(iron, x + r * .35 - .13, y + .1 + i * (legs + h) / 12, z + r + .08, x + r * .35 + .13, y + .13 + i * (legs + h) / 12, z + r + .11)
    for d in (-.14, .13): s.box(iron, x + r * .35 + d, y, z + r + .07, x + r * .35 + d + .025, y + legs + h + .1, z + r + .12)

def railing(s, m, x0, x1, y, z, h=.55, step=.16, r=.012):
    s.box(m, x0, y + h - .03, z - .02, x1, y + h, z + .02); s.box(m, x0, y + .06, z - .012, x1, y + .085, z + .012); n = int((x1 - x0) / step)
    for i in range(n + 1): a = x0 + (x1 - x0) * i / max(1, n); s.box(m, a - r, y, z - r, a + r, y + h, z + r)

def deco():
    s = Sheet('deco', 2048, 11, 72); st = s.mat(STONE, .72, tex=3, bump=.6); s2 = s.mat(STONE2, .7, tex=4, bump=.6); dk = s.mat((.085, .10, .115), .35, .5); br = s.mat(BRASS, .30, .9); cop = s.mat(COPPER, .45, .5, tex=7, bump=.4)
    fl = s.glow((1., .66, .30), 1.7)
    def tier(x0, x1, y0, y1, z, nx, ny, lit, kind, back):
        """Vertical ribs run past the floors; dark bronze spandrels between."""
        w = x1 - x0; dx = w / nx; dy = (y1 - y0) / ny; s.box(s.black, x0 + .05, y0, z - back, x1 - .05, y1, z - .62)
        s.box(st, x0, y0, z - back, x0 + .3, y1, z, .12); s.box(st, x1 - .3, y0, z - back, x1, y1, z, .12)
        for i in range(nx + 1):
            a = x0 + dx * i; big = i % 3 == 0; hw = .24 if big else .12; s.box(st, max(x0, a - hw), y0, z - .6, min(x1, a + hw), y1 + (.55 if big else .2), z + (.16 if big else .02), .12)
            if big: s.box(st, max(x0, a - hw * .55), y0, z, min(x1, a + hw * .55), y1 + .85, z + .28, .12)
        for j in range(ny):
            y = y0 + dy * j
            for i in range(nx):
                a, b = x0 + dx * i + .12, x0 + dx * (i + 1) - .12; s.box(dk, a, y, z - .6, b, y + dy * .36, z - .16)
                m = (a + b) / 2   # pressed chevrons in the spandrel
                for k in range(2): s.poly(br, [(m - .22, y + dy * (.08 + .11 * k)), (m, y + dy * (.18 + .11 * k)), (m + .22, y + dy * (.08 + .11 * k)), (m + .22, y + dy * (.105 + .11 * k)), (m, y + dy * (.205 + .11 * k)), (m - .22, y + dy * (.105 + .11 * k))], z - .17, .05)
                s.window(a, y + dy * .36, z - .46, b - a, dy * .64, lit, kind, dk, (0, 1), .03)
        s.box(st, x0 - .12, y1 - .02, z - back, x1 + .12, y1 + .18, z + .14, .12)
    tier(1.0, 15.0, 3.6, 17.6, 0, 12, 7, .60, 'office', 6)
    tier(2.6, 13.4, 17.8, 29.8, -1.0, 9, 6, .55, 'home', 5)
    tier(4.4, 11.6, 30.0, 37.0, -1.8, 6, 3, .62, 'home', 4)
    # corner blocks with their own stepped caps
    for x0, x1, y, z in ((1., 2.6, 17.6, -.1), (13.4, 15., 17.6, -.1), (2.6, 4.4, 29.8, -1.1), (11.6, 13.4, 29.8, -1.1)):
        for k in range(4): s.bev(st if k % 2 == 0 else s2, x0 + .12 * k, y + .5 * k, z - 3, x1 - .12 * k, y + .5 * k + .52, z - .16 * k, .05)
        s.box(fl, x0 + .25, y + .2, z + .02, x1 - .25, y + .26, z + .1)
    # crown: setbacks, sunburst fans and a lantern
    y = 37.2
    for k in range(4):
        i = .55 * k; s.bev(st, 4.6 + i, y + .8 * k, -5.5 + i * .5, 11.4 - i, y + .8 * k + .82, -1.8 - .25 * k, .06); s.box(fl, 5.0 + i, y + .8 * k + .84, -2.0 - .25 * k, 11.0 - i, y + .8 * k + .90, -1.88 - .25 * k)
    cy = 40.4
    for R, z, n in ((3.0, -3.0, 9), (2.1, -2.8, 7), (1.25, -2.6, 5)):
        pts = [(8 + R * .74 * math.cos(math.pi * i / 24), cy + R * 1.0 * math.sin(math.pi * i / 24)) for i in range(25)]; s.poly(cop, pts, z - .2, .22, .04)
        for i in range(n):
            a = math.pi * (i + .5) / n; r0, r1 = R * .28, R * .88; wd = .055 * R
            p = lambda r, d: (8 + r * .74 * math.cos(a) - d * math.sin(a) * .74, cy + r * math.sin(a) + d * math.cos(a))
            s.poly(s.glow((1., .70, .34), 2.4), [p(r0, -wd * .35), p(r1, -wd), p(r1 + wd * 1.6, 0), p(r1, wd), p(r0, wd * .35)], z + .02, .03)
        s.ring(br, 8, cy, z + .04, R * .87, .05, 0, math.pi, 30, 6) if False else None
    s.lathe(br, 8, 43.2, -3.2, [(.62, 0), (.62, .25), (.45, .4), (.45, 1.1), (.52, 1.2), (.3, 1.6), (.16, 2.2), (.07, 3.6), (.03, 5.2), (0, 5.3)], 24)
    for k in range(6): s.box(s.glow((1., .78, .42), 4.), 7.6 + k * .14, 43.65, -2.76, 7.68 + k * .14, 44.25, -2.72)
    aircraft(s, 8, 48.55, -3.2, .15)
    # street floor: tall arches, bronze doors, canopy
    s.box(st, .7, 0, -6, 15.3, 3.4, -.7, .12); s.bev(st, .55, 3.3, -6, 15.45, 3.75, .3, .06); s.bev(s2, .5, 0, -6, 15.5, .5, .25, .05)
    for i in range(7):
        x = 1.35 + i * 1.95; s.box(st, x - .38, .4, -.7, x - .02, 3.35, .08, .12)
        s.quad(s.glow((1., .66, .32), 1.0, 1), x, .5, x + 1.55, 2.95, -.66)
        for q in range(1, 4): s.box(dk, x + 1.55 * q / 4 - .02, .5, -.64, x + 1.55 * q / 4 + .02, 2.95, -.55)
        s.box(dk, x, 2.2, -.64, x + 1.55, 2.28, -.5)
        for q in range(5): s.poly(br, [(x + .775, 2.3), (x + .775 + .72 * math.cos(math.pi * (q + .5) / 5) - .02, 2.3 + .6 * math.sin(math.pi * (q + .5) / 5)), (x + .775 + .72 * math.cos(math.pi * (q + .5) / 5) + .02, 2.3 + .6 * math.sin(math.pi * (q + .5) / 5))], -.62, .04)
        if i % 2 == 0: s.person(x + .5, .5, -.5, 1.05)
    s.box(st, 14.95, .4, -.7, 15.3, 3.35, .08, .12)
    s.bev(br, 5.6, 2.35, -.4, 10.4, 2.62, 1.3, .05); s.box(s.glow((1., .8, .5), 3.2), 5.8, 2.30, -.2, 10.2, 2.345, 1.2)
    for x in (1., 14.): s.lamp(x + .3, 2.7, .5, .13)
    return s

def warehouse():
    s = Sheet('warehouse', 2048, 23, 72); r = s.r; stn = s.mat(STONE2, .75, tex=4); iron = s.mat((.07, .10, .11), .5, .5, tex=7); door = [s.mat(c, .7, tex=6, bump=.5) for c in ((.06, .17, .16), (.24, .07, .05), (.07, .10, .20), (.18, .13, .07))]
    x = 0.
    specs = [(8.4, 10.2, 5, 4, 'gable', BRICK), (7.2, 8.6, 4, 3, 'flat', BRICK2), (9.6, 11.4, 6, 4, 'step', (.40, .165, .09)), (7.6, 9.4, 4, 3, 'gable', (.27, .115, .085))]
    for n, (w, h, nx, ny, top, bc) in enumerate(specs):
        bk = s.mat(bc, .82, tex=2, bump=1.1); z = -.15 * (n % 2); x1 = x + w; base = 2.7
        def litf(i, j, nx=nx): return 0. if i == nx // 2 else .42
        def skip(i, j, nx=nx): return i == nx // 2
        s.facade(x, base, x1, h, z, nx, ny, w / nx * .56, (h - base) / ny * .60, bk, .30, kind='home', litf=litf, skip=skip, sill=stn, lintel=stn, cross=(1, 2), back=6, uv=.42)
        # the loading bay: a stack of green doors, iron platforms, the hoist beam
        cx = x + w / nx * (nx // 2 + .5); dw = w / nx * .72
        for j in range(ny):
            y = base + (h - base) / ny * (j + .12); dh = (h - base) / ny * .74; s.box(s.black, cx - dw / 2 - .06, y - .02, z - .2, cx + dw / 2 + .06, y + dh + .06, z + .02); d = door[n]
            if r.random() < .3:
                s.quad(s.glow((1., .62, .26), .9, 1), cx - dw / 2, y, cx + dw / 2, y + dh, z + .03); s.box(d, cx - dw / 2 - .32, y, z + .02, cx - dw / 2, y + dh, z + .10); s.box(d, cx + dw / 2, y, z + .02, cx + dw / 2 + .32, y + dh, z + .10); s.person(cx + .1, y, z + .06, .95)
            else:
                for q in (-1, 1): s.bev(d, cx + (q - 1) * dw / 4 + .015, y, z + .02, cx + (q + 1) * dw / 4 - .015, y + dh, z + .09, .02); s.strut(d, (cx + (q - 1) * dw / 4 + .06, y + .08, z + .1), (cx + (q + 1) * dw / 4 - .06, y + dh - .08, z + .1), .035, .02)
            s.box(iron, cx - dw / 2 - .1, y - .10, z, cx + dw / 2 + .1, y - .02, z + .55)
            for q in (-1, 1): s.strut(iron, (cx + q * dw / 2, y - .5, z + .02), (cx + q * dw / 2, y - .08, z + .5), .025)
        s.box(iron, cx - .09, h - .15, z - .3, cx + .09, h + .1, z + 1.25); s.ball(iron, cx, h - .28, z + 1.05, .13); s.tube(iron, (cx, h - .3, z + 1.05), (cx, base + 1.6, z + 1.05), .018); s.ring(iron, cx, base + 1.48, z + 1.05, .10, .03, -2.2, 2.6, 12, 5)
        # tops
        if top == 'gable':
            pts = [(x, h), (x1, h), (cx + .9, h + 2.0), (cx - .9, h + 2.0)] if False else [(x - .0, h), (x1, h), (x + w / 2, h + w * .30)]
            s.poly(bk, pts, z - .4, .4); s.strut(stn, (x - .15, h - .02, z - .1), (x + w / 2, h + w * .30 + .1, z - .1), .11, .3); s.strut(stn, (x1 + .15, h - .02, z - .1), (x + w / 2, h + w * .30 + .1, z - .1), .11, .3)
            s.poly(stn, [(x + w / 2 - .55, h + w * .30 - .2), (x + w / 2 + .55, h + w * .30 - .2), (x + w / 2 + .30, h + w * .30 + .42), (x + w / 2 - .30, h + w * .30 + .42)], z - .4, .62, .04); s.ball(stn, x + w / 2, h + w * .30 + .62, z - .1, .24)
            s.ring(stn, x + w / 2, h + w * .12, z + .04, .52, .08, n=28); s.lathe(s.glow((1., .68, .32), 1.5), x + w / 2, h + w * .12, z + .01, [(0, 0), (.01, .001)], 6)
            s.ball(s.glow((1., .68, .32), 1.5), x + w / 2, h + w * .12, z + .0, .47, 2, 1, 1, .06)
            for a in (0, math.pi / 2): s.box(s.frame, x + w / 2 - (.5 if a else .025), h + w * .12 - (.025 if a else .5), z + .04, x + w / 2 + (.5 if a else .025), h + w * .12 + (.025 if a else .5), z + .09)
        elif top == 'step':
            for k in range(4): a = w / 9 * k; s.box(bk, x + a, h + .55 * k, z - .5, x1 - a, h + .55 * (k + 1), z, .42); s.bev(stn, x + a - .08, h + .55 * (k + 1) - .02, z - .6, x + a + w / 9 + .06, h + .55 * (k + 1) + .12, z + .1, .03); s.bev(stn, x1 - a - w / 9 - .06, h + .55 * (k + 1) - .02, z - .6, x1 - a + .08, h + .55 * (k + 1) + .12, z + .1, .03)
            s.bev(stn, x + w / 3 - .1, h + 2.18, z - .6, x1 - w / 3 + .1, h + 2.34, z + .1, .03)
            for q in (-1, 0, 1): s.window(x + w / 2 + q * .85 - .28, h + .45, z + .0, .56, .95, .7, 'home', None, (1, 1), sill=stn)
        else:
            s.bev(stn, x - .1, h, z - 6, x1 + .1, h + .24, z + .2, .04)
            for k in range(int(w / .42)): s.box(bk, x + .1 + k * .42, h - .26, z, x + .1 + k * .42 + .2, h, z + .13, .42)
            tank(s, x + w * .72, h + .24, z - 2.2, .95, 1.5, 1.1)
            s.box(iron, x + .8, h + .2, z - 3, x + 2.3, h + 1.1, z - 1.2)
        # chimneys, pipes
        for q in range(2):
            a = x + (.5 if q == 0 else w - 1.1); s.box(bk, a, h, z - 2.4, a + .6, h + (1.9 if top != 'step' else 2.6), z - 1.7, .42); s.bev(stn, a - .06, h + (1.85 if top != 'step' else 2.55), z - 2.46, a + .66, h + (2.0 if top != 'step' else 2.7), z - 1.64, .03)
            for t in (.17, .43): s.tube(s.mat((.38, .16, .09), .8), (a + t, h + (2. if top != 'step' else 2.7), z - 2), (a + t, h + (2.35 if top != 'step' else 3.05), z - 2), .10, .08, 10)
        s.tube(iron, (x + .12, 0, z + .1), (x + .12, h, z + .1), .06, seg=8)
        # quay floor: arches with roll shutters, lamps
        s.box(bk, x, 0, z - 6, x1, base, z - .38, .42); s.bev(stn, x - .02, base - .16, z - .5, x1 + .02, base + .06, z + .12, .04); s.box(stn, x, 0, z - .5, x1, .42, z + .06)
        m = max(3, nx - 1); d = w / m
        for i in range(m):
            a = x + d * i; ow = d * .62; o0 = a + (d - ow) / 2; s.box(bk, a, .4, z - .4, o0, base - .1, z, .42); s.box(bk, o0 + ow, .4, z - .4, a + d, base - .1, z, .42)
            R = ow / 2; mx = o0 + R; sp = base - .35 - R * .62
            for k in range(11):   # brick arch ring, laid one voussoir at a time
                t0, t1 = math.pi * k / 11, math.pi * (k + .94) / 11; f = lambda q, t: (mx + q * math.cos(t), sp + q * .62 * math.sin(t)); s.poly(stn if k == 5 else bk, [f(R, t0), f(R + .24, t0), f(R + .24, t1), f(R, t1)], z - .38, .42)
            up = [(o0 - .01, base - .1), (o0 - .01, sp)] + [(mx - R * math.cos(math.pi * k / 16), sp + R * .62 * math.sin(math.pi * k / 16)) for k in range(17)] + [(o0 + ow + .01, sp), (o0 + ow + .01, base - .1)]
            s.poly(bk, up[::-1], z - .36, .34)
            q = r.random()
            if q < .45: s.quad(s.glow(r.choice(W_AMB), 1.05, 1), o0, .4, o0 + ow, base - .1, z - .37); [s.box(s.frame, o0 + ow * k / 4 - .02, .4, z - .36, o0 + ow * k / 4 + .02, base - .1, z - .30) for k in range(1, 4)]; s.box(s.frame, o0, 1.45, z - .36, o0 + ow, 1.5, z - .3); (s.person(mx - .2, .4, z - .3, 1.) if r.random() < .6 else None); s.box(s.black, o0 + ow * .55, .4, z - .33, o0 + ow * .9, .8, z - .3)
            else:
                sh = s.mat(r.choice([(.10, .20, .20), (.25, .09, .06), (.16, .16, .17)]), .55, .3, tex=7)
                for k in range(18): s.box(sh, o0, .42 + k * .115, z - .37, o0 + ow, .42 + k * .115 + .085, z - .27)
            if i % 2 == 0:
                s.pipe(iron, [(a + .02, 2.25, z + .02), (a + .02, 2.42, z + .3), (a + .02, 2.38, z + .55)], .022); s.lathe(iron, a + .02, 2.2, z + .55, [(.02, .2), (.05, .16), (.20, .03), (.21, 0)], 16); s.ball(s.glow((1., .66, .30), 11.), a + .02, 2.19, z + .55, .085)
        x = x1
    # goods waiting on the quay
    crate = s.mat((.28, .19, .10), .85, tex=6); 
    for a, y, q in ((2.2, 0, .7), (2.95, 0, .6), (2.5, .7, .55), (13.6, 0, .75), (20.4, 0, .6), (21.1, 0, .8), (30.3, 0, .7), (31.05, 0, .55)): s.bev(crate, a, y, .55, a + q, y + q * .92, .55 + q, .03); s.strut(crate, (a + .05, y + .05, .57 + q), (a + q - .05, y + q * .85, .57 + q), .03, .015)
    for a in (8.2, 8.75, 17.3, 27.2): s.lathe(s.mat((.20, .10, .05), .7, tex=6), a, 0, .8, [(.0, 0), (.21, .0), (.265, .3), (.265, .42), (.21, .72), (0, .72)], 20)
    s.opts['floor'] = 0.
    return s

def flats():
    s = Sheet('flats', 1792, 37, 72); r = s.r; con = s.mat(CONC, .85, tex=4, bump=.8); pan = [s.mat(c, .7, tex=4, bump=.4) for c in ((.15, .30, .33), (.46, .33, .13), (.42, .18, .12))]; rail = s.mat((.12, .13, .14), .5, .5)
    nx, ny = 9, 10; W, H = 27., 25.; y0 = 1.9; dx, dy = W / nx, (H - y0) / ny; s.box(s.black, .1, y0, -6, W - .1, H, -1.35)
    s.box(con, 0, 0, -6, .28, H + .3, .1, .16); s.box(con, W - .28, 0, -6, W, H + .3, .1, .16)
    for j in range(ny + 1): s.box(con, 0, y0 + dy * j - .16, -6, W, y0 + dy * j + .06, .12, .16)
    for i in range(1, nx): s.box(con, dx * i - .09, y0, -1.35, dx * i + .09, H, .02, .16)
    cloth = [s.mat(c, .9, trans=.35) for c in ((.55, .52, .47), (.50, .12, .10), (.12, .22, .42), (.55, .42, .12), (.20, .40, .32), (.55, .34, .36), (.48, .46, .44))]
    for j in range(ny):
        for i in range(nx):
            a, y = dx * i + .09, y0 + dy * j + .06; w = dx - .18; h = dy - .22; stair = i == 4
            if stair:   # the stair well, always lit, always empty
                s.quad(s.glow((.80, 1., .86), .55, 1), a, y, a + w, y + h, -1.0)
                for k in range(6): s.box(rail, a + w * k / 6, y, -.95, a + w * k / 6 + .03, y + h, -.85)
                s.strut(con, (a + .1, y, -.8), (a + w - .1, y + h, -.8), .16, .2) if j % 2 else s.strut(con, (a + w - .1, y, -.8), (a + .1, y + h, -.8), .16, .2)
                s.box(s.glow((.9, 1., .95), 3.), a + w * .3, y + h - .1, -.9, a + w * .7, y + h - .05, -.8)
                if r.random() < .3: s.person(a + w * .5, y + .3, -.75, 1.2)
                continue
            s.window(a, y + .02, -1.3, w * .34, h * .94, .5, 'home', None, (0, 0), .045); s.window(a + w * .34, y + h * .30, -1.3, w * .66, h * .66, .56, 'home', None, (1, 0), .04)
            s.box(pan[(i * 2 + j) % 3], a + w * .34, y, -1.3, a + w, y + h * .30, -1.2, .3)
            bk = (i + j) % 4      # balcony fronts differ by tenant
            if bk == 0: s.box(pan[(i + j) % 3], a + .05, y, -.02, a + w - .05, y + .80, .06, .3); s.box(rail, a, y + .80, -.05, a + w, y + .86, .09)
            elif bk == 2: s.box(s.mat((.16, .22, .24), .15, .1), a + .05, y + .06, 0, a + w - .05, y + .78, .03); s.box(rail, a, y + .78, -.03, a + w, y + .84, .06)
            else: railing(s, rail, a, a + w, y, .03, .84, .13)
            q = r.random()
            if q < .40:    # washing
                ly = y + h * .86; s.cable(rail, (a + .1, ly, -.25), (a + w - .1, ly - .03, -.25), .06, .012, 8); xx = a + .2
                while xx < a + w - .5:
                    cw = r.uniform(.22, .5); ch = r.uniform(.35, .85); m = r.choice(cloth); t = r.uniform(-.03, .03)
                    if r.random() < .3:   # a shirt
                        s.poly(m, [(xx, ly - .06), (xx + cw, ly - .06), (xx + cw + .1, ly - .26), (xx + cw - .02, ly - .30), (xx + cw - .04, ly - ch), (xx + .04, ly - ch), (xx + .02, ly - .30), (xx - .1, ly - .26)], -.26, .02)
                    else: s.poly(m, [(xx, ly - .04), (xx + cw, ly - .05), (xx + cw + t, ly - ch), (xx + cw * .5 + t, ly - ch - .03), (xx + t, ly - ch + .02)], -.26, .02)
                    xx += cw + r.uniform(.05, .2)
            elif q < .55:
                for k in range(4): px = a + r.uniform(.2, w - .2); s.lathe(s.mat((.33, .14, .08), .8), px, y + .02, -.35, [(0, 0), (.08, 0), (.11, .2), (0, .2)], 10); [s.rock(s.mat((.05, .11, .045), .85), (px + r.uniform(-.14, .14), y + .3 + r.uniform(0, .45), -.33), r.uniform(.07, .12), 0, 1, 1.3, .7) for _ in range(6)]
            elif q < .66: s.lathe(s.mat((.45, .45, .44), .5), a + w * .7, y + .95, .25, [(0, 0), (.26, .10), (.27, .12), (0, .04)], 18); s.strut(rail, (a + w * .7, y + .8, .05), (a + w * .7, y + 1.0, .28), .02)
            elif q < .76: s.person(a + w * r.uniform(.3, .7), y, -.35, 1.35)
            elif q < .84: s.box(s.mat((.16, .10, .06), .8), a + .15, y, -.7, a + .75, y + .6, -.35); s.ring(rail, a + w * .6, y + .33, -.5, .3, .025, n=18, seg=5); s.ring(rail, a + w * .6 + .75, y + .33, -.5, .3, .025, n=18, seg=5); s.strut(rail, (a + w * .6, y + .33, -.5), (a + w * .6 + .5, y + .75, -.5), .02); s.strut(rail, (a + w * .6 + .75, y + .33, -.5), (a + w * .6 + .5, y + .75, -.5), .02)
            if r.random() < .16: s.lamp(a + w * .36, y + h * .9, -1.05, .07, (1., .72, .4), 7.)
    # pilotis and lobby
    s.box(s.mat((.24, .25, .26), .7, tex=4), 0.6, 0, -5, W - .6, y0, -2.6)
    for i in range(nx + 1): a = dx * i; s.poly(con, [(a - .28 + (.28 if i == 0 else 0), 0), (a + .28 - (.28 if i == nx else 0), 0), (a + .5 - (.5 if i == nx else 0), y0 - .1), (a - .5 + (.5 if i == 0 else 0), y0 - .1)], -.7, .7, .03)
    for i in range(nx):
        a = dx * i + .7
        if i in (3, 4, 5): s.quad(s.glow((1., .84, .60), 1.1, 1), a, .1, a + 1.6, y0 - .3, -2.55); [s.box(s.frame, a + .4 * k - .02, .1, -2.5, a + .4 * k + .02, y0 - .3, -2.4) for k in range(5)]
        elif i % 2 == 0: s.box(s.mat((.20, .07, .05) if i % 4 else (.06, .14, .16), .6, .2, tex=7), a, .0, -2.55, a + 1.6, y0 - .4, -2.45)
        s.box(s.glow((1., .82, .55), 3.4), a + .4, y0 - .24, -1.8, a + 1.2, y0 - .19, -1.5)
    s.person(12.4, .05, -2.2, 1.35); s.person(4.2, 0, -.9, 1.4)
    # roof: lift house, tanks, aerials
    s.box(con, 10.6, H, -5, 16.4, H + 2.4, -1.5, .16); s.bev(con, 10.4, H + 2.4, -5.2, 16.6, H + 2.62, -1.3, .05); s.window(11.2, H + .6, -1.48, 1.1, .9, 1., 'office'); s.box(rail, 13.6, H + .06, -1.5, 14.5, H + 1.7, -1.42); s.lamp(14.05, H + 1.95, -1.3, .1, p=8.)
    railing(s, rail, .3, W - .3, H + .06, -.1, .7, .3, .016)
    for a, h in ((2.4, 2.9), (4.0, 2.2), (6.4, 3.4), (18.6, 2.6), (20.0, 3.3), (23.6, 2.7), (25.2, 2.1)): antenna(s, a, H + .05, -1.6, h)
    for a in (8., 21.8): s.lathe(s.mat((.25, .26, .27), .5, .4, tex=7), a, H, -2.4, [(0, 0), (.75, 0), (.75, 1.2), (.5, 1.42), (0, 1.5)], 28)
    aircraft(s, 13.5, H + 3.3, -3)
    s.opts['floor'] = 0.
    return s
