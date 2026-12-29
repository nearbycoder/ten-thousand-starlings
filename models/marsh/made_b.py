"""The marsh: boats and the drainage mill."""
from made import *
from parts import _vn, _unit3

# ---------------------------------------------------------------- boats
class Hull:
    """A clinker boat, bow at +x. s(u, q, side) is a point of its skin: u stern to bow, q keel to sheer."""
    def __init__(h, L, B, D, draft=.17, fat=.66): h.L, h.B_, h.D, h.dr, h.fat = L, B, D, draft, fat
    def w(h, u): u = np.asarray(u, float); return h.B_ * np.where(u < .45, h.fat + (1 - h.fat) * np.sin(np.minimum(u, .45) / .45 * PI / 2), np.cos(np.clip((u - .45) / .55, 0, 1) ** 1.35 * PI / 2) ** .80)
    def s(h, u, q, side=1, o=0.):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float)); f = nst(.72, 1, u); a = .50 + .42 * f; r = h.D * (.10 * nst(.55, 1, u) + .05 * nst(.25, 0, u)); sh = h.D * (1 + .60 * np.abs((u - .36) / .64) ** 2.2)
        z = h.w(u) * np.maximum(q, 0) ** a + o * (1 - .8 * f); y = r + (sh - r) * q ** (1.45 - .35 * f) - h.dr; x = (u - .5) * h.L + .115 * h.L * q ** 1.2 * nst(.70, 1, u) ** 1.6 - .035 * h.L * q * nst(.2, 0, u); return np.stack([x, y, side * z], -1)
def clinker(k, h, n=7, out=v(.10, .23, .29), inn=v(.44, .36, .25), top=v(.62, .56, .43), low=None, rib=v(.40, .29, .17), worn=.5, tide=.03):
    U = np.linspace(0, 1, 56)
    for side in (1, -1):
        for j in range(n):
            q0, q1 = j / n, (j + 1) / n + .022; c = top if j == n - 1 else (low if low and j < 2 else out); k.shade(c, .12); k.tide = tide; Q = np.array([q0, (q0 + q1) / 2, q1]); P = h.s(U[None], Q[:, None], side, np.array([.017, .012, .0])[:, None]); t = 1 + .35 * nfbm(U[None] * h.L * 2.5, Q[:, None] * 9 + side * 5, j, 3)
            k.lattice(PAINT, P if side > 0 else P[:, ::-1], np.stack(np.broadcast_arrays(Q[:, None] * 1.1 + j * .37, U[None] * h.L * .8), -1), tone=t if side > 0 else t[:, ::-1]); k.c = k.c.mul(.45); E = np.stack([h.s(U, q0, side, -.004), h.s(U, q0, side, .017)]); k.lattice(PAINT, E if side > 0 else E[:, ::-1])
            for x in np.linspace(.06, .92, 11): p = h.s(x, q1 - .5 / n * .35, side, .015); k.c = v(.13, .07, .04); k.el(METAL, *p, .007, .007, .004)
        k.tide = -99.; k.shade(inn, .1); Q = np.linspace(.0, .985, 8); P = h.s(U[None], Q[:, None], side, -.012); k.lattice(PAINT, P if side < 0 else P[:, ::-1], tone=(.62 + .5 * Q[:, None] + .4 * nfbm(U[None] * 9, Q[:, None] * 6, 2, 3)).repeat(1, 1) if side < 0 else ((.62 + .5 * Q[:, None] + .4 * nfbm(U[None] * 9, Q[:, None] * 6, 2, 3))[:, ::-1]))
        for u in np.linspace(.07, .90, 13): k.shade(rib, .25); k._sweep(WOOD, h.s(u, np.linspace(.02, .98, 9), side, -.024), .014, 6, True)
        for q, r, c in ((1.0, .024, v(.40, .27, .15)), (.90, .013, v(.40, .27, .15))): k.shade(c, .15); k._sweep(WOOD, h.s(U, q, side, .012 if q == 1 else .020), r, 8, True)
        for u in (.40, .60): p = h.s(u, 1.0, side, -.01); k.shade(v(.36, .25, .14), .1); B(k, WOOD, (p[0] - .10, p[1] + .03, p[2]), (p[0] + .10, p[1] + .03, p[2]), Z, .026, .020, 0); [k._sweep(WOOD, [(p[0] + e, p[1] + .03, p[2]), (p[0] + e * 1.1, p[1] + .125, p[2])], (.013, .010), 7) for e in (-.035, .035)]
    # keel, stem, transom
    k.tide = tide; k.shade(v(.26, .19, .12), .15); k._sweep(WOOD, h.s(np.linspace(0, 1, 30), 0.) - (0, .022, 0), .030, 8); st = h.s(1., np.linspace(0, 1.0, 12)); k.shade(v(.36, .25, .14), .1); k._sweep(WOOD, np.vstack([st + (.018, 0, 0), st[-1] + (.035, .085, 0)]), .031, 8); k.tide = -99.
    Q = np.linspace(0, .99, 9); W = np.linspace(-1, 1, 11); P = np.array([[h.s(0., q, 1 if w > 0 else -1) * (1, 1, abs(w)) + (.006, 0, 0) for w in W] for q in Q]); k.shade(out.lerp(v(.4, .3, .2), .35), .1); k.tide = tide; k.lattice(PAINT, P, np.stack([P[..., 1] * 1.1, P[..., 2] * .8], -1)); k.tide = -99.; k.shade(inn, .1); k.lattice(PAINT, P + (.035, 0, 0)); a, b = P[-1, 0], P[-1, -1]; k.shade(v(.40, .27, .15), .1); B(k, WOOD, tuple(a + (.015, .012, 0)), tuple(b + (.015, .012, 0)), X, .030, .020, .01)
