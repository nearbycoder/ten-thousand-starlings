
// ---------------------------------------------------------------- the night ferry
priv fn ferry() -> Kit {
    let k = new_kit(0.6, 11.0, 27.0)
    let h = Hull { xs: -28.0, xb: 26.0, low: -1.3, beam: 6.0, deck: 5.0, bow_up: 2.5, stern_up: 0.7, rake: 4.6, counter: 2.4, fine: 1.0, sfull: 1.3 }
    k.hull(BOOT, h, -1.3, 0.55, 0.0)
    k.hull(WHITE, h, 0.55, 0.72, 0.015)
    k.hull(BLACK, h, 0.72, 100.83, 0.0)
    k.hull(WHITE, h, 100.83, 101.0, 0.02)
    k.strake(BLACK, h, 100.83, 0.0, 1.0, 0.10)
    k.strake(WOOD, h, 101.0, 0.0, 1.0, 0.11)
    k.strake(BLACK, h, 2.95, 0.03, 0.93, 0.075)
    k.deck(WOOD, h, 0.05)
    // two rows of portholes
    for i in 0..27 {
        let x = -23.0 + i.to_f32() * 1.72
        if i % 7 == 6 { continue }
        k.port(hsh(i, 3) > 0.22, x, 3.45, h.z_at(x, 3.45), 0.24)
        if i % 3 != 1 && i > 1 && i < 24 { k.port(hsh(i, 5) > 0.5, x + 0.4, 1.9, h.z_at(x + 0.4, 1.9), 0.20) }
    }
    // shell door, lit, with a pilot ladder
    k.bx(LITDIM, -4.9, 1.35, 5.7, -3.5, 3.35, 5.93)
    k.bx(BLACK, -5.05, 1.2, 5.8, -4.9, 3.5, 6.05); k.bx(BLACK, -3.5, 1.2, 5.8, -3.35, 3.5, 6.05); k.bx(BLACK, -5.05, 3.35, 5.8, -3.35, 3.5, 6.1)
    for i in 0..9 { k.bx(WOOD, -4.55, -0.6 + i.to_f32() * 0.24, 6.06, -3.95, -0.54 + i.to_f32() * 0.24, 6.16) }
    k.ln(ROPE, v(-4.5, 1.6, 6.1), v(-4.5, -0.7, 6.1), 0.02); k.ln(ROPE, v(-4.0, 1.6, 6.1), v(-4.0, -0.7, 6.1), 0.02)
    // anchor in its hawse
    let az = h.z_at(24.2, 5.0)
    k.sp(IRON, 24.2, 5.1, az, 0.36)
    k.ln(IRON, v(24.2, 5.0, az + 0.2), v(24.1, 3.6, az + 0.12), 0.12)
    k.cb(IRON, v(23.4, 4.0, az + 0.15), v(24.8, 4.0, az + 0.1), 0.42, 0.12)
    // first deck: the saloon behind a covered promenade
    k.bb(CREAM, -22.0, 5.0, -4.3, 16.0, 7.75, 4.3, 0.12)
    k.bx(WOOD, -22.05, 5.0, 4.25, 16.05, 5.75, 4.36)
    for i in 0..21 {
        let x = -20.7 + i.to_f32() * 1.76
        if i == 6 || i == 14 {
            k.bb(WOOD, x - 0.48, 5.1, 4.2, x + 0.48, 7.3, 4.42, 0.03); k.port(true, x, 6.6, 4.42, 0.22)
            continue
        }
        k.win(litpick(i, 11, 0.10), WHITE, x, 6.0, 4.36, 1.06, 1.18)
    }
    // slab, pillars, ceiling lamps
    k.bb(WHITE, -24.6, 7.75, -5.7, 17.4, 7.98, 5.7, 0.05)
    k.bx(IRON, -24.6, 7.98, 5.5, 17.4, 8.04, 5.62)
    for i in 0..13 {
        let x = -24.0 + i.to_f32() * 3.4
        let y0 = h.pt(h.u_of(x, 101.0), 101.0).y
        k.ln(WHITE, v(x, y0, 5.45), v(x, 7.78, 5.45), 0.075)
        k.ln(WHITE, v(x, 7.2, 5.45), v(x + 0.55, 7.76, 5.45), 0.045); k.ln(WHITE, v(x, 7.2, 5.45), v(x - 0.55, 7.76, 5.45), 0.045)
        if i < 12 { k.el(LAMP, x + 1.7, 7.66, 4.9, 0.17, 0.10, 0.17) }
    }
    // second deck: cabins
    k.bb(WHITE, -20.0, 7.98, -4.2, 14.6, 10.42, 4.2, 0.12)
    for i in 0..23 {
        let x = -18.9 + i.to_f32() * 1.46
        if i % 6 == 5 { k.bb(WOOD, x - 0.42, 8.05, 4.1, x + 0.42, 10.0, 4.3, 0.03); k.port(true, x, 9.4, 4.3, 0.19); continue }
        k.win(litpick(i, 23, 0.26), CREAM, x, 8.75, 4.24, 0.72, 0.92)
    }
    k.bb(WHITE, -21.8, 10.42, -5.6, 15.8, 10.62, 5.6, 0.05)
    k.rail(WHITE, v(-24.5, 8.0, 5.6), v(17.3, 8.0, 5.6), 1.08, 1.7, 4)
    for i in 0..11 { k.ln(WHITE, v(-21.4 + i.to_f32() * 3.7, 8.0, 5.45), v(-21.4 + i.to_f32() * 3.7, 10.5, 5.45), 0.06)
        k.el(LAMP, -19.6 + i.to_f32() * 3.5, 10.36, 4.8, 0.13, 0.08, 0.13) }
    // stern stairs and flag
    for i in 0..10 { k.bx(WOOD, -24.4 + i.to_f32() * 0.27, 5.45 + i.to_f32() * 0.25, 3.0, -24.1 + i.to_f32() * 0.27, 5.52 + i.to_f32() * 0.25, 5.0) }
    k.ln(WHITE, v(-24.6, 6.4, 5.05), v(-21.8, 8.95, 5.05), 0.04)
    k.ln(WOOD, v(-29.4, 5.7, 0.0), v(-31.2, 9.0, 0.0), 0.06)
    for i in 0..10 { let a = i.to_f32(); k.bx(RED, -31.1 - a * 0.19, 7.6 + 0.10 * sinf(a * 0.9) - a * 0.03, -0.02 + 0.05 * sinf(a), -30.9 - a * 0.19, 8.8 + 0.10 * sinf(a * 0.9) - a * 0.03, 0.03 + 0.05 * sinf(a)) }
    // benches and life rings on the promenade
    for i in 0..5 { let x = -17.0 + i.to_f32() * 6.8; k.ringz(RED, x, 8.62, 5.72, 0.30, 0.085); k.ringz(WHITE, x, 8.62, 5.71, 0.30, 0.07) }
    // third deck and boats
    k.bb(CREAM, -12.0, 10.62, -3.4, 12.0, 12.9, 3.4, 0.12)
    for i in 0..15 { let x = -11.0 + i.to_f32() * 1.52; k.win(litpick(i, 37, 0.3), WHITE, x, 11.35, 3.44, 0.8, 0.85) }
    k.bb(WHITE, -13.4, 12.9, -4.2, 13.4, 13.08, 4.2, 0.05)
    k.rail(WHITE, v(-21.6, 10.62, 5.5), v(15.6, 10.62, 5.5), 1.05, 1.6, 3)
    k.lifeboat(-15.6, 11.3, 5.0, 5.6); k.lifeboat(-8.4, 11.3, 5.0, 5.6); k.lifeboat(-1.2, 11.3, 5.0, 5.6); k.lifeboat(6.0, 11.3, 5.0, 5.6)
    // wheelhouse with raked glass and wings
    k.bb(WHITE, 7.4, 13.08, -3.3, 14.0, 15.6, 3.3, 0.14)
    for i in 0..6 { k.win(if i == 3 { LITDIM } else if i == 0 { GLASS } else { LITDIM }, WOOD, 8.2 + i.to_f32() * 1.06, 14.1, 3.34, 0.88, 0.95) }
    k.bb(WHITE, 6.9, 15.6, -3.8, 14.7, 15.82, 3.8, 0.07)
    k.bb(WOOD, 10.6, 13.08, 3.2, 14.2, 14.15, 5.4, 0.06)
    k.rail(BRASS, v(10.7, 14.15, 5.4), v(14.1, 14.15, 5.4), 0.25, 1.1, 1)
    k.sp(REDLAMP, 14.35, 14.4, 5.0, 0.18)
    // searchlight, horn, radar
    k.ln(IRON, v(13.4, 15.8, 1.5), v(13.4, 16.5, 1.5), 0.08); k.tb(BRASS, v(13.1, 16.75, 1.5), v(13.8, 16.85, 1.5), 0.34, 0.42); k.dot(LAMP, 13.5, 16.8, 1.95, 0.24, 0.2)
    // funnel, two bands, soot
    let fx = -3.2f32
    k.meshes[RED].sweep([bloodshot.section3d(v(fx, 13.0, 0.0), 2.05, 1.45), bloodshot.section3d(v(fx - 0.35, 15.6, 0.0), 1.98, 1.42), bloodshot.section3d(v(fx - 0.7, 18.2, 0.0), 1.92, 1.40)], v(1.0, 0.0, 0.0), 40, 8)
    k.meshes[WHITE].sweep([bloodshot.section3d(v(fx - 0.37, 15.8, 0.0), 2.03, 1.46), bloodshot.section3d(v(fx - 0.52, 16.9, 0.0), 2.01, 1.45)], v(1.0, 0.0, 0.0), 40, 4)
    k.meshes[BLACK].sweep([bloodshot.section3d(v(fx - 0.62, 17.7, 0.0), 1.99, 1.44), bloodshot.section3d(v(fx - 0.82, 19.2, 0.0), 1.95, 1.42)], v(1.0, 0.0, 0.0), 40, 4)
    k.meshes[BLACK].sweep([bloodshot.section3d(v(fx - 0.82, 19.12, 0.0), 2.10, 1.56), bloodshot.section3d(v(fx - 0.85, 19.42, 0.0), 2.10, 1.56)], v(1.0, 0.0, 0.0), 40, 2)
    k.ln(BRASS, v(fx + 1.95, 13.0, 0.6), v(fx + 1.25, 19.6, 0.6), 0.10); k.ln(BLACK, v(fx - 1.6, 13.0, 1.2), v(fx - 2.2, 19.9, 1.0), 0.13)
    for i in 0..18 { let t = i.to_f32() / 17.0; k.ln(IRON, v(fx + 0.9 - 0.7 * t, 13.2 + t * 5.6, 1.42), v(fx + 1.3 - 0.7 * t, 13.2 + t * 5.6, 1.40), 0.025) }
    k.cowl(2.6, 13.0, 1.6, 0.34, 2.2, 1.0); k.cowl(4.6, 13.0, 0.4, 0.40, 2.7, 1.0); k.cowl(-7.2, 13.0, 1.8, 0.36, 2.3, 1.0); k.cowl(-9.6, 13.0, 0.8, 0.30, 1.9, -1.0)
    k.bb(CREAM, -12.4, 13.05, 0.5, -10.6, 14.1, 2.6, 0.08)
    for i in 0..4 { k.tb(WHITE, v(-0.4 + i.to_f32() * 1.0, 13.4, 3.6), v(0.4 + i.to_f32() * 1.0, 13.4, 3.6), 0.30, 0.30) }
    // masts, stays and lights from end to end
    k.tb(CREAM, v(11.4, 15.8, 0.0), v(10.7, 23.6, 0.0), 0.20, 0.09)
    k.ln(CREAM, v(9.5, 20.6, 0.0), v(12.4, 20.75, 0.0), 0.07); k.bb(WHITE, 10.2, 18.2, -0.5, 12.6, 18.45, 0.5, 0.06)
    k.lamp(LAMP, 10.95, 22.4, 0.25, 0.20); k.sp(REDLAMP, 10.7, 23.75, 0.0, 0.12)
    k.tb(CREAM, v(-17.4, 10.6, 0.0), v(-18.0, 20.2, 0.0), 0.18, 0.08); k.lamp(LAMP, -17.95, 18.6, 0.25, 0.18)
    k.ln(CREAM, v(-19.2, 17.2, 0.0), v(-16.5, 17.3, 0.0), 0.06)
    k.festoon(v(30.0, 7.8, 0.0), v(10.7, 23.3, 0.0), 1.6, 1.25, 0.12)
    k.festoon(v(10.7, 23.3, 0.0), v(-18.0, 20.0, 0.0), 1.5, 1.35, 0.12)
    k.festoon(v(-18.0, 20.0, 0.0), v(-30.4, 7.8, 0.0), 1.1, 1.25, 0.12)
    for s in 0..3 { let q = s.to_f32(); k.ln(IRON, v(11.0, 21.4, 0.0), v(8.2 - q * 0.9, 15.8, 3.0), 0.02); k.ln(IRON, v(-17.8, 18.8, 0.0), v(-20.2 - q * 0.6, 10.7, 4.2), 0.02) }
    // foredeck: bulwark rail, windlass, hatch, derrick
    k.sheer_rail(WHITE, h, 0.80, 0.985, 11, 1.05, 3)
    k.sheer_rail(WHITE, h, 0.0, 0.10, 5, 1.05, 3)
    k.bb(IRON, 21.5, 5.6, 0.8, 23.2, 6.7, 2.6, 0.10); k.tb(IRON, v(21.9, 6.6, 2.7), v(21.9, 6.6, 0.6), 0.5, 0.5)
    k.bb(WOOD, 17.6, 5.3, -2.0, 20.4, 6.2, 2.6, 0.08); k.bb(CANVAS, 17.5, 6.15, -2.1, 20.5, 6.4, 2.7, 0.08)
    move k
}

