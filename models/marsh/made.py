"""The built things of the marsh. One function per card; CARDS maps the numbers of bake.tsv to them.
  made.py fit [name ...]   measures the models and writes their frames into bake.tsv"""
import math, os, sys
import numpy as np
import parts as p_
from parts import *
from parts import _vn, _unit3
GREY, DARK, TAR = v(.355, .305, .245), v(.215, .168, .125), v(.125, .112, .104)
p_.GREY, p_.DARK, p_.TAR = GREY, DARK, TAR
SILVER = v(.46, .43, .37); CARDS = {}
def card(n):
    def f(g): CARDS[n] = g; return g
    return f

# ---------------------------------------------------------------- the pier: three lengths that join, none alike
DECK = 1.45
def deckline(s): return lambda x: DECK + .045 * math.sin(x / 10 * math.tau * 1.0 + s) * math.sin(c01(x / 10) * PI) + .02 * math.sin(x * 1.9 + s) * math.sin(c01(x / 10) * PI)
def staging(k, h, posts, gone=(), new=(), braces=(1, 0, 2, 1), x0=0., x1=10.):
    """Piles, caps, stringers and boards from x0 to x1. posts: height above the deck of the four front piles."""
    for b in range(4):
        x = 1.25 + 2.5 * b
        for row in (0, 1):
            z = (-1.02, 1.02)[row]; top = h(x) + (posts[b] if row else k.rr(-.05, .24)); seam = b in (0, 3)
            pile(k, x + (0 if seam else k.rr(-.07, .07)), z, top, k.rr(.115, .16), dx=k.rr(-.03, .03) if seam else k.rr(-.09, .09), band=k.r() < .4, lash=h(x) - .30 if row and k.r() < .7 else 0, kelp=18 if row else 5)
        k.shade(DARK, .3); B(k, WOOD, (x + .17, h(x) - .22, -1.45), (x + .15, h(x) - .22 + k.rr(-.02, .02), 1.42), X, .055, .11, .03); k.shade(DARK, .3); B(k, WOOD, (x - .17, h(x) - .22, -1.40), (x - .16, h(x) - .22, 1.30), X, .05, .10, .03)
        k.c = v(.10, .055, .035); k.el(METAL, x + .15, h(x) - .20, 1.43, .024, .024, .012)
        q = braces[b]; k.tide = .5; e = min(x + 2.42, x1)
        if q in (1, 3): k.shade(DARK, .35); B(k, WOOD, (x + .06, .10, 1.10), (e, h(e) - .26, 1.12), Y, .062, .026, .07)
        if q in (2, 3): k.shade(DARK, .35); B(k, WOOD, (x + .06, h(x) - .30, 1.16), (e, .22, 1.10), Y, .058, .024, .07)
        if q in (1, 2): k.shade(DARK, .35); B(k, WOOD, (x, .18, -.95), (e, h(e) - .30, -.95), Y, .055, .024, .07)
        k.tide = -99.
    for z in (-.86, .0, .90):
        x = x0
        while x < x1 - .1:
            e = min(x1, x + k.rr(2.6, 4.6)); e = x1 if x1 - e < 1 else e; k.shade(DARK, .28); a, m, c = x - .08, (x + e) / 2, e + .08
            B(k, WOOD, (a, h(x) - .095, z), (m, h(m) - .095, z), Y, .080, .042, .03); B(k, WOOD, (m, h(m) - .095, z), (c, h(e) - .095, z), Y, .080, .042, .03); x = e
    n = k.rnd.getstate(); decking(k, x0 + .01, x1 - .02, -1.18, 1.16, h, holes=.02)
    for a, w in new: k.shade(v(.50, .375, .225), .1); B(k, WOOD, (a, h(a) + .055, -1.30), (a + .03, h(a) + .06, 1.34), X, w, .017, .02); k.shade(v(.47, .36, .22), .1); B(k, WOOD, (a + w * 2.1, h(a) + .055, -1.24), (a + w * 2.1 - .02, h(a) + .058, 1.27), X, w, .017, .02)
def rail(k, h, spans, posts):
    """Rope from post to post; spans: (from, to, sag) or a broken end (from, None, 0)."""
    top = lambda i: (1.25 + 2.5 * i, h(min(max(1.25 + 2.5 * i, 0), 10)) + .80, 1.16)
    for a, b, sag in spans:
        if b is None: R(k, top(a), (top(a)[0] + .75, .35, 1.32), -.16, .021); continue
        R(k, top(a), top(b), sag, .021)
        if k.r() < .5: R(k, (top(a)[0], top(a)[1] - .36, 1.16), (top(b)[0], top(b)[1] - .36, 1.16), sag * 1.3, .015)
    for i in range(4):
        if posts[i] > .7: wrap(k, 1.25 + 2.5 * i, h(1.25 + 2.5 * i) + .74, 1.02, .125, 4, .021)
