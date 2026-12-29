
// ---------------------------------------------------------------- the marsh, part three: trees, reeds, distance, ground

/// Alders on a tump: three or four thin stems, a haze of twigs with cones, some ivy.
priv fn alder(mut k: Kit) {
    k.ink(0.080, 0.060, 0.046)
    k.branch(BARK, v(-0.5, -0.3, 0.0), v(-0.10, 1.0, 0.0), 3.5, 0.17, 5, 0.75, 0.85); k.branch(BARK, v(0.35, -0.3, 0.4), v(0.20, 1.0, 0.1), 3.1, 0.14, 5, 0.75, 0.85); k.branch(BARK, v(0.0, -0.3, -0.4), v(0.02, 1.0, 0.0), 3.9, 0.15, 5, 0.85, 0.80); k.branch(BARK, v(-1.1, -0.3, 0.2), v(-0.42, 1.0, 0.0), 2.4, 0.09, 4, 0.7, 0.85)
    let n = k.m[BARK].positions.len(); let count = n / 9
    for _q in 0..1500 { let i = (k.r() * n.to_f32()).to_u64() % n; let p = k.m[BARK].positions[i]; if p.y < 2.2 { continue }
        if k.r() < 0.45 { k.shade(v(0.060, 0.040, 0.028), 0.3); let s = k.rr(0.016, 0.030); k.el(PLAIN, p.x, p.y - 0.03, p.z, s, s * 1.4, s) } else { k.shade(v(0.30, 0.155, 0.045), 0.5); k.leaf(p, v(k.rr(-1.0, 1.0), k.rr(-0.9, 0.3), k.rr(-0.5, 0.8)), k.rr(0.06, 0.12)) }
        if count > 90000000 { return } }
    // ivy on the main stem
    for _q in 0..700 { let y = k.rr(0.0, 2.9); let a = k.rr(-1.6, 1.6); k.shade(v(0.040, 0.075, 0.022), 0.5); k.leaf(v(-0.60 + 0.03 * y + 0.21 * sinf(a) * (1.1 - 0.2 * y), y, 0.24 * cosf(a)), v(k.rr(-1.0, 1.0), k.rr(-0.8, 0.6), 0.7), k.rr(0.07, 0.13)) }
    tump(mut k, -2.4, 2.4)
}
priv fn Kit.leaf(mut k: Kit, p: bloodshot.V3, d: bloodshot.V3, len: f32) {
    let s = k.m[LEAF].positions.len(); let key = (k.r() * 100000.0).to_u64(); k.m[LEAF].leaf_ovate(p, d, len, key, 0.5)
    for j in s..k.m[LEAF].positions.len() { if k.m[LEAF].normals[j].z < 0.0 { k.m[LEAF].normals[j] = k.m[LEAF].normals[j].mul(-1.0) } }
    k.done(LEAF, s)
}
/// Grass, rushes and mud at the foot of something.
priv fn tump(mut k: Kit, x0: f32, x1: f32) {
    let w = x1 - x0
    k.ink(0.072, 0.062, 0.036); k.lump(EARTH, v(0.5 * (x0 + x1), -0.55, -0.1), w * 0.60, 0.62, 1.1, 0.30)
    for _q in 0..(w * 130.0).to_u64() { let u = k.r(); let x = mixf(x0, x1, u); let e = sst(0.0, 0.25, u) * sst(0.0, 0.25, 1.0 - u); k.shade(if k.r() < 0.4 { v(0.26, 0.19, 0.075) } else { v(0.105, 0.110, 0.038) }, 0.5); k.blade(LEAF, v(x, -0.32 + 0.30 * e, k.rr(-0.4, 0.95)), v(k.rr(-0.45, 0.7), 1.0, 0.2), k.rr(0.22, 0.85) * mixf(0.5, 1.0, e), 0.014, k.rr(0.3, 1.4), k.rr(-0.8, 0.8)) }
}
/// Pollard willow: fat knuckled bole and a fountain of whips, orange in low light.
priv fn willow(mut k: Kit) {
    k.ink(0.125, 0.100, 0.072); k.pole(BARK, v(-0.15, -0.4, 0.0), v(0.10, 2.35, 0.0), 0.46, 0.40, 0.25); k.lump(BARK, v(0.10, 2.45, 0.0), 0.62, 0.44, 0.55, 0.45); k.lump(BARK, v(-0.32, 2.55, 0.1), 0.34, 0.30, 0.34, 0.45); k.lump(BARK, v(0.52, 2.60, 0.1), 0.33, 0.30, 0.34, 0.45); k.lump(BARK, v(-0.12, -0.15, 0.0), 0.66, 0.36, 0.6, 0.4)
    k.ink(0.02, 0.016, 0.014); k.el(PLAIN, 0.02, 1.35, 0.40, 0.13, 0.26, 0.05)
    for q in 0..230 {
        let a = k.rr(-1.25, 1.25); let b = k.rr(-0.8, 0.8); let len = k.rr(2.4, 4.3) * (1.0 - 0.18 * absf(a)); k.shade(v(0.330, 0.150, 0.045), 0.45)
        let p = v(0.10 + 0.62 * sinf(a), 2.62 + 0.26 * cosf(a) - 0.05, 0.4 * b); let d = v(sinf(a) * 1.05, cosf(a) + 0.35, b * 0.6).unit(); let r = k.rr(0.009, 0.019); let c = p; let dd = d
        for j in 0..9 { let u = j.to_f32() / 9.0; dd = dd.add(v(sinf(a) * 0.05 + k.rr(-0.05, 0.05) + 0.02, 0.0 - 0.13 * u * absf(sinf(a)) - 0.01, 0.0)).unit(); let e = c.add(dd.mul(len / 9.0)); let s = k.m[BARK].positions.len(); k.m[REED].push_tube(c, e, bloodshot.TubeOptions { r0: r * (1.0 - 0.8 * u), r1: r * (1.0 - 0.8 * (u + 0.11)), segments: 5, cap: false }); if s > 90000000 { return }
            let z = k.t[REED].len(); k.done(REED, z)
            if j > 2 && k.r() < 0.55 { let t = v(dd.x + k.rr(-0.6, 0.6), dd.y + k.rr(-0.2, 0.3), 0.2).unit(); let z2 = k.t[REED].len(); k.m[REED].push_tube(e, e.add(t.mul(k.rr(0.25, 0.8))), bloodshot.TubeOptions { r0: 0.0055, r1: 0.0025, segments: 4, cap: false }); k.done(REED, z2) }
            if j > 3 && k.r() < 0.20 { k.shade(v(0.36, 0.22, 0.05), 0.5); k.leaf(e, v(k.rr(-0.6, 0.6), -1.0, 0.4), k.rr(0.08, 0.16)); k.shade(v(0.330, 0.150, 0.045), 0.45) }
            c = e }
        if q > 900 { return }
    }
    tump(mut k, -2.2, 2.2)
}
/// Low scrub: sallow and bramble, wider than tall.
priv fn scrub(mut k: Kit) {
    for q in 0..11 { let x = -2.6 + 0.52 * q.to_f32(); k.shade(v(0.150, 0.085, 0.055), 0.35); k.branch(BARK, v(x, -0.25, k.rr(-0.5, 0.5)), v(k.rr(-0.5, 0.6), 1.0, k.rr(-0.2, 0.2)), k.rr(0.9, 1.55) * (1.0 - 0.10 * absf(x)), k.rr(0.035, 0.055), 4, 0.35, 1.05) }
    let n = k.m[BARK].positions.len()
    for _q in 0..1300 { let i = (k.r() * n.to_f32()).to_u64() % n; let p = k.m[BARK].positions[i]; if p.y < 0.4 { continue } k.shade(if k.r() < 0.5 { v(0.30, 0.10, 0.035) } else { v(0.22, 0.17, 0.045) }, 0.5); k.leaf(p, v(k.rr(-1.0, 1.0), k.rr(-0.8, 0.5), k.rr(-0.2, 0.9)), k.rr(0.05, 0.11)) }
    for _q in 0..90 { let i = (k.r() * n.to_f32()).to_u64() % n; let p = k.m[BARK].positions[i]; if p.y < 0.6 { continue } k.shade(v(0.42, 0.045, 0.020), 0.3); k.sp(PLAIN, p.x, p.y - 0.03, p.z + 0.03, k.rr(0.018, 0.028)) }
    tump(mut k, -3.3, 3.3)
}
/// Far reed belt: a long low band made to repeat.
priv fn reeds_far(mut k: Kit) {
    for q in 0..4200 { let x = k.rr(-10.2, 10.2); let h = 1.45 + 0.75 * NZ.fbm3(x * 0.35, 1.0, 1.0, 3u32) + k.rr(-0.25, 0.45); let l = 0.10 + k.rr(-0.06, 0.08); k.shade(straw(), 0.5); k.ln(REED, v(x, -0.4, k.rr(-1.0, 1.0)), v(x + l * h, h, k.rr(-1.0, 1.0)), 0.013)
        if q % 2 == 0 { k.shade(plume(), 0.4); k.el(REED, x + l * h + 0.05, h + 0.09, 0.3, 0.036, 0.13, 0.03) } if q % 3 == 0 { k.shade(straw(), 0.5); k.blade(REED, v(x + l * h * 0.5, h * 0.5, 1.0), v(k.rr(-0.6, 0.9), 1.0, 0.1), k.rr(0.4, 0.8), 0.022, k.rr(0.5, 1.6), k.rr(-0.6, 0.6)) } }
    k.ink(0.060, 0.054, 0.032); k.bx(EARTH, -10.3, -0.5, -1.2, 10.3, -0.02, 0.0)
}
/// The church at Petrie's end of the marsh: flint tower, long lead roof, yews, a lit window.
priv fn church(mut k: Kit) {
    k.vary = 0.18
    k.ink(0.335, 0.320, 0.285); k.bb(STONE, -5.2, 0.0, -2.4, -1.0, 13.2, 2.4, 0.05); k.bb(STONE, -1.0, 0.0, -2.6, 10.2, 5.4, 2.6, 0.05); k.bb(STONE, 10.2, 0.0, -2.0, 14.6, 4.2, 2.0, 0.05)
    for q in 0..4 { let x = -5.35 + 1.45 * q.to_f32(); k.bb(STONE, x, 13.2, -2.5, x + 0.80, 14.15, 2.55, 0.03) }
    k.ink(0.40, 0.38, 0.34); k.bb(STONE, -5.45, 13.0, -2.6, -0.75, 13.28, 2.65, 0.03); k.bb(STONE, -5.35, 7.6, -2.5, -0.85, 7.80, 2.55, 0.03); k.bb(STONE, -5.5, 0.0, 2.2, -4.7, 10.8, 3.1, 0.05); k.bb(STONE, -1.5, 0.0, 2.2, -0.7, 10.8, 3.1, 0.05)
    k.ink(0.02, 0.02, 0.026); lancet(mut k, PLAIN, -3.1, 9.2, 1.0, 2.4, 2.47); k.ink(0.16, 0.15, 0.14); for q in 0..6 { k.bx(WOOD, -3.58, 9.35 + 0.34 * q.to_f32(), 2.44, -2.62, 9.45 + 0.34 * q.to_f32(), 2.56) } k.ink(0.03, 0.03, 0.04); lancet(mut k, PLAIN, -3.1, 3.4, 0.62, 2.0, 2.47)
    for q in 0..4 { let x = 0.9 + 2.5 * q.to_f32(); k.ink(0.42, 0.40, 0.36); lancet(mut k, STONE, x, 1.6, 1.30, 2.60, 2.68); if q == 2 || q == 3 { k.ink(1.0, 0.50, 0.17); lancet(mut k, GLOW, x, 1.75, 0.98, 2.30, 2.74) } else { k.ink(0.04, 0.05, 0.07); lancet(mut k, GLASS, x, 1.75, 0.98, 2.30, 2.74) } k.ink(0.40, 0.38, 0.34); k.bx(STONE, x - 0.05, 1.7, 2.70, x + 0.05, 4.0, 2.78); k.bb(STONE, x + 1.10, 0.0, 2.5, x + 1.45, 4.4, 3.2, 0.04) }
    k.ink(0.185, 0.195, 0.215); k.roof(SLATE, -1.05, 10.4, 5.3, 9.3, 0.0, 2.95, 0.10); k.roof(SLATE, 10.2, 14.9, 4.1, 7.0, 0.0, 2.35, 0.08)
    k.ink(0.30, 0.28, 0.25); k.cut(STONE, [px(10.15, 5.3), px(10.45, 5.3), px(10.45, 9.6), px(10.15, 9.6)], [], 0.4, 0.8, 0.02); k.ln(METAL, v(-3.1, 13.2, 0.0), v(-3.1, 17.4, 0.0), 0.05); k.ink(0.42, 0.30, 0.09); k.bar(METAL, v(-3.7, 16.7, 0.0), v(-2.4, 16.7, 0.0), v(0.0, 1.0, 0.0), 0.14, 0.02, 0.0)
    for q in 0..7 { let x = [-9.0f32, -7.4, 15.8, 17.4, 19.2, -11.0, 12.6][q]; let h = [4.6f32, 3.2, 5.4, 4.2, 2.8, 2.6, 2.0][q]; k.shade(v(0.040, 0.055, 0.030), 0.3); for w in 0..9 { k.lump(LEAF, v(x + k.rr(-0.8, 0.8), h * (0.12 + 0.095 * w.to_f32()), k.rr(0.5, 3.0)), 1.35 - 0.10 * w.to_f32(), h * 0.16, 1.1, 0.75) } }
    k.ink(0.30, 0.28, 0.25); k.bb(STONE, -14.0, -0.6, 3.8, 21.0, 0.85, 4.2, 0.06); for q in 0..15 { k.shade(v(0.33, 0.32, 0.29), 0.3); let x = k.rr(-8.0, 18.0); k.bb(STONE, x, 0.0, 3.3, x + 0.6, k.rr(1.0, 1.5), 3.5, 0.05) }
    k.ink(0.095, 0.095, 0.042); k.lump(EARTH, v(3.0, -2.8, 0.0), 22.0, 2.9, 6.0, 0.16)
}
priv fn lancet(mut k: Kit, i: u64, x: f32, y: f32, w: f32, h: f32, z: f32) {
    let p: Vec<bloodshot.Point2> = [px(x - w * 0.5, y), px(x + w * 0.5, y)]; let sp = y + h - w * 0.86
    for q in 0..7 { let a = PI / 3.0 * q.to_f32() / 6.0; p.push(px(x - w * 0.5 + w * cosf(a), sp + w * sinf(a))) } for q in 1..7 { let a = PI / 3.0 * (1.0 - q.to_f32() / 6.0); p.push(px(x + w * 0.5 - w * cosf(a), sp + w * sinf(a))) }
    k.cut(i, p.view_of(), [], z, 0.15, 0.0)
}
/// Far tree line: elms, poplars and hedges on a low bank, made to repeat. 60 m.
priv fn treeline(mut k: Kit) {
    k.vary = 0.5
    k.ink(0.060, 0.062, 0.040); k.lump(EARTH, v(0.0, -2.6, -1.0), 34.0, 3.2, 3.0, 0.18)
    for q in 0..64 { let x = -29.0 + 58.0 * k.r(); let kind = k.r(); let e = sst(29.5, 22.0, absf(x))
        if kind < 0.16 { let h = k.rr(6.0, 10.5) * (0.4 + 0.6 * e); k.ink(0.055, 0.045, 0.036); k.pole(BARK, v(x, 0.0, k.rr(-1.0, 1.0)), v(x + 0.2, h, 0.0), 0.16, 0.03, 0.2); for w in 0..46 { let u = k.r(); k.shade(v(0.075, 0.056, 0.036), 0.4); let y = h * (0.16 + 0.82 * u); let r = 0.85 * sinf(PI * (0.12 + 0.86 * u)); let a = k.rr(-1.0, 1.0); k.ln(BARK, v(x + 0.1, y * 0.86, 0.0), v(x + a * r, y + k.rr(0.3, 1.2), k.rr(-0.5, 0.5)), 0.022); if w > 90 { return } } }
        else if kind < 0.52 { let h = k.rr(3.6, 6.2) * (0.45 + 0.55 * e); k.shade(v(0.060, 0.047, 0.036), 0.3); k.branch(BARK, v(x, -0.2, k.rr(-1.5, 1.0)), v(k.rr(-0.15, 0.2), 1.0, 0.0), h * 0.52, h * 0.042, 4, 0.45, 1.0) }
        else { k.shade(v(0.062, 0.055, 0.034), 0.4); let h = k.rr(0.7, 1.9); k.lump(LEAF, v(x, h * 0.5, 1.5), k.rr(1.4, 3.4), h, 1.0, 0.75) } }
    k.ink(0.40, 0.37, 0.32); k.bb(STONE, 8.0, 0.4, 0.8, 11.4, 2.6, 2.0, 0.05); k.ink(0.24, 0.10, 0.06); k.roof(SLATE, 7.8, 11.6, 2.55, 4.3, 0.6, 1.5, 0.08); k.ink(1.0, 0.54, 0.18); k.bx(GLOW, 8.9, 1.2, 1.9, 9.35, 1.8, 2.03); k.ink(0.22, 0.10, 0.06); k.bb(BRICK, 10.6, 3.4, 0.3, 11.1, 5.2, 0.8, 0.03)
}
/// Low hills far off, two folds with hedges and a road of light. 160 m, made to repeat.
priv fn hills(mut k: Kit) {
    k.vary = 0.35
    for r in 0..3 { let z = -20.0 + 14.0 * r.to_f32(); let s = k.m[EARTH].positions.len(); k.c = [v(0.150, 0.155, 0.150), v(0.120, 0.125, 0.095), v(0.092, 0.096, 0.058)][r]; let nx = 180u64; let ny = 16u64; let t = uvs(EARTH)
        for j in 0..ny + 1 { for q in 0..nx + 1 { let x = -84.0 + 168.0 * q.to_f32() / nx.to_f32(); let a = x / 168.0 * 2.0 * PI; let f = r.to_f32()
            let top = [13.5f32, 9.2, 5.0][r] + [4.6f32, 3.2, 1.7][r] * (0.6 * sinf(a * 1.0 + f * 2.1) + 0.42 * sinf(a * 2.0 + 1.1 + f * 1.7) + 0.20 * sinf(a * 5.0 + f)) + 0.10 * NZ.fbm3(x * 0.6, f * 5.0, 0.0, 3u32) * sst(84.0, 76.0, absf(x)); let w = j.to_f32() / ny.to_f32()
            k.m[EARTH].vertex(v(x, mixf(-3.0, top, w), z - 9.0 * w * w), v(0.12 * cosf(a * 2.0 + f), 0.55 + 0.35 * w, 0.75 - 0.3 * w).unit(), x * t * 0.35, (mixf(0.0, top, w) + f * 3.0) * t) } }
        for j in 0..ny { for q in 0..nx { let o = s + j * (nx + 1) + q; k.m[EARTH].triangle(o, o + 1, o + nx + 2); k.m[EARTH].triangle(o, o + nx + 2, o + nx + 1) } } k.done(EARTH, s)
        // hedges and copses along the folds
        for q in 0..[60u64, 90, 120][r] { let x = -82.0 + 164.0 * k.r(); let a = x / 168.0 * 2.0 * PI; let f = r.to_f32(); let top = [13.5f32, 9.2, 5.0][r] + [4.6f32, 3.2, 1.7][r] * (0.6 * sinf(a * 1.0 + f * 2.1) + 0.42 * sinf(a * 2.0 + 1.1 + f * 1.7) + 0.20 * sinf(a * 5.0 + f)); let d = k.r(); let hs = [0.35f32, 0.55, 0.85][r]
            k.shade([v(0.090, 0.092, 0.088), v(0.062, 0.066, 0.046), v(0.045, 0.048, 0.028)][r], 0.35); let yy = if q % 3 == 0 { top } else { top * (1.0 - 0.55 * d) }; k.lump(LEAF, v(x, yy, z + 0.6 - 9.0 * (yy / top) * (yy / top)), hs * k.rr(0.8, 3.4), hs * k.rr(0.5, 1.2), hs, 0.6) } }
    k.ink(1.0, 0.62, 0.26); for _q in 0..13 { let x = k.rr(-70.0, 70.0); k.sp(GLOW, x, k.rr(1.4, 4.0), 12.5, k.rr(0.06, 0.11)) }
}
/// Foreground sedge and bulrush, big dark shapes near the lens.
priv fn sedge(mut k: Kit, kind: u64) {
    let n = if kind == 0 { 190u64 } else { 120u64 }; let dark = v(0.070, 0.066, 0.030)
    for q in 0..n { let u = k.r(); let x = mixf(-1.7, 1.7, u); let e = sinf(u * PI); k.shade(if q % 4 == 0 { v(0.17, 0.12, 0.045) } else { dark }, 0.5); k.blade(LEAF, v(x * 0.7, -0.5, k.rr(-0.4, 0.5)), v(x * 0.45 + 0.15 + k.rr(-0.25, 0.25), 1.0, 0.0), k.rr(1.1, 2.3) * (0.55 + 0.5 * e), k.rr(0.012, 0.024), k.rr(0.3, 1.7), k.rr(-0.8, 0.8)) }
    let m = if kind == 0 { 7u64 } else { 13u64 }
    for _q in 0..m { let x = k.rr(-0.9, 0.9); let h = k.rr(1.5, 2.5); let l = k.rr(-0.10, 0.22); k.ink(0.12, 0.10, 0.04); let t = v(x + l * h, h - 0.4, k.rr(-0.2, 0.3)); k.ln(REED, v(x, -0.5, 0.0), t, 0.010); k.shade(v(0.095, 0.045, 0.020), 0.2); k.pole(PLAIN, t, t.add(v(l * 0.22, 0.22, 0.0)), 0.030, 0.030, 0.0); k.ink(0.24, 0.18, 0.08); k.ln(REED, t.add(v(l * 0.22, 0.22, 0.0)), t.add(v(l * 0.36, 0.38, 0.0)), 0.005)
        for _w in 0..14 { k.shade(v(0.36, 0.29, 0.19), 0.3); k.blade(REED, t.add(v(l * 0.2 + k.rr(-0.02, 0.02), k.rr(0.12, 0.22), 0.03)), v(0.7 + k.rr(-0.3, 0.3), 0.5, 0.3), k.rr(0.04, 0.10), 0.006, 1.0, 0.3) } }
}
/// Mud flat seen from above, stood up like a wall: ribs, pools, prints, a few shells. wet = more water.
priv fn mudflat(mut k: Kit, wet: bool) {
    let s = k.m[MUD].positions.len(); let n = 260u64; k.vary = 0.30; k.ink(if wet { 0.110 } else { 0.150 }, if wet { 0.098 } else { 0.128 }, if wet { 0.074 } else { 0.082 })
    for j in 0..n + 1 { for q in 0..n + 1 { let x = 6.4 * q.to_f32() / n.to_f32() - 3.2; let y = 6.4 * j.to_f32() / n.to_f32() - 3.2
        let h = mudh(x, y, wet); let e = 0.02f32; let gx = (mudh(x + e, y, wet) - h) / e; let gy = (mudh(x, y + e, wet) - h) / e
        k.m[MUD].vertex(v(x, y, h), v(0.0 - gx, 0.0 - gy, 1.0).unit(), x * uvs(MUD), y * uvs(MUD)) } }
    for j in 0..n { for q in 0..n { let o = s + j * (n + 1) + q; k.m[MUD].triangle(o, o + 1, o + n + 2); k.m[MUD].triangle(o, o + n + 2, o + n + 1) } }
    k.done(MUD, s)
    if wet { k.vary = 0.0; k.ink(0.060, 0.072, 0.080); let f = 0.035f32; let b = k.m[GLASS].positions.len(); k.m[GLASS].push_quad([v(-3.2, -3.2, f), v(3.2, -3.2, f), v(3.2, 3.2, f), v(-3.2, 3.2, f)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 }); k.done(GLASS, b); k.vary = 0.3 }
    for _q in 0..120 { let x = k.rr(-3.1, 3.1); let y = k.rr(-3.1, 3.1); let r = k.r(); if r < 0.4 { k.shade(v(0.40, 0.37, 0.32), 0.3); k.lump(PLAIN, v(x, y, mudh(x, y, wet)), k.rr(0.015, 0.035), k.rr(0.012, 0.025), 0.012, 0.3) } else { k.shade(v(0.060, 0.072, 0.024), 0.4); k.blade(LEAF, v(x, y, mudh(x, y, wet) + 0.02), v(k.rr(-1.0, 1.0), k.rr(-1.0, 1.0), 0.05), k.rr(0.08, 0.30), 0.010, 0.1, 0.1) } }
}
priv fn mudh(x: f32, y: f32, wet: bool) -> f32 {
    let w = 0.5 * NZ.fbm3(x * 0.9, y * 0.9, 2.0, 3u32); let rib = sinf((y + 0.35 * w + 0.10 * sinf(x * 1.7)) * 13.0) * 0.016
    0.11 * NZ.fbm3(x * 0.8, y * 0.8, 6.0, 4u32) + rib * (0.4 + w) + 0.030 * NZ.fbm3(x * 5.0, y * 5.0, 1.0, 3u32) + (if wet { 0.02 } else { 0.05 })
}
/// Marsh turf from above: tussocks, straw, moss.
priv fn turf(mut k: Kit) {
    k.ink(0.085, 0.078, 0.036); k.bx(EARTH, -3.4, -3.4, -0.2, 3.4, 3.4, 0.0)
    for q in 0..5200 { let x = k.rr(-3.3, 3.3); let y = k.rr(-3.3, 3.3); let c = NZ.fbm3(x * 1.1, y * 1.1, 3.0, 3u32); k.shade(if c + k.rr(-0.3, 0.3) > 0.05 { v(0.24, 0.175, 0.070) } else { v(0.090, 0.105, 0.032) }, 0.55); k.blade(LEAF, v(x, y, 0.02 + 0.10 * k.r()), v(k.rr(-0.7, 0.9), k.rr(-1.0, 0.6), 0.15), k.rr(0.12, 0.38), 0.013, 0.2, 0.05); if q > 90000 { return } }
}
