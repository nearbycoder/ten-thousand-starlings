import math, random
from kit import *
from cards_a import *

def _tower(s, x0, x1, y0, y1, z, nx, ny, kind, body, mull, lit, flo=.30):
    """Curtain wall: fins, floor edges and a lit office behind every pane."""
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; r = s.r; s.box(s.black, x0 + .02, y0, z - 6, x1 - .02, y1, z - .5); band = {}
    for j in range(ny):
        y = y0 + dy * j; f = r.random(); L = .92 if f < .22 else (.06 if f < .38 else lit)
        for i in range(nx): s.room(x0 + dx * i, y + dy * flo, z - .24, dx, dy * (1 - flo), L if r.random() < .93 else 1 - L, kind, 1. if L < .9 else .85)
        s.box(body, x0, y, z - .3, x1, y + dy * flo, z - .02, .2); s.box(mull, x0, y + dy * flo - .03, z - .1, x1, y + dy * flo + .02, z + .05)
    for i in range(nx + 1): s.box(mull, x0 + dx * i - .035, y0, z - .3, x0 + dx * i + .035, y1, z + .10)
    s.box(body, x0, y0, z - 6, x0 + .1, y1, z + .02); s.box(body, x1 - .1, y0, z - 6, x1, y1, z + .02)

def glassa():
    s = Sheet('glassa', 2048, 41, 72); gl = s.mat((.045, .075, .105), .09, .2); mul = s.mat((.30, .33, .36), .35, .8); con = s.mat(CONC, .8, tex=4); w = 12.6
    _tower(s, .8, .8 + w, 3.2, 35.2, 0, 14, 17, 'office', gl, mul, .5)
    for k in range(2): y = 13.9 + k * 13.2; s.box(gl, .6, y - .15, -6, w + 1., y + .75, .22); [s.box(mul, .7 + q * .28, y, .2, .84 + q * .28, y + .6, .3) for q in range(46)]
    # a cut and folded crown
    s.poly(gl, [(.8, 35.2), (13.4, 35.2), (13.4, 40.6), (8.6, 38.6), (.8, 37.0)], -3, 3, .02)
    for i in range(15):
        a = .8 + w * i / 14; t = 37. + (a - .8) / 7.8 * 1.6 if a < 8.6 else 38.6 + (a - 8.6) / 4.8 * 2.; s.box(mul, a - .035, 35.2, 0, a + .035, t, .10)
    s.strut(s.glow((.75, .92, 1.), 3.), (.8, 37.04, .06), (8.6, 38.64, .06), .035); s.strut(s.glow((.75, .92, 1.), 3.), (8.6, 38.64, .06), (13.4, 40.64, .06), .035); aircraft(s, 13.1, 41.6, -.5, .15); aircraft(s, 1.1, 37.9, -.5, .12)
    s.box(con, 0, 0, -6, w + 1.6, .35, .5)
    s.quad(s.glow((1., .88, .70), 1.15, 1), .8, .35, .8 + w, 3.2, -1.8)
    for i in range(8): a = .9 + i * 1.75; s.tube(mul, (a, .3, -.2), (a, 3.3, -.2), .13, seg=16); s.box(s.frame, a + .85, .35, -1.75, a + .9, 3.2, -1.7)
    s.bev(mul, .2, 3.0, -2, w + 1.4, 3.3, .8, .04); s.box(s.glow((1., .9, .75), 3.), 5., 2.95, -.5, 9.2, 3.0, .7)
    for px in (3.1, 6.6, 7.2, 11.): s.person(px, .35, -1.2 + .3 * (px % 1), 1.5)
    for px in (2.2, 12.2): s.lathe(con, px, .35, .1, [(0, 0), (.35, 0), (.42, .45), (0, .45)], 20); [s.rock(s.mat((.045, .10, .05), .85), (px + s.r.uniform(-.4, .4), 1.0 + s.r.uniform(0, .8), .1), s.r.uniform(.16, .28), 1, 1, 1.1, .8) for _ in range(9)]
    s.opts.update(floor=0., col=1.15); return s

def glassb():
    s = Sheet('glassb', 1792, 43, 72); gl = s.mat((.070, .060, .050), .12, .3); mul = s.mat((.42, .27, .12), .32, .85); con = s.mat(DARKST, .7, tex=4)
    _tower(s, .5, 6.6, 2.8, 30.4, 0, 7, 15, 'office', gl, mul, .5, .34); _tower(s, 6.9, 11.4, 2.8, 24.2, -.8, 5, 12, 'office', gl, mul, .42, .34)
    s.box(con, 6.5, 0, -5, 7.0, 31.6, .1, .2)
    s.box(gl, .4, 30.4, -5, 6.6, 31.5, .1); s.bev(mul, .3, 31.4, -5, 7.1, 31.6, .25, .03)
    for k in range(18): s.box(mul, .5 + k * .34, 30.5, .1, .62 + k * .34, 31.3, .2)
    s.box(con, 1.4, 31.6, -4, 4.6, 33.2, -1.5); [s.box(s.frame, 1.5 + k * .3, 31.8, -1.5, 1.68 + k * .3, 33., -1.42) for k in range(10)]
    antenna(s, 5.4, 31.6, -2, 4.2); aircraft(s, 6.75, 32.4, -.5, .13)
    s.bev(mul, 6.8, 24.2, -5, 11.6, 24.42, -.5, .03); railing(s, s.frame, 6.9, 11.4, 24.4, -.7, .6, .2, .012)   # a roof garden nobody visits at night
    for k in range(9): s.rock(s.mat((.045, .10, .05), .85), (7.6 + k * .4 + s.r.uniform(-.15, .15), 24.75 + s.r.uniform(0, .5), -1.2), s.r.uniform(.22, .38), 1, 1, 1.1, .8)
    s.lamp(9.3, 25.3, -.9, .08); s.lamp(8.1, 25.1, -.9, .08)
    s.box(con, 0, 0, -5, 12, 2.8, -.9); s.bev(con, 0, 2.55, -5, 12, 2.9, .3, .04)
    for i in range(6): a = .6 + i * 1.9; s.quad(s.glow(s.r.choice(W_WHT + C_FLU), .95, 1), a, .3, a + 1.5, 2.45, -.86); s.box(s.frame, a + .73, .3, -.85, a + .77, 2.45, -.78); s.box(con, a - .4, 0, -.9, a, 2.55, .1); (s.person(a + .4, .3, -.8, 1.35) if i % 3 == 1 else None)
    s.box(con, 11.6, 0, -.9, 12, 2.55, .1); s.opts.update(floor=0., col=1.15); return s

def hotel():
    s = Sheet('hotel', 1792, 53, 80); r = s.r; st = s.mat((.52, .42, .33), .75, tex=3, bump=.5); tr = s.mat((.58, .52, .44), .65, tex=4, bump=.4); iron = s.mat((.05, .075, .07), .45, .5); aw = [s.mat(c, .85, trans=.3) for c in ((.36, .045, .04), (.52, .46, .38))]
    W, z = 21., 0; roof = 20.6
    def each(i, j, x, y):
        if (i + j) % 2 == 0: railing(s, iron, x - .14, x + 1.36, y - .06, z + .32, .52, .10, .012); s.box(tr, x - .18, y - .17, z, x + 1.4, y - .05, z + .4)
        if j % 3 == 2: s.poly(tr, [(x - .15, y + 2.02), (x + 1.37, y + 2.02), (x + .61, y + 2.38)], z - .02, .14, .02)
    s.facade(0, 4.4, W, 18.6, z, 9, 5, 1.22, 1.88, st, .34, .62, 'home', (1, 1), s.mat((.40, .36, .30), .6), sill=tr, lintel=tr, back=6, each=each, uv=.22, power=1.15, litf=lambda i, j: .74)
    for j in range(1, 5): s.box(tr, -.04, 4.4 + 2.84 * j - .1, z, W + .04, 4.4 + 2.84 * j, z + .07)
    for i in range(10): a = W * i / 9; s.box(tr, max(0, a - .17), 4.4, z, min(W, a + .17), 18.6, z + .09, .3); s.bev(tr, max(-.05, a - .26), 18.1, z - .1, min(W + .05, a + .26), 18.6, z + .22, .03)
    s.bev(tr, -.3, 18.6, -6, W + .3, 18.95, z + .45, .05); s.bev(tr, -.5, 18.95, -6, W + .5, 19.25, z + .7, .05); [s.box(tr, k * .44 - .1, 18.45, z, k * .44 + .1, 18.95, z + .38) for k in range(1, 48)]
    # terrace: balustrade, festoon lights, awning, tables, the chair Maud leans on
    s.box(st, 0, 19.2, -6, W, 19.5, .3); s.bev(tr, -.1, 20.3, -.15, W + .1, 20.5, .32, .04)
    for k in range(52): a = .25 + k * W / 52.5; s.lathe(tr, a, 19.5, .08, [(.05, 0), (.10, .03), (.05, .14), (.115, .34), (.07, .58), (.05, .66), (.09, .74), (.09, .80)], 12)
    for i in range(6): a = W * i / 5; s.bev(tr, max(-.12, a - .22), 19.4, -.2, min(W + .12, a + .22), 20.75, .36, .04); s.lathe(tr, min(max(a, .15), W - .15), 20.75, .08, [(.16, 0), (.06, .08), (.24, .26), (.22, .34), (0, .36)], 18)
    s.box(st, 1.2, 19.4, -5, 8.6, 23.4, -2.4, .22); s.bev(tr, 1.0, 23.4, -5.2, 8.8, 23.7, -2.2, .05)   # the roof bar
    for k in range(4): a = 1.6 + k * 1.75; s.quad(s.glow((1., .66, .30), 1.25, 1), a, 19.6, a + 1.4, 22.7, -2.36); [s.box(s.frame, a + 1.4 * q / 3 - .02, 19.6, -2.35, a + 1.4 * q / 3 + .02, 22.7, -2.28) for q in range(4)]; s.box(s.frame, a, 21.9, -2.35, a + 1.4, 21.95, -2.28)
    s.person(3.9, 20.2, -2.1, 1.35); s.person(6.6, 20.2, -2.1, 1.3); s.person(7.05, 20.2, -2.1, 1.4)
    for k in range(18): a = 1.1 + k * .425; s.quad4(aw[k % 2], [(a, 22.7, -.9), (a + .425, 22.7, -.9), (a + .425, 23.3, -2.35), (a, 23.3, -2.35)]); s.poly(aw[k % 2], [(a, 22.72), (a, 22.5), (a + .21, 22.42), (a + .425, 22.5), (a + .425, 22.72)], -.92, .03)
    for a, b in ((8.7, 12.6), (12.6, 16.6), (16.6, 20.6)):
        if a > 9: s.tube(iron, (a, 19.5, -.6), (a, 23.3, -.6), .045)
        s.cable(iron, (a, 23.2, -.6), (b, 23.2, -.6), .62, .015, 14)
        for k in range(1, 10): t = k / 10; s.lamp(a + (b - a) * t, 23.2 - .62 * 4 * t * (1 - t) - .09, -.6, .062, (1., .70, .36), 9.)
    s.tube(iron, (20.6, 19.5, -.6), (20.6, 23.3, -.6), .045)
    for a in (11., 15.4): s.lathe(iron, a, 19.5, -1.4, [(.0, 0), (.3, .02), (.04, .06), (.04, 1.2), (.55, 1.24), (.55, 1.29), (0, 1.3)], 20); s.lamp(a, 20.95, -1.4, .07, p=7.); s.lathe(aw[a > 12], a, 22.0, -1.6, [(1.25, 0), (.6, .42), (0, .62)], 8); s.tube(iron, (a, 20.6, -1.6), (a, 22.65, -1.6), .03)
    for a in (9.6, 19.3): s.lathe(s.mat((.30, .13, .08), .8), a, 20.45, -.9, [(.28, 0), (.36, .55), (.40, .6), (0, .6)], 18); [s.rock(s.mat((.045, .11, .05), .85), (a + r.uniform(-.35, .35), 21.2 + r.uniform(0, .9), -.9), r.uniform(.18, .30), 1, 1, 1.1, .8) for _ in range(12)]
    # penthouse behind, roof sign frame and flags
    s.box(st, 12.8, 19.4, -6, 20.2, 22.6, -4, .22); s.bev(tr, 12.6, 22.6, -6, 20.4, 22.85, -3.8, .04)
    for k in range(4): s.window(13.3 + k * 1.75, 20.9, -3.98, 1.1, 1.3, .8, 'home', None, (1, 0))
    for a in (3.2, 7.): s.tube(iron, (a, 23.7, -3.4), (a, 27., -3.4), .045); s.ball(s.mat(BRASS, .3, .9), a, 27.05, -3.4, .09); s.poly(aw[a > 5], [(a, 26.9), (a + .7, 26.72), (a + 1.5, 26.9), (a + 1.45, 26.05), (a + .72, 25.86), (a, 26.0)], -3.42, .03)
    # ground floor, canopy, revolving door
    s.box(st, 0, 0, -6, W, 4.4, -.7, .22); s.bev(tr, -.15, 4.1, -6, W + .15, 4.5, .25, .05); s.bev(tr, -.08, 0, -6, W + .08, .5, .12, .04)
    for i in range(9):
        a = W / 9 * (i + .5); ww = 1.62; s.box(st, W / 9 * i, .5, -.7, a - ww / 2, 4.1, 0, .22); s.box(st, a + ww / 2, .5, -.7, W / 9 * (i + 1), 4.1, 0, .22)
        s.quad(s.glow((1., .70, .36), 1.15, 1), a - ww / 2, .5, a + ww / 2, 3.7, -.66)
        R = ww / 2; up = [(a - R - .01, 4.1), (a - R - .01, 3.1)] + [(a - R * math.cos(math.pi * k / 14), 3.1 + R * .75 * math.sin(math.pi * k / 14)) for k in range(15)] + [(a + R + .01, 3.1), (a + R + .01, 4.1)]; s.poly(st, up[::-1], -.62, .62)
        [s.box(s.frame, a - ww / 2 + ww * q / 3 - .02, .5, -.64, a - ww / 2 + ww * q / 3 + .02, 3.75, -.55) for q in range(4)]; s.box(s.frame, a - R, 2.95, -.64, a + R, 3.02, -.55)
        if i != 4:
            if i % 2: s.box(s.glow((.95, .25, .12), .8), a - R, .5, -.6, a - R + .3, 3.4, -.56); s.box(s.glow((.95, .25, .12), .8), a + R - .3, .5, -.6, a + R, 3.4, -.56)
            s.lathe(iron, a, .5, -.45, [(0, 0), (.32, .0), (.03, .04), (.03, .7), (.4, .74), (0, .76)], 14); s.lamp(a, 1.45, -.45, .08, p=6.); (s.person(a - .45, .3, -.4, 1.15) if i % 3 else None)
        s.lamp(W / 9 * i + .02 if i else .12, 3.0, .22, .10, p=8.)
    m = W / 2; s.bev(s.mat(BRASS, .32, .9), m - 2.1, 3.3, -.4, m + 2.1, 3.62, 1.9, .06); s.box(s.glow((1., .82, .52), 4.), m - 1.9, 3.25, -.2, m + 1.9, 3.3, 1.8); [s.tube(s.mat(BRASS, .32, .9), (m + q * 1.9, 0, 1.6), (m + q * 1.9, 3.3, 1.6), .06) for q in (-1, 1)]; s.person(m - 1.3, 0, 1., 1.6, m=s.mat((.12, .02, .025), .8))
    s.opts['floor'] = 0.; return s