def thwart(k, h, u, q=.74, w=.12, c=v(.42, .32, .20)): a, b = h.s(u, q, 1), h.s(u, q, -1); k.shade(c, .2); B(k, WOOD, tuple(a), tuple(b), X, w, .018, .01)
def oar(k, a, b, r=.021):
    A, C = np.array(a, float), np.array(b, float); d = (C - A) / np.linalg.norm(C - A); k.shade(v(.50, .38, .23), .15); m = C - d * .62; k._sweep(WOOD, [A, A + d * .13, A + d * .14, A + d * .5, m, C], (.017, .017, r, r, r * .85, .014), 9); s = np.cross(d, (0, 1, 0)); s = s / np.linalg.norm(s); t = np.linspace(0, 1, 9); w = .062 * np.sin(np.clip(t * 1.25, 0, 1) * PI / 2) * (1 - .12 * t)
    k.shade(v(.62, .56, .44), .1); k.lattice(PAINT, np.stack([m + d * .62 * t[:, None] - s * w[:, None] + (0, .012, 0), m + d * .62 * t[:, None] + (0, .02, 0), m + d * .62 * t[:, None] + s * w[:, None] + (0, .012, 0)], 1))
@card(13)
def boat_a(k):
    """The blue rowing boat: Maud's way home when the tide is over the path. Bow towards us."""
    h = Hull(4.5, .82, .60, .07); k.view(-27, 10, 1); clinker(k, h, out=v(.23, .43, .47), top=v(.74, .69, .56), low=v(.34, .30, .24), inn=v(.52, .44, .31))
    for u in (.10, .40, .62, .86): thwart(k, h, u, .76 if u != .86 else .84, .13 if u != .10 else .22)
    for q in range(7): k.shade(v(.36, .28, .18), .25); z = -.36 + .12 * q; B(k, WOOD, (-1.75, -.02, z), (1.15, -.02, z * .8), Z, .052, .012, .02)
    k.c = v(.10, .13, .14); k.lattice(GLASS, [[(-1.7, .012, .52), (.2, .012, .55)], [(-1.7, .012, -.52), (.2, .012, -.55)]])
    oar(k, (-1.75, .60, -.10), (1.35, .56, .22)); oar(k, (-1.60, .59, .32), (1.55, .60, .02))
    # a tarpaulin thrown over the stern sheets, rope across
    f3 = lambda P, s, o=3: nfbm(P[..., 0] * s, P[..., 1] * s, P[..., 2] * s, o); k.c = v(.27, .30, .21)
    carve(k, CLOTH, lambda P: melt(egg(P, (-1.25, .50, .05), (.52, .24, .50)), egg(P, (-1.60, .47, -.10), (.36, .17, .44)), egg(P, (-.95, .52, .20), (.30, .21, .36)), s=.10) + .035 * np.sin(P[..., 0] * 17 + 5 * f3(P, 2.5)) * np.clip(1.2 - P[..., 1] * 1.2, 0, 1) + .05 * f3(P, 4), (-2.2, .22, -.70), (-.45, .90, .74), .022, lambda P, N: (1 + .5 * f3(P, 5)) * (.75 + .4 * nst(.3, .8, P[:, 1])))
    R(k, (-1.42, .30, .72), (-1.28, .30, -.70), -.42, .014); wrap(k, 2.12, .60, 0, .03, 3, .013); R(k, (2.32, .62, .03), (3.05, -.10, .55), .16, .017); k.shade(v(.55, .20, .07), .1)
    for u, c in ((.30, v(.66, .27, .08)), (.68, v(.62, .55, .38))): p = h.s(u, .62, 1, .10); k.shade(c, .1); k.el(PLAIN, p[0], p[1], p[2], .105, .125, .105); R(k, tuple(p + (0, .11, 0)), tuple(h.s(u, 1., 1)), 0, .008)
    k.shade(v(.42, .44, .45), .1); k.turn(METAL, [pf(0, 0), pf(.10, 0), pf(.13, .20), pf(.12, .20), pf(.095, .012), pf(0, .012)], .42, .0, .18, 20); coil(k, 1.62, .30, .0, .17, 4, .015)
