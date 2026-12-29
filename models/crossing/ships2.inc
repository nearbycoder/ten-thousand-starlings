
// ---------------------------------------------------------------- the light float
priv fn lightfloat() -> Kit {
    let k = new_kit(0.0, 6.4, 16.4)
    let h = Hull { xs: -8.4, xb: 7.8, low: -0.9, beam: 2.9, deck: 2.0, bow_up: 0.9, stern_up: 0.5, rake: 1.1, counter: 0.9, fine: 1.7, sfull: 1.6 }
    k.hull(BLACK, h, -0.9, 0.35, 0.0); k.hull(RED, h, 0.35, 101.0, 0.0)
    k.strake(WHITE, h, 101.0, 0.0, 1.0, 0.09); k.strake(BLACK, h, 1.1, 0.02, 0.97, 0.10); k.deck(WOOD, h, 0.05)
    for i in 0..5 { k.port(i != 3, -5.2 + i.to_f32() * 2.4, 1.55, h.z_at(-5.2 + i.to_f32() * 2.4, 1.55), 0.17) }
    k.sheer_rail(WHITE, h, 0.02, 0.98, 20, 0.95, 3)
    k.bb(WHITE, -4.6, 2.0, -1.6, 3.8, 3.7, 1.6, 0.10); k.bb(RED, -4.9, 3.7, -1.9, 4.1, 3.88, 1.9, 0.06)
    for i in 0..4 { k.port(i != 1, -3.6 + i.to_f32() * 2.2, 2.9, 1.63, 0.23) }
    k.bb(WOOD, 2.6, 2.05, 1.5, 3.4, 3.5, 1.66, 0.02)
    // lattice tower
    for i in 0..4 { let sx = if i % 2 == 0 { 1.0f32 } else { -1.0f32 }; let sz = if i < 2 { 1.0f32 } else { -1.0f32 }
        k.ln(RED, v(sx * 1.35 - 0.4, 3.8, sz * 1.1), v(sx * 0.62 - 0.4, 9.2, sz * 0.55), 0.085) }
    for j in 0..5 { let t = j.to_f32() / 5.0; let u = (j.to_f32() + 1.0) / 5.0
        for s in 0..2 { let sz = if s == 0 { 1.0f32 } else { -1.0f32 }
            let a = mixf(1.35, 0.62, t); let b = mixf(1.35, 0.62, u); let y0 = mixf(3.8, 9.2, t); let y1 = mixf(3.8, 9.2, u); let z0 = mixf(1.1, 0.55, t) * sz; let z1 = mixf(1.1, 0.55, u) * sz
            k.ln(RED, v(-a - 0.4, y0, z0), v(b - 0.4, y1, z1), 0.04); k.ln(RED, v(a - 0.4, y0, z0), v(-b - 0.4, y1, z1), 0.04); k.ln(RED, v(-b - 0.4, y1, z1), v(b - 0.4, y1, z1), 0.05) } }
    for i in 0..18 { k.ln(WHITE, v(-0.62, 3.9 + i.to_f32() * 0.3, 1.12 - i.to_f32() * 0.032), v(-0.18, 3.9 + i.to_f32() * 0.3, 1.12 - i.to_f32() * 0.032), 0.022) }
    // gallery and lantern
    k.tb(WHITE, v(-0.4, 9.15, 0.0), v(-0.4, 9.4, 0.0), 1.5, 1.6)
    for i in 0..14 { let a = i.to_f32() / 14.0 * std.f32.TAU; k.ln(WHITE, v(-0.4 + 1.5 * cosf(a), 9.4, 1.5 * sinf(a)), v(-0.4 + 1.5 * cosf(a), 10.2, 1.5 * sinf(a)), 0.03) }
    k.meshes[WHITE].push_mesh(bloodshot.mesh_torus(1.5, 0.045, 48, 8), bloodshot.Transform3D.at(v(-0.4, 10.2, 0.0)))
    k.tb(WHITE, v(-0.4, 9.4, 0.0), v(-0.4, 9.95, 0.0), 0.95, 0.95); k.tb(LAMP, v(-0.4, 9.95, 0.0), v(-0.4, 11.35, 0.0), 0.78, 0.78)
    for i in 0..10 { let a = i.to_f32() / 10.0 * std.f32.TAU; let b = a + 0.628; k.ln(RED, v(-0.4 + 0.86 * cosf(a), 9.95, 0.86 * sinf(a)), v(-0.4 + 0.86 * cosf(b), 11.35, 0.86 * sinf(b)), 0.035); k.ln(RED, v(-0.4 + 0.86 * cosf(b), 9.95, 0.86 * sinf(b)), v(-0.4 + 0.86 * cosf(a), 11.35, 0.86 * sinf(a)), 0.035) }
    k.meshes[RED].push_mesh(bloodshot.Mesh3D.lathe([bloodshot.profile3d(1.02, 11.3), bloodshot.profile3d(1.05, 11.42), bloodshot.profile3d(0.72, 11.95), bloodshot.profile3d(0.22, 12.25), bloodshot.profile3d(0.16, 12.45), bloodshot.profile3d(0.0, 12.5)], 40), bloodshot.Transform3D.at(v(-0.4, 0.0, 0.0)))
    k.sp(RED, -0.4, 12.55, 0.0, 0.14); k.ln(IRON, v(-0.4, 12.6, 0.0), v(-0.4, 13.9, 0.0), 0.025)
    k.tb(WHITE, v(5.2, 2.2, 0.0), v(5.1, 6.6, 0.0), 0.10, 0.06); k.lamp(LAMP, 5.12, 6.3, 0.16, 0.15); k.ln(IRON, v(5.1, 6.5, 0.0), v(-0.9, 9.3, 0.4), 0.02); k.ln(IRON, v(5.1, 6.5, 0.0), v(8.7, 3.3, 0.0), 0.02)
    k.tb(BRASS, v(-6.2, 3.0, 0.9), v(-6.9, 3.25, 0.9), 0.18, 0.46); k.ln(IRON, v(-6.2, 2.1, 0.9), v(-6.2, 3.0, 0.9), 0.07)
    k.cb(RUST, v(8.7, 1.4, 0.3), v(10.4, -0.9, 0.6), 0.1, 0.085)
    move k
}

