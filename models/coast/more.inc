
// ------------------------------------------------------------------ the old pier head and the wreck you can fly through
priv fn sweepw(mut k: Kit, m: u64, pts: [bloodshot.V3], r0: f32, r1: f32, flat: f32, salt: u64) {
    let ks = Vec.with_capacity<bloodshot.Sweep3D>(pts.len); for i in 0..pts.len { let t = i.to_f32() / (pts.len.to_f32() - 1.0); let r = mixf(r0, r1, t) * (1.0 + 0.09 * sr(i * 3 + salt)); ks.push(sec(pts[i], r, r * flat)) }
    k.sw(m, ks.view_of(), v(0.0, 0.0, 1.0), 9, 6)
}
/// What is left of the West Pier: iron legs, one clear span, a kiosk nobody can reach.
priv fn pier(mut k: Kit) {
    let deck = 9.6f32; let rust = v(0.215, 0.105, 0.060); let iron = v(0.085, 0.115, 0.125)
    let tide = |c: bloodshot.V3, y: f32| mixv(mixv(c, v(0.10, 0.125, 0.045), 0.9 * sst(2.2, 0.8, y)), v(0.035, 0.045, 0.040), sst(0.9, -0.2, y))
    k.vary = 0.35
    let xs = [-10.6f32, -7.9, -4.7, 4.7, 7.9, 10.4]
    for i in 0..6u64 { for z in [1.6f32, -1.6] {
        let x = xs[i]; let l = 0.16 * sr(i * 3 + 2) + (if i == 5 { 0.55 } else { 0.0 }); let f = if z > 0.0 { 1.0f32 } else { 0.55 }; let top = if i == 5 { 7.2f32 } else { deck - 0.4 }
        for q in 0..9u64 { let a = q.to_f32() / 9.0; let b = (q.to_f32() + 1.02) / 9.0; let ya = mixf(-0.8, top, a); let yb = mixf(-0.8, top, b); k.inkv(tide(mixv(iron, rust, 0.35 + 0.6 * rnd(i * 10 + q)), 0.5 * (ya + yb)).mul(f)); k.tb(METAL, v(x + l * a, ya, z), v(x + l * b, yb, z), 0.19, 0.19) }
        for y in [2.6f32, 5.6, 8.4] { if y < top { k.inkv(iron.mul(f)); k.tb(METAL, v(x + l * y / 9.0, y - 0.10, z), v(x + l * y / 9.0, y + 0.10, z), 0.27, 0.27) } }
    } }
    // bracing in the side bays only
    for q in [(0u64, 1u64), (1, 2), (3, 4)] { for z in [1.7f32, -1.5] { let f = if z > 0.0 { 1.0f32 } else { 0.55 }; let a = xs[q.0]; let b = xs[q.1]
        for y in [2.6f32, 5.6] { k.inkv(mixv(iron, rust, 0.4).mul(f)); k.tb(METAL, v(a, y, z), v(b, y, z), 0.085, 0.085); if !(q.0 == 3 && y > 5.0 && z > 0.0) { k.ln(METAL, v(a, y, z), v(b, y + 2.9, z), 0.045) }; k.ln(METAL, v(a, y + 2.9, z), v(b, y, z), 0.045); k.ring(METAL, 0.5 * (a + b), y + 1.45, z, 0.20, 0.035) } } }
    // the arch: cast ribs with drop scrolls, over the clear span
    for z in [1.7f32, -1.5] { let f = if z > 0.0 { 1.0f32 } else { 0.55 }
        for r in 0..2u64 { let pts = Vec.with_capacity<bloodshot.V3>(20); for i in 0..19u64 { let a = PI * i.to_f32() / 18.0; pts.push(v((4.55 - 0.42 * r.to_f32()) * cosf(a) * 1.0, 6.3 + (2.95 - 0.42 * r.to_f32()) * powf(sinf(a), 0.8), z)) }; k.inkv(mixv(iron, rust, 0.3).mul(f)); sweepw(mut k, METAL, pts.view_of(), 0.085, 0.085, 1.2, r) }
        for i in 1..18u64 { let a = PI * i.to_f32() / 18.0; let c = cosf(a); let s = powf(sinf(a), 0.8); k.ln(METAL, v(4.55 * c, 6.3 + 2.95 * s, z), v(4.13 * c, 6.3 + 2.53 * s, z), 0.03); k.ln(METAL, v(4.55 * c, 6.3 + 2.95 * s, z), v(4.55 * c, deck - 0.4, z), 0.035) }
        for s in [-1.0f32, 1.0] { k.ring(METAL, s * 4.0, 8.75, z, 0.32, 0.04); k.ring(METAL, s * 3.35, 9.0, z, 0.16, 0.03) }
    }
    // girders, planking with gaps, the broken end
    for z in [1.7f32, -1.5] { k.inkv(mixv(iron, rust, 0.5)); k.st(METAL, v(-11.4, deck - 0.36, z), v(8.6, deck - 0.36, z), 0.09, 0.15); k.st(METAL, v(8.6, deck - 0.36, z), v(10.9, deck - 1.5, z), 0.08, 0.12) }
    for j in 0..84u64 { let x = -11.5 + 0.245 * j.to_f32(); if x > 8.8 { continue }; if rnd(j + 5) < 0.10 && ab(x + 7.0) > 2.2 { continue }; let g = 0.75 + 0.5 * rnd(j + 200); k.ink(0.22 * g, 0.195 * g, 0.16 * g); k.bb(SOLID, x, deck - 0.2 + 0.03 * sr(j + 300), -2.1, x + 0.225, deck - 0.07 + 0.03 * sr(j + 300), 2.2 + 0.18 * rnd(j + 400), 0.012) }
    for j in 0..5u64 { k.ink(0.20, 0.175, 0.14); let x = 8.8 + 0.35 * j.to_f32(); k.st(SOLID, v(x, deck - 0.2 - 0.36 * j.to_f32(), 2.1), v(x + 0.1 + 0.3 * sr(j), deck - 0.95 - 0.5 * j.to_f32(), 1.5), 0.10, 0.04) }
    // rail and seat back, half gone
    for j in 0..17u64 { let x = -11.2 + 1.2 * j.to_f32(); if j == 9 || j == 10 { continue }; k.inkv(mixv(v(0.40, 0.42, 0.38), rust, 0.35 + 0.5 * rnd(j))); let l = 0.12 * sr(j + 60); k.tb(METAL, v(x, deck - 0.1, 2.05), v(x + l, deck + 1.05, 2.05), 0.045, 0.035); k.el(METAL, x + l, deck + 1.10, 2.05, 0.06, 0.06, 0.06); if j < 16 && j != 8 && rnd(j + 80) > 0.14 { k.ln(METAL, v(x + l, deck + 1.0, 2.05), v(x + 1.2 + 0.12 * sr(j + 61), deck + 1.0, 2.05), 0.03); k.ln(METAL, v(x + l * 0.5, deck + 0.52, 2.05), v(x + 1.2, deck + 0.52, 2.05), 0.024); let c = x + 0.6; k.ring(METAL, c, deck + 0.76, 2.05, 0.17, 0.022) } }
    // kiosk: eight sides, an onion of lead with ribs, one window still whole
    let kx = -7.0f32; let cream = v(0.56, 0.53, 0.45); k.vary = 0.25
    k.at(kx, 0.0, 0.0, 0.3927); k.inkv(cream); k.turn(SMOOTH, [pf(0.0, deck), pf(1.72, deck), pf(1.72, deck + 0.75), pf(1.62, deck + 0.80), pf(1.62, deck + 2.35), pf(1.80, deck + 2.42), pf(1.80, deck + 2.62), pf(0.0, deck + 2.62)], 0.0, 0.0, 0.0, 8)
    k.home(); for j in 0..4u64 { let w = 1.20f32; let a = -1.178 + 0.7854 * j.to_f32(); let c = v(kx + 1.57 * sinf(a), deck + 0.95, 1.57 * cosf(a)); k.at(c.x, c.y, c.z, a); if j == 1 { k.ink(0.10, 0.16, 0.17); k.bx(GLASS, -w * 0.40, 0.0, -0.05, w * 0.40, 1.25, 0.03) } else { k.ink(0.022, 0.024, 0.030); k.bx(SOLID, -w * 0.40, 0.0, -0.05, w * 0.40, 1.25, 0.03) }; k.inkv(cream.mul(0.9)); k.bb(SMOOTH, -0.025, 0.0, 0.0, 0.025, 1.25, 0.06, 0.006); k.bb(SMOOTH, -w * 0.40, 0.78, 0.0, w * 0.40, 0.83, 0.06, 0.006); if j == 2 { k.ink(0.24, 0.19, 0.13); k.st(SOLID, v(-0.55, 0.2, 0.07), v(0.55, 0.95, 0.07), 0.02, 0.11) }; k.home() }
    k.ink(0.20, 0.265, 0.25); k.at(kx, 0.0, 0.0, 0.3927); k.turn(METAL, [pf(1.95, deck + 2.58), pf(1.90, deck + 2.68), pf(1.42, deck + 2.95), pf(1.28, deck + 3.25), pf(1.34, deck + 3.65), pf(1.18, deck + 4.10), pf(0.74, deck + 4.50), pf(0.30, deck + 4.80), pf(0.13, deck + 5.10), pf(0.0, deck + 5.15)], 0.0, 0.0, 0.0, 16); k.home()
    k.ink(0.40, 0.29, 0.12); k.turn(METAL, [pf(0.10, deck + 5.05), pf(0.15, deck + 5.22), pf(0.05, deck + 5.35), pf(0.03, deck + 6.05), pf(0.0, deck + 6.1)], kx, 0.0, 0.0, 12)
    // lamp standard at the edge of the gap; it still works, nobody knows who pays
    k.inkv(iron); k.tb(METAL, v(6.6, deck - 0.1, 1.9), v(6.72, deck + 3.4, 1.9), 0.075, 0.05); k.ink(1.0, 0.72, 0.36); k.el(LIT, 6.72, deck + 3.62, 1.9, 0.19, 0.23, 0.19); k.inkv(iron); k.tb(METAL, v(6.72, deck + 3.82, 1.9), v(6.72, deck + 4.02, 1.9), 0.20, 0.03); k.st(METAL, v(6.42, deck + 3.1, 1.9), v(7.02, deck + 3.1, 1.9), 0.02, 0.02)
    // weed, mussels, cables hanging
    for j in 0..2600u64 { let i = (rnd(j * 7) * 6.0).to_u64(); let x = xs[i] + 0.21 * sr(j * 7 + 1); let y = -0.2 + 2.1 * powf(rnd(j * 7 + 2), 1.5); let g = 0.6 + 0.8 * rnd(j * 7 + 3); k.blade(LEAF, v(x, y, 1.78), -0.2 - 0.42 * rnd(j * 7 + 4), 0.06, 0.3 * sr(j * 7 + 5), 0.2, v(0.10 * g, 0.115 * g, 0.026 * g)) }
    k.ink(0.04, 0.04, 0.045); k.cb(METAL, v(-3.0, deck - 0.4, 1.9), v(3.4, deck - 0.4, 1.9), 0.7, 0.022); k.ln(METAL, v(9.6, deck - 1.0, 1.8), v(9.9, 4.2, 1.8), 0.02)
}
/// The Harriet Lane, bow on: six frames of her, and one deck beam that never let go.
priv fn wreckarch(mut k: Kit) {
    k.vary = 0.34
    let col = |y: f32, g: f32| mixv(mixv(v(0.040 * g, 0.046 * g, 0.034 * g), v(0.095 * g, 0.105 * g, 0.040 * g), sst(0.2, 1.4, y)), v(0.205 * g, 0.180 * g, 0.150 * g), sst(1.4, 3.6, y))
    let shape = |t: f32, w: f32, h: f32| v(w * (0.50 + 0.62 * powf(sinf(t * 2.35 + 0.18), 0.9)), -1.0 + h * powf(t, 0.92), 0.0)
    for f in [5u64, 4, 3, 2, 1, 0] { for s in [-1.0f32, 1.0] {
        let z = -1.7 * f.to_f32(); let w = 5.0 - 0.10 * f.to_f32(); let lean = 0.42 * f.to_f32() * (if s > 0.0 { 1.25 } else { 0.95 }) * s; let h = (12.4 - 0.75 * f.to_f32()) * (0.80 + 0.24 * rnd(f * 5 + (s + 2.0).to_u64())); if f == 0 { h = if s < 0.0 { 13.0 } else { 12.2 } }
        for seg in 0..6u64 { let pts = Vec.with_capacity<bloodshot.V3>(6); let ym = 0.0f32; for i in 0..5u64 { let t = (seg.to_f32() + i.to_f32() / 4.0 * 1.03) / 6.0; let q = shape(t, w, h); ym = q.y; pts.push(v(s * q.x + lean * (0.4 + 0.6 * t) + 0.07 * sr(f * 100 + seg * 10 + i), q.y, z)) }; k.inkv(col(ym, (1.05 - 0.10 * f.to_f32()) * (0.8 + 0.35 * rnd(f * 31 + seg)))); let r = 0.36 - 0.030 * seg.to_f32(); sweepw(mut k, SOLID, pts.view_of(), r, r - 0.030, 0.75, f * 97 + seg * 7 + 5000) }
    } }
    // the beam, the hanging knees, planks that held on
    k.inkv(col(9.0, 1.05)); sweepw(mut k, SOLID, [v(-4.75, 10.75, 0.1), v(-2.4, 11.05, 0.1), v(0.2, 11.2, 0.1), v(2.6, 11.0, 0.1), v(4.9, 10.5, 0.1)], 0.30, 0.27, 0.85, 91u64)
    for s in [-1.0f32, 1.0] { k.inkv(col(9.0, 0.9)); sweepw(mut k, SOLID, [v(s * 5.2, 8.6, 0.15), v(s * 4.75, 9.6, 0.15), v(s * 3.9, 10.45, 0.15), v(s * 2.9, 10.95, 0.15)], 0.22, 0.12, 0.8, 93u64) }
    for q in [(1.6f32, 0u64, 4u64, 1.0f32), (2.35, 0, 2, 1.0), (3.1, 1, 5, 1.0), (4.4, 0, 1, 1.0), (1.5, 0, 5, -1.0), (2.2, 1, 3, -1.0), (3.9, 0, 3, -1.0), (5.3, 0, 2, -1.0), (6.9, 0, 1, -1.0)] {
        let t = powf((q.0 + 1.0) / 12.4, 1.087); let pts = Vec.with_capacity<bloodshot.V3>(8); for i in 0..6u64 { let f = mixf(q.1.to_f32() - 0.3, q.2.to_f32() + 0.2, i.to_f32() / 5.0); let a = shape(t, 5.0 - 0.10 * f, 12.4 - 0.75 * f); pts.push(v(q.3 * (a.x + 0.30) + 0.42 * f * (if q.3 > 0.0 { 1.25 } else { 0.95 }) * q.3 * (0.4 + 0.6 * t), a.y + 0.12 * f, -1.7 * f)) }
        k.inkv(col(q.0, 0.8 + 0.3 * rnd((q.0 * 40.0).to_u64()))); let ks = Vec.with_capacity<bloodshot.Sweep3D>(8); for p in pts { ks.push(sec(p, 0.10, 0.30)) }; k.sw(SOLID, ks.view_of(), v(1.0, 0.0, 0.0), 8, 4)
    }
    // iron bolts, chain, weed skirts
    for j in 0..60u64 { let t = 0.12 + 0.8 * rnd(j * 3); let s = if j % 2 == 0 { 1.0f32 } else { -1.0 }; let q = shape(t, 5.0, 12.4); k.ink(0.24, 0.095, 0.04); k.el(METAL, s * q.x + 0.1 * sr(j), q.y, 0.26, 0.055, 0.055, 0.04) }
    for j in 0..38u64 { let y = 10.7 - 0.12 * j.to_f32(); k.ink(0.19, 0.085, 0.045); let x = 2.2 + 0.02 * j.to_f32() * sinf(j.to_f32() * 0.2); if j < 26 { if j % 2 == 0 { k.el(METAL, x, y, 0.3, 0.045, 0.085, 0.018) } else { k.el(METAL, x, y, 0.3, 0.018, 0.085, 0.045) } } }
    for j in 0..3400u64 { let f = (rnd(j * 7) * 6.0).to_u64(); let s = if rnd(j * 7 + 6) > 0.5 { 1.0f32 } else { -1.0 }; let y = 0.1 + 3.0 * powf(rnd(j * 7 + 2), 1.7); let t = powf((y + 1.0) / 12.4, 1.087); let q = shape(t, 5.0 - 0.10 * f.to_f32(), 12.4 - 0.75 * f.to_f32()); let g = 0.55 + 0.8 * rnd(j * 7 + 3); k.blade(LEAF, v(s * q.x + 0.42 * f.to_f32() * s * (0.4 + 0.6 * t) + 0.32 * sr(j * 7 + 1), y, -1.7 * f.to_f32() + 0.32), -0.22 - 0.55 * rnd(j * 7 + 4), 0.06, 0.3 * sr(j * 7 + 5), 0.2, if rnd(j + 5) > 0.6 { v(0.17 * g, 0.125 * g, 0.022 * g) } else { v(0.075 * g, 0.11 * g, 0.026 * g) }) }
    // sand and stones heaped at her feet, a gull post
    k.sheet2(-7.8, 8.4)
    for j in 0..46u64 { let s = if j % 2 == 0 { 1.0f32 } else { -1.0 }; let x = s * (3.4 + 3.4 * rnd(j * 3 + 1)); let r = 0.12 + 0.32 * powf(rnd(j * 3 + 2), 2.0); let g = 0.8 + 0.4 * rnd(j); k.ink(0.17 * g, 0.175 * g, 0.18 * g); k.el(SOLID, x, -0.05 + 0.1 * rnd(j + 9), 1.6 + 0.6 * rnd(j + 7), r * 1.3, r * 0.8, r) }
}
priv fn Kit.sheet2(mut k: Kit, x0: f32, x1: f32) {
    let n = 120u64; let b = k.m[SOLID].positions.len()
    for i in 0..(n + 1) { let u = i.to_f32() / n.to_f32(); let x = mixf(x0, x1, u); let e = sst(0.0, 0.14, u) * sst(1.0, 0.86, u); for c in 0..3u64 { let t = c.to_f32() / 2.0; let y = -0.75 + e * (0.72 + 0.38 * sst(1.5, 5.0, ab(x)) + 0.22 * n3(x * 0.5, 2.0, 0.0) + 0.05 * n3(x * 2.4, 5.0, 0.0)) * t; let p = v(x, y, 2.8 - 1.3 * t); k.m[SOLID].vertex(p, v(0.0, 0.55, 0.83), u, t); let g = 1.0 + 0.3 * f3(x * 1.4, y * 4.0, 0.0, 3u32); let q = mixv(v(0.13, 0.115, 0.09), v(0.32, 0.275, 0.195), t); k.t[SOLID].push(bloodshot.Paint3D { tint: v(c01(q.x * g), c01(q.y * g), c01(q.z * g)), source: p }) } }
    for i in 0..n { for c in 0..2u64 { let q = b + i * 3 + c; k.m[SOLID].triangle(q, q + 3, q + 4); k.m[SOLID].triangle(q, q + 4, q + 1) } }
}
@derive(Copy)
priv struct F { kind: u64 }
impl bloodshot.SdfField for F { fn dist(_f: F, p: bloodshot.V3) -> f32 { p.length() - 0.5 } }
priv fn model(mut k: Kit, card: u32) fails { bloodshot.Error } {
    if card == 0u32 { pier(mut k) } else if card == 1u32 { wreckarch(mut k) }
    if card == 99u32 { let f = F { kind: 0 }; k.sdf(SOLID, f, v(-1.0, -1.0, -1.0), v(1.0, 1.0, 1.0), 0.1, |p, _n| p)? }
}
