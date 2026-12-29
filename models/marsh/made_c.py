"""The marsh: buildings on legs, the bridge, the church, and the things left standing in the water."""
from made import *
from parts import _vn, _unit3
from made_b import Hull, clinker, oar
WHITE = v(.60, .57, .50)
def f3(P, s, o=3): return nfbm(P[..., 0] * s, P[..., 1] * s, P[..., 2] * s, o)

@card(12)
def boathouse(k):
    """Boathouse on legs, turned so the big door looks at us: a boat in the dark, a lamp, a shingle roof that has sagged and lost a patch."""
    k.view(31, 7); L, W, y0, ye, yr = 4.3, 2.15, 1.05, 3.35, 5.35; gab = lambda s: ye + (yr - ye) * (1 - abs(s - W) / W) - .02
    # legs in three rows, braces, a floor
    for i in range(6):
        for z in (-W + .1, 0, W - .05):
            x = -L + .1 + i * (2 * L - .2) / 5; pile(k, x, z, y0 + .02, k.rr(.115, .15), dx=k.rr(-.10, .10), dz=k.rr(-.05, .05), kelp=12 if z > 0 or i == 0 else 3, band=k.r() < .2)
        if i < 5 and i != 2: e = x + (2 * L - .2) / 5; k.shade(DARK, .3); k.tide = .5; B(k, WOOD, (x, .15 if i % 2 else .85, W + .06), (e, .85 if i % 2 else .15, W + .06), Y, .055, .024, .06); k.tide = -99.
    for z in (-W, 0, W): k.shade(DARK, .25); B(k, WOOD, (-L - .25, y0 - .08, z), (L + .15, y0 - .08, z), Y, .10, .06, .06)
    for q in range(9): k.shade(DARK, .25); x = -L + q * 2 * L / 8; B(k, WOOD, (x, y0 - .02, -W - .1), (x, y0 - .02, W + .12), Y, .05, .05, .02)
    # long wall: standing boards, a lit window, a shuttered one
    c = v(.165, .125, .098); P = cladding(k, (-L, W), (L, W), y0, ye + .10, [(1.55, 2.45, y0 + .82, y0 + 1.72), (5.65, 6.45, y0 + .85, y0 + 1.70)], c=c, vary=.5, gone=.015); window(k, P, 2.0, y0 + .86, .84, .82, True, WHITE, (3, 2), o=.05, broken=.0); window(k, P, 6.05, y0 + .90, .74, .76, True, WHITE, (2, 2), o=.05)
    for s0 in (5.45, 6.66): k.shade(v(.13, .26, .25), .2); [B(k, PAINT, P(s0 + .11 * q - .11, y0 + .80, .06 + .01 * q), P(s0 + .11 * q - .11, y0 + 1.76, .06 + .01 * q), X, .053, .015, .01) for q in range(3)]
    k.shade(c, .3); B(k, WOOD, P(-.05, ye - .02, .06), P(2 * L + .05, ye - .05, .06), Y, .07, .035, .04)
    # gable end (left, towards us): double doorway open on the dark
    end = lambda s, y, o=0.: (-L - o, y, -W + s); G = cladding(k, (-L, -W), (-L, W), y0, gab, [(.62, 3.55, y0 - .3, y0 + 2.02)], c=c.mul(1.12), vary=.5, gone=.015); G = end
    k.c = v(.020, .017, .016); k.bx(PLAIN, -L + .5, y0, -W + .1, L - .1, ye, W - .1); k.shade(DARK, .1)
    for a in (.55, 3.62): k.shade(GREY, .15); B(k, WOOD, G(a, y0 - .1, .05), G(a, y0 + 2.12, .05), Z, .085, .05, .02)
    k.shade(GREY, .15); B(k, WOOD, G(.35, y0 + 2.10, .06), G(3.82, y0 + 2.06, .06), Y, .10, .055, .03)
    k.c = v(1, .60, .24); k.lattice(GLOW, [[(-L + .45, y0 + .1, -W + .7), (-L + .45, y0 + .1, W - .8)], [(-L + .45, y0 + 1.95, -W + .7), (-L + .45, y0 + 1.95, W - .8)]], tone=np.array([[.05, .10], [.03, .04]]))
    for q in range(5): k.shade(v(.10, .08, .065), .3); z = -W + .75 + .62 * q; B(k, WOOD, (-L + .42, y0, z), (-L + .42, y0 + 2, z), Z, .05, .03, .02)
    for q in range(3): k.shade(ROPE, .3); a = np.linspace(0, math.tau * 3, 60); rope(k, np.stack([np.full(60, -L + .36), y0 + 1.35 - .24 * np.cos(a) - .02 * a / 6, -W + 1.05 + .62 * q + .13 * np.sin(a)], 1), .016)
    # the doors, swung out, each with its own droop
    for hz, sg, sw in ((.52, -1, 1.12), (3.65, 1, .92)):
        base = np.array(G(hz, 0, .09)); d = np.array((-math.sin(sw), 0, sg * math.cos(sw)))
        for q in range(9): k.shade(v(.125, .27, .26), .28); s = .08 + .158 * q; b = base + d * s; dr = -.012 * q; B(k, PAINT, tuple(b + (0, y0 - .02 + dr + k.rr(-.03, .03), 0)), tuple(b + (0, y0 + 2.0 + dr, 0)), tuple(d), .075, .019, .012)
        for y in (.35, 1.65): k.shade(v(.11, .22, .21), .1); a, b = base + d * .02, base + d * 1.40; n = np.cross(d, (0, 1, 0)); [B(k, PAINT, tuple(a + (0, y0 + y, 0) + n * o), tuple(b + (0, y0 + y - .015, 0) + n * o), Y, .06, .014, .01) for o in (.03, -.03)]
        k.shade(v(.11, .22, .21), .1); B(k, PAINT, tuple(base + d * .05 + (0, y0 + .4, 0)), tuple(base + d * 1.35 + (0, y0 + 1.6, 0)), Y, .055, .036, .01)
    # slip and rails from the door into the water, a dinghy on it
    k.tide = .35
    for z in (-.85, .0, .85): k.shade(DARK, .2); B(k, WOOD, (-L, y0 - .02, z), (-L - 3.3, -.60, z), Y, .07, .055, .03)
    for q in range(17):
        if q == 6: continue
        k.shade(GREY, .4); u = q / 16; B(k, WOOD, (-L - .1 - 3.1 * u, y0 + .03 - 1.58 * u, -1.05 + k.rr(-.1, .1)), (-L - .1 - 3.1 * u, y0 + .03 - 1.58 * u + k.rr(-.02, .02), 1.05 + k.rr(-.1, .1)), X, .075, .022, .02)
    k.tide = -99.
    k.x = Pose(o=(-L - .75, y0 - .12, -.05)).rotated_about(V(0, 1, 0), PI).rotated_about(V(0, 0, 1), -.40); h = Hull(3.0, .58, .44, .0); clinker(k, h, 6, v(.62, .57, .45), v(.40, .30, .18), v(.42, .11, .07), None, tide=-9.); thw = [k.shade(v(.42, .32, .20), .2) or B(k, WOOD, tuple(h.s(u, .78, 1)), tuple(h.s(u, .78, -1)), X, .10, .016, .01) for u in (.12, .42, .7)]; k.home()
    # the roof: both slopes, the near one missing a patch down to the laths
    ov, oe = .32, .40; s = (yr - ye) / W; A = lambda x, z: (x, yr + .06 - abs(z) * s, z); col = v(.255, .215, .175)
    shakes(k, A(-L - ov, W + oe), A(L + ov, W + oe), A(L + ov, 0), A(-L - ov, 0), 19, .185, col, .012, .24, .17, holes=((.70, .55, .060, .13),)); shakes(k, A(L + ov, -W - oe), A(-L - ov, -W - oe), A(-L - ov, 0), A(L + ov, 0), 12, .30, col, .01, .24, .17)
    for q in range(11): x = -L - ov + .1 + q * (2 * L + 2 * ov - .2) / 10; k.shade(DARK, .2); sg_ = .17 * math.sin((x + L + ov) / (2 * L + 2 * ov) * PI) * .4 + .17; a, b = A(x, W + oe + .02), A(x, W - .4); B(k, WOOD, (a[0], a[1] - sg_, a[2]), (b[0], b[1] - sg_ - .04, b[2]), X, .04, .05, .01) if q not in (0,) else None
    for sg in (1, -1): k.shade(v(.42, .38, .31), .15); a, b = A(-L - ov - .02, sg * (W + oe + .06)), A(-L - ov - .02, 0); B(k, WOOD, (a[0], a[1] - .05, a[2]), (b[0], b[1] - .03, b[2]), Y, .10, .024, .04)
    k.shade(v(.42, .38, .31), .1); B(k, WOOD, (-L - ov - .04, yr + .34, 0), (-L - ov - .04, yr - .62, 0), Z, .035, .03, .01)
    for a, b in ((-L - ov, -1.4), (-1.5, 1.6), (1.5, L + ov)): m = lambda x: yr + .10 - .17 * math.sin((x + L + ov) / (2 * L + 2 * ov) * PI); k.shade(DARK.mul(1.3), .2); B(k, WOOD, (a, m(a), .05), (b, m(b), .05), (0, .5, 1), .11, .022, .05); B(k, WOOD, (a, m(a), -.05), (b, m(b), -.05), (0, -.5, 1), .11, .022, .05)
    for q in range(420): c_ = q // 12; u, w = c01(_vn(c_ * 7.3, 1., 2.) * .5 + .5 + k.rr(-.035, .035)), c01((_vn(c_ * 3.7, 5., 2.) * .5 + .5) ** 1.5 * .85 + k.rr(-.03, .03)); x = -L - ov + u * (2 * L + 2 * ov); z = (W + oe) * (1 - w); k.shade(v(.150, .165, .070), .45); y = A(x, z)[1] - .17 * math.sin(u * PI) * (.35 + .65 * w); r = k.rr(.018, .058); k.lump(PLAIN, V(x, y + .046, z), r * 1.25, .016 + r * .22, r, .7) if ((u - .70) / .08) ** 2 + ((w - .55) / .17) ** 2 > 1 else None
    # stove pipe with a hat, a bent weathervane heron
    x, z = 2.3, .75; y = A(x, z)[1]; k.shade(RUST.mul(1.1), .2); k.tb(METAL, V(x, y - .2, z), V(x + .05, y + 1.05, z), .105, .10); k.turn(METAL, [pf(.10, 0), pf(.12, .01), pf(.12, .05), pf(.10, .06)], x + .02, y + .45, z, 20); k.turn(METAL, [pf(0, .17), pf(.19, .02), pf(.18, .0), pf(0, .10)], x + .05, y + 1.17, z, 20); [k.ln(METAL, V(x + .05 + .09 * math.cos(q * 2.1), y + 1.03, z + .09 * math.sin(q * 2.1)), V(x + .05 + .12 * math.cos(q * 2.1), y + 1.2, z + .12 * math.sin(q * 2.1)), .008) for q in range(3)]; R(k, (x, y + .8, z), (x - 1.5, A(x, .1)[1] - .02, .1), .02, .006)
    # what hangs on the long wall: net, oars, floats, a crab pot, a coil, the lamp by the door
    net(k, lambda u, w: P(2.95 + 1.75 * u + .08 * w, y0 + 1.98 - .13 * math.sin(u * PI * 3) * .5 - (1.55 - .35 * math.sin(u * 5 + 1)) * w, .07 + .05 * math.sin(u * 11) * w), 24, 21, .0058, v(.14, .24, .21)); R(k, P(2.85, y0 + 1.98, .08), P(4.8, y0 + 1.96, .08), .08, .012)
    for q in range(8): c2 = v(.66, .24, .07) if q % 3 == 0 else v(.62, .54, .36); k.shade(c2, .15); s0 = 3.0 + .23 * q; k.el(PLAIN, *P(s0, y0 + 1.93 - .10 * math.sin((s0 - 2.95) / 1.8 * PI), .13), .075, .085, .07)
    for q in range(2): a, b = P(7.35 + .24 * q, y0 - .02, .22), P(7.55 + .22 * q, y0 + 2.12, .07); oar(k, a, b)
    k.shade(ROPE, .1); a = np.linspace(0, math.tau * 4, 90); c0 = np.array(P(5.05, y0 + 1.30, .10)); rope(k, c0 + np.stack([.17 * np.sin(a) + .01 * np.sin(a * .3), -.24 * np.cos(a), .012 * a / 3], 1), .017); k.c = v(.2, .15, .12); k.ln(METAL, T(P(5.05, y0 + 1.55, 0)), T(P(5.05, y0 + 1.57, .16)), .012)
    # a walkway along the front with its gear
    for q in range(2): k.shade(DARK, .2); B(k, WOOD, (-L + .2, y0 - .20, W + .35 + .75 * q), (L + .5, y0 - .22, W + .35 + .75 * q), Y, .07, .045, .05)
    hh = lambda x: y0 - .10 + .02 * math.sin(x * 2); decking(k, -L + .15, L + .6, W + .12, W + 1.15, hh, .085, .04)
    for i in range(5): x = -L + .5 + i * 2.05; pile(k, x, W + 1.12, hh(x) + (.95 if i in (0, 4) else k.rr(.0, .2)), .10, dx=k.rr(-.08, .08), kelp=14)
    R(k, (-L + .5, hh(0) + .8, W + 1.12), (-L + 2.5, hh(0) + .05, W + 1.12), .1, .016)
    creel(k, .55, hh(0) + .03, W + .62, yaw=.4); creel(k, 1.35, hh(0) + .03, W + .55, yaw=-.2); creel(k, .95, hh(0) + .42, W + .56, .33, .36, .1); drum(k, 3.35, hh(0) + .03, W + .55, .26, .70, v(.24, .16, .10)); coil(k, -.75, hh(0) + .03, W + .75, .22, 5)
    k.shade(v(.34, .37, .38), .1); k.turn(METAL, [pf(0, 0), pf(.115, 0), pf(.155, .27), pf(.145, .28), pf(.11, .02), pf(0, .02)], 4.1, hh(0) + .03, W + .7, 22)
    b = G(3.95, y0 + 2.35, .05); k.shade(DARK, .1); B(k, WOOD, b, (b[0] - .62, b[1] + .05, b[2]), Y, .035, .03, .01); k.c = v(.12, .1, .09); k.ln(METAL, V(b[0] - .55, b[1] + .04, b[2]), V(b[0] - .55, b[1] - .06, b[2]), .009); lamp(k, b[0] - .55, b[1] - .05, b[2], 1.15)

