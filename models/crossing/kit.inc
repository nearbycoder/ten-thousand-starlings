/// Cards for act 5, The Crossing. One film, many models: `--set card=N`.
/// `--set pass=0` paint and soft light, `--set pass=1` masks (R lit, G translucent, B solid).
/// The camera is a very long lens, square on. One unit is one metre, y = 0 is the water.
namespace bloodshot.NSNAME

priv fn v(x: f32, y: f32, z: f32) -> bloodshot.V3 { bloodshot.v3(x, y, z) }
priv fn c01(x: f32) -> f32 { ui.clamp01(x) }
priv fn mixf(a: f32, b: f32, t: f32) -> f32 { a + (b - a) * t }
priv fn sst(a: f32, b: f32, x: f32) -> f32 { let t = ui.clamp01((x - a) / (b - a)); t * t * (3.0 - 2.0 * t) }
priv fn powf(a: f32, b: f32) -> f32 { if a <= 0.0 { 0.0 } else { std.f32.pow(a, b) } }
priv fn sinf(a: f32) -> f32 { std.f32.sin(a) }
priv fn cosf(a: f32) -> f32 { std.f32.cos(a) }
priv const NZ: bloodshot.Noise = bloodshot.Noise { seed: 1971u32 }

// The paint box. Index = slot in Kit.meshes.
priv const BLACK: u64 = 0
priv const BOOT: u64 = 1
priv const WHITE: u64 = 2
priv const CREAM: u64 = 3
priv const RED: u64 = 4
priv const LIT: u64 = 5
priv const LITDIM: u64 = 6
priv const GLASS: u64 = 7
priv const WOOD: u64 = 8
priv const ROPE: u64 = 9
priv const IRON: u64 = 10
priv const RUST: u64 = 11
priv const CANVAS: u64 = 12
priv const LAMP: u64 = 13
priv const BRASS: u64 = 14
priv const STONE: u64 = 15
priv const LEAF: u64 = 16
priv const BARK: u64 = 17
priv const SKIN: u64 = 18
priv const COAT: u64 = 19
priv const TEAL: u64 = 20
priv const TILE: u64 = 21
priv const PALE: u64 = 22
priv const WATER: u64 = 23
priv const REDLAMP: u64 = 24
priv const NET: u64 = 25
priv const HIDE: u64 = 26
priv const REED: u64 = 27
priv const CLIFF: u64 = 28
priv const OLIVE: u64 = 29
priv const LIME: u64 = 30
priv const NMAT: u64 = 31