BIRD = [  # one line of glass, bent in a workshop behind the theatre: body, breast, tail; then two wings
    [(-2.55, 1.02), (-2.05, 1.22), (-1.75, 1.42), (-1.35, 1.46), (-1.05, 1.22), (-.55, .98), (.1, .80), (.9, .46), (1.8, .06), (2.75, -.42), (2.05, -.38), (1.35, -.36), (2.35, -.95), (1.5, -.72), (.75, -.46), (.0, -.30), (-.75, .02), (-1.3, .46), (-1.62, .86), (-2.0, .98), (-2.55, 1.02)],
    [(-.62, .98), (-.55, 1.7), (-.2, 2.5), (.45, 3.3), (1.35, 3.95), (2.35, 4.3), (1.95, 3.6), (1.75, 2.9), (1.55, 2.2), (1.2, 1.5), (.75, .95), (.35, .72)],
    [(-.15, 1.75), (.45, 2.6), (1.25, 3.3)], [(.2, 1.35), (.75, 2.05), (1.4, 2.6)], [(-1.0, .42), (-1.35, -.35), (-1.45, -1.2), (-1.2, -2.05), (-.7, -1.35), (-.2, -.7), (.15, -.32)]]

def neon(s, m, pts, x, y, z, k, r):
    P = [(x + a * k, y + b * k, z) for a, b in pts]; Q = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for q in range(3): t = q / 3; Q.append(tuple(.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in range(3)))
    s.pipe(m, Q + [P[-1]], r, 8)

def theatre():
    s = Sheet('theatre', 1792, 61, 96); r = s.r; W = 19.; st = s.mat((.46, .33, .29), .75, tex=3, bump=.5); tr = s.mat((.55, .46, .38), .65, tex=4, bump=.4); br = s.mat(BRASS, .3, .9); iron = s.mat((.06, .06, .07), .5, .6, tex=7); red = s.mat((.30, .035, .045), .8); mg = s.glow((1., .07, .55), 6.5); mg2 = s.glow((1., .25, .72), 5.); cy = s.glow((.35, .85, 1.), 4.)
    H = 10.4; s.box(st, 0, 0, -8, W, H, -.6, .22)
    s.box(st, 0, 3.7, -.6, 2.6, H, .1, .22); s.box(st, W - 2.6, 3.7, -.6, W, H, .1, .22)
    for sx in (1.3, W - 1.3):
        for j in range(2): s.window(sx - .5, 5. + j * 2.5, .12, 1., 1.7, .8, 'home', None, (1, 1), sill=tr); s.box(tr, sx - .66, 6.72 + j * 2.5, .1, sx + .66, 6.9 + j * 2.5, .3)
    for i in range(7): a = 2.9 + i * 2.2; s.lathe(tr, a, 4.6, -.1, [(.36, 0), (.36, .12), (.28, .2), (.27, 2.4), (.24, 4.2), (.30, 4.3), (.40, 4.62), (.40, 4.75)], 24)
    for i in range(6): a = 3.32 + i * 2.2; s.quad(s.glow((1., .62, .28), 1.25, 1), a, 4.8, a + 1.36, 8.9, -.56); [s.box(s.frame, a + 1.36 * q / 3 - .02, 4.8, -.55, a + 1.36 * q / 3 + .02, 8.9, -.45) for q in range(4)]; [s.box(s.frame, a, 4.8 + q * 1.37, -.55, a + 1.36, 4.84 + q * 1.37, -.46) for q in range(1, 3)]; [s.quad(s.glow((.85, .12, .10), .7 * (1 - .35 * (q % 2))), a + (q * .1 if q < 4 else 1.36 - (q - 3) * .1), 4.8, a + (q * .1 if q < 4 else 1.36 - (q - 3) * .1) + .1, 8.9, -.5) for q in range(8)]; s.lathe(br, a + .68, 7.4, -.5, [(0, 0), (.22, .08), (.05, .5), (.02, 1.5)], 10); s.lamp(a + .68, 7.36, -.4, .13, p=6.); (s.person(a + .3 + .6 * (i % 2), 4.75, -.45, 1.3) if i % 2 else None)
    s.bev(tr, 2.4, 9.35, -.6, W - 2.4, 9.8, .3, .05); s.bev(tr, -.2, H - .1, -8, W + .2, H + .35, .5, .06); s.bev(tr, -.35, H + .35, -8, W + .35, H + .6, .75, .05); [s.box(tr, .1 + k * .42, H - .35, .1, .3 + k * .42, H - .1, .42) for k in range(45)]
    # curved pediment, urns
    s.poly(st, [(4.2, H + .6), (W - 4.2, H + .6)] + [(W / 2 + 5.3 * math.cos(math.pi * k / 20), H + .6 + 1.7 * math.sin(math.pi * k / 20)) for k in range(21)], -.6, .8, .04); s.ring(tr, 0, 0, 0, 1, .1, n=1) if False else None
    for k in range(20): a0, a1 = math.pi * k / 20, math.pi * (k + 1) / 20; s.strut(tr, (W / 2 + 5.3 * math.cos(a0), H + .6 + 1.7 * math.sin(a0), .1), (W / 2 + 5.3 * math.cos(a1), H + .6 + 1.7 * math.sin(a1), .1), .11, .3)
    for a in (.8, 2.8, W - 2.8, W - .8): s.lathe(tr, a, H + .6, -.1, [(.26, 0), (.26, .2), (.1, .3), (.36, .8), (.30, 1.1), (.1, 1.2), (.05, 1.5), (0, 1.52)], 18)
    # the sign: scaffold on the roof, one magenta bird in bent glass
    bx, by, k = W / 2 - .1, 16.6, 1.18
    for a in range(-3, 4): s.tube(iron, (bx + a * 1.05, H + 1., -.9), (bx + a * 1.05, 21.6 - abs(a) * .45, -.9), .045, seg=6)
    for q in range(8): s.tube(iron, (bx - 3.4, 13.2 + q * 1.05, -.88), (bx + 3.4, 13.2 + q * 1.05, -.88), .035, seg=6)
    for a in range(-3, 3): s.tube(iron, (bx + a * 1.05, 13.2, -.92), (bx + (a + 1) * 1.05, 17.4, -.92), .025, seg=6); s.tube(iron, (bx + (a + 1) * 1.05, 17.4, -.92), (bx + a * 1.05, 20.6, -.92), .025, seg=6)
    for q in (-2.6, 2.6): s.tube(iron, (bx + q, 16.5, -.9), (bx + q * 1.1, H + .8, -4.5), .05, seg=6)
    for i, p in enumerate(BIRD): neon(s, mg if i in (0, 1, 4) else mg2, p, bx, by, -.55, k, .075 if i in (0, 1, 4) else .05)
    s.ball(cy, bx - 1.62 * k, by + 1.2 * k, -.52, .085, 1); neon(s, cy, [(-3.0, -2.6), (-1.5, -2.95), (0, -2.6), (1.5, -2.95), (3.0, -2.6)], bx, by, -.6, k * .98, .05); neon(s, cy, [(-2.4, -3.05), (-1.2, -3.35), (0, -3.05), (1.2, -3.35), (2.4, -3.05)], bx, by, -.6, k * .98, .04)
    # marquee with chasing bulbs, blank letter board, doors
    s.bev(red, 2.6, 3.0, -.5, W - 2.6, 4.25, 2.0, .06); s.box(s.glow((1., .86, .62), .95), 3.0, 3.25, 2.0, W - 3.0, 4.0, 2.03)
    for q in range(4): s.box(s.black, 3.0, 3.42 + q * .17, 2.03, W - 3.0, 3.432 + q * .17, 2.05)
    a = 3.3
    while a < W - 3.4: b = r.uniform(.12, .5); s.box(s.black, a, 3.35 + .34 * r.randint(0, 1), 2.03, a + b * .5, 3.60 + .34 * r.randint(0, 1), 2.06); a += b * .5 + .1
    n = 46
    for i in range(n + 1):
        a = 2.75 + (W - 5.5) * i / n; s.lamp(a, 4.13, 2.06, .062, (1., .74, .40), 9.); s.lamp(a, 3.12, 2.06, .062, (1., .74, .40), 9.)
    s.box(s.glow((1., .80, .52), 3.), 3., 2.94, -.3, W - 3., 2.99, 1.8)
    for i in range(6): a = 3.2 + i * 2.13; s.quad(s.glow((1., .68, .36), 1.2, 1), a, .2, a + 1.8, 2.8, -.56); s.box(br, a + .88, .2, -.55, a + .92, 2.8, -.44); [s.box(br, a + q, .2, -.55, a + q + .06, 2.8, -.42) for q in (0, 1.74)]; s.box(br, a + .6, 1.2, -.5, a + .84, 1.26, -.38); s.box(br, a + .96, 1.2, -.5, a + 1.2, 1.26, -.38)
    for a, h in ((3.6, 1.5), (4.1, 1.42), (7.9, 1.55), (8.35, 1.45), (12.6, 1.5), (13.1, 1.35), (14.6, 1.52), (16.4, 1.4)): s.person(a, 0, .6 + (a % 1) * .8, h)
    for a in (.55, W - 1.75): s.box(iron, a, .8, -.5, a + 1.2, 2.9, .06); s.box(s.glow((1., .78, .5), .8), a + .1, .9, .06, a + 1.1, 2.8, .08); s.rbox(s.mat((.32, .05, .06), .8), (a + .6, 1.85, .1), (.7, 1.5, .02)); s.ball(s.mat((.7, .5, .2), .7), a + .6, 2.1, .12, .2, 1, 1, 1, .1)
    s.box(s.mat((.2, .19, .19), .5), -.1, 0, -8, W + .1, .2, .3); s.opts['floor'] = 0.; return s