// ---------------------------------------------------------------- the coaster: rust, hatches, deck lamps
priv fn coaster() -> Kit {
    let k = new_kit(-0.5, 7.6, 19.0)
    let h = Hull { xs: -20.0, xb: 19.0, low: -1.2, beam: 4.6, deck: 2.7, bow_up: 2.6, stern_up: 1.0, rake: 2.6, counter: 1.8, fine: 1.35, sfull: 1.5 }
    k.hull(BOOT, h, -1.2, 0.5, 0.0)
    k.hull(TEAL, h, 0.5, 100.90, 0.0)
    k.hull(RUST, h, 100.90, 101.0, 0.015)
    k.strake(RUST, h, 101.0, 0.0, 1.0, 0.09); k.strake(RUST, h, 1.7, 0.02, 0.97, 0.10)
    k.deck(RUST, h, 0.1)
    // frames showing through hungry plating
    for i in 0..30 { let u = 0.06 + i.to_f32() * 0.029; let a = h.pt(u, 0.6); let b = h.pt(u, 100.88); k.ln(TEAL, a.add(v(0.0, 0.0, -0.02)), b.add(v(0.0, 0.0, -0.02)), 0.045) }
    for i in 0..9 { k.meshes[BLACK].push_mesh(bloodshot.mesh_torus(0.42, 0.17, 24, 10), bloodshot.Transform3D.at(v(-14.0 + i.to_f32() * 3.4, 1.0 + 0.12 * hsh(i, 4), h.z_at(-14.0 + i.to_f32() * 3.4, 1.0) + 0.22)))
        k.ln(ROPE, v(-14.0 + i.to_f32() * 3.4, 1.4, h.z_at(-14.0 + i.to_f32() * 3.4, 1.0) + 0.2), v(-14.0 + i.to_f32() * 3.4, 3.0, 4.5), 0.03) }
    // hatches and coamings
    for i in 0..3 {
        let x = -7.0 + i.to_f32() * 6.6
        k.bb(RUST, x, 2.6, -3.0, x + 5.9, 3.9, 3.0, 0.08)
        for j in 0..6 { k.bx(IRON, x + 0.4 + j.to_f32() * 1.0, 2.7, 2.98, x + 0.5 + j.to_f32() * 1.0, 3.85, 3.12) }
        k.bb(CANVAS, x - 0.1, 3.85, -3.1, x + 6.0, 4.15, 3.1, 0.10)
        for j in 0..5 { k.bx(WOOD, x + 0.5 + j.to_f32() * 1.1, 4.12, -3.0, x + 0.65 + j.to_f32() * 1.1, 4.22, 3.12) }
    }
    // crates and drums lashed on the after hatch
    for i in 0..4 { k.tb(if i % 2 == 0 { RED } else { TEAL }, v(-6.2 + i.to_f32() * 0.75, 4.15, 1.6), v(-6.2 + i.to_f32() * 0.75, 5.05, 1.6), 0.32, 0.32) }
    k.bb(WOOD, 0.4, 4.15, 0.6, 2.2, 5.5, 2.4, 0.04); k.bb(WOOD, 2.3, 4.15, 0.4, 3.5, 5.0, 2.2, 0.04)
    k.cb(ROPE, v(0.1, 4.2, 2.45), v(3.8, 4.2, 2.3), -1.25, 0.03)
    // deckhouse aft
    k.bb(CREAM, -18.6, 3.3, -3.4, -9.0, 6.1, 3.4, 0.12)
    k.bb(RUST, -19.2, 6.05, -4.0, -8.4, 6.25, 4.0, 0.05)
    for i in 0..5 { k.port(i != 1, -17.4 + i.to_f32() * 1.75, 4.95, 3.43, 0.25) }
    k.bb(WOOD, -10.0, 3.4, 3.3, -9.2, 5.5, 3.5, 0.03)
    k.bb(WHITE, -17.0, 6.25, -3.0, -9.8, 8.7, 3.0, 0.12)
    for i in 0..5 { k.win(if i == 2 { GLASS } else if i == 4 { LITDIM } else { LIT }, WOOD, -16.1 + i.to_f32() * 1.35, 7.2, 3.04, 0.95, 0.9) }
    k.bb(WHITE, -17.6, 8.7, -3.5, -9.2, 8.92, 3.5, 0.06)
    k.rail(RUST, v(-19.1, 6.25, 3.9), v(-8.5, 6.25, 3.9), 1.0, 1.3, 3)
    k.meshes[BLACK].sweep([bloodshot.section3d(v(-15.0, 8.8, 0.0), 1.05, 0.85), bloodshot.section3d(v(-15.3, 11.0, 0.0), 0.98, 0.8), bloodshot.section3d(v(-15.45, 12.0, 0.0), 0.96, 0.8)], v(1.0, 0.0, 0.0), 28, 6)
    k.meshes[RED].sweep([bloodshot.section3d(v(-15.12, 9.7, 0.0), 1.06, 0.87), bloodshot.section3d(v(-15.27, 10.7, 0.0), 1.04, 0.86)], v(1.0, 0.0, 0.0), 28, 3)
    k.cowl(-12.2, 8.9, 1.4, 0.26, 1.7, 1.0); k.cowl(-18.4, 6.2, 2.6, 0.24, 1.5, -1.0)
    k.ringz(RED, -10.8, 6.95, 3.96, 0.32, 0.09)
    // two derricks with deck lamps
    for i in 0..2 {
        let x = -0.75 + i.to_f32() * 6.6 + (if i == 0 { -0.6f32 } else { 0.0f32 })
        let top = 14.2f32
        k.tb(CREAM, v(x, 2.6, 0.0), v(x, top, 0.0), 0.24, 0.13)
        k.bb(RUST, x - 0.5, 2.6, -0.6, x + 0.5, 4.6, 0.7, 0.08)
        k.ln(CREAM, v(x - 1.3, 11.6, 0.0), v(x + 1.3, 11.6, 0.0), 0.08)
        k.tb(CREAM, v(x + 0.2, 4.8, 0.3), v(x + 5.6, 10.6, 0.5), 0.12, 0.08)
        k.cb(IRON, v(x, top - 0.3, 0.0), v(x + 5.6, 10.6, 0.5), 0.12, 0.025)
        k.ln(ROPE, v(x + 5.6, 10.6, 0.5), v(x + 5.6, 6.6, 0.5), 0.025); k.bb(IRON, x + 5.45, 6.2, 0.35, x + 5.75, 6.7, 0.65, 0.04)
        k.lamp(LAMP, x + 1.25, 11.25, 0.25, 0.22); k.lamp(LAMP, x - 1.25, 11.25, 0.25, 0.22)
        k.ln(IRON, v(x, top - 0.2, 0.0), v(x - 3.2, 2.8, 4.2), 0.022); k.ln(IRON, v(x, top - 0.2, 0.0), v(x - 2.2, 2.8, 4.2), 0.022)
    }
    k.sp(REDLAMP, 6.0, 14.4, 0.0, 0.15)
    k.tb(CREAM, v(-13.2, 8.9, 0.0), v(-13.2, 14.6, 0.0), 0.12, 0.06); k.lamp(LAMP, -13.2, 13.6, 0.2, 0.18)
    k.cb(IRON, v(5.85, 14.2, 0.0), v(21.0, 6.2, 0.0), 0.5, 0.025); k.cb(IRON, v(-13.2, 14.4, 0.0), v(-1.35, 14.0, 0.0), 0.35, 0.02)
    k.sheer_rail(RUST, h, 0.76, 0.98, 10, 0.95, 2); k.sheer_rail(RUST, h, 0.0, 0.08, 4, 0.95, 2)
    k.bb(IRON, 14.0, 4.0, -0.8, 15.4, 5.2, 1.6, 0.1); k.tb(IRON, v(14.5, 5.0, 1.7), v(14.5, 5.0, -0.8), 0.45, 0.45)
    let az = h.z_at(17.6, 3.6); k.ln(IRON, v(17.7, 3.9, az + 0.12), v(17.6, 2.7, az + 0.08), 0.10); k.cb(IRON, v(17.1, 3.0, az + 0.2), v(18.1, 3.0, az), 0.34, 0.10)
    k.lamp(LAMP, 20.6, 7.0, 0.3, 0.16); k.ln(IRON, v(20.6, 5.3, 0.2), v(20.6, 7.0, 0.2), 0.05)
    move k
}