def wheel(k, x, y, z, r, tyre=.017):
    k.c = v(.055, .05, .048); k.ring(PLAIN, x, y, z, r, tyre); k.c = v(.42, .40, .37); k.ring(METAL, x, y, z, r - tyre * 1.5, .007)
    for q in range(18): a = q * math.tau / 18; k.ln(METAL, V(x + .02 * math.cos(a + 1.2), y + .02 * math.sin(a + 1.2), z), V(x + r * .95 * math.cos(a), y + r * .95 * math.sin(a), z), .0028)
    k.c = v(.22, .20, .18); k.el(METAL, x, y, z, .026, .026, .045)
def bicycle(k, x, y, z, c=v(.115, .235, .195)):
    """Maud's own: a black-and-green roadster with a wicker basket."""
    P = lambda a, b, o=0.: (x + a, y + b, z + o - b * .10); r = .335; tube = lambda a, b, rr=.0145, col=c: (k.shade(col, .06), k.ln(PAINT, T(a), T(b), rr))
    wheel(k, x, y + r, z - .03, r); wheel(k, x + 1.06, y + r, z - .03, r); bb, seat, hd, hb = P(.44, .28), P(.27, .83), P(.86, .84), P(.89, .70)
    for a, b in ((bb, seat), (P(.29, .70), P(.865, .80)), (bb, hb), (P(0, r), bb), (P(0, r), P(.30, .72))): tube(a, b)
    tube(hd, hb, .019); tube(hb, P(1.06, r), .012); k.c = v(.44, .42, .38); k.path(METAL, [T(P(.86, .84)), T(P(.83, .98)), T(P(.92, 1.01, .02))], [.012] * 3, 8); k.path(METAL, [T(P(.93, 1.02, -.26)), T(P(.93, 1.03, 0)), T(P(.90, 1.02, .24)), T(P(.74, .98, .27))], [.011] * 4, 8); k.c = v(.10, .05, .03); k.path(PLAIN, [T(P(.84, 1.0, .265)), T(P(.72, .975, .27))], [.017, .017], 8)
    k.c = v(.13, .070, .040); carve(k, PLAIN, lambda q: melt(egg(q, P(.18, .885), (.10, .035, .085)), egg(q, P(.32, .885), (.10, .024, .035)), s=.04), P(.04, .82, -.1), P(.46, .96, .1), .011); k.c = v(.3, .28, .25); k.ln(METAL, T(seat), T(P(.245, .87)), .012)
    for a in (0, 1.06):   # mudguards
        t = np.linspace(.15 if a else .3, 2.9 if a == 0 else 2.4, 22); k.shade(c, .1); k._sweep(PAINT, np.stack([x + a + .375 * np.cos(t), y + r + .375 * np.sin(t), np.full(22, z - .035)], 1), .017, 6)
    k.c = v(.16, .14, .12); k.ring(METAL, x + .44, y + .28, z + .03, .085, .008); k.ln(METAL, V(x + .44, y + .28, z + .05), V(x + .52, y + .13, z + .07), .010); k.c = v(.06, .05, .05); k.bx(PLAIN, x + .47, y + .115, z + .05, x + .57, y + .135, z + .14)
    k.ln(METAL, V(x + .04, y + .37, z), V(x + .44, y + .365, z + .02), .004); k.ln(METAL, V(x + .04, y + .30, z), V(x + .44, y + .20, z + .02), .004)
    bx, by, bz = P(1.02, .86)     # basket
    for q in range(20): a = q * math.tau / 20; k.shade(v(.40, .27, .13), .3); k.ln(REED, V(bx + .10 * math.cos(a), by - .13, bz + .11 * math.sin(a)), V(bx + .15 * math.cos(a), by + .13, bz + .16 * math.sin(a)), .006)
    for q in range(9): t = q / 8; k.shade(v(.42, .29, .14), .3); s = .10 + .05 * t; a = np.linspace(0, math.tau, 26); k._sweep(REED, np.stack([bx + s * np.cos(a), np.full(26, by - .13 + .26 * t), bz + (s + .01) * np.sin(a)], 1), .009 + .004 * (q == 8), 5, False)
    k.shade(v(.50, .42, .30), .1); k.lump(PLAIN, V(bx, by + .13, bz), .12, .07, .12, .4); k.c = v(.9, .55, .22); k.c = v(.25, .24, .22); k.el(METAL, *P(1.0, .70, .05), .035, .04, .04)
