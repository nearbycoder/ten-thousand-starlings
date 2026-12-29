
// ---------------------------------------------------------------- the marsh, part two: buildings, boats, trees

/// Drainage mill. Tarred clapboard smock on a brick base, white boat-shaped cap, gallery, a lit window. Hub at (0, 11.2).
priv fn windmill(mut k: Kit) {
    let sides = 8u64
    // brick base, eight sided
    k.ink(0.300, 0.120, 0.072)
    ngon(mut k, BRICK, sides, 0.0, 2.6, 3.35, 3.10)
    k.ink(0.20, 0.165, 0.13); ngon(mut k, WOOD, sides, 2.6, 2.86, 3.42, 3.40)
    // boards, course over course
    let n = 34u64
    for q in 0..n {
        let u = q.to_f32() / n.to_f32(); let u1 = (q + 1).to_f32() / n.to_f32()
        k.shade(v(0.070, 0.066, 0.066), 0.35)
        ngon(mut k, WOOD, sides, mixf(2.86, 10.1, u), mixf(2.86, 10.1, u1) + 0.02, mixf(3.12, 1.86, u) + 0.055, mixf(3.12, 1.86, u1))
    }
    // corner posts
    for q in 0..sides {
        let a = PI * 2.0 * (q.to_f32() + 0.5) / sides.to_f32(); if cosf(a) < -0.2 { continue }
        k.shade(v(0.40, 0.39, 0.35), 0.15)
        k.bar(PAINT, v(3.20 * sinf(a), 2.8, 3.20 * cosf(a)), v(1.96 * sinf(a), 10.1, 1.96 * cosf(a)), v(cosf(a), 0.0, 0.0 - sinf(a)), 0.085, 0.05, 0.03)
    }
    // gallery with stays
    k.shade(grey_wood(), 0.1)
    for q in 0..40 {
        let a = PI * 2.0 * q.to_f32() / 40.0; k.shade(grey_wood(), 0.35)
        k.bar(WOOD, v(2.7 * sinf(a), 3.55, 2.7 * cosf(a)), v(4.15 * sinf(a), 3.55, 4.15 * cosf(a)), v(cosf(a), 0.0, 0.0 - sinf(a)), 0.27, 0.03, 0.02)
    }
    for q in 0..16 {
        let a = PI * 2.0 * (q.to_f32() + 0.5) / 16.0; let a1 = PI * 2.0 * (q.to_f32() + 1.5) / 16.0
        let p = v(4.05 * sinf(a), 3.55, 4.05 * cosf(a)); let p1 = v(4.05 * sinf(a1), 3.55, 4.05 * cosf(a1)); let up = v(0.0, 1.0, 0.0)
        k.shade(v(0.42, 0.40, 0.36), 0.2)
        k.bar(PAINT, p, p.add(up), v(1.0, 0.0, 0.0), 0.04, 0.04, 0.02); k.bar(PAINT, p.add(up), p1.add(up), v(0.0, 0.0, 1.0), 0.05, 0.03, 0.02); k.ln(PAINT, p.add(up.mul(0.5)), p1.add(up.mul(0.5)), 0.022)
        if q % 2 == 0 { k.shade(dark_wood(), 0.2); k.bar(WOOD, v(3.0 * sinf(a), 2.1, 3.0 * cosf(a)), v(3.95 * sinf(a), 3.5, 3.95 * cosf(a)), v(cosf(a), 0.0, 0.0 - sinf(a)), 0.06, 0.06, 0.02) }
    }
    // door and windows
    k.ink(0.055, 0.095, 0.075); k.bb(PAINT, -0.62, 0.35, 3.06, 0.62, 2.25, 3.24, 0.02); k.ink(0.42, 0.40, 0.36)
    k.bb(PAINT, -0.74, 0.35, 3.05, -0.62, 2.37, 3.28, 0.01); k.bb(PAINT, 0.62, 0.35, 3.05, 0.74, 2.37, 3.28, 0.01); k.bb(PAINT, -0.74, 2.25, 3.05, 0.74, 2.39, 3.30, 0.01)
    k.ink(0.40, 0.38, 0.34); k.bb(STONE, -1.0, 0.02, 2.9, 1.0, 0.35, 3.8, 0.03); k.ink(0.10, 0.09, 0.08); k.sp(METAL, 0.45, 1.25, 3.27, 0.045)
    k.win(true, v(0.42, 0.40, 0.36), 0.0, 5.35, 2.80, 0.62, 0.86); k.win(false, v(0.42, 0.40, 0.36), 0.0, 7.75, 2.38, 0.52, 0.70)
    // cap: an upturned boat
    let s = k.m[PAINT].positions.len(); k.ink(0.47, 0.455, 0.41); let nu = 26u64; let nv = 14u64
    for j in 0..nv + 1 { for q in 0..nu + 1 {
        let a = PI * 2.0 * q.to_f32() / nu.to_f32(); let w = j.to_f32() / nv.to_f32(); let r = 2.08 * std.f32.pow(cosf(w * PI * 0.5), 0.62); let y = 10.05 + 2.30 * sinf(w * PI * 0.5) + 0.12 * absf(sinf(a)) * (1.0 - w)
        let nn = v(sinf(a) * cosf(w * 1.45), sinf(w * 1.45) + 0.05, cosf(a) * cosf(w * 1.45)).unit()
        k.m[PAINT].vertex(v(r * sinf(a) * (0.94), y, r * 1.12 * cosf(a)), nn, q.to_f32() / nu.to_f32() * 5.0, w * 1.3)
    } }
    for j in 0..nv { for q in 0..nu { let o = s + j * (nu + 1) + q; k.m[PAINT].triangle(o, o + 1, o + nu + 2); k.m[PAINT].triangle(o, o + nu + 2, o + nu + 1) } }
    k.done(PAINT, s)
    k.ink(0.20, 0.19, 0.18); ngon(mut k, WOOD, 24, 9.92, 10.16, 2.10, 2.12)
    k.ink(0.09, 0.07, 0.055); k.pole(WOOD, v(0.0, 11.2, 1.6), v(0.0, 11.25, 3.4), 0.20, 0.19, 0.0)
    k.ink(0.42, 0.40, 0.36); k.sp(PAINT, 0.0, 12.45, 0.0, 0.13); k.ln(METAL, v(0.0, 12.4, 0.0), v(0.0, 13.1, 0.0), 0.02)
    // scoop wheel housing and a run of stakes
    k.ink(0.080, 0.074, 0.070); k.turn3(3.75, 0.9, 1.45)
    for q in 0..9 { k.shade(dark_wood(), 0.3); k.tide = 0.5; let x = 5.5 + 0.42 * q.to_f32(); k.pole(BARK, v(x, -1.2, 2.2 + k.rr(-0.1, 0.1)), v(x + k.rr(-0.05, 0.05), 0.75 + k.rr(-0.15, 0.3), 2.2), 0.085, 0.07, 0.03); k.tide = -99.0 }
    // grass foot
    for _q in 0..900 { let x = k.rr(-6.2, 6.2); k.shade(v(0.115, 0.120, 0.042), 0.5); k.blade(LEAF, v(x, 0.12 * NZ.fbm3(x, 0.0, 0.0, 2u32) - 0.15, k.rr(3.0, 4.6)), v(k.rr(-0.4, 0.6), 1.0, 0.2), k.rr(0.25, 0.75), 0.018, k.rr(0.3, 1.2), k.rr(-0.8, 0.8)) }
    k.ink(0.085, 0.072, 0.040); k.lump(EARTH, v(0.0, -0.95, 0.5), 7.2, 1.15, 4.0, 0.22)
}
priv fn ngon(mut k: Kit, i: u64, sides: u64, y0: f32, y1: f32, r0: f32, r1: f32) {
    let s = k.m[i].positions.len(); let t = uvs(i); let off = k.r() * 3.0
    for q in 0..sides {
        let a = PI * 2.0 * (q.to_f32() - 0.5) / sides.to_f32(); let b = PI * 2.0 * (q.to_f32() + 0.5) / sides.to_f32(); let m = 0.5 * (a + b)
        let nn = v(sinf(m), 0.08, cosf(m)).unit(); let w = r0 * 2.0 * sinf(PI / sides.to_f32()); let sub = 10u64; let bs = k.m[i].positions.len(); let grain = i == WOOD
        for g in 0..sub + 1 { let u = g.to_f32() / sub.to_f32()
            let p = v(mixf(sinf(a), sinf(b), u), 0.0, mixf(cosf(a), cosf(b), u)); let sag = 0.012 * NZ.fbm3(p.x * 2.0, y0 * 3.0, p.z * 2.0, 2u32)
            let ux = (u + q.to_f32()) * w * t + off
            k.m[i].vertex(v(p.x * r0, y0 + sag, p.z * r0), nn, if grain { y0 * t } else { ux }, if grain { ux } else { y0 * t }); k.m[i].vertex(v(p.x * r1, y1 + sag, p.z * r1), nn, if grain { y1 * t } else { ux }, if grain { ux } else { y1 * t })
        }
        for g in 0..sub { let o = bs + g * 2; k.m[i].triangle(o, o + 2, o + 3); k.m[i].triangle(o, o + 3, o + 1) }
    }
    k.done(i, s)
}
/// Scoop wheel in a boarded half drum.
priv fn Kit.turn3(mut k: Kit, x: f32, y: f32, r: f32) {
    for q in 0..15 { let a = PI * q.to_f32() / 14.0; let b = PI * (q.to_f32() + 0.92) / 14.0; k.shade(v(0.085, 0.080, 0.078), 0.4)
        let p = v(x + r * cosf(a), y + r * sinf(a), 2.5); let e = v(x + r * cosf(b), y + r * sinf(b), 2.5)
        if q < 14 { k.bar(WOOD, p, e, v(0.0, 0.0, 1.0), 0.55, 0.035, 0.01) } }
    k.bar(WOOD, v(x - r, -0.5, 2.5), v(x - r, y, 2.5), v(0.0, 0.0, 1.0), 0.55, 0.035, 0.01); k.bar(WOOD, v(x + r, -0.5, 2.5), v(x + r, y, 2.5), v(0.0, 0.0, 1.0), 0.55, 0.035, 0.01)
    for q in 0..12 { let a = PI * 2.0 * q.to_f32() / 12.0; k.shade(dark_wood(), 0.3); k.tide = 0.45; k.bar(WOOD, v(x + 0.15 * cosf(a), y + 0.15 * sinf(a), 2.55), v(x + r * 0.93 * cosf(a), y + r * 0.93 * sinf(a), 2.55), v(0.0, 0.0, 1.0), 0.30, 0.03, 0.0); k.tide = -99.0 }
    k.ink(0.12, 0.07, 0.04); k.ring(METAL, x, y, 2.95, r * 0.62, 0.035); k.dot(METAL, x, y, 3.0, 0.16)
}
priv fn Kit.dot(mut k: Kit, i: u64, x: f32, y: f32, z: f32, r: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_tube(v(x, y, z - 0.12), v(x, y, z), bloodshot.TubeOptions { r0: r, r1: r, segments: 20, cap: true }); k.done(i, s)
}
/// Four sails about the origin, lattice on the trailing side, torn cloth on two of them.
priv fn sails(mut k: Kit) {
    for q in 0..4 {
        let a = PI * 0.5 * q.to_f32() + 0.32; let d = v(cosf(a), sinf(a), 0.0); let e = v(0.0 - sinf(a), cosf(a), 0.0)
        k.shade(v(0.34, 0.30, 0.24), 0.2); k.bar(WOOD, d.mul(-0.4), d.mul(6.9), e, 0.095, 0.085, 0.05)
        k.shade(v(0.36, 0.32, 0.26), 0.2)
        for r in 0..3 { let o = 0.34 + 0.42 * r.to_f32(); k.bar(WOOD, d.mul(1.5).add(e.mul(o)), d.mul(6.75).add(e.mul(o + 0.02)), e, 0.026, 0.020, 0.05) }
        k.bar(WOOD, d.mul(1.5).sub(e.mul(0.26)), d.mul(6.7).sub(e.mul(0.26)), e, 0.024, 0.020, 0.05)
        for r in 0..17 { let l = 1.5 + 0.328 * r.to_f32(); if q == 2 && (r == 9 || r == 13) { continue }
            k.shade(v(0.36, 0.32, 0.26), 0.3); k.bar(WOOD, d.mul(l).sub(e.mul(0.28)), d.mul(l + k.rr(-0.03, 0.03)).add(e.mul(1.24 + k.rr(-0.03, 0.05))), d, 0.024, 0.018, 0.03) }
        // canvas, reefed on two arms and in tatters on one
        let from = if q == 0 { 1.55f32 } else if q == 1 { 3.6f32 } else if q == 3 { 5.0f32 } else { 9.0f32 }
        if from < 8.0 {
            let s = k.m[CLOTH].positions.len(); k.ink(0.42, 0.24, 0.13); let nu = 34u64; let nv = 9u64
            for j in 0..nv + 1 { for g in 0..nu + 1 {
                let u = g.to_f32() / nu.to_f32(); let w = j.to_f32() / nv.to_f32(); let l = mixf(from, 6.72, u)
                let edge = if g == 0 { 0.28 * NZ.fbm3(w * 9.0, q.to_f32() * 3.0, 1.0, 3u32) } else { 0.0 }
                let wave = 0.055 * sinf(u * 19.0 + w * 2.0) * w + 0.05 * NZ.fbm3(u * 8.0, w * 3.0, q.to_f32(), 2u32)
                let p = d.mul(l + edge).add(e.mul(mixf(0.06, 1.20 + 0.07 * NZ.fbm3(u * 14.0, 2.0, q.to_f32(), 2u32), w))).add(v(0.0, 0.0, 0.05 + wave))
                k.m[CLOTH].vertex(p, v(0.0, 0.0, 1.0).add(d.mul(-1.1 * cosf(u * 19.0 + w * 2.0) * w)).unit(), u, w)
            } }
            for j in 0..nv { for g in 0..nu { if from > 3.0 && NZ.hash2(g.to_i32() + q.to_i32() * 77, j.to_i32()) < 0.07 { continue }
                let o = s + j * (nu + 1) + g; k.m[CLOTH].triangle(o, o + 1, o + nu + 2); k.m[CLOTH].triangle(o, o + nu + 2, o + nu + 1) } }
            k.done(CLOTH, s)
        }
    }
    k.ink(0.10, 0.075, 0.055); k.dot(METAL, 0.0, 0.0, 0.24, 0.30); k.ink(0.30, 0.10, 0.05); k.dot(METAL, 0.0, 0.0, 0.30, 0.12)
}