// ---------------------------------------------------------------- the sea fort on legs
priv fn fort_tower(mut k: Kit, x: f32, seed: u64) {
    for i in 0..4 { let sx = if i % 2 == 0 { 1.0f32 } else { -1.0f32 }; let sz = if i < 2 { 1.0f32 } else { -1.0f32 }
        k.sweep(STONE, [se(x + sx * 7.4, -1.8, sz * 5.4, 1.10, 1.10), se(x + sx * 6.4, 2.6, sz * 4.8, 0.98, 0.98), se(x + sx * 4.6, 10.0, sz * 3.5, 0.84, 0.84), se(x + sx * 3.8, 13.6, sz * 2.9, 0.80, 0.80)], 24)
        // weed, mussels and a collar of rust at the tide line
        k.blob(LEAF, x + sx * 6.85, 0.8, sz * 5.1, 1.22, 1.5, 1.22, 0.35, 2.2, 4u32)
        k.blob(RUST, x + sx * 6.5, 2.35, sz * 4.85, 1.10, 0.35, 1.10, 0.3, 2.6, 3u32)
        k.leaves(LEAF, x + sx * 6.9, 0.4, sz * 5.1, 1.2, 1.4, 1.2, 420, 0.22, 0.0, seed + 40 + i * 9)
    }
    for s in 0..2 { let sz = if s == 0 { 1.0f32 } else { -1.0f32 }
        k.bb(STONE, x - 4.6, 11.6, sz * 3.1 - 0.35, x + 4.6, 12.4, sz * 3.1 + 0.35, 0.10)
        k.ln(RUST, v(x - 4.4, 11.6, sz * 3.4), v(x, 13.5, sz * 3.0), 0.16); k.ln(RUST, v(x + 4.4, 11.6, sz * 3.4), v(x, 13.5, sz * 3.0), 0.16) }
    // octagonal house, plated, two floors
    let oct = [v(-6.2, 0.0, 2.6), v(-2.6, 0.0, 6.2), v(2.6, 0.0, 6.2), v(6.2, 0.0, 2.6), v(6.2, 0.0, -2.6), v(2.6, 0.0, -6.2), v(-2.6, 0.0, -6.2), v(-6.2, 0.0, -2.6)]
    let bands: [(f32, f32, f32, u64); 6] = [(13.4, 14.0, 1.06, IRON), (14.0, 17.2, 1.0, RUST), (17.2, 17.45, 1.05, IRON), (17.45, 20.4, 0.98, RUST), (20.4, 20.8, 1.10, IRON), (13.0, 13.4, 0.9, STONE)]
    for b in bands {
        let (y0, y1, g, m) = b
        for i in 0..8 { let a = oct[i].mul(g); let c = oct[(i + 1) % 8].mul(g)
            k.meshes[m].push_quad([v(x + a.x, y0, a.z), v(x + c.x, y0, c.z), v(x + c.x, y1, c.z), v(x + a.x, y1, a.z)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
            k.meshes[m].push_quad([v(x + a.x, y1, a.z), v(x + c.x, y1, c.z), v(x, y1, 0.0), v(x, y1, 0.0)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
            k.meshes[m].push_quad([v(x + c.x, y0, c.z), v(x + a.x, y0, a.z), v(x, y0, 0.0), v(x, y0, 0.1)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 }) }
    }
    // plate seams, rivet strips, windows
    for i in 0..3 { let a = oct[(i + 0) % 8]; let c = oct[(i + 1) % 8]
        for j in 0..5 { let p = a.lerp(c, j.to_f32() / 4.0); k.ln(RUST, v(x + p.x * 1.005, 14.0, p.z * 1.005), v(x + p.x * 1.005, 17.2, p.z * 1.005), 0.07); k.ln(RUST, v(x + p.x * 0.985, 17.45, p.z * 0.985), v(x + p.x * 0.985, 20.4, p.z * 0.985), 0.07) } }
    for f in 0..2 { let y = if f == 0 { 15.1f32 } else { 18.4f32 }
        for i in 0..4 { let wx = x - 1.95 + i.to_f32() * 1.3; let q = hsh(i + f * 5, seed); k.win(if q < 0.34 { LIT } else if q < 0.55 { LITDIM } else { GLASS }, IRON, wx, y, if f == 0 { 6.22 } else { 6.09 }, 0.72, 1.05) }
        for s in 0..2 { let sx = if s == 0 { 1.0f32 } else { -1.0f32 }; let zz = if f == 0 { 4.42f32 } else { 4.33f32 }; k.dot(if hsh(seed, f + s * 3) > 0.6 { LIT } else { GLASS }, x + sx * 4.36, y + 0.5, zz + 0.48, 0.34, 0.7); k.ringz(IRON, x + sx * 4.36, y + 0.5, zz + 0.50, 0.36, 0.06) } }
    // gallery rail, roof huts, aerials, ladder down a leg
    k.rail(RUST, v(x - 6.4, 20.8, 4.4), v(x + 6.4, 20.8, 4.4), 1.05, 1.5, 3)
    k.bb(RUST, x - 2.0, 20.8, -1.5, x + 1.4, 23.2, 2.2, 0.08); k.win(if seed == 1 { LIT } else { GLASS }, IRON, x - 0.9, 21.6, 2.24, 0.8, 0.8)
    k.tb(STONE, v(x + 3.4, 20.8, 1.0), v(x + 3.4, 21.7, 1.0), 1.25, 1.2); k.ln(IRON, v(x + 3.4, 22.0, 1.0), v(x + 5.4, 24.2, 1.6), 0.14); k.bb(IRON, x + 2.7, 21.7, 0.4, x + 4.1, 22.5, 1.8, 0.1)
    for i in 0..26 { let t = i.to_f32() / 25.0; let p = v(x - 6.35, 2.8, 5.8).lerp(v(x - 3.9, 13.4, 3.9), t); k.ln(RUST, p.add(v(-0.28, 0.0, 0.0)), p.add(v(0.28, 0.0, 0.0)), 0.035) }
    k.ln(RUST, v(x - 6.63, 2.4, 5.85), v(x - 4.18, 13.6, 3.9), 0.045); k.ln(RUST, v(x - 6.07, 2.4, 5.85), v(x - 3.62, 13.6, 3.9), 0.045)
}
priv fn fort() -> Kit {
    let k = new_kit(0.0, 13.4, 32.0)
    fort_tower(mut k, -15.5, 1); fort_tower(mut k, 15.5, 2)
    // the catwalk between them, sagging where a plank has gone
    for s in 0..2 { let z = if s == 0 { 1.2f32 } else { -1.2f32 }
        k.ln(IRON, v(-9.4, 14.3, z), v(9.4, 14.3, z), 0.14); k.ln(IRON, v(-9.4, 15.9, z), v(9.4, 15.9, z), 0.09)
        for i in 0..12 { let x0 = -9.3 + i.to_f32() * 1.55; k.ln(RUST, v(x0, 14.3, z), v(x0 + 0.78, 15.9, z), 0.06); k.ln(RUST, v(x0 + 0.78, 15.9, z), v(x0 + 1.55, 14.3, z), 0.06) } }
    for i in 0..26 { if i == 11 || i == 17 { continue }; k.bx(WOOD, -9.3 + i.to_f32() * 0.72, 14.4 - 0.06 * hsh(i, 8), -1.2, -8.75 + i.to_f32() * 0.72, 14.5, 1.3) }
    k.cb(IRON, v(-9.3, 17.0, 1.0), v(9.3, 17.0, 1.0), 1.0, 0.03)
    // lamps still kept by somebody
    k.tb(IRON, v(-16.5, 23.2, 0.0), v(-16.5, 28.6, 0.0), 0.14, 0.07); k.sp(REDLAMP, -16.5, 28.75, 0.0, 0.26); k.ln(IRON, v(-17.6, 26.4, 0.0), v(-15.4, 26.4, 0.0), 0.05); k.ln(IRON, v(-17.2, 27.3, 0.0), v(-15.8, 27.3, 0.0), 0.05)
    k.ln(IRON, v(-16.5, 28.0, 0.0), v(-21.5, 20.9, 3.5), 0.025); k.ln(IRON, v(-16.5, 28.0, 0.0), v(-10.5, 20.9, 3.5), 0.025)
    k.tb(IRON, v(12.2, 20.8, 1.0), v(12.2, 25.2, 1.0), 0.10, 0.06); k.lamp(LAMP, 12.2, 25.3, 1.0, 0.30)
    for i in 0..4 { let lx = [-7.9f32, 7.9f32, -23.0f32, 23.0f32][i]; let hx = [-9.6f32, 9.6f32, -21.2f32, 21.2f32][i]; k.ln(IRON, v(lx, 13.35, 4.6), v(hx, 13.75, 4.4), 0.07); k.ln(IRON, v(lx, 13.35, 4.6), v(hx, 14.6, 4.4), 0.04) }
    k.lamp(LAMP, -7.9, 13.0, 5.6, 0.26); k.lamp(LAMP, 7.9, 13.0, 5.6, 0.26); k.lamp(LAMP, -23.0, 13.0, 4.0, 0.22); k.lamp(LAMP, 23.0, 13.0, 4.0, 0.22)
    move k
}

// ---------------------------------------------------------------- the tall ship at anchor
priv fn tallship() -> Kit {
    let k = new_kit(2.5, 20.2, 47.0)
    let h = Hull { xs: -23.0, xb: 21.0, low: -1.4, beam: 5.0, deck: 4.4, bow_up: 1.8, stern_up: 1.3, rake: 4.6, counter: 3.4, fine: 0.85, sfull: 0.9 }
    k.hull(BOOT, h, -1.4, 0.5, 0.0); k.hull(BLACK, h, 0.5, 101.0, 0.0); k.hull(WHITE, h, 2.75, 3.75, 0.02)
    k.strake(BRASS, h, 100.97, 0.0, 1.0, 0.07); k.strake(WOOD, h, 101.0, 0.0, 1.0, 0.11); k.deck(WOOD, h, 0.05)
    // painted ports, every other one lit through
    for i in 0..15 { let x = -18.0 + i.to_f32() * 2.45; let z = h.z_at(x, 3.25); k.bx(BLACK, x - 0.36, 2.92, z - 0.3, x + 0.36, 3.58, z + 0.06); if i % 2 == 0 || i < 4 { k.dot(LIT, x, 3.25, z + 0.10, 0.20, 0.3); k.ringz(BRASS, x, 3.25, z + 0.10, 0.21, 0.045) } }
    // stern windows glow through the quarter
    for i in 0..4 { let x = -22.6 + i.to_f32() * 0.9; k.win(LIT, BRASS, x, 3.9, h.z_at(x, 4.2) + 0.02, 0.5, 0.75) }
    // bowsprit and figurehead
    k.tb(WOOD, v(22.5, 6.2, 0.0), v(35.8, 11.0, 0.0), 0.36, 0.14)
    k.sweep(PALE, [se(24.8, 4.2, 0.3, 0.30, 0.34), se(25.6, 5.0, 0.3, 0.42, 0.40), se(26.1, 5.9, 0.3, 0.26, 0.26), se(26.35, 6.3, 0.3, 0.20, 0.20)], 14)
    k.ln(IRON, v(26.0, 1.4, 0.0), v(31.5, 9.4, 0.0), 0.03)
    // deck houses
    k.bb(WOOD, -20.0, 5.4, -2.6, -13.0, 7.3, 2.6, 0.10); k.bb(WHITE, -5.5, 4.6, -2.0, -0.5, 6.7, 2.0, 0.08); k.bb(WHITE, 5.5, 4.6, -2.0, 9.6, 6.6, 2.0, 0.08)
    for i in 0..5 { k.win(if i == 2 { LITDIM } else { LIT }, BRASS, -19.2 + i.to_f32() * 1.35, 6.05, 2.63, 0.62, 0.72) }
    for i in 0..3 { k.port(i != 1, -4.6 + i.to_f32() * 1.5, 5.8, 2.03, 0.22); if i < 2 { k.port(true, 6.5 + i.to_f32() * 1.7, 5.7, 2.03, 0.22) } }
    k.sheer_rail(WOOD, h, 0.0, 0.99, 44, 0.95, 2)
    // three masts, yards braced round, sails in the gear
    let masts: [(f32, f32, f32); 3] = [(13.0, 39.0, 0.94), (-1.0, 42.5, 1.0), (-14.5, 36.0, 0.82)]
    let ang = 0.62f32
    let ax = cosf(ang); let az = sinf(ang)
    for mi in 0..3 {
        let (mx, top, sc) = masts[mi]
        let rk = -0.045f32
        k.tb(WOOD, v(mx, 4.5, 0.0), v(mx + rk * 18.0, 22.0, 0.0), 0.44, 0.34); k.tb(WOOD, v(mx + rk * 16.0, 19.5, 0.35), v(mx + rk * 29.0, 33.0, 0.25), 0.30, 0.20); k.tb(WOOD, v(mx + rk * 27.0, 31.0, 0.45), v(mx + rk * 38.0, top, 0.45), 0.18, 0.08)
        k.bb(WOOD, mx + rk * 16.0 - 1.1, 19.4, -1.4, mx + rk * 16.0 + 0.9, 19.7, 1.6, 0.06); k.bb(WOOD, mx + rk * 27.0 - 0.6, 31.0, -0.8, mx + rk * 27.0 + 0.5, 31.2, 1.0, 0.04)
        let yy: [(f32, f32); 5] = [(13.6, 10.6), (20.4, 9.0), (25.4, 7.7), (30.6, 6.2), (35.0, 4.7)]
        for j in 0..5 {
            let (y, hw0) = yy[j]
            if y > top - 1.5 { continue }
            let hw = hw0 * sc; let cx = mx + rk * (y - 4.0) + 0.3
            let a = v(cx - ax * hw, y, 0.7 + az * hw); let b = v(cx + ax * hw, y, 0.7 - az * hw)
            let c = v(cx, y, 0.7)
            k.tb(WOOD, c, a, 0.20, 0.09); k.tb(WOOD, c, b, 0.20, 0.09)
            k.ln(IRON, v(cx, y + 3.2, 0.4), a, 0.02); k.ln(IRON, v(cx, y + 3.2, 0.4), b, 0.02)
            // sails: the topsails hang loose to dry, the rest are furled along the yard
            if j == 1 || j == 3 {
                let (y2, hw2) = yy[j - 1]
                let w2 = hw2 * sc * 0.90
                let a2 = v(cx - ax * w2 + 0.2, y2 + 0.9, 0.7 + az * w2); let b2 = v(cx + ax * w2 + 0.2, y2 + 0.9, 0.7 - az * w2)
                k.sheet(CANVAS, a.lerp(c, 0.06), b.lerp(c, 0.06), a2, b2, 1.1, 1.7, 0.10)
                for q in 1..6 { let t = q.to_f32() / 6.0; let p = a.lerp(b, t); k.ln(ROPE, p.add(v(0.0, 0.0, 0.3)), a2.lerp(b2, t).add(v(0.0, 1.7 * 4.0 * t * (1.0 - t), 0.55)), 0.022) }
            } else {
                let ks = Vec.with_capacity<bloodshot.Sweep3D>(20)
                for q in 0..15 { let t = q.to_f32() / 14.0; let p = a.lerp(b, 0.04 + 0.92 * t); let e = powf(c01(4.0 * t * (1.0 - t)), 0.4); let r = (0.13 + 0.23 * e) * (0.85 + 0.3 * hsh(q, j + mi * 7)); ks.push(se(p.x, p.y + 0.22, p.z + 0.1, r, r)) }
                k.meshes[CANVAS].sweep(ks.view_of(), v(0.0, 1.0, 0.0), 14, 3)
                for q in 0..12 { let p = a.lerp(b, 0.06 + 0.88 * q.to_f32() / 11.0); k.meshes[ROPE].push_mesh(bloodshot.mesh_torus(0.33, 0.03, 14, 5), bloodshot.Transform3D.at(v(p.x, p.y + 0.18, p.z + 0.1)).yaw(-ang).rotated_about(v(0.0, 0.0, 1.0), 1.57)) }
            }
        }
        // shrouds with ratlines
        for s in 0..6 { let q = s.to_f32(); let f = v(mx - 2.4 + q * 0.75, 5.2, 4.7); let g = v(mx + rk * 15.0, 19.3, 0.9); k.ln(IRON, f, g, 0.032)
            k.ln(IRON, v(mx + rk * 16.0 - 0.8 + q * 0.3, 19.7, 1.5), v(mx + rk * 27.0, 30.9, 0.7), 0.022) }
        for r in 0..20 { let t = 0.04 + r.to_f32() * 0.046; let g = v(mx + rk * 15.0, 19.3, 0.9); k.ln(ROPE, v(mx - 2.4, 5.2, 4.7).lerp(g, t), v(mx + 1.35, 5.2, 4.7).lerp(g, t), 0.02) }
        k.sp(BRASS, mx + rk * 38.0, top + 0.1, 0.45, 0.16)
        k.lamp(LAMP, mx + rk * 10.0 + 0.5, 11.2, 1.2, 0.24)
    }
    // stays between masts and to the bowsprit
    let tops: [bloodshot.V3; 4] = [v(35.6, 10.9, 0.0), v(13.0 - 1.6, 38.4, 0.4), v(-1.0 - 1.7, 41.8, 0.4), v(-14.5 - 1.5, 35.4, 0.4)]
    for i in 0..3 { k.ln(IRON, tops[i], tops[i + 1], 0.026) }
    k.ln(IRON, v(33.0, 9.9, 0.0), v(11.8, 31.2, 0.3), 0.028); k.ln(IRON, v(29.0, 8.5, 0.0), v(12.2, 21.0, 0.3), 0.034); k.ln(IRON, v(13.0, 6.0, 0.0), v(-1.8, 21.0, 0.3), 0.034); k.ln(IRON, v(12.0, 19.8, 0.0), v(-2.2, 32.0, 0.3), 0.028)
    k.ln(IRON, v(-1.0, 6.0, 0.0), v(-15.2, 20.0, 0.3), 0.034); k.ln(IRON, v(-16.0, 34.8, 0.4), v(-26.0, 6.8, 0.0), 0.026); k.ln(IRON, v(-15.4, 20.5, 0.4), v(-24.5, 6.6, 0.0), 0.026)
    // one staysail left up, and the spanker brailed
    k.sheet(CANVAS, v(32.4, 10.0, 0.2), v(18.6, 25.0, 0.3), v(27.2, 9.2, 0.6), v(19.4, 13.0, 1.0), 1.0, 0.9, 0.07)
    k.sheet(CANVAS, v(28.2, 8.8, -0.6), v(15.2, 19.4, -0.5), v(23.4, 8.4, -0.4), v(15.6, 11.6, -0.2), 0.9, 0.8, 0.07)
    k.tb(WOOD, v(-15.3, 9.2, 0.3), v(-27.0, 10.4, 0.5), 0.18, 0.10); k.tb(WOOD, v(-15.6, 19.5, 0.3), v(-23.6, 25.6, 0.5), 0.14, 0.08)
    k.sheet(CANVAS, v(-15.9, 19.2, 0.4), v(-22.6, 24.4, 0.5), v(-15.7, 10.0, 0.5), v(-19.2, 10.6, 0.8), 0.5, 0.5, 0.12)
    // anchor chain, riding light
    let hz = h.z_at(23.8, 4.4); k.cb(IRON, v(23.8, 4.2, hz), v(31.0, -1.2, hz + 0.5), 0.7, 0.10)
    k.lamp(LAMP, 28.6, 9.4, 0.4, 0.26); k.lamp(LAMP, -27.0, 7.8, 0.4, 0.26); k.ln(IRON, v(-26.4, 6.6, 0.3), v(-27.0, 7.8, 0.3), 0.05)
    move k
}

// ---------------------------------------------------------------- the whale: back, and tail
priv fn whale_back() -> Kit {
    let k = new_kit(0.0, 0.55, 3.4)
    let me = bloodshot.Mesh3D {}
    let nx = 160u64; let na = 40u64
    for i in 0..nx + 1 { for j in 0..na + 1 {
        let u = i.to_f32() / nx.to_f32(); let a = mixf(-0.1, 1.1, j.to_f32() / na.to_f32()) * std.f32.PI
        let x = mixf(-7.6, 7.2, u)
        let e = powf(c01(sinf(u * std.f32.PI)), 0.62)
        let ridge = 0.10 * powf(c01(sinf(a)), 8.0) * sinf(u * 60.0) * sst(0.0, 0.35, 0.5 - u)
        let r = 2.05 * e * (1.0 - 0.18 * u) + ridge
        let grooves = 0.02 * sinf(a * 46.0) * sst(0.55, 0.9, u)
        let rr = r + grooves
        me.vertex(v(x, -0.62 + rr * sinf(a) * 0.95, rr * cosf(a) * 1.05), v(0.0, 1.0, 0.0), u, a)
    } }
    for i in 0..nx { for j in 0..na { let a = i * (na + 1) + j; me.triangle(a, a + na + 1, a + na + 2); me.triangle(a, a + na + 2, a + 1) } }
    bloodshot.mesh_recompute_normals(mut me)
    k.meshes[HIDE].push_mesh(me, bloodshot.Transform3D {})
    // the small hooked fin well aft
    k.sweep(HIDE, [se(-3.4, 0.9, 0.0, 0.14, 1.05), se(-3.75, 1.30, 0.0, 0.10, 0.62), se(-4.15, 1.58, 0.0, 0.07, 0.34), se(-4.5, 1.66, 0.0, 0.03, 0.12)], 18)
    // blow holes, barnacles, water still running off
    k.el(BLACK, 4.6, 1.02, 0.35, 0.34, 0.08, 0.12); k.el(HIDE, 4.6, 0.98, 0.5, 0.5, 0.14, 0.16)
    for i in 0..60 { let u = 0.62 + 0.30 * hsh(i, 1); let a = (0.10 + 0.5 * hsh(i, 2)) * std.f32.PI; let e = powf(c01(sinf(u * std.f32.PI)), 0.62); let r = 2.05 * e * (1.0 - 0.18 * u); k.el(PALE, mixf(-7.6, 7.2, u), -0.62 + r * sinf(a) * 0.95, r * cosf(a) * 1.05, 0.035 + 0.05 * hsh(i, 3), 0.03 + 0.03 * hsh(i, 5), 0.04) }
    for i in 0..46 { let x = -6.0 + 12.4 * hsh(i, 9); let u = (x + 7.6) / 14.8; let e = powf(c01(sinf(u * std.f32.PI)), 0.62); let r = 2.05 * e * (1.0 - 0.18 * u); let a = (0.28 + 0.14 * hsh(i, 8)) * std.f32.PI
        k.ln(WATER, v(x, -0.62 + r * sinf(a) * 0.96, r * cosf(a) * 1.07), v(x + 0.05, -0.62 + r * sinf(0.10) * 0.96, r * cosf(0.10) * 1.07), 0.012 + 0.02 * hsh(i, 4)) }
    move k
}
priv fn whale_tail() -> Kit {
    let k = new_kit(0.0, 1.9, 5.6)
    k.sweep(HIDE, [se(0.35, -1.0, -0.4, 0.95, 0.95), se(0.22, 0.4, -0.2, 0.66, 0.74), se(0.06, 1.5, -0.05, 0.40, 0.54), se(0.0, 2.3, 0.0, 0.24, 0.50), se(0.0, 2.9, 0.0, 0.12, 0.42)], 28)
    let me = bloodshot.Mesh3D {}
    let ns = 160u64; let nc = 20u64
    for f in 0..2 { let base = me.positions.len(); let sg = if f == 0 { 1.0f32 } else { -1.0f32 }
        for i in 0..ns + 1 { for j in 0..nc + 1 {
            let s = mixf(-1.0, 1.0, i.to_f32() / ns.to_f32()); let c = j.to_f32() / nc.to_f32() * 2.0 - 1.0
            let q = std.f32.abs(s)
            let mid = 2.50 + 1.55 * powf(q, 1.25) - 0.98 * powf(q, 3.4) + 0.10 * s
            let hc = 0.62 * powf(c01(1.0 - powf(q, 2.1)), 0.72)
            let notch = 0.42 * std.f32.exp(-(s / 0.075) * (s / 0.075)) + 0.035 * sinf(q * 38.0) * sst(0.1, 0.9, q)
            let y = mid + c * hc - (if c > 0.0 { notch * c } else { 0.0 })
            let th = 0.11 * powf(c01(1.0 - c * c), 0.55) * (1.0 - 0.72 * q) + 0.010
            let curl = 0.55 * q * q * (0.3 + 0.7 * (0.5 + 0.5 * c))
            me.vertex(v(s * 3.05, y, sg * th + curl), v(0.0, 0.0, sg), s, c)
        } }
        for i in 0..ns { for j in 0..nc { let a = base + i * (nc + 1) + j; if f == 0 { me.triangle(a, a + nc + 1, a + nc + 2); me.triangle(a, a + nc + 2, a + 1) } else { me.triangle(a, a + nc + 2, a + nc + 1); me.triangle(a, a + 1, a + nc + 2) } } }
    }
    bloodshot.mesh_recompute_normals(mut me)
    k.meshes[HIDE].push_mesh(me, bloodshot.Transform3D {})
    // ropes of water, finer towards the tips
    for i in 0..70 { let s = (hsh(i, 11) * 2.0 - 1.0) * 0.95; let q = std.f32.abs(s); let y = 2.50 + 1.55 * powf(q, 1.25) - 0.98 * powf(q, 3.4) - 0.58 * powf(c01(1.0 - powf(q, 2.1)), 0.72); let l = 0.12 + 1.5 * powf(hsh(i, 12), 3.0) * (1.25 - q)
        k.tb(WATER, v(s * 3.05, y + 0.06, 0.35 * q * q), v(s * 3.05 + 0.02 * sinf(i.to_f32()), y - l, 0.35 * q * q), 0.016 + 0.012 * hsh(i, 17), 0.004)
        for d in 0..3 { k.sp(WATER, s * 3.05 + 0.05 * (hsh(i, 20 + d) - 0.5), y - l - 0.10 - 0.55 * hsh(i, 24 + d), 0.35 * q * q, 0.008 + 0.014 * powf(hsh(i, 13 + d), 2.0)) } }
    move k
}

// ---------------------------------------------------------------- Maud, on deck, with a flask
priv fn soft(mut k: Kit, m: u64, ops: [bloodshot.SdfOp3D], lo: bloodshot.V3, hi: bloodshot.V3, n: u32) fails { bloodshot.Error } {
    let d = hi.sub(lo); let big = std.num.max<f32>(d.x, std.num.max<f32>(d.y, d.z))
    let q = n.to_f32() / big
    let me = bloodshot.sdf_mesh(ops, bloodshot.SdfGrid3D { min: lo, max: hi, nx: (d.x * q).to_u32() + 1u32, ny: (d.y * q).to_u32() + 1u32, nz: (d.z * q).to_u32() + 1u32 })?
    bloodshot.mesh_recompute_normals(mut me)
    k.meshes[m].push_mesh(me, bloodshot.Transform3D {})
}
priv fn maud() -> Kit fails { bloodshot.Error } {
    let k = new_kit(0.02, 0.90, 1.96)
    // boots and trousers
    let boots: Vec<bloodshot.SdfOp3D> = [
        .Capsule { a: v(-0.03, 0.055, 0.10), b: v(0.15, 0.048, 0.12), radius: 0.052 }, .Capsule { a: v(-0.03, 0.07, 0.10), b: v(-0.03, 0.27, 0.10), radius: 0.056 }, .SmoothUnion(0.04)
        .Capsule { a: v(-0.09, 0.055, -0.08), b: v(0.08, 0.048, -0.08), radius: 0.052 }, .Union, .Capsule { a: v(-0.09, 0.07, -0.08), b: v(-0.09, 0.27, -0.08), radius: 0.056 }, .SmoothUnion(0.04)
    ]
    soft(mut k, BLACK, boots.view_of(), v(-0.25, -0.03, -0.2), v(0.3, 0.42, 0.25), 90u32)?
    k.bx(WOOD, -0.09, -0.005, 0.045, 0.205, 0.014, 0.175); k.bx(WOOD, -0.15, -0.005, -0.135, 0.135, 0.014, -0.025)
    k.tb(IRON, v(-0.03, 0.24, 0.10), v(-0.015, 0.62, 0.09), 0.068, 0.085); k.tb(IRON, v(-0.09, 0.24, -0.08), v(-0.04, 0.62, -0.07), 0.068, 0.085)
    // the yellow coat: body, skirt, two arms, a hood down the back
    let coat: Vec<bloodshot.SdfOp3D> = [
        .Capsule { a: v(-0.015, 0.62, 0.0), b: v(-0.02, 1.16, 0.0), radius: 0.175 }
        .Capsule { a: v(-0.05, 0.50, 0.06), b: v(-0.02, 0.95, 0.03), radius: 0.175 }, .SmoothUnion(0.08)
        .Capsule { a: v(-0.06, 0.50, -0.06), b: v(-0.02, 0.95, -0.03), radius: 0.17 }, .SmoothUnion(0.08)
        .Capsule { a: v(-0.03, 1.24, 0.13), b: v(-0.03, 1.24, -0.13), radius: 0.085 }, .SmoothUnion(0.07)
        .Capsule { a: v(-0.03, 1.23, 0.18), b: v(-0.06, 0.98, 0.235), radius: 0.066 }, .SmoothUnion(0.03)
        .Capsule { a: v(-0.06, 0.98, 0.235), b: v(0.17, 1.04, 0.20), radius: 0.056 }, .SmoothUnion(0.03)
        .Capsule { a: v(-0.03, 1.22, -0.17), b: v(0.06, 1.00, -0.21), radius: 0.064 }, .SmoothUnion(0.03)
        .Capsule { a: v(0.06, 1.00, -0.21), b: v(0.25, 1.21, -0.10), radius: 0.054 }, .SmoothUnion(0.03)
        .Sphere { center: v(-0.15, 1.25, 0.0), radius: 0.10 }, .SmoothUnion(0.05)
        .Box { center: v(0.0, 0.20, 0.0), half: v(0.6, 0.245, 0.6), radius: 0.0 }, .Subtract
    ]
    soft(mut k, COAT, coat.view_of(), v(-0.4, 0.38, -0.36), v(0.42, 1.42, 0.36), 150u32)?
    // seams, pocket, toggles, cuffs
    k.bb(COAT, -0.02, 0.70, 0.205, 0.12, 0.86, 0.225, 0.012); k.bb(COAT, -0.03, 0.835, 0.20, 0.13, 0.875, 0.235, 0.012)
    for i in 0..4 { k.ln(WOOD, v(0.145, 0.66 + i.to_f32() * 0.14, 0.075), v(0.165, 0.665 + i.to_f32() * 0.14, 0.02), 0.012) }
    k.tb(WOOD, v(0.13, 1.03, 0.205), v(0.175, 1.043, 0.20), 0.064, 0.062); k.tb(WOOD, v(0.22, 1.175, -0.118), v(0.25, 1.21, -0.10), 0.062, 0.060)
    // hands
    k.el(SKIN, 0.215, 1.05, 0.195, 0.048, 0.036, 0.034); k.el(SKIN, 0.278, 1.245, -0.085, 0.040, 0.042, 0.034)
    for i in 0..4 { let q = i.to_f32() * 0.017; k.ln(SKIN, v(0.235, 1.03 + q, 0.215), v(0.268, 1.028 + q, 0.175), 0.0105); k.ln(SKIN, v(0.285, 1.222 + q, -0.07), v(0.322, 1.225 + q, -0.095), 0.010) }
    // the flask in the near hand, its cup in the far one
    k.tb(TEAL, v(0.262, 0.90, 0.185), v(0.262, 1.13, 0.185), 0.041, 0.041); k.tb(IRON, v(0.262, 0.885, 0.185), v(0.262, 0.905, 0.185), 0.043, 0.043); k.tb(CREAM, v(0.262, 1.13, 0.185), v(0.262, 1.16, 0.185), 0.036, 0.028); k.ringz(BRASS, 0.262, 1.02, 0.228, 0.012, 0.004)
    k.tb(RED, v(0.330, 1.215, -0.085), v(0.333, 1.290, -0.085), 0.030, 0.038)
    // binoculars on a strap
    k.tb(BLACK, v(0.150, 1.02, 0.055), v(0.185, 0.93, 0.055), 0.027, 0.034); k.tb(BLACK, v(0.150, 1.02, -0.02), v(0.185, 0.93, -0.02), 0.027, 0.034); k.bx(BLACK, 0.150, 0.97, 0.0, 0.18, 1.0, 0.04)
    k.ln(WOOD, v(0.150, 1.03, 0.06), v(0.05, 1.33, 0.10), 0.007); k.ln(WOOD, v(0.150, 1.03, -0.02), v(0.05, 1.33, -0.10), 0.007)
    // the notebook in a pocket, pencil on a string
    k.bb(RED, 0.01, 0.80, 0.215, 0.095, 0.93, 0.240, 0.006); k.bx(PALE, 0.016, 0.927, 0.219, 0.089, 0.934, 0.236); k.ln(CREAM, v(0.075, 0.86, 0.245), v(0.092, 0.965, 0.243), 0.006)
    // head: a face with a nose that has met weather
    let head: Vec<bloodshot.SdfOp3D> = [
        .Sphere { center: v(0.035, 1.505, 0.0), radius: 0.098 }, .Sphere { center: v(0.070, 1.455, 0.0), radius: 0.066 }, .SmoothUnion(0.05)
        .Capsule { a: v(0.118, 1.508, 0.0), b: v(0.147, 1.480, 0.0), radius: 0.0135 }, .SmoothUnion(0.018)
        .Sphere { center: v(0.103, 1.408, 0.0), radius: 0.026 }, .SmoothUnion(0.025)
        .Sphere { center: v(0.095, 1.468, 0.045), radius: 0.030 }, .SmoothUnion(0.03), .Sphere { center: v(0.095, 1.468, -0.045), radius: 0.030 }, .SmoothUnion(0.03)
        .Sphere { center: v(0.020, 1.490, 0.098), radius: 0.018 }, .SmoothUnion(0.012)
        .Capsule { a: v(0.0, 1.30, 0.0), b: v(0.02, 1.42, 0.0), radius: 0.055 }, .SmoothUnion(0.03)
        .Capsule { a: v(0.142, 1.437, -0.03), b: v(0.142, 1.437, 0.03), radius: 0.004 }, .SmoothSubtract(0.008)
    ]
    soft(mut k, SKIN, head.view_of(), v(-0.12, 1.24, -0.16), v(0.22, 1.66, 0.16), 110u32)?
    k.sp(BLACK, 0.122, 1.503, 0.036, 0.0085); k.ln(WHITE, v(0.108, 1.522, 0.026), v(0.112, 1.524, 0.052), 0.006)
    k.ringz(BRASS, 0.118, 1.502, 0.046, 0.024, 0.003); k.ln(BRASS, v(0.098, 1.506, 0.06), v(0.015, 1.512, 0.103), 0.003)
    // white hair escaping, a red hat with a bobble, a long scarf in the wind
    for i in 0..46 { let a = hsh(i, 1); let y = 1.56 - 0.17 * a; let z = 0.092 * cosf(a * 2.6) + 0.012; k.sweep(WHITE, [se(-0.015 - 0.03 * hsh(i, 2), y, z, 0.007, 0.007), se(-0.065 - 0.05 * hsh(i, 3), y - 0.045, z * 0.9, 0.008, 0.008), se(-0.10 - 0.09 * hsh(i, 4), y - 0.06 + 0.04 * hsh(i, 5), z * 0.8, 0.003, 0.003)], 5) }
    let hat: Vec<bloodshot.SdfOp3D> = [ .Sphere { center: v(0.018, 1.545, 0.0), radius: 0.116 }, .Sphere { center: v(-0.012, 1.610, 0.0), radius: 0.075 }, .SmoothUnion(0.05), .Box { center: v(0.06, 1.42, 0.0), half: v(0.3, 0.118, 0.3), radius: 0.0 }, .Subtract ]
    soft(mut k, RED, hat.view_of(), v(-0.16, 1.5, -0.16), v(0.2, 1.72, 0.16), 90u32)?
    for i in 0..26 { let a = i.to_f32() / 26.0 * std.f32.TAU; k.ln(RED, v(0.020 + 0.113 * cosf(a), 1.532, 0.113 * sinf(a)), v(0.016 + 0.112 * cosf(a), 1.578, 0.112 * sinf(a)), 0.0145) }
    k.blob(CREAM, -0.045, 1.712, 0.0, 0.048, 0.046, 0.048, 0.5, 60.0, 4u32)
    k.meshes[TEAL].push_mesh(bloodshot.mesh_torus(0.088, 0.044, 40, 14), bloodshot.Transform3D.at(v(0.012, 1.345, 0.0)).rotated_about(v(0.0, 0.0, 1.0), -0.16))
    k.meshes[TEAL].push_mesh(bloodshot.mesh_torus(0.094, 0.036, 40, 14), bloodshot.Transform3D.at(v(0.004, 1.305, 0.0)).rotated_about(v(0.0, 0.0, 1.0), 0.10))
    k.meshes[TEAL].sweep([se(-0.07, 1.33, 0.05, 0.045, 0.018), se(-0.20, 1.36, 0.07, 0.050, 0.014), se(-0.33, 1.30, 0.05, 0.052, 0.012), se(-0.46, 1.35, 0.08, 0.054, 0.010)], v(0.0, 1.0, 0.0), 12, 8)
    k.meshes[TEAL].sweep([se(-0.07, 1.31, -0.04, 0.045, 0.018), se(-0.19, 1.27, -0.05, 0.050, 0.014), se(-0.30, 1.20, -0.03, 0.052, 0.012), se(-0.39, 1.22, -0.05, 0.054, 0.010)], v(0.0, 1.0, 0.0), 12, 8)
    for i in 0..9 { let q = i.to_f32() * 0.0125; k.ln(CREAM, v(-0.462, 1.30 + q, 0.08), v(-0.505, 1.292 + q + 0.01 * hsh(i, 6), 0.085), 0.004); k.ln(CREAM, v(-0.392, 1.17 + q, -0.05), v(-0.43, 1.155 + q, -0.05), 0.004) }
    move k
}
