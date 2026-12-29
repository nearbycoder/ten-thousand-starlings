
// ------------------------------------------------------------------ the land
@derive(Copy)
priv struct F { kind: u64, s: f32 }
/// Chalk comes in beds. How far this bed stands out, and how near its joint we are.
priv fn beds(p: bloodshot.V3, s: f32, thick: f32) -> (f32, f32, f32) {
    let y0 = p.y + 0.055 * p.x + 0.9 * n3(p.x * 0.06 + s, 1.0, p.z * 0.07)
    let y = (y0 + 0.55 * n3(0.0, y0 * 0.42, s * 1.7)) / thick
    let c = flr(y); let f = y - c
    let h0 = NZ.hash2(c.to_i32(), 7i32 + s.to_i32()); let h1 = NZ.hash2(c.to_i32() + 1i32, 7i32 + s.to_i32())
    let out = mixf(h0, h1, sst(0.82, 1.0, f)) - 0.5
    let edge = mn(f, 1.0 - f) * thick
    (out, edge, c)
}
priv fn lip_of(k: u64, x: f32, s: f32) -> f32 {
    if k == 0 { 17.5 + 2.6 * n3(x * 0.055, s, 0.0) + 1.2 * n3(x * 0.17, s, 4.0) - 13.5 * powf(c01((x - 3.0) / 21.0), 1.5) - 1.5 * sst(-14.0, -22.0, x) }
    else if k == 1 { 11.0 + 2.2 * n3(x * 0.07, s, 0.0) + 1.0 * n3(x * 0.2, s, 4.0) - 9.5 * powf(c01((-x - 2.0) / 19.0), 1.4) - 2.6 * mx(0.0, 1.0 - ab(x - 7.0) / 4.0) }
    else { 18.0 + 1.2 * n3(x * 0.2, s, 0.0) - 0.02 * (x + 4.0) * (x + 4.0) - 1.4 * sst(3.0, 8.0, x) }
}
priv fn face_of(k: u64, p: bloodshot.V3, s: f32) -> f32 {
    let w = p.x + 1.1 * n3(p.y * 0.12, p.x * 0.05, s)
    let r = 1.0 - ab(n3(w * 0.095 + s, p.y * 0.022, 0.0)) * 2.6
    let q = 1.0 - ab(n3(w * 0.27 + s, p.y * 0.05 + 3.0, 2.0)) * 2.3
    let a = if k == 2 { 0.62f32 } else { 1.0 }
    // blocks between the joints, each at its own depth
    let c = NZ.worley3(w * 0.30, p.y * 0.17, s)
    let block = sst(0.02, 0.22, c.f2.value - c.f1.value)
    a * (3.4 * r + 1.25 * q) + 0.8 * n3(p.x * 0.55, p.y * 0.28, s) - 0.13 * p.y + 0.42 * block
}
impl bloodshot.SdfField for F {
    fn dist(f: F, p: bloodshot.V3) -> f32 {
        if f.kind <= 2 { return land(f, p) }
        if f.kind == 3 { return cloud(f, p) }
        if f.kind == 4 { return wave(f, p) }
        if f.kind == 5 { return ledge(f, p) }
        if f.kind == 6 { return far_land(f, p) }
        1.0
    }
}
priv fn land(f: F, p: bloodshot.V3) -> f32 {
    let (out, edge, _c) = beds(p, f.s, 1.35)
    let lip = lip_of(f.kind, p.x, f.s)
    let fs = face_of(f.kind, p, f.s)
    let worn = sst(-0.25, 0.35, n3(p.x * 0.23, p.y * 0.4, f.s + 2.0))
    let fz = fs + 0.62 * out * (0.4 + 0.6 * worn) - 0.24 * worn * sst(0.13, 0.0, edge)
    let crumb = 0.22 * f3(p.x * 1.4, p.y * 1.4, p.z * 1.4, 3u32) + 0.09 * n3(p.x * 4.5, p.y * 4.5, p.z * 4.5)
    let d = (p.z - fz) * 0.86 - crumb
    // turf leans back from the lip, soft and rolling
    let roll = 0.55 * n3(p.x * 0.35, p.z * 0.3, f.s) + 0.16 * n3(p.x * 1.6, p.y * 1.2, p.z * 1.6)
    let turf = (p.y - lip) * 0.70 + (p.z - fs + 0.4) * 0.70 - roll
    let top = p.y - lip - 4.6 - 1.2 * n3(p.x * 0.09, 6.0, f.s) - roll
    d = bloodshot.sdf_smax_quad(d, turf, 0.5)
    d = bloodshot.sdf_smax_quad(d, top, 1.6)
    // hollows where a piece has come away, and caves at the foot
    if f.kind == 0 {
        d = bloodshot.sdf_smax_quad(d, 0.0 - hollow(p, v(-9.0, 7.0, fs + 1.2), v(4.4, 6.2, 2.8)), 1.0)
        d = bloodshot.sdf_smax_quad(d, 0.0 - hollow(p, v(8.5, 0.4, fs), v(2.1, 4.0, 3.6)), 0.6)
        d = bloodshot.sdf_smax_quad(d, 0.0 - hollow(p, v(1.0, 11.0, fs + 1.0), v(2.6, 4.6, 2.2)), 0.9)
        d = bloodshot.sdf_smax_quad(d, ab(p.x + 0.12 * p.y) - 22.4 + 1.3 * n3(p.y * 0.25, p.z * 0.25, 9.0) + 0.7 * out, 0.9)
    } else if f.kind == 1 {
        d = bloodshot.sdf_smax_quad(d, 0.0 - hollow(p, v(-3.0, 0.3, fs), v(1.8, 3.4, 3.6)), 0.6)
        d = bloodshot.sdf_smax_quad(d, 0.0 - hollow(p, v(14.0, 5.0, fs + 1.0), v(3.2, 4.4, 2.4)), 0.9)
        d = bloodshot.sdf_smax_quad(d, ab(p.x - 0.10 * p.y) - 20.6 + 1.3 * n3(p.y * 0.25, p.z * 0.25, 5.0) + 0.6 * out, 0.9)
    } else {
        // the stack: a tapering drum, eaten through below
        let w = 11.4 - 0.23 * p.y + 1.3 * n3(p.y * 0.20, p.z * 0.2, 3.0) + 0.5 * n3(p.y * 0.7, p.z * 0.5, 8.0) + 0.34 * out - 0.12 * worn * sst(0.13, 0.0, edge) - 1.6 * sst(16.0, 22.0, p.y)
        d = bloodshot.sdf_smax_quad(d, ab(p.x + 0.9 - 0.06 * p.y) - w, 1.3)
        let hx = p.x - 3.0 + 0.5 * n3(p.y * 0.3, p.z * 0.2, 7.0); let hy = p.y - 2.6
        let hole = (std.f32.sqrt(hx * hx / 17.6 + hy * hy / (if hy > 0.0 { 62.0 } else { 400.0 })) - 1.0) * 4.2 + 0.22 * out + 0.5 * n3(p.x * 0.5, p.y * 0.5, p.z * 0.5)
        d = bloodshot.sdf_smax_quad(d, 0.0 - hole, 0.7)
    }
    // fallen chalk at the foot, in cones under the gullies
    let end = if f.kind == 0 { 23.2f32 } else if f.kind == 1 { 21.2 } else { 13.0 }
    if p.y < 5.0 && (f.kind < 2 || ab(p.x - 3.0) > 3.6) {
        let fall = sst(end + 0.8, end - 5.0, ab(p.x))
        let hill = -1.6 + fall * (2.0 + 2.6 * n3(p.x * 0.15, 2.0, f.s) + 0.9 * n3(p.x * 0.5, 5.0, f.s))
        let big = NZ.worley3(p.x * 0.50, p.y * 0.62, p.z * 0.50); let lit = NZ.worley3(p.x * 1.25, p.y * 1.5, p.z * 1.25)
        let t = (p.y - hill) * 0.60 + (p.z - fs - 0.9) * 0.60 + 1.15 * (big.f1.value - 0.55) + 0.34 * (lit.f1.value - 0.5)
        d = bloodshot.sdf_smin_quad(d, t, 0.2)
    }
    d
}
priv fn hollow(p: bloodshot.V3, c: bloodshot.V3, r: bloodshot.V3) -> f32 {
    let q = p.sub(c)
    let l = v(q.x / r.x, q.y / r.y, q.z / r.z).length()
    (l - 1.0) * mn(r.x, mn(r.y, r.z)) + 0.5 * n3(p.x * 0.5, p.y * 0.4, p.z * 0.5)
}
/// Chalk, flint, rain stain, weed and turf.
priv fn chalk(f: F, p: bloodshot.V3, n: bloodshot.V3) -> bloodshot.V3 {
    let (_o, edge, c) = beds(p, f.s, 1.35)
    let big = f3(p.x * 0.13, p.y * 0.16, 1.0, 3u32)
    let base = mixv(v(0.74, 0.71, 0.63), v(0.56, 0.56, 0.55), 0.5 + 1.1 * big)
    base = base.mul(0.93 + 0.16 * NZ.hash2(c.to_i32(), 91i32) + 0.16 * f3(p.x * 0.9, p.y * 1.4, p.z, 3u32))
    let streak = f3(p.x * 1.1, p.y * 0.10, 5.0, 3u32)
    base = mixv(base, v(0.50, 0.37, 0.19), 0.75 * sst(0.08, 0.46, streak))
    base = mixv(base, v(0.33, 0.34, 0.36), 0.62 * sst(0.10, 0.5, f3(p.x * 0.8 + 30.0, p.y * 0.13, 2.0, 3u32)))
    // flint lies in lines along the beds, broken
    let gap = n3(p.x * 0.9, c * 3.1, 0.0) + 0.5 * n3(p.x * 3.4, c * 1.7, 2.0)
    base = mixv(base, v(0.10, 0.11, 0.14), 0.80 * sst(0.10, 0.02, edge) * sst(-0.02, 0.30, gap))
    let wet = 1.5 + 0.8 * n3(p.x * 0.3, 0.0, 1.0)
    base = mixv(base, v(0.165, 0.160, 0.085), 0.80 * sst(wet + 1.1, wet - 0.4, p.y))
    base = mixv(base, v(0.050, 0.055, 0.045), 0.9 * sst(1.0, 0.1, p.y))
    let up = n.y + 0.30 * n3(p.x * 0.55, p.y * 0.5, p.z * 0.5) + 0.12 * n3(p.x * 2.1, p.y * 2.0, p.z * 2.1)
    let lip = lip_of(f.kind, p.x, f.s)
    let g = sst(0.40, 0.56, up) * sst(lip - 5.0, lip - 0.8, p.y + 2.0 * n3(p.x * 0.4, 3.0, 3.0)) * sst(1.6, 2.6, p.y)
    let turf = mixv(v(0.115, 0.155, 0.045), v(0.27, 0.25, 0.085), 0.5 + 0.9 * f3(p.x * 0.22, p.y * 0.4, p.z * 0.3, 3u32))
    mixv(base, turf, g)
}
priv fn cloud(f: F, p: bloodshot.V3) -> f32 {
    let q = p.add(v(1.6 * n3(p.x * 0.09, p.y * 0.09, f.s), 1.2 * n3(p.x * 0.09, p.y * 0.09, f.s + 5.0), 0.0))
    let d = 1000.0f32
    let id = f.s.to_u64()
    let n = 64u64
    for i in 0..n {
        let b = puff(id, i, n)
        let e = v((q.x - b.0.x) / b.1, (q.y - b.0.y) / (b.1 * 0.86), (q.z - b.0.z) / b.1).length()
        d = bloodshot.sdf_smin_quad(d, (e - 1.0) * b.1 * 0.86, 1.5)
        if d > 60.0 { d = 60.0 }
    }
    if d > 6.0 { return d - 4.0 }
    // cauliflower: rounded lumps on lumps
    let c1 = NZ.worley3(p.x * 0.20, p.y * 0.22, p.z * 0.20 + f.s); let c2 = NZ.worley3(p.x * 0.52, p.y * 0.55, p.z * 0.52 + f.s)
    let foot = 1.2 + 0.9 * n3(p.x * 0.11, 0.0, f.s) - p.y
    let up = sst(0.0, 7.0, p.y)
    let e = d + 2.4 * up * (c1.f1.value - 0.5) + 0.62 * up * (c2.f1.value - 0.5) + 0.30 * f3(p.x * 0.35, p.y * 0.6, p.z * 0.5, 3u32)
    bloodshot.sdf_smax_quad(e, foot, 2.4)
}
/// Where the big lumps of cloud `id` sit: a long flat foot and towers.
priv fn puff(id: u64, i: u64, n: u64) -> (bloodshot.V3, f32) {
    let t = i.to_f32() / n.to_f32(); let a = rnd(id * 977 + i * 5 + 1); let b = rnd(id * 977 + i * 5 + 2); let c = rnd(id * 977 + i * 5 + 3)
    if id == 1 {
        // the wall: an anvil to the right
        let x = -27.0 + 54.0 * t; let top = 6.0 + 17.0 * powf(sst(-24.0, 10.0, x), 1.4) - 9.0 * sst(16.0, 28.0, x)
        let y = 2.0 + top * (if i % 3 == 0 { 0.12 * b } else { powf(b, 0.8) }); let r = 3.4 + 2.8 * c + 1.4 * (1.0 - b)
        (v(x + 3.0 * (a - 0.5), y, 5.0 * (c - 0.5) - 0.16 * y), r)
    } else if id == 2 {
        let x = -19.0 + 38.0 * a; let top = 19.0 * powf(mx(0.0, 1.0 - ab(x + 3.0) / 21.0), 0.75)
        let y = 2.0 + top * (if i % 3 == 0 { 0.10 * b } else { b }); (v(x, y, 4.0 * (c - 0.5) - 0.12 * y), 3.1 + 3.0 * c * (1.0 - 0.35 * b))
    } else {
        // a torn low roll
        let x = -31.0 + 62.0 * t; let y = 3.2 + 2.4 * sinf(x * 0.16) + 2.8 * (b - 0.4) * (1.0 - ab(x) / 34.0); (v(x, y, 3.0 * (c - 0.5)), (1.5 + 2.0 * c) * (1.0 - 0.62 * ab(x) / 32.0))
    }
}
priv fn cloud_ink(f: F, p: bloodshot.V3, n: bloodshot.V3, tall: f32) -> bloodshot.V3 {
    let t = c01(p.y / tall)
    let c = mixv(v(0.085, 0.10, 0.175), v(0.27, 0.29, 0.39), t + 0.35 * n3(p.x * 0.07, p.y * 0.1, f.s))
    c = mixv(c, v(0.62, 0.60, 0.58), sst(0.15, 1.0, n.y) * (0.22 + 0.60 * t))
    c = mixv(c, v(0.46, 0.38, 0.22), 0.55 * sst(0.0, -0.9, n.y) * sst(0.5, 0.0, t))
    c.mul(0.92 + 0.25 * f3(p.x * 0.25, p.y * 0.4, p.z * 0.2, 3u32))
}
/// A crest a moment before it goes over: a leaning back, a lip, and lace.
priv fn crest(x: f32, s: f32) -> f32 {
    let e = sst(-7.4, -4.0, x) * sst(7.4, 4.2, x)
    e * (0.80 + 0.35 * n3(x * 0.22, s, 0.0) + 0.16 * n3(x * 0.75, s, 3.0))
}
priv fn wave(f: F, p: bloodshot.V3) -> f32 {
    let h = crest(p.x, f.s)
    let u = (p.z + 0.25 * n3(p.x * 0.6, 0.0, f.s)) / 1.15
    let y = h * std.f32.exp(-1.35 * u * u * (if u > 0.0 { 1.9 } else { 0.5 })) - 0.10
    let d = (p.y - y) * 0.72 - 0.035 * n3(p.x * 2.6, p.y * 5.0, p.z * 3.0)
    // the lip curls forward
    let c = v(0.0, p.y - h * 0.86, p.z - 0.34 * h - 0.10 * n3(p.x * 1.1, 4.0, f.s)).length() - 0.20 * h * (0.75 + 0.8 * n3(p.x * 0.8, 9.0, f.s))
    d = bloodshot.sdf_smin_quad(d, mx(c, ab(p.x) - 6.8), 0.16)
    let foam = foam_at(p, f.s, h)
    let c2 = NZ.worley3(p.x * 4.2, p.y * 4.8, p.z * 4.2)
    d - foam * (0.15 - 0.16 * c2.f1.value)
}
priv fn foam_at(p: bloodshot.V3, s: f32, h: f32) -> f32 {
    let lace = f3(p.x * 1.2, p.y * 2.2 - p.z * 1.2, s, 4u32)
    let top = sst(0.55, 0.95, p.y / mx(0.12, h) + 0.7 * lace)
    let foot = sst(0.30, 0.02, p.y - 0.16 * n3(p.x * 0.9, 2.0, s)) * sst(-0.25, 0.10, lace)
    c01(mx(top, foot))
}
priv fn ledge(f: F, p: bloodshot.V3) -> f32 {
    // slate shelves, tilted, stepping down to the sea, with pools let into them
    let e = sst(-8.6, -5.0, p.x) * sst(8.6, 4.0, p.x)
    let y = p.y - 0.10 * p.x - 0.18 * p.z
    let step = 0.34f32
    let hh = 1.9 * e + 0.8 * n3(p.x * 0.26, p.z * 0.35, f.s) * e - 0.24 * p.z
    let qh = (flr(hh / step) + sst(0.62, 1.0, hh / step - flr(hh / step))) * step
    let d = (y - qh) * 0.62
    let c = NZ.worley3(p.x * 0.55, 1.0, p.z * 0.8)
    d = d + 0.10 * sst(0.10, 0.0, c.f2.value - c.f1.value)
    d = d - 0.06 * f3(p.x * 1.7, p.y * 3.5, p.z * 1.7, 3u32)
    mx(d, p.z - 4.4 - 0.5 * n3(p.x * 0.6, p.y, 0.0))
}
priv fn far_land(f: F, p: bloodshot.V3) -> f32 {
    let x = p.x
    let h = if f.s < 1.5 { 11.5 * sst(-33.0, -27.5, x + 0.5 * n3(p.y * 0.4, 0.0, 0.0)) * (1.0 - 0.80 * sst(-20.0, 41.0, x)) + 2.4 * n3(x * 0.07, 1.0, 0.0) + 0.9 * n3(x * 0.23, 2.0, 0.0) - 2.6 * sst(3.2, 0.0, ab(x + 9.0)) + 3.4 * sst(2.3, 1.4, ab(x + 37.0)) - 1.4 * sst(36.0, 42.0, x) }
        else if f.s < 2.5 { 8.2 * sst(34.0, 28.5, x) * (0.22 + 0.78 * sst(-38.0, 20.0, x)) + 1.9 * n3(x * 0.08, 2.0, 0.0) + 0.7 * n3(x * 0.26, 4.0, 0.0) - 2.2 * sst(3.0, 0.0, ab(x - 13.0)) - 1.2 * sst(-36.0, -42.0, x) }
        else { 4.8 * sst(-41.0, -4.0, x) * sst(38.0, 31.0, x) + 1.3 * n3(x * 0.07, 3.0, 0.0) + 0.5 * n3(x * 0.25, 5.0, 0.0) - 0.6 }
    let (out, edge, _c) = beds(p, f.s, 1.7)
    let fz = 3.0 * (1.0 - ab(n3(x * 0.12, 0.0, f.s)) * 2.2) + 0.9 * n3(x * 0.4, p.y * 0.1, f.s) + 0.5 * out - 0.2 * sst(0.2, 0.0, edge) - 0.16 * p.y
    let lip = h * 0.66 + 0.6 * n3(x * 0.2, 5.0, f.s)
    let d = (p.z - fz) * 0.85 - 0.2 * f3(p.x * 0.9, p.y * 0.9, p.z * 0.9, 3u32)
    d = bloodshot.sdf_smax_quad(d, (p.y - lip) * 0.66 + (p.z - fz) * 0.70 - 0.4 * n3(x * 0.4, p.z * 0.4, 0.0), 0.8)
    bloodshot.sdf_smax_quad(d, p.y - h, 1.2)
}
priv fn far_ink(f: F, p: bloodshot.V3, n: bloodshot.V3) -> bloodshot.V3 {
    let (_o, edge, c) = beds(p, f.s, 1.7)
    let k = mixv(v(0.60, 0.59, 0.57), v(0.42, 0.44, 0.48), 0.5 + f3(p.x * 0.12, p.y * 0.2, 1.0, 3u32))
    k = mixv(k, v(0.30, 0.27, 0.22), 0.6 * sst(0.05, 0.4, f3(p.x * 0.7, p.y * 0.09, 5.0, 3u32)))
    k = mixv(k, v(0.20, 0.21, 0.26), 0.6 * sst(0.22, 0.04, edge) * sst(-0.2, 0.2, n3(p.x * 0.5, c * 3.0, 0.0)))
    k = mixv(k, v(0.10, 0.12, 0.12), sst(1.0, 0.1, p.y))
    let turf = mixv(v(0.10, 0.135, 0.075), v(0.20, 0.20, 0.10), 0.5 + f3(p.x * 0.15, p.y * 0.3, 0.0, 3u32))
    mixv(k, turf, sst(0.50, 0.66, n.y + 0.22 * n3(p.x * 0.4, p.y * 0.4, 0.0)) * sst(1.0, 2.0, p.y))
}

