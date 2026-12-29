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
    k.bx(BRICK, x - w * 0.5, y, z - 0.35, x + w * 0.5, y + h, z + 0.35)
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
/// Someone standing about. h is their height; face -1, 0, 1.
priv fn Kit.person(mut k: Kit, x: f32, y: f32, z: f32, h: f32, coat: bloodshot.V3, hat: bloodshot.V3, face: f32, wide: f32) {
    let s = h / 1.7
    k.ink(0.035, 0.036, 0.045)
    k.tb(FLAT, v(x - 0.09 * s, y, z), v(x - 0.08 * s, y + 0.75 * s, z), 0.055 * s, 0.085 * s)
    k.tb(FLAT, v(x + 0.10 * s, y, z + 0.02), v(x + 0.08 * s, y + 0.75 * s, z), 0.055 * s, 0.085 * s)
    k.el(FLAT, x - 0.09 * s + 0.05 * face, y + 0.04 * s, z + 0.05, 0.10 * s, 0.05 * s, 0.12 * s); k.el(FLAT, x + 0.10 * s + 0.05 * face, y + 0.04 * s, z + 0.07, 0.10 * s, 0.05 * s, 0.12 * s)
    k.c = coat
    k.turn(FLAT, [pf(0.0, 0.0), pf(0.225 * s * wide, 0.0), pf(0.205 * s * wide, 0.28 * s), pf(0.18 * s * wide, 0.46 * s), pf(0.195 * s * wide, 0.70 * s), pf(0.185 * s * wide, 0.80 * s), pf(0.10 * s, 0.90 * s), pf(0.0, 0.92 * s)], x, y + 0.52 * s, z, 20)
    k.tb(FLAT, v(x - 0.18 * s * wide, y + 1.28 * s, z + 0.03), v(x - 0.21 * s * wide + 0.10 * face, y + 0.86 * s, z + 0.12), 0.065 * s, 0.055 * s)
    k.tb(FLAT, v(x + 0.18 * s * wide, y + 1.28 * s, z + 0.03), v(x + 0.21 * s * wide + 0.10 * face, y + 0.86 * s, z + 0.12), 0.065 * s, 0.055 * s)
    k.ink(0.46, 0.25, 0.17); k.el(FLAT, x + 0.02 * face, y + 1.54 * s, z + 0.02, 0.088 * s, 0.115 * s, 0.10 * s); k.sp(FLAT, x + 0.10 * face * s, y + 1.53 * s, z + 0.06, 0.022 * s)
    k.c = hat
    k.el(FLAT, x - 0.01 * face, y + 1.605 * s, z - 0.01, 0.107 * s, 0.085 * s, 0.115 * s); k.ln(FLAT, v(x - 0.10 * s, y + 1.40 * s, z + 0.05), v(x + 0.10 * s, y + 1.41 * s, z + 0.05), 0.055 * s)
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