@derive(Copy)
priv struct Pig { r: f32, g: f32, b: f32, rough: f32, metal: f32, emit: f32, trans: f32, vary: f32, freq: f32 }
priv fn pg(r: f32, g: f32, b: f32, rough: f32, metal: f32, emit: f32, trans: f32, vary: f32, freq: f32) -> Pig {
    Pig { r, g, b, rough, metal, emit, trans, vary, freq }
}
priv fn pig(i: u64) -> Pig {
    let t: [Pig; 31] = [
        pg(0.030, 0.036, 0.050, 0.42, 0.0, 0.0, 0.0, 0.55, 0.45)
        pg(0.200, 0.036, 0.026, 0.62, 0.0, 0.0, 0.0, 0.60, 0.70)
        pg(0.620, 0.610, 0.570, 0.46, 0.0, 0.0, 0.0, 0.22, 0.50)
        pg(0.560, 0.420, 0.230, 0.50, 0.0, 0.0, 0.0, 0.25, 0.50)
        pg(0.480, 0.075, 0.035, 0.44, 0.0, 0.0, 0.0, 0.30, 0.60)
        pg(1.000, 0.560, 0.170, 0.30, 0.0, 1.0, 0.0, 0.18, 0.80)
        pg(0.620, 0.290, 0.085, 0.30, 0.0, 0.42, 0.0, 0.30, 0.90)
        pg(0.030, 0.050, 0.070, 0.12, 0.0, 0.0, 0.0, 0.25, 0.50)
        pg(0.230, 0.125, 0.060, 0.66, 0.0, 0.0, 0.0, 0.45, 1.60)
        pg(0.250, 0.190, 0.110, 0.88, 0.0, 0.0, 0.15, 0.30, 3.00)
        pg(0.070, 0.075, 0.085, 0.50, 0.6, 0.0, 0.0, 0.45, 1.20)
        pg(0.240, 0.095, 0.036, 0.84, 0.1, 0.0, 0.0, 0.75, 0.80)
        pg(0.520, 0.440, 0.320, 0.90, 0.0, 0.0, 0.70, 0.22, 0.35)
        pg(1.000, 0.840, 0.520, 0.30, 0.0, 1.0, 0.0, 0.05, 1.00)
        pg(0.520, 0.330, 0.100, 0.34, 0.9, 0.0, 0.0, 0.30, 3.00)
        pg(0.330, 0.250, 0.180, 0.90, 0.0, 0.0, 0.0, 0.55, 0.16)
        pg(0.060, 0.110, 0.035, 0.72, 0.0, 0.0, 0.55, 0.65, 0.60)
        pg(0.150, 0.095, 0.060, 0.90, 0.0, 0.0, 0.0, 0.50, 1.20)
        pg(0.560, 0.330, 0.230, 0.60, 0.0, 0.0, 0.20, 0.10, 6.00)
        pg(0.600, 0.360, 0.045, 0.62, 0.0, 0.0, 0.12, 0.16, 5.00)
        pg(0.040, 0.170, 0.180, 0.50, 0.0, 0.0, 0.0, 0.40, 0.70)
        pg(0.420, 0.160, 0.080, 0.82, 0.0, 0.0, 0.0, 0.40, 1.10)
        pg(0.700, 0.610, 0.480, 0.86, 0.0, 0.0, 0.0, 0.25, 0.40)
        pg(0.055, 0.095, 0.140, 0.16, 0.0, 0.0, 0.30, 0.35, 0.50)
        pg(1.000, 0.130, 0.050, 0.30, 0.0, 1.0, 0.0, 0.05, 1.00)
        pg(0.060, 0.150, 0.130, 0.92, 0.0, 0.0, 0.45, 0.45, 1.40)
        pg(0.050, 0.060, 0.075, 0.30, 0.0, 0.0, 0.0, 0.50, 0.50)
        pg(0.330, 0.250, 0.090, 0.80, 0.0, 0.0, 0.65, 0.45, 1.20)
        pg(0.560, 0.330, 0.180, 0.92, 0.0, 0.0, 0.0, 0.75, 0.12)
        pg(0.110, 0.135, 0.050, 0.76, 0.0, 0.0, 0.45, 0.70, 0.70)
        pg(0.740, 0.650, 0.520, 0.88, 0.0, 0.0, 0.0, 0.34, 0.45)
    ]
    t[i]
}

