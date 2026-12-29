
// ---------------------------------------------------------------- the southern shore
/// A rock face from below the water to a skyline given by `h` and `rough`.
priv fn rock_face(mut k: Kit, m: u64, x0: f32, x1: f32, zf: f32, h: f32, dep: f32, seed: f32, ledge: f32, taper: f32) {
    let nx = 260u64; let ny = 90u64
    let me = bloodshot.Mesh3D {}
    for i in 0..nx + 1 { for j in 0..ny + 1 {
        let u = i.to_f32() / nx.to_f32(); let t = j.to_f32() / ny.to_f32()
        let x = mixf(x0, x1, u)
        let e = powf(c01(4.0 * u * (1.0 - u)), taper)
        let sky = h * e * (0.74 + 0.42 * NZ.fbm2(x * 0.055 + seed, 2.0, 4u32) + 0.05 * NZ.fbm2(x * 0.6, seed, 3u32))
        let y = mixf(-1.5, sky, t)
        let gully = NZ.ridged2(x * 0.11 + seed + 0.25 * NZ.fbm2(y * 0.12, seed, 2u32), y * 0.018, 4u32)
        let str = y / ledge + 0.9 * NZ.fbm2(x * 0.05, seed + 5.0, 3u32)
        let f = str - std.f32.floor(str); let step = std.f32.floor(str) + sst(0.62, 1.0, f)
        let z = zf - dep * (0.55 * step * ledge / std.num.max<f32>(h, 0.1) + 0.45 * t * t) + 2.4 * (gully - 0.5) + 0.7 * NZ.fbm3(x * 0.5, y * 0.8, seed, 4u32)
        me.vertex(v(x + 0.5 * NZ.fbm3(x * 0.4, y * 0.4, seed + 3.0, 3u32), y, z), v(0.0, 0.0, 1.0), u, t)
    } }
    for i in 0..nx { for j in 0..ny { let a = i * (ny + 1) + j; me.triangle(a, a + ny + 1, a + ny + 2); me.triangle(a, a + ny + 2, a + 1) } }
    bloodshot.mesh_recompute_normals(mut me)
    // green on the shelves and along the top
    for i in 0..1500 {
        let c = (hsh(i, 1) * nx.to_f32()).to_u64(); let r = if i % 3 == 0 { ny } else { (hsh(i, 2) * ny.to_f32()).to_u64() }
        let q = c * (ny + 1) + r
        let n = me.normals[q]; let p = me.positions[q]
        if p.y < 1.6 { continue }
        if r != ny && n.y < 0.42 { continue }
        let s = (0.35 + 0.8 * hsh(i, 3)) * (if r == ny { 1.0 } else { 0.7 })
        k.leaves(if hsh(i, 4) > 0.45 { OLIVE } else { LEAF }, p.x, p.y + s * 0.25, p.z + 0.1, s, s * 0.55, s * 0.7, 34, 0.16, 0.3, i * 13)
    }
    k.meshes[m].push_mesh(me, bloodshot.Transform3D {})
}
priv fn boulders(mut k: Kit, x0: f32, x1: f32, z: f32, n: u64, r: f32, seed: u64) {
    for i in 0..n { let q = r * (0.35 + 0.9 * powf(hsh(i, seed), 2.0)); k.blob(CLIFF, mixf(x0, x1, hsh(i, seed + 1)), -0.25 + 0.2 * q, z + 1.6 * hsh(i, seed + 2), q * 1.35, q * 0.85, q, 0.5, 1.2 / q, 4u32) }
}
/// Umbrella pine: a bare leaning trunk and flat shelves of needles.
priv fn pine(mut k: Kit, x: f32, y: f32, z: f32, h: f32, lean: f32, seed: u64) {
    let tx = x + lean
    k.sweep(BARK, [se(x, y - 0.4, z, 0.045 * h, 0.045 * h), se(x + lean * 0.15, y + h * 0.22, z, 0.030 * h, 0.030 * h), se(x + lean * 0.62, y + h * 0.48, z, 0.026 * h, 0.026 * h), se(tx, y + h * 0.70, z, 0.020 * h, 0.020 * h)], 14)
    for i in 0..9 {
        let a = i.to_f32() / 9.0 * std.f32.TAU + hsh(i, seed); let r = h * (0.20 + 0.17 * hsh(i, seed + 1)); let yy = y + h * (0.80 + 0.12 * hsh(i, seed + 2) - 0.05 * absf2(cosf(a)))
        let px = tx + r * cosf(a) * 1.25; let pz = z + r * sinf(a) * 0.7
        let s0 = 0.55 + 0.18 * hsh(i, seed + 4)
        k.sweep(BARK, [se(mixf(x + lean * 0.62, tx, s0), y + h * mixf(0.48, 0.70, s0), z, 0.013 * h, 0.013 * h), se(mixf(tx, px, 0.4), y + h * 0.72, mixf(z, pz, 0.4), 0.010 * h, 0.010 * h), se(px, yy, pz, 0.004 * h, 0.004 * h)], 8)
        let rx = h * (0.13 + 0.05 * hsh(i, seed + 3))
        k.blob(LEAF, px, yy + 0.015 * h, pz, rx, rx * 0.30, rx * 0.8, 0.5, 3.2 / rx, 4u32)
        k.leaves(if i % 3 == 0 { OLIVE } else { LEAF }, px, yy + 0.02 * h, pz, rx * 1.08, rx * 0.38, rx * 0.86, 900, 0.020 * h, 0.45, seed * 31 + i * 97)
    }
    for i in 0..5 { let px = tx + (i.to_f32() - 2.0) * h * 0.10; let rx = h * 0.13; let yy = y + h * (0.93 - 0.012 * absf2(i.to_f32() - 2.0) * absf2(i.to_f32() - 2.0)); k.blob(LEAF, px, yy, z, rx, rx * 0.30, rx, 0.5, 3.2 / rx, 4u32); k.leaves(LEAF, px, yy + 0.01 * h, z, rx * 1.1, rx * 0.40, rx, 900, 0.019 * h, 0.45, seed * 57 + i * 71) }
}
priv fn absf2(x: f32) -> f32 { if x < 0.0 { -x } else { x } }
priv fn cypress(mut k: Kit, x: f32, y: f32, z: f32, h: f32, seed: u64) {
    k.tb(BARK, v(x, y - 0.3, z), v(x, y + h * 0.2, z), 0.02 * h, 0.015 * h)
    for i in 0..9 { let t = i.to_f32() / 8.0; let r = h * 0.092 * powf(c01(1.0 - powf(absf2(t - 0.30) / 0.72, 2.0)), 0.7) + 0.012 * h
        let cx = x + 0.012 * h * sinf(i.to_f32() * 2.1 + seed.to_f32())
        k.blob(LEAF, cx, y + h * mixf(0.12, 0.92, t), z, r, h * 0.085, r, 0.45, 2.6 / r, 4u32)
        k.leaves(if i % 3 == 1 { OLIVE } else { LEAF }, cx, y + h * mixf(0.12, 0.93, t), z, r * 1.12, h * 0.092, r * 1.12, 620, 0.016 * h, 0.0, seed * 91 + i * 37) }
}
priv fn palm(mut k: Kit, x: f32, y: f32, z: f32, h: f32, lean: f32, seed: u64) {
    let n = 7u64; let ks = Vec.with_capacity<bloodshot.Sweep3D>(8)
    for i in 0..n { let t = i.to_f32() / (n - 1).to_f32(); ks.push(se(x + lean * t * t, y - 0.2 + (h + 0.2) * t, z, mixf(0.030, 0.019, t) * h + 0.02, mixf(0.030, 0.019, t) * h + 0.02)) }
    k.meshes[BARK].sweep(ks.view_of(), v(0.0, 0.0, 1.0), 14, 6)
    for i in 0..26 { let t = (i.to_f32() + 0.5) / 26.0; k.meshes[BARK].push_mesh(bloodshot.mesh_torus(mixf(0.031, 0.020, t) * h + 0.02, 0.035, 16, 6), bloodshot.Transform3D.at(v(x + lean * t * t, y + h * t, z))) }
    let o = v(x + lean, y + h, z)
    k.blob(OLIVE, o.x, o.y - 0.02 * h, o.z, 0.045 * h, 0.06 * h, 0.045 * h, 0.3, 4.0, 3u32)
    for i in 0..7 { k.sp(BARK, o.x + 0.03 * h * cosf(i.to_f32() * 0.9), o.y - 0.035 * h, o.z + 0.03 * h * sinf(i.to_f32() * 0.9), 0.016 * h) }
    for i in 0..24 {
        let a = i.to_f32() / 24.0 * std.f32.TAU + 0.5 * hsh(i, seed); let up = 0.95 * hsh(i, seed + 1) - 0.10; let l = h * (0.34 + 0.10 * hsh(i, seed + 2))
        let d = v(cosf(a), 0.0, sinf(a) * 0.8)
        let prev = o
        for s in 1..15 { let t = s.to_f32() / 14.0
            let p = o.add(d.mul(l * t * (1.0 - 0.12 * t))).add(v(0.0, l * (up * 0.85 * t - (0.55 + 0.45 * up) * t * t), 0.0))
            k.ln(OLIVE, prev, p, 0.010 * (1.3 - t))
            let ax = p.sub(prev).unit(); let side = ax.cross(v(0.0, 1.0, 0.0)).unit()
            let wl = l * 0.30 * powf(c01(sinf((0.12 + 0.86 * t) * std.f32.PI)), 0.6)
            for q in 0..4 { let sg = if q % 2 == 0 { 1.0f32 } else { -1.0f32 }; let b = prev.lerp(p, if q < 2 { 0.25 } else { 0.75 })
                let tip = b.add(side.mul(sg * wl * 0.62)).add(ax.mul(wl * 0.55)).add(v(0.0, -wl * 0.62, 0.0)); let w = ax.mul(0.0062 * h)
                k.meshes[if (i + s) % 4 == 0 { OLIVE } else { LEAF }].push_quad([b.sub(w), b.add(w), tip.add(w.mul(0.25)), tip.sub(w.mul(0.25))], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 }) }
            prev = p }
    }
}
priv fn cliffs() -> Kit {
    let k = new_kit(0.0, 15.5, 35.0)
    rock_face(mut k, CLIFF, -29.0, 30.0, -4.0, 27.0, 14.0, 3.0, 3.4, 0.30)
    rock_face(mut k, CLIFF, -33.0, 2.0, 2.0, 13.0, 7.0, 11.0, 2.4, 0.5)
    rock_face(mut k, CLIFF, 12.0, 33.0, 3.0, 9.0, 6.0, 23.0, 2.0, 0.5)
    boulders(mut k, -32.0, 32.0, 5.0, 34, 1.5, 3)
    pine(mut k, -12.0, 19.0, -9.0, 9.0, 1.4, 5); pine(mut k, 3.0, 20.5, -10.0, 10.0, -1.6, 9); pine(mut k, 14.0, 18.0, -9.0, 8.0, 1.2, 14)
    cypress(mut k, 9.0, 19.5, -9.0, 7.5, 4); cypress(mut k, -20.0, 16.5, -8.0, 6.5, 7)
    move k
}
priv fn headland() -> Kit {
    let k = new_kit(0.0, 9.5, 23.0)
    rock_face(mut k, CLIFF, -46.0, 46.0, -10.0, 19.0, 14.0, 41.0, 4.2, 0.55)
    rock_face(mut k, CLIFF, -30.0, 44.0, 0.0, 9.0, 8.0, 57.0, 2.6, 0.6)
    for i in 0..5 { pine(mut k, -18.0 + i.to_f32() * 8.2 + 3.0 * hsh(i, 3), 11.5 + 2.0 * hsh(i, 4), -13.0, 5.0 + 1.6 * hsh(i, 5), 0.6, 20 + i) }
    boulders(mut k, -40.0, 44.0, 4.0, 22, 1.2, 13)
    move k
}
/// A whitewashed house with a tiled roof, shutters and a little life in it.
priv fn house(mut k: Kit, x: f32, y: f32, z: f32, w: f32, h: f32, seed: u64) {
    let d = 3.4f32
    k.bb(if seed % 5 == 2 { CREAM } else { LIME }, x - w * 0.5, y - 3.0, z - d, x + w * 0.5, y + h, z, 0.10)
    let rh = 0.24 * w * 0.5 + 0.55
    let o = 0.28f32
    if seed % 4 != 3 {
        // ridge along the street; rows of tile rolls run down it
        let a = v(x - w * 0.5 - o, y + h - 0.08, z + o); let b = v(x + w * 0.5 + o, y + h - 0.08, z + o)
        let c = v(x + w * 0.5 + o, y + h + rh, z - d * 0.5); let e = v(x - w * 0.5 - o, y + h + rh, z - d * 0.5)
        k.meshes[TILE].push_quad([a, b, c, e], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
        let n = ((w + 2.0 * o) / 0.30).to_u64()
        for i in 0..n + 1 { let t = i.to_f32() / n.to_f32(); k.ln(TILE, a.lerp(b, t).add(v(0.0, 0.03, 0.02)), e.lerp(c, t).add(v(0.0, 0.03, 0.0)), 0.085) }
        k.ln(TILE, e.add(v(0.0, 0.06, 0.0)), c.add(v(0.0, 0.06, 0.0)), 0.13); k.bx(LIME, x - w * 0.5 - 0.05, y + h - 0.28, z - 0.1, x + w * 0.5 + 0.05, y + h - 0.12, z + 0.16)
    } else { k.bb(LIME, x - w * 0.5 - 0.1, y + h, z - d, x + w * 0.5 + 0.1, y + h + 0.5, z + 0.08, 0.05); k.bx(CLIFF, x - w * 0.5 + 0.1, y + h + 0.05, z - d + 0.2, x + w * 0.5 - 0.1, y + h + 0.42, z - 0.1)
        for i in 0..4 { k.ln(WOOD, v(x - w * 0.36 + i.to_f32() * w * 0.24, y + h + 0.4, z - 0.4), v(x - w * 0.36 + i.to_f32() * w * 0.24, y + h + 2.1, z - 0.4), 0.05) }
        k.bx(REED, x - w * 0.42, y + h + 2.05, z - 1.8, x + w * 0.42, y + h + 2.16, z + 0.1); k.leaves(LEAF, x, y + h + 2.2, z - 0.4, w * 0.45, 0.30, 0.8, 500, 0.12, 0.3, seed * 7) }
    // windows with shutters
    let cols = std.num.max<u64>(1, (w / 1.75).to_u64()); let rows = std.num.max<u64>(1, (h / 2.3).to_u64())
    for r in 0..rows { for c in 0..cols {
        let wx = x - w * 0.5 + w * (c.to_f32() + 0.5) / cols.to_f32() + 0.2 * (hsh(c, seed + r) - 0.5); let wy = y + 0.85 + r.to_f32() * 2.3
        if r == 0 && c == seed % cols { k.bx(if seed % 3 == 0 { TEAL } else { WOOD }, wx - 0.42, y, z - 0.05, wx + 0.42, y + 1.95, z + 0.04); k.bx(LIME, wx - 0.56, y + 1.95, z - 0.05, wx + 0.56, y + 2.12, z + 0.12); continue }
        let q = hsh(c * 3 + r, seed + 5)
        k.bx(if q > 0.80 { LIT } else if q > 0.68 { LITDIM } else { GLASS }, wx - 0.32, wy, z - 0.05, wx + 0.32, wy + 1.0, z + 0.02)
        let sh = if seed % 3 == 1 { TEAL } else if seed % 3 == 2 { WOOD } else { LEAF }
        if q < 0.22 { k.bx(sh, wx - 0.34, wy - 0.02, z, wx + 0.34, wy + 1.02, z + 0.06) } else { k.bx(sh, wx - 0.72, wy - 0.02, z, wx - 0.36, wy + 1.02, z + 0.06); k.bx(sh, wx + 0.36, wy - 0.02, z, wx + 0.72, wy + 1.02, z + 0.06) }
        k.bx(LIME, wx - 0.45, wy - 0.13, z, wx + 0.45, wy - 0.02, z + 0.13)
        if hsh(c + 9, seed + r) > 0.62 { k.leaves(LEAF, wx, wy - 0.02, z + 0.16, 0.42, 0.18, 0.14, 90, 0.08, 0.2, seed + c * 5); for g in 0..6 { k.sp(RED, wx - 0.32 + g.to_f32() * 0.13, wy + 0.12 * hsh(g, seed), z + 0.27, 0.045) } }
    } }
    if seed % 2 == 0 { k.bb(LIME, x + w * 0.22, y + h + 0.2, z - d * 0.62, x + w * 0.22 + 0.6, y + h + rh + 0.75, z - d * 0.62 + 0.6, 0.04); k.bx(TILE, x + w * 0.22 - 0.08, y + h + rh + 0.75, z - d * 0.62 - 0.08, x + w * 0.22 + 0.68, y + h + rh + 0.87, z - d * 0.62 + 0.68) }
}
priv fn village() -> Kit {
    let k = new_kit(0.0, 15.2, 34.0)
    rock_face(mut k, CLIFF, -33.0, 33.0, -13.0, 15.5, 6.0, 71.0, 3.0, 0.42)
    rock_face(mut k, CLIFF, -34.0, 34.0, 3.0, 4.6, 4.0, 83.0, 1.6, 0.30)
    // five terraces of houses climbing to the church
    let rows: [(f32, f32, f32, u64); 5] = [(13.2, -13.0, 16.0, 5), (10.4, -10.0, 21.0, 7), (7.6, -6.6, 25.0, 9), (4.9, -3.2, 27.5, 10), (2.4, 0.4, 28.5, 10)]
    for r in 0..5 { let (y, z, half, n) = rows[r]
        for i in 0..n {
            let sd = r * 17 + i * 5 + 1
            let step = 2.0 * half / n.to_f32(); let x = -half + step * (i.to_f32() + 0.5) + (hsh(i, sd) - 0.5) * 1.0
            if r == 0 && absf2(x - 3.0) < 5.0 { continue }
            if hsh(i, sd + 60) > 0.90 { cypress(mut k, x, y - 0.4, z - 0.5, 6.0 + 2.0 * hsh(i, 8), sd); continue }
            house(mut k, x, y + 0.7 * (hsh(i, sd + 2) - 0.5), z, step * (0.80 + 0.22 * hsh(i, sd + 3)), 2.6 + 2.6 * hsh(i, sd + 4), sd)
        } }
    // the church and its bell tower
    let bx = 5.6f32; let bz = -12.6f32
    k.bb(LIME, -2.6, 11.0, -20.0, 3.8, 20.2, bz, 0.12); k.meshes[TILE].push_quad([v(-3.0, 19.9, bz + 0.3), v(4.2, 19.9, bz + 0.3), v(0.6, 22.9, bz - 0.2), v(0.6, 22.9, bz - 0.2)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
    k.meshes[LIME].push_quad([v(-2.5, 20.0, bz + 0.34), v(3.7, 20.0, bz + 0.34), v(0.6, 22.4, bz + 0.34), v(0.6, 22.4, bz + 0.34)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
    k.dot(LITDIM, 0.6, 18.6, bz + 0.08, 0.72, 0.3); k.ringz(LIME, 0.6, 18.6, bz + 0.1, 0.80, 0.13); for i in 0..6 { let a = i.to_f32() * 1.047; k.ln(WOOD, v(0.6, 18.6, bz + 0.12), v(0.6 + 0.72 * cosf(a), 18.6 + 0.72 * sinf(a), bz + 0.12), 0.03) }
    k.bx(WOOD, -0.2, 13.0, bz - 0.1, 1.4, 15.6, bz + 0.06); k.dot(WOOD, 0.6, 15.6, bz + 0.05, 0.8, 0.2); k.ringz(LIME, 0.6, 15.6, bz + 0.06, 0.9, 0.12)
    k.bb(LIME, bx - 1.5, 10.0, bz - 3.0, bx + 1.5, 24.4, bz + 0.2, 0.08)
    for i in 0..4 { let yy = 14.6 + i.to_f32() * 2.9; k.bb(LIME, bx - 1.66, yy, bz - 3.1, bx + 1.66, yy + 0.24, bz + 0.36, 0.04) }
    k.bx(GLASS, bx - 0.24, 19.0, bz, bx + 0.24, 20.4, bz + 0.24)
    // open belfry: four piers, an arch, the bell against the sky
    for s in 0..2 { for q in 0..2 { let px = bx - 1.35 + s.to_f32() * 2.7; let pz = bz - 2.7 + q.to_f32() * 2.7; k.bb(LIME, px - 0.30, 24.4, pz - 0.30, px + 0.30, 27.4, pz + 0.30, 0.04) } }
    k.bb(LIME, bx - 1.7, 27.3, bz - 3.05, bx + 1.7, 27.9, bz + 0.35, 0.06)
    for i in 0..9 { let a = i.to_f32() / 8.0 * std.f32.PI; k.sp(LIME, bx + 1.02 * cosf(a), 26.4 + 0.95 * sinf(a), bz, 0.22) }
    k.meshes[BRASS].push_mesh(bloodshot.Mesh3D.lathe([bloodshot.profile3d(0.0, 0.0), bloodshot.profile3d(0.52, -0.02), bloodshot.profile3d(0.62, 0.0), bloodshot.profile3d(0.50, 0.12), bloodshot.profile3d(0.36, 0.55), bloodshot.profile3d(0.26, 0.86), bloodshot.profile3d(0.0, 0.92)], 40), bloodshot.Transform3D.at(v(bx, 25.0, bz - 1.35))); k.ln(IRON, v(bx, 25.9, bz - 1.35), v(bx, 27.4, bz - 1.35), 0.07); k.sp(IRON, bx, 24.92, bz - 1.35, 0.13)
    for f in 0..4 { let ang = [(-1.75f32, 0.4f32, 1.75f32, 0.4f32), (1.75f32, 0.4f32, 1.75f32, -3.1f32), (1.75f32, -3.1f32, -1.75f32, -3.1f32), (-1.75f32, -3.1f32, -1.75f32, 0.4f32)][f]; let (ax, az, cx, cz) = ang
        k.meshes[TILE].push_quad([v(bx + ax, 27.9, bz + az), v(bx + cx, 27.9, bz + cz), v(bx, 31.0, bz - 1.35), v(bx, 31.0, bz - 1.35)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 }) }
    k.ln(IRON, v(bx, 30.9, bz - 1.35), v(bx, 32.0, bz - 1.35), 0.04); k.ln(IRON, v(bx - 0.35, 31.6, bz - 1.35), v(bx + 0.35, 31.6, bz - 1.35), 0.035)
    // cypresses, a pine, washing on a line, lamps on the steps
    cypress(mut k, -5.0, 12.6, -13.0, 9.0, 3); cypress(mut k, -7.0, 12.4, -13.4, 7.2, 5); cypress(mut k, 10.6, 12.4, -13.0, 8.2, 8); pine(mut k, 16.5, 12.0, -13.8, 9.5, 1.6, 6); pine(mut k, -19.0, 10.4, -13.4, 8.5, -1.4, 12)
    for i in 0..3 { let x = -16.0 + i.to_f32() * 14.0; let y = 5.6 + i.to_f32() * 0.6; k.cb(ROPE, v(x, y + 2.2, 1.4), v(x + 5.0, y + 2.3, 1.2), 0.35, 0.02)
        for j in 0..6 { let t = (j.to_f32() + 0.7) / 6.6; let px = x + 5.0 * t; let yy = y + 2.2 - 1.4 * t * (1.0 - t); let c = [WHITE, RED, PALE, TEAL, WHITE, COAT][j]; k.sheet(c, v(px - 0.26, yy, 1.4), v(px + 0.26, yy, 1.4), v(px - 0.24, yy - 0.8 - 0.3 * hsh(j, i), 1.45), v(px + 0.28, yy - 0.8 - 0.3 * hsh(j, i), 1.45), 0.05, 0.0, 0.02) } }
    for i in 0..8 { k.lamp(LAMP, -24.0 + i.to_f32() * 6.9, 4.4 + 1.3 * hsh(i, 2), 1.5, 0.17) }
    boulders(mut k, -33.0, 33.0, 5.0, 30, 0.9, 23)
    move k
}
priv fn quay() -> Kit {
    let k = new_kit(0.0, 6.2, 16.6)
    // coursed stone, worn at the edge
    for r in 0..6 { let y = -1.4 + r.to_f32() * 0.5; let off = if r % 2 == 0 { 0.0f32 } else { 0.8f32 }
        for i in 0..29 { let w0 = 1.55f32; let x = -22.6 + i.to_f32() * 1.6 + off + 0.15 * (hsh(i, r) - 0.5); k.bb(CLIFF, x, y, -4.0, x + w0, y + 0.47, 0.05 + 0.10 * hsh(i, r + 9), 0.06) } }
    k.bb(LIME, -23.0, 1.58, -8.0, 23.4, 1.84, 0.28, 0.08)
    for i in 0..5 { let x = -18.0 + i.to_f32() * 9.0; k.ringz(IRON, x, 0.7, 0.30, 0.24, 0.045); k.tb(IRON, v(x + 2.4, 1.84, -0.2), v(x + 2.4, 2.35, -0.2), 0.16, 0.13); k.el(IRON, x + 2.4, 2.4, -0.2, 0.25, 0.10, 0.25) }
    for i in 0..9 { k.bx(WOOD, -8.2, -1.2 + i.to_f32() * 0.33, 0.12, -7.4, -1.12 + i.to_f32() * 0.33, 0.28) }
    k.leaves(LEAF, 0.0, -0.35, 0.20, 23.0, 0.35, 0.10, 1600, 0.16, 0.0, 77)
    // the row of palms, never quite in step
    for i in 0..7 { palm(mut k, -19.5 + i.to_f32() * 6.5 + 1.2 * (hsh(i, 1) - 0.5), 1.8, -2.4 - hsh(i, 5), 7.2 + 3.2 * hsh(i, 2), 1.6 * (hsh(i, 3) - 0.42), 3 + i * 11) }
    // lamps still burning at dawn
    for i in 0..5 { let x = -16.4 + i.to_f32() * 8.2; k.ln(IRON, v(x, 1.84, -1.0), v(x, 5.2, -1.0), 0.07); k.tb(IRON, v(x, 1.84, -1.0), v(x, 2.3, -1.0), 0.16, 0.09); k.sweep(IRON, [se(x, 5.1, -1.0, 0.05, 0.05), se(x + 0.12, 5.5, -1.0, 0.045, 0.045), se(x + 0.55, 5.62, -1.0, 0.04, 0.04), se(x + 0.80, 5.45, -1.0, 0.035, 0.035)], 8); k.lamp(LAMP, x + 0.82, 5.15, -1.0, 0.20) }
    // two boats alongside, nets drying, a bench for anybody
    for b in 0..2 { let x = [-13.0f32, 11.5f32][b]
        let h = Hull { xs: x - 2.7, xb: x + 2.5, low: -0.5, beam: 1.1, deck: 0.62, bow_up: 0.75, stern_up: 0.22, rake: 0.7, counter: 0.25, fine: 1.2, sfull: 1.5 }
        let kk = new_kit(0.0, 0.0, 1.0)
        kk.hull(if b == 0 { TEAL } else { WHITE }, h, -0.5, 100.80, 0.0); kk.hull(if b == 0 { COAT } else { RED }, h, 100.80, 101.0, 0.01); kk.strake(WOOD, h, 101.0, 0.0, 1.0, 0.05)
        for m in 0..NMAT { if kk.meshes[m].positions.len() > 0 { k.meshes[m].push_mesh(kk.meshes[m].clone(), bloodshot.Transform3D.at(v(0.0, 0.0, 2.0))) } }
        k.ln(WOOD, v(x + 0.6, 0.6, 2.0), v(x + 0.5, 3.6, 2.0), 0.055); k.cb(ROPE, v(x + 3.2, 1.3, 2.0), v(x + 4.6, 2.2, -0.2), 0.35, 0.03); k.sp(REDLAMP, x + 0.5, 3.7, 2.0, 0.08) }
    k.bb(WOOD, 2.2, 2.25, -1.3, 4.2, 2.35, -0.8, 0.02); k.bb(WOOD, 2.2, 2.5, -1.4, 4.2, 2.62, -1.33, 0.02); k.bb(WOOD, 2.2, 2.7, -1.42, 4.2, 2.82, -1.35, 0.02); k.bb(IRON, 2.4, 1.84, -1.3, 2.5, 2.25, -0.85, 0.02); k.bb(IRON, 3.9, 1.84, -1.3, 4.0, 2.25, -0.85, 0.02)
    for i in 0..4 { k.bb(WOOD, -3.4 + i.to_f32() * 0.72, 1.84, -1.2, -2.76 + i.to_f32() * 0.72, 2.2 + 0.36 * (i % 2).to_f32(), -0.6, 0.02) }
    move k
}
priv fn reeds(seed: u64) -> Kit {
    let k = new_kit(0.0, 1.7, 4.2)
    for i in 0..1500 {
        let u = hsh(i, seed); let x = (u - 0.5) * 20.0; let z = (hsh(i, seed + 1) - 0.5) * 2.0
        // mirrored ends keep a flipped repeat seamless
        let g = 0.5 + 0.5 * NZ.fbm2(cosf(u * std.f32.PI) * 3.0, seed.to_f32(), 3u32) * 1.6
        let h = (1.1 + 1.9 * c01(g)) * (0.72 + 0.38 * hsh(i, seed + 2)); let lean = 0.5 * h * (hsh(i, seed + 3) - 0.35)
        let w = 0.018 + 0.030 * hsh(i, seed + 4); let m = if hsh(i, seed + 5) > 0.62 { OLIVE } else { REED }
        let p0 = v(x, -0.4, z); let p1 = v(x + lean * 0.25, h * 0.5, z + 0.05); let p2 = v(x + lean, h, z + 0.1)
        k.meshes[m].push_quad([p0.sub(v(w, 0.0, 0.0)), p0.add(v(w, 0.0, 0.0)), p1.add(v(w, 0.0, 0.0)), p1.sub(v(w, 0.0, 0.0))], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
        k.meshes[m].push_quad([p1.sub(v(w, 0.0, 0.0)), p1.add(v(w, 0.0, 0.0)), p2.add(v(w * 0.15, 0.0, 0.0)), p2.sub(v(w * 0.15, 0.0, 0.0))], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
        if hsh(i, seed + 6) > 0.72 && h > 1.7 { let d = p2.sub(p1).unit(); k.sweep(REED, [bloodshot.section3d(p2.sub(d.mul(0.05)), 0.02, 0.02), bloodshot.section3d(p2.add(d.mul(0.14)), 0.055, 0.05), bloodshot.section3d(p2.add(d.mul(0.34)).add(v(0.05 * lean, -0.03, 0.0)), 0.035, 0.03), bloodshot.section3d(p2.add(d.mul(0.46)).add(v(0.12 * lean, -0.09, 0.0)), 0.008, 0.008)], 7) }
    }
    move k
}
/// The far tree: the home tree's mirror. Broad, old, leaning the other way, roots in the marsh.
priv fn bough(mut k: Kit, a: bloodshot.V3, d: bloodshot.V3, l: f32, r: f32, lv: u32, seed: u64) {
    let m = a.add(d.mul(l * 0.5)).add(v(0.10 * l * (hsh(seed, 1) - 0.5), 0.10 * l * (hsh(seed, 2) - 0.3), 0.14 * l * (hsh(seed, 3) - 0.5)))
    let e = a.add(d.mul(l)).add(v(0.0, 0.05 * l, 0.0))
    k.meshes[BARK].sweep([bloodshot.section3d(a, r, r), bloodshot.section3d(m, r * 0.80, r * 0.80), bloodshot.section3d(e, r * 0.60, r * 0.60)], v(0.0, 0.0, 1.0), if lv > 3u32 { 14 } else { 6 }, 5)
    if lv == 0u32 {
        let s = 0.55 + 0.5 * hsh(seed, 9)
        k.leaves(if seed % 3 == 0 { OLIVE } else { LEAF }, e.x, e.y + 0.1, e.z, s * 1.5, s * 0.75, s, 95, 0.15, 0.2, seed * 7)
        return
    }
    let n = if lv > 3u32 { 3u64 } else { 2u64 + (if hsh(seed, 4) > 0.5 { 1u64 } else { 0u64 }) }
    for i in 0..n {
        let q = (i.to_f32() - 0.5 * (n - 1).to_f32()) * (0.62 + 0.3 * hsh(seed, 20 + i)) + 0.25 * (hsh(seed, 30 + i) - 0.5)
        let c = cosf(q); let s = sinf(q)
        let nd = v(d.x * c - d.y * s, d.x * s + d.y * c + 0.10, d.z * 0.6 + 0.9 * (hsh(seed, 40 + i) - 0.5)).unit()
        bough(mut k, if i == 0 { e } else { m.lerp(e, 0.55 + 0.4 * hsh(seed, 50 + i)) }, nd, l * (0.70 + 0.14 * hsh(seed, 60 + i)), r * 0.60, lv - 1u32, seed * 3 + i + 1)
    }
}
priv fn fartree() -> Kit {
    let k = new_kit(0.5, 9.0, 21.0)
    k.sweep(BARK, [se(0.0, -0.8, 0.0, 1.35, 1.2), se(0.1, 0.6, 0.0, 0.92, 0.88), se(0.45, 2.4, 0.0, 0.76, 0.74), se(0.9, 4.2, 0.0, 0.80, 0.76)], 26)
    for i in 0..9 { let a = i.to_f32() / 9.0 * std.f32.PI * 1.0 + 0.1; let l = 1.9 + 1.4 * hsh(i, 2); k.sweep(BARK, [se(0.1 + 0.3 * cosf(a), 0.8, 0.4 * sinf(a), 0.34, 0.34), se(0.1 + l * 0.55 * cosf(a), 0.05, l * 0.5 * sinf(a), 0.24, 0.22), se(0.1 + l * cosf(a), -0.6, l * 0.8 * sinf(a), 0.10, 0.10)], 10) }
    bough(mut k, v(0.85, 4.0, 0.0), v(0.86, 0.50, 0.1).unit(), 3.6, 0.52, 5u32, 11)
    bough(mut k, v(0.80, 4.1, 0.0), v(0.18, 1.0, -0.1).unit(), 3.5, 0.50, 5u32, 12)
    bough(mut k, v(0.75, 3.7, 0.0), v(-0.78, 0.62, 0.05).unit(), 3.4, 0.46, 5u32, 14)
    move k
}
