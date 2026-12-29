
// ---------------------------------------------------------------- clouds: heaps of displaced puffs
priv fn puff(mut k: Kit, x: f32, y: f32, z: f32, r: f32, flat: f32) {
    let s = bloodshot.Mesh3D.icosphere(1.0, if r > 1.6 { 5u32 } else { 4u32 })
    for i in 0..s.positions.len() {
        let p = s.positions[i]
        let w = v(x + p.x * r, y + p.y * r, z + p.z * r)
        let big = NZ.fbm3(w.x * 0.42, w.y * 0.42, w.z * 0.42, 3u32)
        let bil = 1.0 - std.f32.abs(NZ.fbm3(w.x * 1.1 + 9.0, w.y * 1.1, w.z * 1.1, 4u32)) * 1.6
        let f = 1.0 + 0.36 * big + 0.24 * (bil - 0.6)
        let under = if p.y < 0.0 { flat } else { 1.0f32 }
        s.positions[i] = v(x + p.x * r * f, y + p.y * r * f * under, z + p.z * r * f * 0.8)
    }
    bloodshot.mesh_recompute_normals(mut s)
    k.meshes[PALE].push_mesh(s, bloodshot.Transform3D {})
}
@derive(Copy)
priv struct Bank { w: f32, h: f32, n: u64, seed: u64, kind: u32 }
/// kind 0 heaped tower, 1 long shelf, 2 torn streamers, 3 low bank on the sea, 4 anvil swept by wind
priv fn cloud(b: Bank) -> Kit {
    let k = new_kit(0.0, b.h * 0.5, b.h * 1.18)
    for i in 0..b.n {
        let q = hsh(i, b.seed); let e = hsh(i, b.seed + 1); let f = hsh(i, b.seed + 2)
        let x = (q * 2.0 - 1.0)
        if b.kind == 0u32 {
            let env = powf(c01(1.0 - x * x), 0.8) * (0.55 + 0.45 * sinf(q * 9.0 + b.seed.to_f32())) + 0.12
            let y = e * e * env
            let r = mixf(0.20, 0.055, powf(y, 0.6)) * b.h * (0.7 + 0.6 * f)
            puff(mut k, x * b.w * 0.40, 0.14 * b.h + y * b.h * 0.74, (f - 0.5) * b.h * 0.5, r, 0.42)
        } else if b.kind == 1u32 {
            let env = powf(c01(1.0 - x * x), 0.5) * (0.35 + 0.65 * NZ.fbm3(q * 7.0, b.seed.to_f32(), 0.0, 3u32).abs() * 2.0)
            let y = e * env
            let r = (0.12 + 0.17 * f) * b.h * (0.5 + 0.7 * powf(c01(1.0 - x * x), 0.6))
            puff(mut k, x * b.w * 0.44, 0.22 * b.h + y * b.h * 0.52, (f - 0.5) * b.h * 0.6, r, 0.35)
        } else if b.kind == 2u32 {
            let row = (e * 4.0).to_u64(); let ry = 0.18 + 0.19 * row.to_f32()
            let c = hsh(row, b.seed + 9) - 0.5; let l = 0.28 + 0.5 * hsh(row, b.seed + 10)
            let t = x * l; let edge = powf(c01(1.0 - x * x), 0.7)
            puff(mut k, (c + t) * b.w * 0.46, (ry + 0.06 * sinf(q * 8.0)) * b.h, (f - 0.5) * b.h * 0.3, (0.03 + 0.075 * edge * (0.4 + f)) * b.h, 0.5)
        } else if b.kind == 3u32 {
            let env = 0.35 + 0.65 * powf(0.5 + 0.5 * sinf(x * 5.0 + 1.3 * sinf(x * 11.0) + b.seed.to_f32()), 1.6)
            let y = e * env * powf(c01(1.0 - x * x * x * x), 0.7)
            puff(mut k, x * b.w * 0.46, y * b.h * 0.66 + 0.10 * b.h, (f - 0.5) * b.h * 0.6, mixf(0.20, 0.09, y) * b.h * (0.7 + 0.6 * f), 0.5)
        } else {
            let y = powf(e, 0.7); let lean = 0.55 * y * y
            let wd = mixf(0.20, 0.62, y * y * y) + (if y < 0.2 { 0.16 } else { 0.0 })
            puff(mut k, (x * wd + lean - 0.22) * b.w * 0.46, 0.12 * b.h + y * b.h * 0.70, (f - 0.5) * b.h * 0.4, (if y > 0.82 { 0.07 } else { 0.13 }) * b.h * (0.7 + 0.6 * f), if y > 0.8 { 0.4 } else { 0.8 })
        }
    }
    move k
}