def bridge():
    s = Sheet('bridge', 2048, 71, 72); s.r.seed(4); grn = s.mat((.085, .165, .155), .5, .35, tex=7, bump=.6); dk = s.mat((.06, .105, .105), .55, .35, tex=7, bump=.6); stn = s.mat(DARKST, .8, tex=3); W = 64.; T1, T2 = 14., 50.; deck = 15.6; lift = 9.0
    def bump(x):   # 1 at a tower, 0 at the ends and the middle
        d = min(abs(x - T1), abs(x - T2)); return max(0., 1 - d / (18. if T1 < x < T2 else 14.))
    top = lambda x: deck + 3.0 + 12.6 * bump(x) ** 1.35; bot = lambda x: deck - .35 - 4.0 * bump(x) ** 1.5; LG = lambda y: 1.55 - (y - 1.4 - lift) / 21.2 * 1.13
    xs = [T1 - 14, T1 - 9.6, T1 - 5.0, T1, T1 + 4.6, T1 + 9.2, T1 + 13.6, T1 + 18, T2 - 13.6, T2 - 9.2, T2 - 4.6, T2, T2 + 5.0, T2 + 9.6, T2 + 14]
    for z, m, f in ((-3.4, dk, .8), (0., grn, 1.)):
        for a, b in zip(xs, xs[1:]):
            n = 3
            for q in range(n):
                u, w = a + (b - a) * q / n, a + (b - a) * (q + 1) / n; s.strut(m, (u, top(u), z), (w, top(w), z), .17 * f, .26); s.strut(m, (u, bot(u), z), (w, bot(w), z), .19 * f, .26)
            # members made of two channels and lacing, like the real thing
            tb = abs(a - T1) < .1 or abs(a - T2) < .1 or a in (T1 + 4.6, T1 + 9.2, T1 + 13.6, T2 - 13.6) and False
            lo, hi = (a, b) if bump(a) < bump(b) or b in (T1, T2) else (b, a)
            p, q = (lo, bot(lo), z), (hi, top(hi), z)
            L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L; wd = .17 * f
            for sd in (-1, 1): s.strut(m, (p[0] + nx * wd * sd, p[1] + ny * wd * sd, z), (q[0] + nx * wd * sd, q[1] + ny * wd * sd, z), .045, .12)
            k = max(4, int(L / .5))
            for i in range(k):
                t0, t1 = i / k, (i + 1) / k; sd = 1 if i % 2 else -1; s.strut(m, (p[0] + (q[0] - p[0]) * t0 + nx * wd * sd, p[1] + (q[1] - p[1]) * t0 + ny * wd * sd, z + .06), (p[0] + (q[0] - p[0]) * t1 - nx * wd * sd, p[1] + (q[1] - p[1]) * t1 - ny * wd * sd, z + .06), .022, .02)
        for a in xs:
            if a in (T1, T2): continue
            s.strut(m, (a, bot(a), z), (a, top(a), z), .09 * f, .12)
            for y in (top(a), bot(a)): s.rbox(m, (a, y, z + .2), (.75, .62, .06), 0, 0, .02); [s.ball(m, a + u, y + w, z + .24, .035, 0) for u in (-.26, 0, .26) for w in (-.2, .2)]
        for t in (T1, T2):   # towers: four legs drawn together, a portal between them
            for sd in (-1, 1): s.strut(m, (t + sd * 2.02, 1.5, z), (t + sd * .42, 22.6 + lift, z), .24 * f, .3)
            for y in (4.6, 8., 11.2, 18.6, 21.4, 24.2, 26.8, 29.2, 31.2): w = LG(y); s.strut(m, (t - w, y, z), (t + w, y, z), .11, .14)
            for y, y2 in ((4.6, 8.), (8., 11.2), (18.6, 21.4), (21.4, 24.2), (24.2, 26.8), (26.8, 29.2)): w, w2 = LG(y), LG(y2); s.strut(m, (t - w, y, z), (t + w2, y2, z), .05, .05); s.strut(m, (t + w, y, z), (t - w2, y2, z), .05, .05)
    for t in (T1, T2):
        s.bev(grn, t - .75, 22.4 + lift, -3.7, t + .75, 22.75 + lift, .35, .05); s.lathe(grn, t, 22.75 + lift, -1.7, [(.5, 0), (.42, .3), (.12, .6), (.05, 1.5), (0, 1.52)], 12); aircraft(s, t, 24.6 + lift, -1.7, .22); s.lamp(t, 13.2, .3, .16, (1., .66, .3), 10.)
        s.bev(stn, t - 2.4, -1., -5.0, t + 2.4, 1.3, 1.5, .12); s.bev(stn, t - 2.1, 1.3, -4.6, t + 2.1, 1.75, 1.2, .08); s.poly(stn, [(t - 2.4, -1), (t - 3.1, -1), (t - 2.4, 1.0)], -3, 3.4, .05); s.poly(stn, [(t + 2.4, -1), (t + 3.1, -1), (t + 2.4, 1.0)][::-1], -3, 3.4, .05)
        for w in (-1.7, 1.7): s.lamp(t + w, 1.95, 1.0, .11, (1., .6, .25), 8.)
    # deck, its girders, railing, lamps, one late tram of windows
    s.box(dk, 0, deck - .28, -3.6, W, deck, .3); s.box(grn, 0, deck - .5, .22, W, deck + .12, .36, .2); s.box(grn, 0, deck + .12, .1, W, deck + .18, .46)
    for k in range(int(W / .8)): s.box(grn, k * .8, deck - .48, .36, k * .8 + .06, deck + .1, .42)
    railing(s, grn, 0, W, deck + .18, .34, .78, .19, .013)
    for k in range(16):
        x = 2. + k * 4.; s.tube(grn, (x, deck + .1, .4), (x, deck + 2.7, .4), .05, .035, 8); s.lathe(grn, x, deck + .1, .4, [(.12, 0), (.12, .1), (.07, .3), (.05, .32)], 10); s.pipe(grn, [(x - .42, deck + 2.6, .4), (x - .36, deck + 2.8, .4), (x, deck + 2.86, .4), (x + .36, deck + 2.8, .4), (x + .42, deck + 2.6, .4)], .025, 6)
        for q in (-.42, .42): s.lamp(x + q, deck + 2.46, .4, .15, (1., .64, .28), 14.); s.lathe(grn, x + q, deck + 2.57, .4, [(.14, 0), (.05, .1), (0, .12)], 10)
    for px, h in ((8.6, 1.2), (9.0, 1.1), (27.2, 1.2), (33.4, 1.15), (41.7, 1.2), (57.3, 1.1)): s.person(px, deck + .15, .1, h)
    for x in (xs[1], xs[2], xs[4], xs[5], xs[6], xs[7], xs[8], xs[9], xs[10], xs[12], xs[13]): s.lamp(x, top(x) + .34, .1, .12, (1., .72, .40), 8.)
    s.opts['floor'] = -1.; return s

