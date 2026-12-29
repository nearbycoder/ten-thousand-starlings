priv const CREAM: bloodshot.V3 = bloodshot.V3 { x: 0.74, y: 0.66, z: 0.50 }
// ---- Building parts ----------------------------------------------------------------
priv fn Kit.window(mut k: Kit, x: f32, y: f32, w: f32, h: f32, z: f32, room: i64, bars: u64, frame: bloodshot.V3) {
    // room < 0 is dark glass. x is the centre, y the sill.
    let x0 = x - w * 0.5; let x1 = x + w * 0.5; let zi = z - 0.16
    if room >= 0 {
        k.white()
        let r = room.to_u64() % 8
        k.pic(LIT, x0, y, x1, y + h, zi - 0.03, (r % 4).to_f32(), (r / 4).to_f32(), 4.0, 2.0, room >= 8)
    } else {
        k.ink(0.75, 0.80, 1.0)
        k.quad(GLASS, v(x0, y, zi - 0.03), v(x1, y, zi - 0.03), v(x1, y + h, zi - 0.03), v(x0, y + h, zi - 0.03))
        // a curtain edge in the dark
        k.ink(0.10, 0.09, 0.11); k.bx(FLAT, x0, y, zi - 0.028, x0 + w * 0.16, y + h, zi - 0.026); k.bx(FLAT, x1 - w * 0.16, y, zi - 0.028, x1, y + h, zi - 0.026)
    }
    k.c = frame
    let f = 0.055f32
    k.bx(PAINT, x0, y, zi, x0 + f, y + h, zi + 0.07); k.bx(PAINT, x1 - f, y, zi, x1, y + h, zi + 0.07)
    k.bx(PAINT, x0, y + h - f, zi, x1, y + h, zi + 0.07); k.bx(PAINT, x0, y, zi, x1, y + f * 1.3, zi + 0.08)
    if bars > 0 { k.bx(PAINT, x0, y + h * 0.52 - 0.035, zi, x1, y + h * 0.52 + 0.035, zi + 0.09) }
    if bars > 1 { for i in 1..bars { let q = x0 + w * i.to_f32() / bars.to_f32(); k.bx(PAINT, q - 0.017, y, zi, q + 0.017, y + h, zi + 0.05) } }
    // stone sill and lintel
    k.ink(0.95, 0.92, 0.86)
    k.bb(STONE, x0 - 0.10, y - 0.13, z - 0.2, x1 + 0.10, y, z + 0.10, 0.02)
}
/// Rubbed brick or stone over an opening.
priv fn Kit.lintel(mut k: Kit, x: f32, y: f32, w: f32, z: f32, stone: bool) {
    if stone { k.ink(0.95, 0.92, 0.86); k.bb(STONE, x - w * 0.5 - 0.12, y, z - 0.1, x + w * 0.5 + 0.12, y + 0.22, z + 0.035, 0.02); return }
    let n = std.f32.round((w + 0.24) / 0.105).to_u64()
    for i in 0..n {
        let q = (i.to_f32() + 0.5) / n.to_f32() - 0.5
        let t = 0.80 + 0.3 * rnd(i * 13 + (absf(x) * 10.0).to_u64())
        k.ink(0.40 * t, 0.145 * t, 0.075 * t)
        let bx = x + q * (w + 0.18); let tilt = q * 0.10
        k.st(FLAT, v(bx, y, z + 0.012), v(bx + tilt, y + 0.25, z + 0.012), 0.045, 0.05)
    }
}
priv fn Kit.wall(mut k: Kit, i: u64, x0: f32, y0: f32, x1: f32, y1: f32, z: f32, holes: [Vec<bloodshot.Point2>]) {
    k.cut(i, rect(x0, y0, x1, y1).view_of(), holes, z, 0.24, 0.0)
}
/// A roof slope seen from the street, eaves at z0 up to a ridge behind.
priv fn Kit.roof(mut k: Kit, x0: f32, x1: f32, y: f32, z: f32, rise: f32, run: f32) {
    k.quad(SLATE, v(x0, y, z), v(x1, y, z), v(x1, y + rise, z - run), v(x0, y + rise, z - run))
    let old = k.c
    k.ink(0.36, 0.15, 0.09)
    let n = std.f32.max(1.0, std.f32.round((x1 - x0) / 0.45)).to_u64()
    for i in 0..n { let a = mixf(x0, x1, i.to_f32() / n.to_f32()); let b = mixf(x0, x1, (i.to_f32() + 0.94) / n.to_f32()); let up = 0.02 * rnd(i + 900); k.ln(FLAT, v(a, y + rise + 0.02 + up, z - run), v(b, y + rise + 0.02 + up, z - run), 0.12) }
    // gutter
    k.ink(0.05, 0.055, 0.06); k.ln(IRON, v(x0, y - 0.03, z + 0.07), v(x1, y - 0.03, z + 0.07), 0.075)
    k.c = old
}
priv fn Kit.pipe(mut k: Kit, x: f32, y0: f32, y1: f32, z: f32) {
    k.ink(0.05, 0.055, 0.062)
    k.ln(IRON, v(x, y0, z + 0.09), v(x, y1, z + 0.09), 0.05)
    for i in 0..3 { let y = mixf(y0, y1, 0.12 + 0.36 * i.to_f32()); k.ln(IRON, v(x, y, z + 0.09), v(x, y + 0.09, z + 0.09), 0.072) }
    k.bb(IRON, x - 0.12, y1 - 0.12, z, x + 0.12, y1 + 0.10, z + 0.19, 0.02)
}
/// Chimney stack: corbelled brick, flaunching, a row of pots.
priv fn Kit.stack(mut k: Kit, x: f32, y: f32, z: f32, w: f32, h: f32, pots: u64, seed: u64) {
    k.ink(0.86, 0.80, 0.78)
    k.bx(BRICK, x - w * 0.5, y - 1.3, z - 0.35, x + w * 0.5, y + h, z + 0.35)   // its foot goes down through the slates
    k.bx(BRICK, x - w * 0.5 - 0.05, y + h - 0.40, z - 0.40, x + w * 0.5 + 0.05, y + h - 0.30, z + 0.40)
    k.bx(BRICK, x - w * 0.5 - 0.10, y + h - 0.20, z - 0.45, x + w * 0.5 + 0.10, y + h, z + 0.45)
    k.ink(0.30, 0.27, 0.24); k.bb(FLAT, x - w * 0.5 - 0.02, y + h, z - 0.36, x + w * 0.5 + 0.02, y + h + 0.08, z + 0.36, 0.03)
    for i in 0..pots {
        let q = if pots == 1 { 0.0f32 } else { i.to_f32() / (pots - 1).to_f32() - 0.5 }
        let r = rnd(seed * 11 + i)
        let ph = 0.42 + 0.34 * r
        let s = 0.8 + 0.35 * rnd(seed * 5 + i)
        if r > 0.72 { k.ink(0.52 * s, 0.42 * s, 0.26 * s) } else { k.ink(0.46 * s, 0.17 * s, 0.085 * s) }
        k.turn(FLAT, [pf(0.0, 0.0), pf(0.145, 0.0), pf(0.12, ph * 0.5), pf(0.112, ph * 0.86), pf(0.15, ph * 0.88), pf(0.15, ph), pf(0.095, ph), pf(0.09, ph * 0.7), pf(0.0, ph * 0.7)], x + q * (w - 0.36), y + h + 0.06, z, 16)
    }
}
/// The old H aerial.
priv fn Kit.aerial(mut k: Kit, x: f32, y: f32, z: f32, h: f32, s: f32, tilt: f32) {
    k.ink(0.075, 0.08, 0.09)
    let t = v(x + tilt * h, y + h, z)
    k.ln(IRON, v(x, y, z), t, 0.022)
    k.ln(IRON, v(t.x - 0.62 * s, t.y - 0.05, z), v(t.x + 0.62 * s, t.y - 0.05 + 0.1 * tilt, z), 0.016)
    for i in 0..5 { let q = -0.6 + 0.3 * i.to_f32(); let l = (0.34 - 0.035 * i.to_f32()) * s; k.ln(IRON, v(t.x + q * s, t.y - 0.05 - l, z), v(t.x + q * s, t.y - 0.05 + l, z), 0.012) }
}
/// Someone standing about. h is their height; face 1 looks right, -1 left, 0 at us, 2 away from us. hat colours a cap, a bobble hat, a brim or plain hair.
priv fn Kit.person(mut k: Kit, x: f32, y: f32, z: f32, h: f32, coat: bloodshot.V3, hat: bloodshot.V3, face: f32, wide: f32) {
    let q = (absf(x) * 37.0).to_u64() + (h * 100.0).to_u64(); let u = h / 1.72; let w = wide
    let yaw = (if face > 1.5 { PI + 0.5 * (rnd(q + 1) - 0.5) } else if face > 0.5 { 1.15 + 0.5 * rnd(q + 1) } else if face < -0.5 { 0.0 - 1.15 - 0.5 * rnd(q + 1) } else { 0.6 * (rnd(q + 1) - 0.5) })
    let old = k.x; let was = k.moved
    k.x = bloodshot.Transform3D.at(v(x, y, z)).yaw(yaw).scaled(u, u, u); k.moved = true
    let cloth = k.c; let long = 0.44 + 0.26 * rnd(q + 2); let seed = rnd(q + 3) * 9.0
    let tr = rnd(q + 4); k.c = if tr < 0.4 { v(0.035, 0.036, 0.048) } else if tr < 0.7 { v(0.050, 0.060, 0.095) } else { v(0.075, 0.058, 0.044) }
    for i in 0..2 { let g = if i == 0 { -1.0f32 } else { 1.0 }; let st = g * 0.055; k.loft(FLAT, [g * 0.098, 0.05, st, 0.064, 0.080, g * 0.097, 0.13, st, 0.058, 0.070, g * 0.096, 0.30, st * 0.8, 0.066, 0.078, g * 0.092, 0.50, st * 0.5 + 0.01, 0.075, 0.088, g * 0.085, 0.84, 0.0, 0.10, 0.12], 0.05, seed + g) }
    k.ink(0.030, 0.022, 0.018); for i in 0..2 { let g = if i == 0 { -1.0f32 } else { 1.0 }; k.el(FLAT, g * 0.10, 0.045, g * 0.055 + 0.055, 0.050, 0.045, 0.125); k.bx(FLAT, g * 0.10 - 0.045, 0.0, g * 0.055 - 0.05, g * 0.10 + 0.045, 0.022, g * 0.055 + 0.16) }
    k.c = coat
    k.loft(FLAT, [0.0, long, 0.0, 0.218 * w, 0.175 * w, 0.0, long + 0.10, 0.0, 0.208 * w, 0.166 * w, 0.0, 0.88, 0.005, 0.186 * w, 0.150 * w, 0.0, 1.01, 0.008, 0.174 * w, 0.142 * w, 0.0, 1.15, 0.006, 0.188 * w, 0.142 * w, 0.0, 1.27, 0.0, 0.200 * w, 0.134 * w, 0.0, 1.35, -0.008, 0.192 * w, 0.116, 0.0, 1.405, -0.014, 0.142, 0.094, 0.0, 1.445, -0.016, 0.082, 0.074, 0.0, 1.46, -0.016, 0.030, 0.030], 0.075, seed)
    k.c = coat.mul(0.42); k.ln(FLAT, v(0.012, long + 0.02, 0.172 * w), v(0.010, 1.34, 0.122), 0.006); for i in 0..4 { k.sp(FLAT, 0.035, 0.80 + 0.13 * i.to_f32(), 0.150 * w, 0.011) }
    if rnd(q + 5) > 0.5 { k.c = coat.mul(0.62); k.loft(FLAT, [0.0, 0.985, 0.008, 0.180 * w, 0.148 * w, 0.0, 1.035, 0.008, 0.180 * w, 0.147 * w], 0.0, 0.0) }
    for i in 0..2 {
        let g = if i == 0 { -1.0f32 } else { 1.0 }; let bend = if rnd(q + 6 + i) > 0.5 { 1.0f32 } else { 0.25 }
        k.c = coat.mul(0.90); k.loft(FLAT, [g * (0.225 - 0.05 * bend) * w, 0.865 + 0.08 * bend, 0.07 + 0.11 * bend, 0.045, 0.050, g * 0.236 * w, 0.985 + 0.02 * bend, 0.04 + 0.05 * bend, 0.052, 0.058, g * 0.246 * w, 1.10, 0.0, 0.058, 0.066, g * 0.228 * w, 1.235, -0.008, 0.067, 0.078, g * 0.188 * w, 1.340, -0.010, 0.068, 0.080, g * 0.150, 1.395, -0.012, 0.042, 0.052], 0.05, seed + 2.0 * g)
        if rnd(q + 8) > 0.45 { k.ink(0.055, 0.040, 0.034) } else { k.ink(0.46, 0.245, 0.165) }; k.el(FLAT, g * (0.222 - 0.055 * bend) * w, 0.825 + 0.085 * bend, 0.085 + 0.115 * bend, 0.035, 0.050, 0.040)
    }
    // collar and scarf
    k.c = coat.mul(0.72); k.loft(FLAT, [0.0, 1.385, -0.012, 0.108, 0.098, 0.0, 1.455, -0.014, 0.088, 0.088, 0.0, 1.490, -0.018, 0.078, 0.080], 0.0, 0.0)
    if rnd(q + 9) > 0.35 { let sc = rnd(q + 10); k.c = if sc < 0.3 { v(0.42, 0.065, 0.045) } else if sc < 0.6 { v(0.52, 0.40, 0.18) } else if sc < 0.8 { v(0.10, 0.20, 0.27) } else { v(0.48, 0.44, 0.38) }; k.loft(FLAT, [0.0, 1.400, 0.0, 0.092, 0.100, 0.0, 1.445, 0.002, 0.106, 0.112, 0.0, 1.495, 0.0, 0.088, 0.096], 0.06, seed); k.loft(FLAT, [0.055, 1.10, 0.150, 0.040, 0.014, 0.050, 1.28, 0.138, 0.036, 0.016, 0.035, 1.42, 0.100, 0.034, 0.018], 0.0, 0.0) }
    // head
    let sk = rnd(q + 11); k.c = if sk < 0.72 { v(0.47, 0.250, 0.170) } else if sk < 0.88 { v(0.26, 0.130, 0.075) } else { v(0.125, 0.062, 0.038) }
    k.loft(FLAT, [0.0, 1.44, -0.012, 0.050, 0.055, 0.0, 1.478, 0.018, 0.042, 0.055, 0.0, 1.505, 0.016, 0.057, 0.074, 0.0, 1.55, 0.008, 0.070, 0.090, 0.0, 1.60, 0.0, 0.075, 0.096, 0.0, 1.655, -0.006, 0.072, 0.092, 0.0, 1.70, -0.012, 0.050, 0.066, 0.0, 1.718, -0.012, 0.012, 0.014], 0.0, 0.0)
    k.el(FLAT, 0.0, 1.572, 0.100, 0.013, 0.024, 0.020); k.el(FLAT, -0.075, 1.578, -0.005, 0.010, 0.026, 0.018); k.el(FLAT, 0.075, 1.578, -0.005, 0.010, 0.026, 0.018)
    k.ink(0.10, 0.045, 0.035); for i in 0..2 { let g = if i == 0 { -1.0f32 } else { 1.0 }; k.el(FLAT, g * 0.030, 1.600, 0.088, 0.014, 0.007, 0.010) }; k.el(FLAT, 0.0, 1.528, 0.086, 0.020, 0.006, 0.010)
    let kind = rnd(q + 12); let hr = rnd(q + 13)
    k.c = if kind > 0.75 { hat } else if hr < 0.35 { v(0.045, 0.026, 0.018) } else if hr < 0.6 { v(0.155, 0.075, 0.032) } else if hr < 0.85 { v(0.34, 0.325, 0.305) } else { v(0.32, 0.17, 0.055) }
    let ln = if rnd(q + 14) > 0.5 { 0.10f32 } else { 0.0 }
    k.loft(FLAT, [0.0, 1.535 - ln, -0.050, 0.064 + ln * 0.2, 0.058, 0.0, 1.60, -0.030, 0.081, 0.084, 0.0, 1.655, -0.014, 0.080, 0.098, 0.0, 1.705, -0.014, 0.058, 0.074, 0.0, 1.728, -0.014, 0.014, 0.016], 0.05, seed)
    k.c = hat
    if kind < 0.30 { k.loft(FLAT, [0.0, 1.658, 0.0, 0.086, 0.106, 0.0, 1.700, 0.012, 0.098, 0.126, 0.0, 1.732, 0.004, 0.082, 0.104, 0.0, 1.752, -0.010, 0.020, 0.024], 0.03, seed); k.el(FLAT, 0.0, 1.668, 0.118, 0.064, 0.010, 0.048) }
    else if kind < 0.55 { k.loft(FLAT, [0.0, 1.622, -0.010, 0.085, 0.102, 0.0, 1.660, -0.010, 0.090, 0.107, 0.0, 1.664, -0.010, 0.083, 0.100, 0.0, 1.715, -0.012, 0.068, 0.084, 0.0, 1.758, -0.014, 0.030, 0.036, 0.0, 1.765, -0.014, 0.005, 0.006], 0.05, seed); k.c = hat.mul(1.5).clamp(v(0.0, 0.0, 0.0), v(0.8, 0.8, 0.8)); k.sp(FLAT, 0.0, 1.785, -0.014, 0.034) }
    else if kind < 0.75 { k.loft(FLAT, [0.0, 1.655, 0.0, 0.140, 0.165, 0.0, 1.668, 0.0, 0.142, 0.168, 0.0, 1.674, -0.008, 0.088, 0.108, 0.0, 1.735, -0.010, 0.082, 0.102, 0.0, 1.772, -0.010, 0.070, 0.090, 0.0, 1.778, -0.010, 0.010, 0.012], 0.02, seed); k.c = hat.mul(0.4); k.loft(FLAT, [0.0, 1.676, -0.008, 0.090, 0.110, 0.0, 1.702, -0.009, 0.088, 0.108], 0.0, 0.0) }
    // what they carry
    let bag = rnd(q + 15)
    if bag > 0.62 && h > 1.4 { let g = if rnd(q + 16) > 0.5 { 1.0f32 } else { -1.0 }; let bx = g * 0.27 * w; k.c = if bag > 0.86 { v(0.44, 0.31, 0.17) } else if bag > 0.74 { v(0.40, 0.06, 0.045) } else { v(0.085, 0.075, 0.070) }; k.loft(FLAT, [bx, 0.44, 0.09, 0.070, 0.150, bx, 0.50, 0.09, 0.078, 0.165, bx, 0.70, 0.09, 0.058, 0.150], 0.05, seed); k.ln(FLAT, v(bx, 0.69, 0.18), v(bx - g * 0.03, 0.84, 0.10), 0.008); k.ln(FLAT, v(bx, 0.69, 0.0), v(bx - g * 0.03, 0.84, 0.08), 0.008) }
    k.x = old; k.moved = was; k.c = cloth
}
/// An umbrella up, over whoever stands at x.
priv fn gore(o: bloodshot.V3, r: f32, tilt: f32, q: f32, a: f32) -> bloodshot.V3 {
    let rr = r * sinf(q * 1.5708); let yy = 0.36 * cosf(q * 1.5708)
    v(o.x + tilt * 0.5 * (1.0 - q) + rr * cosf(a) - tilt * 0.1, o.y + yy + tilt * 0.35 * rr * cosf(a), o.z + rr * sinf(a))
}
priv fn Kit.brolly(mut k: Kit, x: f32, y: f32, z: f32, r: f32, c: bloodshot.V3, tilt: f32) {
    let t = v(x + tilt * 0.5, y + 0.36, z)
    for i in 0..8 {
        let a0 = PI * i.to_f32() / 4.0 + 0.2; let a1 = PI * (i.to_f32() + 1.0) / 4.0 + 0.2; k.c = c.mul(0.82 + 0.30 * rnd(i + 60)); let n = 5u64
        for j in 0..n { let p0 = j.to_f32() / n.to_f32(); let p1 = (j.to_f32() + 1.0) / n.to_f32()
            let o = v(x, y, z); k.quad(CLOTH, gore(o, r, tilt, p1, a0), gore(o, r, tilt, p1, a1), gore(o, r, tilt, p0, a1), gore(o, r, tilt, p0, a0)) }
    }
    k.ink(0.03, 0.03, 0.033); k.ln(IRON, v(x, y - 0.62, z + 0.05), t.add(v(0.0, 0.09, 0.0)), 0.009)
}
priv fn Kit.awning(mut k: Kit, x0: f32, x1: f32, y: f32, z: f32, drop: f32, out: f32, a: bloodshot.V3, b: bloodshot.V3) {
    let n = std.f32.round((x1 - x0) / 0.30).to_u64()
    for i in 0..n {
        let p = mixf(x0, x1, i.to_f32() / n.to_f32()); let q = mixf(x0, x1, (i.to_f32() + 1.0) / n.to_f32())
        k.c = if i % 2 == 0 { a } else { b }
        let sag = 0.03 * sinf(PI * (i.to_f32() + 0.5) / n.to_f32())
        k.quad(CLOTH, v(p, y - drop - sag, z + out), v(q, y - drop - sag, z + out), v(q, y, z), v(p, y, z))
        // the valance, scalloped
        let m = (p + q) * 0.5; let r = (q - p) * 0.5; let yb = y - drop - sag
        let sc = Vec.with_capacity<bloodshot.Point2>(12)
        sc.push(px(q, yb)); sc.push(px(p, yb)); sc.push(px(p, yb - 0.16))
        for j in 1..8 { let ang = PI * j.to_f32() / 8.0; sc.push(px(m - r * cosf(ang), yb - 0.16 - r * 0.7 * sinf(ang))) }
        sc.push(px(q, yb - 0.16))
        k.cut(CLOTH, sc.view_of(), [], z + out + 0.015, 0.015, 0.0)
    }
    k.ink(0.05, 0.05, 0.055); k.ln(IRON, v(x0, y - drop, z + out), v(x1, y - drop, z + out), 0.02)
}
/// Swan-neck lamp over a sign.
priv fn Kit.swan(mut k: Kit, x: f32, y: f32, z: f32) {
    k.ink(0.03, 0.045, 0.04)
    let last = v(x, y, z)
    for i in 1..9 { let a = PI * i.to_f32() / 8.0; let p = v(x, y + 0.30 * sinf(a * 0.86), z + 0.30 * (1.0 - cosf(a))); k.ln(IRON, last, p, 0.018); last = p }
    k.turn(IRON, [pf(0.0, 0.10), pf(0.04, 0.10), pf(0.06, 0.05), pf(0.17, -0.05), pf(0.165, -0.06), pf(0.0, 0.03)], last.x, last.y, last.z, 18)
    k.white(); k.sp(BULB, last.x, last.y - 0.065, last.z, 0.052)
}
/// A bucket.
priv fn Kit.pail(mut k: Kit, x: f32, y: f32, z: f32, r: f32, h: f32) {
    k.turn(FLAT, [pf(0.0, 0.0), pf(r * 0.72, 0.0), pf(r, h), pf(r * 1.06, h), pf(r * 1.06, h - 0.02), pf(r * 0.94, h - 0.02), pf(r * 0.68, 0.03), pf(0.0, 0.03)], x, y, z, 18)
}
/// Bulbs on a sagging wire.
priv fn Kit.bulbs(mut k: Kit, a: bloodshot.V3, b: bloodshot.V3, sag: f32, step: f32, r: f32) {
    k.ink(0.02, 0.02, 0.025); k.cb(IRON, a, b, sag, 0.012)
    let n = std.f32.round(b.sub(a).length() / step).to_u64()
    for i in 1..n {
        let t = i.to_f32() / n.to_f32(); let p = a.lerp(b, t)
        let y = p.y - 4.0 * sag * t * (1.0 - t)
        k.ink(0.02, 0.02, 0.025); k.ln(IRON, v(p.x, y, p.z), v(p.x, y - r * 1.3, p.z), r * 0.45)
        k.white(); k.sp(BULB, p.x, y - r * 2.0, p.z, r)
    }
}