// ---------------------------------------------------------------- the trawler: nets, a gulls' perch
priv fn trawler() -> Kit {
    let k = new_kit(-0.3, 5.3, 13.6)
    let h = Hull { xs: -8.2, xb: 7.6, low: -0.9, beam: 2.7, deck: 1.5, bow_up: 1.9, stern_up: 0.35, rake: 1.9, counter: 0.7, fine: 1.2, sfull: 1.7 }
    k.hull(BOOT, h, -0.9, 0.32, 0.0)
    k.hull(WHITE, h, 0.32, 0.42, 0.01)
    k.hull(TEAL, h, 0.42, 100.86, 0.0)
    k.hull(CREAM, h, 100.86, 101.0, 0.012)
    k.strake(WOOD, h, 101.0, 0.0, 1.0, 0.085); k.strake(WOOD, h, 100.86, 0.0, 1.0, 0.06); k.strake(WOOD, h, 0.95, 0.02, 0.96, 0.05)
    k.deck(WOOD, h, 0.35)
    for i in 0..10 { let u = 0.12 + i.to_f32() * 0.085; let a = h.pt(u, 0.5); let b = h.pt(u, 100.84); k.ln(TEAL, a.sub(v(0.0, 0.0, 0.01)), b.sub(v(0.0, 0.0, 0.01)), 0.03) }
    // tyre fenders
    for i in 0..5 { let x = -5.6 + i.to_f32() * 2.3; let z = h.z_at(x, 0.9)
        k.meshes[BLACK].push_mesh(bloodshot.mesh_torus(0.30, 0.12, 22, 9), bloodshot.Transform3D.at(v(x, 0.75, z + 0.14)).pitch(std.f32.PI * 0.5))
        k.ln(ROPE, v(x, 1.05, z + 0.12), v(x + 0.02, 1.7, z), 0.022) }
    // wheelhouse
    k.bb(WHITE, 0.0, 1.4, -1.6, 3.4, 4.1, 1.6, 0.10)
    k.bx(WOOD, -0.02, 1.4, 1.55, 3.42, 2.35, 1.63)
    for i in 0..3 { k.win(if i == 1 { LITDIM } else { LIT }, WOOD, 0.62 + i.to_f32() * 1.08, 2.85, 1.62, 0.76, 0.78) }
    k.bb(TEAL, -0.45, 4.08, -1.95, 3.85, 4.28, 1.95, 0.07)
    k.bb(WOOD, -0.06, 1.5, 0.6, 0.06, 3.6, 1.3, 0.02)
    k.ringz(RED, 1.7, 1.95, 1.70, 0.27, 0.075)
    k.meshes[BLACK].sweep([bloodshot.section3d(v(0.5, 4.2, -0.6), 0.18, 0.18), bloodshot.section3d(v(0.5, 5.4, -0.6), 0.17, 0.17), bloodshot.section3d(v(0.3, 5.75, -0.6), 0.19, 0.19)], v(0.0, 0.0, 1.0), 14, 5)
    // mast, crosstree perch, lamps
    k.tb(WOOD, v(2.3, 4.2, 0.0), v(2.2, 10.6, 0.0), 0.13, 0.07)
    k.ln(WOOD, v(0.9, 8.5, 0.0), v(3.6, 8.55, 0.0), 0.07); k.ln(WOOD, v(1.4, 9.7, 0.0), v(3.0, 9.72, 0.0), 0.05)
    k.lamp(LAMP, 2.25, 7.7, 0.22, 0.19); k.lamp(LAMP, 2.25, 9.05, 0.2, 0.14); k.sp(REDLAMP, 2.2, 10.75, 0.0, 0.10)
    k.lamp(LAMP, -0.35, 3.85, 1.7, 0.15)
    k.ln(IRON, v(2.25, 9.9, 0.0), v(8.9, 3.6, 0.0), 0.02); k.ln(IRON, v(2.3, 8.5, 0.0), v(-7.6, 5.6, 0.0), 0.02)
    k.ln(IRON, v(2.25, 9.2, 0.0), v(3.9, 2.2, 2.1), 0.02); k.ln(IRON, v(2.25, 9.2, 0.0), v(4.6, 2.4, 2.0), 0.02); k.ln(IRON, v(2.25, 9.2, 0.0), v(-0.8, 1.9, 2.4), 0.02)
    for i in 0..9 { let t = 0.12 + i.to_f32() * 0.09; let a = v(3.9, 2.2, 2.1).lerp(v(2.25, 9.2, 0.0), t); let b = v(4.6, 2.4, 2.0).lerp(v(2.25, 9.2, 0.0), t); k.ln(ROPE, a, b, 0.014) }
    // stern gantry with the net drum
    for s in 0..2 { let z = if s == 0 { 1.7f32 } else { -1.7f32 }
        k.meshes[RUST].sweep([bloodshot.section3d(v(-7.4, 1.3, z), 0.13, 0.13), bloodshot.section3d(v(-7.5, 4.0, z), 0.12, 0.12), bloodshot.section3d(v(-7.0, 5.3, z * 0.95), 0.12, 0.12), bloodshot.section3d(v(-5.4, 5.7, z * 0.95), 0.11, 0.11)], v(0.0, 0.0, 1.0), 10, 6) }
    k.ln(RUST, v(-7.2, 5.1, -1.7), v(-7.2, 5.1, 1.7), 0.12); k.ln(RUST, v(-5.4, 5.7, -1.6), v(-5.4, 5.7, 1.6), 0.10)
    k.tb(RUST, v(-5.6, 2.5, 1.5), v(-5.6, 2.5, 1.62), 0.95, 0.95); k.tb(NET, v(-5.6, 2.5, -1.4), v(-5.6, 2.5, 1.5), 0.72, 0.72)
    for i in 0..18 { let a = i.to_f32() * 0.35; k.ln(ROPE, v(-5.6, 2.5, 1.64), v(-5.6 + 0.9 * cosf(a), 2.5 + 0.9 * sinf(a), 1.64), 0.02) }
    // hung nets, folded in the light: a boom swung aft
    k.tb(WOOD, v(1.6, 4.4, 0.3), v(-5.0, 8.6, 0.6), 0.10, 0.07); k.ln(IRON, v(2.25, 9.8, 0.0), v(-5.0, 8.6, 0.6), 0.02)
    let net = bloodshot.Mesh3D {}
    let nx = 46u64; let ny = 34u64
    for i in 0..nx + 1 { for j in 0..ny + 1 {
        let u = i.to_f32() / nx.to_f32(); let w = j.to_f32() / ny.to_f32()
        let top = v(1.0, 4.75, 0.3).lerp(v(-4.8, 8.4, 0.6), u)
        let bot = v(0.2, 2.1, 1.5).lerp(v(-4.4, 1.9, 1.5), u)
        let fold = sinf(u * 34.0 + 1.6 * sinf(w * 3.0)) * (0.05 + 0.15 * w)
        let p = top.lerp(bot, w).add(v(0.25 * sinf(w * 3.1 + u * 5.0) * w, -0.35 * sinf(u * 9.4) * w * w, fold))
        let e = v(0.03, 0.0, cosf(u * 34.0) * (0.05 + 0.15 * w) * 34.0 / 6.0 * 0.03)
        net.vertex(p, v(0.0, 0.0, 1.0).sub(v(e.z * 26.0, 0.0, 0.0)).unit(), u, w)
    } }
    // open mesh: draw the net as threads, both ways
    for i in 0..nx + 1 { for j in 0..ny {
        let a = net.positions[i * (ny + 1) + j]; let b = net.positions[i * (ny + 1) + j + 1]
        k.meshes[NET].push_tube(a, b, bloodshot.TubeOptions { r0: 0.017, r1: 0.017, segments: 4, cap: false })
        if i < nx { let c = net.positions[(i + 1) * (ny + 1) + j + (if (i + j) % 2 == 0 { 1u64 } else { 0u64 })]
            k.meshes[NET].push_tube(a, c, bloodshot.TubeOptions { r0: 0.015, r1: 0.015, segments: 4, cap: false }) }
    } }
    for i in 0..15 { let p = net.positions[(3 * i + 1) * (ny + 1) + ny]; k.el(RED, p.x, p.y, p.z + 0.05, 0.13, 0.09, 0.09) }
    // fish boxes, buoys, coil
    for i in 0..3 { k.bb(if i == 1 { RED } else { TEAL }, -3.6 + i.to_f32() * 0.05, 1.45 + i.to_f32() * 0.33, 1.2, -2.6 + i.to_f32() * 0.05, 1.75 + i.to_f32() * 0.33, 2.2, 0.03) }
    k.sp(RED, -1.7, 1.95, 2.15, 0.30); k.sp(CREAM, -1.15, 1.9, 2.2, 0.26); k.sp(RED, -0.65, 1.9, 2.05, 0.22)
    k.sheer_rail(CREAM, h, 0.70, 0.98, 7, 0.75, 2)
    k.bb(IRON, 5.0, 2.0, -0.5, 5.7, 2.9, 0.7, 0.06)
    move k
}