def station():
    s = Sheet('station', 2048, 83, 84); r = s.r; st = s.mat((.50, .43, .36), .75, tex=3, bump=.5); tr = s.mat((.56, .50, .42), .65, tex=4, bump=.4); iron = s.mat((.05, .085, .09), .45, .5); cop = s.mat(COPPER, .45, .4, tex=7, bump=.5); W = 34.; m = W / 2
    # train shed: a fan of glass
    R = 8.6; cy = 5.2; s.box(st, 7.2, 0, -8, W - 7.2, 5., -.8, .2); s.quad(s.glow((1., .74, .42), .85, 1), m - R, 1.2, m + R, cy, -.9)
    n = 22
    for ring in range(4):
        r0, r1 = R * (.12 + .22 * ring), R * (.34 + .22 * ring); r1 = min(r1, R)
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; c = r.choice(W_AMB[:3] + W_WHT); p = r.uniform(.55, 1.05) * (1.15 - .16 * ring) * (.35 if r.random() < .06 else 1)
            s.quad4(s.glow(c, round(p, 1)), [(m + r0 * math.cos(a0), cy + r0 * math.sin(a0), -.9), (m + r1 * math.cos(a0), cy + r1 * math.sin(a0), -.9), (m + r1 * math.cos(a1), cy + r1 * math.sin(a1), -.9), (m + r0 * math.cos(a1), cy + r0 * math.sin(a1), -.9)])
    for i in range(n + 1): a = math.pi * i / n; s.strut(iron, (m + R * .12 * math.cos(a), cy + R * .12 * math.sin(a), -.75), (m + R * math.cos(a), cy + R * math.sin(a), -.75), .05 if i % 2 else .085, .08)
    for q in range(5): s.ring(iron, m, cy, -.72, R * (.12 + .22 * q), .07 if q < 4 else .12, 0, math.pi, 40, 6)
    for k in range(40):   # voussoirs
        a0, a1 = math.pi * k / 40, math.pi * (k + .95) / 40; f = lambda q, t: (m + q * math.cos(t), cy + q * math.sin(t)); s.poly(tr if k % 2 else st, [f(R + .02, a0), f(R + 1.0, a0), f(R + 1.0, a1), f(R + .02, a1)], -.9, 1.1, .03)
    for i in range(15): a = m - R + 2 * R * i / 14; s.box(iron, a - .06, .6, -.88, a + .06, cy, -.66)
    s.box(iron, m - R, cy - .14, -.9, m + R, cy + .14, -.5); s.box(iron, m - R, 2.9, -.9, m + R, 3.05, -.6)
    # clock under the fan
    s.lathe(s.mat(BRASS, .3, .9), 0, 0, 0, [(0, 0), (.001, 0)], 3) if False else None
    s.ring(s.mat(BRASS, .3, .9), m, cy + 3.3, -.45, 1.12, .12, n=36); s.ball(s.glow((1., .93, .78), 1.5), m, cy + 3.3, -.5, 1.08, 2, 1, 1, .08); [s.strut(s.black, (m + .86 * math.cos(math.tau * k / 12), cy + 3.3 + .86 * math.sin(math.tau * k / 12), -.36), (m + 1.0 * math.cos(math.tau * k / 12), cy + 3.3 + 1.0 * math.sin(math.tau * k / 12), -.36), .03) for k in range(12)]; s.strut(s.black, (m, cy + 3.3, -.35), (m - .42, cy + 3.72, -.35), .045); s.strut(s.black, (m, cy + 3.3, -.35), (m + .1, cy + 4.12, -.35), .032)
    # shoulder walls and domes
    for sd in (0, 1):
        X = (lambda v: v) if sd == 0 else (lambda v: W - v); bx = lambda mt, a, y0, z0, b, y1, z1, uv=.2: s.box(mt, min(X(a), X(b)), y0, z0, max(X(a), X(b)), y1, z1, uv); bv = lambda mt, a, y0, z0, b, y1, z1, r=.05: s.bev(mt, min(X(a), X(b)), y0, z0, max(X(a), X(b)), y1, z1, r)
        s.facade(min(X(.4), X(6.9)), 4.2, max(X(.4), X(6.9)), 11.2, .2, 3, 2, 1.1, 2.3, st, .4, .7, 'home', (1, 2), None, tr, tr, 7, uv=.2)
        bv(tr, .1, 11.2, -7, 7.2, 11.6, .6); bv(tr, .3, 11.6, -7, 7.0, 11.95, .4)
        bx(st, .4, 0, -7, 6.9, 4.2, -.4); [bx(st, .4 + k * 2.17, .4, -.4, .4 + k * 2.17 + .45, 4., .2) for k in range(4)]; bv(tr, .2, 3.85, -7, 7.1, 4.25, .45)
        for k in range(3): a = X(.4 + k * 2.17 + 1.3); s.quad(s.glow((1., .70, .38), 1.05, 1), a - .8, .3, a + .8, 3.4, -.36); [s.box(s.frame, a - .8 + 1.6 * q / 4 - .02, .3, -.35, a - .8 + 1.6 * q / 4 + .02, 3.4, -.28) for q in range(5)]; s.box(s.frame, a - .8, 2.5, -.35, a + .8, 2.56, -.28)
        cx = X(3.65); s.lathe(st, cx, 11.9, -3., [(2.7, 0), (2.7, .3), (2.35, .4), (2.35, 2.6), (2.7, 2.8), (2.7, 3.1)], 40)
        for k in range(9):
            a = math.pi * (k + .5) / 9; px, pz = cx + 2.38 * math.cos(a), -3 + 2.38 * math.sin(a); s.rbox(s.glow((1., .70, .36), 1.5), (px, 13.5, pz), (.42 , 1.6, .05), math.pi / 2 - a); a = math.pi * k / 9; s.tube(tr, (cx + 2.48 * math.cos(a), 12.3, -3 + 2.48 * math.sin(a)), (cx + 2.48 * math.cos(a), 14.7, -3 + 2.48 * math.sin(a)), .12, seg=8)
        s.lathe(cop, cx, 15., -3., [(2.75, 0)] + [(2.55 * math.cos(math.pi / 2 * k / 12), .15 + 3.1 * math.sin(math.pi / 2 * k / 12)) for k in range(12)] + [(.3, 3.25)], 48)
        for k in range(12):
            a = math.pi * k / 11; p = [(cx + 2.60 * math.cos(math.pi / 2 * q / 9) * math.cos(a), 15.15 + 3.14 * math.sin(math.pi / 2 * q / 9), -3 + 2.60 * math.cos(math.pi / 2 * q / 9) * math.sin(a)) for q in range(9)]; s.pipe(cop, p, .05, 5, False)
        s.lathe(tr, cx, 18.2, -3., [(.5, 0), (.5, .15), (.32, .2), (.32, .95), (.5, 1.05), (.3, 1.5), (.06, 1.8), (.04, 2.9), (0, 3.)], 20); s.lathe(s.glow((1., .76, .42), 3.), cx, 18.45, -3., [(.335, 0), (.335, .62)], 20); aircraft(s, cx, 21.5, -3, .1)
    s.poly(st, [(m - 3.4, 14.6), (m + 3.4, 14.6), (m + 2.2, 15.9), (m - 2.2, 15.9)], -.8, 1., .05); s.bev(tr, m - 2.5, 15.85, -1, m + 2.5, 16.15, .4, .05)
    [s.tube(iron, (m + q, 16.1, -.4), (m + q, 19.0 + (.7 if q == 0 else 0), -.4), .04) for q in (-1.8, 0, 1.8)]; [s.poly(s.mat(c, .85, trans=.3), [(m + q, 18.9 + t), (m + q + .6, 18.75 + t), (m + q + 1.2, 18.9 + t), (m + q + 1.15, 18.2 + t), (m + q + .6, 18.05 + t), (m + q, 18.2 + t)], -.42, .02) for q, t, c in ((-1.8, 0, (.4, .06, .05)), (0, .7, (.10, .16, .34)), (1.8, 0, (.4, .06, .05)))]
    # canopy, doors, people, kerb
    s.bev(iron, m - 8.2, 2.95, -.6, m + 8.2, 3.12, 1.6, .03); s.box(s.glow((1., .82, .55), 2.4), m - 8., 2.9, -.5, m + 8., 2.94, 1.5); [s.tube(iron, (m - 8. + k * 2., 0, 1.4), (m - 8. + k * 2., 3., 1.4), .06) for k in range(9)]
    for k in range(17): s.person(m - 8.4 + k * 1.03 + r.uniform(-.3, .3), .3, r.uniform(-.3, 1.2), r.uniform(1.35, 1.6))
    s.box(s.mat((.24, .23, .22), .6, tex=3), 0, 0, -8, W, .3, .7); s.opts['floor'] = 0.; return s

def susp():
    """The other bridge: two slim portals, one long cable, a road that hangs."""
    s = Sheet('susp', 2048, 73, 72); con = s.mat((.42, .40, .38), .72, tex=4, bump=.7); st = s.mat(DARKST, .8, tex=3); dk = s.mat((.10, .115, .135), .5, .4, tex=7, bump=.5); rp = s.mat((.20, .21, .23), .45, .6); W = 66.; T1, T2 = 13., 53.; deck = 17.4; top = 33.
    for t in (T1, T2):
        for z in (-3.6, 0):
            for sd in (-1, 1): s.poly(con, [(t + sd * 2.1, 1.), (t + sd * 1.05, 1.), (t + sd * .62, top), (t + sd * 1.42, top)], z - .5, 1., .08)
            for y, h in ((5.6, .7), (12.2, .7), (20.6, .8), (27., .8), (32.2, 1.1)): w = 1.9 - y / top * .9; s.bev(con, t - w, y, z - .45, t + w, y + h, z + .45, .08)
            for y0, y1 in ((21.4, 27.), (27.8, 32.2)): s.strut(con, (t - .85, y0, z), (t + .8, y1, z), .10, .2); s.strut(con, (t + .85, y0, z), (t - .8, y1, z), .10, .2)
        s.bev(con, t - 1.7, top, -4.3, t + 1.7, top + .4, .8, .06); s.bev(dk, t - .5, top + .4, -.5, t + .5, top + .95, .5, .1); aircraft(s, t - 1.1, top + 1.2, 0, .2); aircraft(s, t + 1.1, top + 1.2, 0, .2)
        s.bev(st, t - 3., -1., -5.4, t + 3., 1.2, 2., .14); s.bev(st, t - 2.6, 1.2, -5., t + 2.6, 1.8, 1.6, .1); [s.lamp(t + q, 2.05, 1.4, .13, (1., .6, .25), 9.) for q in (-2.2, 2.2)]
        for y in (8.8, 24.): s.lamp(t, y, .3, .11, (1., .66, .3), 9.)
    cab = lambda x: (deck + 1.5 + (top - deck - 1.1) * ((x - 33.) / 20.) ** 2) if T1 <= x <= T2 else (top + .4 - (top - deck - .2) * ((T1 - x) if x < T1 else (x - T2)) / 13.)
    for z, m in ((-3.6, dk), (0, rp)):
        for a, b in ((0., T1), (T1, T2), (T2, W)):
            n = 36; P = [a + (b - a) * i / n for i in range(n + 1)]; s.pipe(m, [(q, cab(q), z) for q in P], .13, 8)
        x = 1.
        while x < W: s.tube(m, (x, deck, z), (x, cab(x), z), .025, seg=5); x += 1.
    for x in [1. + 2 * k for k in range(33)]: s.lamp(x, cab(x) + .22, .05, .10, (1., .78, .48), 10.)
    s.box(dk, 0, deck - .3, -3.8, W, deck, .2); s.box(dk, 0, deck - 1.25, .0, W, deck - 1.12, .22); s.box(dk, 0, deck - .12, .1, W, deck + .1, .34)
    for k in range(66): s.strut(dk, (k, deck - 1.2, .1), (k + .5, deck - .1, .1), .035); s.strut(dk, (k + .5, deck - .1, .1), (k + 1, deck - 1.2, .1), .035)
    railing(s, dk, 0, W, deck + .1, .28, .7, .2, .013)
    r = s.r
    for x in (4.2, 10.8, 18.4, 23.1, 30.5, 36.2, 41.8, 46.9, 57.5, 61.6):   # late cabs and one bus
        L = 1.7; c = s.mat(r.choice([(.03, .03, .035), (.22, .05, .04), (.30, .28, .24), (.05, .08, .13)]), .3, .2); s.bev(c, x, deck + .32, -1.6, x + L, deck + .75, -.6, .08); s.bev(s.glass, x + .35, deck + .72, -1.5, x + L - .4, deck + 1.08, -.7, .1); s.lamp(x + L + .02, deck + .55, -.75, .09, (1., .93, .78), 12.); s.lamp(x - .02, deck + .55, -.75, .07, (1., .08, .05), 9.)
    s.bev(s.mat((.36, .045, .035), .4), 26.2, deck + .35, -1.9, 29.4, deck + 2.9, -.7, .1)
    for j in range(2): [s.quad(s.glow((1., .84, .56), 1.4, 1), 26.35 + k * .5, deck + .95 + j * 1.05, 26.8 + k * .5, deck + 1.5 + j * 1.05, -.68) for k in range(6)]
    for px in (7.4, 7.8, 33.6, 44.4): s.person(px, deck + .1, .0, 1.2)
    s.opts['floor'] = -1.; return s

def gantry():
    """A shipyard goliath: two legs, one enormous beam, and nothing left to lift."""
    s = Sheet('gantry', 1792, 79, 72); red = s.mat((.40, .085, .05), .5, .2, tex=7, bump=.6); dk = s.mat((.09, .10, .11), .5, .5, tex=7); con = s.mat(CONC, .8, tex=4); wh = s.mat((.52, .50, .46), .5, tex=7); W = 30.; A, B = 6.4, 21.6; y = 22.6; r = s.r
    for z, m in ((-3.2, dk), (0, red)):
        for t, w0, w1 in ((A, 1.5, .9), (B, 1.5, .5)):
            for sd in (-1, 1): s.strut(m, (t + sd * w0, 1.4, z), (t + sd * w1 * .8, y, z), .24, .3)
            n = 6
            for k in range(n):
                y0, y1 = 1.8 + (y - 2) * k / n, 1.8 + (y - 2) * (k + 1) / n; f = lambda q: w0 + (w1 * .8 - w0) * (q - 1.4) / (y - 1.4); s.strut(m, (t - f(y0), y0, z), (t + f(y0), y0, z), .10, .14); s.strut(m, (t - f(y0), y0, z), (t + f(y1), y1, z), .06, .08); s.strut(m, (t + f(y0), y0, z), (t - f(y1), y1, z), .06, .08)
        s.box(m, .6, y, z - .3, W - .6, y + .3, z + .3); s.box(m, .6, y + 2.4, z - .3, W - .6, y + 2.7, z + .3)
        for k in range(22): a, b = .7 + k * 1.3, .7 + (k + 1) * 1.3; s.strut(m, (a, y + (.2 if k % 2 else 2.5), z), (b, y + (2.5 if k % 2 else .2), z), .09, .1); s.strut(m, (a, y + .2, z), (a, y + 2.5, z), .06, .08)
    for t in (A, B):
        s.bev(dk, t - 2.2, .75, -.7, t + 2.2, 1.5, .6, .08); [s.ring(dk, t + q, .5, .1, .32, .11, n=18, seg=7) for q in (-1.7, -.9, .9, 1.7)]; [s.lamp(t + q, 1.9, .5, .10, (1., .62, .26), 9.) for q in (-1.4, 1.4)]
    railing(s, wh, .6, W - .6, y + 2.7, .3, .6, .4, .014)
    s.bev(wh, 12.2, y - .9, -.8, 14.6, y + .05, 1.0, .08); s.room(12.4, y - .75, 1.02, 2.0, .6, 1., 'home', 1.4); s.box(dk, 13.38, y - .75, 1.03, 13.42, y - .15, 1.06); s.bev(red, 16.8, y + 2.7, -1.2, 19.4, y + 3.9, .5, .08); s.window(17.2, y + 3.0, .52, .7, .6, 1., 'office'); s.window(18.2, y + 3.0, .52, .7, .6, 1., 'office')
    for q in (15.4, 15.7): s.tube(dk, (q, y, .2), (q, 18.4 + .6, .2), .022, seg=5)
    s.bev(red, 15.2, 18.2, 0, 15.9, 19.05, .4, .06); s.ring(dk, 15.55, 17.85, .2, .24, .07, -2., 2.5, 14, 7)
    for q in (.8, 7.6, 14., 21., W - .8): aircraft(s, q, y + 3.7 + (1.3 if q == 21. else 0), .1, .21)
    for q in (4., 10., 16., 24.): s.lathe(dk, q, y - .28, .1, [(.0, .3), (.08, .28), (.26, .02), (.27, 0)], 16); s.lamp(q, y - .30, .1, .19, (.86, .95, 1.), 12.)
    s.bev(con, 0, -1., -4.4, W, .34, 1.4, .08); s.person(9.4, .3, .8, 1.35); s.person(18.6, .3, .8, 1.3); [s.bev(s.mat(c, .7, .1, tex=6), 24.4 + k * 2.4 - (0 if k < 2 else 3.6), .34 + (0 if k < 2 else 1.12), -.6, 26.6 + k * 2.4 - (0 if k < 2 else 3.6), 1.42 + (0 if k < 2 else 1.12), .6, .04) for k, c in enumerate(((.06, .16, .22), (.34, .12, .05), (.32, .26, .10)))]
    s.opts['floor'] = -1.; return s