priv struct Kit { meshes: Vec<bloodshot.Mesh3D>, cx: f32, cy: f32, h: f32 }
priv fn new_kit(cx: f32, cy: f32, h: f32) -> Kit {
    let ms = Vec.with_capacity<bloodshot.Mesh3D>(NMAT)
    for _i in 0..NMAT { ms.push(bloodshot.Mesh3D {}) }
    Kit { meshes: move ms, cx, cy, h }
}
priv fn Kit.bx(mut k: Kit, m: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32) {
    k.meshes[m].push_box(v(x0, y0, z0), v(x1, y1, z1), 1.0)
}
priv fn Kit.bb(mut k: Kit, m: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32, r: f32) {
    k.meshes[m].push_beveled_aabb(v(x0, y0, z0), v(x1, y1, z1), r, 2)
}
priv fn Kit.tb(mut k: Kit, m: u64, a: bloodshot.V3, b: bloodshot.V3, r0: f32, r1: f32) {
    k.meshes[m].push_tube(a, b, bloodshot.TubeOptions { r0, r1, segments: 14, cap: true })
}
priv fn Kit.ln(mut k: Kit, m: u64, a: bloodshot.V3, b: bloodshot.V3, r: f32) {
    k.meshes[m].push_tube(a, b, bloodshot.TubeOptions { r0: r, r1: r, segments: 6, cap: true })
}
priv fn Kit.cb(mut k: Kit, m: u64, a: bloodshot.V3, b: bloodshot.V3, sag: f32, r: f32) {
    k.meshes[m].push_cable(a, b, bloodshot.CableOptions { sag, radius: r, steps: 14, segments: 6 })
}
priv fn Kit.sp(mut k: Kit, m: u64, x: f32, y: f32, z: f32, r: f32) {
    k.meshes[m].push_mesh(bloodshot.Mesh3D.icosphere(r, 3u32), bloodshot.Transform3D.at(v(x, y, z)))
}
priv fn Kit.el(mut k: Kit, m: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32) {
    k.meshes[m].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 4u32), bloodshot.Transform3D.at(v(x, y, z)).scaled(rx, ry, rz))
}
/// A round thing facing the camera: porthole glass, lamp face.
priv fn Kit.dot(mut k: Kit, m: u64, x: f32, y: f32, z: f32, r: f32, d: f32) {
    k.meshes[m].push_tube(v(x, y, z - d), v(x, y, z), bloodshot.TubeOptions { r0: r, r1: r, segments: 18, cap: true })
}
priv fn Kit.ringz(mut k: Kit, m: u64, x: f32, y: f32, z: f32, major: f32, minor: f32) {
    k.meshes[m].push_mesh(bloodshot.mesh_torus(major, minor, 28, 8), bloodshot.Transform3D.at(v(x, y, z)).pitch(std.f32.PI * 0.5))
}
priv fn Kit.port(mut k: Kit, lit: bool, x: f32, y: f32, z: f32, r: f32) {
    k.dot(if lit { LIT } else { GLASS }, x, y, z + 0.16, r, 0.6)
    k.ringz(BRASS, x, y, z + 0.17, r, r * 0.18)
}
/// Window with frame and one mullion.
priv fn Kit.win(mut k: Kit, m: u64, frame: u64, x: f32, y: f32, z: f32, w: f32, h: f32) {
    k.bx(m, x - w * 0.5, y, z - 0.1, x + w * 0.5, y + h, z + 0.015)
    let f = 0.055f32
    k.bx(frame, x - w * 0.5 - f, y - f, z, x - w * 0.5, y + h + f, z + 0.06)
    k.bx(frame, x + w * 0.5, y - f, z, x + w * 0.5 + f, y + h + f, z + 0.06)
    k.bx(frame, x - w * 0.5, y + h, z, x + w * 0.5, y + h + f, z + 0.06)
    k.bx(frame, x - w * 0.5 - f, y - f * 1.6, z, x + w * 0.5 + f, y, z + 0.10)
}
/// Ship's rail: posts and three wires, following a straight run.
priv fn Kit.rail(mut k: Kit, m: u64, a: bloodshot.V3, b: bloodshot.V3, h: f32, step: f32, wires: u64) {
    let n = std.num.max<f32>(1.0, std.f32.round(b.sub(a).length() / step)).to_u64()
    for i in 0..n + 1 {
        let p = a.lerp(b, i.to_f32() / n.to_f32())
        k.ln(m, p, p.add(v(0.0, h, 0.0)), 0.032)
    }
    for j in 0..wires {
        let y = h * (j.to_f32() + 1.0) / wires.to_f32()
        k.ln(m, a.add(v(0.0, y, 0.0)), b.add(v(0.0, y, 0.0)), if j + 1 == wires { 0.042 } else { 0.02 })
    }
}

