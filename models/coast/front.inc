
// ------------------------------------------------------------------ the front: huts, cottage, shelter
priv fn planks(mut k: Kit, i: u64, x0: f32, x1: f32, y0: f32, z: f32, w: f32, top: (f32) -> f32, c0: bloodshot.V3, c1: bloodshot.V3, salt: u64) {
    let n = mx(1.0, std.f32.round((x1 - x0) / w)).to_u64(); let s = (x1 - x0) / n.to_f32()
    for j in 0..n {
        let a = x0 + j.to_f32() * s; let b = a + s; let g = 0.86 + 0.26 * rnd(salt * 31 + j)
        k.inkv((if j % 2 == 0 { c0 } else { c1 }).mul(g))
        let e = 0.012f32; let dz = 0.014 * sr(salt * 17 + j)
        let ya = top(a); let yb = top(b)
        k.cut(i, [q2(a + e, y0 + 0.02 * rnd(salt + j)), q2(b - e, y0 + 0.02 * rnd(salt + j)), q2(b - e, yb), q2(a + e, ya)], [], z + dz, 0.07, 0.012)
    }
}
priv fn hut(mut k: Kit, x: f32, i: u64, c0: bloodshot.V3, c1: bloodshot.V3, trim: bloodshot.V3, tall: f32) {
    let w = 0.98f32; let base = 0.42f32; let wall = base + 1.95 * tall; let ridge = wall + 0.86 * tall
    let slope = (ridge - wall) / w
    let white = v(0.66, 0.65, 0.60)
    // piers and floor
    k.ink(0.19, 0.17, 0.14)
    for dx in [-0.8f32, 0.0, 0.8] { k.bb(SOLID, x + dx - 0.09, -0.15, 0.7, x + dx + 0.09, base, 0.9, 0.02); k.bb(SOLID, x + dx - 0.09, -0.15, -0.9, x + dx + 0.09, base, -0.7, 0.02) }
    k.ink(0.30, 0.25, 0.19); k.bb(SOLID, x - w - 0.08, base - 0.13, -1.1, x + w + 0.08, base, 1.42, 0.02)
    // dark inside and side walls
    k.ink(0.035, 0.035, 0.045); k.bx(SOLID, x - w + 0.05, base, -1.0, x + w - 0.05, wall, 0.86)
    planks(mut k, SOLID, x - w, x + w, base, 1.0, 0.163, |q| wall + slope * (w - ab(q - x)) - 0.02, c0, c1, i * 41 + 3)
    // doors
    let open = i == 4
    let dw = 0.46f32; let dh = base + 1.62 * tall
    if !open {
        planks(mut k, SOLID, x - dw, x - 0.01, base + 0.04, 1.06, 0.115, |_q| dh, trim.mul(0.92), trim.mul(1.02), i * 53 + 9)
        planks(mut k, SOLID, x + 0.01, x + dw, base + 0.04, 1.06, 0.115, |_q| dh, trim.mul(0.98), trim.mul(0.90), i * 59 + 9)
        k.inkv(trim.mul(0.86))
        for y in [base + 0.28, dh - 0.24] { k.bb(SOLID, x - dw + 0.03, y - 0.05, 1.05, x - 0.03, y + 0.05, 1.10, 0.012); k.bb(SOLID, x + 0.03, y - 0.05, 1.05, x + dw - 0.03, y + 0.05, 1.10, 0.012) }
        k.st(SOLID, v(x - dw + 0.06, base + 0.32, 1.075), v(x - 0.06, dh - 0.28, 1.075), 0.045, 0.02); k.st(SOLID, v(x + dw - 0.06, base + 0.32, 1.075), v(x + 0.06, dh - 0.28, 1.075), 0.045, 0.02)
        k.ink(0.10, 0.085, 0.07); k.bb(METAL, x - 0.09, base + 0.86, 1.09, x + 0.09, base + 0.91, 1.12, 0.008); k.bb(METAL, x - 0.035, base + 0.74, 1.10, x + 0.035, base + 0.85, 1.14, 0.01)
    } else {
        // somebody is still in: a lamp on a hook, a folded chair, the door hooked back
        k.ink(0.075, 0.055, 0.04); k.bx(SOLID, x - dw, base, 0.90, x + dw, dh, 1.02)
        k.ink(0.95, 0.60, 0.24); k.el(LIT, x + 0.10, base + 1.28, 1.08, 0.085, 0.11, 0.06)
        k.ink(0.10, 0.08, 0.06); k.ln(METAL, v(x + 0.10, base + 1.40, 1.08), v(x + 0.10, dh, 1.08), 0.012)
        k.ink(0.44, 0.24, 0.08); k.bx(LIT, x - dw + 0.05, base + 0.62, 1.02, x + dw - 0.05, base + 1.16, 1.03)
        k.at(x + dw + 0.02, 0.0, 1.05, -0.95); planks(mut k, SOLID, 0.0, 0.46, base + 0.04, 0.03, 0.115, |_q| dh, trim, trim.mul(0.92), 877u64); k.home()
    }
    // frame, corners, barge boards
    k.inkv(white)
    k.bb(SOLID, x - dw - 0.09, base, 1.0, x - dw, dh + 0.09, 1.09, 0.012); k.bb(SOLID, x + dw, base, 1.0, x + dw + 0.09, dh + 0.09, 1.09, 0.012); k.bb(SOLID, x - dw - 0.09, dh, 1.0, x + dw + 0.09, dh + 0.09, 1.10, 0.012)
    k.bb(SOLID, x - w - 0.03, base, 0.95, x - w + 0.08, wall, 1.07, 0.012); k.bb(SOLID, x + w - 0.08, base, 0.95, x + w + 0.03, wall, 1.07, 0.012)
    let o = 0.20f32
    for s in [-1.0f32, 1.0] {
        let a = v(x + s * (w + o), wall - slope * o + 0.03, 1.26); let b = v(x, ridge + 0.03, 1.26)
        k.inkv(white); k.st(SOLID, a, b, 0.035, 0.105)
        // scallops under the barge board
        for j in 0..9u64 { let t = (j.to_f32() + 0.5) / 9.0; let p = a.lerp(b, t); k.el(SOLID, p.x, p.y - 0.125, 1.25, 0.062, 0.062, 0.02) }
        // roofing felt in strips
        k.ink(0.105, 0.115, 0.135)
        k.quad(SOLID, v(x, ridge + 0.11, 1.30), v(x, ridge + 0.11, -1.2), v(x + s * (w + o + 0.04), wall - slope * o + 0.09, -1.2), v(x + s * (w + o + 0.04), wall - slope * o + 0.09, 1.30))
        k.st(SOLID, v(x + s * (w + o + 0.04), wall - slope * o + 0.10, 1.24), v(x, ridge + 0.125, 1.24), 0.05, 0.03)
    }
    k.inkv(white); k.tb(SOLID, v(x, ridge - 0.02, 1.26), v(x, ridge + 0.34, 1.26), 0.035, 0.012); k.el(SOLID, x, ridge + 0.36, 1.26, 0.05, 0.05, 0.05)
    // a small round light or a number plate
    if i % 3 == 0 { k.ink(0.04, 0.06, 0.085); k.el(GLASS, x, wall + 0.24, 1.02, 0.15, 0.15, 0.03); k.inkv(white); k.ring(SOLID, x, wall + 0.24, 1.04, 0.16, 0.025); k.bx(SOLID, x - 0.15, wall + 0.23, 1.03, x + 0.15, wall + 0.25, 1.06); k.bx(SOLID, x - 0.01, wall + 0.09, 1.03, x + 0.01, wall + 0.39, 1.06) }
    else { k.inkv(white); k.bb(SOLID, x - 0.13, wall + 0.14, 1.0, x + 0.13, wall + 0.34, 1.05, 0.02); k.inkv(trim.mul(0.5)); k.bx(SOLID, x - 0.02 + 0.03 * sr(i), wall + 0.18, 1.045, x + 0.02 + 0.03 * sr(i), wall + 0.30, 1.056) }
    // steps
    k.ink(0.31, 0.26, 0.20)
    k.bb(SOLID, x - 0.42, 0.17, 1.42, x + 0.42, 0.24, 1.72, 0.015); k.bb(SOLID, x - 0.42, -0.02, 1.70, x + 0.42, 0.05, 1.98, 0.015)
    k.st(SOLID, v(x - 0.40, -0.1, 1.9), v(x - 0.40, base - 0.05, 1.42), 0.03, 0.05); k.st(SOLID, v(x + 0.40, -0.1, 1.9), v(x + 0.40, base - 0.05, 1.42), 0.03, 0.05)
}
priv fn deckchair(mut k: Kit, x: f32, y: f32, z: f32, a: bloodshot.V3) {
    k.ink(0.34, 0.24, 0.13)
    for s in [0.0f32, 0.52] { k.st(SOLID, v(x + s, y, z + 0.2), v(x + s - 0.10, y + 0.98, z - 0.35), 0.02, 0.02); k.st(SOLID, v(x + s + 0.02, y, z - 0.4), v(x + s, y + 0.55, z + 0.35), 0.02, 0.02) }
    for j in 0..6u64 { let u = x + j.to_f32() * 0.087; k.inkv(if j % 2 == 0 { a } else { v(0.66, 0.63, 0.55) }); k.quad(CLOTH, v(u, y + 0.34, z + 0.28), v(u + 0.087, y + 0.34, z + 0.28), v(u - 0.01, y + 0.94, z - 0.30), v(u - 0.097, y + 0.94, z - 0.30)) }
    k.ink(0.34, 0.24, 0.13); k.ln(SOLID, v(x - 0.1, y + 0.95, z - 0.32), v(x + 0.44, y + 0.95, z - 0.32), 0.022)
}
priv fn huts(mut k: Kit) {
    let a: [bloodshot.V3; 7] = [v(0.20, 0.35, 0.42), v(0.62, 0.30, 0.22), v(0.66, 0.52, 0.20), v(0.30, 0.44, 0.34), v(0.60, 0.57, 0.50), v(0.34, 0.27, 0.42), v(0.10, 0.17, 0.27)]
    let b: [bloodshot.V3; 7] = [v(0.60, 0.60, 0.56), v(0.62, 0.32, 0.24), v(0.62, 0.55, 0.36), v(0.34, 0.48, 0.38), v(0.48, 0.12, 0.09), v(0.58, 0.55, 0.56), v(0.13, 0.20, 0.30)]
    let t: [bloodshot.V3; 7] = [v(0.52, 0.13, 0.08), v(0.62, 0.56, 0.44), v(0.10, 0.26, 0.29), v(0.62, 0.60, 0.52), v(0.40, 0.09, 0.07), v(0.20, 0.13, 0.26), v(0.62, 0.42, 0.12)]
    for i in 0..7u64 { hut(mut k, -7.35 + 2.45 * i.to_f32(), i, a[i], b[i], t[i], 1.0 + 0.055 * sr(i + 11)) }
    // the boards they stand on
    for j in 0..46u64 { let x = -8.75 + 0.38 * j.to_f32(); let g = 0.8 + 0.4 * rnd(j + 400); k.ink(0.25 * g, 0.215 * g, 0.17 * g); k.bb(SOLID, x, -0.22 - 0.03 * rnd(j + 440), -1.0, x + 0.355, -0.02, 2.3, 0.015) }
    deckchair(mut k, 0.55, 0.0, 2.0, v(0.42, 0.10, 0.07)); deckchair(mut k, 4.95, 0.0, 2.05, v(0.07, 0.20, 0.30))
    // bunting that nobody took down
    for i in 0..6u64 {
        let x = -7.35 + 2.45 * i.to_f32(); let p0 = v(x, 3.30, 1.36); let p1 = v(x + 2.45, 3.28, 1.36)
        k.ink(0.5, 0.47, 0.40); k.cb(SOLID, p0, p1, 0.34, 0.012)
        for j in 0..8u64 { let u = (j.to_f32() + 0.5) / 8.0; let p = p0.lerp(p1, u).sub(v(0.0, 0.34 * 4.0 * u * (1.0 - u), 0.0)); k.inkv(if j % 3 == 0 { v(0.55, 0.14, 0.09) } else if j % 3 == 1 { v(0.62, 0.55, 0.36) } else { v(0.12, 0.28, 0.36) }); let l = 0.05 * sr(i * 9 + j) + 0.05; let q = k.m[CLOTH].positions.len(); k.m[CLOTH].vertex(p.add(v(-0.085, 0.0, 0.0)), v(0.0, 0.0, 1.0), 0.0, 1.0); k.m[CLOTH].vertex(p.add(v(l, -0.21, 0.05)), v(0.2, 0.0, 0.98), 0.5, 0.0); k.m[CLOTH].vertex(p.add(v(0.085, 0.0, 0.0)), v(0.0, 0.0, 1.0), 1.0, 1.0); k.m[CLOTH].triangle(q, q + 1, q + 2); k.done(CLOTH, q) }
    }
}
/// A window with a frame, bars and, when somebody is home, the light on.
priv fn pane(mut k: Kit, x: f32, y: f32, z: f32, w: f32, h: f32, nx: u64, ny: u64, lit: bool, frame: bloodshot.V3) {
    if lit {
        for a in 0..nx { for b in 0..ny { let g = 0.72 + 0.4 * rnd(a * 7 + b * 13 + 5); let x0 = x - w * 0.5 + w * a.to_f32() / nx.to_f32(); let y0 = y + h * b.to_f32() / ny.to_f32(); k.ink(0.95 * g, 0.60 * g, 0.23 * g); k.bx(LIT, x0, y0, z - 0.06, x0 + w / nx.to_f32(), y0 + h / ny.to_f32(), z - 0.02) } }
    } else { k.ink(0.055, 0.075, 0.10); k.bx(GLASS, x - w * 0.5, y, z - 0.06, x + w * 0.5, y + h, z - 0.02) }
    k.inkv(frame); let f = 0.045f32
    k.bb(SOLID, x - w * 0.5 - f, y - f, z - 0.05, x - w * 0.5, y + h + f, z + 0.03, 0.01); k.bb(SOLID, x + w * 0.5, y - f, z - 0.05, x + w * 0.5 + f, y + h + f, z + 0.03, 0.01)
    k.bb(SOLID, x - w * 0.5 - f, y + h, z - 0.05, x + w * 0.5 + f, y + h + f, z + 0.03, 0.01); k.bb(SOLID, x - w * 0.5 - f * 2.0, y - f * 1.5, z - 0.05, x + w * 0.5 + f * 2.0, y, z + 0.10, 0.01)
    for a in 1..nx { let u = x - w * 0.5 + w * a.to_f32() / nx.to_f32(); k.bx(SOLID, u - 0.014, y, z - 0.03, u + 0.014, y + h, z + 0.012) }
    for b in 1..ny { let u = y + h * b.to_f32() / ny.to_f32(); let t = if b * 2 == ny { 0.026f32 } else { 0.014 }; k.bx(SOLID, x - w * 0.5, u - t, z - 0.03, x + w * 0.5, u + t, z + 0.015) }
}
/// Slates laid in courses on a slope that leans back from the eye.
priv fn slates(mut k: Kit, x0: f32, x1: f32, y0: f32, y1: f32, z0: f32, z1: f32, w: f32, rows: u64, c: bloodshot.V3, salt: u64, trim: f32) {
    for r in 0..rows {
        let t0 = r.to_f32() / rows.to_f32(); let t1 = (r.to_f32() + 1.35) / rows.to_f32()
        let ya = mixf(y0, y1, t0); let yb = mixf(y0, y1, mn(1.0, t1)); let za = mixf(z0, z1, t0); let zb = mixf(z0, z1, mn(1.0, t1))
        let a0 = x0 + trim * t0; let a1 = x1 - trim * t0
        let n = mx(1.0, std.f32.round((a1 - a0) / w)).to_u64(); let s = (a1 - a0) / n.to_f32(); let off = if r % 2 == 0 { 0.0f32 } else { 0.5 * s }
        for j in 0..(n + 1) {
            let a = mx(a0, a0 + j.to_f32() * s - off); let b = mn(a1, a0 + (j.to_f32() + 1.0) * s - off); if b - a < 0.02 { continue }
            let q = salt * 997 + r * 131 + j; let g = 0.72 + 0.56 * rnd(q); let up = 0.022 + 0.018 * rnd(q + 5000)
            k.inkv(v(c.x * g * (1.0 + 0.16 * sr(q + 9)), c.y * g, c.z * g)); let dy = 0.012 * sr(q + 77)
            k.st(SOLID, v((a + b) * 0.5, ya + dy, za + up), v((a + b) * 0.5, yb + dy, zb + up * 0.4), (b - a) * 0.5 - 0.004, 0.010)
        }
    }
    k.inkv(c.mul(0.5)); k.quad(SOLID, v(x0, y0, z0 - 0.01), v(x1, y0, z0 - 0.01), v(x1 - trim, y1, z1 - 0.01), v(x0 + trim, y1, z1 - 0.01))
}
priv fn cottage(mut k: Kit) {
    let wash = v(0.68, 0.67, 0.62); let white = v(0.66, 0.65, 0.60); let slate = v(0.125, 0.14, 0.175)
    // long low main house, lean-to, watch tower room
    k.vary = 0.13
    k.inkv(wash); k.bb(SOLID, -5.6, -0.2, -3.0, 2.4, 2.75, 2.0, 0.05)
    // rubble plinth and damp
    for j in 0..34u64 { let x = -5.75 + 0.245 * j.to_f32(); let g = 0.7 + 0.5 * rnd(j + 21); k.ink(0.24 * g, 0.24 * g, 0.235 * g); k.bb(SOLID, x, -0.3, 1.9, x + 0.235, 0.20 + 0.14 * rnd(j + 61), 2.06 + 0.03 * rnd(j + 91), 0.03) }
    // roof
    slates(mut k, -5.95, 2.6, 2.62, 5.15, 2.42, -0.5, 0.30, 15u64, slate, 1u64, 0.0)
    k.ink(0.30, 0.12, 0.075); for j in 0..19u64 { k.tb(SOLID, v(-5.95 + 0.45 * j.to_f32(), 5.17, -0.5), v(-5.52 + 0.45 * j.to_f32(), 5.17, -0.5), 0.085, 0.10) }
    k.ink(0.06, 0.065, 0.075); k.tb(METAL, v(-5.95, 2.56, 2.50), v(2.6, 2.56, 2.50), 0.06, 0.06); k.tb(METAL, v(-5.45, 2.52, 2.12), v(-5.45, 0.0, 2.12), 0.045, 0.045)
    // gable ends seen as thin coped edges
    k.inkv(wash.mul(0.9)); k.st(SOLID, v(-5.98, 2.62, 2.45), v(-5.98, 5.22, -0.5), 0.09, 0.06)
    // chimneys
    for q in [(-5.35f32, 0.0f32), (-0.6, 0.2)] {
        k.inkv(wash.mul(0.92)); k.bb(SOLID, q.0 - 0.42, 4.6, -1.0, q.0 + 0.42, 6.25, -0.1, 0.03); k.ink(0.36, 0.34, 0.30); k.bb(SOLID, q.0 - 0.50, 6.2, -1.08, q.0 + 0.50, 6.36, -0.02, 0.03)
        k.ink(0.40, 0.17, 0.09); for s in [-0.2f32, 0.2] { k.tb(SOLID, v(q.0 + s, 6.34, -0.5), v(q.0 + s, 6.82, -0.5), 0.13, 0.105); k.ring(SOLID, q.0 + s, 6.8, -0.4, 0.08, 0.025) }
    }
    // the watch room: a square tower with a glazed top
    k.inkv(wash.mul(0.98)); k.bb(SOLID, 2.3, -0.2, -2.2, 5.5, 4.55, 2.35, 0.05)
    k.ink(0.40, 0.38, 0.34); k.bb(SOLID, 2.18, 4.45, -2.3, 5.62, 4.62, 2.48, 0.03)
    k.inkv(white); k.bb(SOLID, 2.42, 4.6, -2.0, 5.38, 6.05, 2.12, 0.03)
    for i in 0..3u64 { pane(mut k, 2.98 + 0.92 * i.to_f32(), 4.92, 2.17, 0.74, 0.86, 2, 2, false, white) }
    slates(mut k, 2.12, 5.68, 6.0, 7.05, 2.52, 0.1, 0.28, 6u64, slate, 5u64, 1.35)
    k.ink(0.06, 0.065, 0.075); k.tb(METAL, v(3.9, 7.0, 0.1), v(3.9, 8.5, 0.1), 0.035, 0.018); k.st(METAL, v(3.3, 7.85, 0.1), v(4.5, 7.85, 0.1), 0.018, 0.018)
    k.cut(METAL, [q2(4.15, 7.98), q2(4.62, 8.10), q2(4.15, 8.22)], [], 0.14, 0.03, 0.0); k.st(METAL, v(3.4, 8.1, 0.1), v(4.3, 8.1, 0.1), 0.016, 0.016); k.el(METAL, 3.9, 8.5, 0.1, 0.06, 0.06, 0.06)
    // windows: one lit
    let grn = v(0.07, 0.16, 0.13)
    pane(mut k, -4.4, 1.0, 2.05, 0.86, 1.06, 2, 4, false, white); pane(mut k, -2.55, 1.0, 2.05, 0.86, 1.06, 2, 4, true, white); pane(mut k, 1.3, 1.0, 2.05, 0.86, 1.06, 2, 4, false, white)
    for x in [-4.4f32, -2.55, 1.3] { for s in [-1.0f32, 1.0] { k.inkv(grn); let c = x + s * 0.68; k.bb(SOLID, c - 0.20, 0.94, 2.0, c + 0.20, 2.10, 2.07, 0.012); k.inkv(grn.mul(0.8)); for j in 0..9u64 { let y = 1.02 + 0.115 * j.to_f32(); k.bx(SOLID, c - 0.15, y, 2.06, c + 0.15, y + 0.05, 2.085) } } }
    pane(mut k, 3.9, 2.7, 2.40, 0.76, 1.0, 2, 4, false, white)
    // door with a porch and a lamp
    k.inkv(grn); k.bb(SOLID, -0.98, 0.0, 1.96, -0.02, 2.05, 2.06, 0.015); k.inkv(grn.mul(0.75)); for a in [-0.86f32, -0.44] { for b in [0.18f32, 1.05] { k.bb(SOLID, a, b, 2.05, a + 0.32, b + 0.72, 2.08, 0.01) } }
    k.ink(0.6, 0.42, 0.14); k.el(METAL, -0.14, 1.0, 2.10, 0.035, 0.035, 0.03)
    k.inkv(white); k.st(SOLID, v(-1.2, 2.18, 2.9), v(-0.5, 2.62, 2.9), 0.03, 0.06); k.st(SOLID, v(0.2, 2.18, 2.9), v(-0.5, 2.62, 2.9), 0.03, 0.06); k.bb(SOLID, -1.15, 0.0, 2.78, -1.05, 2.2, 2.88, 0.01); k.bb(SOLID, 0.05, 0.0, 2.78, 0.15, 2.2, 2.88, 0.01)
    k.inkv(slate); k.quad(SOLID, v(-1.28, 2.18, 2.98), v(-0.5, 2.70, 2.98), v(-0.5, 2.70, 2.0), v(-1.28, 2.18, 2.0)); k.quad(SOLID, v(0.28, 2.18, 2.98), v(0.28, 2.18, 2.0), v(-0.5, 2.70, 2.0), v(-0.5, 2.70, 2.98))
    k.st(SOLID, v(-1.28, 2.21, 2.92), v(-0.5, 2.73, 2.92), 0.06, 0.03); k.st(SOLID, v(0.28, 2.21, 2.92), v(-0.5, 2.73, 2.92), 0.06, 0.03)
    // picket fence, a life ring, a water butt, a bench
    k.vary = 0.2
    for j in 0..38u64 { let x = -7.3 + 0.36 * j.to_f32(); if x > -1.3 && x < 0.3 { continue }; let g = 0.8 + 0.3 * rnd(j + 300); let h = 0.86 + 0.07 * sr(j + 340); let l = 0.03 * sr(j + 380); k.inkv(white.mul(g)); k.cut(SOLID, [q2(x, -0.2), q2(x + 0.13, -0.2), q2(x + 0.13 + l, h), q2(x + 0.065 + l, h + 0.12), q2(x + l, h)], [], 3.6, 0.03, 0.006) }
    for q in [(-7.4f32, -1.35f32), (0.25, 6.4)] { k.inkv(white.mul(0.85)); k.st(SOLID, v(q.0, 0.28, 3.55), v(q.1, 0.30, 3.55), 0.02, 0.045); k.st(SOLID, v(q.0, 0.70, 3.55), v(q.1, 0.68, 3.55), 0.02, 0.045) }
    k.ink(0.56, 0.12, 0.07); k.ring(SOLID, 5.0, 1.25, 2.45, 0.30, 0.075); k.ink(0.66, 0.64, 0.58); for a in 0..4u64 { let t = a.to_f32() * PI * 0.5 + 0.78; k.el(SOLID, 5.0 + 0.30 * cosf(t), 1.25 + 0.30 * sinf(t), 2.47, 0.085, 0.085, 0.085) }
    k.ink(0.17, 0.125, 0.085); k.tb(SOLID, v(-5.1, 0.0, 2.5), v(-5.1, 0.95, 2.5), 0.30, 0.33); k.ink(0.07, 0.07, 0.075); for y in [0.2f32, 0.7] { k.tb(METAL, v(-5.1, y, 2.5), v(-5.1, y + 0.05, 2.5), 0.335, 0.335) }
    // tangle at the foot of the wall
    for j in 0..900u64 { let x = -7.6 + 14.4 * rnd(j * 5 + 1); let z = 2.2 + 1.8 * rnd(j * 5 + 2); if x > -1.2 && x < 0.2 { continue }; let g = 0.7 + 0.6 * rnd(j * 5 + 3); k.blade(LEAF, v(x, -0.15, z), 0.28 + 0.34 * rnd(j * 5 + 4), 0.035, 0.45 + 0.4 * sr(j * 5), 0.2, if rnd(j + 7000) > 0.7 { v(0.36 * g, 0.30 * g, 0.12 * g) } else { v(0.12 * g, 0.17 * g, 0.05 * g) }) }
}
/// Cast iron and glass: a seafront shelter of 1896, one pane out.
priv fn scroll(mut k: Kit, x: f32, y: f32, z: f32, s: f32, r: f32) {
    let ks = Vec.with_capacity<bloodshot.Sweep3D>(24)
    for i in 0..22u64 { let t = i.to_f32() / 21.0; let a = -PI * 0.5 + t * 7.4; let q = r * (1.0 - 0.80 * t); ks.push(sec(v(x + s * (r - q * cosf(a + PI * 0.5) * 1.0), y + r + q * sinf(a), z), 0.022, 0.030)) }
    k.sw(METAL, ks.view_of(), v(0.0, 0.0, 1.0), 6, 2)
}
priv fn shelter(mut k: Kit) {
    let iron = v(0.075, 0.185, 0.165); let cream = v(0.60, 0.55, 0.42); let rust = v(0.27, 0.11, 0.045)
    k.ink(0.42, 0.40, 0.36); k.bb(SOLID, -5.2, -0.3, -2.0, 5.2, 0.12, 2.6, 0.04); k.ink(0.36, 0.35, 0.32); k.bb(SOLID, -5.5, -0.3, -2.1, 5.5, -0.06, 3.0, 0.04)
    // columns with bases, rings and brackets
    let xs = [-4.7f32, -1.57, 1.57, 4.7]
    for i in 0..4u64 {
        let x = xs[i]
        k.inkv(iron); k.turn(METAL, [pf(0.0, 0.10), pf(0.20, 0.10), pf(0.20, 0.22), pf(0.15, 0.26), pf(0.14, 0.52), pf(0.17, 0.56), pf(0.12, 0.62), pf(0.085, 0.70), pf(0.075, 1.55), pf(0.11, 1.58), pf(0.11, 1.65), pf(0.075, 1.68), pf(0.066, 2.55), pf(0.10, 2.60), pf(0.13, 2.74), pf(0.19, 2.80), pf(0.19, 2.88), pf(0.0, 2.88)], x, 0.0, 1.8, 20)
        k.inkv(cream); k.ring(METAL, x, 1.615, 1.92, 0.05, 0.02)
        k.inkv(iron.mul(1.15))
        if i > 0 { scroll(mut k, x - 0.08, 2.10, 1.8, -1.0, 0.33); k.st(METAL, v(x - 0.08, 2.05, 1.8), v(x - 0.78, 2.82, 1.8), 0.018, 0.028); k.ring(METAL, x - 0.55, 2.42, 1.8, 0.11, 0.016) }
        if i < 3 { scroll(mut k, x + 0.08, 2.10, 1.8, 1.0, 0.33); k.st(METAL, v(x + 0.08, 2.05, 1.8), v(x + 0.78, 2.82, 1.8), 0.018, 0.028); k.ring(METAL, x + 0.55, 2.42, 1.8, 0.11, 0.016) }
        k.inkv(rust); k.tb(METAL, v(x, 0.11, 1.8), v(x, 0.16, 1.8), 0.205, 0.205)
    }
    // the glazed screen behind, coloured lights in the top row
    k.inkv(iron.mul(0.9)); k.bb(METAL, -4.7, 0.12, -0.10, 4.7, 0.78, 0.0, 0.02)
    for j in 0..12u64 { let x = -4.7 + 0.7833 * j.to_f32(); k.inkv(iron.mul(0.72)); k.bb(METAL, x + 0.09, 0.22, -0.02, x + 0.69, 0.68, 0.03, 0.02) }
    let glass = [v(0.10, 0.19, 0.20), v(0.12, 0.22, 0.22), v(0.09, 0.165, 0.185), v(0.14, 0.24, 0.225)]
    let stain = [v(0.52, 0.16, 0.08), v(0.60, 0.42, 0.10), v(0.09, 0.30, 0.26), v(0.12, 0.20, 0.42)]
    for j in 0..12u64 { for b in 0..3u64 {
        let x = -4.7 + 0.7833 * j.to_f32(); let y = 0.82 + 0.74 * b.to_f32()
        if j == 8 && b == 1 { k.ink(0.30, 0.22, 0.13); k.st(SOLID, v(x + 0.0, y + 0.10, 0.03), v(x + 0.79, y + 0.58, 0.03), 0.02, 0.10); continue }
        if b == 2 { for h in 0..3u64 { k.inkv(stain[(j * 2 + h) % 4].mul(0.8 + 0.4 * rnd(j * 3 + h))); k.bx(GLASS, x + 0.02 + 0.253 * h.to_f32(), y, -0.02, x + 0.255 + 0.253 * h.to_f32(), y + 0.42, 0.0) } }
        else { k.inkv(glass[(j * 5 + b * 3) % 4]); k.bx(GLASS, x + 0.02, y, -0.02, x + 0.765, y + 0.70, 0.0) }
    } }
    k.inkv(iron)
    for j in 0..13u64 { let x = -4.7 + 0.7833 * j.to_f32(); k.bb(METAL, x - 0.032, 0.12, -0.05, x + 0.032, 2.85, 0.05, 0.01) }
    for y in [0.78f32, 1.52, 2.26, 2.72] { k.bb(METAL, -4.72, y, -0.05, 4.72, y + 0.055, 0.05, 0.01) }
    // bench with a slatted back
    k.ink(0.34, 0.22, 0.12)
    for b in 0..4u64 { k.bb(SOLID, -4.3, 0.52, 0.32 + 0.12 * b.to_f32(), 4.3, 0.57, 0.42 + 0.12 * b.to_f32(), 0.012) }
    for b in 0..3u64 { k.bb(SOLID, -4.3, 0.70 + 0.16 * b.to_f32(), 0.16, 4.3, 0.82 + 0.16 * b.to_f32(), 0.20, 0.012) }
    k.inkv(iron.mul(0.8)); for x in [-4.2f32, -2.1, 0.0, 2.1, 4.2] { k.st(METAL, v(x, 0.12, 0.75), v(x, 0.52, 0.72), 0.03, 0.03); k.st(METAL, v(x, 0.12, 0.2), v(x, 1.2, 0.14), 0.03, 0.03); k.st(METAL, v(x, 0.78, 0.2), v(x, 0.76, 0.80), 0.03, 0.02) }
    // eaves, valance with drops
    k.inkv(cream); k.bb(METAL, -5.15, 2.86, 1.6, 5.15, 3.06, 2.35, 0.03); k.inkv(iron); k.bb(METAL, -5.22, 3.04, 1.5, 5.22, 3.12, 2.44, 0.02)
    for j in 0..34u64 {
        let x = -5.1 + 0.30 * j.to_f32(); if x > 4.95 { continue }
        k.inkv(cream.mul(0.86 + 0.2 * rnd(j + 90)))
        k.cut(METAL, [q2(x, 2.88), q2(x + 0.02, 2.70), q2(x + 0.08, 2.60), q2(x + 0.15, 2.545), q2(x + 0.22, 2.60), q2(x + 0.28, 2.70), q2(x + 0.30, 2.88)], [[q2(x + 0.11, 2.72), q2(x + 0.15, 2.67), q2(x + 0.19, 2.72), q2(x + 0.15, 2.78)]], 2.36, 0.03, 0.004)
    }
    // hipped roof of fish-scale lead, cresting, finials
    slates(mut k, -5.2, 5.2, 3.10, 4.42, 2.40, 0.0, 0.26, 9u64, v(0.17, 0.225, 0.225), 9u64, 1.75)
    k.inkv(iron); k.tb(METAL, v(-3.5, 4.44, 0.0), v(3.5, 4.44, 0.0), 0.07, 0.07); for s in [-1.0f32, 1.0] { k.tb(METAL, v(s * 5.2, 3.10, 2.42), v(s * 3.5, 4.46, 0.05), 0.055, 0.055) }
    for j in 0..18u64 { let x = -3.32 + 0.39 * j.to_f32(); k.ring(METAL, x, 4.64, 0.0, 0.13, 0.018); k.tb(METAL, v(x + 0.195, 4.44, 0.0), v(x + 0.195, 4.90, 0.0), 0.02, 0.006); k.el(METAL, x + 0.195, 4.80, 0.0, 0.035, 0.05, 0.03) }
    for x in [-3.5f32, 3.5] { k.turn(METAL, [pf(0.09, 4.40), pf(0.12, 4.55), pf(0.05, 4.68), pf(0.10, 4.84), pf(0.12, 4.95), pf(0.04, 5.10), pf(0.03, 5.35), pf(0.0, 5.55)], x, 0.0, 0.0, 16) }
    // a lamp under the middle of the roof
    k.ink(0.06, 0.065, 0.07); k.ln(METAL, v(0.0, 2.9, 1.0), v(0.0, 2.52, 1.0), 0.018); k.tb(METAL, v(0.0, 2.42, 1.0), v(0.0, 2.54, 1.0), 0.19, 0.04); k.ink(0.98, 0.70, 0.34); k.el(LIT, 0.0, 2.38, 1.0, 0.115, 0.12, 0.115)
}

priv fn model(mut k: Kit, card: u32) fails { bloodshot.Error } {
    if card == 0u32 { huts(mut k) } else if card == 1u32 { cottage(mut k) } else if card == 2u32 { shelter(mut k) }
    if card == 99u32 { let f = F { kind: 0 }; k.sdf(SOLID, f, v(-1.0, -1.0, -1.0), v(1.0, 1.0, 1.0), 0.1, |p, _n| p)? }
}
@derive(Copy)
priv struct F { kind: u64 }
impl bloodshot.SdfField for F { fn dist(_f: F, p: bloodshot.V3) -> f32 { p.length() - 0.5 } }