def crane():
    s = Sheet('crane', 1792, 89, 64); y = s.mat((.52, .25, .055), .5, .2, tex=7, bump=.5); dk = s.mat((.09, .10, .11), .5, .5, tex=7); con = s.mat(CONC, .8, tex=4); cx = 9.; top = 25.
    def lattice(a, b, w0, w1, n, m=y, z=0., th=.055):
        L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux
        P = lambda t, q: (a[0] + (b[0] - a[0]) * t + nx * q * (w0 + (w1 - w0) * t), a[1] + (b[1] - a[1]) * t + ny * q * (w0 + (w1 - w0) * t))
        for zz in (z, z - .9):
            for q in (-1, 1): s.strut(m, (*P(0, q), zz), (*P(1, q), zz), th)
            for i in range(n): s.strut(m, (*P(i / n, -1 if i % 2 else 1), zz), (*P((i + 1) / n, 1 if i % 2 else -1), zz), th * .5); s.strut(m, (*P(i / n, -1), zz), (*P(i / n, 1), zz), th * .5)
    lattice((cx, .6), (cx, top), .62, .62, 20); s.bev(con, cx - 1.6, 0, -1.6, cx + 1.6, .7, .7, .06); lattice((cx + 8.8, 27.4), (cx, top + 1.6), .28, .48, 13) ; lattice((cx - 8.9, 32.6), (cx + .3, top + 1.2), .26, .5, 17) if False else None
    lattice((cx - .4, top + 1.3), (cx - 7.6, top + 10.6), .5, .26, 16)     # luffing jib
    s.bev(y, cx - 1.1, top, -1.6, cx + 1.1, top + .5, .6, .04); s.bev(y, cx + 1.0, top + .3, -1.2, cx + 4.6, top + .62, .3, .03); [s.bev(con, cx + 3. + k * .5, top - .9, -1.1, cx + 3.44 + k * .5, top + .5, .2, .03) for k in range(3)]; s.bev(dk, cx + 1.3, top + .62, -1., cx + 2.7, top + 1.6, .1, .05)
    s.bev(y, cx - 1.7, top + .4, -.3, cx - .5, top + 1.9, .8, .06); s.quad(s.glow((1., .80, .5), 1.2, 1), cx - 1.62, top + .75, cx - .62, top + 1.8, .82); s.person(cx - 1.1, top + .45, .84, 1.1)
    s.strut(y, (cx + .2, top + .5, -.4), (cx + 1.4, top + 5.2, -.4), .1); s.strut(y, (cx + 2.4, top + .5, -.4), (cx + 1.4, top + 5.2, -.4), .07); s.tube(dk, (cx + 1.4, top + 5.2, -.4), (cx - 7.4, top + 10.5, -.4), .022, seg=5); s.tube(dk, (cx + 1.4, top + 5.2, -.4), (cx - 4.4, top + 6.6, -.4), .022, seg=5); s.tube(dk, (cx + 1.4, top + 5.2, -.4), (cx + 4.3, top + .6, -.4), .03, seg=5)
    hx = cx - 7.6; [s.tube(dk, (hx + q, top + 10.4, -.4), (hx + q, 19.4, -.4), .016, seg=5) for q in (-.1, .1)]; s.bev(y, hx - .2, 18.8, -.6, hx + .2, 19.45, -.2, .05); s.ring(dk, hx, 18.55, -.4, .15, .045, -2., 2.5, 12, 6)
    [s.tube(dk, (hx, 18.4, -.4), (hx + q, 17.2, -.4), .012, seg=4) for q in (-1.1, 1.1)]; [s.box(s.mat((.20, .15, .11), .7, .3, tex=7), hx - 1.4, 16.95 + k * .09, -.6, hx + 1.4, 17.02 + k * .09, -.2) for k in range(3)]
    aircraft(s, hx, top + 11.1, -.4, .19); aircraft(s, cx + 1.4, top + 5.8, -.4, .17); aircraft(s, cx + 4.5, top + .95, -.4, .13); [s.lamp(cx + .7 * (-1) ** k, 4.5 + 5 * k, .1, .08, (1., .85, .6), 7.) for k in range(4)]
    s.opts['floor'] = 0.; return s

def power():
    s = Sheet('power', 1792, 97, 72); r = s.r; bk = s.mat((.27, .125, .085), .85, tex=2, bump=.9); st = s.mat(STONE2, .7, tex=4); pale = s.mat((.48, .45, .40), .75, tex=4); iron = s.mat(STEEL, .5, .5, tex=7); W = 30.
    s.box(bk, 3, 0, -8, W - 3, 14.4, -.6, .4)
    for i in range(9): a = 3.4 + i * 2.9; s.box(bk, a - .4, 0, -.6, a + .4, 14.9, 0, .4); s.bev(st, a - .5, 14.9, -.7, a + .5, 15.3, .1, .04)
    for i in range(8):   # cathedral windows, orange with work
        a = 3.8 + i * 2.9; s.box(s.black, a, 3.4, -.7, a + 2.1, 12.8, -.58)
        for j in range(14):
            for q in range(5): s.quad(s.glow(r.choice(W_AMB), round(r.uniform(.35, 1.1), 1)) if r.random() < .72 else s.glass, a + .03 + q * .41, 3.45 + j * .66, a + .40 + q * .41, 4.05 + j * .66, -.55)
        s.poly(st, [(a - .1, 12.8), (a + 2.2, 12.8), (a + 2.2, 13.3), (a + 1.05, 13.8), (a - .1, 13.3)], -.6, .3, .03)
    s.bev(st, 2.8, 14.3, -8, W - 2.8, 14.75, -.4, .05)
    for i, (a, h, rr) in enumerate(((4., 33.6, 1.5), (W - 4., 33.6, 1.5))):
        s.box(bk, a - 2.6, 0, -4, a + 2.6, 17., .4, .4); s.bev(st, a - 2.8, 17., -4.2, a + 2.8, 17.5, .6, .05); s.box(bk, a - 2.1, 17.5, -3.6, a + 2.1, 19.4, .0, .4); s.bev(st, a - 2.3, 19.4, -3.8, a + 2.3, 19.8, .2, .05)
        for q in range(7): s.box(bk, a - 2.2 + q * .68, 1, .4, a - 1.95 + q * .68, 16.6, .55, .4)
        prof = [(rr * 1.12, 0), (rr * 1.12, .5), (rr, .8), (rr * .86, h - 21.5), (rr * .9, h - 21.4), (rr * .9, h - 20.9), (rr * .84, h - 20.8), (rr * .82, h - 20.2), (rr * .96, h - 20.0), (rr * .96, h - 19.8), (rr * .7, h - 19.8)]
        s.lathe(pale, a, 19.8, -1.8, prof, 48)
        for q in range(22): t = math.pi * q / 21; k = .97; s.tube(pale, (a + rr * math.cos(t) * k, 20.7, -1.8 + rr * math.sin(t) * k), (a + rr * .87 * math.cos(t) * k, 19.8 + h - 21.6, -1.8 + rr * .87 * math.sin(t) * k), .06, seg=5)
        for q in (-1, 0, 1): s.lamp(a + q * rr * .93, 19.8 + h - 20.0 + .3, -1.8 + (rr if q == 0 else 0), .15, (1., .10, .05), 9.); s.lamp(a + q * rr * .98, 26.5, -1.8 + (rr if q == 0 else 0), .13, (1., .10, .05), 9.)
        for j in range(3): s.window(a - .5, 4.5 + j * 4.2, .56, 1., 2.2, .8, 'office', None, (1, 3))
    s.box(bk, 9, 14.6, -7, 21, 18.2, -2.4, .4); s.bev(st, 8.8, 18.2, -7.2, 21.2, 18.6, -2.2, .05); [s.window(9.5 + k * 1.42, 15.7, -2.38, .9, 1.7, .75, 'office', None, (1, 2)) for k in range(8)]
    for k in range(3): s.lathe(iron, 11.5 + k * 3.5, 18.6, -4, [(.7, 0), (.7, .9), (.9, 1.), (.6, 1.4), (0, 1.5)], 20)
    s.pipe(iron, [(8.2, 2.4, .5), (15., 2.4, .5), (15., 1.2, .5), (21.8, 1.2, .5)], .28, 14); s.pipe(iron, [(8.2, 1.6, .7), (12., 1.6, .7), (12., .6, .7), (21.8, .6, .7)], .18, 12)
    s.box(s.mat(DARKST, .8, tex=3), 0, 0, -8, W, .9, 1.0, .2); [s.lamp(2. + k * 5.2, 2.9, 1., .12) or s.tube(iron, (2. + k * 5.2, .9, .9), (2. + k * 5.2, 2.8, .9), .05) for k in range(6)]
    s.opts['floor'] = 0.; return s

def tankf():
    s = Sheet('tankf', 1280, 101, 72); tank(s, 1.6, 0, 0, 1.45, 2.3, 1.9); s.box(s.mat(TAR, .85, tex=5), -.3, -.5, -2, 3.5, 0, 1.6); s.opts['dim'] = .8; s.lamp(.55, 1.72, 1.2, .07, p=6.); return s