@derive(Copy)
priv struct Hull {
    xs: f32         // stern at the water
    xb: f32         // bow at the water
    low: f32        // lowest y drawn
    beam: f32       // half beam
    deck: f32       // sheer height amidships
    bow_up: f32     // extra sheer at the bow
    stern_up: f32
    rake: f32       // how far the stem leans out at the deck
    counter: f32    // how far the stern leans out
    fine: f32       // bow fineness, bigger is blunter
    sfull: f32      // stern fullness
}
priv fn Hull.sheer(h: Hull, u: f32) -> f32 {
    h.deck + h.bow_up * powf(c01((u - 0.45) / 0.55), 2.2) + h.stern_up * powf(c01((0.35 - u) / 0.35), 2.0)
}
priv fn Hull.at(h: Hull, u: f32, t: f32, side: f32) -> bloodshot.V3 {
    let y = mixf(h.low, h.sheer(u), t)
    let ht = c01(y / h.deck)
    let bow = powf(c01((u - 0.60) / 0.40), 3.0)
    let aft = powf(c01((0.25 - u) / 0.25), 2.5)
    let x = mixf(h.xs, h.xb, u) + bow * h.rake * powf(ht, 0.8) - aft * h.counter * powf(ht, 1.6)
    // Plan curve: fuller at the deck, finer at the water.
    let ef = powf(c01((1.0 - u) / 0.42), mixf(1.25, 0.62, ht) / h.fine)
    let es = powf(c01(u / 0.22), mixf(1.0, 0.45, ht) / h.sfull)
    let w = h.beam * std.num.min<f32>(1.0, ef) * std.num.min<f32>(1.0, es)
    let tumble = mixf(0.82, 1.0, powf(c01((y - h.low) / (h.deck * 0.7 - h.low)), 0.6))
    v(x, y, side * w * tumble)
}
/// Skin of the hull between two height fractions, both sides.
priv fn Hull.tof(h: Hull, u: f32, a: f32) -> f32 { if a > 50.0 { a - 100.0 } else { (a - h.low) / (h.sheer(u) - h.low) } }
priv fn Hull.pt(h: Hull, u: f32, a: f32) -> bloodshot.V3 { h.at(u, h.tof(u, a), 1.0) }
priv fn Hull.u_of(h: Hull, x: f32, a: f32) -> f32 {
    let lo = 0.0f32; let hi = 1.0f32
    for _i in 0..18 { let m = 0.5 * (lo + hi); if h.pt(m, a).x < x { lo = m } else { hi = m } }
    0.5 * (lo + hi)
}
priv fn Hull.z_at(h: Hull, x: f32, a: f32) -> f32 { h.pt(h.u_of(x, a), a).z }
/// A strake or painted line along the hull. Heights above 100 are fractions of the sheer.
priv fn Kit.strake(mut k: Kit, m: u64, h: Hull, a: f32, u0: f32, u1: f32, r: f32) {
    let ks = Vec.with_capacity<bloodshot.Sweep3D>(64)
    for i in 0..61 { ks.push(bloodshot.section3d(h.pt(mixf(u0, u1, i.to_f32() / 60.0), a), r, r)) }
    k.meshes[m].sweep(ks.view_of(), v(0.0, 1.0, 0.0), 8, 2)
}
priv fn Kit.hull(mut k: Kit, m: u64, h: Hull, a0: f32, a1: f32, grow: f32) {
    let nx = 120u64
    let nt = 14u64
    let me = bloodshot.Mesh3D {}
    for s in 0..2 {
        let side = if s == 0 { 1.0f32 } else { -1.0f32 }
        let base = me.positions.len()
        for i in 0..nx + 1 {
            let q = i.to_f32() / nx.to_f32()
            let u = q
            for j in 0..nt + 1 {
                let t = mixf(h.tof(u, a0), h.tof(u, a1), j.to_f32() / nt.to_f32())
                let p = h.at(u, t, side)
                let du = h.at(std.num.min<f32>(1.0, u + 0.004), t, side).sub(h.at(std.num.max<f32>(0.0, u - 0.004), t, side))
                let dt = h.at(u, t + 0.01, side).sub(h.at(u, t - 0.01, side))
                let n = du.cross(dt).mul(side).unit()
                let n2 = if n.length() < 0.5 { v(0.0, 0.0, side) } else { n }
                me.vertex(p.add(n2.mul(grow)), n2, u * 40.0, t * 6.0)
            }
        }
        let w = nt + 1
        for i in 0..nx { for j in 0..nt {
            let a = base + i * w + j
            if s == 0 {
                me.triangle(a, a + w, a + w + 1); me.triangle(a, a + w + 1, a + 1)
            } else {
                me.triangle(a, a + w + 1, a + w); me.triangle(a, a + 1, a + w + 1)
            }
        } }
    }
    k.meshes[m].push_mesh(me, bloodshot.Transform3D {})
}
/// Deck planking following the sheer.
priv fn Kit.deck(mut k: Kit, m: u64, h: Hull, drop: f32) {
    let me = bloodshot.Mesh3D {}
    let n = 60u64
    for i in 0..n + 1 {
        let u = i.to_f32() / n.to_f32()
        let a = h.at(u, 1.0, 1.0); let b = h.at(u, 1.0, -1.0)
        me.vertex(v(a.x, a.y - drop, a.z), v(0.0, 1.0, 0.0), u, 0.0)
        me.vertex(v(b.x, b.y - drop, b.z), v(0.0, 1.0, 0.0), u, 1.0)
    }
    for i in 0..n { let a = i * 2; me.triangle(a, a + 2, a + 3); me.triangle(a, a + 3, a + 1) }
    k.meshes[m].push_mesh(me, bloodshot.Transform3D {})
}
/// Rail along the sheer of a hull between two stations.
priv fn Kit.sheer_rail(mut k: Kit, m: u64, h: Hull, u0: f32, u1: f32, posts: u64, ht: f32, wires: u64) {
    for i in 0..posts {
        let a = h.at(mixf(u0, u1, i.to_f32() / posts.to_f32()), 1.0, 1.0)
        let b = h.at(mixf(u0, u1, (i.to_f32() + 1.0) / posts.to_f32()), 1.0, 1.0)
        k.ln(m, a, a.add(v(0.0, ht, 0.0)), 0.034)
        if i + 1 == posts { k.ln(m, b, b.add(v(0.0, ht, 0.0)), 0.034) }
        for j in 0..wires {
            let y = ht * (j.to_f32() + 1.0) / wires.to_f32()
            k.ln(m, a.add(v(0.0, y, 0.0)), b.add(v(0.0, y, 0.0)), if j + 1 == wires { 0.045 } else { 0.022 })
        }
    }
}
/// A lamp in a cage with a hood.
priv fn Kit.lamp(mut k: Kit, m: u64, x: f32, y: f32, z: f32, r: f32) {
    k.sp(m, x, y, z, r)
    k.tb(IRON, v(x, y + r * 0.7, z), v(x, y + r * 1.5, z), r * 1.5, r * 0.4)
}

