#!/usr/bin/env python3
"""Stand the city up along 230 units of river. Writes Resources/Acts/city.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '../../unity/Assets/Resources/Acts/city.json'); L = []; miss = []
def put(card, x, y, z, k=1., **o):
    """x: where the middle of the card stands, y: where its model zero stands, k: scale."""
    p = os.path.join(H, 'info', card + '.json')
    if not os.path.exists(p): miss.append(card); return
    i = json.load(open(p)); d = dict(card='city/' + card, x=round(x, 2), y=round(y + i['y'] * k, 3), z=z, w=round(i['w'] * k, 3), flip=False, sway=0, shadow=True, glow=1, tint='#ffffff', repeat=0, gap=0, jitter=0, tag=''); d.update(o); L.append(d)
S = 3.0     # street level behind the river wall
# the near bank: a roof with its tanks and pots, dark and close
for x, z in ((6, -5.5), (128, -5.5), (223, -5.)): put('clutter', x, -1.6, z, 1.0, glow=.7, flip=x == 128)
for x, z, k in ((70, -4.6, 1.), (141, -5.2, 1.1), (199, -4.6, .95)): put('tankf', x, -1.9, z, k, glow=.7, flip=x == 141)
# bridges and the shipyard goliath: things to fly through
put('bridge', 44, 0, 2.5); put('gantry', 113, .55, 3.5); put('susp', 172, 0, 2.5)
put('bargea', 21, 0, 6.5, tag='boat', shadow=False); put('bargeb', 78, 0, 7., tag='boat', shadow=False); put('bargea', 133, 0, 6.5, 1.05, tag='boat', flip=True, tint='#e6d8d0', shadow=False); put('bargeb', 199, 0, 7., .95, tag='boat', flip=True, tint='#d8dce8', shadow=False); put('bargea', 222, 0, 6., .9, tag='boat', shadow=False)
put('wall', -22, 0, 10.5, repeat=10, gap=-.1, shadow=False)
# the front row
put('hotel', .5, S, 13.); put('scope', 2.2, S + 19.5, 13.06, .95, shadow=False); put('maud', .3, S + 19.5, 13.04, 1.08, tag='maud', shadow=False); put('warehouse', 43.5, S, 14.); put('glassb', 19.3, S, 21., flip=True); put('theatre', 87.6, S, 14.5); put('glassa', 106, S, 24.); put('flats', 126.5, S, 17.); put('glassb', 147, S, 20.); put('station', 171, S, 15.); put('deco', 197, S, 18.); put('warehouse', 223, S, 14., flip=True, tint='#e8d8d4'); put('flats', -25, S, 18., .95, flip=True, tint='#d8dcea')
# the street behind, through the gaps
put('deco', 60, S, 36., .95, tint='#dcdcec'); put('glassa', 34, S, 36., .92, flip=True, tint='#e0e4f0'); put('crane', 78, S, 34., 1.05); put('power', 150, S, 50., 1.1); put('crane', 137, S, 40., 1.0, flip=True); put('glassa', 214, S, 34., 1.0, flip=True, tint='#e4e0ea'); put('crane', 184, S, 38., .95); put('power', 246, S, 52., 1.1, flip=True); put('flats', 106, S, 44., 1.05, flip=True, tint='#dcdce8'); put('hotel', 233, S, 32., 1.05, tint='#dcd8e4'); put('theatre', 2, S, 44., .001) if False else None
# the railway: brick arches right across the town, and the last train
put('viaduct', -40, S + 1.2, 58., 1.15, repeat=11, gap=-.15, shadow=False); put('train', 30, S + 1.2 + 9.7, 58.6, 1.15, tag='train', shadow=False)
# ten thousand windows, three deep, two streets to a depth so no roofline comes round twice
for c, x, z, k, n, g, t in (('sky1a', -58, 82, 1., 3, 60., '#e4e4f4'), ('sky1b', 14, 88, 1., 3, 66., '#dcdcf0'), ('sky2a', -90, 140, 1.12, 3, 84., '#d4d8f0'), ('sky2b', 10, 150, 1.2, 3, 98., '#ccd2ee'), ('sky3', -130, 235, 1.35, 3, -8., '#c4ccec'), ('sky3', -40, 300, 1.7, 3, -6., '#b8c2e8')): put(c, x, 0, z, k, repeat=n, gap=g, tint=t, shadow=False, jitter=2, glow=1.15)
A = [(44, 8, 9, 7, 'bridge'), (112, 13, 6, 8, 'gantry'), (172, 9, 9, 8, 'bridge')]
LP = [(24, 7, 8, 7, 0), (33, 11, 10, 7, 0), (42, 6, 6, 7, 0), (51, 13, 12, 7, 0), (66, 8, 8, 7, 1), (75, 14, 12, 7, 1), (84, 7, 6, 7, 1), (93, 12, 10, 7, 1), (108, 20, 14, 8, 2), (116, 12, 10, 8, 2), (124, 26, 16, 8, 2), (132, 16, 10, 8, 2), (147, 9, 8, 8, 3), (156, 17, 12, 8, 3), (165, 10, 8, 8, 3), (174, 20, 14, 8, 3), (190, 14, 10, 8, 4), (200, 26, 12, 10, 4), (210, 15, 10, 8, 4)]
G = [dict(tex='city/embank', x0=-30, x1=262, z0=10.7, z1=76, y=S, tile=6, edge=.4, wet=.9), dict(tex='city/gravel', x0=-3, x1=17, z0=-9, z1=-4.2, y=-.9, tile=4, edge=.5, wet=.55), dict(tex='city/gravel', x0=119, x1=150, z0=-9, z1=-4.2, y=-.9, tile=4, edge=.5, wet=.55), dict(tex='city/embank', x0=60, x1=84, z0=-9, z1=-4., y=-.9, tile=6, edge=.8, wet=.85), dict(tex='city/embank', x0=190, x1=233, z0=-9, z1=-4., y=-.9, tile=6, edge=.8, wet=.85)]
d = dict(act='city', layers=L, grounds=[g for g in G if os.path.exists(os.path.join(H, '../../unity/Assets/Resources/Cards', g['tex'] + '_col.png'))], arches=[dict(x=a, y=b, hw=c, hh=e, tag=t) for a, b, c, e, t in A], lamps=[dict(x=a, y=b, z=c, r=e, warm=0 if q in (2,) else 1, tag=f'd{q}') for a, b, c, e, q in LP])
json.dump(d, open(OUT, 'w'), indent=1); print(len(L), 'layers; missing', sorted(set(miss)))