def creel(k, x, y, z, w=.36, h=.40, yaw=0.):
    """A crab pot: withy hoops, netting, slatted floor."""
    c, s = math.cos(yaw), math.sin(yaw); Q = lambda a, b, d: (x + a * c + d * s, y + b, z - a * s + d * c)
    for q in range(5): a = -w + 2 * w * q / 4; t = np.linspace(0, PI, 15); k.shade(v(.34, .22, .11), .3); k._sweep(REED, [Q(a, h * math.sin(u) ** .8, .27 * math.cos(u)) for u in t], .013, 6)
    for d, b in ((-.27, 0), (.27, 0), (0, h), (-.2, h * .72), (.2, h * .72)): k.shade(DARK, .3); B(k, WOOD, Q(-w - .03, b, d), Q(w + .03, b, d), Y, .018, .014)
    net(k, lambda u, q: Q(-w + 2 * w * u, h * math.sin(q * PI) ** .8 + .006, .275 * math.cos(q * PI)), 11, 10, .0045, v(.10, .22, .20)); k.shade(v(.50, .47, .42), .1); k.el(PLAIN, *Q(.05, h * .3, .1), .08, .05, .05)
@card(0)
def pier(k):
    h = deckline(.7); k.view(0, 7); posts = [.98, 1.10, .92, .98]; staging(k, h, posts, new=((6.1, .070),), braces=(1, 2, 0, 1)); rail(k, h, [(0, 1, .17), (1, 2, .27), (2, 3, .15), (3, 4, .20)], posts)
    # the shore: a gangplank off a bank, a gatepost, tussocks
    for q in range(4): k.shade(GREY, .35); z = -.72 + .47 * q; B(k, WOOD, (-1.75, .30 + k.rr(-.03, .03), z), (.14, h(0) + .05, z + k.rr(-.03, .03)), Z, .215, .024, .06)
    for q in range(8): k.shade(DARK, .3); u = q / 7.5; B(k, WOOD, (-1.55 + 1.6 * u, .39 + 1.02 * u, -.95), (-1.55 + 1.6 * u, .39 + 1.02 * u, .93), X, .022, .018, .02)
    pile(k, -1.35, 1.12, 1.66, .12, dx=-.10, tide=.1, kelp=4, lash=1.38); pile(k, -1.30, -1.12, 1.45, .11, dx=.05, tide=.1, kelp=0); R(k, (-1.42, 1.40, 1.24), (1.25, h(0) + .80, 1.16), .20, .021)
    k.shade(v(.105, .088, .050), .1); bank = lambda x, z: -1.1 + 1.42 * math.sqrt(max(.02, 1 - ((x + 2.7) / 2.75) ** 2 - ((z - .2) / 2.6) ** 2)) + .10 * _vn(x * 1.3, z * 1.3, 2.); u, w = np.meshgrid(np.linspace(-5.4, .02, 60), np.linspace(2.7, -2.2, 34)); k.lattice(EARTH, [[(x, max(bank(x, z), -1.2), z) for x, z in zip(a, b)] for a, b in zip(u, w)], tone=1 + .6 * nfbm(u * 2, w * 2, 1, 3)); grass(k, -5.1, -.35, 0, -1.6, 2.4, 1300, (.18, .62), f=bank); grass(k, -4.6, -2.0, 0, -1.2, 1.2, 60, (.7, 1.25), dry=.9, w=.010, f=bank)
    # a lifebuoy on the second post
    a = np.linspace(0, math.tau, 41); x, y = 3.77, h(3.75) + .66
    for q in range(8): t = np.linspace(q, q + 1.02, 9) * math.tau / 8 + .2; k.shade(v(.62, .13, .07) if q % 2 else v(.66, .62, .54), .1); k._sweep(PAINT, np.stack([x + .25 * np.cos(t), y + .25 * np.sin(t), np.full(9, 1.22)], 1), .058, 14, False)
    k.shade(ROPE, .1); rope(k, np.stack([x + (.315 + .03 * np.abs(np.sin(a * 2))) * np.cos(a), y + (.315 + .03 * np.abs(np.sin(a * 2))) * np.sin(a), np.full(41, 1.23)], 1), .009)
    creel(k, 7.35, h(7.3) + .04, .1, yaw=.3); creel(k, 7.55, h(7.3) + .44, .05, .33, .36, yaw=-.2)