// ---------------------------------------------------------------- the moon: seas, craters, rays. Real relief, radius 5
priv struct Crater { d: bloodshot.V3, r: f32, dep: f32 }
priv fn moon() -> Kit {
    let k = new_kit(0.0, 0.0, 10.6)
    let cs: Vec<Crater> = []
    // the well known ones, by eye, as unit vectors on the near side
    let named: [(f32, f32, f32, f32); 14] = [
        (-0.10, -0.68, 0.062, 1.5), (-0.32, 0.17, 0.066, 1.3), (-0.60, 0.13, 0.036, 1.2), (-0.05, 0.78, 0.072, 0.9), (0.42, -0.18, 0.075, 0.9), (0.40, -0.10, 0.058, 0.9), (0.02, -0.16, 0.090, 0.8)
        (-0.68, 0.38, 0.034, 1.4), (0.60, 0.62, 0.050, 0.8), (-0.20, -0.84, 0.110, 0.8), (0.74, -0.35, 0.060, 0.8), (-0.55, -0.30, 0.055, 0.6), (0.22, -0.52, 0.070, 0.8), (-0.03, -0.35, 0.050, 0.8)
    ]
    for c in named { let (x, y, r, d) = c; cs.push(Crater { d: v(x, y, std.f32.sqrt(1.0 - x * x - y * y)), r, dep: d }) }
    for i in 0..620 {
        let y = hsh(i, 1) * 2.0 - 1.0; let a = hsh(i, 2) * std.f32.PI; let s = std.f32.sqrt(1.0 - y * y)
        let d = v(s * cosf(a), y, s * sinf(a)); let r = 0.008 + 0.050 * powf(hsh(i, 3), 5.0) + 0.012 * hsh(i, 4)
        // the southern highlands are the most beaten
        if y > -0.2 && hsh(i, 5) > 0.55 { continue }
        cs.push(Crater { d, r, dep: 0.5 + 0.6 * hsh(i, 6) })
    }
    let s = bloodshot.Mesh3D.icosphere(1.0, 5u32)
    let fine = bloodshot.mesh_subdiv_loop(s, 3u32)
    for i in 0..fine.positions.len() {
        let p = fine.positions[i].unit()
        if p.z < -0.05 { fine.positions[i] = p.mul(5.0); continue }
        let h = 0.006 * NZ.fbm3(p.x * 6.0, p.y * 6.0, p.z * 6.0, 6u32)
        for c in cs.view_of() {
            let dd = p.distance_sq(c.d)
            if dd > c.r * c.r * 4.0 { continue }
            let t = std.f32.sqrt(dd) / c.r
            let bowl = if t < 1.0 { (t * t - 1.0) * 0.8 } else { 0.0 }
            let rim = 0.42 * std.f32.exp(-(t - 1.0) * (t - 1.0) * 22.0)
            let peak = if c.r > 0.045 { 0.35 * std.f32.exp(-t * t * 40.0) } else { 0.0 }
            h += c.dep * c.r * 0.30 * (bowl + rim + peak)
        }
        fine.positions[i] = p.mul(5.0 * (1.0 + h))
    }
    bloodshot.mesh_recompute_normals(mut fine)
    k.meshes[PALE].push_mesh(fine, bloodshot.Transform3D {})
    move k
}

// ---------------------------------------------------------------- swell: one long crest, seen from the air just above the water
priv fn swell(seed: u64, w: f32, h: f32, chop: f32) -> Kit {
    let k = new_kit(0.0, h * 0.42, h * 1.3)
    let me = bloodshot.Mesh3D {}
    let nx = 420u64; let ny = 46u64
    for i in 0..nx + 1 { for j in 0..ny + 1 {
        let u = i.to_f32() / nx.to_f32(); let t = j.to_f32() / ny.to_f32()
        let x = (u - 0.5) * w
        // mirrored at both ends so that flipped repeats meet
        let m = 1.0 - std.f32.abs(u * 2.0 - 1.0); let e = sst(0.0, 0.16, m)
        let top = h * (0.46 + 0.30 * sinf(u * std.f32.TAU + seed.to_f32()) * e + e * chop * 0.34 * NZ.fbm2(u * 7.0 + seed.to_f32() * 3.1, 0.0, 4u32) + 0.05 * NZ.fbm2(u * 34.0, 3.0, 3u32) * e)
        let s = 1.0 - t
        let face = powf(s, 1.7)
        let ripple = (0.05 * NZ.fbm3(x * 0.8, t * 5.0, seed.to_f32(), 4u32) + 0.02 * NZ.fbm3(x * 3.0, t * 14.0, 1.0, 3u32)) * h
        me.vertex(v(x, top * (1.0 - t) - h * 0.24 * t + ripple * 0.4 * sst(0.0, 0.2, t), -h * 1.6 * face * 0.5 + ripple * 3.0 + 0.10 * h * std.f32.exp(-t * t * 90.0)), v(0.0, 0.0, 1.0), u, t)
    } }
    for i in 0..nx { for j in 0..ny { let a = i * (ny + 1) + j; me.triangle(a, a + 1, a + ny + 2); me.triangle(a, a + ny + 2, a + ny + 1) } }
    bloodshot.mesh_recompute_normals(mut me)
    // foam rides the lip where it is steepest
    for i in 0..900 {
        let u = hsh(i, seed); let m = 1.0 - std.f32.abs(u * 2.0 - 1.0)
        let g = NZ.fbm2(u * 7.0 + seed.to_f32() * 3.1, 0.0, 4u32) + 0.4 * sinf(u * std.f32.TAU + seed.to_f32())
        if g < 0.12 || m < 0.05 { continue }
        let ii = (u * nx.to_f32()).to_u64(); let jj = (powf(hsh(i, seed + 1), 2.6) * 13.0 * c01(g * 2.0)).to_u64()
        let p = me.positions[ii * (ny + 1) + jj]
        k.el(WHITE, p.x, p.y - 0.01 * h, p.z + 0.02 * h, h * (0.012 + 0.035 * hsh(i, seed + 2)), h * (0.006 + 0.010 * hsh(i, seed + 3)), h * 0.012)
    }
    k.meshes[WATER].push_mesh(me, bloodshot.Transform3D {})
    move k
}