@card(20)
def hide(k):
    """The birdwatchers' hide: thatch gone shaggy, crooked legs, a slot of lamplight with somebody in it."""
    k.view(-26, 6); L, W, y0, ye, yr = 2.05, 1.35, 3.25, 5.15, 6.55
    for x, z, dx in ((-1.75, 1.15, .24), (1.75, 1.15, -.26), (-1.75, -1.1, .20), (1.75, -1.1, -.22)): pile(k, x * 1.10, z * 1.12, y0 + .02, .15, dx=dx * .55, dz=-.08 * z, tide=.5, kelp=18)
    for a, b in (((-1.86, 2.15, 1.32), (-.95, 3.12, 1.26)), ((1.86, 2.10, 1.34), (.90, 3.12, 1.26)), ((1.95, .75, -1.2), (1.80, 3.0, 1.1)), ((1.98, .85, 1.25), (1.80, 2.9, -1.1)), ((-1.95, .8, -1.25), (1.7, 2.9, -1.2))): k.shade(DARK, .3); k.tide = .5; B(k, WOOD, a, b, Y, .065, .032, .05); k.tide = -99.
    for z in (-W + .05, W - .05): k.shade(DARK, .2); B(k, WOOD, (-L - .35, y0, z), (L + .35, y0, z), Y, .10, .06, .04)
    decking(k, -L - .30, L + .32, -W - .15, W + .20, lambda x: y0 + .12, .085, .0)
    for x in (-L, 0, L): k.shade(DARK, .2); B(k, WOOD, (x, y0 - .10, -W - .1), (x, y0 - .10, W + .12), Y, .06, .05, .02)
    c = v(.29, .235, .175); fl = y0 + .15; a0, a1 = fl + .60, fl + 1.04
    P = cladding(k, (-L, W), (L, W), fl, ye + .05, [(.42, 3.72, a0, a1)], up=False, w=.080, c=c, vary=.42, gone=.0); gab = lambda s: ye + (yr - ye) * (1 - abs(s - W) / W)
    for s in (-L, L): cladding(k, (s, W), (s, -W), fl, gab, [(.55, 2.1, a0, a1)] if s > 0 else (), up=False, w=.080, c=c, vary=.42, gone=.0)
    k.c = v(.035, .026, .020); k.bx(PLAIN, -L + .08, fl, -W + .08, L - .08, a0 - .12, W - .06); k.bx(PLAIN, -L + .08, a1 + .05, -W + .08, L - .08, ye + .1, W - .06)
    u, w = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 6)); k.c = v(1., .58, .21); k.lattice(GLOW, np.stack([-L + .1 + (2 * L - .2) * u, a0 - .2 + (a1 - a0 + .4) * w, np.full_like(u, -W + .3)], -1), tone=.30 + .75 * np.exp(-((u - .66) / .20) ** 2)); k.lattice(GLOW, np.stack([np.full_like(u, L - .5), a0 - .2 + (a1 - a0 + .4) * w, -W + .2 + (2 * W - .5) * u], -1), tone=.45)
    k.c = v(.030, .022, .018); carve(k, PLAIN, lambda q: melt(egg(q, (-.55, a0 + .30, .55), (.105, .135, .11)), egg(q, (-.55, a0 - .02, .5), (.27, .16, .16)), egg(q, (-.55, a0 + .385, .55), (.15, .035, .13)), seg(q, (-.36, a0 + .02, .7), (-.42, a0 + .27, .72), .05), s=.04), (-.95, a0 - .25, .2), (-.1, a0 + .55, .9), .02); k.tb(METAL, V(-.46, a0 + .28, .74), V(-.20, a0 + .27, W + .12), .034, .042)
    for x in (-.4, 1.15): k.shade(DARK, .2); B(k, WOOD, (x + .1, a0 - .02, W + .02), (x + .1, a1 + .02, W + .02), X, .035, .03, .0)
    k.shade(GREY, .1); B(k, WOOD, P(.30, a0 - .03, .12), P(3.82, a0 - .05, .12), Z, .13, .016, .02); k.shade(c.mul(.9), .2); B(k, WOOD, P(.35, a1 + .03, .06), P(3.8, a1 + .03, .06), Y, .05, .03, .02); f0, f1 = P(.42, a1 + .02, .06), P(3.72, a1 + .02, .06); k.shade(c, .3)
    for q in range(1): k.shade(c.mul(.95), .3); z = .10 + .17 * q; B(k, WOOD, (f0[0] + 2.35, f0[1] + .05 + .13 * q, f0[2] + z), (f1[0], f1[1] + .05 + .12 * q, f1[2] + z), (0, .6, 1), .092, .014, .01)
    for x, z in ((-L, W), (L, W), (L, -W), (-L, -W)): k.shade(DARK, .15); B(k, WOOD, (x * 1.012, fl - .05, z * 1.018), (x * 1.012, ye + .05, z * 1.018), X, .06, .055, .02)
    # thatch: a thick coat with combed straw standing off it
    ov, oe = .42, .46; s = (yr - ye) / W
    for sg in (1, -1):
        n = _unit3(np.array((0, W, sg * (yr - ye)))) ; u, w = np.meshgrid(np.linspace(0, 1, 80), np.linspace(0, 1, 34)); x = (-L - ov) + (2 * L + 2 * ov) * u; z = sg * (W + oe) * (1 - w); y = yr + .02 - (W + oe) * (1 - w) * s; th = .27 + .06 * nfbm(x * 1.3, w * 3, sg * 4., 3) + .03 * nfbm(x * 7, w * 3, 2, 2) - .14 * np.exp(-((x - .9) ** 2 / .12 + (w - .45) ** 2 / .02)); y = y - .10 * np.sin(u * PI) * w; Q = np.stack([x, y, z], -1) + n * th[..., None]; e = np.minimum(np.minimum(u, 1 - u) * 14, 1) ** .5; Q -= n * ((1 - e) * .16)[..., None]; k.c = v(.40, .295, .155)
        t = (1 + .55 * nfbm(x * 2, w * 4, 3, 3)) * (1 - .25 * nst(.25, 0, w)); g = nst(.05, .5, nfbm(x * .9, w * 2.2, 8, 3))[..., None]; C = t[..., None] * (1 - .55 * g) + np.array((.35, .75, .35)) * .55 * g; Q2 = Q if sg > 0 else Q[:, ::-1]; k.lattice(THATCH, Q2, np.stack([x / 1.6, w * 2.0 / 1.6], -1) if sg > 0 else np.stack([x / 1.6, w * 2.0 / 1.6], -1)[:, ::-1], tone=(C if sg > 0 else C[:, ::-1]).reshape(-1, 3)); k.c = v(.13, .092, .050); k.lattice(THATCH, np.stack([np.stack([x[0], y[0] - .02, z[0] - sg * .1], -1), Q[0]]))
        for q in range(1500 if sg > 0 else 500): i, j = k.r(), k.r() ** 1.5 * .97; a = Q[int(j * 33), int(i * 79)]; k.shade(v(.46, .34, .18), .5); d = np.array((k.rr(-.25, .25), -s, sg)) + n * k.rr(.02, .22); k.blade(REED, V(*(a + n * .005)), V(*d), k.rr(.14, .34), .0085, .15, k.rr(-.5, .5))
        for q in range(620 if sg > 0 else 200): i = k.r(); a = Q[0, int(i * 79)] - n * k.rr(0, .28); k.shade(v(.44, .32, .165), .5); k.blade(REED, V(*a), V(k.rr(-.22, .22), -1.1, sg * .55), k.rr(.08, .22 if sg > 0 else .42), .009, .15, k.rr(-.5, .5))
    for ex in (-1, 1):
        for q in range(420): w = k.r(); z = k.rr(-1, 1) * (W + oe); y = yr - abs(z) * s + k.rr(-.02, .30); k.shade(v(.42, .31, .16), .5); k.blade(REED, V(ex * (L + ov - .06), y, z), V(ex * k.rr(.3, 1.), -.9, k.rr(-.2, .2)), k.rr(.10, .26), .009, .3, k.rr(.4, 1.1))
    # ridge roll, pegged, with a straw bird on it
    r = np.linspace(-L - ov, L + ov, 40); yy = yr + .26 - .10 * np.sin((r + L + ov) / (2 * L + 2 * ov) * PI); k.shade(v(.44, .32, .17), .1); k._sweep(THATCH, np.stack([r, yy, np.zeros(40)], 1), .135 + .015 * np.sin(r * 9), 14); 
    for q in range(12): i = 2 + q * 3; wrap(k, 0, 0, 0, .001, 1, .001) if False else None; a = np.linspace(0, math.tau, 16); k.shade(DARK, .2); k._sweep(REED, np.stack([np.full(16, r[i]) + .05 * np.sin(a), yy[i] + .150 * np.cos(a), .150 * np.sin(a)], 1), .012, 5, False)
    for q in range(420): x = k.rr(-L - ov, L + ov); k.shade(v(.46, .34, .18), .4); k.blade(REED, V(x, yr + .32 - .1 * math.sin((x + L + ov) / (2 * L + 2 * ov) * PI), k.rr(-.08, .08)), V(k.rr(-.7, .7), k.rr(.0, .8), k.rr(-.8, .8)), k.rr(.07, .22), .008, .8, k.rr(-.5, .5))
    bx, by = -1.65, yr + .36; k.shade(v(.42, .31, .17), .1); carve(k, THATCH, lambda q: melt(egg(q, (bx, by + .20, 0), (.26, .13, .12), .25), seg(q, (bx + .18, by + .24, 0), (bx + .30, by + .46, 0), .055, .040), egg(q, (bx + .33, by + .48, 0), (.075, .055, .05)), seg(q, (bx - .2, by + .17, 0), (bx - .42, by + .10, 0), .06, .02), s=.05) + .015 * f3(q, 14), (bx - .55, by, -.2), (bx + .5, by + .62, .2), .02); k.ln(REED, V(bx + .38, by + .48, 0), V(bx + .56, by + .44, 0), .012); [k.ln(REED, V(bx + e, by + .1, 0), V(bx + e * .8, by - .15, 0), .012) for e in (-.05, .07)]
    # stair on the right, handrail, a lantern at the top, a pennant to read the wind
    k.tide = .5
    A, C = np.array((4.35, -.75, .55)), np.array((2.30, y0 + .12, .45))
    for z in (-.36, .36): k.shade(DARK, .2); B(k, WOOD, tuple(A + (0, 0, z)), tuple(C + (0, 0, z)), Y, .085, .030, .05)
    for q in range(14):
        if q == 4: continue
        p = A + (C - A) * (q + .6) / 14.2; k.shade(GREY, .35); B(k, WOOD, tuple(p + (0, k.rr(-.015, .015), -.42)), tuple(p + (0, k.rr(-.015, .015), .44)), X, .10, .020, .02)
    k.tide = -99.
    for t in (.36, .68, .99): p = A + (C - A) * t; k.shade(GREY, .2); B(k, WOOD, tuple(p + (0, -.1, .42)), tuple(p + (.02, .95, .44)), X, .032, .032, .02)
    p, q = A + (C - A) * .30 + (0, .93, .45), A + (C - A) * 1.03 + (0, .92, .45); k.shade(GREY, .2); k.pole(WOOD, V(*p), V(*q), .033, .030, .05)
    k.shade(DARK, .1); B(k, WOOD, (L + .02, ye - .28, W * .3), (L + .52, ye - .22, W * .3), Y, .03, .03, .01); lamp(k, L + .47, ye - .28, W * .3, 1.0)
    k.shade(GREY, .1); k.pole(WOOD, V(-L - .25, y0 + .1, W + .1), V(-L - .38, yr + 1.55, W + .12), .034, .018, .05); u, w = np.meshgrid(np.linspace(0, 1, 20), np.linspace(-1, 1, 5)); k.c = v(.66, .19, .09); k.lattice(CLOTH, np.stack([-L - .38 - .78 * u, yr + 1.44 + .10 * w * (1 - .75 * u) + .06 * np.sin(u * 8) - .10 * u, W + .12 + .06 * np.sin(u * 10)], -1))
    k.shade(ROPE, .1); R(k, (-L - .30, y0 + 1.6, W + .12), (-L - .1, y0 + .3, W + .25), -.1, .010)
    for q in range(3): k.shade(v(.50, .40, .26), .2); k.el(PLAIN, -1.1 + .5 * q, fl + .10, W + .22, .02, .02, .02)