@card(14)
def boat_b(k):
    """A small red lugger, sail half down to dry: the low sun comes through it."""
    h = Hull(4.2, .80, .62, .09, .60); k.view(24, 9, 1); clinker(k, h, out=v(.66, .175, .10), inn=v(.60, .55, .45), top=v(.74, .69, .56), low=v(.30, .33, .27))
    for u in (.10, .38, .60): thwart(k, h, u, .77, .13 if u != .10 else .22)
    k.shade(v(.46, .33, .19), .1); k.pole(WOOD, V(.62, .05, 0), V(.50, 4.45, 0), .052, .030, .03); k.c = v(.2, .14, .1); k.el(METAL, .50, 4.47, 0, .036, .03, .036)
    # yard, boom and the tan sail between them, half dropped and full of evening
    a0, a1, b0, b1 = np.array((-1.55, 3.05, .10)), np.array((.88, 2.35, .10)), np.array((-1.95, .92, .16)), np.array((.86, 1.10, .10)); k.shade(v(.46, .33, .19), .1); k.pole(WOOD, V(*(a0 + (-.18, .05, 0))), V(*(a1 + (.16, -.05, 0))), .030, .024, .03); k.pole(WOOD, V(*(b0 + (-.16, -.01, 0))), V(*(b1 + (.10, 0, 0))), .030, .028, .03)
    nu, nw = 60, 40; u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nw)); base = lambda u, w: (b0 + (b1 - b0) * u[..., None]) * (1 - w[..., None]) + (a0 + (a1 - a0) * u[..., None]) * w[..., None]
    P = base(u, w); sw = w ** .8; P[..., 1] += -.05 * np.sin(u * PI * 5) * (1 - w) ** 2 * .6 + .035 * nfbm(u * 5, w * 3, 1, 2) - .10 * np.sin(w * PI) * np.sin(u * PI); P[..., 2] += .20 * np.sin(w * PI) * np.sin(u * PI) + .055 * np.sin(u * 24 + w * 5 + 2 * nfbm(u * 2, w * 2, 0, 2)) * (1 - w) ** 1.3 + .03 * nfbm(u * 7, w * 7, 4, 3); P[..., 0] += .05 * np.sin(w * PI) * (1 - u)
    t = 1 + .30 * nfbm(u * 6, w * 6, 2, 3) - .20 * (1 - w) * nst(.0, .5, nfbm(u * 3, w * 2, 8, 3)); t = t * np.where(np.abs((u * 5) % 1 - .5) > .475, .62, 1); k.c = v(.60, .235, .095); T3 = np.repeat(t[..., None], 3, -1)
    for cu, cw, su, sw_, c in ((.33, .42, .085, .10, (.72, 1.45, 1.9)), (.70, .72, .06, .07, (1.25, 1.35, 1.4)), (.62, .22, .05, .09, (.55, .8, 1.1))): m = (np.abs(u - cu) < su) & (np.abs(w - cw) < sw_); T3[m] = T3[m] * c
    k.lattice(CLOTH, P, tone=T3.reshape(-1, 3))
    for q in range(12): i = int(q / 11 * (nu - 1)); p = P[-1, i]; k.shade(ROPE, .1); k.ring(PLAIN, p[0], p[1] + .015, p[2], .035, .008)
    for w0 in (.30, .55):
        for q in range(9): p = P[int(w0 * (nw - 1)), int((q + .5) / 9 * (nu - 1))]; k.shade(ROPE, .2); k.blade(REED, V(p[0], p[1], p[2] + .015), V(k.rr(-.3, .3), -1, .1), k.rr(.12, .19), .006, .1, .1)
    for a, b in (((.50, 4.36, 0), (2.18, .72, 0)), ((.50, 4.36, 0), (.40, .50, .76)), ((.50, 4.36, 0), (.40, .50, -.76)), ((.50, 4.30, .02), (-.20, 2.72, .1)), ((-2.0, .92, .16), (-1.90, .52, .30))): R(k, a, b, .02, .0095)
    k.c = v(.66, .15, .08); u2, w2 = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 5)); k.lattice(CLOTH, np.stack([.50 - .52 * u2, 4.40 + w2 * .075 * (1 - u2 * .8) + .04 * np.sin(u2 * 7) - .06 * u2, .05 * np.sin(u2 * 9)], -1))
    # rudder and tiller, a creel and floats in the stern, mooring line
    p = h.s(0., .95, 1) * (1, 1, 0); k.shade(v(.34, .22, .13), .1); B(k, WOOD, (p[0] - .06, p[1] + .16, 0), (p[0] - .02, -.40, 0), X, .10, .022, .01); k.tide = .0; B(k, WOOD, (p[0] - .13, .02, 0), (p[0] - .09, -.40, 0), X, .13, .020, .01); k.tide = -99.; k.shade(v(.46, .33, .19), .1); k._sweep(WOOD, [(p[0] - .06, p[1] + .13, 0), (p[0] + .75, p[1] + .20, .06)], (.026, .018), 8)
    creel(k, -1.15, .26, .18, .28, .30, .4); R(k, (2.22, .68, .02), (2.75, -.12, .45), .14, .016)
    for q in range(6): c = v(.66, .27, .08) if q % 2 else v(.62, .55, .38); k.shade(c, .15); pp = h.s(.30 + .05 * q, .98 - .30 * abs(math.sin(q * 1.3)), 1, .07); k.el(PLAIN, *pp, .062, .070, .062)