// ---------------------------------------------------------------- the bell buoy
priv fn buoy() -> Kit {
    let k = new_kit(0.0, 2.75, 7.4)
    k.meshes[RED].push_mesh(bloodshot.Mesh3D.lathe([
        bloodshot.profile3d(0.0, -0.9), bloodshot.profile3d(0.9, -0.85), bloodshot.profile3d(1.32, -0.55), bloodshot.profile3d(1.42, -0.1)
        bloodshot.profile3d(1.42, 0.35), bloodshot.profile3d(1.30, 0.62), bloodshot.profile3d(1.02, 0.80), bloodshot.profile3d(0.0, 0.88)
    ], 72), bloodshot.Transform3D {})
    k.meshes[BLACK].push_mesh(bloodshot.mesh_torus(1.44, 0.10, 72, 12), bloodshot.Transform3D.at(v(0.0, 0.36, 0.0)))
    k.meshes[LEAF].push_mesh(bloodshot.mesh_torus(1.40, 0.09, 72, 8), bloodshot.Transform3D.at(v(0.0, -0.05, 0.0)))
    for i in 0..24 { let a = i.to_f32() / 24.0 * std.f32.TAU; k.sp(BLACK, 1.33 * cosf(a), 0.60, 1.33 * sinf(a), 0.045) }
    // four legs, three rings
    for i in 0..4 {
        let a = (i.to_f32() + 0.5) / 4.0 * std.f32.TAU + 0.22
        k.ln(RED, v(0.98 * cosf(a), 0.75, 0.98 * sinf(a)), v(0.36 * cosf(a), 4.15, 0.36 * sinf(a)), 0.062)
        k.bb(IRON, 0.98 * cosf(a) - 0.12, 0.72, 0.98 * sinf(a) - 0.12, 0.98 * cosf(a) + 0.12, 0.86, 0.98 * sinf(a) + 0.12, 0.02)
        let b = a + std.f32.TAU / 4.0
        k.ln(RED, v(0.80 * cosf(a), 1.75, 0.80 * sinf(a)), v(0.62 * cosf(b), 2.75, 0.62 * sinf(b)), 0.028)
        k.ln(RED, v(0.80 * cosf(b), 1.75, 0.80 * sinf(b)), v(0.62 * cosf(a), 2.75, 0.62 * sinf(a)), 0.028)
    }
    for i in 0..4 { let y = 0.80 + 0.0 * i.to_f32() + [0.95f32, 1.95f32, 2.75f32, 3.35f32][i]; let r = mixf(0.98, 0.36, (y - 0.75) / 3.4); k.meshes[RED].push_mesh(bloodshot.mesh_torus(r, 0.045, 48, 8), bloodshot.Transform3D.at(v(0.0, y, 0.0))) }
    // the bell and four tongues
    k.meshes[BRASS].push_mesh(bloodshot.Mesh3D.lathe([
        bloodshot.profile3d(0.0, 0.10), bloodshot.profile3d(0.31, 0.05), bloodshot.profile3d(0.39, -0.02), bloodshot.profile3d(0.42, 0.0), bloodshot.profile3d(0.36, 0.05)
        bloodshot.profile3d(0.27, 0.18), bloodshot.profile3d(0.23, 0.38), bloodshot.profile3d(0.20, 0.55), bloodshot.profile3d(0.12, 0.62), bloodshot.profile3d(0.0, 0.62)
    ], 56), bloodshot.Transform3D.at(v(0.0, 1.92, 0.0)))
    k.ln(IRON, v(0.0, 2.5, 0.0), v(0.0, 2.85, 0.0), 0.05); k.ln(IRON, v(-0.62, 2.8, 0.0), v(0.62, 2.8, 0.0), 0.04)
    for i in 0..4 { let a = (i.to_f32() + 0.1) / 4.0 * std.f32.TAU; k.ln(IRON, v(0.58 * cosf(a), 2.7, 0.58 * sinf(a)), v(0.50 * cosf(a), 1.98, 0.50 * sinf(a)), 0.022); k.sp(IRON, 0.50 * cosf(a), 1.95, 0.50 * sinf(a), 0.085) }
    // top: radar reflector, lantern
    k.tb(RED, v(0.0, 4.12, 0.0), v(0.0, 4.24, 0.0), 0.52, 0.52)
    k.bb(BLACK, -0.17, 4.24, -0.17, 0.17, 4.5, 0.17, 0.02)
    k.tb(LAMP, v(0.0, 4.5, 0.0), v(0.0, 4.92, 0.0), 0.17, 0.17)
    for i in 0..6 { let a = i.to_f32() / 6.0 * std.f32.TAU; k.ln(IRON, v(0.23 * cosf(a), 4.45, 0.23 * sinf(a)), v(0.23 * cosf(a), 4.98, 0.23 * sinf(a)), 0.018) }
    k.tb(IRON, v(0.0, 4.95, 0.0), v(0.0, 5.18, 0.0), 0.28, 0.06); k.ln(IRON, v(0.0, 5.18, 0.0), v(0.0, 5.55, 0.0), 0.02)
    // number plate and mooring chain
    k.bb(WHITE, -0.42, 3.0, 0.52, 0.42, 3.62, 0.56, 0.02)
    for i in 0..5 { let t = i.to_f32(); k.meshes[RUST].push_mesh(bloodshot.mesh_torus(0.10, 0.035, 16, 6), bloodshot.Transform3D.at(v(1.38 + 0.05 * t, 0.2 - 0.17 * t, 0.35)).scaled(0.8, 1.0, 1.3).pitch(if i % 2 == 0 { 1.57 } else { 0.4 })) }
    move k
}
