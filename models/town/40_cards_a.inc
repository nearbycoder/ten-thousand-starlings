priv fn Kit.shopfront(mut k: Kit, x0: f32, x1: f32, sign: u64, room: u64, body: bloodshot.V3, trim: bloodshot.V3, door_left: bool) {
    let w = x1 - x0
    // the dark behind everything, so that no sky shows between door and window
    k.ink(0.040, 0.026, 0.020); k.bx(FLAT, x0 + 0.02, 0.0, -0.95, x1 - 0.02, 3.6, -0.60); k.bx(FLAT, x0 + 0.02, 0.0, -0.6, x0 + 0.42, 3.5, -0.24); k.bx(FLAT, x1 - 0.42, 0.0, -0.6, x1 - 0.02, 3.5, -0.24)
    // pilasters
    for i in 0..2 {
        let a = if i == 0 { x0 } else { x1 - 0.34 }
        k.c = body; k.bb(PAINT, a, 0.0, -0.1, a + 0.34, 3.36, 0.20, 0.02)
        k.c = trim; k.bb(PAINT, a + 0.07, 0.36, 0.1, a + 0.27, 2.60, 0.235, 0.02)
        k.c = body; k.bb(PAINT, a - 0.03, 0.0, 0.0, a + 0.37, 0.28, 0.27, 0.03); k.bb(PAINT, a - 0.03, 2.66, 0.0, a + 0.37, 3.40, 0.42, 0.05)
        k.c = trim; k.sp(PAINT, a + 0.17, 3.02, 0.40, 0.10)
    }
    let dw = 1.15f32
    let dx = if door_left { x0 + 0.40 } else { x1 - 0.40 - dw }
    let wx0 = if door_left { dx + dw + 0.10 } else { x0 + 0.40 }
    let wx1 = if door_left { x1 - 0.40 } else { dx - 0.10 }
    // stallriser
    k.c = body; k.bb(PAINT, wx0, 0.0, -0.1, wx1, 0.66, 0.12, 0.015)
    k.c = trim
    let np = std.f32.max(2.0, std.f32.round((wx1 - wx0) / 0.95)).to_u64()
    for i in 0..np { let a = mixf(wx0, wx1, i.to_f32() / np.to_f32()) + 0.08; let b = mixf(wx0, wx1, (i.to_f32() + 1.0) / np.to_f32()) - 0.08; k.bb(PAINT, a, 0.14, 0.0, b, 0.55, 0.145, 0.02) }
    // the lit room, and glass bars before it
    k.white()
    let cx = (room % 2).to_f32(); let cy = (room / 2).to_f32()
    k.pic(SHOP, wx0, 0.66, wx1, 2.66, -0.22, cx, cy, 2.0, 3.0, false)
    k.c = trim
    k.bb(PAINT, wx0 - 0.02, 0.62, -0.05, wx1 + 0.02, 0.74, 0.19, 0.02)
    k.bx(PAINT, wx0, 2.18, 0.0, wx1, 2.25, 0.09)
    let nb = std.f32.max(2.0, std.f32.round((wx1 - wx0) / 1.25)).to_u64()
    for i in 0..nb + 1 { let q = mixf(wx0 + 0.03, wx1 - 0.03, i.to_f32() / nb.to_f32()); k.bx(PAINT, q - 0.035, 0.7, 0.0, q + 0.035, 2.66, 0.10) }
    for i in 0..nb * 3 { let q = mixf(wx0, wx1, i.to_f32() / (nb * 3).to_f32()); k.bx(PAINT, q - 0.014, 2.22, 0.0, q + 0.014, 2.66, 0.07) }
    // door, set back
    k.white(); k.pic(SHOP, dx + 0.2, 0.75, dx + dw - 0.2, 2.02, -0.52, cx * 4.0 + 1.38, cy + 0.04, 8.0, 3.0, false)
    k.c = trim
    k.bx(PAINT, dx + 0.06, 0.06, -0.55, dx + 0.22, 2.16, -0.42); k.bx(PAINT, dx + dw - 0.22, 0.06, -0.55, dx + dw - 0.06, 2.16, -0.42)
    k.bx(PAINT, dx + 0.2, 0.06, -0.55, dx + dw - 0.2, 0.78, -0.44); k.bx(PAINT, dx + 0.2, 2.0, -0.55, dx + dw - 0.2, 2.16, -0.42)
    k.c = body; k.bb(PAINT, dx + 0.3, 0.2, -0.5, dx + dw - 0.3, 0.64, -0.41, 0.02)
    k.ink(0.75, 0.50, 0.17); k.sp(FLAT, dx + (if door_left { dw - 0.15 } else { 0.15 }), 1.06, -0.40, 0.035)
    k.white(); k.pic(SHOP, dx + 0.06, 2.24, dx + dw - 0.06, 2.62, -0.52, cx * 4.0 + 1.0, cy * 6.0 + 1.0, 8.0, 18.0, false)
    k.c = body; k.bx(PAINT, dx - 0.02, 2.14, -0.55, dx + dw + 0.02, 2.24, -0.40); k.bx(PAINT, dx - 0.04, 0.0, -0.6, dx + 0.06, 2.7, 0.1); k.bx(PAINT, dx + dw - 0.06, 0.0, -0.6, dx + dw + 0.04, 2.7, 0.1)
    k.ink(0.34, 0.31, 0.27); k.bb(FLAT, dx, -0.05, -0.55, dx + dw, 0.07, 0.24, 0.02)
    // fascia, tipped forward a little by the cornice
    k.c = body; k.bx(PAINT, x0 + 0.3, 2.66, -0.1, x1 - 0.3, 3.40, 0.26)
    k.white(); k.pic(SIGN, x0 + 0.38, 2.74, x1 - 0.38, 3.32, 0.275, (sign % 2).to_f32(), (sign / 2).to_f32(), 2.0, 16.0, false)
    k.c = trim; k.bb(PAINT, x0 - 0.04, 3.38, -0.1, x1 + 0.04, 3.47, 0.46, 0.03); k.bb(PAINT, x0 - 0.02, 3.46, -0.1, x1 + 0.02, 3.54, 0.36, 0.02)
    k.ink(0.16, 0.17, 0.19); k.quad(FLAT, v(x0, 3.54, 0.36), v(x1, 3.54, 0.36), v(x1, 3.68, 0.0), v(x0, 3.68, 0.0))
    let _ = w
}
/// One brick house front above a shop. floors 1 or 2.
priv fn Kit.upper(mut k: Kit, x0: f32, x1: f32, floors: u64, brick: bloodshot.V3, wn: u64, room: [i64], frame: bloodshot.V3, stone: bool) -> f32 {
    let top = 3.5 + 2.95 * floors.to_f32() + 0.1
    let holes = Vec.with_capacity<Vec<bloodshot.Point2>>(8)
    let ww = 1.02f32
    for f in 0..floors { for i in 0..wn {
        let x = mixf(x0, x1, (i.to_f32() + 0.5) / wn.to_f32()); let y = 4.35 + 2.95 * f.to_f32(); let h = if f == 0 { 1.62f32 } else { 1.30 }
        holes.push(rect(x - ww * 0.5, y, x + ww * 0.5, y + h))
    } }
    k.c = brick
    k.wall(BRICK, x0, 3.3, x1, top, 0.0, holes.view_of())
    for f in 0..floors { for i in 0..wn {
        let x = mixf(x0, x1, (i.to_f32() + 0.5) / wn.to_f32()); let y = 4.35 + 2.95 * f.to_f32(); let h = if f == 0 { 1.62f32 } else { 1.30 }
        k.window(x, y, ww, h, 0.0, room[(f * wn + i) % room.len], 2, frame)
        k.lintel(x, y + h, ww, 0.0, stone)
    } }
    // eaves: dentils under the gutter
    k.c = brick; k.bx(BRICK, x0, top - 0.28, -0.05, x1, top - 0.20, 0.06)
    let nd = ((x1 - x0) / 0.24).to_u64()
    for i in 0..nd { let q = x0 + 0.12 + 0.24 * i.to_f32(); k.bx(BRICK, q - 0.05, top - 0.20, -0.05, q + 0.05, top - 0.10, 0.09) }
    k.bx(BRICK, x0, top - 0.10, -0.05, x1, top, 0.11)
    top
}
priv fn card_terrace(mut k: Kit) {
    let red = v(0.42, 0.045, 0.030); let green = v(0.030, 0.105, 0.075); let navy = v(0.065, 0.095, 0.230); let ochre = v(0.62, 0.40, 0.16)
    // chip shop
    k.shopfront(0.0, 6.2, 0, 0, red, CREAM, false)
    let t0 = k.upper(0.0, 6.2, 1, v(1.0, 0.95, 0.90), 2, [0, 1], CREAM, true)
    k.white(); k.roof(0.0, 6.2, t0, 0.18, 2.5, 3.2)
    // ironmonger, a floor taller, soot-dark
    k.shopfront(6.2, 13.0, 1, 1, green, v(0.60, 0.50, 0.30), true)
    let t1 = k.upper(6.2, 13.0, 2, v(0.78, 0.74, 0.78), 3, [-1, 6, 3, 5, -1, -1], CREAM, false)
    k.white(); k.roof(6.2, 13.0, t1, 0.18, 2.2, 3.0)
    // wool shop, limewashed
    k.shopfront(13.0, 19.0, 2, 2, navy, CREAM, true)
    let t2 = k.upper(13.0, 19.0, 1, v(1.0, 1.0, 1.0), 2, [2, 4], v(0.20, 0.26, 0.42), true)
    k.white(); k.roof(13.0, 19.0, t2, 0.18, 2.7, 3.4)
    // bakery
    k.shopfront(19.0, 25.4, 3, 3, ochre, v(0.24, 0.10, 0.05), false)
    let t3 = k.upper(19.0, 25.4, 1, v(0.92, 0.82, 0.76), 2, [9, 14], CREAM, false)
    k.white(); k.roof(19.0, 25.4, t3 + 0.35, 0.18, 2.5, 3.2); k.c = v(0.92, 0.82, 0.76); k.bx(BRICK, 19.0, t3, -0.1, 25.4, t3 + 0.35, 0.02)
    // dormer in the wool shop roof
    k.c = v(0.35, 0.40, 0.52); k.bx(PAINT, 15.2, t2 + 0.7, -2.4, 16.8, t2 + 1.75, -0.62)
    k.window(16.0, t2 + 0.85, 1.2, 0.80, -0.42, 6, 3, CREAM)
    k.c = CREAM; k.cut(PAINT, [px(15.0, t2 + 1.72), px(17.0, t2 + 1.72), px(16.0, t2 + 2.42)], [], -0.36, 0.25, 0.02)
    // gable end stones and chimneys
    k.ink(0.9, 0.86, 0.80)
    k.stack(0.55, t0 + 1.1, -2.0, 1.0, 2.35, 3, 1); k.stack(6.98, t1 + 0.5, -1.8, 1.3, 2.7, 4, 2); k.stack(12.3, t1 + 0.6, -1.9, 1.2, 2.5, 4, 3); k.stack(18.8, t2 + 1.2, -2.0, 1.5, 2.3, 5, 4); k.stack(24.88, t3 + 1.5, -2.0, 0.9, 2.2, 2, 5)
    k.aerial(7.35, t1 + 3.1, -1.8, 1.35, 1.0, 0.05); k.aerial(18.3, t2 + 3.4, -2.0, 1.5, 0.9, -0.07); k.aerial(1.0, t0 + 3.4, -2.0, 1.0, 0.8, 0.12)
    k.pipe(6.2, 3.7, t0 - 0.2, 0.0); k.pipe(13.0, 3.7, t2 - 0.2, 0.0); k.pipe(19.1, 3.7, t3 - 0.1, 0.0)
    // awnings
    k.awning(0.35, 4.65, 2.72, 0.30, 0.52, 1.05, v(0.80, 0.72, 0.56), v(0.46, 0.055, 0.035))
    k.awning(20.0 - 0.6, 23.75, 2.72, 0.30, 0.52, 1.05, v(0.82, 0.70, 0.48), v(0.30, 0.13, 0.055))
    for i in 0..3 { k.swan(1.3 + 1.8 * i.to_f32(), 3.52, 0.34); k.swan(7.6 + 2.0 * i.to_f32(), 3.52, 0.34); k.swan(14.3 + 1.7 * i.to_f32(), 3.52, 0.34); k.swan(20.4 + 1.8 * i.to_f32(), 3.52, 0.34) }
    // the fish that has hung there for years
    k.ink(0.04, 0.04, 0.045); k.ln(IRON, v(3.1, 4.97, 0.0), v(3.1, 4.97, 0.20), 0.03); k.bb(IRON, 2.98, 4.85, -0.02, 3.22, 5.25, 0.03, 0.01); k.ln(IRON, v(3.1, 5.22, 0.03), v(2.62, 4.99, 0.12), 0.012); k.ln(IRON, v(3.1, 5.22, 0.03), v(3.58, 4.99, 0.12), 0.012)
    k.ink(0.04, 0.04, 0.045); k.ln(IRON, v(3.4, 4.97, 0.12), v(3.4, 4.68, 0.12), 0.012); k.ln(IRON, v(2.8, 4.97, 0.12), v(2.8, 4.68, 0.12), 0.012); k.ln(IRON, v(2.6, 4.97, 0.12), v(3.6, 4.97, 0.12), 0.018)
    k.ink(0.86, 0.56, 0.13)
    k.cut(FLAT, [px(2.46, 4.45), px(2.58, 4.57), px(2.76, 4.67), px(2.94, 4.71), px(3.12, 4.72), px(3.20, 4.82), px(3.36, 4.74), px(3.46, 4.63), px(3.58, 4.62), px(3.78, 4.76), px(3.70, 4.46), px(3.78, 4.18), px(3.58, 4.33), px(3.46, 4.31), px(3.26, 4.23), px(3.14, 4.13), px(3.02, 4.21), px(2.76, 4.24), px(2.58, 4.33)], [], 0.16, 0.07, 0.02)
    k.ink(0.62, 0.36, 0.07); for i in 0..3 { for j in 0..4 { let q = 2.88 + 0.13 * i.to_f32(); k.ln(FLAT, v(q, 4.34 + 0.07 * j.to_f32(), 0.165), v(q + 0.04, 4.375 + 0.07 * j.to_f32(), 0.165), 0.008) } }; k.ln(FLAT, v(2.74, 4.32, 0.165), v(2.77, 4.60, 0.165), 0.010); k.ink(0.04, 0.02, 0.02); k.sp(FLAT, 2.62, 4.49, 0.17, 0.028)
    // the ironmonger puts half the shop on the pavement
    k.ink(0.30, 0.32, 0.34); k.pail(8.5, 0.0, 0.75, 0.19, 0.34); k.pail(8.5, 0.12, 0.75, 0.19, 0.34); k.pail(8.52, 0.24, 0.75, 0.19, 0.34); k.ink(0.24, 0.26, 0.28); k.pail(9.05, 0.0, 0.8, 0.26, 0.36)
    k.ink(0.33, 0.35, 0.36); k.turn(FLAT, [pf(0.0, 0.0), pf(0.25, 0.0), pf(0.28, 0.70), pf(0.30, 0.71), pf(0.30, 0.76), pf(0.22, 0.84), pf(0.05, 0.88), pf(0.0, 0.88)], 12.2, 0.0, 0.75, 20); k.turn(FLAT, [pf(0.0, 0.0), pf(0.23, 0.0), pf(0.26, 0.62), pf(0.28, 0.63), pf(0.28, 0.68), pf(0.20, 0.75), pf(0.0, 0.79)], 11.6, 0.0, 0.8, 20)
    for i in 0..5 { let x = 9.7 + 0.17 * i.to_f32(); k.ink(0.42, 0.27, 0.12); k.ln(FLAT, v(x, 0.05, 0.75), v(x + 0.10, 1.45 + 0.1 * rnd(i), 0.25), 0.016); k.ink(0.46, 0.33, 0.13); k.el(FLAT, x + 0.11, 1.55, 0.25, 0.09, 0.15, 0.06) }
    k.ink(0.44, 0.29, 0.13); for i in 0..2 { let x = 10.75 + 0.36 * i.to_f32(); k.ln(FLAT, v(x, 0.0, 0.7), v(x, 2.45, 0.3), 0.03) }; for i in 0..8 { let q = i.to_f32() / 8.0; k.ln(FLAT, v(10.75, 0.2 + 2.2 * q, 0.68 - 0.36 * q), v(11.11, 0.2 + 2.2 * q, 0.68 - 0.36 * q), 0.018) }
    k.ink(0.36, 0.38, 0.40); k.el(FLAT, 7.95, 2.0, 0.24, 0.30, 0.42, 0.09)
    // bread baskets
    for i in 0..2 { let x = 20.4 + 1.3 * i.to_f32(); k.ink(0.30, 0.17, 0.07); k.bb(FLAT, x - 0.45, 0.0, 0.7, x + 0.45, 0.36, 1.1, 0.04); k.bb(FLAT, x - 0.45, 0.42, 0.55, x + 0.45, 0.66, 0.85, 0.04); for j in 0..6 { let c = 0.8 + 0.4 * rnd(i * 9 + j); k.ink(0.56 * c, 0.29 * c, 0.09 * c); k.el(FLAT, x - 0.36 + 0.145 * j.to_f32(), 0.70 - 0.3 * (j % 2).to_f32(), 0.85 + 0.2 * (j % 2).to_f32(), 0.10, 0.075, 0.2) } }
    // the queue
    k.person(4.55, 0.0, 1.5, 1.72, v(0.075, 0.095, 0.15), v(0.30, 0.05, 0.04), 1.0, 1.0)
    k.person(3.65, 0.0, 1.55, 1.60, v(0.23, 0.10, 0.055), v(0.36, 0.34, 0.30), 1.0, 1.12)
    k.person(3.12, 0.0, 1.62, 1.12, v(0.44, 0.10, 0.06), v(0.10, 0.22, 0.34), 1.0, 1.0)
    k.person(2.1, 0.0, 1.5, 1.80, v(0.095, 0.10, 0.075), v(0.05, 0.05, 0.055), 1.0, 1.05)
    k.person(16.6, 0.0, 1.2, 1.62, v(0.17, 0.065, 0.13), v(0.44, 0.30, 0.10), 2.0, 1.0); k.person(22.9, 0.0, 1.5, 1.74, v(0.10, 0.12, 0.17), v(0.06, 0.06, 0.07), -1.0, 1.0); k.brolly(22.86, 1.86, 1.5, 0.56, v(0.045, 0.05, 0.075), 0.12)
    // kerb
    k.ink(0.8, 0.8, 0.84); k.bb(STONE, 0.0, -0.10, 0.0, 25.4, 0.0, 2.0, 0.02)
}
priv fn card_pub(mut k: Kit) {
    let g = v(0.022, 0.085, 0.060); let gold = v(0.62, 0.42, 0.14)
    // ground floor in bottle-green tile
    let holes = Vec.with_capacity<Vec<bloodshot.Point2>>(4)
    for i in 0..3 { holes.push(arch(2.5 + 2.55 * i.to_f32(), 0.92, 0.95, 2.35, 0.62, 12)) }
    holes.push(arch(0.0 + 0.0 + 10.0, 0.80, 0.0, 2.35, 0.62, 12))
    k.c = g; k.cut(PAINT, rect(0.0, 0.0, 11.4, 3.7).view_of(), holes.view_of(), 0.0, 0.3, 0.015)
    for r in 0..6 { k.ink(0.018, 0.066, 0.046); k.bx(PAINT, 0.0, 0.16 + 0.155 * r.to_f32(), 0.0, 9.0, 0.172 + 0.155 * r.to_f32(), 0.006) }
    k.c = gold; k.bb(PAINT, 0.0, 0.88, -0.05, 9.05, 0.96, 0.06, 0.02)
    for i in 0..3 {
        let x = 2.5 + 2.55 * i.to_f32()
        k.white(); k.pic(SHOP, x - 0.94, 0.95, x + 0.94, 2.99, -0.22, 0.10 + 0.62 * i.to_f32(), 6.0 / 3.0, 5.4, 3.0, false)
        k.ink(0.26, 0.085, 0.035); k.bx(PAINT, x - 0.05, 0.95, -0.2, x + 0.05, 2.99, -0.06); k.bx(PAINT, x - 0.94, 2.28, -0.2, x + 0.94, 2.38, -0.05); k.bx(PAINT, x - 0.94, 0.95, -0.2, x - 0.84, 2.9, -0.06); k.bx(PAINT, x + 0.84, 0.95, -0.2, x + 0.94, 2.9, -0.06)
        for j in 0..9 { let a = PI * (j.to_f32() + 0.0) / 9.0; let b = PI * (j.to_f32() + 1.0) / 9.0; k.c = gold; k.ln(PAINT, v(x + 0.98 * cosf(a), 2.35 + 0.68 * sinf(a), 0.02), v(x + 0.98 * cosf(b), 2.35 + 0.68 * sinf(b), 0.02), 0.05) }
        k.c = v(0.028, 0.100, 0.072); k.bb(PAINT, x - 1.18, 0.0, -0.02, x - 1.02, 3.3, 0.10, 0.02); k.bb(PAINT, x + 1.02, 0.0, -0.02, x + 1.18, 3.3, 0.10, 0.02)
    }
    // double door
    k.ink(0.24, 0.075, 0.03); k.bx(PAINT, 9.2, 0.05, -0.3, 10.8, 2.3, -0.2)
    k.white(); for i in 0..2 { let x = 9.62 + 0.76 * i.to_f32(); k.pic(SHOP, x - 0.25, 1.15, x + 0.25, 2.12, -0.19, 2.0 + i.to_f32(), 6.0 + 1.0, 14.0, 9.0, false); k.ink(0.30, 0.10, 0.04); k.bb(PAINT, x - 0.26, 0.25, -0.22, x + 0.26, 0.98, -0.16, 0.02); k.ink(0.75, 0.50, 0.17); k.ln(FLAT, v(x + 0.20 - 0.40 * i.to_f32(), 1.02, -0.14), v(x + 0.20 - 0.40 * i.to_f32(), 1.36, -0.14), 0.016); k.white() }
    k.pic(SHOP, 9.24, 2.4, 10.76, 2.98, -0.2, 0.0, 5.0, 3.0, 9.0, false)
    k.ink(0.30, 0.28, 0.25); k.bb(FLAT, 9.0, -0.05, -0.3, 11.0, 0.10, 0.35, 0.03)
    // fascia with the name
    k.c = g; k.bb(PAINT, -0.05, 3.42, -0.1, 11.45, 4.22, 0.22, 0.03)
    k.white(); k.pic(SIGN, 0.7, 3.48, 6.2, 4.14, 0.235, 0.0, 2.0, 2.0, 16.0, false); k.pic(SIGN, 6.5, 3.48, 10.7, 4.14, 0.235, 1.0, 2.0, 2.0, 16.0, false)
    k.c = gold; k.bb(PAINT, -0.10, 4.20, -0.1, 11.50, 4.30, 0.34, 0.03)
    for i in 0..5 { k.swan(1.3 + 2.1 * i.to_f32(), 4.32, 0.25) }
    // upper floors
    let b = v(1.0, 0.92, 0.86)
    let hh = Vec.with_capacity<Vec<bloodshot.Point2>>(10)
    let rm: [i64; 8] = [1, -1, 0, 13, -1, 6, -1, 7]
    for f in 0..2 { for i in 0..4 { let x = 1.45 + 2.45 * i.to_f32(); let y = 5.0 + 2.75 * f.to_f32(); hh.push(rect(x - 0.52, y, x + 0.52, y + 1.6)) } }
    k.c = b; k.wall(BRICK, 0.0, 4.2, 11.4, 10.1, 0.0, hh.view_of())
    for f in 0..2 { for i in 0..4 { let x = 1.45 + 2.45 * i.to_f32(); let y = 5.0 + 2.75 * f.to_f32(); k.window(x, y, 1.04, 1.6, 0.0, rm[f * 4 + i], 2, CREAM); k.lintel(x, y + 1.6, 1.04, 0.0, true); k.ink(0.95, 0.92, 0.86); k.bb(STONE, x - 0.12, y + 1.58, -0.05, x + 0.12, y + 1.92, 0.08, 0.02) } }
    k.ink(0.95, 0.92, 0.86); k.bb(STONE, 0.0, 7.10, -0.05, 11.4, 7.30, 0.10, 0.02); k.bb(STONE, -0.05, 9.95, -0.1, 11.45, 10.25, 0.24, 0.03)
    for i in 0..19 { let x = 0.3 + 0.6 * i.to_f32(); k.bb(STONE, x - 0.09, 9.78, -0.05, x + 0.09, 9.96, 0.17, 0.02) }
    for i in 0..13 { let y = 4.3 + 0.44 * i.to_f32(); if y < 9.7 { k.bb(STONE, -0.02, y, -0.05, if i % 2 == 0 { 0.46 } else { 0.28 }, y + 0.40, 0.045, 0.015) } }
    k.white(); k.roof(0.0, 11.4, 10.25, 0.1, 2.3, 2.8)
    // two gabled dormers
    for i in 0..2 { let x = 3.1 + 3.9 * i.to_f32(); k.c = b; k.cut(BRICK, [px(x - 0.95, 10.2), px(x + 0.95, 10.2), px(x + 0.95, 11.5), px(x, 12.55), px(x - 0.95, 11.5)], [rect(x - 0.42, 10.55, x + 0.42, 11.6)], 0.0, 0.3, 0.0); k.window(x, 10.55, 0.84, 1.05, 0.0, if i == 0 { 2 } else { -1 }, 2, CREAM); k.ink(0.95, 0.92, 0.86); k.st(STONE, v(x - 1.10, 11.40, 0.02), v(x + 0.03, 12.66, 0.02), 0.09, 0.10); k.st(STONE, v(x + 1.10, 11.40, 0.02), v(x - 0.03, 12.66, 0.02), 0.09, 0.10); k.sp(STONE, x, 12.88, 0.02, 0.16) }
    // the corner turret
    let tx = 11.7f32
    k.ink(0.96, 0.90, 0.84); k.turn(BRICK, [pf(0.3, 3.9), pf(0.75, 4.2), pf(1.35, 4.9), pf(1.45, 5.0)], tx, 0.0, 0.0, 40)
    k.c = b; k.turn(BRICK, [pf(1.38, 5.0), pf(1.38, 11.0)], tx, 0.0, 0.0, 40)
    k.ink(0.95, 0.92, 0.86); for i in 0..3 { let y = 5.0 + 2.9 * i.to_f32(); k.turn(STONE, [pf(1.36, y), pf(1.50, y + 0.03), pf(1.52, y + 0.16), pf(1.36, y + 0.24)], tx, 0.0, 0.0, 40) }
    k.turn(STONE, [pf(1.36, 10.8), pf(1.62, 11.0), pf(1.66, 11.18), pf(1.2, 11.22)], tx, 0.0, 0.0, 40)
    for f in 0..2 { for i in 0..3 { let a = -0.80 + 0.80 * i.to_f32(); k.at(tx + 1.40 * sinf(a), 0.0, 1.40 * cosf(a), a); k.window(0.0, 5.75 + 2.85 * f.to_f32(), 0.72, 1.6, 0.17, if f == 0 { 0 } else if i == 1 { 11 } else { -1 }, 2, CREAM); k.lintel(0.0, 7.35 + 2.85 * f.to_f32(), 0.72, 0.03, true); k.home() } }
    k.white(); k.turn(SLATE, [pf(1.78, 11.12), pf(1.70, 11.22), pf(1.12, 12.7), pf(0.55, 14.3), pf(0.10, 15.6), pf(0.0, 15.7)], tx, 0.0, 0.0, 28)
    k.ink(0.05, 0.05, 0.055); k.ln(IRON, v(tx, 15.5, 0.0), v(tx, 17.0, 0.0), 0.03); k.sp(IRON, tx, 15.95, 0.0, 0.10); k.ln(IRON, v(tx - 0.5, 16.45, 0.0), v(tx + 0.5, 16.45, 0.0), 0.018); k.cut(IRON, [px(tx - 0.62, 16.75), px(tx + 0.1, 16.72), px(tx + 0.5, 16.95), px(tx + 0.36, 16.66), px(tx + 0.1, 16.60)], [], 0.02, 0.03, 0.0)
    // hanging sign: a key on a board
    k.ink(0.03, 0.03, 0.035); k.ln(IRON, v(-0.1, 6.6, 0.1), v(-1.75, 6.6, 0.1), 0.035); k.ln(IRON, v(0.0, 5.7, 0.1), v(-1.3, 6.58, 0.1), 0.022); k.ring(IRON, -0.45, 6.33, 0.1, 0.19, 0.016); k.ln(IRON, v(-1.6, 6.6, 0.1), v(-1.6, 6.32, 0.1), 0.014); k.ln(IRON, v(-0.72, 6.6, 0.1), v(-0.72, 6.32, 0.1), 0.014)
    k.c = gold; k.bb(PAINT, -1.72, 4.90, 0.03, -0.60, 6.34, 0.13, 0.03); k.white(); k.pic(SIGN, -1.64, 4.98, -0.68, 6.26, 0.136, 0.0, 2.6666667, 8.0, 5.3333333, false)
    k.ink(0.16, 0.075, 0.032); k.bb(FLAT, 8.02, 0.0, 1.30, 8.70, 1.06, 1.36, 0.01); k.white(); k.pic(SIGN, 8.04, 0.06, 8.68, 1.04, 1.365, 3.0, 2.6666667, 8.0, 5.3333333, false)
    // lantern by the door
    k.ink(0.03, 0.03, 0.035); k.ln(IRON, v(8.72, 3.0, 0.05), v(8.72, 3.0, 0.5), 0.022); k.turn(IRON, [pf(0.0, 0.42), pf(0.06, 0.38), pf(0.17, 0.28), pf(0.16, 0.26), pf(0.0, 0.27)], 8.72, 2.52, 0.5, 6); k.white(); k.turn(BULB, [pf(0.0, 0.0), pf(0.08, 0.0), pf(0.14, 0.26), pf(0.0, 0.26)], 8.72, 2.52, 0.5, 6)
    k.stack(1.0, 11.2, -1.6, 1.4, 2.7, 4, 7); k.stack(8.9, 11.4, -1.8, 1.3, 2.8, 4, 8); k.aerial(8.4, 14.2, -1.8, 1.3, 1.0, 0.06)
    k.pipe(0.62, 4.4, 9.7, 0.0)
    // barrels, and two who have stayed for one more
    for i in 0..2 { let x = 6.35 + 0.72 * i.to_f32(); k.ink(0.24, 0.12, 0.055); k.turn(FLAT, [pf(0.0, 0.0), pf(0.27, 0.0), pf(0.335, 0.42), pf(0.27, 0.86), pf(0.0, 0.86)], x, 0.0, 0.8, 22); k.ink(0.08, 0.08, 0.09); for j in 0..3 { let y = 0.12 + 0.30 * j.to_f32(); k.turn(FLAT, [pf(0.30, y), pf(0.345, y), pf(0.345, y + 0.05), pf(0.30, y + 0.05)], x, 0.0, 0.8, 22) } }
    k.person(5.55, 0.0, 1.0, 1.76, v(0.14, 0.10, 0.06), v(0.10, 0.09, 0.075), 1.0, 1.15); k.person(7.62, 0.0, 1.0, 1.66, v(0.05, 0.10, 0.10), v(0.40, 0.12, 0.05), -1.0, 1.05)
    k.ink(0.75, 0.45, 0.12); k.tb(FLAT, v(6.2, 0.86, 0.85), v(6.2, 1.02, 0.85), 0.035, 0.045); k.tb(FLAT, v(7.25, 0.86, 0.85), v(7.25, 1.02, 0.85), 0.035, 0.045)
    k.ink(0.8, 0.8, 0.84); k.bb(STONE, -0.2, -0.10, 0.0, 13.2, 0.0, 1.6, 0.02)
}
/// A leaf: a small bent sheet facing roughly out of the wall.
priv fn Kit.leaf(mut k: Kit, x: f32, y: f32, z: f32, r: f32, s: u64) {
    let a = 6.2831853 * rnd(s); let t = 0.5 * (rnd(s + 1) - 0.5) * r
    let ux = cosf(a) * r; let uy = sinf(a) * r
    k.quad(FLAT, v(x - ux, y - uy, z - t), v(x + uy * 0.62, y - ux * 0.62, z + 0.3 * r), v(x + ux, y + uy, z + t), v(x - uy * 0.62, y + ux * 0.62, z + 0.3 * r))
}
/// Ivy climbing a wall: runners that fork, thick with leaves low down, thin at the tips.
priv fn Kit.ivy(mut k: Kit, x: f32, y: f32, z: f32, h: f32, w: f32, seed: u64) {
    for q in 0..11 {
        let s = seed * 977 + q * 131; let px0 = x + (rnd(s) - 0.5) * w * 0.8; let top = h * (0.35 + 0.65 * rnd(s + 1)); let lean = (rnd(s + 2) - 0.5) * w * 0.8
        let last = v(px0, y, z + 0.02); let n = 14u64
        for i in 1..n + 1 {
            let t = i.to_f32() / n.to_f32(); let p = v(px0 + lean * t + 0.16 * sinf(t * 9.0 + rnd(s + 3) * 6.0), y + top * t, z + 0.02)
            k.ink(0.085, 0.060, 0.040); k.ln(FLAT, last, p, 0.020 * (1.15 - t)); last = p
            let m = (16.0 * (1.15 - 0.8 * t)).to_u64()
            for j in 0..m { let e = s * 7 + i * 61 + j * 5; let g = 0.65 + 0.75 * rnd(e); let sp = (0.30 - 0.16 * t); k.ink(0.055 * g + 0.025 * rnd(e + 3), 0.098 * g, 0.036 * g); k.leaf(p.x + (rnd(e + 1) - 0.5) * 2.0 * sp, p.y + (rnd(e + 2) - 0.5) * 0.5, z + 0.03 + 0.10 * rnd(e + 4), 0.055 + 0.035 * rnd(e + 5), e) }
        }
    }
}
/// Buddleia, which needs nothing but a crack.
priv fn Kit.buddleia(mut k: Kit, x: f32, y: f32, z: f32, h: f32, seed: u64) {
    for q in 0..9 {
        let s = seed * 613 + q * 71; let a = -1.15 + 2.3 * (q.to_f32() + 0.7 * rnd(s)) / 9.0; let l = h * (0.55 + 0.45 * rnd(s + 1)); let last = v(x, y, z)
        for i in 1..9 {
            let t = i.to_f32() / 8.0; let p = v(x + l * sinf(a) * t * (0.8 + 0.35 * t), y + l * (cosf(a) * t + 0.20 * t - 0.55 * t * t * absf(sinf(a))), z + 0.16 * t)
            k.ink(0.13, 0.095, 0.060); k.ln(FLAT, last, p, 0.016 * (1.2 - t)); last = p
            for j in 0..7 { let e = s * 5 + i * 37 + j * 3; let g = 0.7 + 0.6 * rnd(e); k.ink(0.105 * g, 0.125 * g, 0.070 * g); k.leaf(p.x + (rnd(e + 1) - 0.5) * 0.24, p.y + (rnd(e + 2) - 0.5) * 0.20, p.z + 0.04, 0.050 + 0.045 * rnd(e + 4), e) }
        }
        if q % 2 == 0 { for j in 0..6 { k.ink(0.17, 0.095, 0.105); k.sp(FLAT, last.x + 0.045 * j.to_f32() * sinf(a), last.y + 0.045 * j.to_f32() * (0.5 + 0.5 * cosf(a)), last.z, 0.030 - 0.0035 * j.to_f32()) } }
    }
}
/// The barrel of an arch, narrowed towards the back so that a long lens still sees its brick.
priv fn Kit.barrel(mut k: Kit, cx: f32, spring: f32, y0: f32, r0: f32, r1: f32, z0: f32, z1: f32) {
    let me = bloodshot.Mesh3D {}; let n = 60u64; let m = 6u64
    for i in 0..n + 1 { let a = PI - PI * i.to_f32() / n.to_f32(); for j in 0..m + 1 { let t = j.to_f32() / m.to_f32(); let r = mixf(r0, r1, t); me.vertex(v(cx + r * cosf(a), spring + r * sinf(a), mixf(z0, z1, t)), v(0.0 - cosf(a), 0.0 - sinf(a), 0.05).unit(), (z0 - z1) * t * 0.4166667, r0 * (PI - a) * 0.4166667) } }
    for i in 0..n { for j in 0..m { let a = i * (m + 1) + j; me.triangle(a, a + 1, a + m + 2); me.triangle(a, a + m + 2, a + m + 1) } }
    let s = k.m[BRICK2].positions.len(); k.m[BRICK2].push_mesh(me, bloodshot.Transform3D {}); k.done(BRICK2, s)
    for d in 0..2 {
        let g = if d == 0 { -1.0f32 } else { 1.0 }; let f = bloodshot.Mesh3D {}
        for i in 0..13 { for j in 0..m + 1 { let t = j.to_f32() / m.to_f32(); let y = mixf(y0, spring, i.to_f32() / 12.0); f.vertex(v(cx + g * mixf(r0, r1, t), y, mixf(z0, z1, t)), v(0.0 - g, 0.0, 0.05).unit(), (z0 - z1) * t * 0.4166667, y * 0.4166667) } }
        for i in 0..12 { for j in 0..m { let a = i * (m + 1) + j; f.triangle(a, a + 1, a + m + 2); f.triangle(a, a + m + 2, a + m + 1) } }
        let q = k.m[BRICK2].positions.len(); k.m[BRICK2].push_mesh(f, bloodshot.Transform3D {}); k.done(BRICK2, q)
    }
}
priv fn archwall(cx: f32, half: f32, r: f32, y0: f32, spring: f32, top: f32) -> Vec<bloodshot.Point2> {
    let o = Vec.with_capacity<bloodshot.Point2>(76)
    o.push(px(cx - half, y0)); o.push(px(cx - r, y0))
    for i in 0..61 { let a = PI - PI * i.to_f32() / 60.0; o.push(px(cx + r * cosf(a), spring + r * sinf(a))) }
    o.push(px(cx + r, y0)); o.push(px(cx + half, y0)); o.push(px(cx + half, top)); o.push(px(cx - half, top))
    o
}
/// Two arches, half a pier at each end: it repeats, and its two makings (seed) follow one another.
priv fn card_viaduct(mut k: Kit, seed: u64) {
    let pitch = 11.0f32; let hw = 4.62f32; let hi = 4.38f32; let hb = 4.18f32; let spring = 8.2f32; let deck = 15.2f32
    let b = v(0.86, 0.80, 0.80); let sd = seed * 5003
    for n in 0..2 {
        let cx = pitch * (n.to_f32() + 0.5)
        k.c = b
        // the wall, a second order of brick set back inside it, and the barrel going through
        k.cut(BRICK2, archwall(cx, pitch * 0.5, hw, -0.6, spring, deck).view_of(), [], 0.0, 0.62, 0.0)
        k.ink(0.74, 0.68, 0.68); k.cut(BRICK2, archwall(cx, pitch * 0.5, hi, -0.6, spring, deck).view_of(), [], -0.55, 0.5, 0.0)
        k.ink(0.66, 0.59, 0.58); k.barrel(cx, spring, -0.6, hi, hb, -1.0, -4.2)
        // rings of rubbed brick, header on end, three outside and one within
        for r in 0..4 {
            let inner = r == 3; let rr = if inner { hi } else { hw + 0.01 + 0.262 * r.to_f32() }; let m = 118u64; let len = if inner { 0.22f32 } else { 0.250 }
            for i in 0..m {
                let am = PI * (i.to_f32() + 0.5) / m.to_f32(); let hl = rr * PI / m.to_f32() * 0.5 * 0.86
                let h = rnd(i * 7 + r * 101 + n * 991 + sd); let t = (0.60 + 0.52 * h) * (0.74 + 0.26 * sinf(am)) * (if inner { 0.80f32 } else { 1.0 })
                if h > 0.90 { k.ink(0.155 * t, 0.085 * t, 0.085 * t) } else { k.ink(0.40 * t, (0.150 + 0.045 * rnd(i * 3 + r + sd)) * t, 0.105 * t) }
                let zf = (if inner { -0.53f32 } else { 0.075 - 0.022 * r.to_f32() }) + 0.010 * rnd(i * 11 + r)
                k.st(FLAT, v(cx + rr * cosf(am), spring + rr * sinf(am), zf - 0.05), v(cx + (rr + len) * cosf(am), spring + (rr + len) * sinf(am), zf - 0.05), hl, 0.05)
            }
        }
        // hood mould over the rings, and a keystone with a face worn off it
        for i in 0..64 { let a0 = PI * i.to_f32() / 64.0; let a1 = PI * (i.to_f32() + 0.97) / 64.0; let r = hw + 0.86; let g = 0.80 + 0.24 * rnd(i + n * 70 + sd); k.ink(0.92 * g, 0.88 * g, 0.82 * g); k.st(STONE, v(cx + r * cosf(a0), spring + r * sinf(a0), 0.02), v(cx + r * cosf(a1), spring + r * sinf(a1), 0.02), 0.065, 0.13) }
        k.ink(0.92, 0.88, 0.82)
        k.cut(STONE, [px(cx - 0.27, spring + hw - 0.26), px(cx + 0.27, spring + hw - 0.26), px(cx + 0.44, spring + hw + 1.10), px(cx - 0.44, spring + hw + 1.10)], [], 0.30, 0.9, 0.04)
        k.cut(STONE, [px(cx - 0.17, spring + hw - 0.10), px(cx + 0.17, spring + hw - 0.10), px(cx + 0.28, spring + hw + 0.94), px(cx - 0.28, spring + hw + 0.94)], [], 0.37, 0.2, 0.04)
        // tie-rod plates, cast like stars, and what has run down from them
        for s in 0..2 { let q = if s == 0 { cx - 4.05 } else { cx + 4.05 }; k.ink(0.072, 0.052, 0.045); k.tb(IRON, v(q, 13.35, 0.0), v(q, 13.35, 0.09), 0.30, 0.28); k.sp(IRON, q, 13.35, 0.12, 0.085); for j in 0..4 { let a = 0.785 * j.to_f32(); k.st(IRON, v(q - 0.40 * cosf(a), 13.35 - 0.40 * sinf(a), 0.07), v(q + 0.40 * cosf(a), 13.35 + 0.40 * sinf(a), 0.07), 0.045, 0.045) } }
        // repairs: courses of blue engineering brick and newer red, toothed at the ends
        for p in 0..7 {
            let e = p * 41 + n * 300 + sd; let x0 = cx - 5.0 + 10.0 * rnd(e + 1); let y0 = 2.4 + 0.1 * std.f32.floor(110.0 * rnd(e + 2)); let rows = 3 + (rnd(e + 3) * 9.0).to_u64(); let w = 0.45 + 1.1 * rnd(e + 4); let kind = rnd(e + 5)
            let dx = std.f32.max(absf(x0 - cx), absf(x0 + w - cx)); let dn = if (x0 - cx) * (x0 + w - cx) < 0.0 { 0.0f32 } else { std.f32.min(absf(x0 - cx), absf(x0 + w - cx)) }; let dy = std.f32.max(0.0, y0 - spring)
            let clear = std.f32.sqrt(dn * dn + dy * dy) > hw + 1.0 && y0 + 0.1 * rows.to_f32() < deck - 1.1 && dx < 4.9
            if clear { for r in 0..rows { let o = if r % 2 == 0 { 0.0f32 } else { 0.15 }; let g = 0.85 + 0.3 * rnd(e + r + 9); if kind < 0.45 { k.ink(0.46 * g, 0.52 * g, 0.72 * g) } else if kind < 0.75 { k.ink(1.0, 0.92 * g, 0.84 * g) } else { k.ink(0.62 * g, 0.52 * g, 0.50 * g) }; k.bx(BRICK, x0 + o, y0 + 0.1 * r.to_f32(), -0.05, x0 + w + o, y0 + 0.1 * r.to_f32() + 0.1, 0.008) } }
        }
        // putlog holes the builders never filled
        for i in 0..6 { let q = cx + (if i % 2 == 0 { -1.0f32 } else { 1.0 }) * (4.05 + 0.0 * i.to_f32()); let y = 10.3 + 1.1 * (i / 2).to_f32(); if y < 13.0 && y > 11.0 { k.ink(0.02, 0.016, 0.016); k.bx(FLAT, q - 0.07, y, -0.02, q + 0.07, y + 0.10, 0.003) } }
    }
    // piers: plinth in three lifts, pilaster, impost, and an iron pipe down each joint
    for n in 0..3 {
        let q = pitch * n.to_f32(); let l = if n == 0 { 0.0f32 } else { 1.0 }; let rr = if n == 2 { 0.0f32 } else { 1.0 }
        k.c = b; k.bx(BRICK2, q - 0.66 * l, 1.6, -0.1, q + 0.66 * rr, deck - 0.6, 0.20)
        for c in 0..4 { let y = [-0.6f32, 0.15, 0.62, 1.09][c]; let y2 = [0.14f32, 0.61, 1.08, 1.55][c]; let w = 1.30 - 0.045 * c.to_f32(); let off = if c % 2 == 0 { 0.0f32 } else { 0.42 }
            for j in 0..2 { let a = if j == 0 { q - w * l } else { q + (if n == 0 { 0.0f32 } else { off - 0.42 * 0.5 }) }; let e = if j == 0 { q + (if n == 2 { 0.0f32 } else { off - 0.42 * 0.5 }) } else { q + w * rr }; if e > a + 0.06 { let g = 0.78 + 0.30 * rnd(n % 2 * 37 + c * 5 + j * 3 + 400); k.ink(0.92 * g, 0.90 * g, 0.84 * g); k.bb(STONE, a + 0.006, y, -4.1, e - 0.006, y2, 0.46 - 0.035 * c.to_f32(), 0.045) } } }
        k.ink(0.90, 0.87, 0.80); k.bb(STONE, q - 1.10 * l, 1.54, -4.1, q + 1.10 * rr, 1.74, 0.30, 0.05)
        k.bb(STONE, q - 1.36 * l, spring - 0.40, -4.1, q + 1.36 * rr, spring - 0.02, -0.36, 0.03); k.bb(STONE, q - 1.12 * l, spring - 0.40, -0.6, q + 1.12 * rr, spring - 0.02, 0.30, 0.04); k.bb(STONE, q - 1.02 * l, spring - 0.58, -0.6, q + 1.02 * rr, spring - 0.40, 0.24, 0.03)
        k.ink(0.17, 0.20, 0.13); k.bx(FLAT, q - 1.31 * l, -0.6, -4.0, q + 1.31 * rr, 0.16, 0.463)
        if n != 1 { k.ink(0.050, 0.053, 0.060); k.tb(IRON, v(q, 0.9, 0.42), v(q, deck - 1.05, 0.34), 0.085, 0.085); for i in 0..6 { let y = 2.0 + 2.2 * i.to_f32(); k.tb(IRON, v(q, y, 0.40), v(q, y + 0.16, 0.40), 0.118, 0.118); k.bb(IRON, q - 0.20 * l, y + 0.03, 0.18, q + 0.20 * rr, y + 0.12, 0.34, 0.01) }; k.bb(IRON, q - 0.24 * l, deck - 1.12, 0.15, q + 0.24 * rr, deck - 0.70, 0.56, 0.03) }
        // rain has run down here since 1849
        for i in 0..5 { let x = mixf(q - 0.6 * l, q + 0.6 * rr, rnd(n * 31 + i + sd)); let ln = 1.2 + 3.0 * rnd(n * 17 + i * 3 + sd); if n == 1 { k.ink(0.10, 0.075, 0.07); k.bx(FLAT, x - 0.02, deck - 0.7 - ln, 0.0, x + 0.02 + 0.03 * rnd(i), deck - 0.7, 0.204) } }
    }
    // a lantern on a bracket, on the middle pier
    k.ink(0.022, 0.040, 0.036); k.bb(IRON, 10.90, 5.10, 0.18, 11.10, 6.05, 0.26, 0.02); k.ln(IRON, v(11.0, 5.95, 0.22), v(11.0, 6.02, 0.95), 0.032); k.ln(IRON, v(11.0, 5.2, 0.22), v(11.0, 5.95, 0.80), 0.022)
    k.turn(IRON, [pf(0.0, 0.66), pf(0.07, 0.62), pf(0.10, 0.52), pf(0.24, 0.40), pf(0.235, 0.375), pf(0.0, 0.38)], 11.0, 5.28, 0.98, 6); k.turn(IRON, [pf(0.0, -0.09), pf(0.05, -0.05), pf(0.115, -0.03), pf(0.115, 0.01), pf(0.0, 0.01)], 11.0, 5.28, 0.98, 6)
    k.white(); k.turn(BULB, [pf(0.0, 0.0), pf(0.105, 0.0), pf(0.20, 0.38), pf(0.0, 0.38)], 11.0, 5.28, 0.98, 6)
    k.ink(0.022, 0.040, 0.036); for i in 0..6 { let a = PI * i.to_f32() / 3.0; k.ln(IRON, v(11.0 + 0.108 * cosf(a), 5.28, 0.98 - 0.108 * sinf(a)), v(11.0 + 0.205 * cosf(a), 5.66, 0.98 - 0.205 * sinf(a)), 0.012) }
    // string course, corbels, parapet with panels and coping
    for i in 0..20 { let x = 1.1 * i.to_f32(); let g = 0.80 + 0.26 * rnd(if i == 19 { 500 } else { i + 501 + sd }); k.ink(0.92 * g, 0.88 * g, 0.82 * g); k.bb(STONE, x + 0.004, deck - 0.62, -0.1, x + 1.096, deck - 0.30, 0.54, 0.05) }
    for i in 0..44 { let x = 0.25 + 0.5 * i.to_f32(); k.ink(0.80, 0.73, 0.72); k.bx(BRICK2, x - 0.12, deck - 0.80, -0.05, x + 0.12, deck - 0.62, 0.42); k.bx(BRICK2, x - 0.12, deck - 1.00, -0.05, x + 0.12, deck - 0.80, 0.30) }
    k.c = b; k.bx(BRICK2, 0.0, deck - 0.30, -0.3, 22.0, deck + 0.86, 0.26)
    for i in 0..8 { let x = 1.375 + 2.75 * i.to_f32(); k.ink(0.60, 0.55, 0.57); k.bx(BRICK2, x - 1.08, deck - 0.12, 0.0, x + 1.08, deck + 0.66, 0.262); k.c = b; k.bx(BRICK2, x - 1.10, deck + 0.60, 0.0, x + 1.10, deck + 0.68, 0.34); k.bx(BRICK2, x - 1.10, deck - 0.14, 0.0, x + 1.10, deck - 0.06, 0.34); k.bx(BRICK2, x - 1.16, deck - 0.14, 0.0, x - 1.07, deck + 0.68, 0.34); k.bx(BRICK2, x + 1.07, deck - 0.14, 0.0, x + 1.16, deck + 0.68, 0.34) }
    for i in 0..20 { let x = 1.1 * i.to_f32(); let g = 0.76 + 0.32 * rnd(i + 31 + sd); let up = if i == 0 || i == 19 { 0.0f32 } else { 0.022 * rnd(i + 77 + sd) }; k.ink(0.92 * g, 0.89 * g, 0.82 * g); k.bb(STONE, x + 0.006, deck + 0.84, -0.42, x + 1.094, deck + 1.06 + up, 0.42, 0.045) }
    // bills, pasted by the light of the lantern
    if seed == 1 { k.white(); k.pic(SIGN, 10.46, 2.55, 11.12, 3.52, 0.206, 1.0, 2.6666667, 8.0, 5.3333333, false); k.pic(SIGN, 10.98, 2.05, 11.60, 2.98, 0.209, 2.0, 2.6666667, 8.0, 5.3333333, false) }
    // what nobody planted
    let bx: [f32; 3] = if seed == 0 { [6.9, 15.2, 19.4] } else { [3.6, 12.4, 17.3] }
    k.buddleia(bx[0], deck - 0.30, 0.45, 1.15, 5 + seed); k.buddleia(bx[1], deck + 1.02, 0.20, 0.85, 8 + seed); if seed == 0 { k.buddleia(bx[2], deck - 0.30, 0.45, 0.8, 21) }
    k.ivy(if seed == 0 { 10.45 } else { 11.6 }, 0.9, 0.22, if seed == 0 { 6.4 } else { 3.4 }, 1.3, 3 + seed)
    for i in 0..16 { let x = 0.6 + 20.8 * rnd(i + 300 + sd); let y = if i % 2 == 0 { deck - 0.30 } else { deck + 1.05 }; for j in 0..9 { let a = -1.0 + 0.25 * j.to_f32(); let g = 0.7 + 0.6 * rnd(j * 3 + i); k.ink(0.125 * g, 0.125 * g, 0.045 * g); let z = if i % 2 == 0 { 0.50f32 } else { 0.25 }; k.tb(FLAT, v(x + 0.02 * j.to_f32(), y, z), v(x + 0.02 * j.to_f32() + 0.22 * sinf(a), y + 0.28 * cosf(a) * g, z + 0.04), 0.012, 0.003) } }
}
/// The pier tower that ends a stretch of the viaduct, with the signal the 17:52 waits for.
priv fn card_tower(mut k: Kit) {
    let b = v(0.82, 0.75, 0.75); let hw = 1.62f32; let deck = 15.2f32; let top = 16.7f32
    k.c = b; k.bx(BRICK2, 0.0 - hw, -0.6, -4.0, hw, top, 0.40)
    // two clasping buttresses, a sunk panel between them, its head turned in brick
    for s in 0..2 { let a = if s == 0 { 0.0 - hw - 0.04 } else { hw - 0.48 }; k.bx(BRICK2, a, 1.6, -0.1, a + 0.52, deck - 0.5, 0.62) }
    k.ink(0.56, 0.50, 0.51); k.bx(BRICK2, -1.0, 2.2, 0.0, 1.0, 7.3, 0.405)
    let o: [f32; 2] = [9.3, 11.9]
    k.ink(0.46, 0.40, 0.42); k.cut(BRICK2, arch(0.0, 0.62, o[0], o[1], 0.62, 24).view_of(), [], 0.408, 0.2, 0.0)
    for r in 0..2 { let m = 26u64; let rr = 0.63 + 0.235 * r.to_f32(); for i in 0..m { let a = PI * (i.to_f32() + 0.5) / m.to_f32(); let h = rnd(i * 7 + r * 71 + 9000); let t = 0.66 + 0.42 * h; if h > 0.88 { k.ink(0.155 * t, 0.085 * t, 0.085 * t) } else { k.ink(0.40 * t, 0.165 * t, 0.105 * t) }; k.st(FLAT, v(rr * cosf(a), o[1] + rr * sinf(a), 0.40), v((rr + 0.225) * cosf(a), o[1] + (rr + 0.225) * sinf(a), 0.40), rr * PI / m.to_f32() * 0.43, 0.045 - 0.012 * r.to_f32()) } }
    k.ink(0.92, 0.88, 0.80); k.bb(STONE, -0.86, o[0] - 0.24, 0.3, 0.86, o[0], 0.60, 0.04)
    // quoins, long and short
    for i in 0..30 { let y = 1.62 + 0.45 * i.to_f32(); if y < deck - 0.95 && (y < 7.3 || y > 8.2) { for s in 0..2 { let g = 0.76 + 0.32 * rnd(i * 3 + s + 9100); let l = if i % 2 == 0 { 0.62f32 } else { 0.38 }; k.ink(0.92 * g, 0.88 * g, 0.80 * g); let x = if s == 0 { 0.0 - hw - 0.06 } else { hw + 0.06 - l }; k.bb(STONE, x, y + 0.006, -0.2, x + l, y + 0.444, 0.65, 0.03) } } }
    // foot, waist and head, in stone
    for c in 0..4 { let y = [-0.6f32, 0.15, 0.62, 1.09][c]; let y2 = [0.14f32, 0.61, 1.08, 1.60][c]; let w = hw + 0.24 - 0.045 * c.to_f32(); let j = if c % 2 == 0 { -0.3f32 } else { 0.45 }; for s in 0..2 { let g = 0.78 + 0.30 * rnd(c * 5 + s + 9200); k.ink(0.92 * g, 0.90 * g, 0.84 * g); k.bb(STONE, (if s == 0 { 0.0 - w } else { j }) + 0.006, y, -4.1, (if s == 0 { j } else { w }) - 0.006, y2, 0.90 - 0.035 * c.to_f32(), 0.045) } }
    k.ink(0.17, 0.20, 0.13); k.bx(FLAT, 0.0 - hw - 0.25, -0.6, -4.0, hw + 0.25, 0.16, 0.905)
    k.ink(0.92, 0.88, 0.80); k.bb(STONE, 0.0 - hw - 0.16, 7.62, -4.1, hw + 0.16, 7.80, 0.70, 0.03); k.bb(STONE, 0.0 - hw - 0.24, 7.80, -4.1, hw + 0.24, 8.18, 0.78, 0.04)
    for i in 0..9 { let x = -1.6 + 0.4 * i.to_f32(); k.c = b; k.bx(BRICK2, x - 0.10, deck - 1.00, 0.0, x + 0.10, deck - 0.80, 0.66); k.bx(BRICK2, x - 0.10, deck - 0.80, 0.0, x + 0.10, deck - 0.62, 0.78) }
    k.ink(0.88, 0.84, 0.77); k.bb(STONE, 0.0 - hw - 0.28, deck - 0.62, -4.1, 0.1, deck - 0.30, 0.92, 0.05); k.bb(STONE, 0.11, deck - 0.62, -4.1, hw + 0.28, deck - 0.30, 0.92, 0.05)
    k.c = b; k.bx(BRICK2, 0.0 - hw - 0.02, deck - 0.30, -0.6, hw + 0.02, top, 0.60); k.ink(0.58, 0.52, 0.53); k.bx(BRICK2, -1.22, deck - 0.02, 0.0, 1.22, top - 0.32, 0.604)
    k.ink(0.90, 0.86, 0.78); k.bb(STONE, 0.0 - hw - 0.22, top - 0.02, -0.9, hw + 0.22, top + 0.20, 0.84, 0.05); k.bb(STONE, 0.0 - hw - 0.06, top + 0.20, -0.75, hw + 0.06, top + 0.36, 0.68, 0.06)
    // a cast plate: the number of the bridge
    k.ink(0.030, 0.032, 0.036); k.bb(IRON, -0.34, 8.44, 0.36, 0.34, 8.86, 0.47, 0.02)
    k.ink(0.62, 0.60, 0.52); for i in 0..3 { let x = -0.20 + 0.2 * i.to_f32(); k.bx(FLAT, x - 0.022, 8.53, 0.46, x + 0.022, 8.77, 0.482); if i > 0 { k.bx(FLAT, x - 0.06, 8.75, 0.46, x + 0.03, 8.78, 0.482) } }
    // the signal: a lattice post, a red arm at danger, two spectacles and the lamp behind them
    let sx = 0.35f32; let sy = top + 0.36; let sh = 4.7f32
    k.ink(0.42, 0.41, 0.38); for s in 0..2 { let d = if s == 0 { -1.0f32 } else { 1.0 }; k.st(IRON, v(sx + d * 0.17, sy - 0.05, 0.0), v(sx + d * 0.085, sy + sh, 0.0), 0.022, 0.03) }
    for i in 0..13 { let t0 = i.to_f32() / 13.0; let t1 = (i.to_f32() + 1.0) / 13.0; let w0 = mixf(0.17, 0.085, t0); let w1 = mixf(0.17, 0.085, t1); let d = if i % 2 == 0 { -1.0f32 } else { 1.0 }; k.ln(IRON, v(sx + d * w0, sy + sh * t0, 0.02), v(sx - d * w1, sy + sh * t1, 0.02), 0.013); k.ln(IRON, v(sx - d * w0, sy + sh * t0, -0.02), v(sx + d * w1, sy + sh * t1, -0.02), 0.013) }
    k.ink(0.10, 0.10, 0.11); k.turn(IRON, [pf(0.0, 0.42), pf(0.02, 0.36), pf(0.05, 0.22), pf(0.10, 0.10), pf(0.13, 0.0), pf(0.0, 0.0)], sx, sy + sh, 0.0, 14)
    let ay = sy + sh - 0.55
    k.ink(0.46, 0.045, 0.030); k.bb(PAINT, sx - 1.62, ay - 0.13, 0.08, sx - 0.10, ay + 0.13, 0.12, 0.01); k.ink(0.74, 0.70, 0.62); k.bx(PAINT, sx - 1.36, ay - 0.131, 0.075, sx - 1.18, ay + 0.131, 0.124)
    k.ink(0.045, 0.045, 0.05); k.sp(IRON, sx - 0.02, ay, 0.12, 0.06); for i in 0..2 { let x = sx + 0.20 + 0.17 * i.to_f32(); let y = ay - 0.02 - 0.17 * i.to_f32(); k.ring(IRON, x, y, 0.12, 0.095, 0.022) }
    k.ink(1.0, 0.10, 0.045); k.sp(BULB, sx + 0.20, ay - 0.02, 0.10, 0.078); k.ink(0.03, 0.16, 0.12); k.sp(FLAT, sx + 0.37, ay - 0.19, 0.10, 0.075)
    k.ink(0.045, 0.045, 0.05); k.bb(IRON, sx + 0.11, ay - 0.13, -0.16, sx + 0.29, ay + 0.12, 0.0, 0.02); k.tb(IRON, v(sx + 0.2, ay + 0.12, -0.08), v(sx + 0.2, ay + 0.24, -0.08), 0.05, 0.03)
    k.ln(IRON, v(sx + 0.26, sy + 0.1, 0.05), v(sx + 0.12, ay - 0.05, 0.05), 0.010)
    // ladder and little stage for the lampman
    k.ink(0.09, 0.09, 0.10); k.bx(IRON, sx - 0.35, ay - 1.12, -0.3, sx + 0.62, ay - 1.07, 0.3); k.ln(IRON, v(sx + 0.60, ay - 1.1, 0.0), v(sx + 0.60, ay - 0.35, 0.0), 0.013); k.ln(IRON, v(sx + 0.60, ay - 0.35, 0.0), v(sx + 0.05, ay - 0.35, 0.0), 0.013)
    for s in 0..2 { let d = 0.24 * s.to_f32(); k.ln(IRON, v(sx + 0.62 + d, sy, 0.1), v(sx + 0.34 + d, ay - 1.05, 0.1), 0.014) }
    for i in 0..11 { let t = (i.to_f32() + 0.5) / 11.0; let x = mixf(sx + 0.62, sx + 0.34, t); let y = mixf(sy, ay - 1.05, t); k.ln(IRON, v(x, y, 0.1), v(x + 0.24, y, 0.1), 0.010) }
    k.ivy(-0.9, 1.1, 0.66, 5.2, 1.2, 14); k.buddleia(-1.2, deck - 0.30, 0.70, 0.9, 33)
}
