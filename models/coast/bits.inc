
// ------------------------------------------------------------------ harbour, boats, plants, people, and the wheel
/// A smooth sheet over a grid, painted by place. Seen from the side that u-then-v turns anticlockwise on.
priv fn Kit.sheet(mut k: Kit, i: u64, nu: u64, nv: u64, f: (f32, f32) -> bloodshot.V3, ink: (bloodshot.V3) -> bloodshot.V3) {
    let b = k.m[i].positions.len(); let w = nv + 1; let e = 0.002f32
    for a in 0..(nu + 1) { for c in 0..w {
        let u = a.to_f32() / nu.to_f32(); let t = c.to_f32() / nv.to_f32(); let p = f(u, t)
        let n = f(mn(1.0, u + e), t).sub(f(mx(0.0, u - e), t)).cross(f(u, mn(1.0, t + e)).sub(f(u, mx(0.0, t - e)))).unit()
        k.m[i].vertex(p, if n.length() < 0.5 { v(0.0, 0.0, 1.0) } else { n }, u, t)
        let q = ink(p); let g = 1.0 + 0.22 * f3(p.x * 1.3, p.y * 1.3, p.z * 1.3, 3u32)
        k.t[i].push(bloodshot.Paint3D { tint: v(c01(q.x * g), c01(q.y * g), c01(q.z * g)), source: p })
    } }
    for a in 0..nu { for c in 0..nv { let q = b + a * w + c; k.m[i].triangle(q, q + w, q + w + 1); k.m[i].triangle(q, q + w + 1, q + 1) } }
}
priv fn mole(mut k: Kit) {
    let w = 13.2f32
    // courses of cut stone, battered back
    for r in 0..7u64 {
        let y = -0.75 + 0.62 * r.to_f32(); let x = -w - 0.7 * rnd(r + 9); let q = 0u64
        while x < w {
            let l = 1.0 + 1.1 * rnd(r * 101 + q); let x1 = mn(w, x + l); let g = 0.74 + 0.5 * rnd(r * 211 + q); let wm = sr(r * 311 + q)
            let c = v(0.29 * g * (1.0 + 0.12 * wm), 0.28 * g, 0.265 * g * (1.0 - 0.14 * wm))
            c = mixv(c, v(0.085, 0.115, 0.04), 0.9 * sst(1.35, 0.1, y + 0.5 * sr(r * 17 + q))); c = mixv(c, v(0.045, 0.05, 0.04), 0.8 * sst(0.3, -0.5, y))
            if x1 - mx(x, -w) > 0.12 { k.inkv(c); k.bb(SOLID, mx(x, -w) + 0.012, y + 0.012, -3.0, x1 - 0.012, y + 0.608, 1.9 - 0.09 * y + 0.07 * sr(r * 13 + q), 0.05) }
            x = x1; q += 1
        }
    }
    k.ink(0.035, 0.037, 0.035); k.bx(SOLID, -w, -0.8, -3.0, w, 3.5, 1.2)
    // coping, parapet at the back
    for j in 0..18u64 { let x = -w + 1.4667 * j.to_f32(); let g = 0.85 + 0.3 * rnd(j + 700); k.ink(0.40 * g, 0.385 * g, 0.35 * g); k.bb(SOLID, x + 0.01, 3.55 + 0.02 * sr(j + 720), -3.0, x + 1.455, 3.86 + 0.02 * sr(j + 720), 1.86, 0.05); if x > -6.0 { k.ink(0.33 * g, 0.32 * g, 0.295 * g); k.bb(SOLID, x + 0.01, 3.8, -3.6, x + 1.455, 4.72 + 0.03 * sr(j + 740), -2.4, 0.06) } }
    // weed hanging from the joints
    for j in 0..1500u64 { let x = -w + 2.0 * w * rnd(j * 3 + 1); let y = 1.15 * rnd(j * 3 + 2) + 0.25 * n3(x * 0.6, 0.0, 0.0); let g = 0.6 + 0.8 * rnd(j * 3); k.blade(LEAF, v(x, y, 2.0 - 0.09 * y), -0.22 - 0.35 * rnd(j + 9000), 0.045, 0.3 * sr(j + 9100), 0.1, v(0.10 * g, 0.115 * g, 0.025 * g)) }
    // ladder, rings, fenders of old tyre
    k.ink(0.17, 0.085, 0.045); for x in [4.2f32, 4.65] { k.tb(METAL, v(x, -0.4, 2.12), v(x, 4.3, 1.86), 0.035, 0.035) }; for j in 0..14u64 { k.ln(METAL, v(4.2, -0.2 + 0.3 * j.to_f32(), 2.1), v(4.65, -0.2 + 0.3 * j.to_f32(), 2.1), 0.022) }
    for x in [-8.4f32, -1.5, 8.7] { k.ink(0.04, 0.042, 0.045); k.ring(SOLID, x, 2.0, 1.98, 0.36, 0.13); k.ink(0.30, 0.25, 0.17); k.ln(SOLID, v(x, 2.3, 1.98), v(x + 0.03, 3.8, 1.9), 0.022) }
    // bollards and a line between them
    for x in [-10.6f32, -3.4, 2.4, 10.8] { k.ink(0.045, 0.05, 0.058); k.turn(METAL, [pf(0.0, 3.8), pf(0.24, 3.8), pf(0.22, 3.9), pf(0.15, 4.02), pf(0.14, 4.28), pf(0.24, 4.36), pf(0.25, 4.44), pf(0.16, 4.52), pf(0.0, 4.54)], x, 0.0, 1.2, 20) }
    k.ink(0.34, 0.28, 0.18); for x in [-10.6f32, -3.4] { for r in 0..3u64 { k.at(x, 4.10 + 0.055 * r.to_f32(), 1.2, 0.0); let s = k.m[SOLID].positions.len(); k.m[SOLID].push_mesh(bloodshot.mesh_torus(0.18, 0.03, 24, 6), bloodshot.Transform3D {}); k.done(SOLID, s); k.home() } }
    k.cb(SOLID, v(-10.4, 4.14, 1.35), v(-7.8, 1.0, 3.0), 0.5, 0.032)
    // lobster pots, fish boxes, coil of rope, net heap
    for q in [(-6.9f32, 3.86f32, 0u64), (-6.05, 3.86, 1), (-6.5, 4.33, 2), (-5.2, 3.86, 3)] {
        k.ink(0.23, 0.17, 0.10); k.bb(SOLID, q.0 - 0.38, q.1, 0.7, q.0 + 0.38, q.1 + 0.05, 1.3, 0.01)
        for a in 0..5u64 { let x = q.0 - 0.36 + 0.18 * a.to_f32(); let ks = Vec.with_capacity<bloodshot.Sweep3D>(12); for b in 0..9u64 { let t = b.to_f32() / 8.0 * PI; ks.push(sec(v(x, q.1 + 0.04 + 0.40 * sinf(t), 1.0 - 0.29 * cosf(t)), 0.016, 0.016)) }; k.sw(SOLID, ks.view_of(), v(1.0, 0.0, 0.0), 5, 2) }
        k.ink(0.05, 0.16, 0.17); for a in 0..9u64 { let t = (a.to_f32() + 0.5) / 9.0 * PI; k.ln(CLOTH, v(q.0 - 0.36, q.1 + 0.04 + 0.39 * sinf(t), 1.0 - 0.28 * cosf(t)), v(q.0 + 0.36, q.1 + 0.04 + 0.39 * sinf(t), 1.0 - 0.28 * cosf(t)), 0.007) }
        for a in 0..14u64 { let x = q.0 - 0.36 + 0.055 * a.to_f32(); k.ln(CLOTH, v(x, q.1 + 0.05, 1.29), v(x + 0.05 * sr(a), q.1 + 0.42, 1.08), 0.006) }
    }
    for q in [(6.4f32, 0.0f32, 0u64), (6.45, 0.27, 1), (6.36, 0.54, 2), (7.35, 0.0, 3), (7.3, 0.27, 4)] { let c = [v(0.12, 0.26, 0.36), v(0.58, 0.32, 0.10), v(0.50, 0.50, 0.46)]; k.inkv(c[q.2 % 3]); let y = 3.86 + q.1; k.bb(SMOOTH, q.0 - 0.42, y, 0.8, q.0 + 0.42, y + 0.25, 1.4, 0.03); k.inkv(c[q.2 % 3].mul(0.4)); k.bb(SMOOTH, q.0 - 0.16, y + 0.12, 1.39, q.0 + 0.16, y + 0.18, 1.41, 0.01) }
    k.ink(0.40, 0.33, 0.20); for r in 0..5u64 { let s = k.m[SOLID].positions.len(); k.m[SOLID].push_mesh(bloodshot.mesh_torus(0.40 - 0.035 * r.to_f32(), 0.045, 30, 7), bloodshot.Transform3D.at(v(0.4 + 0.02 * sr(r), 3.90 + 0.075 * r.to_f32(), 1.1))); k.done(SOLID, s) }
    k.vary = 0.4; for j in 0..60u64 { let a = rnd(j + 60) * PI; k.inkv(if j % 5 == 0 { v(0.50, 0.24, 0.06) } else { v(0.06, 0.17, 0.155) }); let x = 9.0 + 0.8 * cosf(a) * rnd(j + 61); k.el(CLOTH, x, 3.88 + 0.36 * rnd(j + 62) * (1.0 - ab(x - 9.0) / 1.0), 1.0 + 0.3 * sr(j + 63), 0.24, 0.10, 0.16) }; k.vary = 0.18
    // the lamp at the end of the mole
    k.ink(0.055, 0.07, 0.075); k.turn(METAL, [pf(0.0, 3.85), pf(0.24, 3.85), pf(0.22, 4.05), pf(0.13, 4.2), pf(0.10, 4.8), pf(0.13, 4.86), pf(0.07, 4.95), pf(0.055, 7.0), pf(0.10, 7.05), pf(0.0, 7.1)], 12.0, 0.0, 0.4, 18)
    k.ink(0.98, 0.70, 0.34); k.turn(LIT, [pf(0.0, 7.1), pf(0.12, 7.1), pf(0.19, 7.5), pf(0.0, 7.5)], 12.0, 0.0, 0.4, 6); k.ink(0.055, 0.07, 0.075)
    k.turn(METAL, [pf(0.26, 7.48), pf(0.27, 7.54), pf(0.12, 7.72), pf(0.05, 7.78), pf(0.04, 7.92), pf(0.0, 7.96)], 12.0, 0.0, 0.4, 12); for a in 0..6u64 { let t = a.to_f32() * PI / 3.0; k.ln(METAL, v(12.0 + 0.13 * cosf(t), 7.08, 0.4 + 0.13 * sinf(t)), v(12.0 + 0.20 * cosf(t), 7.52, 0.4 + 0.20 * sinf(t)), 0.014) }
}
priv fn crane(mut k: Kit) {
    let grn = v(0.085, 0.165, 0.13); let rust = v(0.26, 0.105, 0.045); let yel = v(0.52, 0.33, 0.07)
    k.ink(0.33, 0.315, 0.285); k.turn(SOLID, [pf(0.0, -0.1), pf(1.45, -0.1), pf(1.45, 0.42), pf(1.36, 0.50), pf(0.0, 0.50)], 0.0, 0.0, 0.0, 40)
    k.inkv(rust); k.turn(METAL, [pf(1.02, 0.5), pf(1.02, 0.66), pf(0.9, 0.72), pf(0.0, 0.72)], 0.0, 0.0, 0.0, 40); for j in 0..20u64 { let a = j.to_f32() * PI / 10.0; k.el(METAL, 1.0 * cosf(a), 0.68, 1.0 * sinf(a), 0.05, 0.05, 0.05) }
    // post and side frames
    k.inkv(grn); for z in [-0.5f32, 0.5] { k.cut(METAL, [q2(-0.95, 0.72), q2(0.95, 0.72), q2(0.62, 1.5), q2(0.40, 4.5), q2(0.0, 4.75), q2(-0.35, 4.5), q2(-0.80, 1.6)], [[q2(-0.42, 1.1), q2(0.38, 1.1), q2(0.24, 1.75), q2(-0.38, 1.75)], [q2(-0.34, 2.15), q2(0.24, 2.15), q2(0.17, 3.05), q2(-0.24, 3.05)], [q2(-0.2, 3.35), q2(0.17, 3.35), q2(0.12, 4.1), q2(-0.12, 4.1)]], z + 0.05, 0.10, 0.012) }
    // gears, drum, handle
    for q in [(-0.35f32, 1.25f32, 0.52f32), (0.30, 1.72, 0.26), (-0.30, 2.05, 0.18)] { k.inkv(rust.mul(0.8)); k.ring(METAL, q.0, q.1, 0.72, q.2, 0.045); for j in 0..((q.2 * 60.0).to_u64()) { let a = j.to_f32() * 2.0 * PI / flr(q.2 * 60.0); k.bb(METAL, q.0 + (q.2 + 0.05) * cosf(a) - 0.02, q.1 + (q.2 + 0.05) * sinf(a) - 0.02, 0.68, q.0 + (q.2 + 0.05) * cosf(a) + 0.02, q.1 + (q.2 + 0.05) * sinf(a) + 0.02, 0.76, 0.006) }; for a in 0..6u64 { let t = a.to_f32() * PI / 3.0; k.st(METAL, v(q.0, q.1, 0.72), v(q.0 + q.2 * cosf(t), q.1 + q.2 * sinf(t), 0.72), 0.025, 0.02) }; k.ink(0.05, 0.05, 0.055); k.tb(METAL, v(q.0, q.1, -0.6), v(q.0, q.1, 0.82), 0.055, 0.055) }
    k.inkv(rust); k.st(METAL, v(0.30, 1.72, 0.84), v(0.62, 2.12, 0.84), 0.03, 0.02); k.tb(SOLID, v(0.62, 2.12, 0.80), v(0.62, 2.12, 1.1), 0.035, 0.035)
    k.ink(0.30, 0.25, 0.16); k.tb(SOLID, v(-0.35, 1.25, -0.4), v(-0.35, 1.25, 0.4), 0.30, 0.30)
    // lattice jib
    let a = v(0.62, 1.15, 0.0); let b = v(6.3, 7.9, 0.0); let dir = b.sub(a).unit(); let nn = v(-dir.y, dir.x, 0.0)
    k.inkv(yel); for z in [-0.26f32, 0.26] { for s in [-1.0f32, 1.0] { let o = nn.mul(0.24 * s); k.st(METAL, a.add(o.mul(0.7)).add(v(0.0, 0.0, z)), b.add(o.mul(0.45)).add(v(0.0, 0.0, z * 0.5)), 0.04, 0.04) } }
    for j in 0..15u64 { let t0 = j.to_f32() / 15.0; let t1 = (j.to_f32() + 1.0) / 15.0; let s = if j % 2 == 0 { 1.0f32 } else { -1.0 }; let w0 = mixf(0.17, 0.11, t0); let w1 = mixf(0.17, 0.11, t1); k.inkv(yel.mul(0.8 + 0.3 * rnd(j))); for z in [-0.26f32, 0.26] { k.ln(METAL, a.lerp(b, t0).add(nn.mul(w0 * s)).add(v(0.0, 0.0, z * mixf(1.0, 0.5, t0))), a.lerp(b, t1).add(nn.mul(-w1 * s)).add(v(0.0, 0.0, z * mixf(1.0, 0.5, t1))), 0.026) } }
    // tie rods, sheave, chain and hook
    k.inkv(rust); for z in [-0.2f32, 0.2] { k.ln(METAL, v(0.0, 4.68, z), b.add(v(-0.1, 0.12, z * 0.5)), 0.028) }; k.ln(METAL, v(-0.05, 4.68, 0.3), v(-1.5, 0.95, 0.3), 0.03)
    k.ink(0.06, 0.06, 0.07); k.ring(METAL, b.x, b.y, 0.0, 0.26, 0.055); k.el(METAL, b.x, b.y, 0.05, 0.08, 0.08, 0.12); k.cb(METAL, v(0.0, 2.3, 0.1), v(b.x - 0.22, b.y + 0.18, 0.1), 0.10, 0.018)
    let x = b.x + 0.26; for j in 0..44u64 { let y = b.y - 0.1 * j.to_f32(); if j % 2 == 0 { k.el(METAL, x, y, 0.0, 0.038, 0.072, 0.014) } else { k.el(METAL, x, y, 0.0, 0.014, 0.072, 0.038) } }
    let y = b.y - 4.5; k.inkv(yel.mul(0.9)); k.el(METAL, x, y, 0.0, 0.12, 0.17, 0.12); k.ink(0.055, 0.055, 0.06)
    let ks = Vec.with_capacity<bloodshot.Sweep3D>(14); ks.push(sec(v(x, y - 0.12, 0.0), 0.035, 0.035)); for j in 0..11u64 { let t = PI * 0.5 - j.to_f32() * 0.42; ks.push(sec(v(x + 0.17 * cosf(t), y - 0.44 + 0.17 * sinf(t), 0.0), 0.05 - 0.003 * j.to_f32(), 0.05 - 0.003 * j.to_f32())) }; k.sw(METAL, ks.view_of(), v(0.0, 0.0, 1.0), 8, 3)
    // the counterweight, and a tarpaulin somebody tied over the winch
    k.inkv(grn.mul(0.7)); k.bb(METAL, -1.95, 0.80, -0.45, -1.2, 1.55, 0.45, 0.04); k.st(METAL, v(-1.5, 1.1, 0.4), v(-0.4, 1.0, 0.45), 0.06, 0.05)
}
@derive(Copy)
priv struct Hull { l: f32, b: f32, sheer: f32, bow: f32, stern: f32, fat: f32 }
priv fn Hull.top(h: Hull, u: f32) -> f32 { h.sheer + h.bow * powf(c01((u - 0.40) / 0.60), 2.0) + h.stern * powf(c01((0.35 - u) / 0.35), 2.0) }
priv fn Hull.at(h: Hull, u: f32, t: f32) -> bloodshot.V3 {
    let y = mixf(-0.7, h.top(u), t); let ht = c01((y + 0.7) / (h.top(u) + 0.7))
    let e = powf(c01((1.0 - u) / 0.5), mixf(1.2, 0.60, ht)); let s = powf(c01(u / 0.16 + mixf(0.0, 0.42, ht)), 0.6)
    let w = h.b * mn(1.0, e) * mn(1.0, s) * mixf(0.55, 1.0, powf(ht, 0.55 / h.fat))
    v(mixf(-0.5, 0.5, u) * h.l + powf(c01((u - 0.7) / 0.3), 2.0) * 0.75 * (ht - 0.3) - powf(c01((0.15 - u) / 0.15), 2.0) * 0.4 * ht, y, w)
}
priv fn boat(mut k: Kit, kind: u64) {
    let h = if kind == 0 { Hull { l: 8.6, b: 1.55, sheer: 1.05, bow: 1.15, stern: 0.22, fat: 1.1 } } else { Hull { l: 7.0, b: 1.30, sheer: 0.92, bow: 0.80, stern: 0.35, fat: 1.0 } }
    let hue = if kind == 0 { v(0.055, 0.175, 0.255) } else { v(0.34, 0.085, 0.055) }; let cream = v(0.62, 0.59, 0.50)
    let dye = |p: bloodshot.V3| { let u = c01(p.x / h.l + 0.5); let t = h.top(u); let a = mixv(v(0.16, 0.045, 0.035), hue, sst(0.10, 0.13, p.y)); a = mixv(a, cream, sst(0.10, 0.12, p.y) * sst(0.24, 0.22, p.y)); let r = f3(p.x * 1.4, p.y * 0.25, 3.0, 3u32); a = mixv(a, v(0.30, 0.125, 0.05), 0.75 * sst(0.16, 0.42, r) * sst(0.25, 0.6, p.y)); a = mixv(a, v(0.07, 0.09, 0.03), 0.8 * sst(0.10, -0.1, p.y)); let _z = t; a }
    k.sheet(SMOOTH, 90, 22, |u, t| h.at(u, t), dye)
    k.sheet(SMOOTH, 90, 22, |u, t| { let p = h.at(1.0 - u, t); v(p.x, p.y, -p.z) }, dye)
    // planking lines, rubbing strakes, gunwale
    for t in [0.55f32, 0.66, 0.77, 0.88] { let ks = Vec.with_capacity<bloodshot.Sweep3D>(40); for i in 0..37u64 { let p = h.at(0.02 + 0.97 * i.to_f32() / 36.0, t); ks.push(sec(p, 0.010, 0.012)) }; k.inkv(hue.mul(0.45)); k.sw(SMOOTH, ks.view_of(), v(0.0, 1.0, 0.0), 5, 2) }
    for q in [(1.0f32, 0.055f32, 0.0f32), (0.93, 0.04, 1.0)] { for s in [1.0f32, -1.0] { let ks = Vec.with_capacity<bloodshot.Sweep3D>(40); for i in 0..37u64 { let p = h.at(0.004 + 0.99 * i.to_f32() / 36.0, q.0); ks.push(sec(v(p.x, p.y, p.z * s), q.1, q.1 * 0.8)) }; k.inkv(if q.2 > 0.5 { cream } else { v(0.27, 0.18, 0.095) }); k.sw(SMOOTH, ks.view_of(), v(0.0, 1.0, 0.0), 7, 2) } }
    k.ink(0.30, 0.22, 0.13); k.sheet(SOLID, 40, 6, |u, t| { let p = h.at(mixf(0.04, 0.96, u), 1.0); v(p.x, p.y - 0.28, mixf(p.z, -p.z, t)) }, |_p| v(0.30, 0.23, 0.14))
    let d = |x: f32| h.top(c01(x / h.l + 0.5)) - 0.28
    let white = v(0.63, 0.62, 0.57)
    if kind == 0 {
        // wheelhouse aft of the middle, a light left on
        k.inkv(white); k.bb(SMOOTH, -2.3, d(-1.5), -0.75, -0.55, 2.85, 0.75, 0.04); k.inkv(hue.mul(1.2)); k.bb(SMOOTH, -2.45, 2.82, -0.88, -0.38, 2.96, 0.90, 0.04)
        pane2(mut k, -1.92, 2.05, 0.76, 0.52, 0.52, true); pane2(mut k, -1.25, 2.05, 0.76, 0.58, 0.52, true); k.ink(0.27, 0.18, 0.10); k.bb(SMOOTH, -2.2, 1.0, 0.74, -1.65, 1.95, 0.78, 0.01)
        k.ink(0.26, 0.11, 0.05); k.tb(METAL, v(-2.05, 2.9, 0.1), v(-2.05, 3.9, 0.1), 0.09, 0.08); k.tb(METAL, v(-2.05, 3.85, 0.1), v(-1.86, 4.02, 0.1), 0.09, 0.09)
        k.ink(0.31, 0.215, 0.12); k.tb(SOLID, v(0.5, d(0.5), 0.0), v(0.42, 6.0, 0.0), 0.085, 0.055); k.tb(SOLID, v(0.48, 2.2, 0.0), v(2.9, 4.6, 0.0), 0.06, 0.045); k.tb(SOLID, v(-3.7, d(-3.7), 0.0), v(-3.75, 3.6, 0.0), 0.06, 0.04)
        k.ink(0.05, 0.05, 0.055); for q in [(v(0.43, 5.85, 0.0), v(4.9, 2.25, 0.0)), (v(0.43, 5.85, 0.0), v(-0.6, 2.95, 0.7)), (v(0.43, 5.85, 0.0), v(-3.75, 3.55, 0.0)), (v(0.44, 5.3, 0.0), v(2.9, 4.6, 0.0)), (v(0.43, 5.6, 0.0), v(1.3, 1.2, 1.4)), (v(2.9, 4.6, 0.0), v(2.75, 1.9, 0.2)), (v(-3.75, 3.5, 0.0), v(-4.4, 1.2, 0.0))] { k.ln(METAL, q.0, q.1, 0.014) }
        k.ink(0.98, 0.72, 0.36); k.el(LIT, 0.52, 4.7, 0.10, 0.07, 0.09, 0.07)
        // net drum and heap, floats
        k.ink(0.28, 0.115, 0.05); k.ring(METAL, -3.2, 1.55, 0.7, 0.46, 0.04); k.ring(METAL, -3.2, 1.55, 0.3, 0.46, 0.04); k.vary = 0.4; for j in 0..70u64 { let a = rnd(j * 3) * 6.28; let r = 0.36 * rnd(j * 3 + 1); k.inkv(if j % 6 == 0 { v(0.55, 0.26, 0.06) } else { v(0.055, 0.20, 0.17) }); k.el(CLOTH, -3.2 + r * cosf(a), 1.55 + r * sinf(a), 0.5 + 0.2 * sr(j), 0.16, 0.08, 0.10) }
        for j in 0..46u64 { let x = 1.7 + 0.75 * sr(j + 100); k.inkv(if j % 5 == 0 { v(0.55, 0.26, 0.06) } else { v(0.05, 0.165, 0.18) }); k.el(CLOTH, x, d(x) + 0.28 + 0.38 * rnd(j + 101) * (1.0 - ab(x - 1.7)), 0.75 + 0.3 * sr(j + 102), 0.22, 0.10, 0.16) }; k.vary = 0.18
        // tyres along the side
        for x in [-2.6f32, -0.5, 1.7] { let u = x / h.l + 0.5; let p = h.at(u, 0.78); k.ink(0.035, 0.036, 0.04); k.ring(SOLID, x, p.y - 0.08, p.z + 0.10, 0.24, 0.085); k.ink(0.34, 0.28, 0.18); k.ln(SOLID, v(x, p.y + 0.12, p.z + 0.12), v(x, h.top(u) + 0.02, p.z + 0.1), 0.014) }
        flag(mut k, -3.76, 3.55, 0.0, 0.7, 0.42, v(0.50, 0.10, 0.07), v(0.09, 0.13, 0.30))
    } else {
        // an old lugger with her tan sail half stowed
        k.ink(0.33, 0.23, 0.13); k.tb(SOLID, v(0.7, d(0.7), 0.0), v(0.55, 6.6, 0.0), 0.09, 0.05); k.tb(SOLID, v(-2.6, d(-2.6), 0.0), v(-2.72, 4.2, 0.0), 0.06, 0.035); k.tb(SOLID, v(-2.1, 2.0, 0.12), v(2.2, 2.35, 0.12), 0.05, 0.04)
        k.sheet(CLOTH, 46, 26, |u, t| { let x = mixf(-2.0, 2.05, u); let top = 2.42 + 1.5 * powf(1.0 - ab(u - 0.62) / 0.62, 0.8); let y = mixf(2.03 + 0.08 * u, top, t); v(x - 0.25 * t, y, 0.22 + 0.16 * sinf(u * 26.0 + t * 3.0) * (1.0 - 0.7 * t) + 0.10 * sinf(u * 9.0)) }, |p| mixv(v(0.40, 0.135, 0.055), v(0.27, 0.085, 0.045), 0.5 + n3(p.x * 2.0, p.y * 0.8, 0.0)))
        for j in 0..9u64 { let x = -1.8 + 0.46 * j.to_f32(); k.ink(0.48, 0.42, 0.30); k.ln(SOLID, v(x, 1.95 + 0.08 * j.to_f32() * 0.11, 0.2), v(x + 0.05, 2.5, 0.42), 0.018) }
        k.ink(0.05, 0.05, 0.055); for q in [(v(0.56, 6.4, 0.0), v(3.9, 1.8, 0.0)), (v(0.56, 6.4, 0.0), v(-2.72, 4.1, 0.0)), (v(0.56, 6.4, 0.0), v(-0.5, 0.95, 1.2)), (v(0.56, 6.4, 0.0), v(1.6, 1.1, 1.1)), (v(-2.72, 4.1, 0.0), v(-3.6, 1.2, 0.0)), (v(0.56, 4.4, 0.05), v(-2.05, 2.05, 0.12))] { k.ln(METAL, q.0, q.1, 0.013) }
        k.inkv(white); k.bb(SMOOTH, -1.6, d(-1.0), -0.55, -0.1, 1.55, 0.55, 0.05); k.ink(0.05, 0.07, 0.09); k.bb(GLASS, -1.35, 1.12, 0.53, -0.95, 1.38, 0.57, 0.02); k.bb(GLASS, -0.75, 1.12, 0.53, -0.35, 1.38, 0.57, 0.02)
        for q in [(1.9f32, 0.0f32), (2.2, 0.35), (2.45, -0.1)] { k.ink(0.60, 0.25, 0.06); k.el(SMOOTH, q.0, d(q.0) + 0.42 + q.1 * 0.3, 0.5, 0.20, 0.22, 0.20) }
        for x in [-1.9f32, 0.4, 2.0] { let u = x / h.l + 0.5; let p = h.at(u, 0.72); k.ink(0.58, 0.56, 0.50); k.el(SMOOTH, x, p.y - 0.1, p.z + 0.10, 0.11, 0.24, 0.11); k.ink(0.34, 0.28, 0.18); k.ln(SOLID, v(x, p.y + 0.12, p.z + 0.12), v(x, h.top(u) + 0.02, p.z + 0.1), 0.014) }
        flag(mut k, 0.55, 6.5, 0.0, 0.62, 0.3, v(0.60, 0.42, 0.10), v(0.60, 0.42, 0.10))
    }
}
priv fn pane2(mut k: Kit, x: f32, y: f32, z: f32, w: f32, h: f32, lit: bool) {
    if lit { k.ink(0.92, 0.58, 0.22); k.bx(LIT, x - w * 0.5, y, z - 0.05, x + w * 0.5, y + h, z) } else { k.ink(0.05, 0.07, 0.09); k.bx(GLASS, x - w * 0.5, y, z - 0.05, x + w * 0.5, y + h, z) }
    k.ink(0.24, 0.16, 0.09); k.bb(SMOOTH, x - w * 0.5 - 0.04, y - 0.04, z - 0.03, x - w * 0.5, y + h + 0.04, z + 0.025, 0.006); k.bb(SMOOTH, x + w * 0.5, y - 0.04, z - 0.03, x + w * 0.5 + 0.04, y + h + 0.04, z + 0.025, 0.006); k.bb(SMOOTH, x - w * 0.5, y + h, z - 0.03, x + w * 0.5, y + h + 0.04, z + 0.025, 0.006); k.bb(SMOOTH, x - w * 0.5, y - 0.04, z - 0.03, x + w * 0.5, y, z + 0.03, 0.006)
}
/// A flag hoisted at (x, y) that streams to the right in the gale.
priv fn flag(mut k: Kit, x: f32, y: f32, z: f32, w: f32, h: f32, a: bloodshot.V3, b: bloodshot.V3) {
    k.sheet(CLOTH, 30, 12, |u, t| v(x + 0.04 + w * u, y - h + h * t + 0.05 * w * sinf(u * 9.0) * u - 0.05 * u * u * w + (0.5 - t) * h * 0.3 * u, z + 0.09 * w * sinf(u * 9.0 + t)), |p| if (p.x - x) / w > 0.5 { b } else { a })
}
priv fn wood_sweep(mut k: Kit, pts: [bloodshot.V3], r0: f32, r1: f32, flat: f32) {
    let ks = Vec.with_capacity<bloodshot.Sweep3D>(pts.len); for i in 0..pts.len { let t = i.to_f32() / (pts.len.to_f32() - 1.0); let r = mixf(r0, r1, t) * (1.0 + 0.10 * sr(i * 3 + (pts[0].x * 50.0 + 900.0).to_u64())); ks.push(sec(pts[i], r, r * flat)) }
    k.sw(SOLID, ks.view_of(), v(0.0, 0.0, 1.0), 9, 6)
}
priv fn groyne(mut k: Kit) {
    let hgt = |x: f32| 2.15 - 0.105 * (x + 6.0)
    let col = |y: f32, g: f32| { let c = v(0.225 * g, 0.20 * g, 0.165 * g); c = mixv(c, v(0.10 * g, 0.13 * g, 0.04 * g), sst(1.15, 0.35, y)); mixv(c, v(0.045, 0.05, 0.035), sst(0.35, -0.2, y)) }
    for b in 0..8u64 { let y = -0.6 + 0.27 * b.to_f32(); for s in 0..4u64 { let x0 = -6.2 + 3.1 * s.to_f32(); let x1 = x0 + 3.06; if y + 0.25 > hgt(x1) - 0.12 { continue }; if b == 5 && s == 1 { continue }; k.inkv(col(y + 0.2, 0.75 + 0.5 * rnd(b * 9 + s))); k.at(0.5 * (x0 + x1), y + 0.125, 0.0, 0.0); k.bb(SOLID, -1.53, -0.122, -0.05 + 0.02 * sr(b + s * 7), 1.53, 0.122, 0.05, 0.02); k.home() } }
    for j in 0..10u64 {
        let x = -6.1 + 1.36 * j.to_f32(); let t = hgt(x) + 0.32 + 0.22 * sr(j + 7); let l = 0.09 * sr(j + 17); let r = 0.15 + 0.03 * rnd(j + 27)
        for q in 0..6u64 { let a = q.to_f32() / 6.0; let b = (q.to_f32() + 1.02) / 6.0; let ya = mixf(-0.8, t, a); let yb = mixf(-0.8, t, b); k.inkv(col((ya + yb) * 0.5, 0.85 + 0.35 * rnd(j + 37))); k.tb(SOLID, v(x + l * a, ya, 0.18), v(x + l * b, yb, 0.18), r * (1.06 - 0.12 * a), r * (1.06 - 0.12 * b)) }
        k.ink(0.20, 0.09, 0.045); k.el(METAL, x + l * 0.6, hgt(x) - 0.3, 0.18 + r, 0.05, 0.05, 0.03); k.el(METAL, x + l * 0.4, hgt(x) - 1.0, 0.18 + r, 0.05, 0.05, 0.03)
    }
    // weed in skirts, mussels in the joints
    for j in 0..3600u64 { let x = -6.3 + 12.5 * rnd(j * 3 + 1); let y = -0.15 + 1.1 * powf(rnd(j * 3 + 2), 1.3) + 0.22 * n3(x * 0.9, 1.0, 0.0); let g = 0.55 + 0.9 * rnd(j * 3); k.blade(LEAF, v(x, y, 0.10 + 0.26 * rnd(j + 4000)), -0.16 - 0.34 * rnd(j + 9000), 0.05, 0.35 * sr(j + 9100), 0.2, if rnd(j + 77) > 0.6 { v(0.19 * g, 0.135 * g, 0.022 * g) } else { v(0.075 * g, 0.115 * g, 0.025 * g) }) }
    k.vary = 0.4; for j in 0..420u64 { let x = -6.2 + 12.3 * rnd(j * 5 + 1); let y = -0.1 + 0.75 * rnd(j * 5 + 2); k.ink(0.035, 0.045, 0.075); k.el(SMOOTH, x, y, 0.10 + 0.2 * rnd(j * 5 + 3), 0.035, 0.05, 0.03) }; k.vary = 0.18
    // the beacon at the end
    k.ink(0.20, 0.17, 0.13); k.tb(SOLID, v(6.0, -0.8, 0.0), v(6.12, 4.6, 0.0), 0.13, 0.085); k.ink(0.055, 0.21, 0.13); k.turn(METAL, [pf(0.0, 4.55), pf(0.42, 4.55), pf(0.38, 4.62), pf(0.03, 5.32), pf(0.0, 5.34)], 6.12, 0.0, 0.0, 20); k.ink(0.16, 0.08, 0.04); for a in 0..5u64 { k.st(METAL, v(5.86, 1.2 + 0.5 * a.to_f32(), 0.12), v(6.30, 1.2 + 0.5 * a.to_f32(), 0.12), 0.02, 0.02) }
}
priv fn wreck(mut k: Kit) {
    k.vary = 0.32
    let col = |y: f32, g: f32| mixv(v(0.060 * g, 0.066 * g, 0.036 * g), v(0.19 * g, 0.165 * g, 0.135 * g), sst(0.0, 1.5, y))
    for s in [-1.0f32, 1.0] { for j in 0..10u64 {
        let x = -4.5 + 0.95 * j.to_f32(); let w = 1.9 * powf(mx(0.0, 1.0 - powf(ab(x + 0.3) / 5.6, 2.4)), 0.7); let full = (1.5 + 2.7 * rnd(j * 3 + (s + 2.0).to_u64() * 40)) * (if s > 0.0 { 0.72 } else { 1.0 }) + 0.4 * ab(x) * 0.3
        let g = 0.75 + 0.5 * rnd(j + 60); k.inkv(col(1.6, g)); let rake = 0.05 * x
        let pts = Vec.with_capacity<bloodshot.V3>(8)
        for q in 0..7u64 { let t = q.to_f32() / 6.0; let y = -0.6 + (full + 0.6) * t; let z = s * w * (0.45 + 0.75 * powf(c01((y + 0.6) / 3.4), 0.55) - 0.12 * powf(c01((y - 1.6) / 2.0), 2.0)); pts.push(v(x + rake * t + 0.10 * s + 0.05 * sr(j * 11 + q), y, z)) }
        wood_sweep(mut k, pts.view_of(), 0.155, 0.075, 0.8)
    } }
    // stem and stern posts, keel, a few strakes that held
    k.inkv(col(1.4, 1.0)); wood_sweep(mut k, [v(4.6, -0.6, 0.0), v(5.0, 0.6, 0.0), v(5.35, 1.9, 0.0), v(5.85, 3.3, 0.0), v(6.25, 4.25, 0.0)], 0.22, 0.12, 0.7); wood_sweep(mut k, [v(-5.0, -0.6, 0.0), v(-5.15, 0.8, 0.0), v(-5.3, 2.1, 0.0), v(-5.35, 2.75, 0.0)], 0.22, 0.15, 0.7)
    k.inkv(col(0.2, 1.0)); wood_sweep(mut k, [v(-5.2, 0.02, 0.0), v(-2.0, -0.05, 0.0), v(2.0, -0.02, 0.0), v(4.9, 0.15, 0.0)], 0.2, 0.2, 1.0)
    for q in [(0.45f32, -4.7f32, 1.4f32), (0.85, -4.2, 0.2), (1.25, 1.0, 4.5), (0.65, 0.6, 4.9), (1.7, -4.3, -2.0)] { let g = 0.8 + 0.4 * rnd((q.0 * 100.0).to_u64()); k.inkv(col(q.0 + 0.6, g)); let ks = Vec.with_capacity<bloodshot.Sweep3D>(8); for i in 0..7u64 { let x = mixf(q.1, q.2, i.to_f32() / 6.0); let w = 1.9 * powf(mx(0.0, 1.0 - powf(ab(x + 0.3) / 5.6, 2.4)), 0.7); ks.push(sec(v(x, q.0 + 0.018 * x * x, w * (0.45 + 0.75 * powf(c01((q.0 + 0.6) / 3.4), 0.55)) + 0.12), 0.035, 0.15)) }; k.sw(SOLID, ks.view_of(), v(0.0, 0.0, 1.0), 8, 6) }
    for j in 0..1400u64 { let i = (rnd(j * 7) * 10.0).to_u64(); let x = -4.5 + 0.95 * i.to_f32() + 0.13 * sr(j * 7 + 1); let y = 0.1 + 1.25 * powf(rnd(j * 7 + 2), 1.4); let w = 1.9 * powf(mx(0.0, 1.0 - powf(ab(x + 0.3) / 5.6, 2.4)), 0.7); let z = w * (0.45 + 0.75 * powf(c01((y + 0.6) / 3.4), 0.55)) + 0.14; let g = 0.6 + 0.8 * rnd(j * 7 + 3); k.blade(LEAF, v(x + 0.10, y, z), -0.16 - 0.36 * rnd(j * 7 + 4), 0.045, 0.3 * sr(j * 7 + 5), 0.2, v(0.12 * g, 0.11 * g, 0.022 * g)) }
    // the sand drawn up round her
    k.sheet(SOLID, 120, 14, |u, t| { let x = mixf(-6.7, 6.9, u); let e = sst(0.0, 0.12, u) * sst(1.0, 0.88, u); v(x, -0.62 + (0.52 + 0.20 * n3(x * 0.5, 2.0, 0.0) + 0.05 * n3(x * 2.2, 5.0, 0.0)) * e * sst(0.0, 0.7, t) + 0.1 * t, 2.6 - 1.2 * t) }, |p| mixv(v(0.15, 0.135, 0.11), v(0.33, 0.285, 0.20), sst(-0.5, 0.05, p.y)))
}
priv fn seawall(mut k: Kit, bent: bool) {
    let w = 7.0f32
    // battered blockwork under a rolled concrete lip
    for r in 0..5u64 { let y = -0.7 + 0.52 * r.to_f32(); for j in 0..10u64 { let l = 1.4f32; let x = -w - 0.7 * (r % 2).to_f32() + l * j.to_f32() + (if r % 2 == 1 { 0.0 } else { 0.0 }); let x0 = mx(-w, x); let x1 = mn(w, x + l); if x1 - x0 < 0.05 { continue }; let g = 0.78 + 0.42 * rnd(r * 71 + j % 10); let c = v(0.33 * g, 0.315 * g, 0.285 * g); c = mixv(c, v(0.10, 0.13, 0.045), 0.85 * sst(1.2, 0.0, y + 0.3 * sr(r * 19 + j))); c = mixv(c, v(0.05, 0.055, 0.045), sst(0.0, -0.6, y)); k.inkv(c); k.bb(SOLID, x0 + 0.01, y + 0.01, -1.0, x1 - 0.01, y + 0.51, 0.95 - 0.12 * y + 0.04 * sr(r * 23 + j), 0.04) } }
    k.ink(0.035, 0.036, 0.034); k.bx(SOLID, -w, -0.8, -1.0, w, 1.9, 0.5)
    k.sheet(SOLID, 120, 18, |u, t| { let a = -1.2 + t * 2.9; v(mixf(-w, w, u), 2.12 + 0.26 * sinf(a) + 0.02 * n3(u * 14.0, t * 2.0, 0.0), 0.95 + 0.34 * cosf(a)) }, |p| { let c = v(0.43, 0.415, 0.37); c = mixv(c, v(0.24, 0.225, 0.19), 0.7 * sst(0.0, 0.4, f3(p.x * 1.7, p.y * 0.5, 0.0, 3u32))); mixv(c, v(0.30, 0.145, 0.06), 0.7 * sst(0.10, 0.0, ab(ab(p.x - 0.0) - 3.5) + 0.07 * n3(p.x * 3.0, p.y * 3.0, 0.0)) * sst(2.42, 2.2, p.y)) })
    k.ink(0.42, 0.40, 0.355); k.bb(SOLID, -w, 2.2, -1.2, w, 2.38, 0.98, 0.02)
    // railings with ball heads
    let iron = v(0.075, 0.185, 0.165)
    for j in 0..8u64 { let x = -6.125 + 1.75 * j.to_f32(); let l = if bent && j == 5 { 0.16f32 } else { 0.0 }; k.inkv(iron); k.turn(METAL, [pf(0.0, 2.36), pf(0.12, 2.36), pf(0.11, 2.46), pf(0.055, 2.54), pf(0.042, 2.95), pf(0.065, 2.98), pf(0.042, 3.01), pf(0.040, 3.40), pf(0.055, 3.43), pf(0.03, 3.46), pf(0.0, 3.46)], x + l * 0.3, 0.0, 0.55, 14); k.el(METAL, x + l, 3.52, 0.55, 0.075, 0.08, 0.075); k.ink(0.27, 0.115, 0.045); k.tb(METAL, v(x + l * 0.3, 2.37, 0.55), v(x + l * 0.3, 2.40, 0.55), 0.125, 0.12) }
    for y in [2.72f32, 2.995, 3.40] { k.inkv(iron.mul(1.1)); if bent { k.tb(METAL, v(-w, y, 0.55), v(0.9, y, 0.55), 0.03, 0.03); k.cb(METAL, v(0.9, y, 0.55), v(4.4, y, 0.55), 0.13, 0.03); k.tb(METAL, v(4.4, y, 0.55), v(w, y, 0.55), 0.03, 0.03) } else { k.tb(METAL, v(-w, y, 0.55), v(w, y, 0.55), 0.03, 0.03) } }
    if bent {
        // life ring on its board, and the outfall with a flap
        k.ink(0.60, 0.58, 0.52); k.bb(SOLID, -3.30, 2.36, 0.62, -3.18, 4.1, 0.70, 0.01); k.bb(SOLID, -3.72, 3.0, 0.70, -2.76, 4.05, 0.75, 0.03); k.ink(0.56, 0.12, 0.06); k.ring(SOLID, -3.24, 3.5, 0.84, 0.31, 0.08); k.ink(0.64, 0.62, 0.56); for a in 0..4u64 { let t = a.to_f32() * PI * 0.5 + 0.78; k.el(SOLID, -3.24 + 0.31 * cosf(t), 3.5 + 0.31 * sinf(t), 0.86, 0.09, 0.09, 0.09) }
        k.ink(0.04, 0.042, 0.045); k.tb(SOLID, v(3.2, 0.62, 0.7), v(3.2, 0.62, 1.12), 0.40, 0.42); k.ink(0.25, 0.10, 0.045); k.ring(METAL, 3.2, 0.62, 1.12, 0.40, 0.06); k.tb(METAL, v(3.2, 0.66, 1.18), v(3.2, 0.60, 1.24), 0.36, 0.36)
    }
    for j in 0..900u64 { let x = -w + 0.1 + (2.0 * w - 0.2) * rnd(j * 3 + 1); let y = 0.95 * rnd(j * 3 + 2) + 0.2 * n3(x * 0.9, 0.0, 3.0); let g = 0.6 + 0.8 * rnd(j * 3); k.blade(LEAF, v(x, y, 1.04 - 0.12 * y), -0.16 - 0.26 * rnd(j + 9000), 0.045, 0.25 * sr(j + 9100), 0.1, v(0.09 * g, 0.12 * g, 0.03 * g)) }
}
priv fn promlamp(mut k: Kit) {
    let iron = v(0.075, 0.185, 0.165)
    k.inkv(iron); k.turn(METAL, [pf(0.0, 0.0), pf(0.36, 0.0), pf(0.36, 0.14), pf(0.30, 0.20), pf(0.27, 0.62), pf(0.31, 0.68), pf(0.22, 0.80), pf(0.13, 1.05), pf(0.10, 1.35), pf(0.15, 1.42), pf(0.15, 1.50), pf(0.085, 1.56), pf(0.065, 3.9), pf(0.10, 3.95), pf(0.13, 4.05), pf(0.08, 4.12), pf(0.05, 4.55), pf(0.09, 4.62), pf(0.0, 4.75)], 0.0, 0.0, 0.0, 24)
    for a in 0..8u64 { let t = a.to_f32() * PI / 4.0; k.inkv(iron.mul(1.2)); k.st(METAL, v(0.28 * cosf(t), 0.22, 0.28 * sinf(t)), v(0.26 * cosf(t), 0.60, 0.26 * sinf(t)), 0.03, 0.02) }
    k.ink(0.42, 0.28, 0.10); k.ring(METAL, 0.0, 0.42, 0.29, 0.09, 0.022)
    for s in [-1.0f32, 1.0] {
        k.inkv(iron); let ks = Vec.with_capacity<bloodshot.Sweep3D>(26); for i in 0..24u64 { let t = i.to_f32() / 23.0; let p = if t < 0.6 { let q = t / 0.6; v(s * (0.05 + 0.92 * q), 3.98 + 0.55 * sinf(q * PI * 0.62), 0.0) } else { let q = (t - 0.6) / 0.4; let a = 2.3 - q * 4.6; let r = 0.20 * (1.0 - 0.5 * q); v(s * (0.97 + 0.13 + r * cosf(a)), 4.36 + r * sinf(a), 0.0) }; ks.push(sec(p, 0.028, 0.034)) }; k.sw(METAL, ks.view_of(), v(0.0, 0.0, 1.0), 7, 2)
        k.st(METAL, v(0.0, 3.3, 0.0), v(s * 0.55, 4.4, 0.0), 0.016, 0.02); k.ring(METAL, s * 0.30, 4.16, 0.0, 0.11, 0.016)
        let x = s * 0.97; k.ln(METAL, v(x, 4.45, 0.0), v(x, 4.22, 0.0), 0.02); k.turn(METAL, [pf(0.20, 4.10), pf(0.21, 4.14), pf(0.10, 4.24), pf(0.03, 4.28), pf(0.0, 4.28)], x, 0.0, 0.0, 18); k.ink(1.0, 0.76, 0.42); k.turn(LIT, [pf(0.0, 3.72), pf(0.10, 3.76), pf(0.175, 3.90), pf(0.185, 4.02), pf(0.16, 4.11), pf(0.0, 4.11)], x, 0.0, 0.0, 20)
    }
    k.ink(0.42, 0.28, 0.10); k.el(METAL, 0.0, 4.78, 0.0, 0.06, 0.09, 0.06)
}
priv fn mast(mut k: Kit) {
    k.ink(0.36, 0.345, 0.31); k.bb(SOLID, -0.55, -0.3, -0.55, 0.55, 0.30, 0.55, 0.04); k.ink(0.31, 0.12, 0.05); k.tb(METAL, v(0.0, 0.3, 0.0), v(0.0, 0.42, 0.0), 0.19, 0.19)
    k.ink(0.62, 0.60, 0.55); k.tb(SMOOTH, v(0.0, 0.35, 0.0), v(0.0, 10.4, 0.0), 0.095, 0.05); k.st(SMOOTH, v(-1.5, 7.2, 0.0), v(1.5, 7.2, 0.0), 0.045, 0.045); k.ink(0.55, 0.38, 0.12); k.el(METAL, 0.0, 10.48, 0.0, 0.10, 0.10, 0.10)
    k.ink(0.05, 0.05, 0.055); for q in [(v(-1.45, 7.2, 0.0), v(0.0, 9.3, 0.0)), (v(1.45, 7.2, 0.0), v(0.0, 9.3, 0.0)), (v(0.0, 9.3, 0.0), v(-2.1, -0.1, 0.3)), (v(0.0, 9.3, 0.0), v(2.1, -0.1, 0.3)), (v(-1.4, 7.15, 0.0), v(-0.12, 1.2, 0.1)), (v(1.4, 7.15, 0.0), v(0.12, 1.2, 0.1))] { k.ln(METAL, q.0, q.1, 0.014) }
    // the gale cone is up
    k.ink(0.022, 0.022, 0.026); k.turn(CLOTH, [pf(0.0, 5.72), pf(0.40, 5.75), pf(0.40, 5.80), pf(0.03, 6.62), pf(0.0, 6.66)], -1.42, 0.0, 0.0, 24); k.ink(0.05, 0.05, 0.055); k.ln(METAL, v(-1.42, 6.6, 0.0), v(-1.42, 7.2, 0.0), 0.012)
    // signal flags down the other halyard
    let a: [bloodshot.V3; 3] = [v(0.60, 0.46, 0.09), v(0.50, 0.09, 0.06), v(0.10, 0.16, 0.36)]; let b: [bloodshot.V3; 3] = [v(0.07, 0.13, 0.32), v(0.62, 0.60, 0.54), v(0.62, 0.60, 0.54)]
    for i in 0..3u64 { flag(mut k, 1.38 - 0.17 * i.to_f32(), 6.85 - 0.72 * i.to_f32(), 0.0, 0.72, 0.5, a[i], b[i]) }
    // the windsock, full of wind
    k.ink(0.05, 0.05, 0.055); k.at(0.12, 9.75, 0.0, 0.0); k.home()
    let axis = |u: f32| v(0.16 + 2.7 * u, 9.72 - 0.42 * u * u + 0.05 * sinf(u * 9.0), 0.0)
    k.sheet(CLOTH, 50, 28, |u, t| { let c = axis(u); let r = mixf(0.36, 0.15, u) * (1.0 + 0.05 * sinf(u * 22.0)); let q = t * 2.0 * PI; v(c.x + 0.14 * r * sinf(q), c.y + r * cosf(q), r * sinf(q)) }, |p| if ((p.x - 0.16) / 0.54).to_u64() % 2 == 0 { v(0.56, 0.115, 0.06) } else { v(0.66, 0.64, 0.58) })
    k.ink(0.30, 0.13, 0.06); let s = k.m[METAL].positions.len(); k.m[METAL].push_mesh(bloodshot.mesh_torus(0.37, 0.022, 30, 7), bloodshot.transform_axis_angle(v(0.0, 0.0, 1.0), PI * 0.5)); for j in s..k.m[METAL].positions.len() { k.m[METAL].positions[j] = k.m[METAL].positions[j].add(v(0.16, 9.72, 0.0)) }; k.done(METAL, s); k.ln(METAL, v(0.0, 9.95, 0.0), v(0.16, 10.06, 0.0), 0.014); k.ln(METAL, v(0.0, 9.5, 0.0), v(0.16, 9.38, 0.0), 0.014)
}
priv fn gorse(mut k: Kit) {
    for q in 0..13u64 {
        let cx = -2.7 + 5.4 * rnd(q * 7 + 1); let r = 0.55 + 0.5 * rnd(q * 7 + 2); let ry = r * (0.8 + 0.7 * rnd(q * 7 + 3)) * (1.0 - 0.10 * ab(cx)); let cz = 0.7 * sr(q * 7 + 4); let cy = 0.25 + 0.25 * rnd(q * 7 + 5)
        k.ink(0.028, 0.040, 0.016); k.el(SOLID, cx, cy, cz, r * 0.86, ry * 0.88, r * 0.7)
        for j in 0..1500u64 {
            let i = q * 1500 + j; let a = rnd(i * 5) * 2.0 * PI; let y = rnd(i * 5 + 1) * 1.2 - 0.2; let s = std.f32.sqrt(mx(0.0, 1.0 - y * y)); let d = v(s * cosf(a), y, ab(s * sinf(a)))
            let lump = 1.0 + 0.16 * n3(d.x * 3.0 + q.to_f32(), d.y * 3.0, d.z * 3.0); let p = v(cx + d.x * r * 0.92 * lump, cy + d.y * ry * 0.94 * lump, cz + d.z * r * 0.76 * lump); if p.y < -0.1 { continue }
            let g = (0.45 + 0.8 * c01(0.5 + 0.5 * d.y)) * (0.75 + 0.5 * rnd(i * 5 + 2)); k.blade(LEAF, p, 0.10 + 0.12 * rnd(i * 5 + 3), 0.022, c01(ab(d.x)) * (if d.x > 0.0 { 1.0 } else { -0.7 }) + 0.25 * sr(i * 5 + 4), 0.4, v(0.105 * g, 0.155 * g, 0.048 * g))
            if rnd(i + 90000) < 0.20 * c01(0.35 + d.y) * (0.4 + 1.2 * c01(0.5 + n3(p.x * 1.6, p.y * 1.6, 4.0))) { let h = 0.8 + 0.4 * rnd(i + 91000); k.ink(0.74 * h, 0.47 * h, 0.035); k.vary = 0.0; k.el2(LEAF, p.x + d.x * 0.07, p.y + 0.06 + d.y * 0.05, p.z + 0.08, 0.036, 0.042, 0.03) }
        }
    }
    k.vary = 0.18
    for j in 0..700u64 { let x = -3.3 + 6.6 * rnd(j * 5 + 1); let g = 0.7 + 0.6 * rnd(j * 5 + 3); k.blade(LEAF, v(x, -0.12, 0.8 + 0.4 * rnd(j)), 0.25 + 0.42 * rnd(j * 5 + 4), 0.03, 0.55 + 0.4 * sr(j * 5), 0.2, if rnd(j + 7000) > 0.5 { v(0.38 * g, 0.31 * g, 0.13 * g) } else { v(0.12 * g, 0.17 * g, 0.05 * g) }) }
}
priv fn Kit.el2(mut k: Kit, i: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32) { let s = k.m[i].positions.len(); k.m[i].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 1u32), bloodshot.Transform3D.at(v(x, y, z)).scaled(rx, ry, rz)); k.done(i, s) }
priv fn thrift(mut k: Kit) {
    for q in 0..9u64 {
        let cx = -1.75 + 0.44 * q.to_f32() + 0.14 * sr(q); let r = 0.26 + 0.14 * rnd(q + 9); let cz = 0.25 * sr(q + 19)
        k.ink(0.04, 0.06, 0.03); k.el(SOLID, cx, 0.0, cz, r, r * 0.52, r)
        for j in 0..500u64 { let i = q * 500 + j; let a = rnd(i * 4) * 2.0 * PI; let y = rnd(i * 4 + 1); let s = std.f32.sqrt(1.0 - y * y); let g = 0.6 + 0.7 * y + 0.2 * sr(i); k.blade(LEAF, v(cx + r * 0.95 * s * cosf(a), r * 0.5 * y, cz + r * 0.95 * ab(s * sinf(a))), 0.10 + 0.05 * rnd(i * 4 + 2), 0.012, 0.8 * s * cosf(a) + 0.2, 0.4, v(0.13 * g, 0.19 * g, 0.085 * g)) }
        let n = 7u64 + (6.0 * rnd(q + 29)).to_u64()
        for j in 0..n { let i = q * 40 + j; let x = cx + r * 0.8 * sr(i + 300); let h = 0.42 + 0.34 * rnd(i + 340); let l = 0.12 + 0.10 * rnd(i + 380); let z = cz + 0.15 * sr(i + 420) + 0.1; let tip = v(x + l, h, z); k.ink(0.19, 0.17, 0.08); k.sw(LEAF, [sec(v(x, 0.05, z), 0.007, 0.007), sec(v(x + l * 0.35, h * 0.55, z), 0.007, 0.007), sec(tip, 0.006, 0.006)], v(1.0, 0.0, 0.0), 5, 4)
            let g = 0.75 + 0.45 * rnd(i + 460); k.vary = 0.0; k.ink(0.20, 0.10, 0.08); k.el2(LEAF, tip.x, tip.y - 0.015, tip.z, 0.032, 0.026, 0.03)
            for m in 0..26u64 { let a = rnd(i * 60 + m) * 2.0 * PI; let y = rnd(i * 61 + m) * 1.3 - 0.3; let s = std.f32.sqrt(mx(0.0, 1.0 - y * y)); let e = g * (0.72 + 0.5 * c01(y)); k.ink(0.62 * e, 0.23 * e, 0.37 * e); k.el2(LEAF, tip.x + 0.042 * s * cosf(a), tip.y + 0.014 + 0.034 * y, tip.z + 0.042 * s * sinf(a), 0.016, 0.012, 0.016) }; k.vary = 0.18 }
    }
}
priv fn thorn(mut k: Kit) {
    k.vary = 0.3
    // everything has grown away from the sea for ninety years
    let tips: Vec<(bloodshot.V3, bloodshot.V3, f32, u64)> = []
    k.ink(0.105, 0.090, 0.075)
    let t: [bloodshot.BranchKnot3D; 6] = [bn(-2.1, -0.2, 0.0, 0.30), bn(-1.95, 0.5, 0.05, 0.22), bn(-1.45, 1.25, 0.0, 0.185), bn(-0.75, 1.95, 0.1, 0.16), bn(0.25, 2.45, 0.0, 0.125), bn(1.5, 2.85, 0.05, 0.08)]
    let s = k.m[SOLID].positions.len(); k.m[SOLID].branch(t.view_of(), 5u64, 14); k.done(SOLID, s)
    for j in 0..13u64 { let a = 0.28 + 0.70 * j.to_f32() / 12.0; let i = mn(4.0, a * 5.0).to_u64(); let p = t[i].center.lerp(t[i + 1].center, a * 5.0 - i.to_f32()); let up = 0.75 * sr(j + 3) + 0.42; tips.push((p, v(0.75 + 0.35 * rnd(j + 5), up, 0.8 * sr(j + 7)).unit(), 1.7 - 0.55 * a, j + 10)) }
    let n = 0u64
    while n < tips.len() && n < 420 {
        let q = tips[n]; n += 1; let l = q.2; let r = 0.042 * l
        let bend = v(0.45, -0.10, 0.0); let p1 = q.0.add(q.1.mul(l * 0.5)); let p2 = p1.add(q.1.add(bend).unit().mul(l * 0.5)).add(v(0.0, 0.05 * sr(q.3 * 3), 0.0))
        k.ink(0.085, 0.072, 0.062); let s = k.m[SOLID].positions.len(); k.m[SOLID].branch([bloodshot.BranchKnot3D { center: q.0, radius: r }, bloodshot.BranchKnot3D { center: p1, radius: r * 0.72 }, bloodshot.BranchKnot3D { center: p2, radius: r * 0.4 }], q.3, 6); k.done(SOLID, s)
        if l > 0.42 { for c in 0..3u64 { let w = q.3 * 5 + c; let base = q.0.lerp(p2, 0.35 + 0.3 * c.to_f32()); tips.push((base, q.1.add(v(0.45, 0.55 * sr(w * 3) + 0.12, 0.75 * sr(w * 3 + 1))).unit(), l * (0.52 + 0.14 * rnd(w * 3 + 2)), w)) } }
        if l < 0.95 { for c in 0..46u64 { let w = q.3 * 97 + c; let b = q.0.lerp(p2, 0.15 + 0.9 * rnd(w)).add(v(0.13 * sr(w + 1), 0.10 * sr(w + 2), 0.14 * sr(w + 3))); let g = 0.65 + 0.6 * rnd(w + 4); let turned = rnd(w + 6) > 0.62; k.vary = 0.1; k.inkv(if turned { v(0.33 * g, 0.21 * g, 0.045 * g) } else { v(0.085 * g, 0.125 * g, 0.032 * g) }); let s2 = k.m[LEAF].positions.len(); k.m[LEAF].leaf_ovate(b, v(0.9, 0.5 * sr(w + 7), 0.6 * sr(w + 8)), 0.085 + 0.05 * rnd(w + 9), w, 0.5); k.done(LEAF, s2); if rnd(w + 11) < 0.055 { k.ink(0.46, 0.045, 0.03); k.el2(SMOOTH, b.x, b.y - 0.03, b.z + 0.09, 0.028, 0.03, 0.028) } }; k.vary = 0.3 }
    }
    for j in 0..1100u64 { let x = -3.0 + 4.4 * rnd(j * 5 + 1); let g = 0.7 + 0.6 * rnd(j * 5 + 3); k.blade(LEAF, v(x, -0.2, 0.5 * sr(j * 5 + 2) + 0.2), (0.22 + 0.40 * rnd(j * 5 + 4)) * sst(2.3, 1.2, ab(x + 0.8)), 0.03, 0.6 + 0.35 * sr(j * 5), 0.2, if rnd(j + 7000) > 0.5 { v(0.38 * g, 0.31 * g, 0.13 * g) } else { v(0.12 * g, 0.17 * g, 0.05 * g) }) }
}
priv fn bn(x: f32, y: f32, z: f32, r: f32) -> bloodshot.BranchKnot3D { bloodshot.BranchKnot3D { center: v(x, y, z), radius: r } }