# ---------------------------------------------------------------- the drainage mill. Hub of the sails at (0, 11.2)
@card(10)
def windmill(k):
    k.view(0, 5); yaw = .22; n = 8; H0, H1, r0, r1 = 2.75, 10.05, 3.15, 1.86; ang = lambda q: math.tau * (q + .5) / n + yaw; rad_ = lambda y: r0 + (r1 - r0) * (y - H0) / (H1 - H0); pt = lambda q, y, r: (r * math.sin(ang(q)), y, r * math.cos(ang(q)))
    # brick base, coursed, bowed and patched, tarred at the foot
    for q in range(n):
        a, b = np.array(pt(q - 1, 0, 1)), np.array(pt(q, 0, 1)); u, w = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-.5, 2.62, 32)); rr = 3.42 - .10 * w; P = (a + (b - a) * u[..., None]) * rr[..., None]; P[..., 1] = w; nn = _unit3((a + b) / 2); P += nn * (.03 * nfbm(P[..., 0] * 1.3 + q, w * 1.3, P[..., 2], 3))[..., None]
        k.c = v(.46, .200, .125); t = 1 + .55 * nfbm(P[..., 0] * .9, w * .9, P[..., 2] * .9 + 3, 3); foot = nst(.75, .1, w + .5 * nfbm(P[..., 0] * 2, w, P[..., 2] * 2, 2)); C = np.stack([t * (1 - .60 * foot), t * (1 - .38 * foot), t * (1 - .30 * foot)], -1); lime = nst(.30, .62, nfbm(P[..., 0] * .8 + 7, w * .7, P[..., 2] * .8, 3))[..., None]; C = C * (1 - .55 * lime) + np.array((1.15, 2.2, 3.0)) * .55 * lime; k.lattice(BRICK, P, np.stack([u * 2.55 / 1.8 + q * .37, w / 1.8], -1), tone=C.reshape(-1, 3))
        k.shade(DARK, .2); B(k, WOOD, pt(q - 1, 2.70, 3.30), pt(q, 2.70, 3.30), Y, .13, .10, .03)
    # clapboard, eight faces, a few boards sprung or gone, silver streaks where the rain runs
    f = lambda q, s, y, o=0.: (lambda a, b, m: tuple(a + (b - a) * s + m * o))(np.array(pt(q - 1, y, rad_(y))), np.array(pt(q, y, rad_(y))), _unit3(np.array(pt(q - 1, 0, 1)) + np.array(pt(q, 0, 1))))
    for q in range(n):
        m = ang(q) - PI / n
        if math.cos(m) < -.45: continue
        N = (math.sin(m), .16, math.cos(m)); k.c = v(.03, .026, .024); k.lattice(PLAIN, [[f(q, 0, H0, -.05), f(q, 1, H0, -.05)], [f(q, 0, H1, -.05), f(q, 1, H1, -.05)]]); y = H0 + .05; face = k.rr(.8, 1.15)
        while y < H1:
            e = y + .215; cut = [.012, .988] if k.r() < .55 else [.012, k.rr(.3, .7), .988]; win = q == 0 and (5.1 < y < 6.45 or 7.6 < y < 8.6); w2 = .62 / 2 / (rad_(y) * .765) if q == 0 else 0
            for a, b in zip(cut, cut[1:]):
                for s0, s1 in (((a, min(b, .5 - w2)), (max(a, .5 + w2), b)) if win else ((a, b),)):
                    if s1 - s0 < .03 or k.r() < .022: continue
                    old = c01(_vn(q * 3.1 + s0 * 2, y * .8, 4.) * 1.2 + .2); k.shade(TAR.lerp(v(.33, .30, .26), old * .55).mul(face), .32); dr = -.10 * k.r() if k.r() < .03 else k.rr(-.010, .010); B(k, WOOD, f(q, s0 + .003, y + .105, .030), f(q, s1 - .003, y + .105 + dr, .030), (N[0] * .16, 1, N[2] * .16), .122, .017, .02)
            y = e
        k.shade(v(.60, .57, .50), .15); B(k, PAINT, pt(q, H0 - .1, rad_(H0) + .04), pt(q, H1, rad_(H1) + .04), (math.cos(ang(q)), 0, -math.sin(ang(q))), .085, .045, .03)
    P = lambda s, y, o=0.: f(0, .5 + s / (2 * rad_(y) * math.sin(PI / 8)), y, o); window(k, P, 0, 5.32, .60, .92, True, v(.60, .57, .50), (2, 3), o=.05); window(k, P, 0, 7.78, .50, .72, False, v(.60, .57, .50), (2, 2), o=.05); P2 = lambda s, y, o=0.: f(1, .5 + s / (2 * rad_(y) * math.sin(PI / 8)), y, o); window(k, P2, 0, 6.5, .46, .70, True, v(.60, .57, .50), (2, 2), o=.07)
    # the gallery: joists, boards, struts, a rail with a gap in it
    R1, yg = 4.15, 3.62; at = lambda a, r, y: (r * math.sin(a), y, r * math.cos(a))
    for q in range(64):
        a = math.tau * q / 64 + .02
        if k.r() > .04: k.shade(GREY, .38); B(k, WOOD, at(a, 2.75, yg + k.rr(-.01, .01)), at(a, R1 + k.rr(-.10, .12), yg + k.rr(-.012, .012)), (math.cos(a), 0, -math.sin(a)), .175, .028, .01)
    for q in range(16):
        a, b = math.tau * (q + .5) / 16, math.tau * (q + 1.5) / 16; k.shade(DARK, .3); B(k, WOOD, at(a, 2.95, yg - .09), at(a, R1, yg - .09), Y, .065, .05, .01); k.shade(DARK, .3); B(k, WOOD, at(a, 3.28, 2.30), at(a, R1 - .22, yg - .13), Y, .05, .05, .03); k.shade(DARK, .3); B(k, WOOD, at(a, R1 - .12, yg - .1), at(b, R1 - .12, yg - .1), Y, .06, .04, .01)
        k.shade(v(.60, .57, .50), .2); l = k.rr(-.05, .05); B(k, PAINT, at(a, R1 - .10, yg), at(a + l * .2, R1 - .06, yg + 1.02), (math.cos(a), 0, -math.sin(a)), .038, .036, .02)
        if q not in (1,): k.shade(v(.60, .57, .50), .2); B(k, PAINT, at(a, R1 - .06, yg + 1.0), at(b, R1 - .06, yg + 1.0), Y, .035, .045, .03); 
        if q not in (1, 13): k.shade(v(.60, .57, .50), .2); B(k, PAINT, at(a, R1 - .07, yg + .52), at(b, R1 - .07, yg + .52), Y, .028, .016, .05)
    a, b = math.tau * 1.5 / 16, math.tau * 2.5 / 16; k.shade(v(.60, .57, .50), .2); B(k, PAINT, at(a, R1 - .06, yg + 1.0), at(b, R1 + .02, yg + .20), Y, .035, .03, .03)
    # door, steps, a millstone against the wall, sacks and a barrow
    g = lambda s, y, o=0.: (lambda A, C, m: tuple(A + (C - A) * (.5 + s / 2.6) + m * o + np.array((0, y, 0))))(np.array(pt(-1, 0, 3.32)), np.array(pt(0, 0, 3.32)), _unit3(np.array(pt(-1, 0, 1)) + np.array(pt(0, 0, 1)))); sx = np.array(g(1, 0)) - np.array(g(0, 0)); sx = tuple(sx); zz = tuple(np.array(g(0, 0, 1)) - np.array(g(0, 0)))
    k.c = v(.03, .025, .02); k.lattice(PLAIN, [[g(-.52, 0, .05), g(.52, 0, .05)], [g(-.52, 2.05, .05), g(.52, 2.05, .05)]])
    for q in range(7): k.shade(v(.135, .27, .235), .25); s = -.45 + .15 * q; B(k, PAINT, g(s, .24 + k.rr(-.02, .02), .12), g(s, 2.02, .10), sx, .072, .020, .008)
    for y in (.55, 1.65): k.shade(v(.12, .22, .19), .1); B(k, PAINT, g(-.5, y, .145), g(.5, y + .02, .145), Y, .06, .016, .01)
    k.shade(v(.60, .57, .50), .1); B(k, PAINT, g(-.60, .16, .12), g(-.58, 2.14, .10), sx, .07, .05, .02); B(k, PAINT, g(.60, .16, .12), g(.60, 2.12, .10), sx, .07, .05, .02); B(k, PAINT, g(-.75, 2.16, .12), g(.75, 2.14, .12), Y, .085, .06, .02); k.c = v(.2, .18, .16); k.el(METAL, *g(.36, 1.08, .18), .035, .035, .03)
    for q in range(3): k.shade(v(.42, .40, .35), .2); y = .22 - .17 * q; a, b = g(-.75 - .10 * q, y, .38 + .30 * q), g(.75 + .10 * q, y, .38 + .30 * q); B(k, STONE, a, b, zz, .30, .085, .01)
    a = np.linspace(0, math.tau, 40); c = np.array(g(-1.75, .58, .30)); e = np.array(sx); 
    for r, o in ((.62, .0), (.10, .10)): pass
    rr = np.linspace(.09, .64, 8); th = np.linspace(0, math.tau, 42); Q = c + (np.cos(th)[None, :, None] * e + np.sin(th)[None, :, None] * np.array((0, .97, -.22))) * rr[:, None, None]; k.c = v(.47, .45, .40); k.lattice(STONE, Q, tone=1 + .4 * nfbm(Q[..., 0] * 4, Q[..., 1] * 4, 1, 3) - .3 * (np.sin(np.arctan2(np.sin(th * 8), np.cos(th * 8)) * 2 + rr[:, None] * 14) > .5)); k.c = v(.34, .32, .28); k.lattice(STONE, np.stack([Q[-1], Q[-1] - np.array(zz) * .20]))
    f3 = lambda P, s, o=3: nfbm(P[..., 0] * s, P[..., 1] * s, P[..., 2] * s, o)
    for s, y, h, t in ((1.35, .12, .36, .1), (1.82, .10, .33, -.2), (1.60, .62, .20, .5)): c = np.array(g(s, y + h, .42)); k.shade(v(.52, .43, .28), .1); carve(k, PLAIN, lambda P: melt(egg(P, c, (.27, h * 1.12, .22), t * .4), egg(P, c + (t * .2, h * .95, 0), (.09, .13, .08)), s=.08) + .03 * f3(P, 5) + .008 * np.sin(P[..., 0] * 40 + P[..., 1] * 9), c - .62, c + .62, .032, lambda P, N: 1 + .5 * f3(P, 6))
    # the cap: an upturned boat of boards, with its winding wheel behind
    u, w = np.meshgrid(np.linspace(0, math.tau, 57), np.linspace(0, 1, 20)); rx = (1 - w ** 2.1) * (1 + .10 * np.sin(w * PI)); rz = 1 - w ** 4.5 * .80; ch = lambda q: 10.02 + 2.72 * q + .16 * np.abs(np.sin(u)) * (1 - q); cp = np.stack([2.06 * rx * np.sin(u), ch(w) + .22 * w * np.cos(u) * -1 + .03 * nfbm(u * 2, w * 3, 1, 2), 2.12 * rz * np.cos(u) * (1.0 + .16 * np.cos(u))], -1)
    k.c = v(.64, .61, .53); k.lattice(PAINT, cp, np.stack([w * 2.2, u * 2.0 / 1.2], -1), tone=(1 + .35 * nfbm(u * 3, w * 7, 5, 3)) * np.where(np.abs((w * 9) % 1 - .5) > .43, .55, 1) * (1 - .25 * nst(.5, 0, w)))
    for q in range(12): k.shade(v(.62, .59, .52), .2); a, b = math.tau * q / 12, math.tau * (q + 1) / 12; B(k, PAINT, (2.08 * math.sin(a), 10.02 + .16 * abs(math.sin(a)), 2.22 * math.cos(a) * (1.0 + .18 * math.cos(a))), (2.08 * math.sin(b), 10.02 + .16 * abs(math.sin(b)), 2.22 * math.cos(b) * (1.0 + .18 * math.cos(b))), Y, .13, .04, .02)
    k.shade(DARK, .1); k.pole(WOOD, V(0, 11.2, 1.2), V(0, 11.24, 3.2), .20, .185, 0); k.c = v(.40, .37, .32); k.sp(PAINT, 0, 12.78, .6, .12); k.c = v(.2, .17, .14); k.ln(METAL, V(0, 12.8, .6), V(.03, 13.55, .6), .022); k.shade(v(.55, .40, .13), .1); B(k, METAL, (-.42, 13.40, .6), (.36, 13.43, .6), Y, .055, .010, 0); k._quad(METAL, [V(.34, 13.29, .6), V(.62, 13.42, .6), V(.62, 13.44, .6), V(.34, 13.57, .6)])
    # fantail out to the right: eight thin blades on a crooked frame
    fc = np.array((3.05, 11.75, -1.5)); k.shade(v(.60, .57, .50), .1)
    for a, b in (((1.3, 10.3, -1.4), (3.0, 11.75, -1.5)), ((1.5, 11.3, -1.4), (3.0, 11.75, -1.5)), ((1.2, 10.2, -.9), (2.9, 10.55, -1.4)), ((2.9, 10.5, -1.4), (3.02, 11.8, -1.5))): k.shade(v(.60, .57, .50), .2); B(k, PAINT, a, b, Y, .045, .045, .05)
    for q in range(8):
        a = math.tau * q / 8 + .2; d = np.array((math.cos(a) * .80, math.sin(a), math.cos(a) * .6)); s = np.array((-math.sin(a) * .8, math.cos(a), -math.sin(a) * .6)); k.shade(v(.60, .57, .50), .2); B(k, PAINT, tuple(fc), tuple(fc + d * 1.12), tuple(s), .022, .018, .0)
        if q != 5: k.shade(v(.42, .14, .08) if q % 2 else v(.60, .57, .50), .2); Q = np.array([[fc + d * r + s * o * (.35 + .65 * r) for o in (-.17, .17)] for r in (.40, .75, 1.10)]); k.lattice(PAINT, Q)
    # scoop wheel in its half drum, the tail race, stakes
    c = (4.75, .95, 1.6); r = 1.55
    for q in range(16):
        a, b = PI * q / 16, PI * (q + .93) / 16
        if q not in (4, 5, 9): k.shade(TAR.lerp(v(.33, .30, .26), .3 * k.r()), .35); B(k, WOOD, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]), (c[0] + r * math.cos(b), c[1] + r * math.sin(b), c[2]), Z, .60, .028, .01)
    for q in range(14): a = math.tau * q / 14 + .1; k.shade(DARK, .3); k.tide = .5; B(k, WOOD, (c[0] + .15 * math.cos(a), c[1] + .15 * math.sin(a), c[2] + .1), (c[0] + r * .93 * math.cos(a), c[1] + r * .93 * math.sin(a), c[2] + .1), Z, .26, .024, 0); k.tide = -99.
    k.shade(RUST, .1); k.ring(METAL, c[0], c[1], c[2] + .5, r * .62, .035); k.ring(METAL, c[0], c[1], c[2] + .5, r * .90, .025); k.el(METAL, c[0], c[1], c[2] + .52, .15, .15, .10); k.shade(DARK, .1); B(k, WOOD, (2.9, .95, 1.7), (c[0], .95, 1.7), Y, .09, .09, .01)
    for x in (c[0] - r - .05, c[0] + r + .05): k.shade(DARK, .2); k.tide = .4; k.pole(BARK, V(x, -1.4, c[2] + .6), V(x + k.rr(-.05, .05), 1.35, c[2] + .6), .12, .10, .05); k.tide = -99.
    for q in range(9): x = 6.75 + .40 * q + k.rr(-.08, .08); pile(k, x, 1.9 + k.rr(-.15, .15), .80 + k.rr(-.30, .35) - .03 * q, .082, dx=k.rr(-.10, .10), tide=.42, kelp=5)
    k.shade(DARK, .2); B(k, WOOD, (6.6, .52, 2.05), (10.0, .38, 2.1), Y, .07, .03, .08)
    # the mound: bank, tussocks, a leaning sack hoist chain
    bank = lambda x, z: -1.35 + 1.62 * math.sqrt(max(.02, 1 - ((x + .8) / 7.2) ** 2 - ((z - .2) / 5.4) ** 2)) + .16 * _vn(x * .8, z * .8, 2.) - (.7 * sst(2.9, 4.0, x)); u, w = np.meshgrid(np.linspace(-8, 6.4, 90), np.linspace(5.4, -3, 40)); k.shade(v(.150, .130, .075), .1); k.lattice(EARTH, [[(x, bank(x, z), z) for x, z in zip(a, b)] for a, b in zip(u, w)], tone=1 + .6 * nfbm(u * 1.5, w * 1.5, 1, 3))
    grass(k, -7.4, 4.0, 0, 2.6, 5.2, 2600, (.20, .62), w=.017, f=bank); grass(k, -7.2, -3.3, 0, -1, 3, 700, (.3, .95), w=.016, f=bank); grass(k, -7, 3.4, 0, 3.4, 5.0, 110, (.7, 1.35), dry=.95, w=.012, f=bank); R(k, (.55, 9.7, 2.3), (.95, 3.7, 3.5), .15, .018)