def clutter():
    s = Sheet('clutter', 1536, 103, 72); r = s.r; tar = s.mat(TAR, .85, tex=5); met = s.mat((.22, .235, .25), .45, .5, tex=7); bk = s.mat(BRICK2, .85, tex=2); W = 12.
    s.box(bk, 0, 0, -.4, W, 1.0, .1, .42); s.bev(s.mat(STONE2, .7, tex=4), -.1, .98, -.5, W + .1, 1.14, .2, .04)
    s.bev(met, .7, 1.1, -2., 2.9, 2.5, -.8, .05); [s.box(s.frame, .85 + k * .17, 1.35, -.8, .97 + k * .17, 2.3, -.75) for k in range(11)]; s.lathe(met, 1.8, 2.5, -1.4, [(.7, 0), (.7, .28), (.62, .34), (0, .36)], 28)
    s.box(bk, 4.0, 1, -2.4, 5.6, 3.4, -.9, .42); s.bev(s.mat(STONE2, .7, tex=4), 3.9, 3.4, -2.5, 5.7, 3.56, -.8, .03); [s.lathe(s.mat((.34, .15, .09), .8), 4.3 + k * .5, 3.56, -1.6, [(.17, 0), (.13, .55), (.17, .6), (.17, .68), (0, .68)], 16) for k in range(3)]
    s.pipe(met, [(6.3, 1.1, -.8), (6.3, 2.5, -.8), (6.75, 2.85, -.8), (7.2, 2.5, -.8), (7.2, 2.25, -.8)], .15, 14); s.lathe(met, 8.0, 1.1, -1., [(.2, 0), (.2, 1.1), (.34, 1.15), (.40, 1.45), (.34, 1.75), (.0, 1.85)], 20); [s.box(s.frame, 8. + .37 * math.cos(math.tau * k / 14) - .02, 2.28, -1. + .37 * math.sin(math.tau * k / 14) - .02, 8. + .37 * math.cos(math.tau * k / 14) + .02, 2.8, -1. + .37 * math.sin(math.tau * k / 14) + .02) for k in range(14)]
    s.poly(met, [(9., 1.1), (11.4, 1.1), (11.4, 2.0), (10.2, 2.7), (9., 2.0)], -2., 1.1, .03); [s.quad(s.glow((1., .72, .38), .9, 1), 9.12 + k * .56, 1.3, 9.6 + k * .56, 1.95, -.88) for k in range(4)]
    antenna(s, 3.4, 1.1, -1.2, 3.4); antenna(s, 11.6, 1.1, -.8, 2.6, 4); s.cable(s.black, (3.4, 4.3, -1.2), (11.6, 3.5, -.8), .5, .014, 20); s.lathe(s.mat((.4, .4, .4), .5), 5.0, 3.9, -.7, [(0, 0), (.4, .16), (.42, .19), (0, .05)], 20)
    s.opts['dim'] = .8; s.opts['floor'] = 0.; return s

def wall():
    s = Sheet('wall', 2048, 107, 72); r = s.r; st = s.mat((.30, .285, .27), .72, tex=3, bump=1.); cap = s.mat((.38, .36, .33), .65, tex=4); iron = s.mat((.045, .06, .06), .45, .5); weed = s.mat((.035, .07, .035), .7, tex=5); W = 28.
    s.box(st, 0, -1.2, -3, W, 3.0, 0, .2); s.box(s.mat((.055, .06, .05), .35, tex=5), 0, -1.2, 0, W, .30, .03, .3); [s.rock(r.choice([weed, s.mat((.05, .075, .03), .6, tex=5), s.mat((.03, .05, .035), .4, tex=5)]), (q * .11 + r.uniform(-.06, .06), .16 + .20 * math.sin(q * .13) * math.sin(q * .047) + r.uniform(-.55, .10) * r.random(), .06 + (.29 if (q * .11 - 2.) % 4 < .5 or (q * .11 - 2.) % 4 > 3.5 else 0)), r.uniform(.05, .13), 1, r.uniform(.8, 1.5), r.uniform(.8, 2.4), .4, r.uniform(0, 6)) for q in range(255)]; s.bev(cap, 0, 2.95, -3, W, 3.25, .22, .05); s.box(st, 0, 3.2, -.9, W, 3.9, -.3, .25); s.bev(cap, 0, 3.88, -1.0, W, 4.08, -.16, .05)
    for k in range(7):
        a = 2. + k * 4.; s.bev(st, a - .5, -1.2, -.5, a + .5, 3.0, .28, .05); s.bev(cap, a - .6, 3.88, -1.1, a + .6, 4.2, .02, .05)
        s.lathe(iron, a, 4.2, -.55, [(.30, 0), (.30, .12), (.16, .22), (.10, .5), (.13, .62), (.07, .72), (.055, 1.6), (.10, 1.66), (.05, 1.76), (.05, 2.0), (.14, 2.06)], 16)
        s.lathe(s.glow((1., .68, .32), 4.), a, 6.28, -.55, [(0, 0), (.15, .02), (.24, .3), (.20, .5), (0, .54)], 18); s.lathe(iron, a, 6.8, -.55, [(.24, 0), (.10, .14), (.03, .2), (.03, .36), (0, .38)], 14); [s.tube(iron, (a + .2 * math.cos(t), 6.27, -.55 + .2 * math.sin(t)), (a + .24 * math.cos(t), 6.82, -.55 + .24 * math.sin(t)), .014, seg=5) for t in (0, 1.2, 2, 3.14)]
        s.ring(iron, a, 1.5, .36, .24, .045, n=20, seg=6); s.ball(iron, a, 1.76, .32, .1)      # mooring rings
        s.cable(iron, (a, 1.3, .4), (min(W, a + 4), 1.3, .4), .5, .035, 18)
    for a in (12., 24.): s.box(s.black, a - .62, -.3, -.02, a + .62, .9, .06); s.ball(s.black, a, .9, .02, .62, 2, 1, 1, .08); s.ring(cap, a, .9, .08, .70, .12, 0, math.pi, 16, 6); [s.bev(cap, a + q - .1, -.4, 0, a + q + .1, .92, .18, .03) for q in (-.72, .72)]; [s.tube(iron, (a + q, -.3, .1), (a + q, 1.4 - abs(q) * .5, .1), .025, seg=6) for q in (-.36, -.12, .12, .36)]
    a = 14.; [s.bev(cap, a - 1.3 + .0 * k, -1.2, 0, a + 1.3 - .0 * k, 2.7 - k * .42, .3 + k * .22, .02) for k in range(9)] if False else None
    [s.box(iron, 18.35 + q, -.8, .1, 18.41 + q, 3.6, .16) for q in (0, .5)]; [s.box(iron, 18.35, -.6 + k * .32, .1, 18.91, -.56 + k * .32, .16) for k in range(13)]
    s.person(7.6, 3.6, -1.6, 1.5); s.person(8.1, 3.6, -1.6, 1.4); s.person(19.4, 3.6, -1.5, 1.45)
    s.opts.update(floor=-1.2, keepx=1, view=(0, -1.2, W, 7.3)); return s

def _hull(s, m, L, h, rake=1.4, d=1.4):
    s.poly(m, [(rake * .55, -.6), (L - rake * .7, -.6), (L, h * .92), (L - .1, h), (.1, h + .1), (0, h)], -d, d * 1.6, .05)

def bargea():
    s = Sheet('bargea', 1536, 109, 72); r = s.r; hull = s.mat((.055, .07, .085), .5, .3, tex=7); band = s.mat((.33, .07, .045), .55, tex=7); wd = s.mat((.25, .15, .08), .75, tex=6); cr = s.mat((.52, .44, .32), .7, tex=4); br = s.mat(BRASS, .3, .9); L = 15.
    _hull(s, hull, L, 1.0); s.box(band, .5, .62, .84, L - .5, .84, .88); s.strut(wd, (0, 1.05, .8), (L, 1.0, .8), .06, .08)
    s.bev(cr, 4.0, 1.0, -1., 11.2, 2.1, .5, .06); s.bev(wd, 3.8, 2.06, -1.2, 11.4, 2.2, .7, .04)
    for k in range(5): a = 4.5 + k * 1.35; s.room(a, 1.3, .52, .85, .52, .85, 'home', 1.3); s.ring(br, 0, 0, 0, .1, .01, n=1) if False else None; [s.box(br, *q) for q in ((a - .04, 1.26, .5, a + .89, 1.31, .6), (a - .04, 1.8, .5, a + .89, 1.85, .6), (a - .04, 1.26, .5, a + .01, 1.85, .6), (a + .84, 1.26, .5, a + .89, 1.85, .6))]
    s.bev(wd, 11.4, 1.0, -1., 13.3, 3.1, .4, .05); s.bev(cr, 11.2, 3.05, -1.2, 13.5, 3.22, .6, .04); s.window(11.65, 1.95, .42, .6, .8, 1., 'home', s.mat(BRASS, .3, .9), (0, 0)); s.window(12.45, 1.95, .42, .6, .8, 1., 'home', s.mat(BRASS, .3, .9), (0, 0)); s.person(12.8, 1.7, .5, 1.05)
    s.tube(hull, (6., 2.2, -.4), (6., 3.3, -.4), .12); s.lathe(hull, 6., 3.3, -.4, [(.2, 0), (.05, .16), (0, .17)], 12)
    for k in range(5): a = 7.2 + k * .75; s.lathe(s.mat((.32, .13, .08), .8), a, 2.2, -.1, [(0, 0), (.13, 0), (.18, .26), (0, .26)], 12); [s.rock(s.mat((.04, .10, .04), .85), (a + r.uniform(-.2, .2), 2.6 + r.uniform(0, .3), -.1), r.uniform(.09, .16), 0) for _ in range(5)]
    s.tube(wd, (2.2, 1., -.2), (2.2, 4.6, -.2), .06); s.cable(s.black, (2.2, 4.5, -.2), (12.4, 3.3, -.2), .5, .012, 20); [s.lamp(2.2 + 10.2 * t, 4.5 - 1.2 * t - .5 * 4 * t * (1 - t) - .08, -.2, .055, (1., .7, .36), 8.) for t in [k / 13 for k in range(1, 13)]]
    s.lamp(.6, 1.6, .2, .09, (.3, 1., .5), 6.); s.tube(hull, (.6, 1., .2), (.6, 1.55, .2), .03); [s.ring(s.black, 1.6 + k * 2.6, .45, .95, .24, .09, n=16, seg=7) for k in range(5)]
    s.opts['floor'] = -.35; return s

def bargeb():
    s = Sheet('bargeb', 1536, 113, 64); r = s.r; hull = s.mat((.14, .065, .045), .6, .3, tex=7); dk = s.mat((.05, .055, .06), .5, .4, tex=7); cr = s.mat((.40, .42, .40), .6, tex=7); sand = s.mat((.36, .27, .16), .95, tex=5); L = 20.
    _hull(s, hull, L, 1.25, 1.8, 1.8); s.box(dk, .4, 1.0, 1.05, L - .3, 1.25, 1.12); [s.box(hull, 1. + k * 1., -.4, 1.08, 1.07 + k * 1., 1.1, 1.14) for k in range(18)]
    s.bev(dk, 2.6, 1.2, -1.6, 14.6, 1.75, .9, .04); [s.box(dk, 2.8 + k * .9, 1.2, .9, 2.9 + k * .9, 1.75, .98) for k in range(13)]
    for a, w, h in ((4.6, 2.0, 1.15), (8.4, 2.4, 1.4), (12.2, 2.0, 1.1)): s.lathe(sand, a, 1.65, -.3, [(w, 0), (w * .7, h * .38), (w * .35, h * .78), (w * .12, h * .97), (0, h)], 26)
    s.bev(cr, 15.4, 1.2, -1.4, 18.6, 3.1, .6, .06); s.bev(cr, 15.9, 3.1, -1.2, 18.0, 4.7, .4, .06); s.bev(dk, 15.6, 4.65, -1.4, 18.3, 4.85, .7, .04); [s.window(16.05 + k * .63, 3.65, .42, .55, .75, 1. if k == 1 else .6, 'home', dk, (0, 0)) for k in range(3)]; [s.room(15.8 + k * .95, 1.9, .62, .5, .5, .75, 'home', 1.2) or s.ring(dk, 16.05 + k * .95, 2.15, .66, .29, .06, n=18, seg=6) for k in range(3)]
    s.tube(dk, (18.2, 3.1, -.6), (18.2, 5.2, -.6), .22, .2, 16); s.tube(dk, (16.9, 4.8, -.4), (16.9, 6.6, -.4), .035); s.lamp(16.9, 6.65, -.4, .08, (1., .9, .7), 7.); s.lamp(18.45, 4.3, .5, .08, (1., .1, .06), 7.); railing(s, dk, .4, 2.6, 1.25, .7, .55, .3); s.person(1.6, 1.2, .3, 1.2)
    [s.ring(s.black, 2. + k * 3.2, .55, 1.2, .3, .11, n=16, seg=7) for k in range(6)]; s.opts['floor'] = -.35; return s