@card(19)
def footbridge(k):
    """A crooked plank bridge high enough to fly under. Lamp in the middle, one rail mended with rope."""
    k.view(7, 8); dk = lambda x: 1.75 + 1.45 * math.cos(x / 7. * PI / 2) + .05 * math.sin(x * 1.3); W = .92
    for x, dx in ((-6.35, .02), (-4.45, .14), (-2.75, .24), (2.70, -.22), (4.55, -.12), (6.4, -.02)):
        for z in (-.80, .84): pile(k, x + k.rr(-.05, .05), z * 1.18, dk(x) - (.06 if z < 0 or k.r() < .6 else -.25), .135 if abs(x) < 5 else .115, dx=dx, dz=-.10 * z, kelp=18 if z > 0 else 5, lash=dk(x) - .42 if z > 0 and k.r() < .6 else 0, band=k.r() < .3)
        k.shade(DARK, .25); B(k, WOOD, (x + dx, dk(x) - .22, -1.22), (x + dx, dk(x) - .22, 1.26), X, .065, .10, .02); k.shade(DARK, .3); k.tide = .5; B(k, WOOD, (x - dx * .3, .55, -1.02), (x + dx, dk(x) - .4, .98), Y, .05, .03, .03); k.tide = -99.
    for s in (-1, 1): k.shade(DARK, .2); B(k, WOOD, (s * 2.62, 1.35, .98), (s * 1.12, dk(1.1) - .15, .92), Y, .070, .050, .06); k.shade(DARK, .2); B(k, WOOD, (s * 2.62, 1.40, -.9), (s * 1.2, dk(1.1) - .15, -.86), Y, .06, .04, .06); k.shade(DARK, .3); B(k, WOOD, (s * 4.5, .35, 1.0), (s * 2.6, 1.55 if s > 0 else 1.1, .98), Y, .05, .024, .06)
    for z in (-.70, .74):
        xs = np.linspace(-7.1, 7.1, 15)
        for a, b in zip(xs, xs[1:]): k.shade(DARK, .22); B(k, WOOD, (a - .04, dk(a) - .10, z), (b + .04, dk(b) - .10, z), Y, .10, .045, .02)
    x = -7.05
    while x < 7.1:
        q = .078 * k.rr(.82, 1.12); sl = (dk(x + .05) - dk(x - .05)) / .1
        if k.r() > .035 and not 3.55 < x < 3.80: k.shade(GREY.mul(k.rr(.75, 1.2)), .3); b = k.rr(-.04, .10); B(k, WOOD, (x, dk(x) + .03 + k.rr(-.006, .010), -W - k.rr(-.02, .10)), (x + k.rr(-.02, .02), dk(x) + .03, W + b), (1, sl, 0), q, .022, .008)
        x += q * 2 + .014
    k.shade(v(.50, .375, .225), .1); B(k, WOOD, (3.3, dk(3.3) + .075, .35), (4.15, dk(4.15) + .07, .30), Z, .14, .017, .02)
    # rails on both sides; posts lean, one bay is rope
    n = 9; px_ = [-6.7 + 1.675 * q + k.rr(-.08, .08) for q in range(n)]
    for z, near in ((-W + .02, 0), (W - .02, 1)):
        top = []
        for q, x in enumerate(px_): l = k.rr(-.07, .07); h = 1.0 + k.rr(-.05, .06); k.shade(GREY if near else GREY.mul(.8), .25); B(k, WOOD, (x, dk(x) - .22, z), (x + l, dk(x) + h, z + k.rr(-.03, .03)), X, .042, .040, .03); top.append((x + l, dk(x) + h - .04, z + .05 * (1 if near else -1)))
        for q in range(n - 1):
            a, b = top[q], top[q + 1]
            if near and q == 5: R(k, a, b, .20, .019); wrap(k, a[0], a[1] - .06, z, .052, 4, .018); wrap(k, b[0], b[1] - .06, z, .052, 4, .018); k.shade(GREY, .2); B(k, WOOD, (a[0], a[1] - .50, a[2]), (b[0] - .25, dk(b[0]) + .02, b[2]), Y, .036, .018, .05); continue
            k.shade(GREY if near else GREY.mul(.8), .28); B(k, WOOD, (a[0] - .06, a[1], a[2]), (b[0] + .06, b[1], b[2]), Y, .048, .024, .04)
            if not (near and q == 2): k.shade(GREY if near else GREY.mul(.8), .28); B(k, WOOD, (a[0], a[1] - .48, a[2]), (b[0], b[1] - .48, b[2]), Y, .036, .016, .04)
    x = -.05; k.shade(DARK, .1); k.pole(WOOD, V(x, dk(0) - .2, -W - .04), V(x + .14, dk(0) + 2.45, -W - .02), .070, .046, .08); k.shade(DARK, .1); B(k, WOOD, (x - .06, dk(0) + 2.32, -W), (x + .74, dk(0) + 2.40, -W), Y, .034, .026, .02); B(k, WOOD, (x + .10, dk(0) + 1.90, -W), (x + .50, dk(0) + 2.34, -W), Y, .024, .02, .02); lamp(k, x + .64, dk(0) + 2.36, -W + .02, 1.12)
    # ivy and old weed trailing from the left span, a net of bindweed on a post
    for q in range(46):
        x = k.rr(-6.4, -3.0); L = k.rr(.35, 1.15) * (1.2 - abs(x + 4.6) / 2.6); p = np.array((x, dk(x) - .02, W + .06)); P = [p + (.05 * math.sin(t * 5 + q), -L * t, .05 * math.sin(t * 4 + q * 2)) for t in np.linspace(0, 1, 7)]; k.shade(v(.10, .09, .045), .3); k._sweep(PLAIN, P, .0055, 4, False)
        for t in range(int(L * 17)): u = k.r(); a = P[min(6, int(u * 6.99))]; k.shade(v(.105, .155, .055) if k.r() < .8 else v(.30, .13, .05), .45); k.leaf(V(*a), V(k.rr(-1, 1), k.rr(-1., .3), k.rr(0, 1)), k.rr(.045, .085))
    for q in range(340): x = k.rr(-6.6, -3.2); k.shade(v(.105, .155, .055) if k.r() < .82 else v(.30, .13, .05), .45); k.leaf(V(x, dk(x) + k.rr(-.18, .10) + .5 * k.r() ** 4, W + k.rr(.02, .10)), V(k.rr(-1, 1), k.rr(-1., .6), k.rr(0, 1)), k.rr(.045, .090))
    k.shade(v(.09, .09, .085), .1); 
    grass(k, -7.6, -6.2, -.1, -.6, 1.3, 220, (.7, 1.9), w=.013); grass(k, 6.2, 7.6, -.1, -.6, 1.3, 220, (.7, 1.9), w=.013)