/// Boathouse on stilts: black boards, sagging shingle roof, open door with a boat's nose, a lit window, a slip.
priv fn boathouse(mut k: Kit) {
    let y0 = 1.05f32; let ye = 3.55f32
    for q in 0..7 { for r in 0..2 { k.shade(dark_wood(), 0.25); k.tide = 0.55; let x = -4.5 + 1.5 * q.to_f32(); k.pole(BARK, v(x, -1.4, 1.75 - 3.4 * r.to_f32()), v(x + k.rr(-0.05, 0.05), y0, 1.75 - 3.4 * r.to_f32()), 0.14, 0.12, 0.04); k.tide = -99.0 } }
    k.shade(dark_wood(), 0.1); k.bar(WOOD, v(-4.9, y0, 1.86), v(4.9, y0, 1.86), v(0.0, 1.0, 0.0), 0.11, 0.07, 0.05)
    // wall boards, upright
    let x = -4.62f32
    while x < 4.6 {
        let w = k.rr(0.085, 0.125); let c = x + w
        let door = c > -3.35 && c < -0.55; let win = c > 1.35 && c < 2.55
        k.shade(v(0.082, 0.062, 0.048), 0.55); let z = 1.80 + k.rr(-0.006, 0.010); let foot = y0 - k.rr(0.02, 0.16)
        if door { k.bar(WOOD, v(c, 3.02, z), v(c, ye + 0.05, z), v(1.0, 0.0, 0.0), w, 0.016, 0.02) }
        else if win { k.bar(WOOD, v(c, foot, z), v(c, 1.95, z), v(1.0, 0.0, 0.0), w, 0.016, 0.02); k.bar(WOOD, v(c, 2.88, z), v(c, ye + 0.05, z), v(1.0, 0.0, 0.0), w, 0.016, 0.02) }
        else { k.bar(WOOD, v(c, foot, z), v(c + k.rr(-0.012, 0.012), ye + 0.05, z), v(1.0, 0.0, 0.0), w, 0.016, 0.02) }
        x += 2.0 * w + 0.006
    }
    k.ink(0.012, 0.010, 0.010); k.bx(PLAIN, -4.6, y0, -1.6, 4.6, ye, 0.2)
    // frames, door leaf swung open, window with a lamp in it
    k.shade(grey_wood(), 0.1); k.bar(WOOD, v(-3.42, y0 - 0.5, 1.85), v(-3.42, 3.10, 1.85), v(1.0, 0.0, 0.0), 0.07, 0.04, 0.02); k.bar(WOOD, v(-0.48, y0 - 0.5, 1.85), v(-0.48, 3.10, 1.85), v(1.0, 0.0, 0.0), 0.07, 0.04, 0.02); k.bar(WOOD, v(-3.6, 3.06, 1.86), v(-0.3, 3.04, 1.86), v(0.0, 1.0, 0.0), 0.075, 0.04, 0.02)
    for q in 0..5 { k.shade(v(0.075, 0.115, 0.105), 0.35); let cx = -0.36 + 0.15 * q.to_f32(); k.bar(PAINT, v(cx, 1.0 + k.rr(-0.04, 0.04), 1.92 + 0.05 * q.to_f32()), v(cx, 3.0, 1.92 + 0.05 * q.to_f32()), v(1.0, 0.0, 0.3), 0.073, 0.016, 0.01) }
    k.win(true, v(0.36, 0.34, 0.30), 1.95, 1.98, 1.84, 0.98, 0.80)
    // the slip and a boat nose
    k.tide = 0.45; for q in 0..14 { k.shade(grey_wood(), 0.4); let u = q.to_f32() / 13.0; k.bar(WOOD, v(-3.3, mixf(y0 - 0.1, -0.35, u), 1.9 + 2.2 * u), v(-0.6, mixf(y0 - 0.1, -0.35, u) + 0.01, 1.9 + 2.2 * u), v(0.0, 0.3, 1.0), 0.078, 0.02, 0.02) } k.tide = -99.0
    k.at(-1.95, 1.15, 1.3, 1.32); hull(mut k, 3.6, 0.62, 0.42, v(0.10, 0.17, 0.20), v(0.40, 0.36, 0.28)); k.home()
    // roof
    k.ink(0.150, 0.128, 0.105); k.roof(SLATE, -5.15, 5.15, ye - 0.05, 5.55, 0.0, 2.15, 0.06)
    k.shade(dark_wood(), 0.1); k.bar(WOOD, v(-5.2, 5.66, 0.0), v(5.2, 5.64, 0.0), v(0.0, 0.0, 1.0), 0.10, 0.05, 0.12)
    for q in 0..9 { k.shade(dark_wood(), 0.2); let x2 = -4.8 + 1.2 * q.to_f32(); k.bar(WOOD, v(x2, ye - 0.14, 2.28), v(x2, ye - 0.02, 1.7), v(1.0, 0.0, 0.0), 0.04, 0.05, 0.0) }
    k.ink(0.09, 0.075, 0.07); k.tb(METAL, v(3.4, 4.7, 0.6), v(3.4, 6.35, 0.6), 0.10, 0.10); k.turn(METAL, [pf(0.0, 0.16), pf(0.17, 0.0), pf(0.15, -0.02), pf(0.0, 0.05)], 3.4, 6.45, 0.6, 16u32)
    // moss, nets, oars, floats
    for _q in 0..30 { k.shade(v(0.10, 0.125, 0.035), 0.4); let u = k.rr(0.05, 0.95); let w = k.rr(0.0, 0.95); k.lump(PLAIN, v(mixf(-5.0, 5.0, u), mixf(ye, 5.55, w) + 0.10, 2.15 * (1.0 - w) + 0.05), k.rr(0.05, 0.16), 0.035, k.rr(0.04, 0.10), 0.4) }
    for q in 0..2 { k.shade(v(0.36, 0.28, 0.17), 0.2); let ox = 3.35 + 0.22 * q.to_f32(); k.ln(WOOD, v(ox, 1.0, 2.02), v(ox + 0.25, 3.25, 1.90), 0.024); k.bar(WOOD, v(ox + 0.21, 2.75, 1.92), v(ox + 0.27, 3.42, 1.89), v(1.0, 0.0, 0.0), 0.07, 0.012, 0.0) }
    for q in 0..7 { k.shade(if q % 3 == 0 { v(0.42, 0.10, 0.045) } else { v(0.40, 0.33, 0.20) }, 0.2); k.sp(PLAIN, 0.35 + 0.14 * q.to_f32(), 2.55 - 0.16 * absf(sinf(q.to_f32() * 2.1)) - 0.05 * q.to_f32(), 1.90, 0.075) }
    k.ink(0.055, 0.085, 0.075); for q in 0..13 { let xx = 0.25 + 0.085 * q.to_f32(); k.cb(CLOTH, v(xx, 2.62, 1.86), v(xx + 0.10, 1.35 + 0.2 * sinf(q.to_f32()), 1.88), 0.04, 0.006) } for q in 0..9 { k.cb(CLOTH, v(0.25, 2.55 - 0.13 * q.to_f32(), 1.87), v(1.32, 2.50 - 0.13 * q.to_f32(), 1.87), 0.07, 0.006) }
}
/// Clinker hull along X, bow at +X, keel at y = 0, centred on x = 0.
priv fn hull(mut k: Kit, len: f32, beam: f32, depth: f32, outc: bloodshot.V3, inc: bloodshot.V3) {
    let nu = 40u64; let strakes = 6u64
    for side in 0..2 {
        let sg = if side == 0 { 1.0f32 } else { -1.0f32 }
        for j in 0..strakes {
            k.shade(if j + 1 == strakes { inc } else { outc }, 0.22)
            let s = k.m[PAINT].positions.len(); let b0 = j.to_f32() / strakes.to_f32(); let b1 = (j + 1).to_f32() / strakes.to_f32() + 0.02; let off = k.r()
            for g in 0..nu + 1 { let u = g.to_f32() / nu.to_f32()
                let q0 = section(u, b0, len, beam, depth, sg, 0.012); let q1 = section(u, b1, len, beam, depth, sg, 0.0)
                let nn = v(if u > 0.7 { (u - 0.7) * 1.8 } else { -0.05 }, -0.40 + 0.35 * b0, sg).unit()
                k.m[PAINT].vertex(q0, nn, off + b0, u * len * 0.8); k.m[PAINT].vertex(q1, nn, off + b1, u * len * 0.8)
            }
            for g in 0..nu { let o = s + g * 2; if side == 0 { k.m[PAINT].triangle(o, o + 2, o + 3); k.m[PAINT].triangle(o, o + 3, o + 1) } else { k.m[PAINT].triangle(o, o + 3, o + 2); k.m[PAINT].triangle(o, o + 1, o + 3) } }
            k.done(PAINT, s)
        }
        // gunwale
        k.shade(v(0.27, 0.19, 0.11), 0.15)
        for g in 0..18 { let a = section(g.to_f32() / 18.0, 1.0, len, beam, depth, sg, 0.012); let b = section((g + 1).to_f32() / 18.0, 1.0, len, beam, depth, sg, 0.012); k.bar(WOOD, a, b, v(0.0, 1.0, 0.0), 0.030, 0.022, 0.0) }
    }
    for q in 0..3 { k.shade(v(0.27, 0.20, 0.12), 0.2); let u = 0.22 + 0.25 * q.to_f32(); let a = section(u, 0.80, len, beam, depth, 1.0, 0.0); let b = section(u, 0.80, len, beam, depth, -1.0, 0.0); k.bar(WOOD, a, b, v(1.0, 0.0, 0.0), 0.11, 0.018, 0.0) }
    k.shade(v(0.20, 0.13, 0.08), 0.1); let t = section(0.0, 1.0, len, beam, depth, 1.0, 0.0)
    k.bar(PAINT, v(t.x - 0.01, 0.06, 0.0), v(t.x - 0.05, t.y + 0.02, 0.0), v(0.0, 0.0, 1.0), beam * 0.62, 0.02, 0.0)
    let p = section(1.0, 1.0, len, beam, depth, 1.0, 0.0); k.bar(WOOD, v(len * 0.40, 0.02, 0.0), v(p.x + 0.02, p.y + 0.09, 0.0), v(0.0, 0.0, 1.0), 0.03, 0.04, 0.0)
}
priv fn section(u: f32, b: f32, len: f32, beam: f32, depth: f32, sg: f32, out: f32) -> bloodshot.V3 {
    let w = beam * (if u < 0.62 { mixf(0.62, 1.0, sinf(u / 0.62 * PI * 0.5)) } else { cosf((u - 0.62) / 0.38 * PI * 0.5) })
    let sheer = depth * (1.0 + 0.55 * std.f32.pow(absf(u - 0.35) / 0.65, 2.0))
    let rake = if u > 0.8 { (u - 0.8) * 5.0 * b * 0.10 * len } else { 0.0 - (1.0 - u / 0.8) * b * 0.05 }
    v((u - 0.5) * len * 0.90 + rake, sheer * std.f32.pow(b, 1.12) + 0.02, sg * (w * std.f32.pow(b + 0.02, 0.42) * 0.98 + out))
}
priv fn boat_blue(mut k: Kit) {
    hull(mut k, 4.6, 0.80, 0.52, v(0.075, 0.150, 0.185), v(0.44, 0.40, 0.30))
    k.shade(v(0.36, 0.27, 0.16), 0.1); k.ln(WOOD, v(-2.0, 0.60, 0.35), v(1.3, 0.72, 0.55), 0.022); k.bar(WOOD, v(1.2, 0.71, 0.55), v(1.85, 0.75, 0.58), v(0.0, 1.0, 0.0), 0.07, 0.012, 0.0); k.ln(WOOD, v(-1.7, 0.60, 0.10), v(1.5, 0.70, 0.30), 0.022)
    k.ink(0.13, 0.15, 0.10); k.lump(PLAIN, v(-0.55, 0.60, 0.1), 0.62, 0.20, 0.42, 0.5); k.ink(0.40, 0.32, 0.20); k.cb(PLAIN, v(2.28, 0.86, 0.0), v(3.0, 0.02, 0.2), 0.12, 0.016)
    k.ink(0.44, 0.20, 0.07); k.sp(PLAIN, -1.05, 0.40, 0.86, 0.10); k.sp(PLAIN, 0.95, 0.42, 0.80, 0.10)
}
priv fn boat_red(mut k: Kit) {
    hull(mut k, 4.0, 0.74, 0.50, v(0.300, 0.060, 0.036), v(0.40, 0.38, 0.33))
    // short mast, furled lug sail the colour of tea
    k.shade(v(0.33, 0.24, 0.14), 0.1); k.pole(WOOD, v(0.62, 0.10, 0.0), v(0.52, 3.95, 0.0), 0.055, 0.032, 0.02); k.pole(WOOD, v(-1.55, 1.02, 0.08), v(1.05, 1.42, 0.08), 0.035, 0.028, 0.02)
    for q in 0..12 { let u = q.to_f32() / 12.0; k.shade(v(0.34, 0.125, 0.055), 0.35); k.lump(CLOTH, v(mixf(-1.40, 0.88, u), mixf(1.13, 1.49, u), 0.10), 0.17, 0.105, 0.10, 0.45); if q % 3 == 1 { k.ink(0.46, 0.38, 0.26); k.lnring(mixf(-1.40, 0.88, u), mixf(1.13, 1.49, u)) } }
    k.ink(0.30, 0.24, 0.16); k.ln(PLAIN, v(0.53, 3.8, 0.0), v(1.98, 0.80, 0.0), 0.008); k.ln(PLAIN, v(0.53, 3.8, 0.0), v(-1.72, 0.66, 0.1), 0.008)
    k.ink(0.42, 0.10, 0.05); k.blade(CLOTH, v(0.52, 3.93, 0.0), v(-1.0, 0.1, 0.0), 0.42, 0.05, 0.3, 1.2)
}
priv fn Kit.lnring(mut k: Kit, x: f32, y: f32) { k.ln(PLAIN, v(x, y + 0.13, 0.12), v(x + 0.01, y - 0.15, 0.18), 0.012) }