def viaduct():
    s = Sheet('viaduct', 2048, 127, 72); r = s.r; W = 28.; bk = s.mat((.30, .145, .095), .85, tex=2, bump=.9); st = s.mat(STONE2, .72, tex=4); iron = s.mat((.06, .10, .105), .5, .5, tex=7); y = 8.2
    n = 4; d = W / n; ow = 5.2; R = ow / 2; sp = 3.7
    for i in range(n):
        a = d * i; m = a + d / 2; pts = [(a, 0), (m - R, 0), (m - R, sp)] + [(m - R * math.cos(math.pi * k / 24), sp + R * math.sin(math.pi * k / 24)) for k in range(1, 24)] + [(m + R, sp), (m + R, 0), (a + d, 0), (a + d, y), (a, y)]
        s.poly(bk, pts, -5, 5)
        for k in range(26): t0, t1 = math.pi * k / 26, math.pi * (k + .95) / 26; f = lambda q, t: (m + q * math.cos(t), sp + q * math.sin(t)); s.poly(st if k % 2 else bk, [f(R + .01, t0), f(R + .55, t0), f(R + .55, t1), f(R + .01, t1)], -.1, .24, .02)
        for sd in (-1, 1): s.bev(st, m + sd * R - .16, sp - .25, -4.9, m + sd * R + .16, sp + .02, .14, .03)
        s.box(bk, a - .5 if i else 0, 0, 0, a + .5, y - .6, .28, .42); s.bev(st, a - .6 if i else 0, y - 1., -.1, a + .6, y - .6, .4, .04)
        s.pipe(iron, [(m - .05, sp + R - .05, .1), (m - .05, sp + R - .5, .1)], .025); s.lathe(iron, m - .05, sp + R - .75, .1, [(.24, 0), (.06, .2), (.03, .26)], 14); s.lamp(m - .05, sp + R - .8, .1, .1, p=9.)
    s.box(bk, W - .5, 0, 0, W, y - .6, .28, .42); s.bev(st, 0, y - .05, -5, W, y + .25, .35, .04); [s.box(st, k * .5 + .1, y - .28, 0, k * .5 + .34, y - .05, .26) for k in range(56)]; s.box(bk, 0, y + .2, -.2, W, y + .75, .12, .42); s.bev(st, 0, y + .72, -.28, W, y + .88, .2, .03)
    s.opts.update(floor=0., keepx=1, view=(0, 0, W, 9.4)); return s

def train():
    s = Sheet('train', 2048, 131, 84); r = s.r; body = s.mat((.055, .13, .115), .35, .3, tex=7, bump=.2); cream = s.mat((.55, .48, .34), .45, tex=7, bump=.2); dk = s.mat((.05, .05, .055), .5, .5, tex=7); roof = s.mat((.19, .20, .21), .55, .3, tex=7)
    for c in range(3):
        x = c * 9.7; L = 9.3; s.bev(body, x, .75, -1.6, x + L, 1.72, 0, .06); s.bev(cream, x, 1.70, -1.6, x + L, 2.80, -.02, .05); s.box(dk, x, 1.68, -.02, x + L, 1.74, .03)
        s.poly(roof, [(x - .05, 2.76), (x + L + .05, 2.76), (x + L - .1, 3.02), (x + L - .5, 3.16), (x + .5, 3.16), (x + .1, 3.02)], -1.6, 1.62, .04); [s.bev(roof, x + 1. + k * 1.6, 3.14, -1., x + 1.9 + k * 1.6, 3.32, -.5, .04) for k in range(5)]
        k = 0; a = x + .3
        while a < x + L - .7:
            door = k in (2, 6); w = .74 if door else .86
            if door:
                s.box(s.black, a - .04, .72, -.01, a + w + .04, 2.7, .03); s.box(body, a, .75, .0, a + w, 2.66, .05); s.quad(s.glow((1., .84, .56), 1.6, 1), a + .1, 1.75, a + .33, 2.5, .055); s.quad(s.glow((1., .84, .56), 1.6, 1), a + .41, 1.75, a + .64, 2.5, .055); s.box(s.black, a + .355, .75, .05, a + .385, 2.66, .06)
            else:
                p = r.uniform(1.1, 1.6); s.quad(s.glow((1., .82, .54), round(p, 1), 1), a, 1.80, a + w, 2.60, .01); s.box(s.glow((1., .93, .8), 3.5), a + .05, 2.53, .012, a + w - .05, 2.57, .02)
                for q in range(2):
                    if r.random() < .62: hx = a + .22 + q * .42 + r.uniform(-.06, .06); s.ball(s.black, hx, 2.10, .03, .095, 1, 1, 1.15, .3); s.poly(s.black, [(hx - .17, 1.80), (hx + .17, 1.80), (hx + .13, 1.95), (hx, 2.02), (hx - .13, 1.95)], .02, .02)
                for q in ((a - .04, 1.76, a + w + .04, 1.81), (a - .04, 2.59, a + w + .04, 2.64), (a - .04, 1.76, a + .01, 2.64), (a + w - .01, 1.76, a + w + .04, 2.64)): s.box(dk, q[0], q[1], .0, q[2], q[3], .06)
            a += w + .13; k += 1
        for b in (1.9, L - 1.9):
            s.bev(dk, x + b - 1.1, .38, -.5, x + b + 1.1, .66, -.1, .04)
            for w in (-.7, .7): s.lathe(dk, 0, 0, 0, [(0, 0), (.001, 0)], 3) if False else None; s.ring(dk, x + b + w, .33, -.2, .28, .055, n=20, seg=6); s.ball(dk, x + b + w, .33, -.22, .24, 1, 1, 1, .2)
        s.box(dk, x + 3.4, .42, -.7, x + 5.8, .76, -.15); s.box(dk, x + .1, .66, -1.4, x + L - .1, .78, -.04)
        if c < 2: s.box(s.black, x + L - .02, .9, -1.2, x + L + .44, 2.7, -.3)
    s.poly(cream, [(28.7, 1.70), (29.25, 1.74), (29.05, 2.55), (28.7, 2.78)], -1.4, 1.36, .03); s.poly(body, [(28.7, .75), (29.35, .82), (29.27, 1.72), (28.7, 1.72)], -1.4, 1.38, .03); s.lamp(29.33, 1.25, -.3, .13, (1., .95, .82), 11.); s.lamp(-.02, 1.2, -.2, .09, (1., .08, .05), 9.)
    s.opts['floor'] = 0.; return s

def skyline(name, seed, W, H, px, wsize, dens, lit, tone, landmarks, dim=1.):
    s = Sheet(name, px, seed, 40); r = s.r; cols = [s.mat([q * tone * k for q in c], .85, tex=4, bump=.3) for c in ((.30, .29, .31), (.33, .24, .20), (.24, .27, .32), (.36, .32, .27)) for k in (1., .75, .55)]; x = -4.
    gl = [s.glow(c, p) for c in W_AMB + W_WHT + W_AMB + C_FLU for p in (.7, 1.2, 1.8)] + [s.glow(C_TV[1], .8), s.glow((1., .25, .6), 1.2)]; red = s.glow((1., .10, .05), 8.); layer = 0
    back = [s.mat([q * tone * k for q in (.22, .23, .30)], .9, tex=4, bump=.3) for k in (.8, .6)]; far = [s.glow(c, p) for c in W_AMB[:3] + W_WHT for p in (.35, .6)]; bx = -5.
    while bx < W + 3:
        bw = r.uniform(2.2, 5.5); bh = H * r.uniform(.42, .74); m = r.choice(back); s.box(m, bx, 0, -20, bx + bw, bh, -14, .15); q = r.random()
        if q < .3: s.box(m, bx + bw * .25, bh, -19, bx + bw * .75, bh + H * .05, -14.3, .15); s.tube(m, (bx + bw / 2, bh, -15), (bx + bw / 2, bh + H * .16, -15), .08, .03, 6)
        elif q < .45: s.poly(m, [(bx, bh), (bx + bw, bh), (bx + bw / 2, bh + bw * .5)], -18, 3)
        elif q < .55: s.poly(m, [(bx, bh), (bx + bw, bh), (bx + bw, bh + bw * .35)], -18, 3)
        g = wsize * 1.5; L = lit * r.uniform(.5, 1.6)
        for j in range(int(bh * .5 / g), int((bh - .3) / g)):
            for i in range(int((bw - .3) / g)):
                if r.random() < L: a, b = bx + .22 + i * g, .3 + j * g; s.quad(r.choice(far), a, b, a + wsize * .75, b + wsize * .85, -13.98)
        bx += bw + r.choice([-.8, .2, 1.4, 3.])
    while x < W + 2:
        w = r.uniform(2.6, 7.5); e = abs(((x + w / 2) / W) * 2 - 1); h = H * (r.uniform(.22, .52) + (.40 * r.random() ** 3)) ; z = -r.uniform(0, 9); m = r.choice(cols); x1 = x + w; s.box(m, x, 0, z - 4, x1, h, z, .15); y = h
        q = r.random()
        if q < .30: s.box(m, x + w * .18, h, z - 3, x1 - w * .18, h + H * .07, z - .4, .15); y += H * .07; two = r.random() < .5; (s.box(m, x + w * .32, y, z - 3, x1 - w * .32, y + H * .06, z - .8, .15) if two else None); y += H * .06 if two else 0; s.tube(m, (x + w / 2, y - .1, z - 1.6), (x + w / 2, y + H * r.uniform(.05, .18), z - 1.6), .10, .03, 6)
        elif q < .44: s.poly(m, [(x, h), (x1, h), (x + w / 2, h + w * .36)], z - 3, 3)
        elif q < .56 and w > 3: tank(s, x + w * .6, h, z - 1.5, .8, 1.3, 1.)
        elif q < .66: s.poly(m, [(x, h), (x1, h), (x1, h + w * .5)], z - 3, 3)
        elif q < .74: s.lathe(m, x + w / 2, h, z - 2.4, [(w * .34, 0), (w * .34, .6), (w * .3, 1.2), (w * .16, 1.9), (.12, 2.4), (.05, 3.4), (0, 3.4)], 20)
        else: [s.box(m, x + r.uniform(.2, w - .9), h, z - 2, x + w - .2, h + r.uniform(.3, .9), z - 1, .15) for _ in range(2)]
        if h > H * .62: s.ball(red, x + w * .5, h + H * .2, z, .14 * wsize / .34, 1); s.tube(m, (x + w * .5, h, z - .1), (x + w * .5, h + H * .2, z - .1), .05, seg=5)
        for _ in range(3):
            a = x + r.uniform(.3, w - .4)
            if q >= .74 or q < .30: s.tube(m, (a, h - .1, z - .6), (a, h + r.uniform(.5, 1.6) + (H * .07 if q < .30 and w * .18 < a - x < w * .82 else 0), z - .6), .045, seg=5)
        dx, dy = wsize * r.uniform(1.4, 1.95), wsize * r.uniform(1.6, 2.2); nx, ny = int((w - .3) / dx), int((h - .6) / dy); L = lit * r.uniform(.35, 1.5); st = r.random()
        for j in range(ny):
            Lj = L if r.random() < .85 else min(.95, L * 2.6)
            for i in range(nx):
                if r.random() < Lj:
                    a, b = x + .25 + i * dx + (w - .3 - nx * dx) / 2, .5 + j * dy; ww, wh = (wsize * .62, wsize) if st < .6 else (wsize * 1.15, wsize * .7); s.quad(r.choice(gl), a, b, a + ww, b + wh, z + .02)
        x = x1 + r.choice([-1.2, -.6, 0, .1, .5])
    for kind, a in landmarks:
        m = cols[3] if kind != 'gas' else cols[2]
        if kind == 'dome':
            s.box(m, a - 4, 0, -3, a + 4, H * .34, 1, .15); s.lathe(m, a, H * .34, -1., [(3.0, 0), (3.0, .6), (2.6, .8), (2.6, 2.6), (2.9, 2.8)] + [(2.6 * math.cos(math.pi / 2 * k / 10), 2.9 + 3.3 * math.sin(math.pi / 2 * k / 10)) for k in range(10)] + [(.35, 6.2), (.35, 7.2), (.1, 7.8), (.04, 9.), (0, 9.)], 36); [s.quad(gl[5], a - 2.2 + k * .55, H * .34 + 1.1, a - 1.95 + k * .55, H * .34 + 2.3, 1.7) for k in range(9)]; [s.quad(gl[4], a - 3.5 + k * .9, 1.5, a - 3.1 + k * .9, H * .22, 1.02) for k in range(8)]
        if kind == 'spire': s.box(m, a - 1.3, 0, -1, a + 1.3, H * .55, 1.2, .15); s.poly(m, [(a - 1.4, H * .55), (a + 1.4, H * .55), (a, H * .98)], -.4, 1.4); s.ball(gl[8], a, H * .47, 1.2, .62, 1, 1, 1, .1)
        if kind == 'wheel':
            cy = H * .42; R = H * .36; s.ring(cols[2], a, cy, 1.4, R, .09, n=60, seg=5); s.ring(cols[2], a, cy, 1.4, R * .93, .05, n=60, seg=5); [s.strut(cols[2], (a, cy, 1.4), (a + R * math.cos(math.tau * k / 24), cy + R * math.sin(math.tau * k / 24), 1.4), .03) for k in range(24)]; [s.ball(s.glow((.75, .9, 1.) if k % 2 else (1., .7, .4), 5.), a + R * 1.04 * math.cos(math.tau * k / 36), cy + R * 1.04 * math.sin(math.tau * k / 36), 1.5, .13, 0) for k in range(36)]; s.strut(cols[0], (a, cy, 1.6), (a - R * .5, 0, 1.6), .14); s.strut(cols[0], (a, cy, 1.6), (a + R * .5, 0, 1.6), .14)
        if kind == 'gas': [s.ring(cols[2], 0, 0, 0, 1, .01, n=1) if False else s.strut(cols[2], (a + 4 * math.cos(math.pi * k / 8), 0, 1 + 1.5 * math.sin(math.pi * k / 8)), (a + 4 * math.cos(math.pi * k / 8), H * .5, 1 + 1.5 * math.sin(math.pi * k / 8)), .11) for k in range(9)]; [s.strut(cols[2], (a - 4, H * .5 * q / 4, 1.8), (a + 4, H * .5 * q / 4, 1.8), .07) for q in range(1, 5)]; s.lathe(m, a, 0, -2.5, [(3.7, 0), (3.7, H * .3), (2.4, H * .35), (0, H * .37)], 36)
        if kind == 'stack': s.tube(m, (a, 0, 0), (a, H * .9, 0), .9, .55, 20); [s.ball(red, a + q, H * .88, .7, .16, 0) for q in (-.5, .5)]
        if kind == 'cable': [s.box(cols[1], a + q - .4, 0, .5, a + q + .4, H * .62, 1.3, .15) for q in (0, 26)]; s.cable(cols[1], (a, H * .62, 1), (a + 26, H * .62, 1), H * .44, .10, 34); s.box(cols[1], a - 12, H * .13, .6, a + 38, H * .16, 1.4); [s.lamp(a - 12 + k * 1.6, H * .16 + .35, 1.4, .11, (1., .66, .3), 7.) for k in range(32)]; [s.strut(cols[1], (a + 1.3 * k, H * .16, 1), (a + 1.3 * k, H * .62 - H * .44 * 4 * (k / 20) * (1 - k / 20), 1), .03) for k in range(1, 20)]
    s.opts.update(floor=0., keepx=1, view=(0, 0, W, H * 1.12), dim=dim, stroke=.45, ragged=.4, gain=1.4); return s