@card(21)
def church(k):
    """St Guthlac's in the marsh: a tower that leans a little, a long lead roof, lit windows, yews. Seen a hundred metres off."""
    k.view(20, 3); st, dr, sl = v(.44, .42, .375), v(.56, .53, .46), v(.235, .250, .280)
    def wall(x0, z0, x1, z1, y0, y1, gable=None, c=st):   # a face, from left to right as we see it
        n = 26; u, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); L = math.hypot(x1 - x0, z1 - z0); top = y1 + (gable - y1) * (1 - np.abs(u - .5) * 2) if gable else np.full_like(u, y1); y = y0 + (top - y0) * w; k.c = c; t = 1 + .5 * nfbm(u * L * .5, y * .5, x0 + z0, 3) - .30 * nst(1.2, .0, y); g = nst(.1, .6, nfbm(u * L * .35, y * .3, 9 + x0, 3) - .1 * y)[..., None] * .35; C = t[..., None] * (1 - g) + np.array((.35, .55, .28)) * g; k.lattice(STONE, np.stack([x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * u], -1), np.stack([u * L / 2.4, y / 2.4], -1), tone=C.reshape(-1, 3))
    def box(x0, x1, z0, z1, y0, y1, c=st): wall(x0, z1, x1, z1, y0, y1, c=c); wall(x0, z0, x0, z1, y0, y1, c=c); k.c = c; k.lattice(STONE, [[(x0, y1, z1), (x1, y1, z1)], [(x0, y1, z0), (x1, y1, z0)]])
    def arch(x, y, w, h, z, c, i, face=None):   # pointed opening on the front (or on the left end when face is set)
        t = np.linspace(0, 1, 9); sp = h - w * .86; R_ = [(w / 2, 0), (w / 2, sp)] + [(-w / 2 + w * math.cos(a), sp + w * math.sin(a)) for a in t[1:] * PI / 3]; pts = R_ + [(-a, b) for a, b in R_[::-1][1:]]; G = (lambda a, b, o: (x + a, y + b, z + o)) if face is None else (lambda a, b, o: (face - o, y + b, x + a)); k.c = c; P = np.array([G(0, h * .4, .0)] + [G(a, b, .0) for a, b in pts]); n = len(pts); k.add(i, P, np.tile((0, 0, 1.) if face is None else (-1., 0, 0), (n + 1, 1)), P[:, :2] * .4, [(0, q + 1, (q + 1) % n + 1) for q in range(n)]); return [G(a * 1.13, b + (.05 if b else -.05), .05) for a, b in pts]
    def lancet(x, y, w, h, z, lit, face=None):
        c = v(1., .54, .18) if lit else v(.050, .060, .080); e = arch(x, y, w, h, z + .06, c, GLOW if lit else GLASS, face); k.shade(dr, .1); k._sweep(STONE, e + [e[0]], .10, 6, False); G = (lambda a, b, o: V(x + a, y + b, z + o)) if face is None else (lambda a, b, o: V(face - o, y + b, x + a)); k.ln(STONE, G(0, 0, .10), G(0, h * .98, .10), .055); [k.ln(METAL, G(-w * .48, h * t, .09), G(w * .48, h * t, .09), .018) for t in (.2, .4, .6)]
    # tower: two stages, buttresses, string courses, broken battlements, a short lead spire
    a, b, H = -5.4, -.9, 13.4; box(a, b, -2.3, 2.3, -.3, H)
    for x in (a, b):
        for y1, w, d in ((4.6, .55, 1.05), (8.4, .45, .75), (11.4, .36, .45)): box(x - w, x + w * .5 if x == a else x + w, 2.2, 2.3 + d, -.3, y1, dr.mul(.88))
    for y1, d in ((4.6, 1.05), (8.4, .75), (11.4, .45)): box(a - d, a, 1.5, 2.3, -.3, y1, dr.mul(.88)); box(a - d, a, -2.4, -1.6, -.3, y1, dr.mul(.88))
    for y in (4.9, 8.7, H - .1): k.shade(dr, .1); k.bb(STONE, a - .16, y, -2.45, b + .16, y + .24, 2.46, .05)
    for q in range(5):
        for z, ln in ((2.40, 1), (-2.40, 0)):
            if (q, ln) == (3, 1): continue
            k.shade(st, .2); x = a - .10 + q * 1.045; k.bb(STONE, x, H + .1, z - .16, x + .62, H + .92 + k.rr(-.12, .05), z + .16, .04)
        if q in (1, 2, 3): k.shade(st, .2); z = -2.5 + q * 1.06; k.bb(STONE, a - .16, H + .1, z, a + .16, H + .9, z + .62, .04)
    for x in (a - .05, b + .05): k.shade(dr, .1); k.turn(STONE, [pf(.26, 0), pf(.24, 1.25), pf(.30, 1.32), pf(.02, 2.15)], x, H + .1, 2.36, 8)
    ap = np.array(((a + b) / 2 + .10, H + 5.4, 0)); base = [np.array(((a + b) / 2 + 1.95 * math.sin(t), H + .35, 1.95 * math.cos(t))) for t in np.linspace(0, math.tau, 9) + PI / 8]
    for p, q in zip(base, base[1:]): u, w = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, .985, 14)); Q = (p + (q - p) * u[..., None]) * (1 - w[..., None]) + ap * w[..., None]; k.shade(v(.36, .375, .385), .08); k.lattice(SLATE, Q, tone=1 + .5 * nfbm(Q[..., 0] * 2, Q[..., 1] * .9, Q[..., 2] * 2, 3) - .25 * (w * 9 % 1 < .12)); k.ln(METAL, V(*Q[0, 0]), V(*Q[-1, 0]), .045)
    k.c = v(.16, .15, .14); k.ln(METAL, V(*ap), V(ap[0] + .06, ap[1] + 1.35, 0), .045); k.shade(v(.62, .45, .14), .1); B(k, METAL, (ap[0] - .55, ap[1] + 1.05, 0), (ap[0] + .55, ap[1] + 1.10, 0), Y, .05, .02, 0); carve(k, METAL, lambda P: melt(egg(P, ap + (.05, 1.45, 0), (.34, .15, .06), .2), egg(P, ap + (-.30, 1.62, 0), (.20, .16, .05), -.6), egg(P, ap + (.34, 1.66, 0), (.11, .11, .05)), s=.08), ap + (-.7, 1.2, -.12), ap + (.6, 1.95, .12), .03)
    arch(-3.15, 9.3, 1.15, 2.7, 2.36, v(.04, .036, .036), PLAIN); [k.shade(v(.26, .23, .20), .2) or B(k, WOOD, (-3.68, 9.5 + .36 * q, 2.42), (-2.62, 9.5 + .36 * q, 2.42), (0, .8, .6), .10, .03, 0) for q in range(5)]; arch(0, 9.3, 1.15, 2.7, 0, v(.04, .036, .036), PLAIN, a - .06); [k.shade(v(.26, .23, .20), .2) or B(k, WOOD, (a - .1, 9.5 + .36 * q, -.53), (a - .1, 9.5 + .36 * q, .53), (-.6, .8, 0), .10, .03, 0) for q in range(5)]
    k.c = v(.66, .62, .5); k.turn(PLAIN, [pf(0, 0)], 0, 0, 0, 24); t = np.linspace(0, math.tau, 30); k._sweep(METAL, np.stack([-3.15 + .62 * np.cos(t), 7.4 + .62 * np.sin(t), np.full(30, 2.42)], 1), .06, 6, False); k.c = v(.10, .13, .17); k.el(PLAIN, -3.15, 7.4, 2.34, .6, .6, .05); k.c = v(.75, .60, .25); k.ln(METAL, V(-3.15, 7.4, 2.44), V(-3.05, 7.86, 2.44), .035); k.ln(METAL, V(-3.15, 7.4, 2.44), V(-3.50, 7.28, 2.44), .035); lancet(-3.15, 2.0, .7, 2.2, 2.32, False)
    # nave, aisle and chancel
    box(-.9, 10.4, -2.7, 2.7, -.3, 5.4); wall(10.4, 2.7, 10.4, -2.7, -.3, 5.4, 9.3); box(10.4, 15.0, -2.05, 2.05, -.3, 4.3); wall(15., 2.05, 15., -2.05, -.3, 4.3, 7.1)
    for q in range(4): x = .75 + 2.55 * q; lancet(x, 1.55, 1.25, 2.85, 2.70, q in (1, 2, 3)); box(x + 1.02, x + 1.52, 2.7, 3.55, -.3, 3.4, dr.mul(.88)); box(x + 1.07, x + 1.47, 2.7, 3.15, 3.4, 4.5, dr.mul(.88))
    lancet(11.9, 1.3, .85, 2.2, 2.05, True); lancet(13.6, 1.3, .85, 2.2, 2.05, False); box(14.7, 15.2, 2.05, 2.8, -.3, 3.0, dr.mul(.88))
    shakes(k, (-1.0, 5.2, 3.05), (10.55, 5.2, 3.05), (10.55, 9.35, 0), (-1.0, 9.35, 0), 17, .40, sl, .010, .25, .16, lift=.05); shakes(k, (10.3, 4.1, 2.4), (15.2, 4.1, 2.4), (15.2, 7.15, 0), (10.3, 7.15, 0), 13, .38, sl.mul(.9), .012, .35, .10, lift=.05)
    k.shade(dr, .1); B(k, STONE, (-1.0, 9.42, 0), (4.7, 9.30, 0), Z, .20, .10, .02); B(k, STONE, (4.7, 9.30, 0), (10.6, 9.42, 0), Z, .20, .10, .02); B(k, STONE, (10.3, 7.22, 0), (15.3, 7.20, 0), Z, .18, .09, .02); B(k, STONE, (10.45, 9.5, 0), (10.45, 5.1, 3.2), X, .18, .12, .01)
    for x, y in ((10.45, 9.5), (15.2, 7.2)): k.shade(dr, .1); B(k, STONE, (x, y, 0), (x, y + 1.0, 0), X, .10, .09, .01); B(k, STONE, (x - .32, y + .62, 0), (x + .32, y + .62, 0), Y, .10, .09, .01)
    # porch with a lamp left on
    box(4.55, 6.75, 2.7, 4.7, -.3, 2.1); wall(4.55, 4.7, 6.75, 4.7, -.3, 2.1, 3.7); arch(5.65, 0, 1.2, 2.35, 4.75, v(1., .52, .17).mul(.55), GLOW); shakes(k, (4.4, 1.95, 4.95), (4.4, 1.95, 2.7), (5.65, 3.85, 2.7), (5.65, 3.85, 4.95), 7, .35, sl, .0, .4, .02); shakes(k, (6.9, 1.95, 2.7), (6.9, 1.95, 4.95), (5.65, 3.85, 4.95), (5.65, 3.85, 2.7), 7, .35, sl, .0, .4, .02)
    # churchyard: wall, lychgate, leaning stones, yews and one bare elm
    for q in range(34): x = -17. + 1.12 * q; k.shade(st.mul(.85), .22); y = .85 + .18 * _vn(x * .5, 1., 2.); (k.bb(STONE, x, -.8, 6.2, x + 1.14, y, 6.7, .06), k.shade(dr.mul(.9), .2), k.bb(STONE, x, y, 6.12, x + 1.13, y + .15, 6.78, .05)) if q not in (11, 12) else None
    for x in (-4.6, -2.3): k.shade(DARK, .1); k.bb(WOOD, x - .14, -.5, 6.1, x + .14, 2.2, 6.4, .02)
    shakes(k, (-5.2, 2.0, 7.3), (-1.7, 2.0, 7.3), (-1.7, 3.4, 6.2), (-5.2, 3.4, 6.2), 6, .30, v(.30, .20, .13), .0, .5, .06)
    for q in range(26): x, z = k.rr(-13, 19), k.rr(3.8, 5.6); h = k.rr(.7, 1.45); l = k.rr(-.16, .16); k.shade(st.mul(k.rr(.7, 1.1)), .2); B(k, STONE, (x, -.2, z), (x + l * h, h, z), X, k.rr(.26, .40), .07, .0); k.el(STONE, x + l * h, h, z, .30, .20, .07) if k.r() < .6 else None
    for x, h, z in ((-10.6, 6.6, 1.), (-13.2, 4.4, 2.), (18.3, 7.4, .5), (20.8, 5.2, 1.5), (-8.2, 3.0, 3.4), (16.6, 3.2, 3.4)):
        k.shade(v(.26, .17, .11), .1); k.pole(BARK, V(x, -.5, z), V(x + .1, h * .4, z), .32, .2, .2)
        for q in range(26): t = k.r() ** .8; r = h * .30 * (1 - t) ** .7 + .25; a = k.rr(0, math.tau); k.shade(v(.085, .115, .062).mul(.7 + .7 * t), .3); k.lump(LEAF, V(x + r * .75 * math.cos(a), h * (.16 + .82 * t), z + r * .75 * math.sin(a)), r * .62, h * .13, r * .62, .85)
        for q in range(700): t = k.r() ** .8; r = h * .34 * (1 - t) ** .7 + .32; a = k.rr(-1.7, 1.7); k.shade(v(.10, .135, .070), .5); p = V(x + r * math.sin(a), h * (.14 + .88 * t), z + r * math.cos(a)); k.blade(LEAF, p, V(math.sin(a) * .8, k.rr(.1, 1.0), math.cos(a)), k.rr(.25, .55), .055, .3, k.rr(-.6, .6))
    k.shade(v(.24, .19, .15), .1); k.branch(BARK, V(-12.6, -.4, 3.5), V(.10, 1, 0), 4.6, .34, 4, .5, 1.0)
    u, w = np.meshgrid(np.linspace(-22, 25, 90), np.linspace(9., -6., 16)); k.shade(v(.165, .160, .085), .1); bk = -.30 - 2.2 * nst(10, 21, np.abs(u - 1.5)) - .9 * nst(6.5, 9., w) + .15 * nfbm(u * .5, w * .5, 0, 3); k.lattice(EARTH, np.stack([u, bk, w], -1), tone=1 + .6 * nfbm(u * .7, w * .7, 1, 3)); grass(k, -15, 18, 0, 6.8, 8.6, 1600, (.25, .75), w=.05, f=lambda x, z: -.35 - 2.2 * sst(10, 21, abs(x - 1.5)))

