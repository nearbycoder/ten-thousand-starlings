/// One lit coach. x is its left end; rails are at y = 0.
priv fn Kit.coach(mut k: Kit, x: f32, len: f32, cab: i64, seed: u64) {
    let e = x + len; let maroon = v(0.215, 0.026, 0.030); let cream = v(0.66, 0.54, 0.34)
    k.ink(0.030, 0.028, 0.030); k.bb(FLAT, x + 0.1, 0.62, -1.2, e - 0.1, 0.98, 1.12, 0.03)
    for b in 0..2 {
        let q = if b == 0 { x + 2.1 } else { e - 2.1 }
        k.ink(0.040, 0.038, 0.040); k.bb(IRON, q - 1.25, 0.42, 0.7, q + 1.25, 0.70, 1.0, 0.05); k.bb(IRON, q - 0.45, 0.30, 0.8, q + 0.45, 0.58, 1.1, 0.05)
        for w in 0..2 { let c = q - 0.82 + 1.64 * w.to_f32(); k.ink(0.055, 0.050, 0.048); k.tb(IRON, v(c, 0.45, 0.6), v(c, 0.45, 0.88), 0.45, 0.43); k.ink(0.12, 0.10, 0.09); k.tb(IRON, v(c, 0.45, 0.88), v(c, 0.45, 1.02), 0.13, 0.11) }
    }
    k.ink(0.045, 0.042, 0.043); for i in 0..3 { let q = mixf(x + 4.4, e - 5.2, i.to_f32() * 0.5); k.bb(IRON, q, 0.32, 0.4, q + 0.9 + 0.3 * rnd(seed + i), 0.66, 0.9, 0.04) }
    k.c = maroon; k.bb(PAINT, x + 0.04, 0.92, -1.3, e - 0.04, 2.02, 1.34, 0.05)
    k.c = cream; k.bx(PAINT, x + 0.05, 1.96, -1.3, e - 0.05, 3.02, 1.30)
    k.ink(0.70, 0.46, 0.13); k.bx(PAINT, x + 0.05, 1.93, 1.2, e - 0.05, 1.975, 1.355); k.bx(PAINT, x + 0.05, 1.12, 1.2, e - 0.05, 1.145, 1.352)
    // roof, a flattened half round with vents
    k.ink(0.20, 0.205, 0.215)
    let pr = Vec.with_capacity<bloodshot.Point2>(20)
    k.quad(FLAT, v(x + 0.03, 3.00, 1.40), v(e - 0.03, 3.00, 1.40), v(e - 0.03, 3.22, 1.18), v(x + 0.03, 3.22, 1.18)); k.quad(FLAT, v(x + 0.03, 3.22, 1.18), v(e - 0.03, 3.22, 1.18), v(e - 0.03, 3.42, 0.62), v(x + 0.03, 3.42, 0.62)); k.quad(FLAT, v(x + 0.03, 3.42, 0.62), v(e - 0.03, 3.42, 0.62), v(e - 0.03, 3.48, 0.0), v(x + 0.03, 3.48, 0.0))
    k.ink(0.10, 0.10, 0.11); k.ln(IRON, v(x + 0.03, 3.00, 1.40), v(e - 0.03, 3.00, 1.40), 0.03)
    for i in 0..6 { let q = mixf(x + 0.9, e - 0.9, i.to_f32() / 5.0); k.ink(0.13, 0.13, 0.14); k.bb(FLAT, q - 0.17, 3.40, -0.1, q + 0.17, 3.60, 0.3, 0.05) }
    let _ = pr
    // windows and doors
    let n = 6u64
    for i in 0..n {
        let c = mixf(x + 1.45, e - 1.45, i.to_f32() / (n - 1).to_f32())
        if i == 1 || i == 4 {
            k.ink(0.10, 0.012, 0.014); k.bx(PAINT, c - 0.44, 1.0, 1.2, c - 0.42, 2.96, 1.362); k.bx(PAINT, c + 0.42, 1.0, 1.2, c + 0.44, 2.96, 1.362)
            k.white(); k.pic(LIT, c - 0.29, 2.10, c + 0.29, 2.80, 1.345, 5.0 + 0.2, 0.2, 9.0, 3.0, false); k.ink(0.75, 0.52, 0.18); k.ln(FLAT, v(c + 0.33, 1.62, 1.37), v(c + 0.33, 1.84, 1.37), 0.016)
        } else {
            k.white(); k.pic(LIT, c - 0.66, 2.08, c + 0.66, 2.84, 1.345, if i % 2 == 0 { 0.0 } else { 2.0 }, 1.0, 4.0, 6.0, i % 2 == 1)
            k.c = v(0.24, 0.12, 0.05); k.bx(PAINT, c - 0.66, 2.62, 1.2, c + 0.66, 2.655, 1.37); k.bx(PAINT, c - 0.02, 2.62, 1.2, c + 0.02, 2.84, 1.37)
            // heads: reading, sleeping, looking out
            if rnd(seed * 7 + i) > 0.25 { let o = (rnd(seed * 3 + i) - 0.5) * 0.6; k.ink(0.055, 0.030, 0.022); k.el(FLAT, c + o, 2.36, 1.36, 0.105, 0.135, 0.02); k.el(FLAT, c + o, 2.10, 1.36, 0.23, 0.13, 0.018); if i == 3 { k.ink(0.42, 0.36, 0.26); k.bx(FLAT, c + o + 0.14, 2.10, 1.35, c + o + 0.42, 2.34, 1.372) } }
        }
        let hw = if i == 1 || i == 4 { 0.31f32 } else { 0.68 }
        k.c = v(0.34, 0.17, 0.07); k.bx(PAINT, c - hw, 2.04, 1.2, c + hw, 2.09, 1.375); k.bx(PAINT, c - hw, 2.82, 1.2, c + hw, 2.87, 1.375); k.bx(PAINT, c - hw, 2.04, 1.2, c - hw + 0.04, 2.87, 1.375); k.bx(PAINT, c + hw - 0.04, 2.04, 1.2, c + hw, 2.87, 1.375)
    }
    if cab != 0 {
        let q = if cab < 0 { x } else { e }; let d = if cab < 0 { -1.0f32 } else { 1.0 }
        k.c = maroon; k.bb(PAINT, std.f32.min(q, q + d * 0.32), 0.95, -1.2, std.f32.max(q, q + d * 0.32), 2.3, 1.2, 0.10); k.c = cream; k.bb(PAINT, std.f32.min(q, q + d * 0.22), 2.2, -1.2, std.f32.max(q, q + d * 0.22), 3.2, 1.15, 0.12)
        k.white(); k.sp(BULB, q + d * 0.34, 1.32, 0.86, 0.10); k.ink(0.03, 0.03, 0.03); k.ln(IRON, v(q + d * 0.2, 0.98, 0.7), v(q + d * 0.62, 0.98, 0.7), 0.09); k.tb(IRON, v(q + d * 0.58, 0.98, 0.7), v(q + d * 0.68, 0.98, 0.7), 0.20, 0.20)
        // a lamp glow for the driver
        k.white(); k.pic(LIT, std.f32.min(q - d * 0.25, q - d * 0.78), 2.12, std.f32.max(q - d * 0.25, q - d * 0.78), 2.82, 1.346, 3.0, 1.0, 4.0, 6.0, false)
    }
}
priv fn card_train(mut k: Kit) {
    k.coach(0.4, 12.0, -1, 1); k.coach(12.8, 12.0, 0, 2); k.coach(25.2, 12.0, 1, 3)
    for i in 0..2 { let x = 12.4 + 12.4 * i.to_f32(); k.ink(0.025, 0.024, 0.026); k.bb(FLAT, x - 0.02, 0.95, -0.7, x + 0.42, 3.10, 0.75, 0.05); for j in 0..5 { k.bx(FLAT, x + 0.03 + 0.08 * j.to_f32(), 0.95, 0.7, x + 0.07 + 0.08 * j.to_f32(), 3.05, 0.80) } }
}
priv fn card_lamp(mut k: Kit) {
    k.ink(0.022, 0.050, 0.042)
    k.turn(IRON, [pf(0.0, 0.0), pf(0.24, 0.0), pf(0.24, 0.10), pf(0.20, 0.14), pf(0.185, 0.60), pf(0.21, 0.63), pf(0.21, 0.69), pf(0.14, 0.75), pf(0.115, 0.98), pf(0.135, 1.02), pf(0.13, 1.08), pf(0.075, 1.15), pf(0.052, 3.30), pf(0.078, 3.34), pf(0.085, 3.42), pf(0.050, 3.48), pf(0.045, 3.66), pf(0.095, 3.78), pf(0.095, 3.82), pf(0.0, 3.82)], 0.0, 0.0, 0.0, 24)
    for i in 0..8 { let a = PI * i.to_f32() / 4.0 + 0.2; k.ln(IRON, v(0.072 * cosf(a), 1.15, 0.072 * sinf(a)), v(0.052 * cosf(a), 3.28, 0.052 * sinf(a)), 0.012); k.bb(IRON, 0.178 * cosf(a) - 0.035, 0.20, 0.178 * sinf(a) - 0.035, 0.178 * cosf(a) + 0.035, 0.54, 0.178 * sinf(a) + 0.035, 0.015) }
    // ladder rest and scrolls
    k.ln(IRON, v(-0.46, 3.26, 0.0), v(0.46, 3.26, 0.0), 0.022); k.sp(IRON, -0.48, 3.26, 0.0, 0.042); k.sp(IRON, 0.48, 3.26, 0.0, 0.042)
    for s in 0..2 { let d = if s == 0 { 1.0f32 } else { -1.0 }; k.ring(IRON, d * 0.15, 3.10, 0.0, 0.085, 0.013); k.ring(IRON, d * 0.31, 3.17, 0.0, 0.055, 0.011) }
    // lantern: four sloping panes, a hood, a crown
    k.white(); k.at(0.0, 0.0, 0.0, 0.42)
    k.turn(BULB, [pf(0.0, 3.90), pf(0.17, 3.90), pf(0.285, 4.44), pf(0.0, 4.44)], 0.0, 0.0, 0.0, 4)
    k.ink(0.022, 0.050, 0.042)
    for i in 0..4 { let a = PI * 0.5 * i.to_f32(); k.ln(IRON, v(0.18 * cosf(a), 3.88, -0.18 * sinf(a)), v(0.30 * cosf(a), 4.46, -0.30 * sinf(a)), 0.017) }
    k.turn(IRON, [pf(0.0, 3.82), pf(0.20, 3.86), pf(0.21, 3.91), pf(0.0, 3.92)], 0.0, 0.0, 0.0, 4)
    k.turn(IRON, [pf(0.0, 4.43), pf(0.33, 4.43), pf(0.34, 4.48), pf(0.21, 4.62), pf(0.13, 4.72), pf(0.13, 4.82), pf(0.165, 4.84), pf(0.10, 4.92), pf(0.0, 4.95)], 0.0, 0.0, 0.0, 4)
    k.home(); k.ink(0.022, 0.050, 0.042); k.ln(IRON, v(0.0, 4.9, 0.0), v(0.0, 5.10, 0.0), 0.014); k.sp(IRON, 0.0, 5.02, 0.0, 0.034)
}
/// Two boats, two liveries: 0 Marigold, 1 Kingfisher with her winter fuel on the roof.
priv fn card_boat(mut k: Kit, seed: u64) {
    let frame = if seed == 0 { v(0.040, 0.125, 0.070) } else { v(0.215, 0.040, 0.034) }; let panel = if seed == 0 { v(0.34, 0.032, 0.026) } else { v(0.022, 0.075, 0.150) }; let strake = if seed == 0 { v(0.46, 0.055, 0.035) } else { v(0.52, 0.36, 0.13) }
    // hull, bow to the right
    let n = 60u64
    let blk = v(0.022, 0.022, 0.027)
    let me = bloodshot.Mesh3D {}
    for i in 0..n + 1 {
        let u = i.to_f32() / n.to_f32(); let x = mixf(-0.3, 18.2, u)
        let bow = c01((u - 0.80) / 0.20); let aft = c01((0.10 - u) / 0.10)
        let w = 1.04 * std.f32.sqrt(std.f32.max(0.002, 1.0 - bow * bow * bow)) * std.f32.sqrt(std.f32.max(0.02, 1.0 - 0.85 * aft * aft))
        let top = 0.78 + 0.46 * bow * bow + 0.10 * aft
        let nx = 0.8 * bow * bow - 0.6 * aft
        for j in 0..5 { let t = j.to_f32() / 4.0; me.vertex(v(x + 0.5 * bow * bow * t, mixf(-0.45, top, t), w), v(nx, 0.0, 1.0).unit(), u * 18.0 * 0.35, t * 0.4) }
    }
    for i in 0..n { for j in 0..4 { let a = i * 5 + j; me.triangle(a, a + 5, a + 6); me.triangle(a, a + 6, a + 1) } }
    k.c = blk
    let s = k.m[PAINT].positions.len(); k.m[PAINT].push_mesh(me, bloodshot.Transform3D {}); k.done(PAINT, s)
    // rubbing strakes and rust
    for r in 0..2 { let last = v(0.0, 0.0, 0.0); for i in 0..n + 1 { let u = i.to_f32() / n.to_f32(); let bow = c01((u - 0.80) / 0.20); let aft = c01((0.10 - u) / 0.10); let w = 1.04 * std.f32.sqrt(std.f32.max(0.002, 1.0 - bow * bow * bow)) * std.f32.sqrt(std.f32.max(0.02, 1.0 - 0.85 * aft * aft)); let p = v(mixf(-0.3, 18.2, u) + 0.5 * bow * bow * (if r == 0 { 1.0f32 } else { 0.6 }), (if r == 0 { 0.76f32 } else { 0.36 }) + 0.46 * bow * bow * (if r == 0 { 1.0f32 } else { 0.7 }) + 0.10 * aft, w + 0.02); if i > 0 { if r == 0 { k.c = strake } else { k.ink(0.05, 0.045, 0.045) }; k.ln(PAINT, last, p, if r == 0 { 0.045 } else { 0.035 }) }; last = p } }
    // rust weeps from the strakes and the scrapes of a hundred locks; a pale tide line where she sits
    for i in 0..95 { let x = 0.5 + 15.6 * rnd(i + 70); let top = if i % 3 == 0 { 0.74f32 } else { 0.35 }; let l = 0.08 + 0.26 * rnd(i + 170); let g = 0.6 + 0.7 * rnd(i + 270); k.ink(0.105 * g, 0.050 * g, 0.026 * g); k.tb(FLAT, v(x, top, 1.045), v(x + 0.02 * (rnd(i + 370) - 0.5), top - l, 1.043), 0.012 + 0.014 * rnd(i + 470), 0.002) }
    for i in 0..60 { let x = 0.5 + 15.4 * rnd(i + 570); let l = 0.15 + 0.7 * rnd(i + 670); let y = 0.08 + 0.05 * rnd(i + 770); let g = 0.6 + 0.6 * rnd(i + 870); k.ink(0.085 * g, 0.088 * g, 0.070 * g); k.tb(FLAT, v(x, y, 1.034), v(x + l, y + 0.01, 1.034), 0.008, 0.003) }
    // cabin side: red panels in green frames, cream lines
    let y0 = 0.80f32; let y1 = 1.92f32; let z = 0.86f32
    k.c = frame; k.bb(PAINT, 1.9, y0 - 0.1, -0.86, 14.2, y1, z, 0.05)
    k.ink(0.13, 0.14, 0.15); k.bb(PAINT, 1.75, y1 - 0.02, -0.92, 14.35, y1 + 0.07, z + 0.08, 0.03); k.ink(0.64, 0.50, 0.24); k.ln(PAINT, v(1.9, y1 - 0.06, z + 0.02), v(14.2, y1 - 0.06, z + 0.02), 0.022)
    let ps: [f32; 6] = [2.05, 4.35, 6.35, 8.9, 11.1, 14.05]
    for i in 0..5 {
        let a = ps[i] + 0.05; let b = ps[i + 1] - 0.05
        k.ink(0.72, 0.56, 0.26); k.bx(PAINT, a, y0 + 0.06, 0.7, b, y1 - 0.14, z + 0.012); k.c = panel; k.bx(PAINT, a + 0.045, y0 + 0.105, 0.7, b - 0.045, y1 - 0.185, z + 0.018)
    }
    k.white(); k.pic(SIGN, 6.46, y0 + 0.18, 8.80, y1 - 0.26, z + 0.024, 0.0, if seed == 0 { 4.0 } else { 7.0 }, 2.0, 16.0, false)
    // portholes
    let ph: [f32; 7] = [3.0, 3.75, 5.05, 5.75, 9.6, 10.4, 12.55]
    for i in 0..7 { let c = if i == 6 { 12.95f32 } else { ph[i] }; k.ink(0.62, 0.40, 0.12); k.ring(IRON, c, 1.40, z + 0.03, 0.215, 0.038); k.white(); k.pic(LIT, c - 0.152, 1.248, c + 0.152, 1.552, z + 0.026, 1.0 + 0.2 * i.to_f32(), 1.0, 8.0, 5.0, false); k.pic(LIT, c - 0.19, 1.33, c + 0.19, 1.47, z + 0.0265, 1.0 + 0.2 * i.to_f32(), 1.0, 8.0, 9.0, false); k.pic(LIT, c - 0.07, 1.21, c + 0.07, 1.59, z + 0.0268, 1.4 + 0.2 * i.to_f32(), 1.0, 11.0, 5.0, false) }
    // roses in every panel end and a castle on the door
    let rx: [f32; 6] = [2.40, 6.02, 9.10, 10.85, 11.45, 13.65]
    for i in 0..6 { for j in 0..3 {
        let x = rx[i] + 0.0 + 0.10 * (j.to_f32() - 1.0); let y = 1.10 + 0.24 * j.to_f32() + 0.03 * rnd(i + j)
        k.ink(0.05, 0.20, 0.06); for l in 0..4 { let a = 0.8 + 1.57 * l.to_f32() + j.to_f32(); k.el(FLAT, x + 0.115 * cosf(a), y + 0.10 * sinf(a), z + 0.022, 0.060, 0.034, 0.008) }
        let c = if (i + j) % 3 == 0 { v(0.86, 0.72, 0.30) } else if (i + j) % 3 == 1 { v(0.80, 0.13, 0.10) } else { v(0.84, 0.70, 0.62) }
        k.c = c.mul(0.55); k.el(FLAT, x, y, z + 0.024, 0.082, 0.082, 0.012); k.c = c; for l in 0..5 { let a = 1.2566 * l.to_f32() + 0.4; k.el(FLAT, x + 0.042 * cosf(a), y + 0.042 * sinf(a), z + 0.036, 0.034, 0.024, 0.008) }; k.c = c.mul(1.15).clamp(v(0.0, 0.0, 0.0), v(1.0, 1.0, 1.0)); k.sp(FLAT, x, y, z + 0.036, 0.022)
    } }
    k.ink(0.30, 0.42, 0.56); k.bx(PAINT, 11.85, 1.0, 0.8, 12.45, 1.70, z + 0.03); k.ink(0.12, 0.30, 0.10); k.bx(FLAT, 11.87, 1.02, 0.8, 12.43, 1.20, z + 0.036); k.ink(0.80, 0.74, 0.60); k.bx(FLAT, 12.0, 1.18, 0.8, 12.11, 1.48, z + 0.040); k.bx(FLAT, 12.22, 1.18, 0.8, 12.33, 1.42, z + 0.040); k.bx(FLAT, 12.0, 1.18, 0.8, 12.33, 1.32, z + 0.039); k.ink(0.56, 0.08, 0.05); k.cut(FLAT, [px(11.98, 1.48), px(12.13, 1.48), px(12.055, 1.60)], [], z + 0.042, 0.02, 0.0); k.cut(FLAT, [px(12.20, 1.42), px(12.35, 1.42), px(12.275, 1.54)], [], z + 0.042, 0.02, 0.0)
    // roof: chimney with brass, water cans, a bicycle, herbs, planks and pole
    k.ink(0.03, 0.03, 0.035); k.tb(IRON, v(3.2, 1.95, 0.2), v(3.2, 2.72, 0.2), 0.105, 0.10); k.ink(0.70, 0.45, 0.13); for i in 0..3 { let y = 2.12 + 0.20 * i.to_f32(); k.tb(IRON, v(3.2, y, 0.2), v(3.2, y + 0.05, 0.2), 0.118, 0.118) }; k.tb(IRON, v(3.2, 2.70, 0.2), v(3.2, 2.78, 0.2), 0.135, 0.125)
    for i in 0..2 { let x = 4.5 + 0.62 * i.to_f32(); let h = 0.40 - 0.08 * i.to_f32(); k.c = if i == 0 { v(0.40, 0.04, 0.03) } else { v(0.045, 0.15, 0.085) }; k.turn(PAINT, [pf(0.0, 0.0), pf(0.19, 0.0), pf(0.20, h * 0.55), pf(0.12, h * 0.75), pf(0.12, h), pf(0.14, h + 0.02), pf(0.0, h + 0.02)], x, 1.99, 0.3, 20); k.ink(0.80, 0.66, 0.30); k.turn(PAINT, [pf(0.195, h * 0.20), pf(0.207, h * 0.20), pf(0.207, h * 0.36), pf(0.195, h * 0.36)], x, 1.99, 0.3, 20); k.ink(0.62, 0.42, 0.14); k.st(PAINT, v(x + 0.17, 2.08, 0.3), v(x + 0.36, 2.36, 0.3), 0.02, 0.02); k.ink(0.82, 0.14, 0.10); k.sp(FLAT, x, 1.99 + h * 0.3, 0.50, 0.05); k.sp(FLAT, x - 0.09, 1.99 + h * 0.3, 0.48, 0.04); k.sp(FLAT, x + 0.09, 1.99 + h * 0.3, 0.48, 0.04) }
    for i in 0..3 { let x = 6.6 + 0.95 * i.to_f32(); k.ink(0.36, 0.17, 0.075); k.bb(FLAT, x - 0.40, 1.98, 0.2, x + 0.40, 2.18, 0.5, 0.03); for j in 0..22 { let a = (rnd(i * 50 + j) - 0.5) * 1.9; let g = 0.7 + 0.6 * rnd(j + i * 9); k.ink(0.09 * g, 0.19 * g, 0.055 * g); let b = x - 0.34 + 0.68 * rnd(i * 60 + j + 7); k.tb(FLAT, v(b, 2.15, 0.35), v(b + 0.22 * a, 2.15 + 0.16 + 0.20 * rnd(j * 3 + i), 0.36), 0.016, 0.006); if j % 4 == 0 { k.ink(0.80, 0.30, 0.09); k.sp(FLAT, b + 0.2 * a, 2.36, 0.4, 0.038) } } }
    if seed == 0 {
        for w in 0..2 { let c = 10.5 + 1.02 * w.to_f32(); k.ink(0.04, 0.04, 0.045); k.ring(IRON, c, 2.31, 0.3, 0.315, 0.017); for i in 0..8 { let a = PI * i.to_f32() / 8.0; k.ln(IRON, v(c - 0.31 * cosf(a), 2.31 - 0.31 * sinf(a), 0.3), v(c + 0.31 * cosf(a), 2.31 + 0.31 * sinf(a), 0.3), 0.0035) } }
        k.ink(0.05, 0.13, 0.24); k.ln(PAINT, v(10.5, 2.31, 0.3), v(10.86, 2.72, 0.3), 0.017); k.ln(PAINT, v(10.5, 2.31, 0.3), v(10.95, 2.30, 0.3), 0.015); k.ln(PAINT, v(10.95, 2.30, 0.3), v(10.80, 2.82, 0.3), 0.017); k.ln(PAINT, v(10.95, 2.30, 0.3), v(11.36, 2.76, 0.3), 0.018); k.ln(PAINT, v(10.85, 2.72, 0.3), v(11.34, 2.72, 0.3), 0.017); k.ln(PAINT, v(11.52, 2.31, 0.3), v(11.33, 2.88, 0.3), 0.017); k.ink(0.09, 0.045, 0.02); k.el(FLAT, 10.79, 2.85, 0.3, 0.12, 0.03, 0.05); k.ink(0.35, 0.36, 0.38); k.ln(IRON, v(11.33, 2.88, 0.3), v(11.20, 2.94, 0.42), 0.014)
    } else {
        // split logs under the edge of a sheet, three sacks of coal, a wheelbarrow upside down
        for r in 0..4 { for i in 0..17 - r { let g = 0.7 + 0.6 * rnd(i * 7 + r * 31 + 900); let rr = 0.062 + 0.014 * rnd(i + r * 13 + 910); let x = 9.9 + 0.066 * r.to_f32() + 0.132 * i.to_f32(); let y = 2.07 + 0.108 * r.to_f32(); k.ink(0.120 * g, 0.080 * g, 0.050 * g); k.tb(FLAT, v(x, y, 0.0), v(x, y, 0.50), rr, rr); k.ink(0.46 * g, 0.31 * g, 0.165 * g); k.tb(FLAT, v(x, y, 0.49), v(x, y, 0.512), rr * 0.86, rr * 0.86); k.ink(0.30 * g, 0.19 * g, 0.095 * g); k.tb(FLAT, v(x, y, 0.51), v(x, y, 0.516), rr * 0.36, rr * 0.36) } }
        for i in 0..3 { let x = 8.0 + 0.50 * i.to_f32(); let h = 0.44 + 0.06 * rnd(i + 930); k.ink(0.075, 0.066, 0.055); k.loft(FLAT, [x, 1.98, 0.25, 0.205, 0.20, x + 0.01, 2.10, 0.25, 0.225, 0.22, x - 0.01, 1.98 + h * 0.75, 0.25, 0.200, 0.19, x + 0.02, 1.98 + h, 0.25, 0.085, 0.08, x + 0.03, 2.06 + h, 0.25, 0.120, 0.11, x + 0.03, 2.07 + h, 0.25, 0.02, 0.02], 0.10, i.to_f32()); k.ink(0.40, 0.33, 0.20); k.turn(FLAT, [pf(0.080, 0.0), pf(0.100, 0.012), pf(0.080, 0.024)], x + 0.02, 1.97 + h, 0.25, 14) }
    }
    k.ink(0.42, 0.29, 0.14); k.ln(FLAT, v(12.0, 2.03, 0.5), v(16.2, 2.05, 0.5), 0.035); k.ink(0.40, 0.24, 0.10); k.bx(FLAT, 12.1, 1.99, 0.0, 14.1, 2.04, 0.38)
    // cratch cloth and foredeck
    k.ink(0.062, 0.082, 0.080); k.cut(CLOTH, [px(14.2, 0.86), px(16.7, 1.02), px(16.15, 1.86), px(14.2, 1.94)], [], z - 0.05, 0.6, 0.03); k.ink(0.7, 0.62, 0.45); for i in 0..7 { k.ln(FLAT, v(14.4 + 0.33 * i.to_f32(), 0.90 + 0.02 * i.to_f32(), z), v(14.4 + 0.33 * i.to_f32(), 1.02 + 0.02 * i.to_f32(), z), 0.010) }
    k.white(); k.sp(BULB, 16.75, 1.42, 0.2, 0.105); k.ink(0.65, 0.42, 0.13); k.tb(IRON, v(16.52, 1.42, 0.2), v(16.72, 1.42, 0.2), 0.10, 0.14); k.ln(IRON, v(16.6, 1.1, 0.2), v(16.6, 1.35, 0.2), 0.025)
    k.ink(0.40, 0.32, 0.20); for i in 0..4 { k.ring(FLAT, 18.35 - 0.02 * i.to_f32(), 0.62 + 0.09 * i.to_f32(), 0.55, 0.10, 0.045) }
    // stern: slide hatch, tiller striped like a barber's pole, a figure with a mug
    k.ink(0.050, 0.10, 0.17); k.bb(PAINT, 1.35, 0.85, -0.5, 1.95, 1.98, 0.6, 0.04); k.ink(0.03, 0.03, 0.03); k.ln(IRON, v(-0.15, 0.7, 0.0), v(-0.15, 1.42, 0.0), 0.05); k.ln(IRON, v(-0.15, 1.42, 0.0), v(0.25, 1.60, 0.0), 0.04)
    for i in 0..8 { let a = i.to_f32() / 8.0; let b = (i.to_f32() + 1.0) / 8.0; if i % 2 == 0 { k.ink(0.80, 0.72, 0.52) } else { k.ink(0.44, 0.05, 0.035) }; k.ln(PAINT, v(mixf(0.25, 0.95, a), mixf(1.60, 1.72, a), 0.0), v(mixf(0.25, 0.95, b), mixf(1.60, 1.72, b), 0.0), 0.032) }
    if seed == 0 { k.person(0.80, 0.72, 0.3, 1.66, v(0.055, 0.080, 0.135), v(0.42, 0.13, 0.05), 1.0, 1.1) } else { k.person(0.78, 0.72, 0.3, 1.74, v(0.20, 0.115, 0.050), v(0.07, 0.08, 0.075), 1.0, 1.0) }; k.ink(0.8, 0.75, 0.62); k.tb(FLAT, v(1.08, 1.60, 0.5), v(1.08, 1.70, 0.5), 0.04, 0.045)
    for i in 0..4 { let x = 2.6 + 3.7 * i.to_f32(); k.ink(0.30, 0.24, 0.15); k.ln(FLAT, v(x, 0.78, 1.08), v(x, 0.36, 1.12), 0.012); for j in 0..7 { k.ink(0.23 - 0.02 * (j % 2).to_f32() * 3.0, 0.18 - 0.015 * (j % 2).to_f32() * 3.0, 0.115); k.tb(FLAT, v(x, 0.40 - 0.05 * j.to_f32(), 1.13), v(x, 0.355 - 0.05 * j.to_f32(), 1.13), 0.074, 0.070) } }
}