def sky1a(): return skyline('sky1a', 201, 78., 25., 2048, .34, 1, .40, 1.05, [('dome', 22.), ('stack', 55.)])
def sky1b(): return skyline('sky1b', 207, 74., 23., 2048, .34, 1, .38, 1.05, [('spire', 16.), ('gas', 52.)])
def sky2a(): return skyline('sky2a', 211, 104., 28., 2048, .34, 1, .34, .85, [('spire', 30.), ('wheel', 74.)])
def sky2b(): return skyline('sky2b', 219, 96., 26., 2048, .34, 1, .33, .85, [('cable', 34.), ('dome', 84.)])
def sky3(): return skyline('sky3', 223, 150., 30., 2048, .40, 1, .30, .7, [('spire', 40.), ('stack', 96.), ('dome', 122.)])

def maudroof():
    """The bit of wall Maud stands at: a brass telescope nobody has paid for in years."""
    s = Sheet('scope', 768, 229, 72); br = s.mat(BRASS, .3, .9); g = s.mat((.07, .15, .15), .5, .3, tex=7); s.lathe(g, .6, 0, 0, [(.3, 0), (.3, .06), (.12, .12), (.09, .9), (.14, .96), (.14, 1.04), (0, 1.05)], 20); s.strut(g, (.6, 1., 0), (.6, 1.35, 0), .05); s.tube(g, (.12, 1.32, 0), (1.05, 1.62, 0), .13, .17, 20); s.tube(br, (1.05, 1.62, 0), (1.12, 1.643, 0), .19, .19, 20); s.tube(br, (.0, 1.281, 0), (.12, 1.32, 0), .09, .11, 16); return s
scope = maudroof

def _ground(name, seed, T, fn):
    s = Sheet(name, 720, seed, 48); fn(s, T); s.opts.update(view=(0, 0, T, T), ground=1); return s
def embank():
    def f(s, T):
        T2 = T * 1.22; r = s.r; ms = [s.mat([q * k for q in (.27, .265, .27)], .42, tex=5, bump=.5) for k in (.7, .85, 1., 1.15)]; s.box(s.mat((.05, .05, .05), .5, tex=5), -1, -1, -.3, T2 + 1, T2 + 1, 0); y = 0
        while y < T2:
            h = .46; x = -r.uniform(0, .8)
            while x < T2: w = r.uniform(.5, .95); s.bev(r.choice(ms), x + .015, y + .015, -.2, x + w - .015, y + h - .015, .05 + r.uniform(-.018, .018), .035); x += w
            y += h
    return _ground('embank', 233, 6., f)
def gravel():
    def f(s, T):
        r = s.r; ms = [s.mat(c, .8, tex=5) for c in ((.20, .19, .19), (.27, .25, .23), (.14, .14, .15), (.24, .20, .17), (.31, .30, .29))]; s.box(s.mat((.07, .07, .075), .8, tex=5), -1, -1, -.3, T + 2, T + 2, 0)
        for _ in range(5200): s.rock(r.choice(ms), (r.uniform(-.1, T + .1), r.uniform(-.1, T + .1), r.uniform(0, .05)), r.uniform(.022, .062), 1, r.uniform(.8, 1.3), r.uniform(.8, 1.2), r.uniform(.6, .9), r.uniform(0, 6), r.uniform(0, 6))
    return _ground('gravel', 239, 4., f)

def maud():
    """Maud Petrie on the hotel roof, in the good coat, notebook open, not looking at it."""
    s = Sheet('maud', 640, 241, 96); coat = s.mat((.40, .245, .105), .9, tex=5, bump=.35); coat2 = s.mat((.30, .18, .075), .9, tex=5, bump=.35); scarf = s.mat((.045, .21, .23), .92, tex=6, bump=.5); skin = s.mat((.52, .30, .21), .6); hair = s.mat((.46, .45, .44), .7, tex=6, bump=.7); boot = s.mat((.045, .03, .025), .5); skirt = s.mat((.085, .085, .13), .9, tex=6, bump=.5); paper = s.mat((.72, .66, .52), .8); cover = s.mat((.22, .035, .03), .6); hat = s.mat((.12, .045, .055), .9, tex=6, bump=.6); btn = s.mat(BRASS, .35, .8)
    for q in (-.085, .10): s.tube(boot, (q, .04, 0), (q, .36, .0), .052, .062, 14); s.ball(boot, q + .045, .045, .05, .06, 1, 1.55, .72, 1.)
    s.lathe(skirt, .01, .30, -.01, [(.0, 0), (.205, .0), (.19, .10), (.17, .22), (0, .22)], 28)
    # the coat: skirts blown a little to the lee side, belt, shoulders, collar up
    s.lathe(coat, 0, .42, 0, [(0, 0), (.232, .0), (.236, .02), (.215, .16), (.178, .36), (.158, .47), (.168, .56), (.188, .68), (.182, .76), (.13, .825), (.07, .86), (0, .87)], 36)
    s.poly(coat2, [(-.21, .43), (-.33, .395), (-.30, .54), (-.17, .80)], -.03, .05, .01); s.poly(coat2, [(.02, .43), (.05, .43), (.035, .90), (.02, .90)], .175, .04, .008); s.poly(coat2, [(.0, 1.18), (.10, 1.24), (.07, 1.08), (.02, .98)], .11, .05, .008); s.poly(coat2, [(.0, 1.18), (-.09, 1.24), (-.06, 1.08), (-.005, .98)], .11, .05, .008)
    s.lathe(coat2, 0, .875, 0, [(.164, 0), (.172, .01), (.172, .05), (.164, .06)], 30); [s.ball(btn, .058, .60 + k * .13, .19 - .012 * k, .013, 1) for k in range(5)]; s.bev(btn, -.02, .885, .165, .035, .925, .185, .005)
    s.bev(coat2, .09, .66, .13, .19, .68, .20, .006); s.bev(coat2, -.19, .66, .13, -.09, .68, .20, .006)
    for sd, el, ha in ((1, (.25, .98, .06), (.115, 1.01, .24)), (-1, (-.265, .96, .05), (-.10, .97, .25))):
        s.tube(coat, (sd * .155, 1.19, 0), el, .070, .062, 16); s.ball(coat, sd * .155, 1.19, 0, .076, 2); s.ball(coat, *el, .063, 2); s.tube(coat, el, ha, .062, .050, 16); s.ball(skin, ha[0] - sd * .03, ha[1] + .012, ha[2] + .03, .036, 1, 1.2, .8, 1)
    # notebook, open, and a pencil that has stopped
    s.rbox(cover, (.0, 1.035, .30), (.27, .012, .19), 0, .55, .004); s.rbox(paper, (-.066, 1.048, .298), (.122, .012, .176), 0, .55, .004); s.rbox(paper, (.066, 1.048, .298), (.122, .012, .176), 0, .55, .004); s.tube(btn, (.11, 1.05, .30), (.155, 1.135, .27), .007, .005, 8)
    # scarf with one end away on the wind
    s.lathe(scarf, 0, 1.235, .0, [(.09, 0), (.112, .02), (.115, .055), (.095, .085), (.07, .09)], 24); s.pipe(scarf, [(-.07, 1.27, .06), (-.17, 1.285, .05), (-.27, 1.255, .03), (-.38, 1.29, .0), (-.47, 1.265, -.02)], .026, 10); s.poly(scarf, [(-.10, 1.235), (-.28, 1.215), (-.47, 1.225), (-.50, 1.31), (-.30, 1.305), (-.12, 1.31)], .02, .016, .004)
    # her head is up
    s.tube(skin, (0, 1.27, 0), (.008, 1.36, .015), .045, .043, 14); s.ball(skin, .012, 1.43, .02, .078, 3, .92, 1.12, .98); s.ball(skin, .034, 1.436, .096, .014, 1, 1, 1.1, 1.3); s.ball(skin, .02, 1.385, .06, .034, 1, 1, .7, 1)
    s.ball(hair, -.002, 1.455, -.012, .088, 3, .98, 1.05, 1.); s.ball(hair, -.075, 1.41, -.03, .042, 2); [s.pipe(hair, [(-.05 + q, 1.50 - q, .04), (-.12 + q, 1.49 - q * .6, .03), (-.17, 1.465 - q * .5, .01)], .006, 5) for q in (0, .012, .024)]
    s.lathe(hat, .0, 1.485, -.004, [(.093, 0), (.098, .015), (.096, .035), (.085, .07), (.055, .10), (0, .112)], 26); s.ball(hat, .0, 1.61, -.004, .026, 2)
    for q in (-.018, .062): s.ball(s.black, q, 1.446, .088, .0085, 1); s.ring(btn, q, 1.446, .094, .021, .0028, n=16, seg=5)
    s.opts.update(stroke=.42, ragged=.3, col=1.15); return s