@card(29)
def pier_b(k):
    h = deckline(3.4); k.view(0, 7); posts = [.98, .30, 1.06, .98]; staging(k, h, posts, new=((1.95, .062),), braces=(2, 1, 3, 0)); rail(k, h, [(-1, 0, .20), (0, None, 0), (2, 3, .24), (3, 4, .20)], posts)
    bicycle(k, 5.35, h(6) + .05, .62)
    drum(k, 3.05, h(3) + .04, -.55, .25, .66, v(.22, .15, .09)); coil(k, 2.35, h(2.3) + .05, .45, .22, 5); k.shade(v(.30, .24, .15), .1)
    for q in range(5): k.shade(v(.52, .15, .07) if q % 2 else v(.55, .47, .30), .2); k.el(PLAIN, 8.72 + .10 * math.sin(q * 2.2), h(8.7) + .62 - .15 * q, 1.22 + .05 * math.cos(q), .078, .092, .078)
    net(k, lambda u, w: (7.3 + 1.35 * u + .05 * w, h(8) + .80 - .16 * math.sin(u * PI) - (1.02 - .3 * math.sin(u * 4)) * w, 1.19 + .10 * w * w + .04 * math.sin(u * 14)), 20, 15, .0052)
@card(1)
def pier_end(k):
    h = deckline(5.1); k.view(0, 7); posts = [1.02, .10, .06, .16]; staging(k, h, posts, new=((4.55, .066),), braces=(3, 0, 1, 0)); R(k, (-1.25, h(0) + .80, 1.16), (1.25, h(1.2) + .80, 1.16), .20, .021); wrap(k, 1.25, h(1.2) + .72, 1.02, .13, 6, .021)
    # the lamp on its crooked post
    k.shade(DARK, .1); k.tide = .5; k.pole(BARK, V(9.50, -1.6, 1.0), V(9.66, h(9.6) + 2.80, .96), .135, .078, .10); k.tide = -99.; weed(k, 9.54, 1.0, .125, .05, .6, 18); y = h(9) + 2.52
    k.shade(GREY, .2); B(k, WOOD, (9.80, y - .02, 1.0), (8.72, y + .10, 1.0), Y, .046, .034, .05); k.shade(GREY, .2); B(k, WOOD, (9.62, y - .58, 1.0), (9.02, y + .03, 1.0), Y, .030, .024, .05); wrap(k, 9.65, y - .05, .97, .085, 3, .014); k.c = v(.10, .08, .07); k.ln(METAL, V(8.84, y + .09, 1.02), V(8.84, y - .06, 1.02), .010); lamp(k, 8.84, y - .04, 1.02, 1.12)
    # two tall mooring posts, roped; an old tyre against the piles
    for x, t, dx in ((7.95, .62, .05), (.35, .55, -.08)): pile(k, x, 1.50, h(min(x, 10)) + t, .145, dx=dx, kelp=20); wrap(k, x + dx * .8, h(x) + t - .34, 1.50, .135, 6, .021); R(k, (x + .12, h(x) + t - .30, 1.60), (x + .62, .30, 1.72), -.10, .020)
    k.c = v(.055, .052, .052); a = np.linspace(0, math.tau, 40); k._sweep(PLAIN, np.stack([6.35 + .27 * np.cos(a), .92 + .27 * np.sin(a), 1.24 + .02 * np.sin(a)], 1), .085, 14, False); R(k, (6.35, 1.18, 1.27), (6.30, h(6.3) + .03, 1.18), 0, .014)
    # ladder down to the water, one rung missing
    k.tide = .5
    for q in (0, 1): k.shade(DARK, .2); B(k, WOOD, (3.02 + .46 * q, -.9, 1.52), (3.00 + .47 * q, h(3) + .74 - .10 * q, 1.40), X, .034, .030, .04)
    for q in range(8):
        if q != 5: k.shade(DARK, .35); B(k, WOOD, (2.96, -.55 + .29 * q, 1.48), (3.52, -.55 + .29 * q + k.rr(-.035, .035), 1.48), Y, .022, .018, .02)
    k.tide = -99.
    # the tally board, her fifty years, turned a little to the light
    q = lambda a, b, o=0.: (4.72 + a * .97, h(5) + b, -.62 - a * .22 + o)
    for a in (.04, 1.32): k.shade(DARK, .2); B(k, WOOD, q(a, 0, -.03), q(a + k.rr(-.02, .02), 1.62, -.03), X, .042, .034, .03)
    k.shade(DARK, .2); B(k, WOOD, q(.05, .10, -.5), q(.05, 1.2, -.05), X, .03, .024); k.shade(DARK, .2); B(k, WOOD, q(1.3, .10, -.5), q(1.3, 1.2, -.05), X, .03, .024)
    k.c = v(.085, .105, .100); k.lattice(PLAIN, [[q(-.06 + 1.48 * a / 8, .72 + .80 * b / 6) for a in range(9)] for b in range(7)], tone=1 + .5 * nfbm(np.arange(9)[None] * .6, np.arange(7)[:, None] * .5, 1, 3))
    for a, b in ((q(-.10, .70, .02), q(1.46, .69, .02)), (q(-.10, 1.54, .02), q(1.46, 1.55, .02)), (q(-.08, .68, .02), q(-.08, 1.56, .02)), (q(1.44, .68, .02), q(1.44, 1.56, .02))): k.shade(GREY, .25); B(k, WOOD, a, b, Y if a[1] == b[1] or abs(a[0] - b[0]) > .5 else X, .028, .018, .02)
    k.shade(GREY, .1); B(k, WOOD, q(-.16, 1.63, .06), q(1.52, 1.62, .06), (0, .5, 1), .095, .013, .03)
    for r in range(5):
        for t in range(10):
            if r == 4 and t > 1: continue
            tx = .03 + .122 * t + (t // 5) * .05; ty = 1.36 - .135 * r; k.c = v(.72, .72, .67).mul(k.rr(.55, 1.05))
            if t % 5 < 4: k.ln(PLAIN, T(q(tx + k.rr(-.008, .008), ty, .008)), T(q(tx + k.rr(-.012, .012), ty + .088, .008)), .0072)
            else: k.ln(PLAIN, T(q(tx - .50, ty + .015, .010)), T(q(tx - .10, ty + .07, .010)), .0072)
    # bucket, coil, her crate of notebooks
    k.shade(v(.30, .33, .34), .1); bx, bz = 2.0, .55; y = h(2) + .035; k.turn(METAL, [pf(0, 0), pf(.115, 0), pf(.155, .28), pf(.166, .285), pf(.166, .30), pf(.145, .30), pf(.11, .05), pf(0, .05)], bx, y, bz, 24); a = np.linspace(0, PI, 15); k._sweep(METAL, np.stack([bx + .16 * np.cos(a), y + .29 + .15 * np.sin(a) * .5, bz + .15 * np.sin(a)], 1), .007, 6)
    coil(k, 4.25, h(4.2) + .035, .62, .25, 6)
@card(2)
def maud(k):
    """Maud Petrie, 78. Wax coat, wool hat, mustard scarf, notebook on her knee, one hand up against the light. Looks right and up."""
    k.vary = .12; k.view(-24, 7); coat, skin, wool, scarf = v(.205, .215, .115), v(.60, .37, .27), v(.60, .115, .070), v(.60, .40, .115); f3 = lambda P, s, o=3: nfbm(P[..., 0] * s, P[..., 1] * s, P[..., 2] * s, o)
    # a folding wooden chair with slung canvas
    for z in (-.25, .25):
        for a, b in (((-.36, .0, z), (.24, .48, z)), ((.22, .0, z), (-.27, .47, z)), ((-.27, .47, z), (-.42, 1.0, z)), ((-.31, .66, z), (.20, .665, z)), ((.17, .66, z), (.22, .47, z))): k.shade(v(.40, .27, .15), .2); B(k, WOOD, a, b, Z, .015, .019, .01)
    k.shade(v(.40, .27, .15), .2); B(k, WOOD, (-.33, .025, -.27), (-.33, .025, .27), X, .016, .014); B(k, WOOD, (.21, .025, -.27), (.21, .025, .27), X, .016, .014)
    k.c = v(.16, .27, .33); u, w = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 9)); k.lattice(CLOTH, np.stack([-.26 + .47 * u, .475 - .05 * (1 - w * w) * np.sin(u * PI) - .0 * u, .25 * w], -1)); k.lattice(CLOTH, np.stack([-.335 - .085 * u - .03 * (1 - w * w), .70 + .29 * u, .25 * w], -1))
    # boots, trousers
    k.c = v(.095, .145, .085)
    for z, fx in ((-.105, .40), (.115, .50)): carve(k, PLAIN, lambda P: melt(seg(P, (fx - .02, .36, z), (fx - .01, .09, z), .068, .060), egg(P, (fx + .075, .055, z), (.135, .055, .052)), seg(P, (fx - .02, .335, z), (fx - .02, .345, z), .076), s=.035), (fx - .16, -.01, z - .12), (fx + .25, .46, z + .12), .011, lambda P, N: (1 + .5 * f3(P, 9)) * np.where(P[:, 1] < .05, .55, 1)); k.shade(v(.095, .145, .085), .1)
    k.c = v(.165, .150, .150)
    for z, kx, ky in ((-.105, .385, .545), (.115, .475, .535)): carve(k, PLAIN, lambda P: melt(seg(P, (-.08, .575, z * .9), (kx, ky, z), .110, .088), seg(P, (kx, ky, z), (kx - .005, .33, z), .086, .080), s=.03) + .010 * f3(P, 13), (-.3, .28, z - .17), (kx + .16, .74, z + .17), .012)
    # the coat: a heavy bell, creased at the elbow and lap, skirts hanging off the chair
    def body(P):
        d = melt(seg(P, (-.16, .56, 0), (-.13, .98, 0), .195, .150), egg(P, (-.17, .74, 0), (.215, .27, .225)), egg(P, (-.02, .60, 0), (.24, .125, .235)), seg(P, (-.105, 1.00, -.11), (-.105, 1.00, .11), .092), seg(P, (-.09, 1.02, 0), (-.06, 1.13, 0), .095, .075), s=.09)
        d = melt(d, seg(P, (-.20, .56, -.12), (-.27, .30, -.13), .13, .10), seg(P, (-.20, .56, .12), (-.25, .27, .15), .13, .11), seg(P, (.05, .58, .15), (.30, .56, .20), .105, .060), s=.08)
        cr = np.sin(P[..., 1] * 46 + P[..., 0] * 22 + 5 * f3(P, 4)) * .006 * np.clip(1 - np.abs(P[..., 1] - .70) / .22, 0, 1); return np.maximum(d + cr + .014 * f3(P, 7), .262 + .03 * np.sin(P[..., 2] * 21 + 1) + .02 * np.sin(P[..., 0] * 30) - P[..., 1])
    ct = lambda P, N: (1 + .45 * f3(P, 8)) * (1 + .35 * nst(.35, .9, N[:, 1])) * (1 - .35 * nst(.42, .28, P[:, 1])); k.c = coat; carve(k, PLAIN, body, (-.50, .14, -.34), (.40, 1.24, .34), .0135, ct)
    k.c = coat.mul(.80); carve(k, PLAIN, lambda P: melt(egg(P, (-.145, 1.115, 0), (.125, .070, .135), .5), egg(P, (-.05, 1.09, 0), (.10, .045, .12), -.4), s=.05) + .012 * f3(P, 11), (-.32, .98, -.18), (.10, 1.24, .18), .011, ct)
    # near arm down to the notebook, far arm up to her brow
    sl = lambda P, a, b, c, r: melt(seg(P, a, b, r, r * .86), seg(P, b, c, r * .86, r * .70), s=.035) + .007 * np.sin(np.linalg.norm(P - np.array(b), axis=-1) * 75) * np.exp(-np.linalg.norm(P - np.array(b), axis=-1) * 9) + .010 * f3(P, 10)
    k.c = coat.mul(1.08); carve(k, PLAIN, lambda P: sl(P, (-.12, 1.00, .175), (.00, .755, .265), (.225, .735, .185), .086), (-.26, .60, .04), (.32, 1.12, .40), .011, ct)
    k.c = coat.mul(.92); carve(k, PLAIN, lambda P: sl(P, (-.09, 1.00, -.165), (.185, 1.065, -.215), (.125, 1.285, -.115), .080), (-.2, .88, -.34), (.31, 1.36, .0), .011, ct)
    k.c = skin; carve(k, PLAIN, lambda P: melt(egg(P, (.265, .752, .165), (.045, .030, .036)), seg(P, (.285, .765, .185), (.325, .748, .180), .013), seg(P, (.280, .772, .150), (.320, .790, .150), .012), s=.02), (.19, .69, .10), (.36, .82, .23), .007); k.c = skin.mul(.96)
    carve(k, PLAIN, lambda P: melt(egg(P, (.112, 1.345, -.085), (.030, .050, .030), .5), *[seg(P, (.105 - .008 * q, 1.375, -.085 + .020 * q), (.062 - .010 * q, 1.412 + .004 * q, -.055 + .024 * q), .0115) for q in range(4)], seg(P, (.118, 1.345, -.075), (.135, 1.385, -.060), .011), s=.012), (.0, 1.27, -.15), (.18, 1.45, .06), .0065)
    # notebook and pencil
    q = lambda a, b, o=0.: (.300 + a, .690 + .28 * a + o, .150 + b)
    k.c = v(.36, .070, .050); k.lattice(PLAIN, [[q(-.115, -.10), q(.115, -.10)], [q(-.115, .10), q(.115, .10)]]); k.c = v(.86, .80, .66)
    for s in (-1, 1): u = np.linspace(0, 1, 9); k.lattice(PLAIN, np.array([[q(.108 * s * t, b, .008 + .016 * math.sin(t * PI) ** .7) for t in u] for b in (-.092, .092)]))
    k.c = v(.30, .30, .33)
    for r in range(5): k.ln(PLAIN, T(q(-.095, -.07 + .03 * r, .024)), T(q(-.03, -.07 + .03 * r, .026)), .0016)
    k.c = v(.80, .50, .08); k.ln(PLAIN, V(.292, .742, .165), V(.318, .865, .205), .0052)
    # head tipped back: brow, nose, cheek, chin, the ear, glasses; white hair escaping
    def head(P):
        d = melt(egg(P, (-.030, 1.300, 0), (.098, .112, .084), .25), egg(P, (.022, 1.262, 0), (.060, .072, .062), .2), s=.04); d = melt(d, egg(P, (.050, 1.226, 0), (.026, .022, .028)), egg(P, (.040, 1.285, .050), (.026, .026, .022)), egg(P, (.040, 1.285, -.050), (.026, .026, .022)), egg(P, (.060, 1.328, 0), (.020, .014, .055)), s=.025)
        d = melt(d, seg(P, (.066, 1.322, 0), (.102, 1.288, 0), .009, .0165), egg(P, (.086, 1.281, 0), (.018, .011, .021)), s=.016); d = melt(d, seg(P, (-.05, 1.22, 0), (-.08, 1.12, 0), .056), s=.03); lips = egg(P, (.076, 1.250, 0), (.014, .006, .020)); return np.maximum(melt(d, lips, s=.008), -egg(P, (.082, 1.257, 0), (.012, .0022, .024)))
    k.c = skin; carve(k, PLAIN, head, (-.16, 1.10, -.11), (.14, 1.43, .11), .0062, lambda P, N: np.clip(1 + .22 * f3(P, 22), .6, 1.3)[:, None] * (1 + np.exp(-((P[:, 0] - .085) ** 2 + (P[:, 1] - 1.285) ** 2) / .0011)[:, None] * np.array((.22, -.18, -.22)) + np.exp(-((P[:, 0] - .045) ** 2 + (P[:, 1] - 1.283) ** 2) / .0009)[:, None] * np.array((.16, -.14, -.16))))
    k.c = v(.05, .04, .04); k.el(PLAIN, .0665, 1.313, .034, .008, .007, .009); k.c = v(.10, .09, .09); a = np.linspace(0, math.tau, 20); k._sweep(METAL, np.stack([.080 - .012 * np.abs(np.cos(a)), 1.311 + .023 * np.sin(a), .038 + .024 * np.cos(a)], 1), .0026, 5, False); k.ln(METAL, V(.070, 1.318, .062), V(-.045, 1.325, .088), .0026)
    k.c = skin.mul(.9); k.el(PLAIN, -.045, 1.298, .083, .020, .028, .010)
    for q in range(90): b = k.rr(-1, 1); k.c = v(.78, .76, .72).mul(k.rr(.6, 1.05)); k.blade(CLOTH, V(-.055 + .045 * b, k.rr(1.262, 1.35), .080 - .02 * abs(b)), V(-.9 - k.r(), k.rr(-1.0, .35), k.rr(-.1, .5)), k.rr(.05, .135), .0042, k.rr(.3, 1.2), k.rr(-.6, .6))
    # hat: ribbed knit, turned brim, a bobble that has seen things
    rib = lambda P: .0032 * np.sin(np.arctan2(P[..., 2], P[..., 0] + .045) * 34); hx, hy = -.042, 1.352; k.c = wool
    carve(k, PLAIN, lambda P: np.maximum(egg(P, (hx - .008, hy + .012, 0), (.112, .118, .101), .28), -(P[..., 1] - (hy - .008) - .28 * (P[..., 0] - hx))) + rib(P) + .006 * f3(P, 14), (hx - .15, hy - .06, -.13), (hx + .14, hy + .16, .13), .0072, lambda P, N: 1 + .5 * f3(P, 26, 2))
    k.c = wool.mul(1.12); carve(k, PLAIN, lambda P: np.maximum(np.abs(egg(P, (hx, hy + .004, 0), (.119, .112, .108), .28)) - .013, np.abs(P[..., 1] - (hy + .010) - .28 * (P[..., 0] - hx)) - .026) + rib(P) * 1.4, (hx - .16, hy - .08, -.14), (hx + .15, hy + .10, .14), .0072, lambda P, N: 1 + .4 * f3(P, 26, 2))
    k.c = v(.80, .68, .50); carve(k, PLAIN, lambda P: egg(P, (hx - .046, hy + .142, 0), (.040, .040, .040)) + .012 * f3(P, 40, 2), (hx - .12, hy + .08, -.07), (hx + .03, hy + .21, .07), .0065)
    for q in range(60): d = np.array((k.rr(-1, 1), k.rr(-1, 1), k.rr(-1, 1))); d = d / np.linalg.norm(d); k.c = v(.80, .68, .50).mul(k.rr(.6, 1.1)); k.blade(CLOTH, V(hx - .046 + .034 * d[0], hy + .142 + .034 * d[1], .034 * d[2]), V(*d), .020, .004, .2, 0.)
    # scarf: two turns, one tail over the back and out on the wind
    k.c = scarf; carve(k, PLAIN, lambda P: melt(np.abs(np.hypot(P[..., 0] + .070, P[..., 2]) - .088) * .8 + np.abs(P[..., 1] - 1.158 - .18 * (P[..., 0] + .07)) * .62 - .034, np.abs(np.hypot(P[..., 0] + .055, P[..., 2]) - .076) * .8 + np.abs(P[..., 1] - 1.196 - .25 * (P[..., 0] + .055)) * .62 - .027, s=.012) + .008 * f3(P, 16), (-.22, 1.07, -.16), (.09, 1.28, .16), .0082, lambda P, N: 1 + .5 * np.sin(P[:, 0] * 90 + P[:, 1] * 60) * .3 + .4 * f3(P, 20, 2))
    u, w = np.meshgrid(np.linspace(0, 1, 30), np.linspace(-1, 1, 7)); fl = .06 * np.sin(u * 8.5) * u; Q = np.stack([-.13 - .47 * u, 1.165 + .05 * np.sin(u * 3) - .02 * u + w * .046 * (1 + .2 * np.sin(u * 11)) + fl, .085 + .06 * u + .05 * np.sin(u * 9 + w) * u], -1); k.c = scarf; k.lattice(CLOTH, Q, tone=1 + .28 * np.sign(np.sin(u * 34)) * (u > .5) + .3 * nfbm(u * 9, w * 2, 0, 2))
    for q in range(16): w0 = -1 + 2 * q / 15; k.shade(scarf, .2); e = Q[int(round((w0 + 1) * 3)), -1]; k.ln(CLOTH, V(*e), V(e[0] - .055, e[1] + k.rr(-.03, .012), e[2] + k.rr(-.02, .02)), .0035)
    # thermos, cup with steam-warm lid, canvas satchel with a second notebook
    k.c = v(.085, .215, .165); k.turn(METAL, [pf(0, 0), pf(.045, 0), pf(.049, .015), pf(.049, .20), pf(.038, .225), pf(0, .225)], .74, 0, .10, 22); k.c = v(.55, .52, .47); k.turn(METAL, [pf(.050, .0), pf(.051, .0), pf(.051, .02), pf(.050, .02)], .74, .02, .10, 22); k.turn(METAL, [pf(0, 0), pf(.034, 0), pf(.037, .055), pf(0, .058)], .74, .225, .10, 22); k.turn(METAL, [pf(0, 0), pf(.028, 0), pf(.038, .052), pf(.033, .052), pf(.025, .01), pf(0, .01)], .86, 0, .20, 22)
    bag = v(.36, .265, .150); k.c = bag; carve(k, PLAIN, lambda P: melt(brick(P, (-.60, .125, .10), (.165, .115, .070), .045), egg(P, (-.60, .06, .10), (.19, .07, .095)), s=.05) + .013 * f3(P, 9), (-.84, -.01, -.03), (-.37, .30, .24), .011, lambda P, N: 1 + .5 * f3(P, 10)); k.c = bag.mul(.8); carve(k, PLAIN, lambda P: brick(P, (-.60, .185, .125), (.172, .066, .064), .03) + .008 * f3(P, 12), (-.82, .08, .02), (-.39, .28, .22), .011)
    k.c = v(.20, .115, .06); k.path(PLAIN, [V(-.76, .22, .10), V(-.79, .10, .22), V(-.62, .012, .27), V(-.42, .015, .24)], [.011] * 4, 7); k.c = v(.62, .52, .22); k.bx(METAL, -.62, .115, .188, -.585, .145, .197)
    k.c = v(.75, .70, .58); B(k, PLAIN, (-.55, .20, .08), (-.52, .32, .07), Z, .055, .010, 0); k.c = v(.11, .19, .33); B(k, PLAIN, (-.565, .20, .08), (-.535, .325, .07), Z, .060, .006, 0)
def fit(names):
    import kit
    path = os.path.join(kit.HERE, 'bake.tsv'); rows = [l.rstrip('\n').split('\t') for l in open(path) if l.strip()]
    for r in rows:
        if int(r[0]) not in CARDS or (names and r[1] not in names) or r[1] == 'sails': continue
        k = kit.new(int(r[0]), [0, 0, 1, 1]); P = np.concatenate([a[0] for a in k.arrays().values()]); lo, hi = P.min(0), P.max(0); f = [lo[0] - .06, max(lo[1] - .04, -.95), hi[0] + .06, hi[1] + .06]
        if r[1] in ('pier_b', 'pier_end'): f[0] = 0.
        if r[1] in ('pier', 'pier_b'): f[2] = 10.
        r[2] = ','.join(f'{q:.2f}'.rstrip('0').rstrip('.') for q in f); print(r[1], r[2], len(P))
    open(path + '.new', 'w').write('\n'.join('\t'.join(r) for r in rows) + '\n'); os.replace(path + '.new', path)
if __name__ == '__main__': sys.modules['made'] = sys.modules['__main__']
for _m in ('made_b', 'made_c'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), _m + '.py')): __import__(_m)
if __name__ == '__main__': fit(sys.argv[2:])
