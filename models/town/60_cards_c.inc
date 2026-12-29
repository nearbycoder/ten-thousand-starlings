/// Another terrace: tailor, bookshop with the cat, greengrocer, tea room.
priv fn card_terrace2(mut k: Kit) {
    let plum = v(0.115, 0.045, 0.085); let ox = v(0.23, 0.045, 0.035); let leaf = v(0.13, 0.20, 0.065); let teal = v(0.040, 0.135, 0.135)
    k.shopfront(0.0, 5.4, 7, 5, plum, v(0.62, 0.48, 0.26), false)
    let t0 = k.upper(0.0, 5.4, 2, v(0.70, 0.66, 0.72), 2, [1, -1, -1, 5], CREAM, true)
    k.white(); k.roof(0.0, 5.4, t0, 0.18, 2.2, 3.0)
    k.shopfront(5.4, 11.6, 12, 5, ox, CREAM, true)
    let t1 = k.upper(5.4, 11.6, 1, v(1.0, 0.90, 0.82), 2, [3, 6], CREAM, false)
    k.white(); k.roof(5.4, 11.6, t1, 0.18, 2.8, 3.4)
    k.shopfront(11.6, 17.8, 13, 3, leaf, CREAM, false)
    let t2 = k.upper(11.6, 17.8, 1, v(0.86, 0.80, 0.80), 2, [2, -1], v(0.30, 0.38, 0.26), true)
    k.white(); k.roof(11.6, 17.8, t2 + 0.2, 0.18, 2.4, 3.2); k.ink(0.86, 0.80, 0.80); k.bx(BRICK, 11.6, t2, -0.1, 17.8, t2 + 0.2, 0.02)
    k.shopfront(17.8, 23.2, 11, 4, teal, v(0.66, 0.54, 0.32), true)
    let t3 = k.upper(17.8, 23.2, 2, v(0.95, 0.88, 0.86), 2, [5, 0, 4, 1], CREAM, true)
    k.ink(0.92, 0.88, 0.82)
    k.white(); k.roof(17.8, 23.2, t3, 0.18, 2.1, 2.8)
    k.ink(0.9, 0.86, 0.8); k.stack(5.2, t0 + 0.6, -1.8, 1.3, 2.6, 4, 21); k.stack(11.7, t1 + 1.5, -2.2, 1.4, 2.4, 5, 22); k.stack(17.6, t3 + 0.5, -1.8, 1.2, 2.6, 3, 23); k.stack(0.6, t0 + 0.8, -1.9, 0.9, 2.2, 2, 24)
    k.aerial(5.6, t0 + 3.2, -1.8, 1.4, 1.0, -0.05); k.aerial(12.2, t1 + 3.9, -2.2, 1.2, 0.9, 0.09); k.aerial(17.2, t3 + 3.1, -1.8, 1.5, 0.8, 0.03)
    k.pipe(5.45, 3.7, t1 - 0.1, 0.0); k.pipe(17.75, 3.7, t2 - 0.1, 0.0)
    k.awning(12.0, 16.2, 2.72, 0.30, 0.48, 1.0, v(0.72, 0.70, 0.52), v(0.10, 0.22, 0.09))
    k.awning(6.95, 11.2, 2.72, 0.30, 0.42, 0.85, v(0.56, 0.42, 0.24), v(0.26, 0.055, 0.045))
    for i in 0..3 { k.swan(1.1 + 1.6 * i.to_f32(), 3.52, 0.34); k.swan(6.7 + 1.8 * i.to_f32(), 3.52, 0.34); k.swan(12.9 + 1.8 * i.to_f32(), 3.52, 0.34); k.swan(19.0 + 1.5 * i.to_f32(), 3.52, 0.34) }
    // sprouts, oranges, leeks: boxes tilted to the street
    for i in 0..5 { for r in 0..2 { let x = 12.45 + 0.76 * i.to_f32(); let y = 0.22 + 0.42 * r.to_f32(); let z = 1.2 - 0.38 * r.to_f32(); k.ink(0.34, 0.21, 0.10); k.bb(FLAT, x - 0.35, y - 0.10, z - 0.3, x + 0.35, y + 0.12, z, 0.015); let q = (i + r * 2) % 5; for j in 0..11 { let g = 0.8 + 0.4 * rnd(i * 40 + r * 90 + j); if q == 0 { k.ink(0.82 * g, 0.34 * g, 0.045 * g) } else if q == 1 { k.ink(0.15 * g, 0.28 * g, 0.075 * g) } else if q == 2 { k.ink(0.60 * g, 0.07 * g, 0.045 * g) } else if q == 3 { k.ink(0.60 * g, 0.50 * g, 0.17 * g) } else { k.ink(0.32 * g, 0.21 * g, 0.11 * g) }; k.sp(FLAT, x - 0.29 + 0.058 * j.to_f32(), y + 0.13 + 0.05 * rnd(j + i * 13), z - 0.05 - 0.18 * rnd(j + r * 7), 0.062) } } }
    // bookstall and a shop bicycle
    k.ink(0.30, 0.17, 0.08); k.bb(FLAT, 7.6, 0.0, 0.7, 9.8, 0.62, 1.15, 0.02); for i in 0..34 { let g = rnd(i + 400); let h = 0.18 + 0.10 * rnd(i + 500); if g < 0.3 { k.ink(0.42, 0.07, 0.05) } else if g < 0.55 { k.ink(0.07, 0.14, 0.24) } else if g < 0.8 { k.ink(0.52, 0.38, 0.17) } else { k.ink(0.09, 0.19, 0.10) }; k.bx(FLAT, 7.66 + 0.062 * i.to_f32(), 0.60, 0.8, 7.70 + 0.062 * i.to_f32(), 0.62 + h, 1.05) }
    k.person(10.4, 0.0, 1.3, 1.70, v(0.19, 0.165, 0.11), v(0.06, 0.06, 0.07), -1.0, 1.05); k.person(2.6, 0.0, 1.3, 1.62, v(0.30, 0.055, 0.06), v(0.06, 0.05, 0.06), 1.0, 1.0); k.person(16.6, 0.0, 1.35, 1.6, v(0.09, 0.14, 0.10), v(0.55, 0.50, 0.40), -1.0, 1.2)
    k.ink(0.8, 0.8, 0.84); k.bb(STONE, 0.0, -0.10, 0.0, 23.2, 0.0, 2.0, 0.02)
}
priv fn lancet(x: f32, hw: f32, y0: f32, y1: f32) -> Vec<bloodshot.Point2> {
    let o = Vec.with_capacity<bloodshot.Point2>(16)
    o.push(px(x - hw, y0)); o.push(px(x + hw, y0)); o.push(px(x + hw, y1))
    for i in 1..6 { let t = i.to_f32() / 6.0; o.push(px(x + hw - 2.0 * hw * (1.0 - cosf(t * 1.0472)), y1 + 2.0 * hw * sinf(t * 1.0472))) }
    o.push(px(x, y1 + 1.732 * hw))
    for i in 1..6 { let t = 1.0 - i.to_f32() / 6.0; o.push(px(x - hw + 2.0 * hw * (1.0 - cosf(t * 1.0472)), y1 + 2.0 * hw * sinf(t * 1.0472))) }
    o.push(px(x - hw, y1))
    o
}
priv fn Kit.glazing(mut k: Kit, x: f32, hw: f32, y0: f32, y1: f32, z: f32, seed: u64) {
    // coloured glass, lit by the choir practising
    let h = y1 + 1.732 * hw - y0; let rows = std.f32.round(h / (hw * 0.62)).to_u64()
    for r in 0..rows { for c in 0..3 {
        let a = x - hw + 2.0 * hw * c.to_f32() / 3.0; let y = y0 + h * r.to_f32() / rows.to_f32()
        let q = (rnd(seed * 91 + r * 7 + c * 3) * 8.0).to_u64()
        k.white(); k.pic(LIT, a, y, a + 2.0 * hw / 3.0, y + h / rows.to_f32(), z, (q * 5 % 32).to_f32(), 4.0 + (r % 3).to_f32(), 32.0, 24.0, false)
    } }
}
priv fn card_church(mut k: Kit) {
    let s = v(0.92, 0.88, 0.82)
    // nave to the left
    let hs = Vec.with_capacity<Vec<bloodshot.Point2>>(6)
    for i in 0..4 { hs.push(lancet(2.2 + 3.3 * i.to_f32(), 0.62, 2.6, 5.4)) }
    k.c = s; k.cut(STONE, rect(0.0, 0.0, 13.5, 8.2).view_of(), hs.view_of(), 0.0, 0.5, 0.0)
    for i in 0..4 { let x = 2.2 + 3.3 * i.to_f32(); k.glazing(x, 0.62, 2.6, 5.4, -0.3, i + 3); k.c = s; k.bx(STONE, x - 0.045, 2.6, -0.3, x + 0.045, 5.9, -0.12); k.bb(STONE, x - 0.8, 2.36, -0.2, x + 0.8, 2.58, 0.15, 0.03)
        let l = lancet(x, 0.78, 5.3, 5.4); for j in 3..l.len() - 1 { k.st(STONE, v(l[j - 1].x, l[j - 1].y, 0.03), v(l[j].x, l[j].y, 0.03), 0.08, 0.10) } }
    for i in 0..5 { let x = 0.55 + 3.3 * i.to_f32(); k.c = s; k.bb(STONE, x - 0.38, 0.0, -0.1, x + 0.38, 4.6, 0.75, 0.03); k.bb(STONE, x - 0.32, 4.5, -0.1, x + 0.32, 6.6, 0.45, 0.03); k.st(STONE, v(x, 4.55, 0.65), v(x, 5.05, 0.30), 0.40, 0.08) }
    k.bb(STONE, -0.1, 7.95, -0.2, 13.5, 8.35, 0.30, 0.04)
    k.white(); k.roof(-0.2, 13.5, 8.35, 0.35, 4.4, 5.0)
    // tower
    let x0 = 12.6f32; let x1 = 19.8f32; let c = 16.2f32; let top = 25.0f32
    k.c = s
    let bh = [lancet(c - 1.45, 0.72, 17.6, 20.4), lancet(c + 1.45, 0.72, 17.6, 20.4), lancet(c, 1.0, 0.0, 2.4), lancet(c, 0.8, 5.6, 8.0)]
    k.cut(STONE, rect(x0, 0.0, x1, top).view_of(), bh, 1.4, 1.2, 0.0)
    for i in 0..2 { let x = c - 1.45 + 2.9 * i.to_f32(); k.ink(0.030, 0.028, 0.035); k.quad(FLAT, v(x - 0.8, 17.5, 0.75), v(x + 0.8, 17.5, 0.75), v(x + 0.8, 21.8, 0.75), v(x - 0.8, 21.8, 0.75)); for j in 0..9 { let y = 17.75 + 0.42 * j.to_f32(); let hw = if y < 20.4 { 0.70f32 } else { 0.70 * (1.0 - c01((y - 20.4) / 1.4)) }; k.ink(0.20, 0.18, 0.165); k.st(FLAT, v(x - hw, y, 1.12), v(x + hw, y, 1.12), 0.16, 0.035); k.st(FLAT, v(x - hw, y - 0.09, 1.24), v(x + hw, y - 0.09, 1.24), 0.03, 0.05) }
        k.c = s; let l = lancet(x, 0.90, 20.3, 20.4); for j in 3..l.len() - 1 { k.st(STONE, v(l[j - 1].x, l[j - 1].y, 1.46), v(l[j].x, l[j].y, 1.46), 0.09, 0.11) }; k.bb(STONE, x - 0.95, 17.36, 1.3, x + 0.95, 17.6, 1.62, 0.03) }
    k.glazing(c, 0.8, 5.6, 8.0, 0.9, 9); k.c = s; k.bx(STONE, c - 0.05, 5.6, 0.9, c + 0.05, 8.7, 1.1)
    k.ink(0.17, 0.085, 0.04); k.quad(FLAT, v(c - 1.0, 0.0, 0.9), v(c + 1.0, 0.0, 0.9), v(c + 1.0, 4.2, 0.9), v(c - 1.0, 4.2, 0.9)); k.white(); k.sp(BULB, c, 4.55, 1.75, 0.16); k.ink(0.03, 0.03, 0.03); k.tb(IRON, v(c, 4.72, 1.75), v(c, 4.86, 1.75), 0.20, 0.05); k.ln(IRON, v(c, 4.85, 1.4), v(c, 4.85, 1.75), 0.03)
    k.c = s
    for i in 0..2 { let q = if i == 0 { x0 } else { x1 }; k.bb(STONE, q - 0.62, 0.0, 0.2, q + 0.62, 9.0, 2.2, 0.04); k.bb(STONE, q - 0.54, 8.9, 0.2, q + 0.54, 16.4, 1.95, 0.04); k.bb(STONE, q - 0.46, 16.3, 0.2, q + 0.46, 23.6, 1.75, 0.04); k.st(STONE, v(q, 9.0, 2.0), v(q, 9.5, 1.7), 0.56, 0.08); k.st(STONE, v(q, 16.4, 1.85), v(q, 16.9, 1.6), 0.48, 0.08) }
    for i in 0..4 { let y = [4.9f32, 10.6, 16.6, 23.4][i]; k.bb(STONE, x0 - 0.12, y, 1.2, x1 + 0.12, y + 0.28, 1.66, 0.04) }
    // the clock, lit from behind, four minutes slow
    let cy = 13.7f32
    k.bb(STONE, c - 2.0, cy - 2.0, 1.2, c + 2.0, cy + 2.0, 1.62, 0.06); k.ink(0.62, 0.42, 0.14); k.ring(IRON, c, cy, 1.66, 1.62, 0.10)
    k.ink(0.92, 0.80, 0.55); k.white(); k.tb(BULB, v(c, cy, 1.5), v(c, cy, 1.66), 1.58, 1.58)
    k.ink(0.03, 0.028, 0.03); for i in 0..12 { let a = PI * i.to_f32() / 6.0; let r0 = if i % 3 == 0 { 1.02f32 } else { 1.16 }; k.st(FLAT, v(c + r0 * sinf(a), cy + r0 * cosf(a), 1.70), v(c + 1.42 * sinf(a), cy + 1.42 * cosf(a), 1.70), if i % 3 == 0 { 0.085 } else { 0.05 }, 0.02) }
    k.ring(FLAT, c, cy, 1.69, 1.50, 0.022); k.st(FLAT, v(c - 0.15, cy - 0.14, 1.74), v(c + 0.62, cy + 0.62, 1.74), 0.07, 0.02); k.st(FLAT, v(c + 0.04, cy - 0.30, 1.76), v(c - 0.26, cy + 1.30, 1.76), 0.045, 0.02); k.tb(FLAT, v(c, cy, 1.7), v(c, cy, 1.8), 0.12, 0.10)
    // parapet, battlements, pinnacles, flagpole
    k.c = s; k.bb(STONE, x0 - 0.35, top - 0.5, -4.0, x1 + 0.35, top, 1.85, 0.05); k.bx(STONE, x0 - 0.25, top, 1.0, x1 + 0.25, top + 0.7, 1.7)
    for i in 0..6 { let x = x0 + 0.05 + 1.42 * i.to_f32(); k.bb(STONE, x - 0.42, top + 0.65, 1.0, x + 0.42, top + 1.55, 1.7, 0.04); k.bb(STONE, x - 0.47, top + 1.52, 0.95, x + 0.47, top + 1.66, 1.76, 0.03) }
    for i in 0..2 { let x = if i == 0 { x0 - 0.1 } else { x1 + 0.1 }; k.bb(STONE, x - 0.36, top, 0.9, x + 0.36, top + 2.3, 1.85, 0.04); k.turn(STONE, [pf(0.0, 0.0), pf(0.48, 0.0), pf(0.42, 0.14), pf(0.10, 2.2), pf(0.19, 2.34), pf(0.10, 2.48), pf(0.0, 2.66)], x, top + 2.25, 1.38, 4); for j in 0..3 { for d in 0..2 { let q = if d == 0 { -1.0f32 } else { 1.0 }; k.sp(STONE, x + q * (0.34 - 0.085 * j.to_f32()), top + 2.75 + 0.55 * j.to_f32(), 1.4, 0.10) } } }
    k.white(); k.turn(SLATE, [pf(3.1, 0.0), pf(3.0, 0.1), pf(1.7, 3.6), pf(0.12, 9.6), pf(0.0, 9.8)], c, top + 0.5, -1.0, 8)
    k.ink(0.62, 0.42, 0.14); k.ln(IRON, v(c, top + 10.0, -1.0), v(c, top + 11.7, -1.0), 0.045); k.sp(IRON, c, top + 10.55, -1.0, 0.16); k.cut(IRON, [px(c - 0.72, top + 11.5), px(c - 0.42, top + 11.28), px(c + 0.14, top + 11.22), px(c + 0.52, top + 11.42), px(c + 0.80, top + 11.90), px(c + 0.42, top + 11.74), px(c + 0.10, top + 11.52), px(c - 0.32, top + 11.62), px(c - 0.50, top + 11.78)], [], -0.95, 0.06, 0.01)
}
priv fn card_chimney(mut k: Kit) {
    k.ink(0.80, 0.72, 0.72)
    k.bb(BRICK, -2.3, 0.0, -2.3, 2.3, 4.6, 2.3, 0.05); k.ink(0.90, 0.86, 0.80); k.bb(STONE, -2.5, 4.5, -2.5, 2.5, 4.95, 2.5, 0.06); k.bb(STONE, -2.5, 0.0, -2.5, 2.5, 0.7, 2.5, 0.06)
    k.ink(0.80, 0.72, 0.72)
    let m = 24u64
    for i in 0..m {
        let a = i.to_f32() / m.to_f32(); let b = (i.to_f32() + 1.0) / m.to_f32()
        // twelve-sided shaft, tapering, blacker as it climbs
        let y0 = 4.9 + 34.0 * a; let y1 = 4.9 + 34.0 * b
        let q = 1.0 - 0.50 * a * a; k.ink(0.86 * q, 0.76 * q, 0.76 * q)
        for s in 0..12 { let t0 = PI * s.to_f32() / 6.0; let t1 = PI * (s.to_f32() + 1.0) / 6.0; let r0 = 1.95 - 0.75 * a; let r1 = 1.95 - 0.75 * b; if cosf((t0 + t1) * 0.5) > -0.2 { let st = k.m[BRICK].positions.len(); let u0 = s.to_f32() * 1.02 * 0.4166; k.m[BRICK].push_quad([v(r0 * sinf(t0), y0, r0 * cosf(t0)), v(r0 * sinf(t1), y0, r0 * cosf(t1)), v(r1 * sinf(t1), y1, r1 * cosf(t1)), v(r1 * sinf(t0), y1, r1 * cosf(t0))], bloodshot.UV3D { u: u0, v: y0 * 0.4166 }, bloodshot.UV3D { u: u0 + 1.0 * 0.4166, v: y1 * 0.4166 }); k.done(BRICK, st) } }
        if i % 4 == 3 { k.ink(0.055, 0.05, 0.05); k.turn(IRON, [pf(1.96 - 0.75 * b, 0.0), pf(2.02 - 0.75 * b, 0.0), pf(2.02 - 0.75 * b, 0.16), pf(1.96 - 0.75 * b, 0.16)], 0.0, y1 - 0.2, 0.0, 12) }
    }
    k.ink(0.52, 0.46, 0.44); k.turn(STONE, [pf(1.15, 0.0), pf(1.30, 0.1), pf(1.34, 0.7), pf(1.62, 1.2), pf(1.70, 1.5), pf(1.70, 1.85), pf(1.46, 2.05), pf(1.40, 2.7), pf(1.52, 2.8), pf(1.52, 3.05), pf(1.10, 3.1), pf(1.05, 2.0), pf(0.0, 2.0)], 0.0, 38.3, 0.0, 12)
    // steeplejack's ladder and a rod for the lightning
    k.ink(0.05, 0.05, 0.055); for i in 0..2 { let o = 0.34 + 0.34 * i.to_f32(); k.ln(IRON, v(o, 5.0, 1.98), v(o, 38.6, 1.40), 0.025) }; for i in 0..80 { let a = i.to_f32() / 80.0; k.ln(IRON, v(0.34, 5.2 + 33.4 * a, 1.99 - 0.58 * a), v(0.68, 5.2 + 33.4 * a, 1.99 - 0.58 * a), 0.014) }
    k.ln(IRON, v(-0.9, 40.8, 0.9), v(-0.9, 43.2, 0.9), 0.028); k.cb(IRON, v(-0.9, 40.8, 1.1), v(-1.1, 5.0, 1.8), 0.0, 0.018)
}
priv fn card_mill(mut k: Kit) {
    let w = 34.0f32; let b = v(0.82, 0.74, 0.74)
    let hs = Vec.with_capacity<Vec<bloodshot.Point2>>(64)
    for f in 0..5 { for i in 0..12 { let x = 1.7 + 2.78 * i.to_f32(); let y = 1.4 + 3.5 * f.to_f32(); hs.push([px(x - 0.80, y), px(x + 0.80, y), px(x + 0.80, y + 1.75), px(x + 0.42, y + 1.96), px(x, y + 2.02), px(x - 0.42, y + 1.96), px(x - 0.80, y + 1.75)]) } }
    k.c = b; k.cut(BRICK, rect(0.0, 0.0, w, 18.6).view_of(), hs.view_of(), 0.0, 0.5, 0.0)
    for f in 0..5 { for i in 0..12 {
        let x = 1.7 + 2.78 * i.to_f32(); let y = 1.4 + 3.5 * f.to_f32(); let on = rnd(f * 41 + i * 7) > 0.42 && f < 4 || f == 2
        if on { k.white(); let c = 0.05 + 0.9 * rnd(i + f * 5); k.pic(SHOP, x - 0.82, y, x + 0.82, y + 2.05, -0.24, 2.0 + 2.0 * c, 8.0 + 0.2, 8.0, 12.0, false) } else { k.ink(0.80, 0.85, 1.0); k.quad(GLASS, v(x - 0.82, y, -0.24), v(x + 0.82, y, -0.24), v(x + 0.82, y + 2.05, -0.24), v(x - 0.82, y + 2.05, -0.24)) }
        k.ink(0.09, 0.115, 0.105); for j in 1..4 { let q = x - 0.8 + 0.4 * j.to_f32(); k.bx(IRON, q - 0.022, y, -0.22, q + 0.022, y + 2.0, -0.16) }; for j in 1..4 { let q = y + 0.5 * j.to_f32(); k.bx(IRON, x - 0.8, q - 0.022, -0.22, x + 0.8, q + 0.022, -0.16) }
        k.ink(0.90, 0.86, 0.80); k.bb(STONE, x - 0.95, y - 0.20, -0.2, x + 0.95, y, 0.12, 0.03)
    } }
    for i in 0..13 { let x = 0.31 + 2.78 * i.to_f32(); k.c = b; k.bx(BRICK, x - 0.28, 0.0, -0.1, x + 0.28, 18.2, 0.26) }
    k.ink(0.90, 0.86, 0.80); k.bb(STONE, -0.2, 18.1, -0.2, w + 0.2, 18.75, 0.5, 0.05); k.ink(0.8, 0.72, 0.72); k.bx(BRICK, 0.0, 18.7, -0.4, w, 19.8, 0.15); k.ink(0.90, 0.86, 0.80); k.bb(STONE, -0.15, 19.75, -0.5, w + 0.15, 20.0, 0.3, 0.04)
    // north lights along the top
    for i in 0..8 { let x = 1.0 + 4.1 * i.to_f32(); k.ink(0.9, 0.9, 0.95); k.cut(SLATE, [px(x, 19.9), px(x + 3.6, 19.9), px(x + 1.1, 21.7)], [], -1.0, 0.3, 0.0); if i % 3 != 1 { k.white(); k.pic(LIT, x + 0.95, 20.1, x + 1.3, 21.2, -0.99, 1.0, 0.0, 8.0, 4.0, false) } }
    // hoist tower with the name on it
    k.c = b; k.bx(BRICK, 13.2, 0.0, -0.2, 20.4, 25.6, 0.9); k.ink(0.90, 0.86, 0.80); k.bb(STONE, 12.9, 25.4, -0.3, 20.7, 26.0, 1.2, 0.05); k.white(); k.pic(SIGN, 13.5, 21.7, 20.1, 23.2, 0.92, 0.0, 5.0, 2.0, 16.0, false)
    for f in 0..5 { let y = 1.6 + 3.9 * f.to_f32(); for i in 0..2 { let x = 15.1 + 3.4 * i.to_f32(); k.white(); if (f + i) % 2 == 0 { k.pic(LIT, x - 0.7, y, x + 0.7, y + 2.2, 0.91, if f == 1 { 1.0 } else { 2.0 }, 0.0, 4.0, 2.0, false) } else { k.ink(0.8, 0.85, 1.0); k.quad(GLASS, v(x - 0.7, y, 0.91), v(x + 0.7, y, 0.91), v(x + 0.7, y + 2.2, 0.91), v(x - 0.7, y + 2.2, 0.91)) }; k.ink(0.09, 0.115, 0.105); k.bx(IRON, x - 0.03, y, 0.9, x + 0.03, y + 2.2, 0.97); k.bx(IRON, x - 0.7, y + 1.1, 0.9, x + 0.7, y + 1.16, 0.97); k.ink(0.90, 0.86, 0.80); k.bb(STONE, x - 0.85, y - 0.2, 0.8, x + 0.85, y, 1.05, 0.03); k.bb(STONE, x - 0.85, y + 2.2, 0.8, x + 0.85, y + 2.5, 1.0, 0.03) } }
    k.ink(0.06, 0.055, 0.05); k.turn(IRON, [pf(1.5, 0.0), pf(1.5, 2.2), pf(0.0, 2.9)], 16.8, 25.9, -1.0, 20)
}
priv fn card_gas(mut k: Kit) {
    let r = 12.0f32; let n = 16u64; let ir = v(0.075, 0.095, 0.098)
    // the holder, half full
    k.ink(0.15, 0.125, 0.115); k.turn(FLAT, [pf(11.1, 0.0), pf(11.1, 9.4), pf(10.9, 9.7), pf(7.0, 10.6), pf(0.0, 11.1)], 0.0, 0.0, 0.0, 64)
    k.ink(0.19, 0.15, 0.13); for i in 0..5 { let y = 1.9 * i.to_f32() + 0.6; k.turn(FLAT, [pf(11.1, y), pf(11.17, y), pf(11.17, y + 0.12), pf(11.1, y + 0.12)], 0.0, 0.0, 0.0, 64) }
    for i in 0..40 { let a = PI * i.to_f32() / 20.0; if cosf(a) > 0.0 { k.ink(0.12, 0.085, 0.07); k.bx(FLAT, 11.12 * sinf(a) - 0.05, 0.0, 11.12 * cosf(a) - 0.05, 11.12 * sinf(a) + 0.05, 9.4, 11.12 * cosf(a) + 0.05) } }
    for i in 0..n {
        let a = 2.0 * PI * (i.to_f32() + 0.5) / n.to_f32(); let b = 2.0 * PI * (i.to_f32() + 1.5) / n.to_f32()
        let x = r * sinf(a); let z = r * cosf(a); let x2 = r * sinf(b); let z2 = r * cosf(b)
        k.c = if z < 0.0 { ir.mul(1.35) } else { ir }
        k.tb(IRON, v(x, 0.0, z), v(x, 20.6, z), 0.34, 0.24); k.tb(IRON, v(x, 0.0, z), v(x, 0.7, z), 0.55, 0.45)
        for t in 0..3 { let y = 7.0 + 6.8 * t.to_f32(); k.tb(IRON, v(x, y - 0.42, z), v(x, y - 0.12, z), 0.27, 0.48); k.st(IRON, v(x, y, z), v(x2, y, z2), 0.10, 0.12); k.st(IRON, v(x, y - 0.95, z), v(x2, y - 0.95, z2), 0.08, 0.08); for j in 0..6 { let q0 = j.to_f32() / 6.0; let q1 = (j.to_f32() + 1.0) / 6.0; let p0 = v(mixf(x, x2, q0), y - (if j % 2 == 0 { 0.0f32 } else { 0.95 }), mixf(z, z2, q0)); let p1 = v(mixf(x, x2, q1), y - (if j % 2 == 0 { 0.95f32 } else { 0.0 }), mixf(z, z2, q1)); k.ln(IRON, p0, p1, 0.045) } }
        for t in 0..2 { let y = 0.6 + 6.8 * t.to_f32() + 0.2; k.ln(IRON, v(x, y, z), v(x2, y + 5.6, z2), 0.035); k.ln(IRON, v(x2, y, z2), v(x, y + 5.6, z), 0.035) }
        k.sp(IRON, x, 20.95, z, 0.34); k.ln(IRON, v(x, 20.6, z), v(x, 21.7, z), 0.05)
    }
    k.white(); k.sp(BULB, r * sinf(0.2), 21.3, r, 0.22); k.sp(BULB, 0.0 - r * 0.92, 21.3, 2.0, 0.20)
    k.ink(0.80, 0.74, 0.74); k.bx(BRICK, -13.5, 0.0, 12.6, 13.5, 1.7, 13.0); k.ink(0.9, 0.86, 0.8); k.bb(STONE, -13.6, 1.65, 12.5, 13.6, 1.9, 13.1, 0.04)
}
priv fn card_roofs(mut k: Kit) {
    // backs and tops of houses, stepped like the street they climb
    let xs: [f32; 9] = [0.0, 4.6, 9.4, 13.8, 18.8, 23.2, 28.2, 32.6, 37.0]; let ys: [f32; 8] = [4.2, 4.6, 5.6, 5.2, 4.4, 4.9, 6.0, 5.0]
    for i in 0..8 {
        let a = xs[i]; let b = xs[i + 1]; let y = ys[i]; let q = 0.72 + 0.34 * rnd(i + 60)
        let hs = Vec.with_capacity<Vec<bloodshot.Point2>>(3)
        for j in 0..2 { let x = mixf(a, b, 0.28 + 0.44 * j.to_f32()); hs.push(rect(x - 0.45, y - 1.75, x + 0.45, y - 0.45)) }
        k.ink(q, q * 0.92, q * 0.90); k.wall(BRICK, a, -0.5, b, y, 0.0, hs.view_of())
        for j in 0..2 { let x = mixf(a, b, 0.28 + 0.44 * j.to_f32()); let on = rnd(i * 9 + j * 5 + 2); k.window(x, y - 1.75, 0.90, 1.30, 0.0, if on > 0.45 { (on * 97.0).to_i64() % 16 } else { -1 }, 2, CREAM); k.lintel(x, y - 0.45, 0.9, 0.0, i % 2 == 0) }
        k.white(); if i % 3 == 2 { k.ink(1.0, 1.0, 1.0); k.cut(BRICK, [px(a, y), px(b, y), px((a + b) * 0.5, y + 2.9)], [], 0.0, 0.3, 0.0); k.ink(0.55, 0.50, 0.44); k.st(PAINT, v(a - 0.2, y - 0.1, 0.05), v((a + b) * 0.5, y + 3.05, 0.05), 0.12, 0.13); k.st(PAINT, v(b + 0.2, y - 0.1, 0.05), v((a + b) * 0.5, y + 3.05, 0.05), 0.12, 0.13); k.window((a + b) * 0.5, y + 0.5, 0.7, 1.0, 0.0, 6, 2, CREAM) } else { k.roof(a, b, y, 0.15, 2.3 + 0.5 * rnd(i + 4), 3.0) }
        k.ink(0.88, 0.82, 0.80); k.stack(b - 0.1, y + 1.3, -1.6, 1.0 + 0.5 * rnd(i + 8), 2.2 + 0.5 * rnd(i + 5), 2 + i % 4, 40 + i)
        if i % 2 == 0 { k.aerial(b + 0.2, y + 3.4, -1.6, 1.3, 0.9, 0.12 * (rnd(i + 70) - 0.5)) }
    }
    // Monday's washing, still out
    for w in 0..2 {
        let a = if w == 0 { v(5.2, 3.4, 1.4) } else { v(24.0, 3.8, 1.4) }; let b = if w == 0 { v(12.6, 3.9, 1.4) } else { v(32.0, 3.5, 1.4) }
        k.ink(0.35, 0.33, 0.30); k.cb(FLAT, a, b, 0.42, 0.014); k.ink(0.10, 0.09, 0.08); k.ln(IRON, v(a.x, -0.5, 1.4), v(a.x, a.y + 0.2, 1.4), 0.05); k.ln(IRON, v(b.x, -0.5, 1.4), v(b.x, b.y + 0.2, 1.4), 0.05)
        for i in 0..8 {
            let t = (i.to_f32() + 0.7) / 8.7; let p = a.lerp(b, t); let y = p.y - 4.0 * 0.42 * t * (1.0 - t); let h = 0.5 + 0.65 * rnd(i * 3 + w * 31); let hw = 0.24 + 0.16 * rnd(i * 5 + w); let c = (i + w * 3) % 6
            k.c = if c == 0 { v(0.78, 0.74, 0.66) } else if c == 1 { v(0.42, 0.08, 0.06) } else if c == 2 { v(0.80, 0.77, 0.70) } else if c == 3 { v(0.12, 0.22, 0.36) } else if c == 4 { v(0.62, 0.52, 0.30) } else { v(0.20, 0.30, 0.22) }
            let me = bloodshot.Mesh3D {}
            for r in 0..7 { for q in 0..7 { let u = q.to_f32() / 6.0; let d = r.to_f32() / 6.0; me.vertex(v(p.x - hw + 2.0 * hw * u + 0.10 * d * d, y - h * d - 0.02, 1.4 + 0.06 * sinf(u * 9.0 + d * 4.0 + i.to_f32()) * d), v(0.35 * cosf(u * 9.0 + d * 4.0 + i.to_f32()), 0.0, 1.0).unit(), u * 0.3, 1.0 - d * 0.3) } }
            for r in 0..6 { for q in 0..6 { let e = r * 7 + q; me.triangle(e, e + 7, e + 8); me.triangle(e, e + 8, e + 1) } }
            let s = k.m[CLOTH].positions.len(); k.m[CLOTH].push_mesh(me, bloodshot.Transform3D {}); k.done(CLOTH, s)
        }
    }
    k.ink(0.80, 0.74, 0.74); k.bx(BRICK, 0.0, -0.5, 1.8, 37.0, 1.1, 2.0); k.ink(0.9, 0.86, 0.8); k.bb(STONE, 0.0, 1.05, 1.7, 37.0, 1.2, 2.1, 0.03)
}