priv fn model(mut k: Kit, card: u32) fails { bloodshot.Error } {
    if card <= 2u32 {
        let f = F { kind: card.to_u64(), s: 3.0 + 10.0 * card.to_f32() }
        let w = if card == 0u32 { 25.0f32 } else if card == 1u32 { 23.0 } else { 14.5 }
        let t = if card == 0u32 { 25.0f32 } else if card == 1u32 { 19.0 } else { 25.0 }
        k.sdf(SOLID, f, v(-w, -1.2, -9.0), v(w, t, 8.5), 0.105, |p, n| chalk(f, p, n))?
        k.sward(0, 0.17, 0.40, 0.070)
    } else if card <= 5u32 {
        let id = card.to_f32() - 2.0
        let f = F { kind: 3, s: id }
        let w = if card == 3u32 { 36.0f32 } else if card == 4u32 { 27.0 } else { 37.0 }
        let t = if card == 3u32 { 34.0f32 } else if card == 4u32 { 29.0 } else { 13.0 }
        k.sdf(CLOUD, f, v(-w, -4.0, -10.0), v(w, t, 10.0), 0.24, |p, n| cloud_ink(f, p, n, t * 0.8))?
    } else if card <= 7u32 {
        let f = F { kind: 4, s: card.to_f32() * 3.7 }
        k.sdf(WATER, f, v(-8.0, -0.3, -1.4), v(8.0, 1.7, 1.9), 0.026, |p, n| {
            let h = crest(p.x, f.s)
            let deep = mixv(v(0.030, 0.105, 0.115), v(0.13, 0.36, 0.33), sst(0.15, 0.95, p.y / mx(0.2, h)))
            mixv(deep, v(0.80, 0.84, 0.82), foam_at(p, f.s, h))
        })?
    } else if card == 8u32 {
        let f = F { kind: 5, s: 2.0 }
        k.sdf(SOLID, f, v(-9.2, -0.6, -4.0), v(9.2, 3.8, 5.2), 0.045, |p, n| {
            let c = mixv(v(0.10, 0.11, 0.135), v(0.21, 0.21, 0.23), 0.5 + f3(p.x * 0.5, p.y * 2.0, p.z * 0.5, 3u32))
            c = mixv(c, v(0.36, 0.30, 0.12), 0.8 * sst(0.12, 0.40, f3(p.x * 1.1 + 8.0, p.y, p.z * 1.1, 3u32)) * sst(0.9, 1.6, p.y))
            let weed = sst(1.15, 0.45, p.y + 0.5 * n3(p.x * 0.8, 0.0, p.z * 0.8))
            c = mixv(c, mixv(v(0.065, 0.085, 0.022), v(0.16, 0.13, 0.03), 0.5 + n3(p.x * 2.0, p.y * 2.0, p.z * 2.0)), weed * sst(-0.1, 0.5, n.y))
            mixv(c, v(0.62, 0.62, 0.58), 0.75 * sst(0.33, 0.45, n3(p.x * 5.0, p.y * 5.0, p.z * 5.0)) * sst(0.5, 0.9, p.y) * sst(1.6, 1.0, p.y))
        })?
        k.ink(0.16, 0.30, 0.33); k.vary = 0.1
        for i in 0..7u64 { let x = -6.0 + 2.0 * i.to_f32() + 0.7 * sr(i + 50); k.el(WATER, x, 0.45 + 0.16 * i.to_f32() * 0.5 + 0.25 * rnd(i + 70), 3.1 + 0.4 * sr(i + 60), 0.9 + 0.5 * rnd(i + 80), 0.07, 0.8) }
    } else if card <= 11u32 {
        let f = F { kind: 6, s: card.to_f32() - 8.0 }
        k.sdf(SOLID, f, v(-43.0, -1.0, -12.0), v(43.0, 15.0, 7.0), 0.17, |p, n| far_ink(f, p, n))?
    }
}