/// A punt that will not be going anywhere: half sunk, ribs showing, boards gone, moss and a coot's nest.
priv fn wreck(mut k: Kit) {
    k.tide = 0.32
    k.x = bloodshot.Transform3D.at(v(0.0, -0.30, 0.0)).rotated_about(v(0.0, 0.0, 1.0), 0.11).rotated_about(v(1.0, 0.0, 0.0), 0.42)
    for j in 0..5 { for part in 0..3 { if (j == 3 && part == 1) || (j == 2 && part == 2) || (j == 4 && part == 0) { continue }
        k.shade(v(0.150, 0.125, 0.100), 0.45); let xa = -2.6 + 1.75 * part.to_f32(); let y = 0.06 + 0.155 * j.to_f32(); k.bar(WOOD, v(xa, y, 0.72 + 0.04 * j.to_f32()), v(xa + 1.75 - (if j == 3 && part == 0 { 0.5 } else { 0.02 }), y + k.rr(-0.02, 0.02), 0.72 + 0.04 * j.to_f32()), v(0.0, 1.0, 0.0), 0.077, 0.016, 0.06) } }
    for q in 0..10 { k.shade(dark_wood(), 0.35); let x = -2.45 + 0.54 * q.to_f32(); k.bar(WOOD, v(x, 0.0, 0.66), v(x + k.rr(-0.03, 0.03), 0.80 + k.rr(-0.08, 0.26), 0.82), v(1.0, 0.0, 0.0), 0.032, 0.032, 0.03); k.bar(WOOD, v(x, 0.0, -0.66), v(x, 0.72 + k.rr(-0.1, 0.25), -0.78), v(1.0, 0.0, 0.0), 0.032, 0.032, 0.03); k.bar(WOOD, v(x, 0.02, -0.7), v(x, 0.02, 0.7), v(1.0, 0.0, 0.0), 0.03, 0.03, 0.0) }
    for j in 0..5 { k.shade(v(0.12, 0.10, 0.08), 0.4); k.bar(WOOD, v(-2.6, 0.06 + 0.155 * j.to_f32(), -0.74), v(2.6, 0.06 + 0.155 * j.to_f32(), -0.74), v(0.0, 1.0, 0.0), 0.076, 0.016, 0.06) }
    k.shade(dark_wood(), 0.1); k.bar(WOOD, v(2.62, 0.0, -0.8), v(3.15, 0.95, -0.7), v(0.0, 0.0, 1.0), 0.05, 0.05, 0.0); k.bar(WOOD, v(2.62, 0.0, 0.7), v(3.2, 0.98, 0.72), v(0.0, 0.0, 1.0), 0.05, 0.05, 0.0)
    k.tide = -99.0; k.home()
    for _q in 0..150 { k.shade(v(0.105, 0.080, 0.040), 0.5); let a = k.rr(0.0, 6.28); let r = k.rr(0.05, 0.42); k.ln(REED, v(1.15 + r * cosf(a), 0.62 + 0.10 * r + k.rr(-0.04, 0.10), 0.2 + r * 0.5 * sinf(a)), v(1.15 + r * cosf(a + 0.9), 0.62 + 0.10 * r + k.rr(-0.02, 0.14), 0.2 + r * 0.5 * sinf(a + 0.9)), 0.006) }
    k.bed(-3.3, -2.1, -0.4, 0.5, 1.2, 46, 1.0, 1.7, 0.12, straw(), plume()); k.bed(2.2, 3.7, -0.4, -1.2, -0.6, 40, 1.3, 2.1, 0.10, straw(), plume())
}
/// Five-bar gate standing open in flood water, with its posts.
priv fn gate(mut k: Kit) {
    k.tide = 0.38
    k.shade(dark_wood(), 0.1); k.pole(BARK, v(-1.75, -1.2, 0.0), v(-1.72, 1.72, 0.0), 0.15, 0.135, 0.04); k.shade(dark_wood(), 0.1); k.pole(BARK, v(1.80, -1.2, 0.0), v(1.90, 1.52, 0.0), 0.14, 0.12, 0.04)
    k.lean(-1.60, 0.0, 0.18, -0.045)
    for j in 0..5 { k.shade(grey_wood(), 0.3); let y = 0.22 + [0.0f32, 0.20, 0.42, 0.68, 0.98][j]; if j == 2 { k.bar(WOOD, v(0.0, y, 0.0), v(1.75, y + 0.02, 0.0), v(0.0, 1.0, 0.0), 0.040, 0.014, 0.03) } else { k.bar(WOOD, v(0.0, y, 0.0), v(3.2, y, 0.0), v(0.0, 1.0, 0.0), 0.042, 0.014, 0.05) } }
    k.shade(grey_wood(), 0.2); k.bar(WOOD, v(0.04, 0.12, 0.03), v(0.04, 1.42, 0.03), v(1.0, 0.0, 0.0), 0.055, 0.030, 0.02); k.bar(WOOD, v(3.16, 0.14, 0.03), v(3.16, 1.30, 0.03), v(1.0, 0.0, 0.0), 0.045, 0.028, 0.02); k.bar(WOOD, v(0.05, 0.24, 0.035), v(1.62, 1.22, 0.035), v(0.0, 1.0, 0.0), 0.042, 0.014, 0.03); k.bar(WOOD, v(1.6, 0.18, 0.03), v(1.6, 1.24, 0.03), v(1.0, 0.0, 0.0), 0.04, 0.012, 0.02)
    k.home(); k.ink(0.11, 0.06, 0.035); k.ring(METAL, -1.55, 0.42, 0.20, 0.06, 0.014); k.ring(METAL, -1.55, 1.18, 0.20, 0.06, 0.014); k.cb(METAL, v(1.62, 1.05, 0.2), v(1.88, 0.95, 0.12), 0.14, 0.010)
    k.tide = -99.0
}
/// Leaning stakes and rusty wire, ten metres, made to repeat.
priv fn fence(mut k: Kit) {
    let tops: [f32; 6] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]; let xs: [f32; 6] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    for q in 0..6 { let x = 0.8 + 1.72 * q.to_f32() + k.rr(-0.18, 0.18); let t = k.rr(1.02, 1.42); let l = k.rr(-0.16, 0.16); k.shade(dark_wood(), 0.4); k.tide = 0.35; k.pole(BARK, v(x, -1.0, 0.0), v(x + l, t, 0.0), k.rr(0.06, 0.09), k.rr(0.045, 0.07), 0.08); k.tide = -99.0; tops[q] = t; xs[q] = x + l }
    k.ink(0.13, 0.065, 0.035)
    for w in 0..3 { let f = 0.86 - 0.26 * w.to_f32()
        for q in 0..5 { if w == 1 && q == 3 { continue } let a = v(xs[q], tops[q] * f, 0.07); let b = v(xs[q + 1], tops[q + 1] * f, 0.07); k.cb(METAL, a, b, k.rr(0.03, 0.10), 0.0075); for t in 1..6 { let p = a.lerp(b, t.to_f32() / 6.0).sub(v(0.0, 0.05, 0.0)); k.ln(METAL, p.add(v(-0.025, 0.02, 0.0)), p.add(v(0.025, -0.025, 0.0)), 0.004) } }
    }
    for _q in 0..46 { k.shade(v(0.42, 0.39, 0.34), 0.3); let q = (k.r() * 4.9).to_u64(); let u = k.r(); let x = mixf(xs[q], xs[q + 1], u); k.blade(CLOTH, v(x, mixf(tops[q], tops[q + 1], u) * 0.86 - 0.05, 0.07), v(-0.6 - k.r(), k.rr(-0.6, 0.5), 0.0), k.rr(0.05, 0.16), 0.005, 0.5, k.rr(-0.6, 0.6)) }
}
/// Eel traps: long withy baskets drying on a rack, a stack of them below.
priv fn eel(mut k: Kit, x: f32, y: f32, z: f32, len: f32, ang: f32) {
    let d = v(cosf(ang), sinf(ang), 0.0); let e = v(0.0 - sinf(ang), cosf(ang), 0.0)
    let rad = |u: f32| -> f32 { 0.17 * (if u < 0.12 { 1.0 + 0.5 * (0.12 - u) / 0.12 } else if u < 0.62 { mixf(0.86, 1.0, sinf((u - 0.12) / 0.5 * PI)) } else { mixf(0.86, 0.16, (u - 0.62) / 0.38) }) }
    for q in 0..18 { let a = 2.0 * PI * q.to_f32() / 18.0; k.shade(v(0.25, 0.155, 0.075), 0.4)
        for g in 0..12 { let u = g.to_f32() / 12.0; let u1 = (g + 1).to_f32() / 12.0; let r = rad(u); let r1 = rad(u1)
            k.ln(REED, v(x, y, z).add(d.mul(u * len)).add(e.mul(r * cosf(a))).add(v(0.0, 0.0, r * sinf(a))), v(x, y, z).add(d.mul(u1 * len)).add(e.mul(r1 * cosf(a))).add(v(0.0, 0.0, r1 * sinf(a))), 0.0062) } }
    for g in 0..15 { let u = g.to_f32() / 14.0; let r = rad(u) + 0.004; k.shade(v(0.28, 0.17, 0.08), 0.4)
        for q in 0..14 { let a = 2.0 * PI * q.to_f32() / 14.0; let b = 2.0 * PI * (q + 1).to_f32() / 14.0; k.ln(REED, v(x, y, z).add(d.mul(u * len)).add(e.mul(r * cosf(a))).add(v(0.0, 0.0, r * sinf(a))), v(x, y, z).add(d.mul(u * len)).add(e.mul(r * cosf(b))).add(v(0.0, 0.0, r * sinf(b))), 0.0095) } }
}
priv fn eel_rack(mut k: Kit) {
    for q in 0..3 { k.tide = 0.4; k.shade(dark_wood(), 0.3); let x = -1.9 + 1.9 * q.to_f32(); k.pole(BARK, v(x, -1.1, 0.0), v(x + k.rr(-0.06, 0.06), 1.95, 0.0), 0.075, 0.055, 0.05); k.tide = -99.0 }
    k.shade(grey_wood(), 0.2); k.pole(BARK, v(-2.25, 1.82, 0.08), v(2.3, 1.90, 0.08), 0.05, 0.04, 0.03); k.pole(BARK, v(-2.2, 1.05, 0.08), v(2.2, 1.02, 0.08), 0.045, 0.04, 0.03)
    for q in 0..5 { eel(mut k, -1.62 + 0.80 * q.to_f32() + k.rr(-0.06, 0.06), 1.80, 0.16, k.rr(1.15, 1.35), -1.57 + k.rr(-0.10, 0.10)) }
    k.ink(0.055, 0.085, 0.075); for q in 0..16 { let x = 0.95 + 0.075 * q.to_f32(); k.cb(CLOTH, v(x, 1.86, 0.02), v(x + 0.05, 0.35 + 0.18 * sinf(q.to_f32() * 0.8), 0.03), 0.02, 0.005) } for q in 0..14 { k.cb(CLOTH, v(0.95, 1.78 - 0.10 * q.to_f32(), 0.02), v(2.10, 1.76 - 0.10 * q.to_f32(), 0.02), 0.06, 0.005) }
}
/// Plank footbridge on trestles, a good arch to fly under. 14 m long, deck 3.1 m up in the middle.
priv fn footbridge(mut k: Kit) {
    let dk = |x: f32| -> f32 { 1.75 + 1.45 * cosf(x / 7.0 * PI * 0.5) }
    for q in 0..5 { let x = [-6.4f32, -4.1, 0.0 - 2.5, 2.5, 4.3][q]; if q == 0 { continue } for r in 0..2 { let z = -0.75 + 1.5 * r.to_f32(); k.shade(dark_wood(), 0.25); k.tide = 0.55; k.pole(BARK, v(x + (if x < 0.0 { -0.25 } else { 0.25 }), -1.4, z * 1.25), v(x, dk(x) - 0.08, z), 0.135, 0.11, 0.05); k.tide = -99.0 }
        k.shade(dark_wood(), 0.2); k.bar(WOOD, v(x, dk(x) - 0.20, -1.0), v(x, dk(x) - 0.20, 1.05), v(1.0, 0.0, 0.0), 0.07, 0.10, 0.02)
        k.shade(dark_wood(), 0.2); let sx = if x < 0.0 { 1.0f32 } else { -1.0f32 }; if absf(x) < 3.0 { k.bar(WOOD, v(x + 0.05 * sx, 1.55, 0.80), v(x + 1.35 * sx, dk(x + 1.35 * sx) - 0.14, 0.80), v(0.0, 1.0, 0.0), 0.065, 0.045, 0.03) } }
    for q in 0..14 { let x = -7.0 + q.to_f32(); for r in 0..2 { let z = -0.62 + 1.24 * r.to_f32(); k.shade(dark_wood(), 0.2); k.bar(WOOD, v(x - 0.03, dk(x) - 0.10, z), v(x + 1.03, dk(x + 1.0) - 0.10, z), v(0.0, 1.0, 0.0), 0.10, 0.045, 0.02) } }
    let x = -6.95f32
    while x < 7.0 { if k.r() > 0.05 { k.shade(grey_wood(), 0.42); k.bar(WOOD, v(x, dk(x) + 0.03 + k.rr(-0.006, 0.012), -0.90 - k.rr(0.0, 0.1)), v(x, dk(x) + 0.03, 0.92 + k.rr(0.0, 0.12)), v(1.0, 0.0 - 0.32 * sinf(x / 7.0 * PI * 0.5), 0.0), 0.076, 0.020, 0.02) } x += 0.166 }
    for q in 0..8 { let xx = -6.6 + 1.886 * q.to_f32(); k.shade(grey_wood(), 0.2); k.bar(WOOD, v(xx, dk(xx) - 0.2, 0.86), v(xx + k.rr(-0.03, 0.03), dk(xx) + 1.02, 0.86), v(1.0, 0.0, 0.0), 0.045, 0.040, 0.02)
        if q < 7 { let x2 = xx + 1.886; k.shade(grey_wood(), 0.25); k.bar(WOOD, v(xx - 0.04, dk(xx) + 0.98, 0.90), v(x2 + 0.04, dk(x2) + 0.98, 0.90), v(0.0, 1.0, 0.0), 0.045, 0.026, 0.04); if q != 4 { k.shade(grey_wood(), 0.25); k.bar(WOOD, v(xx, dk(xx) + 0.50, 0.90), v(x2, dk(x2) + 0.50, 0.90), v(0.0, 1.0, 0.0), 0.035, 0.018, 0.04) } } }
    k.shade(dark_wood(), 0.1); k.pole(WOOD, v(0.0, dk(0.0), -0.86), v(0.0, dk(0.0) + 2.35, -0.86), 0.06, 0.045, 0.02); k.bar(WOOD, v(0.0, dk(0.0) + 2.28, -0.84), v(0.55, dk(0.0) + 2.30, -0.84), v(0.0, 1.0, 0.0), 0.030, 0.022, 0.0); k.lantern(0.46, dk(0.0) + 2.26, -0.80, 1.0)
}
/// Birdwatchers' hide on stilts with a ladder, thatched, a slot of lamplight.
priv fn hide(mut k: Kit) {
    for q in 0..2 { for r in 0..2 { let x = -1.7 + 3.4 * q.to_f32(); let z = -1.1 + 2.2 * r.to_f32(); k.shade(dark_wood(), 0.2); k.tide = 0.5; k.pole(BARK, v(x * 1.22, -1.4, z * 1.2), v(x, 3.3, z), 0.15, 0.12, 0.05); k.tide = -99.0 } }
    k.shade(dark_wood(), 0.2); k.bar(WOOD, v(-1.95, 0.95, 1.22), v(1.80, 3.0, 1.16), v(0.0, 1.0, 0.0), 0.06, 0.035, 0.03); k.bar(WOOD, v(1.95, 0.95, 1.30), v(-1.80, 3.0, 1.24), v(0.0, 1.0, 0.0), 0.06, 0.035, 0.03)
    k.shade(dark_wood(), 0.1); k.bar(WOOD, v(-2.3, 3.28, 1.25), v(2.3, 3.28, 1.25), v(0.0, 1.0, 0.0), 0.10, 0.06, 0.04)
    for q in 0..13 { if q == 8 || q == 9 { k.shade(v(0.17, 0.135, 0.10), 0.3); let y = 3.42 + 0.155 * q.to_f32(); k.bar(WOOD, v(-2.05, y, 1.2), v(-1.62, y, 1.2), v(0.0, 1.0, 0.0), 0.083, 0.018, 0.0); k.bar(WOOD, v(1.35, y, 1.2), v(2.05, y, 1.2), v(0.0, 1.0, 0.0), 0.083, 0.018, 0.0); continue }
        k.shade(v(0.17, 0.135, 0.10), 0.45); let y = 3.42 + 0.155 * q.to_f32(); k.bar(WOOD, v(-2.05, y, 1.2 + 0.004 * (q % 3).to_f32()), v(2.05, y + k.rr(-0.01, 0.01), 1.2), v(0.0, 1.0, 0.0), 0.083, 0.018, 0.03) }
    k.ink(0.62, 0.30, 0.10); k.bx(GLOW, -1.62, 4.55, 0.75, 1.35, 4.95, 0.80); k.ink(0.02, 0.015, 0.012); k.bx(PLAIN, -2.0, 3.35, -1.0, 2.0, 5.4, 0.7)
    k.ink(0.03, 0.022, 0.018); k.lump(PLAIN, v(-0.62, 4.66, 0.95), 0.13, 0.17, 0.1, 0.05); k.lump(PLAIN, v(-0.62, 4.50, 0.95), 0.24, 0.12, 0.1, 0.05)
    k.shade(grey_wood(), 0.1); k.bar(WOOD, v(-1.75, 4.52, 1.30), v(1.5, 4.52, 1.30), v(0.0, 0.0, 1.0), 0.12, 0.018, 0.02)
    k.ink(0.215, 0.155, 0.080); k.roof(THATCH, -2.65, 2.65, 5.15, 6.75, 0.0, 1.75, 0.20)
    for _q in 0..420 { k.shade(v(0.25, 0.175, 0.085), 0.45); k.blade(REED, v(k.rr(-2.65, 2.65), 5.20 + k.rr(-0.05, 0.14), 1.86), v(k.rr(-0.25, 0.25), -1.0, 0.35), k.rr(0.16, 0.42), 0.010, 0.1, k.rr(-0.5, 0.5)) }
    for _q in 0..150 { k.shade(v(0.25, 0.175, 0.085), 0.4); k.blade(REED, v(k.rr(-2.6, 2.6), 6.86, 0.10), v(k.rr(-0.5, 0.5), 0.5, 0.6), k.rr(0.12, 0.30), 0.010, 1.0, k.rr(-0.5, 0.5)) }
    k.shade(dark_wood(), 0.1); k.pole(BARK, v(-2.7, 6.93, 0.05), v(2.7, 6.93, 0.05), 0.045, 0.04, 0.03)
    k.tide = 0.5; for q in 0..2 { k.shade(grey_wood(), 0.2); let x = 2.62 + 0.0 * q.to_f32(); k.bar(WOOD, v(x + 0.95 + 0.42 * q.to_f32(), -1.0, 1.3), v(x - 0.25 + 0.42 * q.to_f32(), 3.6, 1.0), v(1.0, 0.0, 0.0), 0.045, 0.03, 0.03) } for q in 0..12 { let u = (q.to_f32() + 1.0) / 13.0; k.shade(grey_wood(), 0.3); k.bar(WOOD, v(mixf(3.52, 2.34, u), mixf(-1.0, 3.6, u), mixf(1.32, 1.02, u)), v(mixf(4.05, 2.86, u), mixf(-1.0, 3.6, u) + k.rr(-0.02, 0.02), mixf(1.32, 1.02, u)), v(0.0, 1.0, 0.0), 0.030, 0.022, 0.01) } k.tide = -99.0
    k.bed(-3.6, -1.2, -0.4, 0.6, 1.8, 90, 1.3, 2.2, 0.10, straw(), plume()); k.bed(0.4, 2.6, -0.4, -1.6, -0.4, 70, 1.3, 2.3, 0.10, straw(), plume())
}