@card(15)
def wreck(k):
    """What is left of a trading ketch: keel, ribs like a whale's, a few strakes, a mast that forgot to fall."""
    k.view(-20, 9); k.tide = .55; h = Hull(8.4, 1.55, 1.75, .55, .70); roll = .16; c, s = math.cos(roll), math.sin(roll); M = lambda P: np.stack([np.asarray(P)[..., 0], np.asarray(P)[..., 1] * c - np.asarray(P)[..., 2] * s, np.asarray(P)[..., 1] * s + np.asarray(P)[..., 2] * c], -1); old = v(.27, .22, .175)
    for q, u in enumerate(np.linspace(.03, .90, 17)):
        for side in (1, -1):
            top = k.rr(.86, 1.22) if side < 0 else k.rr(.62, 1.10); top = .38 if (q, side) in ((5, 1), (6, 1), (11, 1)) else top; t = np.linspace(.02, top, 14); P = h.s(np.full(14, u + k.rr(-.006, .006)), np.minimum(t, 1.), side, -.05); ex = np.maximum(t - 1, 0)[:, None]; P = P + ex * h.D * np.array((0, 1.05, side * .10)); k.shade(old, .35); W = 1 + .30 * nfbm(np.arange(8)[None] * .8, t[:, None] * 6, q + side * 40., 3); k._sweep(WOOD, M(P), .072 - .026 * t / top, 8, True, wob=W)
        k.shade(old, .35); a, b = M(h.s(u, .10, 1)), M(h.s(u, .10, -1)); B(k, WOOD, tuple(a), tuple(b), X, .06, .07, .02)
    n = 10
    for side in (-1, 1):
        for j in range(n):
            u = k.rr(0, .12)
            while u < .95:
                e = min(.985, u + k.rr(.10, .34)); keep = k.r() < (.62 if side < 0 else .50) * (1.25 - j / n * .85) + (.35 if j < 2 else 0)
                if keep:
                    U = np.linspace(u, e, max(4, int((e - u) * 40))); Q = np.linspace(j / n, (j + 1) / n - .008, 3); P = h.s(U[None], Q[:, None], side, .012 + .02 * k.r()); P[..., 1] -= (.10 * k.r() if k.r() < .3 else 0) * (U - u) / (e - u); P[:, [0, -1], 0] += .05 * nfbm(Q * 30, side * 3 + j, u * 9, 2)[:, None]; k.shade(old.lerp(v(.11, .19, .21), .5) if j > 6 and k.r() < .6 else old.mul(k.rr(.7, 1.3)), .3); PP = M(P); k.lattice(WOOD, PP if side > 0 else PP[:, ::-1], np.stack(np.broadcast_arrays(Q[:, None] * 2 + j * .37, U[None] * h.L * .8), -1), tone=1 + .5 * nfbm(U[None] * 20, Q[:, None] * 8, j, 3)); k.c = k.c.mul(.5); E = np.stack([PP[0] - (0, .0, .03 * side), PP[0]]); k.lattice(WOOD, E if side > 0 else E[:, ::-1])
                u = e + (.004 if k.r() < .7 else k.rr(.05, .15))
    for q, sg in ((1., -1), (1., 1), (.62, -1)): U = np.linspace(.0, .98 if sg < 0 else .42, 30); k.shade(old.mul(1.15), .2); k._sweep(WOOD, M(h.s(U, q, sg, .05)) + np.stack([0 * U, .03 * np.sin(U * 9), 0 * U], 1), .055, 8, True)
    st = h.s(1., np.linspace(0, 1, 10)); k.shade(old, .1); k._sweep(WOOD, M(np.vstack([st, st[-1] + (.12, .50, 0)])), .105, 9); p = h.s(0., 1., 1) * (1, 1, 0); k.shade(old, .1); B(k, WOOD, tuple(M(p + (.05, .45, 0))), tuple(M((p[0] + .10, -.6, 0))), X, .12, .10, .03); B(k, WOOD, tuple(M((-4., -.52, 0))), tuple(M((3.6, -.50, 0))), Y, .13, .10, .03)
    k.tide = -99.
    a, b = M(np.array((.9, -.3, 0))), np.array((-.25, 4.85, .25)); k.shade(v(.38, .30, .21), .1); k.pole(BARK, V(*a), V(*b), .135, .085, .12); d = _unit3(b - a); y = a + d * 3.9; k.shade(v(.38, .30, .21), .1); k.pole(BARK, V(*(y + (-1.45, -.52, .1))), V(*(y + (1.05, .45, .1))), .06, .04, .08); wrap(k, y[0], y[1] - .08, y[2], .10, 4, .022)
    u, w = np.meshgrid(np.linspace(0, 1, 34), np.linspace(0, 1, 22)); A, C = y + (-1.40, -.50, .12), y + (-.05, -.02, .12); base = A + (C - A) * u[..., None]; hang_ = (1.05 + .35 * np.sin(u * 7) + .35 * nfbm(u * 5, 1, 2, 3)) * w; Q = base + np.stack([.12 * np.sin(w * 3 + u * 2) * w, -hang_, .10 * np.sin(u * 15 + w * 3) * w], -1); k.c = v(.44, .33, .21); m = nfbm(u * 5, w * 4, 3, 3) > -.30 - .25 * (1 - w); from_ = __import__('made_b')._keep(33, 21, m); k.add(CLOTH, Q.reshape(-1, 3), np.tile((0, .1, 1.), (Q.size // 3, 1)) + np.stack([np.cos(u * 15 + w * 3), 0 * u, 0 * u], -1).reshape(-1, 3) * .8, np.zeros((Q.size // 3, 2)), from_, (1 + .5 * nfbm(u * 7, w * 7, 1, 3)).ravel())
    top = a + d * 5.0
    for e, sg in ((M(h.s(.16, 1.0, -1)), .25), (M(h.s(.99, 1., 1)), .30), (M(h.s(.62, 1.0, 1)), .12)): R(k, tuple(top), tuple(e), sg, .016)
    R(k, tuple(y + (.98, .42, .1)), tuple(y + (1.12, -1.35, .15)), -.12, .014)
    # a coot's nest amidships, weed over the ribs, mud she lies in
    c0 = M(np.array((1.55, .10, .35)))
    for q in range(260): t, r = k.rr(0, math.tau), k.rr(.05, .52); k.shade(v(.30, .23, .12), .5); k.ln(REED, V(c0[0] + r * math.cos(t), c0[1] + .16 * r + k.rr(-.04, .12), c0[2] + .6 * r * math.sin(t)), V(c0[0] + r * math.cos(t + .9), c0[1] + .16 * r + k.rr(-.02, .16), c0[2] + .6 * r * math.sin(t + .9)), .008)
    for q in range(260): u = k.rr(.02, .95); sd = 1 if k.r() < .7 else -1; p = M(h.s(u, k.rr(.15, .62), sd, .05)); k.shade(WEED if k.r() < .7 else v(.10, .072, .026), .5); k.blade(LEAF, V(*p), V(k.rr(-.2, .2), -1, .15), k.rr(.15, .5), .014, .1, k.rr(-.6, .6))
    k.bed(-4.9, -3.3, -.5, .8, 1.7, 70, 1.1, 2.0, .12, v(.44, .32, .14), v(.42, .29, .19)); k.bed(3.2, 4.9, -.5, -1.4, .2, 80, 1.4, 2.5, .10, v(.44, .32, .14), v(.42, .29, .19))

@card(16)
def gate(k):
    """A field gate standing open in the flood; the hedge it belonged to is somewhere else."""
    k.view(0, 8); k.tide = .42; pile(k, -1.72, 0, 1.78, .155, dx=-.06, tide=.42, kelp=16, wander=.09); pile(k, 1.95, .02, 1.50, .135, dx=.14, tide=.42, kelp=16, lash=1.15)
    k.x = Pose(o=(-1.56, 0, .16)).rotated_about(V(0, 1, 0), -.42).rotated_about(V(0, 0, 1), -.075); k.tide = -99.; g = v(.44, .40, .33)
    for j, y in enumerate((.20, .40, .63, .90, 1.22)):
        if j == 2: k.shade(g, .25); B(k, WOOD, (0, y, 0), (1.55, y + .03, 0), Y, .044, .015, .03); k.shade(g, .25); B(k, WOOD, (1.95, y - .16, .02), (3.25, y, 0), Y, .044, .015, .03); continue
        k.shade(g, .3); B(k, WOOD, (0, y, 0), (3.3, y + k.rr(-.02, .02), 0), Y, .050 if j == 4 else .043, .020 if j == 4 else .015, .045)
    for x, h0, h1, w in ((.05, .08, 1.50, .062), (3.25, .10, 1.36, .050), (1.62, .16, 1.24, .040)): k.shade(g, .2); B(k, WOOD, (x, h0, .035), (x + .01, h1, .035), X, w, .026, .02)
    k.shade(g, .2); B(k, WOOD, (.08, .22, -.035), (1.62, 1.20, -.035), Y, .044, .015, .03); B(k, WOOD, (3.2, .24, -.035), (1.66, 1.20, -.035), Y, .040, .014, .04)
    for x, y in ((.05, .20), (.05, .40), (.05, .9), (.05, 1.22), (1.62, .9), (1.62, .4), (3.25, 1.22), (3.25, .4)): k.c = v(.13, .07, .04); k.el(METAL, x, y, .065, .014, .014, .010)
    for y in (.42, 1.18): k.shade(RUST, .1); B(k, METAL, (-.10, y, .055), (.75, y + .01, .055), Y, .022, .006, 0); k.ring(METAL, -.10, y, .05, .045, .012)
    for q in range(120): x = k.rr(.05, 3.2); y = [.20, .40, .63][int(k.r() * 2.99)]; k.shade(v(.34, .27, .14) if k.r() < .6 else WEED.mul(1.4), .5); k.blade(REED, V(x, y + .03, .03), V(k.rr(-.5, .5), -1, .2), k.rr(.08, .34), .008, .2, k.rr(-.5, .5))
    k.home(); k.c = v(.16, .10, .07); a = np.linspace(0, 1, 26)[:, None]; A, C = np.array((1.93, 1.18, .18)), np.array((2.05, .30, .22)); P = A + (C - A) * a + np.stack([.05 * np.sin(a[:, 0] * 9), 0 * a[:, 0], 0 * a[:, 0]], 1)
    for q in range(25): t = np.linspace(0, math.tau, 10); w = q % 2; k._sweep(METAL, P[q] + np.stack([.016 * np.cos(t) * (1 - w), .030 * np.sin(t), .016 * np.cos(t) * w], 1), .0055, 4, False)
    k.shade(v(.42, .40, .36), .1); k.lump(PLAIN, V(-1.79, 1.80, 0), .13, .03, .12, .4); 
    for q in range(70): t, r = k.rr(0, math.tau), k.rr(0, .16); k.shade(v(.17, .21, .06), .4); k.blade(LEAF, V(-1.79 + r * math.cos(t), 1.79, r * math.sin(t)), V(math.cos(t), .9, math.sin(t)), k.rr(.03, .08), .008, .5, 0.)
    grass(k, -2.35, -1.2, -.05, -.3, .6, 130, (.35, 1.05), w=.011); grass(k, 1.5, 2.5, -.05, -.3, .6, 110, (.35, .95), w=.011); k.bed(-2.7, -1.9, -.4, -.5, -.1, 26, 1.2, 2.1, .1, v(.44, .32, .14), v(.42, .29, .19))

@card(17)
def fence(k):
    """Ten metres of leaning stakes and rusty wire, hung with what the last flood brought."""
    k.view(0, 7); tops, xs = [], []
    for q in range(7):
        x = .55 + 1.50 * q + k.rr(-.22, .22); t = k.rr(1.0, 1.50); l = k.rr(-.22, .22); t = .55 if q == 4 else t; pile(k, x, 0, t, k.rr(.055, .085), dx=l * .6, tide=.34, kelp=7, wander=.12, c=DARK.mul(k.rr(.9, 1.3))); tops.append(t); xs.append(x + l * .6)
    k.shade(DARK.mul(1.2), .3); k.tide = .34; k.pole(BARK, V(xs[4] + .1, tops[4] - .02, .02), V(xs[4] + .85, -.1, .25), .06, .05, .05); k.tide = -99.
    for w in range(4):
        f = .90 - .22 * w; q = 0
        while q < 6:
            e = q + 1 + (q == 3); hq = lambda i: tops[i] * f if i != 4 else .5 * f
            if (w, q) in ((1, 1), (2, 5)): q = e; continue
            a, b = np.array((xs[q], hq(q), .075)), np.array((xs[e], hq(e), .075)); sg = k.rr(.03, .16); u = np.linspace(0, 1, 34)[:, None]; P = a + (b - a) * u; P[:, 1] -= sg * 4 * (u * (1 - u))[:, 0]; k.shade(v(.24, .125, .070), .2); k._sweep(METAL, P + np.stack([0 * u[:, 0], .004 * np.sin(u[:, 0] * 90), .004 * np.cos(u[:, 0] * 90)], 1), .0075, 5)
            for t in range(2, 33, 4): p = P[t]; [k.ln(METAL, V(p[0] - .026 * c, p[1] + .022, p[2]), V(p[0] + .026 * c, p[1] - .024, p[2] + .01), .0042) for c in (1, -.6)]
            for t in range(int(k.rr(6, 34) * (1.8 if w == 2 else 1))): i = int(np.clip(k.rnd.gauss(.55, .22), 0, 1) * 33); p = P[i]; k.shade(v(.46, .35, .18) if k.r() < .75 else v(.12, .10, .045), .5); k.blade(REED, V(p[0], p[1] + .01, p[2]), V(k.rr(-.9, .5), k.rr(-1, .1), k.rr(0, .3)), k.rr(.08, .34), .0062, k.rr(.2, 1.), k.rr(-.5, .5))
            q = e
    a = np.linspace(0, math.tau * 2.4, 60); k.shade(v(.24, .125, .070), .2); k._sweep(METAL, np.stack([xs[1] + .12 + a * .035 + .10 * np.sin(a), tops[1] * .66 - .02 * a - .13 * (1 - np.cos(a)), .08 + .05 * np.cos(a)], 1), .0070, 5)
    for q in range(110): i = int(k.r() * 2.99); x = xs[i] + k.rr(.3, 1.); k.shade(v(.66, .63, .55), .2); y = tops[i] * .85 - .06 + .03 * k.r(); k.blade(CLOTH, V(xs[2] + .55 + .10 * k.r(), y, .08), V(-.8 - k.r(), k.rr(-.7, .6), .1), k.rr(.05, .20), .0052, .7, k.rr(-.5, .5))
    grass(k, .2, 9.9, -.05, -.15, .45, 520, (.18, .80), w=.0105)

@card(18)
def eeltraps(k):
    """Withy eel traps drying on a rack, the light coming through them."""
    k.view(9, 8)
    for x, t in ((-2.1, 2.08), (.10, 1.96), (2.15, 2.12)): pile(k, x, .02, t, .075, dx=k.rr(-.09, .09), tide=.40, kelp=14, lash=t - .22, wander=.09)
    for x, z in ((-2.0, -1.0), (2.05, -1.0)): k.shade(DARK, .2); k.tide = .4; k.pole(BARK, V(x, -1., z), V(x + .02, 2.0, .0), .055, .045, .05); k.tide = -99.
    k.shade(GREY, .2); k.pole(BARK, V(-2.55, 1.90, .10), V(2.62, 1.99, .10), .052, .036, .06); k.shade(GREY, .2); k.pole(BARK, V(-2.40, 1.02, .10), V(2.4, 1.08, .10), .043, .036, .05)
    prof = lambda u: .19 * np.where(u < .10, 1 + .7 * (.10 - u) / .10, np.where(u < .62, .84 + .16 * np.sin((u - .10) / .52 * PI), .84 - .70 * ((u - .62) / .38) ** 1.15))
    def trap(p, L, d, seed, c=v(.46, .31, .15)):
        d = _unit3(np.array(d, float)); e = _unit3(np.cross(d, (0, 0, 1.))); g = np.cross(d, e); p = np.array(p, float); n = 24; u = np.linspace(0, 1, 22); tw = .5 * u
        for q in range(n): a = math.tau * q / n + tw; k.shade(c, .35); r = prof(u); k._sweep(REED, p + d * (u * L)[:, None] + e * (r * np.cos(a))[:, None] + g * (r * np.sin(a))[:, None], .0062, 4, False)
        for q in range(24): t = (q / 23) ** .95; r = float(prof(np.array(t))) + .005; a = np.linspace(0, math.tau, 28); k.shade(c.mul(.85 if q % 3 else 1.25), .3); k._sweep(REED, p + d * (t * L) + e * (r * np.cos(a))[:, None] + g * (r * np.sin(a) + .004 * np.sin(a * 12))[:, None], .0105 if q in (0, 5, 14, 23) else .0075, 5, False)
        for q in range(12): a = math.tau * q / 12; k.shade(c.mul(.7), .3); k._sweep(REED, np.stack([p + e * .27 * math.cos(a) + g * .27 * math.sin(a), p + d * .30 * L + e * .035 * math.cos(a) + g * .035 * math.sin(a)]), .006, 4, False)
        R(k, tuple(p + d * L), tuple(p + d * L + (.0, .0, .0) + np.array((0, .02, 0))), 0, .006)
    for q in range(6): x = -1.92 + .60 * q + k.rr(-.06, .06) + (.22 if q > 3 else 0); L = k.rr(1.18, 1.42); trap((x + k.rr(-.05, .05), 1.86 + .015 * q - L * 1.0, .24), L, (k.rr(-.10, .10), 1, k.rr(-.04, .04)), q, v(.46, .31, .15).mul(k.rr(.8, 1.2))); wrap(k, x, 1.88, .10, .048, 3, .012)
    trap((-2.75, .22, .85), 1.45, (1, .06, -.12), 9, v(.38, .27, .15)); trap((-1.1, .20, .95), 1.35, (1, -.03, .10), 10); trap((-2.05, .52, .80), 1.35, (1, .03, .04), 11, v(.50, .35, .17))
    net(k, lambda u, w: (1.42 + 1.05 * u + .05 * w, 1.93 - .06 * math.sin(u * PI) - (1.45 - .4 * math.sin(u * 4 + .6)) * w, .17 + .07 * math.sin(u * 9 + w * 2) * w), 17, 21, .0055, v(.14, .24, .21))
    for q in range(6): k.shade(v(.64, .54, .34), .2); k.el(PLAIN, 1.45 + .20 * q, 1.90 - .055 * math.sin(q / 5 * PI), .23, .045, .055, .045)
    # a staging of two planks, a basket of the catch, a lantern for later, tea can
    for q in range(3): pile(k, -2.6 + 1.7 * q, 1.12, .10, .07, tide=.3, kelp=10)
    for z in (.72, 1.0): k.shade(GREY, .3); B(k, WOOD, (-3.0, .06, z), (1.25, .07 + k.rr(-.02, .02), z), Z, .125, .022, .06)
    for q in range(26): a = math.tau * q / 26; k.shade(v(.44, .30, .15), .3); k.ln(REED, V(.62 + .19 * math.cos(a), .09, .86 + .15 * math.sin(a)), V(.62 + .27 * math.cos(a), .44, .86 + .21 * math.sin(a)), .008)
    for q in range(11): t = q / 10; a = np.linspace(0, math.tau, 30); k.shade(v(.46, .32, .16), .3); k._sweep(REED, np.stack([.62 + (.195 + .08 * t) * np.cos(a), .10 + .34 * t + .005 * np.sin(a * 13), .86 + (.155 + .06 * t) * np.sin(a)], 1), .012 + .006 * (q == 10), 5, False)
    for q in range(5): a = np.linspace(0, 1, 14); k.shade(v(.10, .115, .095), .2); k._sweep(METAL, np.stack([.44 + .36 * a, .42 + .045 * np.sin(a * 7 + q), .76 + .05 * q + .03 * np.sin(a * 9 + q)], 1), .022 * np.sin(np.clip(a, .06, .97) * PI) ** .5, 7)
    lamp(k, -.55, .60, .86, 1.0); grass(k, -3.1, 2.7, -.05, -.5, .5, 260, (.25, .85), w=.011); k.bed(2.2, 3.2, -.4, -.8, -.1, 34, 1.3, 2.3, .1, v(.44, .32, .14), v(.42, .29, .19))

@card(30)
def flags(k):
    """Two old spars lashed behind the pier end and a line of faded signal flags between them: the low sun comes through."""
    k.view(0, 7); top = {}
    for sx, h, dx in ((-1, 9.05, -.10), (1, 9.45, .16)):
        x = 3.35 * sx; k.shade(DARK, .1); k.tide = .5; k.pole(WOOD, V(x, -1.6, -1.35), V(x + dx, h, -1.35), .115, .050, .07); k.tide = -99.; weed(k, x, -1.35, .11, .05, .6, 14); top[sx] = np.array((x + dx, h - .22, -1.35))
        for y in (1.25, 3.1): wrap(k, x + dx * y / h, y, -1.35, .098, 5, .019)
        k.shade(v(.40, .31, .20), .1); k.el(WOOD, x + dx, h + .04, -1.35, .085, .075, .085); R(k, tuple(top[sx]), (x + sx * 1.25, 1.45, -1.2), .16, .012)
    a, b = top[-1], top[1]; L = lambda t: a + (b - a) * np.asarray(t, float)[..., None] + np.stack([0 * np.asarray(t, float), -.78 * 4 * np.asarray(t, float) * (1 - np.asarray(t, float)), 0 * np.asarray(t, float)], -1)
    rope(k, L(np.linspace(0, 1, 60)), .013)
    cols = [v(.66, .17, .09), v(.72, .66, .50), v(.13, .34, .36), v(.70, .44, .11), v(.72, .66, .50), v(.18, .24, .42)]; t = .045
    for q in range(14):
        w = k.rr(.044, .060); e = t + w
        if e > .97: break
        if q != 9:
            n, m = 14, 14; u, g = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); hh = k.rr(.58, .84); P = L(t + (e - t) * u); tri = q % 3 != 1; ph = k.rr(0, 6)
            mid = L(np.full_like(u, (t + e) / 2)); P = P * (1 - g[..., None] * (.92 if tri else .04)) + mid * (g[..., None] * (.92 if tri else .04)); P[..., 1] -= hh * g; P[..., 0] -= .22 * hh * g ** 1.4; P[..., 2] += (.07 * np.sin(u * 5 + g * 4 + ph)) * g; P[..., 1] += .03 * nfbm(u * 5 + q * 9, g * 5, 1, 2) * g
            c = cols[(q * 5 + q // 4) % 6]; tn = 1 + .35 * nfbm(u * 3 + q * 4, g * 3, 2, 3) - .18 * g; T3 = np.repeat(tn[..., None], 3, -1)
            if q % 3 == 1: T3 = np.where((np.abs(u - .5) < .17)[..., None], T3 * np.array((.72, .66, .50)) / np.array((c.x, c.y, c.z)) * (.95 if q % 2 else .45), T3)
            k.c = c; k.lattice(CLOTH, P, tone=T3.reshape(-1, 3))
        t = e + k.rr(.012, .022)