@derive(Copy)
priv struct F { kind: u64 }
priv fn cap(q: bloodshot.V3, a: bloodshot.V3, b: bloodshot.V3, r0: f32, r1: f32) -> f32 { let pa = q.sub(a); let ba = b.sub(a); let h = c01(pa.dot(ba) / ba.dot(ba)); pa.sub(ba.mul(h)).length() - mixf(r0, r1, h) }
priv fn un(a: f32, b: f32, k: f32) -> f32 { bloodshot.sdf_smin_quad(a, b, k) }
impl bloodshot.SdfField for F {
    fn dist(f: F, p: bloodshot.V3) -> f32 {
        if f.kind == 0 {
            // the coat, with the wind in it
            let t = c01((1.02 - p.y) / 0.66); let cx = 0.13 * t * t + 0.01; let a = std.f32.atan2(p.z, p.x - cx)
            let r = 0.150 + 0.135 * t + 0.085 * t * t * c01(cosf(a)) + 0.022 * t * sinf(a * 8.0 + 5.0 * p.y) + 0.010 * t * sinf(a * 15.0 - 7.0 * p.y); let q = v(p.x - cx, 0.0, p.z * 1.12)
            let d = mx(q.length() - r, mx(p.y - 1.06, 0.40 + 0.05 * sinf(a * 3.0 + 1.0) + 0.10 * t * cosf(a) * 0.6 - p.y) ) * 0.86
            d = un(d, cap(p, v(0.0, 1.02, 0.0), v(-0.005, 1.25, -0.01), 0.155, 0.125), 0.05)
            d = un(d, cap(p, v(-0.13, 1.25, 0.0), v(-0.315, 1.34, 0.06), 0.072, 0.066), 0.04); d = un(d, cap(p, v(-0.315, 1.34, 0.06), v(-0.175, 1.535, 0.10), 0.066, 0.052), 0.02)
            d = un(d, cap(p, v(0.13, 1.24, 0.0), v(0.245, 1.02, 0.07), 0.072, 0.064), 0.04); d = un(d, cap(p, v(0.245, 1.02, 0.07), v(0.10, 0.985, 0.205), 0.064, 0.055), 0.02)
            d = un(d, cap(p, v(-0.07, 1.335, -0.05), v(0.09, 1.325, -0.05), 0.065, 0.07), 0.03)
            return d + 0.006 * n3(p.x * 11.0, p.y * 7.0, p.z * 11.0) + 0.004 * n3(p.x * 26.0, p.y * 13.0, p.z * 26.0)
        }
        if f.kind == 1 {
            // face, neck and hands
            let h = v(0.012, 1.462, 0.035); let q = p.sub(h); let d = v(q.x / 0.085, q.y / 0.108, q.z / 0.095).length() * 0.085 - 0.085
            d = un(d, cap(p, v(0.022, 1.468, 0.120), v(0.030, 1.445, 0.142), 0.012, 0.016), 0.018); d = un(d, cap(p, v(0.0, 1.30, 0.0), v(0.01, 1.40, 0.02), 0.05, 0.05), 0.02)
            d = mx(d, 0.0 - (q.sub(v(-0.026, 0.012, 0.094)).length() - 0.013)); d = mx(d, 0.0 - (q.sub(v(0.048, 0.012, 0.088)).length() - 0.013))
            d = un(d, q.sub(v(0.055, -0.03, 0.07)).length() - 0.022, 0.03); d = un(d, q.sub(v(-0.035, -0.03, 0.075)).length() - 0.022, 0.03)
            let a = un(cap(p, v(-0.172, 1.54, 0.10), v(-0.120, 1.585, 0.125), 0.036, 0.030), cap(p, v(-0.12, 1.585, 0.125), v(-0.065, 1.590, 0.13), 0.019, 0.013), 0.02)
            return mn(d, mn(a, un(cap(p, v(0.10, 0.985, 0.21), v(0.045, 0.985, 0.235), 0.036, 0.030), cap(p, v(0.045, 0.985, 0.235), v(0.005, 1.005, 0.245), 0.020, 0.014), 0.02)))
        }
        if f.kind == 2 {
            // the hat: felt, wide, and trying to leave
            let q = v(p.x - 0.006, p.y - 1.535, p.z - 0.01); let y = q.y + 0.22 * q.x - 0.10 * q.z; let r = v(q.x, 0.0, q.z).length()
            let brim = v(mx(0.0, r - 0.172), ab(y - 0.055 * sinf(std.f32.atan2(q.z, q.x) * 2.0 + 0.8) * r / 0.17 - 0.10 * c01(q.x) * r) - 0.004, 0.0).length() - 0.009
            let c = v(q.x / 0.108, (y - 0.02) / 0.105, q.z / 0.112).length() * 0.105 - 0.105; c = bloodshot.sdf_smax_quad(c, y - 0.105 + 0.6 * ab(q.z) * 0.12, 0.03)
            return un(brim * 0.8, mx(c, -y - 0.01), 0.022)
        }
        if f.kind == 3 {
            // boots
            let d = 1.0f32
            for s in [(-0.075f32, 0.03f32), (0.085, -0.02)] { let l = un(cap(p, v(s.0, 0.06, s.1), v(s.0 + 0.01, 0.44, s.1), 0.058, 0.074), cap(p, v(s.0, 0.045, s.1), v(s.0 - 0.012, 0.045, s.1 + 0.13), 0.052, 0.048), 0.04); d = mn(d, mx(l, 0.005 - p.y)) }
            return d
        }
        if f.kind == 4 {
            // wet sand in ripples, with the water lying in the low ones
            let y = p.y * 5.2 + 1.1 * n3(p.x * 0.7, p.y * 0.8, 0.0) + 0.5 * n3(p.x * 2.1, p.y * 2.3, 3.0); let r = sinf(y * 2.0)
            return p.z - 0.042 * (0.5 + 0.5 * r) * (0.6 + 0.5 * n3(p.x * 0.9, p.y * 0.9, 7.0)) - 0.035 * f3(p.x * 0.8, p.y * 0.8, 1.0, 3u32) - 0.007 * f3(p.x * 9.0, p.y * 9.0, 1.0, 3u32)
        }
        1.0
    }
}
priv fn maud(mut k: Kit) fails { bloodshot.Error } {
    let c = 0.0085f32; let lo = v(-0.45, -0.02, -0.40); let hi = v(0.62, 1.72, 0.42)
    k.sdf(SMOOTH, F { kind: 0 }, lo, hi, c, |p, n| { let a = v(0.72, 0.43, 0.035); a = mixv(a, v(0.50, 0.25, 0.02), 0.6 * sst(0.1, -0.8, n.y) + 0.35 * sst(0.0, 0.5, n3(p.x * 9.0, p.y * 5.0, 2.0))); if ab(p.x - 0.02 - 0.05 * c01(1.0 - p.y)) < 0.005 && p.z > 0.0 && p.y < 1.27 { a = a.mul(0.45) }; if p.z > 0.05 && ab(ab(p.x - 0.03) - 0.135) < 0.055 && ab(p.y - 0.80) < 0.006 { a = a.mul(0.45) }; a })?
    k.sdf(SOLID, F { kind: 1 }, lo, hi, c * 0.7, |p, _n| { let a = v(0.52, 0.29, 0.20); let q = v(p.x - 0.012, p.y - 1.462, p.z - 0.035); a = mixv(a, v(0.56, 0.20, 0.13), 0.7 * sst(0.045, 0.012, v(ab(q.x - 0.01) - 0.047, q.y + 0.028, 0.0).length())); if q.z > 0.06 && v(ab(q.x - 0.011) - 0.037, q.y - 0.012, 0.0).length() < 0.012 { a = v(0.03, 0.025, 0.025) }; if q.z > 0.06 && ab(q.y + 0.052 - 1.6 * (q.x - 0.012) * (q.x - 0.012) * 3.0) < 0.004 && ab(q.x - 0.012) < 0.026 { a = v(0.28, 0.08, 0.06) }; a })?
    k.sdf(CLOTH, F { kind: 2 }, lo, v(0.62, 1.75, 0.42), c * 0.8, |p, _n| { let y = p.y - 1.535 + 0.22 * (p.x - 0.006) - 0.10 * (p.z - 0.01); if y > 0.012 && y < 0.040 { v(0.36, 0.07, 0.05) } else { v(0.062, 0.10, 0.082) } })?
    k.sdf(SMOOTH, F { kind: 3 }, lo, hi, c, |p, _n| if p.y < 0.022 { v(0.23, 0.15, 0.08) } else { v(0.035, 0.075, 0.05) })?
    // buttons, notebook and pencil, hair and scarf in the wind
    k.vary = 0.05
    for j in 0..4u64 { k.ink(0.12, 0.07, 0.03); let y = 1.19 - 0.13 * j.to_f32(); k.el(SMOOTH, 0.045 + 0.012 * j.to_f32(), y, 0.155 + 0.030 * j.to_f32(), 0.013, 0.013, 0.008) }
    k.xf(bloodshot.Transform3D.at(v(0.005, 1.035, 0.262)).pitch(-0.35)); k.ink(0.26, 0.055, 0.045); k.bb(SOLID, -0.062, -0.085, -0.008, 0.062, 0.085, 0.004, 0.004); k.ink(0.68, 0.64, 0.52); k.bb(SOLID, -0.056, -0.079, 0.002, 0.056, 0.079, 0.010, 0.003); k.ink(0.03, 0.03, 0.035); k.bx(SOLID, 0.040, -0.086, 0.004, 0.046, 0.086, 0.0125); k.home()
    k.ink(0.55, 0.40, 0.08); k.ln(SOLID, v(0.05, 1.02, 0.27), v(0.13, 1.12, 0.29), 0.0045)
    for j in 0..46u64 { let g = 0.75 + 0.4 * rnd(j); k.ink(0.50 * g, 0.49 * g, 0.47 * g); let z = 0.09 * sr(j + 50) - 0.01; let s = if j % 3 == 0 { -1.0f32 } else { 1.0 }; let x = 0.012 + s * 0.078; let y = 1.505 - 0.07 * rnd(j + 60); let l = 0.07 + 0.12 * rnd(j + 70); k.sw(CLOTH, [sec(v(x, y, z), 0.0065, 0.005), sec(v(x + 0.25 * l + 0.01 * s, y - 0.035, z + 0.01), 0.0065, 0.005), sec(v(x + 0.7 * l, y - 0.035 + 0.04 * sr(j + 80), z + 0.02), 0.005, 0.004), sec(v(x + 1.1 * l, y - 0.01 + 0.07 * sr(j + 90), z + 0.01), 0.0015, 0.0015)], v(0.0, 0.0, 1.0), 5, 5) }
    let teal = v(0.05, 0.23, 0.24); k.vary = 0.12; k.inkv(teal); let s = k.m[CLOTH].positions.len(); k.m[CLOTH].push_mesh(bloodshot.mesh_torus(0.082, 0.036, 30, 10), bloodshot.Transform3D.at(v(0.005, 1.352, 0.012)).scaled(1.0, 1.15, 1.0)); k.done(CLOTH, s)
    for q in [(0.0f32, 0.52f32, 0.0f32), (-0.035, 0.40, 0.035)] { k.sheet(CLOTH, 40, 6, |u, t| v(0.06 + q.1 * u, 1.345 + q.0 + (t - 0.5) * (0.075 + 0.02 * u) + 0.045 * sinf(u * 8.0 + q.2 * 60.0) * u + 0.06 * u, 0.07 + q.2 - 0.05 * u + 0.03 * sinf(u * 8.0 + 1.2 + t)), |p| if ((p.x * 24.0).to_i32() % 4i32) == 0i32 { v(0.60, 0.56, 0.44) } else { v(0.05, 0.23, 0.24) }) }
}
priv fn wheel(mut k: Kit) {
    let r = 11.0f32; let y = 13.0f32; let n = 16u64; let paint = v(0.60, 0.57, 0.50)
    for z in [-0.8f32, 0.8] {
        k.inkv(if z > 0.0 { paint } else { paint.mul(0.62) }); k.vary = 0.3
        for q in [(r, 0.085f32), (r - 0.85, 0.06), (r * 0.52, 0.05), (1.15, 0.12)] { let s = k.m[METAL].positions.len(); k.m[METAL].push_mesh(bloodshot.mesh_torus(q.0, q.1, 160, 8), bloodshot.Transform3D.at(v(0.0, y, z)).pitch(PI * 0.5)); k.done(METAL, s) }
        for j in 0..n { let a = (j.to_f32() + 0.5) * 2.0 * PI / n.to_f32(); let d = v(cosf(a), sinf(a), 0.0); let e = v(-d.y, d.x, 0.0); let o = v(0.0, y, z); let o2 = v(0.0, y, z * 0.7)
            k.ln(METAL, o2.add(d.mul(1.1)).add(e.mul(0.16)), o.add(d.mul(r)).add(e.mul(0.05)), 0.036); k.ln(METAL, o2.add(d.mul(1.1)).sub(e.mul(0.16)), o.add(d.mul(r)).sub(e.mul(0.05)), 0.036)
            let b = a + PI / n.to_f32(); let c = v(cosf(b), sinf(b), 0.0); let a2 = a + 2.0 * PI / n.to_f32(); let d2 = v(cosf(a2), sinf(a2), 0.0)
            k.ln(METAL, o.add(d.mul(r)), o.add(c.mul(r - 0.85)), 0.03); k.ln(METAL, o.add(c.mul(r - 0.85)), o.add(d2.mul(r)), 0.03); k.ln(METAL, o.add(d.mul(r * 0.52)), o.add(d2.mul(r - 0.85)), 0.018); k.ln(METAL, o.add(d2.mul(r * 0.52)), o.add(d.mul(r - 0.85)), 0.018) }
    }
    k.ink(0.40, 0.09, 0.06); k.tb(METAL, v(0.0, y, -1.2), v(0.0, y, 1.25), 0.55, 0.55); k.ink(0.56, 0.40, 0.12); k.ring(METAL, 0.0, y, 1.25, 0.42, 0.06); for j in 0..12u64 { let a = j.to_f32() * PI / 6.0; k.ink(0.56, 0.40, 0.12); k.el(METAL, 0.30 * cosf(a), y + 0.30 * sinf(a), 1.27, 0.05, 0.05, 0.04) }
    // dead bulbs round the rim
    k.vary = 0.1; for j in 0..96u64 { let a = j.to_f32() * 2.0 * PI / 96.0; k.inkv([v(0.42, 0.36, 0.26), v(0.34, 0.12, 0.09), v(0.13, 0.24, 0.27)][j % 3]); k.el2(GLASS, (r - 0.42) * cosf(a), y + (r - 0.42) * sinf(a), 0.86, 0.075, 0.075, 0.075) }
    // gondolas, sheeted and roped for the winter
    let hue: [bloodshot.V3; 4] = [v(0.44, 0.10, 0.07), v(0.10, 0.25, 0.30), v(0.56, 0.38, 0.10), v(0.27, 0.38, 0.29)]
    for j in 0..n {
        let a = j.to_f32() * 2.0 * PI / n.to_f32() + PI / n.to_f32() * 0.0; let p = v(r * cosf(a), y + r * sinf(a), 0.0); let w = 0.10 * sinf(j.to_f32() * 1.7) + 0.06; k.vary = 0.22
        k.ink(0.16, 0.07, 0.04); k.tb(METAL, p.add(v(0.0, 0.0, -0.95)), p.add(v(0.0, 0.0, 0.95)), 0.07, 0.07)
        k.xf(bloodshot.transform_axis_angle(v(0.0, 0.0, 1.0), w)); k.x = bloodshot.Transform3D { x: k.x.x, y: k.x.y, z: k.x.z, origin: p }
        k.ink(0.20, 0.09, 0.05); k.st(METAL, v(-0.55, -0.62, 0.72), v(0.0, 0.0, 0.72), 0.03, 0.03); k.st(METAL, v(0.55, -0.62, 0.72), v(0.0, 0.0, 0.72), 0.03, 0.03)
        let c = hue[j % 4]; k.inkv(c); k.turn(SMOOTH, [pf(0.0, -1.95), pf(0.42, -1.92), pf(0.66, -1.72), pf(0.78, -1.40), pf(0.82, -1.15), pf(0.86, -1.10), pf(0.80, -1.06), pf(0.0, -1.06)], 0.0, 0.0, 0.0, 24); k.ink(0.60, 0.56, 0.46); k.turn(SMOOTH, [pf(0.80, -1.34), pf(0.835, -1.32), pf(0.84, -1.24), pf(0.81, -1.22)], 0.0, 0.0, 0.0, 24)
        if j % 5 != 3 { k.inkv(v(0.25, 0.24, 0.20).mul(0.8 + 0.4 * rnd(j))); k.turn(CLOTH, [pf(0.88, -1.22), pf(0.87, -1.04), pf(0.62, -0.72), pf(0.30, -0.58), pf(0.0, -0.55)], 0.0, 0.0, 0.0, 11); k.ink(0.45, 0.38, 0.25); k.turn(SOLID, [pf(0.875, -1.13), pf(0.90, -1.115), pf(0.875, -1.10)], 0.0, 0.0, 0.0, 20) }
        else { k.inkv(c.mul(0.9)); k.turn(CLOTH, [pf(0.92, -0.66), pf(0.86, -0.56), pf(0.45, -0.30), pf(0.0, -0.18)], 0.0, 0.0, 0.0, 14); k.ink(0.2, 0.09, 0.05); for s in [-0.7f32, 0.7] { k.ln(METAL, v(s, -1.1, 0.0), v(s, -0.55, 0.0), 0.03) } }
        k.home()
    }
}
priv fn wheelframe(mut k: Kit) {
    let y = 13.0f32; let c = v(0.34, 0.085, 0.06); k.vary = 0.3
    for z in [-1.7f32, 1.7] { for s in [-1.0f32, 1.0] {
        let f = if z > 0.0 { 1.0f32 } else { 0.6 }; k.inkv(c.mul(f)); let a = v(s * 6.2, 0.6, z * 1.5); let b = v(s * 0.35, y + 0.1, z); let in_ = v(s * -0.55, 0.0, 0.0)
        k.st(METAL, a, b, 0.12, 0.16); k.st(METAL, a.add(v(s * -1.15, 0.0, 0.0)), b.add(v(0.0, -0.5, 0.0)), 0.07, 0.09)
        for j in 0..11u64 { let t0 = j.to_f32() / 12.0; let t1 = (j.to_f32() + 1.0) / 12.0; k.inkv(c.mul(f * (0.8 + 0.3 * rnd(j)))); k.ln(METAL, a.lerp(b, t0), a.add(v(s * -1.15, 0.0, 0.0)).lerp(b.add(v(0.0, -0.5, 0.0)), t1), 0.05); k.ln(METAL, a.add(v(s * -1.15, 0.0, 0.0)).lerp(b.add(v(0.0, -0.5, 0.0)), t0), a.lerp(b, t0), 0.04) }
        let _q = in_
    }; k.inkv(c.mul(0.8)); k.st(METAL, v(-4.1, 4.9, z * 1.32), v(4.1, 4.9, z * 1.32), 0.07, 0.10); k.st(METAL, v(-2.35, 8.7, z * 1.15), v(2.35, 8.7, z * 1.15), 0.06, 0.08) }
    k.ink(0.40, 0.09, 0.06); k.turn(METAL, [pf(0.0, 0.0), pf(0.1, 0.0)], 0.0, 0.0, 0.0, 6); k.tb(METAL, v(0.0, y, 1.4), v(0.0, y, 2.15), 0.42, 0.42); k.ink(0.56, 0.40, 0.12); k.tb(METAL, v(0.0, y, 2.14), v(0.0, y, 2.22), 0.26, 0.24)
    // decking on trestles, skirting boards, steps
    k.vary = 0.2; for j in 0..52u64 { let x = -8.0 + 0.308 * j.to_f32(); let g = 0.8 + 0.4 * rnd(j); k.ink(0.24 * g, 0.20 * g, 0.155 * g); k.bb(SOLID, x, 0.62, -3.0, x + 0.295, 0.72, 3.4, 0.01) }
    for j in 0..32u64 { let x = -8.0 + 0.5 * j.to_f32(); if x > -1.1 && x < 0.9 { continue }; let g = 0.85 + 0.3 * rnd(j + 60); k.inkv(if j % 2 == 0 { v(0.44 * g, 0.11 * g, 0.075 * g) } else { v(0.58 * g, 0.54 * g, 0.44 * g) }); k.bb(SOLID, x + 0.01, -0.2, 3.2, x + 0.49, 0.64, 3.28, 0.015) }
    k.ink(0.28, 0.23, 0.17); for j in 0..3u64 { k.bb(SOLID, -0.98, -0.1 + 0.22 * j.to_f32(), 4.2 - 0.3 * j.to_f32(), 0.98, 0.0 + 0.22 * j.to_f32() + 0.04, 4.5 - 0.3 * j.to_f32(), 0.01) }
    // chain across the steps, pay box with the shutter down
    k.ink(0.56, 0.42, 0.14); for x in [-1.05f32, 1.05] { k.tb(METAL, v(x, 0.7, 3.2), v(x, 1.75, 3.2), 0.045, 0.045); k.el(METAL, x, 1.80, 3.2, 0.075, 0.075, 0.075) }; k.cb(METAL, v(-1.05, 1.62, 3.2), v(1.05, 1.62, 3.2), 0.26, 0.028); k.ink(0.60, 0.56, 0.46); k.bb(SOLID, -0.38, 1.02, 3.22, 0.38, 1.40, 3.27, 0.02); k.ink(0.40, 0.08, 0.05); k.st(SOLID, v(-0.26, 1.12, 3.29), v(0.26, 1.30, 3.29), 0.012, 0.035); k.st(SOLID, v(-0.26, 1.30, 3.29), v(0.26, 1.12, 3.29), 0.012, 0.035)
    let b = 4.3f32; for j in 0..8u64 { let x = b + 0.25 * j.to_f32(); k.inkv(if j % 2 == 0 { v(0.42, 0.10, 0.07) } else { v(0.58, 0.54, 0.44) }); k.bb(SOLID, x, 0.7, 1.6, x + 0.245, 1.75, 3.0, 0.01); k.bb(SOLID, x, 2.55, 1.6, x + 0.245, 3.0, 3.0, 0.01) }
    for j in 0..9u64 { k.ink(0.19, 0.22, 0.225); k.bb(METAL, b + 0.12, 1.77 + 0.087 * j.to_f32(), 2.9, b + 1.88, 1.85 + 0.087 * j.to_f32(), 2.97, 0.015) }; k.ink(0.57, 0.53, 0.43); k.bb(SOLID, b, 1.7, 2.88, b + 0.12, 2.6, 3.03, 0.01); k.bb(SOLID, b + 1.88, 1.7, 2.88, b + 2.0, 2.6, 3.03, 0.01)
    k.sheet(CLOTH, 40, 8, |u, t| { let x = mixf(b - 0.35, b + 2.35, u); v(mixf(x, b + 1.0, 0.72 * t), 3.0 + 0.95 * powf(t, 1.3) - (if t < 0.1 { 0.07 * ab(sinf(u * PI * 9.0)) } else { 0.0 }), 3.3 - 1.0 * t) }, |p| if ((p.x - b + 3.0 + (p.x - b - 1.0) * (p.y - 3.0) * 1.1) / 0.30).to_u64() % 2 == 0 { v(0.42, 0.10, 0.07) } else { v(0.58, 0.54, 0.44) }); k.ink(0.56, 0.40, 0.12); k.el(METAL, b + 1.0, 4.02, 2.3, 0.08, 0.12, 0.08)
}
priv fn ground(mut k: Kit, kind: u64) fails { bloodshot.Error } {
    let w = 2.7f32
    if kind == 0 {
        // shingle: flint, chalk, brick, all rounded
        k.ink(0.10, 0.09, 0.075); k.bx(SOLID, -w, -w, -0.2, w, w, -0.02)
        let hue: [bloodshot.V3; 7] = [v(0.40, 0.29, 0.165), v(0.27, 0.215, 0.15), v(0.18, 0.18, 0.195), v(0.52, 0.47, 0.38), v(0.33, 0.215, 0.115), v(0.10, 0.105, 0.125), v(0.42, 0.17, 0.095)]
        for j in 0..5200u64 { let x = -w + 2.0 * w * rnd(j * 6 + 1); let y = -w + 2.0 * w * rnd(j * 6 + 2); let r = 0.028 + 0.075 * powf(rnd(j * 6 + 3), 2.6); let g = 0.75 + 0.5 * rnd(j * 6 + 4); let e = 0.65 + 0.35 * rnd(j * 6 + 5); k.vary = 0.25; k.inkv(hue[(rnd(j * 6 + 6) * 6.99).to_u64()].mul(g)); let s = k.m[SMOOTH].positions.len(); k.m[SMOOTH].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 2u32), bloodshot.Transform3D.at(v(x, y, r * 0.35 + 0.03 * rnd(j))).rotated_about(v(0.0, 0.0, 1.0), rnd(j + 9) * 3.1).scaled(r, r * e, r * 0.5)); k.done(SMOOTH, s) }
    } else if kind == 1 {
        k.sdf(SMOOTH, F { kind: 4 }, v(-w, -w, -0.25), v(w, w, 0.25), 0.018, |p, _n| { let c = mixv(v(0.13, 0.115, 0.095), v(0.31, 0.265, 0.19), sst(-0.03, 0.06, p.z)); c = c.mul(0.9 + 0.25 * f3(p.x * 6.0, p.y * 6.0, 0.0, 3u32)); mixv(c, v(0.075, 0.09, 0.10), 0.8 * sst(-0.002, -0.022, p.z)) })?
        for j in 0..150u64 { let x = -w + 2.0 * w * rnd(j * 6 + 1); let y = -w + 2.0 * w * rnd(j * 6 + 2); let r = 0.012 + 0.03 * powf(rnd(j * 6 + 3), 3.0); k.inkv(if j % 3 == 0 { v(0.58, 0.55, 0.48) } else { v(0.16, 0.15, 0.15) }); k.el2(SMOOTH, x, y, 0.03, r * 1.3, r, r) }
    } else {
        // cliff-top turf, chalk showing through
        k.sheet(SOLID, 160, 160, |u, t| { let x = mixf(-w, w, u); let y = mixf(-w, w, t); v(x, y, 0.05 * f3(x * 1.1, y * 1.1, 2.0, 4u32)) }, |p| mixv(v(0.085, 0.105, 0.035), v(0.58, 0.55, 0.47), sst(0.14, 0.30, f3(p.x * 0.9 + 5.0, p.y * 1.2, 1.0, 4u32))))
        for j in 0..30000u64 { let x = -w + 2.0 * w * rnd(j * 6 + 1); let y = -w + 2.0 * w * rnd(j * 6 + 2); if f3(x * 0.9 + 5.0, y * 1.2, 1.0, 4u32) > 0.18 { continue }; let g = 0.6 + 0.8 * rnd(j * 6 + 3); let m = 0.5 + 0.9 * f3(x * 0.6, y * 0.6, 9.0, 3u32); k.blade(LEAF, v(x, y, 0.02), 0.10 + 0.14 * rnd(j * 6 + 4), 0.018, 0.35 + 0.5 * sr(j * 6 + 5), 0.5, mixv(v(0.115 * g, 0.165 * g, 0.045 * g), v(0.33 * g, 0.275 * g, 0.105 * g), m)) }
        for j in 0..130u64 { let x = -w + 2.0 * w * rnd(j * 6 + 1); let y = -w + 2.0 * w * rnd(j * 6 + 2); k.inkv(if j % 3 == 0 { v(0.58, 0.26, 0.38) } else if j % 3 == 1 { v(0.66, 0.64, 0.56) } else { v(0.66, 0.44, 0.05) }); k.el2(LEAF, x, y, 0.16, 0.022, 0.022, 0.02) }
    }
}
priv fn model(mut k: Kit, card: u32) fails { bloodshot.Error } {
    if card == 0u32 { mole(mut k) } else if card == 1u32 { crane(mut k) } else if card == 2u32 { boat(mut k, 0) } else if card == 3u32 { boat(mut k, 1) }
    else if card == 4u32 { groyne(mut k) } else if card == 5u32 { wreck(mut k) } else if card == 6u32 { seawall(mut k, false) } else if card == 7u32 { seawall(mut k, true) }
    else if card == 8u32 { promlamp(mut k) } else if card == 9u32 { mast(mut k) } else if card == 10u32 { gorse(mut k) } else if card == 11u32 { thrift(mut k) } else if card == 12u32 { thorn(mut k) }
    else if card == 13u32 { maud(mut k)? } else if card == 14u32 { wheel(mut k) } else if card == 15u32 { wheelframe(mut k) } else if card <= 18u32 { ground(mut k, (card - 16u32).to_u64())? }
}