@card(11)
def sails(k):
    """Four common sails about the hub, seen square on: whips, bars, and tan cloth in several states of repair."""
    for q in range(4):
        a = PI / 2 * q + .33; d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-math.sin(a), math.cos(a), 0)); zz = np.array((0, 0, 1.)); W = lambda l, o, z=0.: tuple(d * l + e * o + zz * (z + .10 * (l / 7) ** 2 * (1 if q % 2 else -.6)))
        k.shade(v(.42, .35, .26), .15); B(k, WOOD, W(-.5, 0, -.03), W(3.6, 0, -.03), tuple(e), .125, .11, .03); k.shade(v(.42, .35, .26), .15); B(k, WOOD, W(3.2, 0, .02), W(6.95, .02, .02), tuple(e), .085, .07, .06)
        for r in range(4): o = -.30 if r == 0 else .34 + .44 * (r - 1); k.shade(v(.50, .44, .34), .2); L = 6.75 if not (q == 2 and r == 3) else 4.9; B(k, WOOD, W(1.45, o, .05), W((1.45 + L) / 2, o + k.rr(-.02, .02), .05), tuple(e), .024, .018, .03); B(k, WOOD, W((1.45 + L) / 2, o, .05), W(L, o + k.rr(-.03, .03), .05), tuple(e), .024, .018, .03)
        for r in range(19):
            l = 1.45 + .295 * r
            if (q == 2 and r in (9, 13, 14)) or (q == 1 and r == 4): continue
            hi = 1.27 + k.rr(-.04, .05); hi = .82 if q == 2 and r > 11 else hi; k.shade(v(.50, .44, .34), .3); B(k, WOOD, W(l, -.33, .02), W(l + k.rr(-.035, .035), hi, .02), tuple(d), .022, .016, .03)
        if q == 2: k.shade(v(.50, .44, .34), .2); B(k, WOOD, W(5.35, .8, .04), W(5.75, 1.45, .06), tuple(d), .022, .016, .03)
        start = (1.5, 3.3, None, 4.7)[q]
        if start:
            u, w = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 16)); l = start + (6.74 - start) * u + (.55 * nfbm(w * 5, q * 3., 1., 3)) * np.exp(-u * 9); o = .04 + w * (1.20 + .10 * nfbm(u * 12, 2., q, 3)); z = .07 + .06 * np.sin(u * 21 + w * 3) * w + .07 * nfbm(u * 7, w * 3, q, 3); P = d * l[..., None] + e * o[..., None] + zz * z[..., None]
            t = 1 + .32 * nfbm(u * 9, w * 5, q * 2., 3) - .25 * (np.abs((w * 3) % 1 - .5) > .46); k.c = v(.60, .33, .17).mul((1., .9, 1, 1.1)[q]); T_ = np.repeat(t[..., None], 3, -1); m = (np.abs(u - .55) < .05) & (np.abs(w - .5) < .22); T_[m] = T_[m] * (.8, 1.2, 1.5); keep = nfbm(l * 1.7, o * 2.6, q * 5. + 1, 3) > (-.62 if q == 0 else -.36)
            mm = _keep(60 - 1, 16 - 1, keep); k.add(CLOTH, P.reshape(-1, 3), np.tile((0, 0, 1.), (P.size // 3, 1)) + (d[None] * (-1.0 * np.cos(u * 21 + w * 3) * w).reshape(-1, 1)), np.zeros((P.size // 3, 2)), mm, T_.reshape(-1, 3))
            if start > 2:   # the rest is reefed in a roll along the whip
                s = np.linspace(1.5, start + .1, 34); k.shade(v(.52, .28, .15), .1); k._sweep(CLOTH, d * s[:, None] + e * .13 + zz * .10, .085 + .025 * np.sin(s * 17) + .02 * nfbm(s * 5, q, 1, 2), 10, True)
                for l0 in np.arange(1.7, start, .45): k.shade(ROPE, .2); a2 = np.linspace(0, math.tau, 14); k._sweep(PLAIN, d * l0 + e * (.12 + .12 * np.cos(a2))[:, None] + zz * (.09 + .12 * np.sin(a2))[:, None], .011, 5, False)
        for t0 in (2.6, 5.0): k.shade(ROPE, .1); R(k, W(t0, .0, .1), W(t0 + .8, 1.25, .1), .06, .010)
    k.shade(v(.16, .13, .11), .1); k.el(METAL, 0, 0, .10, .34, .34, .22); k.shade(RUST, .1); k.turn(METAL, [pf(0, 0)], 0, 0, 0, 24); k.el(METAL, 0, 0, .28, .17, .17, .12); k.c = v(.30, .27, .24)
    for q in range(8): a = q * math.tau / 8; k.el(METAL, .25 * math.cos(a), .25 * math.sin(a), .27, .035, .035, .03)
def _keep(nu, nw, on):
    from kit import _mesh
    T_ = _mesh(nu, nw); f = on.ravel(); return T_[f[T_].all(1)]
