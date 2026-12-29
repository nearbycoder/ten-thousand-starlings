/// Back-to-back houses and the chapel, for behind the shops.
priv fn card_houses(mut k: Kit) {
    for i in 0..5 {
        let a = 4.8 * i.to_f32(); let b = a + 4.8; let q = 0.78 + 0.26 * rnd(i + 610); let y = 5.6f32
        let dl = i % 2 == 0; let dx = if dl { a + 0.95 } else { b - 0.95 }; let wx = if dl { b - 1.55 } else { a + 1.55 }
        k.ink(q, q * 0.93, q * 0.92); k.wall(BRICK, a, 0.0, b, y, 0.0, [arch(dx, 0.48, 0.0, 2.15, 0.36, 8), rect(wx - 0.72, 0.95, wx + 0.72, 2.5), rect(a + 0.95 - 0.45, 3.55, a + 0.95 + 0.45, 4.95), rect(b - 1.5 - 0.5, 3.55, b - 1.5 + 0.5, 4.95)])
        k.window(wx, 0.95, 1.44, 1.55, 0.0, if i == 3 { -1 } else { (i * 3 + 1).to_i64() % 16 }, 3, CREAM); k.lintel(wx, 2.5, 1.44, 0.0, true)
        k.window(a + 0.95, 3.55, 0.9, 1.4, 0.0, if i % 2 == 0 { -1 } else { 5 }, 2, CREAM); k.lintel(a + 0.95, 4.95, 0.9, 0.0, true); k.window(b - 1.5, 3.55, 1.0, 1.4, 0.0, if i == 1 { -1 } else { (i * 5 + 8).to_i64() % 16 }, 2, CREAM); k.lintel(b - 1.5, 4.95, 1.0, 0.0, true)
        let d = if i == 0 { v(0.36, 0.05, 0.04) } else if i == 1 { v(0.05, 0.13, 0.24) } else if i == 2 { v(0.06, 0.16, 0.09) } else if i == 3 { v(0.46, 0.32, 0.10) } else { v(0.16, 0.08, 0.15) }
        k.c = d; k.bx(PAINT, dx - 0.48, 0.0, -0.3, dx + 0.48, 2.12, -0.16); k.c = d.mul(0.75); for r in 0..2 { for s in 0..2 { let q0 = dx - 0.40 + 0.43 * s.to_f32(); k.bb(PAINT, q0, 0.22 + 0.95 * r.to_f32(), -0.2, q0 + 0.36, 1.0 + 0.90 * r.to_f32(), -0.13, 0.02) } }
        k.white(); k.pic(LIT, dx - 0.46, 2.18, dx + 0.46, 2.52, -0.17, 1.0, 0.2, 4.0, 8.0, false); k.ink(0.75, 0.52, 0.2); k.sp(FLAT, dx + 0.34, 1.05, -0.12, 0.035); k.bx(FLAT, dx - 0.12, 1.08, -0.2, dx + 0.12, 1.12, -0.12)
        k.ink(0.92, 0.88, 0.82); k.bb(STONE, dx - 0.62, -0.05, -0.1, dx + 0.62, 0.14, 0.45, 0.03); for j in 0..9 { let g = PI * j.to_f32() / 9.0; let h = PI * (j.to_f32() + 1.0) / 9.0; k.st(STONE, v(dx + 0.56 * cosf(g), 2.15 + 0.44 * sinf(g), 0.0), v(dx + 0.56 * cosf(h), 2.15 + 0.44 * sinf(h), 0.0), 0.07, 0.05) }
        k.ink(q, q * 0.93, q * 0.92); k.bx(BRICK, a, 3.05, -0.05, b, 3.15, 0.05); k.bx(BRICK, a, y - 0.12, -0.05, b, y, 0.10)
        k.white(); k.roof(a, b, y, 0.18, 2.5, 3.3); k.ink(0.88, 0.80, 0.80); k.stack(b - 0.05, y + 1.4, -1.9, 1.3, 2.4, 4, 120 + i); k.pipe(b - 0.12, 0.2, y - 0.15, 0.0)
        if i % 2 == 1 { k.aerial(b + 0.2, y + 3.6, -1.9, 1.3, 0.9, 0.06) }
    }
    k.ink(0.6, 0.6, 0.64); k.bb(STONE, 0.0, -0.1, 0.0, 24.0, 0.0, 1.6, 0.02)
}
priv fn card_phone(mut k: Kit) {
    let red = v(0.50, 0.024, 0.018)
    k.ink(0.06, 0.06, 0.062); k.bb(PAINT, -0.50, 0.0, -0.5, 0.50, 0.10, 0.50, 0.02)
    // lit cream boards, darker where the sides turn towards us
    k.white(); k.pic(LIT, -0.36, 0.32, 0.36, 2.02, 0.36, 1.7, 0.7, 16.0, 6.0, false)
    k.ink(0.30, 0.17, 0.085); k.bx(FLAT, -0.36, 0.32, 0.360, -0.300, 2.02, 0.362); k.bx(FLAT, 0.300, 0.32, 0.360, 0.36, 2.02, 0.362); k.ink(0.24, 0.14, 0.075); k.bx(FLAT, -0.36, 0.32, 0.360, 0.36, 0.50, 0.3625)
    // the notice nobody reads, the black board, the coin box, a dial, the handset on its hook, two directories
    k.ink(0.70, 0.65, 0.50); k.bx(FLAT, -0.22, 1.74, 0.36, 0.20, 1.95, 0.364); k.ink(0.40, 0.05, 0.035); k.bx(FLAT, -0.19, 1.905, 0.36, 0.13, 1.928, 0.365); k.ink(0.16, 0.13, 0.11); for i in 0..5 { k.bx(FLAT, -0.19, 1.875 - 0.026 * i.to_f32(), 0.36, 0.16 - 0.09 * rnd(i + 31), 1.882 - 0.026 * i.to_f32(), 0.365) }
    k.ink(0.020, 0.019, 0.022); k.bb(PAINT, -0.175, 0.985, 0.362, 0.175, 1.655, 0.372, 0.01)
    k.ink(0.075, 0.085, 0.085); k.bb(PAINT, -0.150, 1.005, 0.366, 0.150, 1.300, 0.392, 0.014); k.ink(0.46, 0.45, 0.41); k.bb(IRON, -0.115, 1.245, 0.38, -0.045, 1.275, 0.398, 0.004); k.bb(IRON, -0.020, 1.245, 0.38, 0.050, 1.275, 0.398, 0.004); k.bb(IRON, 0.060, 1.035, 0.38, 0.125, 1.095, 0.398, 0.006); k.tb(IRON, v(-0.09, 1.16, 0.38), v(-0.09, 1.16, 0.401), 0.022, 0.022)
    k.ink(0.44, 0.42, 0.36); k.tb(PAINT, v(0.0, 1.425, 0.37), v(0.0, 1.425, 0.388), 0.078, 0.074); k.ink(0.028, 0.027, 0.030); for i in 0..10 { let a = 0.5 + 0.52 * i.to_f32(); k.sp(FLAT, 0.055 * cosf(a), 1.425 + 0.055 * sinf(a), 0.387, 0.0105) }; k.ink(0.60, 0.56, 0.46); k.tb(PAINT, v(0.0, 1.425, 0.386), v(0.0, 1.425, 0.391), 0.030, 0.029)
    k.ink(0.032, 0.030, 0.034); k.tb(PAINT, v(-0.105, 1.585, 0.39), v(0.105, 1.585, 0.39), 0.018, 0.018); for i in 0..2 { let q = if i == 0 { -0.120f32 } else { 0.120 }; k.el(PAINT, q, 1.565, 0.392, 0.036, 0.034, 0.022) }; k.cb(FLAT, v(-0.12, 1.54, 0.392), v(-0.16, 1.10, 0.392), 0.10, 0.0065)
    k.ink(0.060, 0.045, 0.038); k.bb(FLAT, -0.300, 0.905, 0.360, 0.300, 0.935, 0.385, 0.006); k.ink(0.36, 0.055, 0.040); k.bb(FLAT, 0.060, 0.935, 0.362, 0.275, 0.975, 0.384, 0.004); k.ink(0.50, 0.38, 0.13); k.bb(FLAT, 0.080, 0.975, 0.362, 0.285, 1.005, 0.384, 0.004)
    k.c = red
    for i in 0..2 { let s = if i == 0 { -1.0f32 } else { 1.0 }; k.bb(PAINT, std.f32.min(s * 0.36, s * 0.48), 0.08, -0.46, std.f32.max(s * 0.36, s * 0.48), 2.36, 0.47, 0.018); k.bb(PAINT, std.f32.min(s * 0.345, s * 0.385), 0.3, 0.30, std.f32.max(s * 0.345, s * 0.385), 2.05, 0.44, 0.008) }
    k.bb(PAINT, -0.38, 0.08, 0.25, 0.38, 0.34, 0.44, 0.015); k.bb(PAINT, -0.30, 0.13, 0.3, 0.30, 0.29, 0.455, 0.012); k.bb(PAINT, -0.38, 2.00, 0.25, 0.38, 2.09, 0.44, 0.012)
    for r in 1..8 { let y = 0.34 + 1.66 * r.to_f32() / 8.0; k.bx(PAINT, -0.36, y - 0.011, 0.38, 0.36, y + 0.011, 0.425) }
    k.bx(PAINT, -0.235, 0.32, 0.38, -0.213, 2.02, 0.43); k.bx(PAINT, 0.213, 0.32, 0.38, 0.235, 2.02, 0.43)
    k.bb(PAINT, -0.50, 2.08, -0.48, 0.50, 2.36, 0.48, 0.02); k.ink(0.2, 0.012, 0.01); k.bx(PAINT, -0.41, 2.12, 0.4, 0.41, 2.29, 0.486); k.white(); k.pic(SIGN, -0.395, 2.135, 0.395, 2.275, 0.490, 0.0, 3.0, 2.0, 16.0, false); k.pic(LIT, -0.395, 2.135, 0.395, 2.150, 0.4905, 1.2, 0.1, 8.0, 16.0, false)
    k.c = red; k.bb(PAINT, -0.53, 2.34, -0.51, 0.53, 2.41, 0.51, 0.02)
    // segmental pediment and the domed roof
    let o = Vec.with_capacity<bloodshot.Point2>(20); o.push(px(-0.48, 2.40)); o.push(px(0.48, 2.40)); for i in 0..13 { let a = 0.62 + (PI - 1.24) * i.to_f32() / 12.0; o.push(px(0.59 * cosf(a), 2.105 + 0.59 * sinf(a))) }
    k.cut(PAINT, o.view_of(), [], 0.47, 0.94, 0.02); k.el(PAINT, 0.0, 2.52, 0.0, 0.44, 0.17, 0.42)
    k.ink(0.62, 0.40, 0.12); k.el(FLAT, 0.0, 2.52, 0.475, 0.055, 0.040, 0.012); for i in 0..5 { let a = 0.6 + 0.485 * i.to_f32(); k.sp(FLAT, 0.055 * cosf(a), 2.535 + 0.045 * sinf(a), 0.48, 0.012) }; k.bx(FLAT, -0.055, 2.475, 0.47, 0.055, 2.495, 0.487)
    k.ink(0.72, 0.50, 0.18); k.ln(FLAT, v(0.315, 1.02, 0.46), v(0.315, 1.22, 0.46), 0.012)
    k.ink(0.10, 0.012, 0.010); for i in 0..5 { k.bx(PAINT, -0.44 + 0.02 * i.to_f32(), 0.5 + 0.31 * i.to_f32(), 0.468, -0.40 + 0.02 * i.to_f32(), 0.52 + 0.31 * i.to_f32(), 0.4705) }
}
priv fn card_lock(mut k: Kit) {
    // chamber walls either side
    k.ink(0.86, 0.84, 0.80)
    for i in 0..2 { let s = if i == 0 { -1.0f32 } else { 1.0 }; let a = std.f32.min(s * 3.9, s * 7.0); let b = std.f32.max(s * 3.9, s * 7.0); k.bx(STONE, a, -0.8, -1.2, b, 1.55, 0.4); k.bb(STONE, a, 1.5, -1.3, b, 1.95, 0.62, 0.07); k.ink(0.13, 0.17, 0.095); k.bx(FLAT, a, -0.8, 0.0, b, 0.16, 0.412); k.bx(FLAT, a, 0.16, 0.0, b, 0.42, 0.406); k.ink(0.86, 0.84, 0.80)
        // ladder cut into the stone, a bollard
        k.ink(0.05, 0.05, 0.055); for j in 0..8 { let y = -0.5 + 0.3 * j.to_f32(); k.ln(IRON, v(s * 6.2 - 0.22, y, 0.46), v(s * 6.2 + 0.22, y, 0.46), 0.024) }; k.turn(IRON, [pf(0.0, 0.0), pf(0.17, 0.0), pf(0.13, 0.12), pf(0.12, 0.34), pf(0.19, 0.42), pf(0.19, 0.48), pf(0.0, 0.54)], s * 5.35, 1.94, 0.2, 20); k.ink(0.86, 0.84, 0.80) }
    // two mitred gates: heavy planks, straps, a leak or two
    for i in 0..2 {
        let s = if i == 0 { -1.0f32 } else { 1.0 }; let g = 1.0f32; let _ = g
        for j in 0..11 { let q0 = 0.05 + 3.85 * j.to_f32() / 11.0; let q1 = q0 + 0.335; let t = 0.75 + 0.45 * rnd(j + i * 40); k.ink(0.105 * t, 0.075 * t, 0.050 * t); let zz = -0.35 + 0.10 * (4.0 - q0); k.bb(FLAT, std.f32.min(s * q0, s * q1), -0.8, zz - 0.2, std.f32.max(s * q0, s * q1), 2.02, zz, 0.018) }
        for r in 0..4 { let y = -0.35 + 0.74 * r.to_f32(); k.ink(0.085, 0.060, 0.042); k.st(FLAT, v(s * 0.05, y, 0.10), v(s * 3.9, y, -0.28), 0.11, 0.09); k.ink(0.055, 0.045, 0.042); k.st(IRON, v(s * 2.6, y, 0.02), v(s * 3.9, y, -0.12), 0.045, 0.025); for n in 0..4 { k.sp(IRON, s * (2.7 + 0.32 * n.to_f32()), y, 0.10 - 0.035 * n.to_f32(), 0.030) } }
        k.ink(0.095, 0.068, 0.046); k.bb(FLAT, std.f32.min(s * 3.55, s * 3.98), -0.8, -0.5, std.f32.max(s * 3.55, s * 3.98), 2.45, 0.05, 0.05); k.bb(FLAT, std.f32.min(s * 0.03, s * 0.34), -0.8, -0.2, std.f32.max(s * 0.03, s * 0.34), 2.35, 0.24, 0.05)
        // weed and water: the slime line, spurts between the planks
        for j in 0..18 { let q = 0.2 + 3.5 * rnd(j + i * 60 + 8); let l = 0.12 + 0.5 * rnd(j * 3 + i); let t = 0.7 + 0.5 * rnd(j); k.ink(0.055 * t, 0.12 * t, 0.040 * t); k.tb(FLAT, v(s * q, 0.42, 0.14 - 0.08 * q * 0.3), v(s * q, 0.42 - l, 0.20 - 0.08 * q * 0.3), 0.035, 0.008) }
        for j in 0..3 { let q = 0.6 + 1.2 * j.to_f32() + 0.3 * rnd(j + i * 9); let y = 1.0 + 0.5 * rnd(j * 5 + i); let last = v(s * q, y, 0.10); for m in 1..9 { let t = m.to_f32() / 8.0; let p = v(s * q + s * 0.05 * t, y - 1.7 * t * t, 0.10 + 0.55 * t); k.ink(0.56, 0.64, 0.68); k.ln(PAINT, last, p, 0.012 + 0.022 * t); last = p } }
        // balance beam, white at the end where people sit
        k.ink(0.035, 0.034, 0.038); k.st(PAINT, v(s * 0.25, 2.52, 0.0), v(s * 5.9, 2.78, 0.55), 0.17, 0.19); k.ink(0.80, 0.77, 0.68); k.st(PAINT, v(s * 5.88, 2.779, 0.548), v(s * 6.85, 2.823, 0.64), 0.175, 0.195)
        // paddle gear
        k.ink(0.055, 0.055, 0.06); let gx = s * 1.75; k.bb(IRON, gx - 0.09, 2.3, 0.0, gx + 0.09, 3.75, 0.22, 0.02); k.tb(IRON, v(gx, 3.2, 0.10), v(gx, 3.2, 0.34), 0.21, 0.21); for j in 0..12 { let a = PI * j.to_f32() / 6.0; k.st(IRON, v(gx + 0.20 * cosf(a), 3.2 + 0.20 * sinf(a), 0.29), v(gx + 0.25 * cosf(a), 3.2 + 0.25 * sinf(a), 0.29), 0.024, 0.03) }; k.ink(0.72, 0.68, 0.58); k.bb(PAINT, gx - 0.10, 3.70, -0.02, gx + 0.10, 3.84, 0.24, 0.02)
    }
    // footboard and rail across the top
    k.ink(0.28, 0.22, 0.15); k.bb(FLAT, -3.7, 2.02, 0.12, 3.7, 2.10, 0.55, 0.02); k.ink(0.72, 0.68, 0.58); for i in 0..7 { let x = -3.3 + 1.1 * i.to_f32(); k.ln(PAINT, v(x, 2.1, 0.5), v(x, 3.10, 0.5), 0.024) }; k.ln(PAINT, v(-3.4, 3.10, 0.5), v(3.4, 3.10, 0.5), 0.028); k.ln(PAINT, v(-3.4, 2.62, 0.5), v(3.4, 2.62, 0.5), 0.018)
    k.ink(0.03, 0.05, 0.045); k.ln(IRON, v(-6.4, 1.95, -0.6), v(-6.4, 4.4, -0.6), 0.055); k.turn(IRON, [pf(0.0, 0.62), pf(0.10, 0.60), pf(0.25, 0.42), pf(0.24, 0.40), pf(0.0, 0.40)], -6.4, 4.35, -0.6, 8); k.white(); k.turn(BULB, [pf(0.0, 0.0), pf(0.11, 0.0), pf(0.20, 0.40), pf(0.0, 0.40)], -6.4, 4.36, -0.6, 8)
}
priv fn card_quay(mut k: Kit) {
    // stone edge: coping slabs over coursed blocks, green below the line, wet dark behind every joint
    k.ink(0.036, 0.034, 0.028); k.bx(FLAT, 0.0, -0.9, -0.8, 16.0, 1.02, 0.31)
    for i in 0..10 { let x = 1.6 * i.to_f32(); let g = 0.80 + 0.28 * rnd(i + 31); k.ink(g, g * 0.97, g * 0.92); k.bb(STONE, x + 0.012, 0.72 + 0.02 * rnd(i), -0.8, x + 1.588, 1.10, 0.52, 0.06) }
    for r in 0..5 { let y = 0.72 - 0.36 * (r.to_f32() + 1.0); let o = if r % 2 == 0 { 0.0f32 } else { 0.5 }; for i in 0..17 { let x0 = std.f32.max(0.0, i.to_f32() + o - 1.0 + 0.012); let x1 = std.f32.min(16.0, i.to_f32() + o - 0.012); if x1 > x0 + 0.05 { let h = if o > 0.0 && i == 16 { 0u64 } else { i }; let g = 0.60 + 0.42 * rnd(h * 7 + r * 91); let wet = if y < 0.1 { 0.62f32 } else { 1.0 }; k.ink(g * wet, g * wet * (if y < 0.1 { 1.08 } else { 0.97 }), g * wet * 0.88); k.bb(STONE, x0, y + 0.01, -0.6, x1, y + 0.352, 0.34 + 0.05 * rnd(h * 3 + r), 0.035) } } }
    k.ink(0.10, 0.145, 0.060); for i in 0..90 { let x = 16.0 * rnd(i + 700); let l = 0.08 + 0.32 * rnd(i + 800); k.tb(FLAT, v(x, 0.16 + 0.08 * rnd(i), 0.40), v(x, 0.16 - l, 0.42), 0.045, 0.012) }
    // iron rings, a rope, tyres, a ladder
    for i in 0..3 { let x = 2.6 + 5.4 * i.to_f32(); k.ink(0.065, 0.050, 0.045); k.sp(IRON, x, 0.52, 0.42, 0.055); k.ring(IRON, x, 0.36, 0.45, 0.145, 0.024); for j in 0..9 { let g = 0.55 + 0.6 * rnd(i * 20 + j + 60); k.ink(0.105 * g, 0.052 * g, 0.028 * g); let q = x + 0.10 * (rnd(i * 20 + j + 70) - 0.5); k.tb(FLAT, v(q, 0.20 + 0.10 * rnd(j + 80), 0.392), v(q + 0.02 * (rnd(j + 90) - 0.5), -0.05 - 0.42 * rnd(i * 20 + j + 95), 0.392), 0.017, 0.003) } }
    k.ink(0.030, 0.030, 0.033); for i in 0..2 { let x = 5.2 + 7.2 * i.to_f32(); k.ring(FLAT, x, 0.24, 0.50, 0.235, 0.085); k.ln(FLAT, v(x, 0.46, 0.50), v(x, 1.10, 0.50), 0.012) }
    k.ink(0.055, 0.055, 0.060); for i in 0..2 { let x = 10.35 + 0.44 * i.to_f32(); k.ln(IRON, v(x, -0.9, 0.48), v(x, 1.42, 0.48), 0.026) }; for i in 0..8 { let y = -0.8 + 0.28 * i.to_f32(); k.ln(IRON, v(10.35, y, 0.48), v(10.79, y, 0.48), 0.018) }
    // bollards on top with a turn of rope
    for i in 0..2 { let x = 3.6 + 8.0 * i.to_f32(); k.ink(0.040, 0.042, 0.047); k.turn(IRON, [pf(0.0, 0.0), pf(0.20, 0.0), pf(0.145, 0.10), pf(0.135, 0.42), pf(0.21, 0.52), pf(0.22, 0.60), pf(0.12, 0.68), pf(0.0, 0.69)], x, 1.09, 0.12, 24); if i == 0 { k.ink(0.40, 0.31, 0.18); for j in 0..3 { k.turn(FLAT, [pf(0.13, 0.0), pf(0.175, 0.02), pf(0.13, 0.05)], x, 1.24 + 0.05 * j.to_f32(), 0.12, 20) }; k.cb(FLAT, v(x + 0.15, 1.28, 0.2), v(x + 1.25, 1.12, 0.44), 0.05, 0.022); k.ln(FLAT, v(x + 1.25, 1.12, 0.54), v(x + 1.35, -0.4, 0.56), 0.022) } }
    // small green lives in the joints
    for i in 0..9 { let x = 1.6 * i.to_f32() + 1.6 * rnd(i + 90); for j in 0..6 { k.ink(0.10, 0.15 + 0.05 * rnd(i + j), 0.045); k.tb(FLAT, v(x, 0.70, 0.40), v(x + 0.24 * (rnd(i * 7 + j) - 0.5), 0.72 + 0.16 * rnd(i * 5 + j), 0.50), 0.012, 0.003) } }
}
priv fn card_bench(mut k: Kit) {
    // cast ends and slats
    k.ink(0.030, 0.050, 0.043)
    for i in 0..3 { let x = -1.35 + 1.35 * i.to_f32(); k.ln(IRON, v(x, 0.0, 0.35), v(x, 0.44, 0.28), 0.032); k.ln(IRON, v(x, 0.0, -0.30), v(x, 0.44, -0.18), 0.032); k.ln(IRON, v(x, 0.44, 0.32), v(x, 0.42, -0.2), 0.030); k.ln(IRON, v(x, 0.42, -0.18), v(x, 0.98, -0.34), 0.030); k.ln(IRON, v(x, 0.68, 0.30), v(x, 0.70, -0.26), 0.030); k.ln(IRON, v(x, 0.44, 0.30), v(x, 0.68, 0.32), 0.026); k.sp(IRON, x, 0.68, 0.34, 0.045); k.ring(IRON, x, 0.20, 0.36, 0.075, 0.014) }
    for i in 0..4 { let t = 0.85 + 0.3 * rnd(i + 5); k.ink(0.25 * t, 0.145 * t, 0.070 * t); k.bb(FLAT, -1.5, 0.445, -0.14 + 0.13 * i.to_f32(), 1.5, 0.485, -0.03 + 0.13 * i.to_f32(), 0.012) }
    for i in 0..3 { let t = 0.85 + 0.3 * rnd(i + 15); k.ink(0.27 * t, 0.155 * t, 0.074 * t); let y = 0.60 + 0.145 * i.to_f32(); k.bb(FLAT, -1.5, y, -0.27 - 0.04 * i.to_f32(), 1.5, y + 0.105, -0.23 - 0.04 * i.to_f32(), 0.012) }
    // Maud, as on the marsh: olive coat, red hat, yellow scarf. The coat over the knees, the boots apart.
    let x = -0.42f32; let coat = v(0.175, 0.190, 0.098)
    for i in 0..2 {
        let g = if i == 0 { -1.0f32 } else { 1.0 }; let q = x + g * 0.115
        k.ink(0.135, 0.125, 0.140); k.loft(FLAT, [q + g * 0.018, 0.22, 0.50, 0.064, 0.070, q + g * 0.010, 0.34, 0.50, 0.076, 0.082, q, 0.46, 0.49, 0.086, 0.095, q, 0.535, 0.44, 0.080, 0.090], 0.05, 3.0 + g)
        k.ink(0.052, 0.128, 0.062); k.loft(FLAT, [q + g * 0.030, 0.012, 0.50, 0.062, 0.088, q + g * 0.028, 0.08, 0.50, 0.060, 0.082, q + g * 0.024, 0.17, 0.495, 0.062, 0.074, q + g * 0.016, 0.285, 0.495, 0.078, 0.086, q + g * 0.016, 0.300, 0.495, 0.074, 0.082], 0.03, 1.0); k.el(FLAT, q + g * 0.050, 0.052, 0.605, 0.066, 0.052, 0.135); k.ink(0.026, 0.050, 0.030); k.el(FLAT, q + g * 0.050, 0.014, 0.600, 0.070, 0.016, 0.142); k.loft(FLAT, [q + g * 0.016, 0.278, 0.495, 0.080, 0.088, q + g * 0.016, 0.294, 0.495, 0.080, 0.088], 0.0, 0.0)
        k.c = coat.mul(0.94); k.loft(FLAT, [q - g * 0.004, 0.385, 0.47, 0.128, 0.110, q - g * 0.004, 0.45, 0.47, 0.130, 0.120, q - g * 0.006, 0.53, 0.44, 0.124, 0.125, q - g * 0.012, 0.590, 0.38, 0.104, 0.120, q - g * 0.02, 0.615, 0.30, 0.060, 0.090], 0.06, 5.0 + 2.0 * g)
    }
    k.c = coat; k.loft(FLAT, [x, 0.455, 0.05, 0.262, 0.200, x, 0.56, 0.05, 0.258, 0.200, x, 0.68, 0.02, 0.232, 0.178, x, 0.82, 0.0, 0.214, 0.160, x, 0.95, -0.010, 0.212, 0.150, x, 1.045, -0.018, 0.200, 0.134, x, 1.105, -0.024, 0.158, 0.112, x, 1.150, -0.026, 0.100, 0.090, x, 1.165, -0.026, 0.040, 0.040], 0.075, 4.0)
    k.c = coat.mul(0.45); k.ln(FLAT, v(x + 0.012, 0.60, 0.225), v(x + 0.010, 1.08, 0.115), 0.006); k.ink(0.13, 0.085, 0.04); for i in 0..4 { k.st(FLAT, v(x - 0.012, 0.66 + 0.115 * i.to_f32(), 0.205 - 0.024 * i.to_f32()), v(x + 0.045, 0.665 + 0.115 * i.to_f32(), 0.205 - 0.024 * i.to_f32()), 0.010, 0.010) }
    // one arm round the paper, the other with a chip half way
    k.c = coat.mul(0.90); k.loft(FLAT, [x - 0.272, 0.745, 0.110, 0.060, 0.070, x - 0.276, 0.80, 0.075, 0.069, 0.079, x - 0.262, 0.90, 0.030, 0.071, 0.079, x - 0.232, 1.00, 0.0, 0.075, 0.084, x - 0.190, 1.080, -0.012, 0.070, 0.080, x - 0.150, 1.120, -0.015, 0.040, 0.050], 0.06, 8.0)
    k.tb(FLAT, v(x - 0.268, 0.775, 0.10), v(x - 0.165, 0.735, 0.30), 0.066, 0.058); k.tb(FLAT, v(x - 0.165, 0.735, 0.30), v(x - 0.085, 0.725, 0.39), 0.058, 0.050); k.sp(FLAT, x - 0.165, 0.735, 0.30, 0.058)
    k.loft(FLAT, [x + 0.305, 0.800, 0.150, 0.052, 0.060, x + 0.306, 0.845, 0.110, 0.070, 0.079, x + 0.286, 0.92, 0.050, 0.072, 0.080, x + 0.242, 1.01, 0.005, 0.076, 0.084, x + 0.195, 1.080, -0.012, 0.070, 0.080, x + 0.150, 1.120, -0.015, 0.040, 0.050], 0.06, 6.0)
    k.tb(FLAT, v(x + 0.306, 0.835, 0.13), v(x + 0.300, 0.955, 0.25), 0.066, 0.056); k.tb(FLAT, v(x + 0.300, 0.955, 0.25), v(x + 0.272, 1.040, 0.31), 0.056, 0.048); k.sp(FLAT, x + 0.300, 0.955, 0.25, 0.056)
    k.c = coat.mul(0.70); k.tb(FLAT, v(x + 0.281, 1.015, 0.293), v(x + 0.270, 1.050, 0.317), 0.053, 0.052); k.tb(FLAT, v(x - 0.105, 0.727, 0.367), v(x - 0.078, 0.724, 0.397), 0.054, 0.053)
    let skin = v(0.50, 0.262, 0.185); k.c = skin; k.el(FLAT, x + 0.258, 1.085, 0.335, 0.032, 0.040, 0.034); k.tb(FLAT, v(x + 0.250, 1.10, 0.345), v(x + 0.212, 1.125, 0.350), 0.013, 0.011); k.tb(FLAT, v(x + 0.262, 1.115, 0.345), v(x + 0.216, 1.142, 0.352), 0.012, 0.010); k.ink(0.74, 0.47, 0.11); k.st(FLAT, v(x + 0.232, 1.112, 0.360), v(x + 0.165, 1.165, 0.352), 0.010, 0.010)
    // the head turned after the birds: glasses, wild white hair, red cheeks, the hat somebody knitted
    k.x = bloodshot.Transform3D.at(v(x + 0.012, -0.355, -0.012)).yaw(0.98).scaled(1.02, 1.02, 1.02); k.moved = true
    k.c = skin; k.loft(FLAT, [0.0, 1.44, -0.012, 0.052, 0.056, 0.0, 1.478, 0.014, 0.046, 0.058, 0.0, 1.502, 0.016, 0.060, 0.078, 0.0, 1.55, 0.008, 0.076, 0.094, 0.0, 1.60, 0.0, 0.080, 0.098, 0.0, 1.655, -0.006, 0.076, 0.094, 0.0, 1.70, -0.012, 0.050, 0.066, 0.0, 1.718, -0.012, 0.012, 0.014], 0.0, 0.0)
    k.ink(0.52, 0.225, 0.165); k.el(FLAT, 0.0, 1.572, 0.108, 0.016, 0.021, 0.024); k.c = skin; k.el(FLAT, 0.0, 1.590, 0.098, 0.011, 0.024, 0.016); k.el(FLAT, 0.082, 1.572, -0.008, 0.011, 0.028, 0.020); k.el(FLAT, 0.0, 1.508, 0.078, 0.024, 0.018, 0.022)
    k.ink(0.56, 0.170, 0.120); for i in 0..2 { let g = if i == 0 { -1.0f32 } else { 1.0 }; k.el(FLAT, g * 0.046, 1.560, 0.074, 0.024, 0.021, 0.016) }
    k.ink(0.035, 0.022, 0.018); for i in 0..2 { let g = if i == 0 { -1.0f32 } else { 1.0 }; k.sp(FLAT, g * 0.034, 1.602, 0.090, 0.0085); k.ring(FLAT, g * 0.036, 1.600, 0.104, 0.026, 0.0034); k.ln(FLAT, v(g * 0.060, 1.604, 0.100), v(g * 0.082, 1.600, 0.0), 0.0032) }; k.ln(FLAT, v(-0.012, 1.604, 0.110), v(0.012, 1.604, 0.110), 0.0032)
    k.ink(0.30, 0.095, 0.075); k.st(FLAT, v(-0.018, 1.534, 0.092), v(0.022, 1.537, 0.092), 0.0042, 0.006)
    for i in 0..70 { let a = 1.25 + 3.75 * rnd(i + 600); let g = 0.85 + 0.3 * rnd(i + 610); k.ink(0.60 * g, 0.59 * g, 0.57 * g); let y = 1.645 - 0.06 * rnd(i + 620); let l = 0.035 + 0.075 * rnd(i + 630); k.tb(FLAT, v(0.080 * sinf(a), y, 0.094 * cosf(a) - 0.008), v((0.084 + l) * sinf(a), y - 0.03 - 0.05 * rnd(i + 640), (0.10 + l) * cosf(a) - 0.008), 0.0075, 0.002) }
    k.ink(0.58, 0.062, 0.036); k.loft(FLAT, [0.0, 1.640, -0.010, 0.088, 0.106, 0.0, 1.648, -0.010, 0.094, 0.112, 0.0, 1.688, -0.010, 0.094, 0.112, 0.0, 1.696, -0.010, 0.087, 0.104, 0.0, 1.745, -0.012, 0.079, 0.095, 0.0, 1.785, -0.014, 0.054, 0.066, 0.0, 1.806, -0.014, 0.022, 0.026, 0.0, 1.810, -0.014, 0.004, 0.004], 0.03, 2.0)
    for i in 0..30 { let a = 6.2831853 * i.to_f32() / 30.0; k.ink(0.46, 0.046, 0.028); k.tb(FLAT, v(0.0935 * sinf(a), 1.650, 0.1115 * cosf(a) - 0.010), v(0.0935 * sinf(a), 1.687, 0.1115 * cosf(a) - 0.010), 0.0045, 0.0045) }
    k.ink(0.66, 0.61, 0.50); k.sp(FLAT, 0.0, 1.838, -0.014, 0.036); for i in 0..60 { let a = 6.2831853 * rnd(i + 700); let e = 1.5 * (rnd(i + 710) - 0.35); let g = 0.8 + 0.4 * rnd(i + 720); k.ink(0.68 * g, 0.63 * g, 0.52 * g); let o = v(cosf(a) * cosf(e), sinf(e), sinf(a) * cosf(e)); k.tb(FLAT, v(0.0, 1.838, -0.014).add(o.mul(0.028)), v(0.0, 1.838, -0.014).add(o.mul(0.048)), 0.006, 0.003) }
    k.home()
    let yel = v(0.60, 0.375, 0.052); k.c = yel; k.loft(FLAT, [x, 1.060, 0.012, 0.102, 0.112, x, 1.085, 0.012, 0.126, 0.132, x, 1.120, 0.008, 0.130, 0.134, x, 1.150, 0.004, 0.112, 0.118, x, 1.168, 0.0, 0.088, 0.094], 0.10, 1.0); k.c = yel.mul(0.88); k.loft(FLAT, [x + 0.006, 1.115, 0.012, 0.108, 0.118, x + 0.006, 1.140, 0.012, 0.118, 0.126, x + 0.006, 1.172, 0.008, 0.096, 0.106], 0.10, 5.0)
    let n = 26u64; for i in 0..n { let t0 = i.to_f32() / n.to_f32(); let t1 = (i.to_f32() + 1.25) / n.to_f32(); let g = 0.80 + 0.30 * (0.5 + 0.5 * sinf(9.0 * t0 + 0.6)); k.c = yel.mul(g); k.st(FLAT, v(x - 0.09 - 0.50 * t0, 1.115 + 0.045 * sinf(7.0 * t0) + 0.05 * t0, -0.05 + 0.03 * cosf(7.0 * t0)), v(x - 0.09 - 0.50 * t1, 1.115 + 0.045 * sinf(7.0 * t1) + 0.05 * t1, -0.05 + 0.03 * cosf(7.0 * t1)), 0.052 - 0.006 * t0, 0.012) }
    for i in 0..9 { let y = 1.155 + 0.011 * (i.to_f32() - 4.0) + 0.045 * sinf(7.0); k.c = yel.mul(0.75 + 0.4 * rnd(i + 730)); k.tb(FLAT, v(x - 0.59, y, -0.03), v(x - 0.66 - 0.03 * rnd(i + 740), y + 0.03 * (rnd(i + 750) - 0.4), -0.03), 0.005, 0.003) }
    // chips in white paper, open in her lap
    k.ink(0.78, 0.75, 0.67); k.cut(FLAT, [px(x - 0.085, 0.655), px(x + 0.075, 0.655), px(x + 0.165, 0.845), px(x + 0.100, 0.822), px(x + 0.050, 0.858), px(x - 0.005, 0.825), px(x - 0.065, 0.852), px(x - 0.140, 0.828)], [], 0.44, 0.07, 0.012)
    k.ink(0.60, 0.57, 0.50); k.st(FLAT, v(x - 0.03, 0.66, 0.445), v(x - 0.075, 0.83, 0.445), 0.004, 0.004); k.st(FLAT, v(x + 0.03, 0.66, 0.445), v(x + 0.07, 0.82, 0.445), 0.004, 0.004)
    for i in 0..22 { let g = 0.85 + 0.3 * rnd(i + 44); k.ink(0.74 * g, 0.46 * g, 0.105 * g); let a = x - 0.100 + 0.22 * rnd(i + 3); let y = 0.800 + 0.05 * rnd(i + 13); let l = 1.5 * (rnd(i + 23) - 0.5); k.st(FLAT, v(a, y, 0.40 + 0.03 * rnd(i + 60)), v(a + 0.080 * sinf(l), y + 0.080 * cosf(l), 0.42), 0.0095, 0.0095) }
    k.c = skin; k.el(FLAT, x - 0.072, 0.722, 0.452, 0.034, 0.032, 0.026); for i in 0..4 { k.tb(FLAT, v(x - 0.066, 0.742 - 0.015 * i.to_f32(), 0.462), v(x - 0.018 - 0.004 * i.to_f32(), 0.738 - 0.017 * i.to_f32(), 0.462), 0.0095, 0.0085) }
    // notebook and pencil beside her, a flask, and one hopeful pigeon
    k.ink(0.24, 0.045, 0.040); k.bb(FLAT, x + 0.52, 0.487, 0.02, x + 0.80, 0.515, 0.24, 0.006); k.ink(0.80, 0.76, 0.64); k.bb(FLAT, x + 0.525, 0.514, 0.03, x + 0.79, 0.528, 0.23, 0.004); k.ink(0.24, 0.045, 0.040); k.bb(FLAT, x + 0.52, 0.527, 0.02, x + 0.80, 0.537, 0.24, 0.004); k.ink(0.80, 0.50, 0.07); k.ln(FLAT, v(x + 0.56, 0.548, 0.14), v(x + 0.76, 0.548, 0.20), 0.009)
    k.ink(0.060, 0.17, 0.135); k.tb(PAINT, v(x + 1.02, 0.487, 0.05), v(x + 1.02, 0.76, 0.05), 0.052, 0.052); k.ink(0.62, 0.60, 0.55); k.tb(PAINT, v(x + 1.02, 0.76, 0.05), v(x + 1.02, 0.84, 0.05), 0.046, 0.042)
    k.ink(0.19, 0.20, 0.235); let q = 1.12f32; k.el(FLAT, q, 0.135, 0.55, 0.125, 0.082, 0.080); k.st(FLAT, v(q + 0.09, 0.13, 0.55), v(q + 0.22, 0.105, 0.55), 0.026, 0.05); k.ink(0.085, 0.115, 0.125); k.el(FLAT, q - 0.10, 0.215, 0.55, 0.042, 0.075, 0.045); k.sp(FLAT, q - 0.115, 0.285, 0.55, 0.041); k.ink(0.12, 0.10, 0.09); k.tb(FLAT, v(q - 0.145, 0.283, 0.55), v(q - 0.19, 0.272, 0.55), 0.013, 0.003); k.ink(0.45, 0.13, 0.09); k.ln(FLAT, v(q - 0.02, 0.07, 0.55), v(q - 0.03, 0.0, 0.56), 0.008); k.ln(FLAT, v(q + 0.03, 0.07, 0.57), v(q + 0.03, 0.0, 0.58), 0.008); k.sp(FLAT, q - 0.128, 0.292, 0.588, 0.006)
}
priv fn Kit.branch(mut k: Kit, a: bloodshot.V3, dir: bloodshot.V3, len: f32, r: f32, deep: u64, seed: u64, up: f32) {
    let sub = if r > 0.2 { 6u64 } else if r > 0.06 { 3 } else { 1 }; let n = 5 * sub; let p = a; let d = dir; let rr = r * (if deep == 4 { 1.75f32 } else { 1.12 })
    let end = if deep == 0 { 0.22f32 } else { 0.62 }; let tone = 0.86 + 0.26 * rnd(seed * 131 + 5)
    for i in 0..n {
        let ii = i / sub; let s = seed * 131 + ii * 17; let t = (i.to_f32() + 1.0) / n.to_f32()
        let wob = v(rnd(s) - 0.5, rnd(s + 1) - 0.5 + up, rnd(s + 2) - 0.5).mul(0.42 / sub.to_f32())
        let nd = d.add(wob).unit(); let q = p.add(nd.mul(len / n.to_f32())); let flare = if deep == 4 { 0.75 * std.f32.exp(-9.0 * t) } else { 0.0 }; let r1 = r * (mixf(1.0, end, t) + flare)
        let g = tone * (0.93 + 0.14 * rnd(s + i * 3 + 5)); k.ink(0.130 * g, 0.104 * g, 0.075 * g)
        let st = k.m[FLAT].positions.len(); k.m[FLAT].push_tube(p, q, bloodshot.TubeOptions { r0: rr, r1, segments: if r > 0.1 { 14 } else if r > 0.025 { 6 } else { 4 }, cap: true }); k.done(FLAT, st)
        if r > 0.03 { k.sp(FLAT, q.x, q.y, q.z, r1 * 1.01) }
        // plane bark: cream and olive where it has flaked off in plates
        if r > 0.055 { for f in 0..4 { let e = s * 3 + i * 29 + f * 7; if rnd(e) > 0.42 { let an = 2.6 * (rnd(e + 1) - 0.5); let o = p.lerp(q, rnd(e + 2)); let h = 0.75 + 0.45 * rnd(e + 3); if rnd(e + 4) > 0.45 { k.ink(0.300 * h, 0.262 * h, 0.175 * h) } else { k.ink(0.170 * h, 0.160 * h, 0.090 * h) }; let z = rr * (0.42 + 0.75 * rnd(e + 5)); k.el(FLAT, o.x + rr * 0.74 * sinf(an), o.y, o.z + rr * 0.74 * cosf(an), z * 0.44, z * (0.5 + 0.6 * rnd(e + 6)), rr * 0.31) } } }
        if deep > 0 && ii >= 1 && i % sub == sub - 1 {
            let kids = if deep > 2 { 1u64 } else { 1 + (rnd(s + 7) * 1.7).to_u64() }
            for c in 0..kids {
                let e = (rnd(s + 20 + c) - 0.5) * 2.0; let side = if (ii + c) % 2 == 0 { 1.0f32 } else { -1.0 }
                let out = v(nd.y * side, 0.0 - nd.x * side, 0.0).add(v(0.0, 0.30, e * 0.9))
                k.branch(q, nd.mul(0.62).add(out.mul(0.72)).unit(), len * (0.48 + 0.22 * rnd(s + 30 + c)), r1 * 0.56, deep - 1, seed * 7 + ii * 3 + c * 5 + deep, up)
            }
        }
        // seed balls hang on until spring
        if deep == 0 && rnd(s + 40) > 0.80 { k.ink(0.17, 0.115, 0.06); k.ln(FLAT, q, q.sub(v(0.0, 0.14, 0.0)), 0.006); k.sp(FLAT, q.x, q.y - 0.17, q.z, 0.042) }
        p = q; d = nd; rr = r1
    }
}
priv fn card_tree(mut k: Kit) {
    k.branch(v(0.0, -0.1, 0.0), v(0.03, 1.0, 0.0), 5.2, 0.30, 4, 5, 0.12)
    // iron grille, and the strings the council put up in 1988
    k.ink(0.055, 0.055, 0.06); k.turn(IRON, [pf(0.5, 0.0), pf(0.9, 0.0), pf(0.9, 0.05), pf(0.5, 0.05)], 0.0, 0.0, 0.0, 24)
    k.bulbs(v(-3.5, 6.2, 0.7), v(-0.6, 8.3, 0.7), 0.42, 0.36, 0.055); k.bulbs(v(-0.6, 8.3, 0.7), v(3.2, 6.7, 0.7), 0.55, 0.36, 0.055); k.bulbs(v(-2.7, 4.6, 0.8), v(0.4, 6.0, 0.8), 0.45, 0.36, 0.055); k.bulbs(v(0.4, 6.0, 0.8), v(3.6, 4.9, 0.8), 0.50, 0.36, 0.055); k.bulbs(v(-1.7, 9.4, 0.5), v(1.9, 9.8, 0.5), 0.5, 0.36, 0.055)
}
priv fn card_footbridge(mut k: Kit) {
    let ir = v(0.045, 0.125, 0.105); let hw = 6.0f32
    // abutments with steps down to the towpath
    for i in 0..2 { let s = if i == 0 { -1.0f32 } else { 1.0 }; k.ink(0.84, 0.78, 0.76); k.cut(BRICK, [px(s * 6.0, -0.5), px(s * 11.6, -0.5), px(s * 11.6, 1.3), px(s * 7.2, 5.3), px(s * 6.0, 5.5)], [], 0.7, 2.0, 0.0); k.ink(0.92, 0.88, 0.82); k.bb(STONE, std.f32.min(s * 5.85, s * 6.6), -0.5, -1.4, std.f32.max(s * 5.85, s * 6.6), 6.70, 0.95, 0.05); k.bb(STONE, std.f32.min(s * 5.75, s * 6.7), 6.65, -1.5, std.f32.max(s * 5.75, s * 6.7), 6.87, 1.05, 0.05); k.turn(STONE, [pf(0.0, 0.0), pf(0.30, 0.0), pf(0.18, 0.12), pf(0.16, 0.2), pf(0.0, 0.2)], s * 6.22, 6.85, 0.5, 4); k.st(STONE, v(s * 6.6, 5.47, 0.6), v(s * 7.2, 5.37, 0.6), 0.10, 0.20); k.st(STONE, v(s * 7.2, 5.37, 0.6), v(s * 11.65, 1.32, 0.6), 0.10, 0.20)
        k.ink(0.92, 0.88, 0.82); k.bb(STONE, std.f32.min(s * 11.3, s * 11.75), -0.5, 0.2, std.f32.max(s * 11.3, s * 11.75), 2.3, 0.85, 0.04); k.sp(STONE, s * 11.52, 2.48, 0.5, 0.21)
        k.c = ir; for j in 0..13 { let q = 6.9 + 0.36 * j.to_f32(); let y = 5.5 - 0.91 * std.f32.max(0.0, q - 7.2); k.ln(IRON, v(s * q, y, 0.6), v(s * q, y + 0.95, 0.6), 0.018) }; k.ln(IRON, v(s * 6.6, 6.47, 0.6), v(s * 7.2, 6.41, 0.6), 0.035); k.ln(IRON, v(s * 7.2, 6.41, 0.6), v(s * 11.4, 2.60, 0.6), 0.035)
        k.ink(0.12, 0.155, 0.07); k.bx(FLAT, std.f32.min(s * 5.9, s * 11.6), -0.5, 0.0, std.f32.max(s * 5.9, s * 11.6), 0.14, 0.965) }
    // the arch: a rib with circles in its spandrels
    let f = 44u64; let rad = 6.2f32; let yc = 5.8 - rad
    let _ = yc
    let last = v(0.0, 0.0, 0.0); let dl = v(0.0, 0.0, 0.0); let hl = v(0.0, 0.0, 0.0)
    for i in 0..f + 1 {
        let x = mixf(-hw, hw, i.to_f32() / f.to_f32()); let y = 5.8 - rad + std.f32.sqrt(rad * rad - x * x) - 0.15; let top = 6.45 - 0.020 * x * x; let p = v(x, y, 0.55); let q = v(x, top, 0.55); let h = v(x, top + 1.05, 0.55)
        k.c = ir
        if i > 0 { k.st(IRON, last, p, 0.13, 0.10); k.st(IRON, dl, q, 0.11, 0.14); k.ink(0.62, 0.42, 0.14); k.st(IRON, dl.add(v(0.0, 0.13, 0.08)), q.add(v(0.0, 0.13, 0.08)), 0.018, 0.08); k.c = ir; k.st(IRON, hl, h, 0.045, 0.06) }
        if i % 4 == 0 { k.bb(IRON, x - 0.045, top, 0.48, x + 0.045, top + 1.12, 0.64, 0.01); k.sp(IRON, x, top + 1.17, 0.56, 0.062) } 
        if i < f { let x2 = mixf(-hw, hw, (i.to_f32() + 1.0) / f.to_f32()); let t2 = 6.45 - 0.020 * x2 * x2; k.ln(IRON, v(x, top + 0.14, 0.55), v(x2, t2 + 1.02, 0.55), 0.016); k.ln(IRON, v(x2, t2 + 0.14, 0.55), v(x, top + 1.02, 0.55), 0.016) }
        last = p; dl = q; hl = h
    }
    k.c = ir
    for i in 0..25 { let x = -5.76 + 0.48 * i.to_f32(); let y = 5.8 - rad + std.f32.sqrt(rad * rad - x * x) - 0.15; let top = 6.45 - 0.020 * x * x; if top - y > 0.62 { k.ln(IRON, v(x, y, 0.55), v(x, top, 0.55), 0.034); if i < 24 { let xm = if x < 0.0 { x + 0.24 } else { x - 0.24 }; let _ = xm } }
        let q = x + 0.24; let yq = 5.8 - rad + std.f32.sqrt(std.f32.max(0.1, rad * rad - q * q)) - 0.15; let tq = 6.45 - 0.020 * q * q; if tq - yq > 0.80 && absf(q) < 5.8 { k.ring(IRON, q, tq - 0.34, 0.55, 0.185, 0.026) } }
    // the maker's plate, lamps on the piers and one at the crown
    k.ink(0.62, 0.42, 0.14); k.el(FLAT, 0.0, 6.44, 0.72, 0.36, 0.085, 0.03)
    for i in 0..3 { let x = -6.22 + 6.22 * i.to_f32(); let y = if i == 1 { 7.55f32 } else { 6.98 }; k.ink(0.025, 0.05, 0.043); k.tb(IRON, v(x, y, 0.5), v(x, y + 0.95, 0.5), 0.055, 0.035); k.turn(IRON, [pf(0.0, 0.62), pf(0.08, 0.58), pf(0.23, 0.42), pf(0.22, 0.40), pf(0.0, 0.40)], x, y + 0.95, 0.5, 6); k.sp(IRON, x, y + 1.62, 0.5, 0.045); k.white(); k.turn(BULB, [pf(0.0, 0.0), pf(0.10, 0.0), pf(0.185, 0.40), pf(0.0, 0.40)], x, y + 0.95, 0.5, 6) }
    k.person(2.1, 6.45, 0.1, 1.66, v(0.10, 0.075, 0.12), v(0.36, 0.30, 0.20), -1.0, 1.05); k.person(1.5, 6.45, 0.1, 1.74, v(0.055, 0.075, 0.095), v(0.07, 0.06, 0.05), 1.0, 1.05)
}
priv fn card_poles(mut k: Kit) {
    // one pole in the middle; wires leave the frame level, so it repeats
    let x = 9.0f32
    k.ink(0.105, 0.078, 0.056); k.tb(FLAT, v(x, 0.0, 0.0), v(x + 0.05, 9.3, 0.0), 0.15, 0.105); k.ink(0.075, 0.08, 0.085); k.turn(IRON, [pf(0.0, 0.0), pf(0.15, 0.0), pf(0.13, 0.05), pf(0.0, 0.12)], x + 0.05, 9.28, 0.0, 12)
    for i in 0..4 { let y = 8.85 - 0.42 * i.to_f32(); let hw = 0.95 - 0.06 * (i % 2).to_f32(); k.ink(0.10, 0.072, 0.050); k.bb(FLAT, x - hw, y - 0.055, 0.10, x + hw, y + 0.055, 0.20, 0.01); if i % 2 == 0 { k.ink(0.06, 0.06, 0.065); k.ln(IRON, v(x - 0.45, y, 0.16), v(x, y - 0.35, 0.16), 0.014); k.ln(IRON, v(x + 0.45, y, 0.16), v(x, y - 0.35, 0.16), 0.014) }
        for j in 0..4 { let q = x + (-0.82 + 0.547 * j.to_f32()) * hw / 0.95; k.ink(0.62, 0.62, 0.58); k.turn(PAINT, [pf(0.0, 0.0), pf(0.028, 0.0), pf(0.045, 0.02), pf(0.03, 0.05), pf(0.045, 0.07), pf(0.03, 0.12), pf(0.0, 0.13)], q, y + 0.055, 0.15, 10)
            if (i + j) % 2 == 0 || i == 0 { let yy = y + 0.12; k.ink(0.030, 0.030, 0.036); let n = 14u64; for s in 0..2 { let e = if s == 0 { 0.0f32 } else { 18.0 }; let last = v(q, yy, 0.15); for m in 1..n + 1 { let t = m.to_f32() / n.to_f32(); let drop = (0.86 + 0.05 * i.to_f32()) * (1.0 - (1.0 - t) * (1.0 - t)); let ye = 8.85 - 0.42 * i.to_f32() + 0.12; let p = v(mixf(q, e, t), mixf(yy, ye, t) - drop, 0.15); k.ln(IRON, last, p, 0.014); last = p } } } } }
    k.ink(0.07, 0.07, 0.075); for i in 0..9 { let y = 2.6 + 0.62 * i.to_f32(); let s = if i % 2 == 0 { 1.0f32 } else { -1.0 }; k.ln(IRON, v(x, y, 0.1), v(x + s * 0.27, y, 0.1), 0.014) }
    k.ln(IRON, v(x + 0.05, 8.3, 0.0), v(x + 2.5, 0.0, 0.0), 0.014); k.ink(0.62, 0.55, 0.38); k.ln(FLAT, v(x + 1.78, 2.4, 0.0), v(x + 2.5, 0.0, 0.0), 0.035); k.ink(0.62, 0.58, 0.46); k.bx(FLAT, x - 0.09, 2.0, 0.1, x + 0.09, 2.26, 0.16)
}
priv fn hill(x: f32, i: u64) -> f32 {
    let q = i.to_f32()
    let s = x / 170.0 * 6.2831853
    // built from whole waves, so the two ends meet
    let a = sinf(s + q * 1.9) * 0.5 + 0.30 * sinf(2.0 * s + q * 4.1 + 1.0) + 0.14 * sinf(5.0 * s + q * 2.3) + 0.05 * sinf(11.0 * s + q)
    let base: [f32; 4] = [31.0, 24.0, 15.5, 7.5]; let amp: [f32; 4] = [7.0, 5.0, 4.0, 2.6]
    base[i] + amp[i] * a
}
priv fn card_hills(mut k: Kit) {
    let cs: [bloodshot.V3; 4] = [v(0.145, 0.135, 0.205), v(0.120, 0.125, 0.155), v(0.105, 0.110, 0.110), v(0.075, 0.075, 0.085)]
    for i in 0..4 {
        let o = Vec.with_capacity<bloodshot.Point2>(176); o.push(px(0.0, -1.0)); o.push(px(170.0, -1.0)); for j in 0..171 { let x = 170.0 - j.to_f32(); o.push(px(x, hill(x, i))) }
        k.c = cs[i]; let z = -60.0 + 16.0 * i.to_f32()
        // folded ground rather than a cut-out: strips that lean back
        let me = bloodshot.Mesh3D {}
        for j in 0..171 { for r in 0..9 { let x = j.to_f32(); let t = r.to_f32() / 8.0; let top = hill(x, i); let bump = NZ.fbm2(x * 0.09 + i.to_f32() * 20.0, t * 3.0, 4u32); let y = mixf(-1.0, top, t) ; me.vertex(v(x, y, z - 9.0 * t * t + 1.6 * bump), v(0.0, 0.45, 1.0).add(v(bump * 0.9, 0.4 * bump, 0.0)).unit(), x * 0.05, t) } }
        for j in 0..170 { for r in 0..8 { let a = j * 9 + r; me.triangle(a, a + 9, a + 10); me.triangle(a, a + 10, a + 1) } }
        let s = k.m[FLAT].positions.len(); k.m[FLAT].push_mesh(me, bloodshot.Transform3D {}); k.done(FLAT, s)
        // field walls and hedges on the high ground
        if i < 2 { for w in 0..26 { let x = 6.0 * w.to_f32() + 5.0 * rnd(w + i * 60); let t0 = 0.45 + 0.4 * rnd(w * 3 + i); let top = hill(x, i); k.c = cs[i].mul(0.62); k.ln(FLAT, v(x, top * t0, z + 1.5), v(x + 3.0 * (rnd(w + 9) - 0.5), top * 0.985, z - 7.0), 0.16); let e = x + 6.0; if e < 169.0 { k.ln(FLAT, v(x, top * t0, z + 1.5), v(e, hill(e, i) * t0, z + 1.5), 0.15) } } }
    }
    // terraces of little houses climbing the slopes, a light in one window of three
    let rows: [f32; 9] = [2.0, 5.2, 8.4, 11.5, 14.4, 17.4, 20.2, 23.0, 25.4]
    for r in 0..9 {
        let x = 1.5 + 5.0 * rnd(r + 5); let run = 0u64; let left = 6 + (rnd(r + 44) * 9.0).to_u64()
        while x < 166.0 {
            let li = if r < 3 { 2u64 } else if r < 5 { 1 } else { 1 }
            let lim = hill(x, li) - 2.2; let y = rows[r] + 1.4 * sinf(x * 0.06 + r.to_f32() * 1.7) + 0.5 * sinf(x * 0.19 + r.to_f32())
            let w = 2.1 + 0.4 * rnd(r * 200 + (x * 3.0).to_u64()); let far = r.to_f32() / 8.0; let z = -8.0 - 3.4 * r.to_f32()
            if y < lim || r < 3 {
                let t = 0.75 + 0.5 * rnd(r * 97 + (x * 5.0).to_u64()); let h = 2.1f32
                k.ink(mixf(0.135, 0.13, far) * t, mixf(0.080, 0.095, far) * t, mixf(0.080, 0.125, far) * t); k.bx(FLAT, x, y - 1.2, z - 1.0, x + w - 0.04, y + h, z)
                k.ink(mixf(0.095, 0.115, far) * t, mixf(0.090, 0.110, far) * t, mixf(0.115, 0.155, far) * t); k.quad(FLAT, v(x - 0.05, y + h, z + 0.15), v(x + w, y + h, z + 0.15), v(x + w, y + h + 1.15, z - 1.1), v(x - 0.05, y + h + 1.15, z - 1.1))
                k.ink(0.10 * t, 0.065 * t, 0.070 * t); k.bx(FLAT, x + w - 0.32, y + h + 0.7, z - 1.0, x + w + 0.10, y + h + 1.75, z - 0.6)
                for q in 0..4 { let id = r * 5000 + (x * 9.0).to_u64() * 4 + q; let wx = x + 0.32 + 0.98 * (q % 2).to_f32(); let wy = y + 0.25 + 0.98 * (q / 2).to_f32(); if rnd(id) > 0.60 { k.white(); let c = if rnd(id + 1) > 0.35 { 1.0f32 } else if rnd(id + 2) > 0.5 { 0.0 } else { 2.0 }; k.pic(LIT, wx, wy, wx + 0.52, wy + 0.62, z + 0.03, c * 2.0 + 0.6, 0.8, 8.0, 4.0, false) } else { k.ink(0.045, 0.048, 0.070); k.bx(FLAT, wx, wy, z, wx + 0.50, wy + 0.6, z + 0.02) } }
            }
            x = x + w; run = run + 1
            if run > left { run = 0; left = 5 + (rnd(r * 31 + (x * 2.0).to_u64()) * 11.0).to_u64(); // a street lamp in the gap
                if y < lim { k.ink(0.03, 0.03, 0.04); k.ln(FLAT, v(x + 0.9, y - 0.8, z), v(x + 0.9, y + 2.0, z), 0.05); k.white(); k.sp(BULB, x + 0.9, y + 2.1, z + 0.2, 0.17) }
                x = x + 1.9 }
        }
    }
    // mills in the valley, smaller for being further off
    for i in 0..5 { let x = 18.0 + 33.0 * i.to_f32() + 9.0 * rnd(i + 2); let y = 0.0f32; let h = 13.0 + 7.0 * rnd(i + 12); let t = 0.8 + 0.3 * rnd(i); k.ink(0.105 * t, 0.070 * t, 0.078 * t); k.bx(FLAT, x, y - 1.0, -7.5, x + 11.0, y + 6.4, -5.0); k.tb(FLAT, v(x + 13.0, y - 1.0, -6.0), v(x + 13.0, y + h, -6.0), 0.85, 0.52); k.tb(FLAT, v(x + 13.0, y + h - 0.7, -6.0), v(x + 13.0, y + h, -6.0), 0.62, 0.70); for f in 0..3 { for w in 0..9 { if rnd(i * 77 + f * 11 + w) > 0.35 { k.white(); k.pic(LIT, x + 0.5 + 1.17 * w.to_f32(), y + 0.7 + 1.9 * f.to_f32(), x + 1.2 + 1.17 * w.to_f32(), y + 1.8 + 1.9 * f.to_f32(), -4.97, 4.7, 0.8, 8.0, 4.0, false) } } } }
}
priv fn card_railings(mut k: Kit) {
    // foreground: towpath railings, very dark, one post with a lifebuoy
    k.ink(0.020, 0.024, 0.030)
    for i in 0..5 { let x = 3.0 * i.to_f32(); { k.tb(IRON, v(x, -1.2, 0.0), v(x, 1.25, 0.0), 0.075, 0.060); k.sp(IRON, x, 1.36, 0.0, 0.105); k.tb(IRON, v(x, 0.88, 0.0), v(x, 0.96, 0.0), 0.10, 0.10) } }
    k.ln(IRON, v(0.0, 1.08, 0.0), v(12.0, 1.08, 0.0), 0.040); k.ln(IRON, v(0.0, 0.10, 0.0), v(12.0, 0.10, 0.0), 0.032); k.ln(IRON, v(0.0, 0.80, 0.0), v(12.0, 0.80, 0.0), 0.022)
    for i in 0..60 { let x = 0.1 + 0.2 * i.to_f32(); k.ln(IRON, v(x, 0.10, 0.0), v(x, 1.08, 0.0), 0.014); if i % 2 == 0 { k.ring(IRON, x + 0.1, 0.94, 0.0, 0.080, 0.011) } }
    k.ink(0.52, 0.10, 0.06); for i in 0..16 { let a = PI * i.to_f32() / 8.0; let b = PI * (i.to_f32() + 1.0) / 8.0; if i % 4 == 0 { k.ink(0.66, 0.62, 0.54) } else { k.ink(0.44, 0.070, 0.045) }; k.ln(PAINT, v(6.0 + 0.30 * cosf(a), 0.62 + 0.30 * sinf(a), 0.16), v(6.0 + 0.30 * cosf(b), 0.62 + 0.30 * sinf(b), 0.16), 0.075) }
    for i in 0..60 { let x = 12.0 * rnd(i + 900); let h = 0.25 + 0.75 * rnd(i + 950); let l = 0.5 * (rnd(i + 980) - 0.5); k.ink(0.060, 0.068, 0.030); k.tb(FLAT, v(x, -1.2, 0.2), v(x + l * 0.4, -1.2 + h, 0.25), 0.018, 0.012); k.tb(FLAT, v(x + l * 0.4, -1.2 + h, 0.25), v(x + l, -1.2 + h * 1.5, 0.3), 0.012, 0.003) }
}
priv fn card_branches(mut k: Kit) {
    // foreground: the end of a plane branch, strung with lamps, hanging into the top of the frame
    k.branch(v(-8.0, 0.2, 0.0), v(1.0, -0.05, 0.0), 11.0, 0.17, 3, 11, -0.10)
    k.bulbs(v(-7.6, 0.2, 0.5), v(-1.6, -0.6, 0.5), 1.3, 0.55, 0.095); k.bulbs(v(-1.6, -0.6, 0.5), v(4.6, -0.9, 0.5), 1.5, 0.55, 0.095)
}
priv fn card_strings(mut k: Kit) {
    // festoon lamps between lamp posts; ends level, so it repeats
    for i in 0..2 { let a = 6.0 * i.to_f32(); k.bulbs(v(a, 0.0, 0.0), v(a + 6.0, 0.0, 0.0), 1.15, 0.42, 0.075) }
}
/// Ground tiles, laid as a wall facing the camera.
priv fn card_ground(mut k: Kit, which: u64) {
    if which == 0 {
        // cobbles
        k.ink(0.05, 0.05, 0.058); k.bx(FLAT, -0.5, -0.5, -0.4, 4.5, 4.5, -0.03)
        for r in 0..27 { for i in 0..19 { let s = r * 100 + i; let x = 0.24 * i.to_f32() - 0.2 + (if r % 2 == 0 { 0.0f32 } else { 0.12 }); let y = 0.17 * r.to_f32() - 0.2; let g = 0.75 + 0.55 * rnd(s); let w = rnd(s + 7000); k.ink(0.165 * g, (0.155 + 0.01 * w) * g, (0.160 + 0.035 * w) * g); k.el(FLAT, x + 0.02 * rnd(s + 1), y + 0.02 * rnd(s + 2), -0.05 + 0.02 * rnd(s + 3), 0.115 + 0.012 * w, 0.080 + 0.01 * rnd(s + 4), 0.075) } }
        for i in 0..40 { k.ink(0.075, 0.095, 0.045); let x = 4.0 * rnd(i + 50); let y = 4.0 * rnd(i + 150); k.el(FLAT, x, y, -0.035, 0.05 + 0.05 * rnd(i), 0.018, 0.02) }
    } else {
        // quay flags, worn hollow, with puddles where the light will lie
        for r in 0..6 { let h = 0.8f32; let y = 0.8 * r.to_f32() - 0.4; let x = -0.5 - 0.7 * rnd(r + 9); let q = 0u64; while x < 4.6 { let w = 0.75 + 0.7 * rnd(r * 20 + q); let g = 0.72 + 0.5 * rnd(r * 33 + q * 3); k.ink(g * 0.92, g * 0.92, g * 0.98); k.bb(STONE, x + 0.012, y + 0.012, -0.3, x + w - 0.012, y + h - 0.012, 0.0 + 0.02 * rnd(r * 7 + q), 0.035); x = x + w; q = q + 1 } }
        k.ink(0.055, 0.055, 0.06); k.bx(FLAT, -0.6, -0.6, -0.4, 4.6, 4.6, -0.05)
    }
}