/// Bulbs on a sagging wire.
priv fn Kit.festoon(mut k: Kit, a: bloodshot.V3, b: bloodshot.V3, sag: f32, step: f32, r: f32) {
    k.cb(IRON, a, b, sag, 0.022)
    let n = std.f32.round(b.sub(a).length() / step).to_u64()
    for i in 1..n {
        let t = i.to_f32() / n.to_f32()
        let p = a.lerp(b, t).sub(v(0.0, sag * 4.0 * t * (1.0 - t) + r * 1.1, 0.0))
        k.sp(LAMP, p.x, p.y, p.z, r)
    }
}
priv fn hsh(i: u64, j: u64) -> f32 { NZ.hash2(i.to_i32(), j.to_i32()) }
priv fn litpick(i: u64, j: u64, dark: f32) -> u64 {
    let r = hsh(i, j)
    if r < dark { GLASS } else if r < dark + 0.22 { LITDIM } else { LIT }
}
/// Lifeboat hung from two davits.
priv fn Kit.lifeboat(mut k: Kit, x: f32, y: f32, z: f32, len: f32) {
    let h = Hull { xs: x - len * 0.46, xb: x + len * 0.46, low: y, beam: 0.95, deck: y + 1.05, bow_up: 0.32, stern_up: 0.32, rake: 0.35, counter: 0.3, fine: 1.4, sfull: 0.9 }
    let me = bloodshot.Mesh3D {}
    let ks = Vec.with_capacity<bloodshot.Sweep3D>(12)
    for i in 0..9 {
        let t = i.to_f32() / 8.0
        let e = powf(c01(4.0 * t * (1.0 - t)), 0.55)
        ks.push(bloodshot.section3d(v(x - len * 0.5 + len * t, y + 0.72 + 0.28 * powf(2.0 * t - 1.0, 2.0), z), 0.10 + 0.62 * e, 0.12 + 0.85 * e))
    }
    me.sweep(ks.view_of(), v(0.0, 1.0, 0.0), 20, 5)
    k.meshes[WHITE].push_mesh(me, bloodshot.Transform3D {})
    let _ = h
    // canvas cover and grab line
    let ck = Vec.with_capacity<bloodshot.Sweep3D>(12)
    for i in 0..9 {
        let t = i.to_f32() / 8.0
        let e = powf(c01(4.0 * t * (1.0 - t)), 0.5)
        ck.push(bloodshot.section3d(v(x - len * 0.46 + len * 0.92 * t, y + 1.16 + 0.2 * powf(2.0 * t - 1.0, 2.0), z), 0.06 + 0.40 * e, 0.10 + 0.80 * e))
    }
    k.meshes[RED].sweep(ck.view_of(), v(0.0, 1.0, 0.0), 18, 5)
    for i in 0..6 {
        let t0 = 0.12 + 0.76 * i.to_f32() / 6.0
        let t1 = 0.12 + 0.76 * (i.to_f32() + 1.0) / 6.0
        k.cb(ROPE, v(x - len * 0.5 + len * t0, y + 0.86, z + 0.80), v(x - len * 0.5 + len * t1, y + 0.86, z + 0.80), 0.16, 0.025)
    }
    for s in 0..2 {
        let dx = if s == 0 { -0.32 * len } else { 0.32 * len }
        k.meshes[CREAM].sweep([
            bloodshot.section3d(v(x + dx, y - 0.7, z - 1.0), 0.11, 0.11), bloodshot.section3d(v(x + dx, y + 1.5, z - 0.95), 0.11, 0.11)
            bloodshot.section3d(v(x + dx, y + 2.45, z - 0.5), 0.09, 0.09), bloodshot.section3d(v(x + dx, y + 2.55, z + 0.05), 0.07, 0.07)
        ], v(1.0, 0.0, 0.0), 8, 6)
        k.ln(ROPE, v(x + dx, y + 2.5, z + 0.05), v(x + dx, y + 1.1, z + 0.05), 0.03)
        k.bb(IRON, x + dx - 0.09, y + 1.75, z - 0.05, x + dx + 0.09, y + 2.05, z + 0.15, 0.03)
    }
}
/// Cowl ventilator, its red mouth turned towards the wind and a little to us.
priv fn Kit.cowl(mut k: Kit, x: f32, y: f32, z: f32, r: f32, h: f32, dir: f32) {
    k.tb(CREAM, v(x, y, z), v(x, y + h * 0.72, z), r, r * 0.95)
    k.meshes[CREAM].push_mesh(bloodshot.Mesh3D.icosphere(r * 1.55, 4u32), bloodshot.Transform3D.at(v(x, y + h * 0.80, z)))
    let d = v(0.62 * dir, 0.10, 0.78).unit(); let o = v(x, y + h * 0.80, z)
    k.tb(CREAM, o.add(d.mul(r * 0.5)), o.add(d.mul(r * 1.75)), r * 1.45, r * 1.85)
    k.tb(RED, o.add(d.mul(r * 1.6)), o.add(d.mul(r * 1.78)), r * 1.62, r * 1.66)
    k.tb(BLACK, o.add(d.mul(r * 1.7)), o.add(d.mul(r * 1.80)), r * 1.1, r * 1.1)
}
/// A lump with its own relief: cloud, crown of leaves, rock, hide.
priv fn Kit.blob(mut k: Kit, m: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32, amp: f32, freq: f32, lvl: u32) {
    let s = bloodshot.Mesh3D.icosphere(1.0, lvl)
    for i in 0..s.positions.len() {
        let p = s.positions[i]
        let w = v(x + p.x * rx, y + p.y * ry, z + p.z * rz)
        let n = NZ.fbm3(w.x * freq, w.y * freq, w.z * freq, 5u32)
        let f = 1.0 + amp * n
        s.positions[i] = v(p.x * rx * f, p.y * ry * f, p.z * rz * f)
    }
    bloodshot.mesh_recompute_normals(mut s)
    k.meshes[m].push_mesh(s, bloodshot.Transform3D.at(v(x, y, z)))
}
/// Loose leaves through the skin of an ellipsoid. `flat` presses them level, like pine shelves.
priv fn Kit.leaves(mut k: Kit, m: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32, n: u64, size: f32, flat: f32, seed: u64) {
    for i in 0..n {
        let a = hsh(i, seed) * std.f32.TAU
        let cy = 2.0 * hsh(i, seed + 1) - 1.0
        let r = powf(hsh(i, seed + 2), 0.25) * (0.92 + 0.22 * hsh(i, seed + 3))
        let sy = std.f32.sqrt(std.num.max<f32>(0.0, 1.0 - cy * cy))
        let p = v(x + rx * r * sy * cosf(a), y + ry * r * cy, z + rz * r * sy * sinf(a))
        let q = hsh(i, seed + 4) * std.f32.TAU
        let tilt = (hsh(i, seed + 5) - 0.5) * 2.4 * (1.0 - flat)
        let d = v(cosf(q), tilt * 0.8 + (hsh(i, seed + 6) - 0.4) * 0.6, sinf(q) * 0.7).unit()
        let e = d.cross(v(0.3 * cosf(q * 3.0), 0.4, 1.0)).unit()
        let l = size * (0.6 + 0.8 * hsh(i, seed + 7)); let w = l * 0.36
        k.meshes[m].push_quad([p.sub(d.mul(l)), p.sub(e.mul(w)), p.add(d.mul(l)), p.add(e.mul(w))], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
    }
}
/// A sheet between two edges with a belly, for sails and cloths. Both faces are seen.
priv fn Kit.sheet(mut k: Kit, m: u64, a0: bloodshot.V3, a1: bloodshot.V3, b0: bloodshot.V3, b1: bloodshot.V3, belly: f32, scallop: f32, folds: f32) {
    let me = bloodshot.Mesh3D {}
    let nx = 44u64; let ny = 26u64
    for i in 0..nx + 1 { for j in 0..ny + 1 {
        let u = i.to_f32() / nx.to_f32(); let w = j.to_f32() / ny.to_f32()
        let arc = 4.0 * u * (1.0 - u)
        let p = a0.lerp(a1, u).lerp(b0.lerp(b1, u), w)
        let q = p.add(v(0.0, scallop * arc * w * w, belly * arc * sinf(w * 2.7) + folds * sinf(u * 42.0 + 2.0 * w) * (0.25 + 0.75 * w)))
        me.vertex(q, v(0.0, 0.0, 1.0), u, w)
    } }
    for i in 0..nx { for j in 0..ny { let a = i * (ny + 1) + j; me.triangle(a, a + 1, a + ny + 2); me.triangle(a, a + ny + 2, a + ny + 1) } }
    bloodshot.mesh_recompute_normals(mut me)
    k.meshes[m].push_mesh(me, bloodshot.Transform3D {})
}
priv fn Kit.sweep(mut k: Kit, m: u64, ks: [bloodshot.Sweep3D], sides: u64) { k.meshes[m].sweep(ks, v(0.0, 0.0, 1.0), sides, 6) }
priv fn se(x: f32, y: f32, z: f32, w: f32, d: f32) -> bloodshot.Sweep3D { bloodshot.section3d(v(x, y, z), w, d) }
