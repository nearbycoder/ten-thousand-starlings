
// ---------------------------------------------------------------- the marsh, part one: Maud's pier

priv fn grey_wood() -> bloodshot.V3 { v(0.235, 0.195, 0.150) }
priv fn dark_wood() -> bloodshot.V3 { v(0.120, 0.092, 0.066) }
priv fn straw() -> bloodshot.V3 { v(0.360, 0.255, 0.105) }
priv fn plume() -> bloodshot.V3 { v(0.330, 0.215, 0.135) }

/// Ten metres of staging, seen from the side: two rows of piles, cap beams, stringers, boards, a rope rail.
priv fn staging(mut k: Kit, x0: f32, x1: f32, deck: f32, rail: bool) {
    let zf = 1.0f32; let zb = -1.0f32
    let bays = std.f32.round((x1 - x0) / 2.5).to_u64()
    for b in 0..bays {
        let x = x0 + 1.25 + 2.5 * b.to_f32()
        for row in 0..2 {
            let z = if row == 0 { zb } else { zf }
            k.shade(dark_wood(), 0.25); k.tide = 0.55
            let up = if row == 1 && rail { deck + k.rr(0.95, 1.12) } else { deck + k.rr(0.02, 0.30) }
            let lx = k.rr(-0.06, 0.06)
            k.pole(BARK, v(x + lx, -1.4, z), v(x, up, z), k.rr(0.125, 0.155), k.rr(0.105, 0.125), 0.05)
            k.tide = -99.0
            // iron hoop and a frayed lashing
            k.ink(0.10, 0.055, 0.030); k.turn(METAL, [pf(0.135, 0.0), pf(0.145, 0.01), pf(0.145, 0.05), pf(0.135, 0.06)], x, up - 0.12, z, 18u32)
            if row == 1 {
                k.shade(v(0.36, 0.28, 0.17), 0.2)
                for q in 0..4 { k.turn(PLAIN, [pf(0.125, 0.0), pf(0.150, 0.012), pf(0.150, 0.026), pf(0.125, 0.036)], x, deck - 0.34 + 0.036 * q.to_f32(), z, 16u32) }
                // barnacles and weed at the tide mark
                for _q in 0..26 {
                    let a = k.rr(-1.4, 1.4); let y = k.rr(0.10, 0.62)
                    k.ink(0.40, 0.38, 0.31); let s = k.rr(0.010, 0.022)
                    k.el(PLAIN, x + lx + 0.15 * sinf(a), y, z + 0.15 * cosf(a), s, s, s)
                }
                for _q in 0..12 {
                    let a = k.rr(-1.3, 1.3); k.shade(v(0.045, 0.070, 0.020), 0.5)
                    k.blade(LEAF, v(x + lx + 0.14 * sinf(a), k.rr(0.15, 0.55), z + 0.15 * cosf(a)), v(k.rr(-0.2, 0.2), -1.0, 0.3), k.rr(0.18, 0.50), 0.016, 0.1, k.rr(-0.6, 0.6))
                }
            }
        }
        // cross beam and a scissor brace
        k.shade(dark_wood(), 0.3)
        k.bar(WOOD, v(x + 0.17, deck - 0.20, zb - 0.35), v(x + 0.17, deck - 0.20, zf + 0.38), v(1.0, 0.0, 0.0), 0.055, 0.11, 0.02)
        k.tide = 0.55
        if b % 2 == 0 {
            k.bar(WOOD, v(x + 0.10, 0.20, zf - 0.10), v(x + 2.42, deck - 0.24, zf - 0.10), v(0.0, 1.0, 0.0), 0.065, 0.028, 0.05)
            k.bar(WOOD, v(x + 0.10, deck - 0.26, zf - 0.17), v(x + 2.42, 0.28, zf - 0.17), v(0.0, 1.0, 0.0), 0.060, 0.026, 0.05)
        }
        k.tide = -99.0
    }
    // stringers
    for q in 0..3 {
        let z = -0.8 + 0.82 * q.to_f32(); let x = x0
        while x < x1 - 0.1 {
            let e = minf(x1, x + 5.0); k.shade(dark_wood(), 0.25)
            k.bar(WOOD, v(x - 0.06, deck - 0.09 + k.rr(-0.012, 0.012), z), v(e + 0.06, deck - 0.09 + k.rr(-0.012, 0.012), z), v(0.0, 1.0, 0.0), 0.085, 0.040, 0.04)
            x = e
        }
    }
    // boards, laid across, each its own age
    let x = x0 + 0.09
    while x < x1 {
        let gap = k.r()
        if gap > 0.035 {
            k.shade(grey_wood(), 0.42)
            let over = k.rr(-0.05, 0.10)
            k.bar(WOOD, v(x, deck + 0.022 + k.rr(-0.006, 0.010), -1.22 - over), v(x + k.rr(-0.02, 0.02), deck + 0.022 + k.rr(-0.006, 0.014), 1.22 + over), v(1.0, 0.0, 0.0), 0.078 + k.rr(-0.006, 0.004), 0.021, 0.02)
        }
        x += 0.171
    }
    // edge board
    x = x0
    while x < x1 - 0.1 {
        let e = minf(x1, x + k.rr(2.4, 3.4)); if x1 - e < 0.7 { e = x1 }
        k.shade(grey_wood(), 0.30)
        k.bar(WOOD, v(x + 0.01, deck - 0.03 + k.rr(-0.01, 0.01), 1.33), v(e - 0.01, deck - 0.03 + k.rr(-0.01, 0.01), 1.33), v(0.0, 1.0, 0.0), 0.066, 0.017, 0.03)
        x = e
    }
    if rail {
        for b in 0..bays {
            let xa = x0 + 1.25 + 2.5 * b.to_f32(); let last = b + 1 == bays
            let xb = if last { x1 + 1.25 } else { xa + 2.5 }
            k.ink(0.33, 0.255, 0.155)
            k.cb(PLAIN, v(xa, deck + 0.88, 1.10), v(minf(xb, x1 + 1.25), deck + 0.88, 1.10), k.rr(0.13, 0.26), 0.020)
            k.turn(PLAIN, [pf(0.110, 0.0), pf(0.145, 0.018), pf(0.145, 0.040), pf(0.110, 0.055)], xa, deck + 0.86, 1.0, 16u32)
        }
    }
}

/// The far end, where she sits: steps, a lamp post, a mooring bitt, a bait bucket, the tally board.
priv fn pier_end(mut k: Kit) {
    let deck = 1.45f32
    staging(mut k, 0.0, 10.0, deck, false)
    // lamp post with a bracket
    k.shade(dark_wood(), 0.1); k.tide = 0.55
    k.pole(BARK, v(9.55, -1.4, 0.92), v(9.62, deck + 2.75, 0.92), 0.13, 0.085, 0.05); k.tide = -99.0
    k.shade(grey_wood(), 0.2)
    k.bar(WOOD, v(9.72, deck + 2.52, 0.95), v(8.78, deck + 2.58, 0.95), v(0.0, 1.0, 0.0), 0.045, 0.035, 0.02)
    k.bar(WOOD, v(9.58, deck + 2.02, 0.95), v(9.02, deck + 2.52, 0.95), v(0.0, 1.0, 0.0), 0.032, 0.025, 0.01)
    k.ink(0.05, 0.045, 0.04); k.ln(METAL, v(8.86, deck + 2.56, 0.98), v(8.86, deck + 2.42, 0.98), 0.011)
    k.lantern(8.86, deck + 2.44, 0.98, 1.05)
    // tall mooring posts at the end, roped
    for q in 0..2 {
        let x = 8.3 - 7.0 * q.to_f32(); k.shade(dark_wood(), 0.2); k.tide = 0.55
        k.pole(BARK, v(x, -1.4, 1.52), v(x + 0.05, deck + 0.72, 1.50), 0.14, 0.12, 0.05); k.tide = -99.0
        k.ink(0.40, 0.31, 0.19)
        for w in 0..5 { k.turn(PLAIN, [pf(0.12, 0.0), pf(0.158, 0.014), pf(0.158, 0.030), pf(0.12, 0.044)], x + 0.04, deck + 0.42 + 0.040 * w.to_f32(), 1.50, 16u32) }
        k.cb(PLAIN, v(x + 0.14, deck + 0.46, 1.58), v(x + 0.75, deck - 0.75, 1.66), 0.30, 0.019)
    }
    // ladder down to the water
    k.tide = 0.55
    for q in 0..2 { k.shade(dark_wood(), 0.2); k.bar(WOOD, v(3.10 + 0.46 * q.to_f32(), -0.9, 1.46), v(3.10 + 0.46 * q.to_f32(), deck + 0.75, 1.42), v(1.0, 0.0, 0.0), 0.036, 0.030, 0.02) }
    for q in 0..8 { k.shade(dark_wood(), 0.3); k.bar(WOOD, v(3.06, -0.55 + 0.29 * q.to_f32(), 1.46), v(3.60, -0.55 + 0.29 * q.to_f32() + k.rr(-0.02, 0.02), 1.46), v(0.0, 1.0, 0.0), 0.022, 0.018, 0.01) }
    k.tide = -99.0
    // bucket and coil of rope
    k.ink(0.14, 0.17, 0.19)
    k.turn(METAL, [pf(0.0, 0.0), pf(0.115, 0.0), pf(0.155, 0.28), pf(0.165, 0.285), pf(0.165, 0.30), pf(0.145, 0.30), pf(0.11, 0.05), pf(0.0, 0.05)], 1.95, deck + 0.05, 0.75, 24u32)
    k.ink(0.06, 0.06, 0.06); k.ring(METAL, 1.95, deck + 0.35, 0.75, 0.155, 0.007)
    k.ink(0.37, 0.29, 0.18)
    for w in 0..6 { let rr = 0.25 - 0.012 * w.to_f32(); let s = 0.021f32; k.turn(PLAIN, [pf(rr - s, 0.0), pf(rr, 0.0 - s), pf(rr + s, 0.0), pf(rr, s), pf(rr - s, 0.0)], 4.55 + k.rr(-0.02, 0.02), deck + 0.065 + 0.034 * w.to_f32(), 0.86, 26u32) }
    // the tally board: fifty years of chalk
    k.shade(dark_wood(), 0.1)
    k.bar(WOOD, v(6.05, deck, -0.95), v(6.05, deck + 1.72, -0.95), v(1.0, 0.0, 0.0), 0.04, 0.03, 0.02); k.bar(WOOD, v(7.05, deck, -0.95), v(7.05, deck + 1.70, -0.95), v(1.0, 0.0, 0.0), 0.04, 0.03, 0.02)
    k.ink(0.050, 0.062, 0.060); k.bb(PAINT, 5.96, deck + 0.86, -0.93, 7.14, deck + 1.62, -0.89, 0.008)
    k.shade(grey_wood(), 0.1); k.bar(WOOD, v(5.86, deck + 1.68, -0.90), v(7.24, deck + 1.69, -0.90), v(0.0, 0.0, 1.0), 0.09, 0.018, 0.02)
    k.ink(0.62, 0.62, 0.58)
    for r in 0..4 { for t in 0..9 {
        let q = t % 5; let tx = 6.05 + 0.105 * t.to_f32() + (t / 5).to_f32() * 0.05; let ty = deck + 1.44 - 0.165 * r.to_f32()
        if r == 3 && t > 2 { continue }
        if q < 4 { k.ln(PLAIN, v(tx, ty, -0.88), v(tx + k.rr(-0.01, 0.01), ty + 0.105, -0.88), 0.0065) } else { k.ln(PLAIN, v(tx - 0.42, ty + 0.02, -0.878), v(tx - 0.05, ty + 0.085, -0.878), 0.0065) }
    } }
}

/// Maud Petrie, 78. Wax coat, wool hat, scarf, boots, a clicker in one hand, on a folding chair. Faces right.
priv fn maud(mut k: Kit) {
    k.vary = 0.16
    let coat = v(0.105, 0.118, 0.062); let skin = v(0.52, 0.30, 0.215); let wool = v(0.46, 0.095, 0.060); let scarf = v(0.44, 0.31, 0.10)
    // chair: crossed tubes and slung canvas
    k.ink(0.34, 0.33, 0.31)
    for q in 0..2 { let z = -0.24 + 0.48 * q.to_f32()
        k.ln(METAL, v(-0.34, 0.02, z), v(0.27, 0.50, z), 0.014); k.ln(METAL, v(0.27, 0.02, z), v(-0.24, 0.46, z), 0.014); k.ln(METAL, v(-0.24, 0.42, z), v(-0.37, 1.02, z), 0.014)
        k.ln(METAL, v(-0.28, 0.66, z), v(0.20, 0.68, z), 0.013); k.ln(METAL, v(0.20, 0.68, z), v(0.24, 0.46, z), 0.013)
    }
    k.ink(0.12, 0.20, 0.26)
    k.bar(CLOTH, v(-0.25, 0.445, 0.0), v(0.27, 0.485, 0.0), v(0.0, 0.0, 1.0), 0.25, 0.010, 0.0); k.bar(CLOTH, v(-0.285, 0.60, 0.0), v(-0.365, 1.00, 0.0), v(0.0, 0.0, 1.0), 0.25, 0.010, 0.0)
    // boots and legs
    for q in 0..2 { let z = -0.10 + 0.20 * q.to_f32(); let kx = 0.36 + 0.05 * q.to_f32()
        k.ink(0.050, 0.075, 0.045)
        k.limb(PLAIN, [v(kx + 0.02, 0.34, z), v(kx + 0.02, 0.10, z), v(kx + 0.05, 0.055, z)], [0.066, 0.060, 0.058]); k.limb(PLAIN, [v(kx - 0.02, 0.050, z), v(kx + 0.10, 0.045, z), v(kx + 0.20, 0.036, z)], [0.052, 0.054, 0.034])
        k.ink(0.090, 0.085, 0.095); k.limb(CLOTH2, [v(-0.12, 0.555, z * 1.1), v(0.16, 0.585, z * 1.15), v(kx, 0.535, z), v(kx + 0.02, 0.30, z)], [0.105, 0.100, 0.085, 0.066])
    }
    // coat: heavy, belted, skirts over the knees
    k.c = coat
    k.limb(CLOTH2, [v(-0.15, 0.50, 0.0), v(-0.18, 0.66, 0.0), v(-0.165, 0.86, 0.0), v(-0.13, 1.02, 0.0), v(-0.095, 1.13, 0.0)], [0.190, 0.200, 0.198, 0.168, 0.095])
    k.shade(coat, 0.10); k.limb(CLOTH2, [v(-0.16, 0.54, 0.0), v(0.04, 0.60, 0.02), v(0.24, 0.585, 0.03), v(0.35, 0.50, 0.03)], [0.185, 0.175, 0.150, 0.105])
    k.ink(0.075, 0.045, 0.026); k.limb(CLOTH2, [v(-0.36, 0.705, 0.0), v(-0.37, 0.735, 0.0)], [0.02, 0.02])
    // far arm rests, near arm holds the notebook up on her knee, the other hand has the clicker
    k.shade(coat, 0.08); k.limb(CLOTH2, [v(-0.12, 1.03, 0.16), v(-0.10, 0.88, 0.235), v(-0.02, 0.755, 0.235), v(0.12, 0.735, 0.20), v(0.215, 0.765, 0.165)], [0.082, 0.077, 0.070, 0.058, 0.050])
    k.shade(coat, 0.12); k.limb(CLOTH2, [v(-0.11, 1.03, -0.16), v(-0.05, 0.88, -0.23), v(0.10, 0.775, -0.20), v(0.27, 0.88, -0.12)], [0.080, 0.074, 0.060, 0.046])
    k.c = coat.mul(0.55); k.limb(CLOTH2, [v(-0.15, 1.085, 0.0), v(-0.055, 1.105, 0.0)], [0.115, 0.092])
    k.c = skin; k.lump(PLAIN, v(0.262, 0.785, 0.150), 0.042, 0.030, 0.034, 0.10); k.lump(PLAIN, v(0.315, 0.915, -0.105), 0.036, 0.036, 0.030, 0.10)
    k.limb(PLAIN, [v(0.33, 0.93, -0.10), v(0.350, 0.965, -0.095)], [0.012, 0.009])
    k.ink(0.62, 0.60, 0.55); k.el(METAL, 0.345, 0.918, -0.075, 0.024, 0.028, 0.015)
    // notebook and pencil on her knee
    k.ink(0.25, 0.045, 0.035); k.bar(PLAIN, v(0.20, 0.715, 0.09), v(0.40, 0.775, 0.09), v(0.0, 0.0, 1.0), 0.135, 0.009, 0.0)
    k.ink(0.72, 0.66, 0.52); k.bar(PLAIN, v(0.205, 0.728, 0.09), v(0.395, 0.786, 0.09), v(0.0, 0.0, 1.0), 0.125, 0.007, 0.0)
    k.ink(0.62, 0.36, 0.06); k.ln(PLAIN, v(0.268, 0.780, 0.165), v(0.315, 0.875, 0.185), 0.005)
    // scarf, two turns and a tail blowing back
    k.c = scarf; k.lump(CLOTH2, v(-0.065, 1.150, 0.0), 0.102, 0.046, 0.108, 0.20); k.shade(scarf, 0.2); k.lump(CLOTH2, v(-0.050, 1.195, 0.0), 0.088, 0.036, 0.094, 0.20)
    k.c = scarf.mul(0.9); k.limb(CLOTH2, [v(-0.12, 1.15, 0.07), v(-0.24, 1.10, 0.11), v(-0.33, 1.02, 0.12), v(-0.41, 0.965, 0.10)], [0.036, 0.036, 0.034, 0.030])
    // head: looking up and out, a good nose, white hair escaping
    k.c = skin; k.el(PLAIN, -0.012, 1.300, 0.0, 0.088, 0.112, 0.082); k.el(PLAIN, 0.030, 1.262, 0.0, 0.058, 0.060, 0.058)
    k.ink(0.56, 0.31, 0.22); k.limb(PLAIN, [v(0.066, 1.330, 0.0), v(0.098, 1.303, 0.0), v(0.080, 1.284, 0.0)], [0.013, 0.018, 0.013]); k.el(PLAIN, 0.060, 1.248, 0.0, 0.022, 0.012, 0.025); k.el(PLAIN, 0.052, 1.212, 0.0, 0.028, 0.022, 0.030)
    k.ink(0.60, 0.36, 0.27); k.el(PLAIN, 0.045, 1.285, 0.058, 0.026, 0.024, 0.020)
    k.ink(0.04, 0.03, 0.03); k.el(PLAIN, 0.064, 1.325, 0.047, 0.010, 0.007, 0.008)
    k.ink(0.09, 0.09, 0.10); k.ring(METAL, 0.066, 1.322, 0.052, 0.023, 0.0028); k.ln(METAL, v(0.046, 1.325, 0.062), v(-0.045, 1.318, 0.082), 0.0028)
    k.ink(0.66, 0.64, 0.60)
    for q in 0..34 { let a = k.rr(-1.3, 0.3); k.blade(CLOTH2, v(-0.045 + 0.04 * a, k.rr(1.265, 1.345), 0.078 * cosf(a * 0.5)), v(-0.8 - k.r(), k.rr(-0.9, 0.5), 0.3), k.rr(0.05, 0.12), 0.0045, 0.8, k.rr(-0.6, 0.6)); if q > 60 { return } }
    // hat: thick knit with a turned brim and a bobble
    k.c = wool
    k.turn(CLOTH2, [pf(0.0, 0.145), pf(0.035, 0.140), pf(0.075, 0.110), pf(0.098, 0.060), pf(0.103, 0.015), pf(0.100, 0.0)], -0.022, 1.345, 0.0, 26u32)
    k.shade(wool, 0.2); k.turn(CLOTH2, [pf(0.098, 0.0), pf(0.114, 0.006), pf(0.116, 0.040), pf(0.104, 0.050)], -0.022, 1.338, 0.0, 26u32)
    k.ink(0.62, 0.50, 0.36); k.lump(CLOTH2, v(-0.030, 1.510, 0.0), 0.036, 0.034, 0.036, 0.35)
    // thermos and its cup, a canvas bag, on the boards
    k.ink(0.055, 0.12, 0.095); k.turn(METAL, [pf(0.0, 0.0), pf(0.047, 0.0), pf(0.050, 0.02), pf(0.050, 0.22), pf(0.040, 0.245), pf(0.0, 0.245)], 0.72, 0.0, 0.20, 22u32)
    k.ink(0.46, 0.44, 0.40); k.turn(METAL, [pf(0.0, 0.0), pf(0.036, 0.0), pf(0.040, 0.07), pf(0.0, 0.072)], 0.72, 0.245, 0.20, 22u32); k.turn(METAL, [pf(0.0, 0.0), pf(0.030, 0.0), pf(0.040, 0.055), pf(0.034, 0.055), pf(0.026, 0.01), pf(0.0, 0.01)], 0.86, 0.0, 0.26, 22u32)
    k.ink(0.24, 0.17, 0.085); k.lump(CLOTH2, v(-0.62, 0.135, 0.10), 0.19, 0.155, 0.12, 0.22); k.limb(CLOTH2, [v(-0.76, 0.22, 0.12), v(-0.70, 0.36, 0.14), v(-0.56, 0.37, 0.14), v(-0.48, 0.22, 0.12)], [0.011, 0.011, 0.011, 0.011])
}
priv const CLOTH2: u64 = 8

/// A soft tube through given points with given radii: arms, legs, coat, scarf.
priv fn Kit.limb(mut k: Kit, i: u64, pts: [bloodshot.V3], rad: [f32]) {
    let s = k.m[i].positions.len(); let sd = 16u64; let sub = 6u64; let n = (pts.len - 1) * sub; let seed = k.r() * 50.0
    let side = v(0.0, 0.0, 1.0)
    for j in 0..n + 1 {
        let q = minf(j.to_f32() / sub.to_f32(), (pts.len - 1).to_f32() - 0.0001); let a = q.to_u64(); let u = q - a.to_f32()
        let p0 = pts[if a == 0 { 0 } else { a - 1 }]; let p1 = pts[a]; let p2 = pts[a + 1]; let p3 = pts[if a + 2 >= pts.len { a + 1 } else { a + 2 }]
        let u2 = u * u; let u3 = u2 * u
        let p = p1.mul(2.0).add(p2.sub(p0).mul(u)).add(p0.mul(2.0).sub(p1.mul(5.0)).add(p2.mul(4.0)).sub(p3).mul(u2)).add(p1.mul(3.0).sub(p0).sub(p2.mul(3.0)).add(p3).mul(u3)).mul(0.5)
        let d = p2.sub(p0).mul(1.0).add(p0.mul(2.0).sub(p1.mul(5.0)).add(p2.mul(4.0)).sub(p3).mul(2.0 * u)).add(p1.mul(3.0).sub(p0).sub(p2.mul(3.0)).add(p3).mul(3.0 * u2)).unit()
        let r = mixf(rad[a], rad[a + 1], sst(0.0, 1.0, u))
        let up = side.cross(d).unit(); let sd2 = d.cross(up).unit()
        let cap = if j == 0 || j == n { 0.55 } else { 1.0 }
        for g in 0..sd + 1 {
            let th = 2.0 * PI * (g % sd).to_f32() / sd.to_f32()
            let w = NZ.fbm3(seed + cosf(th) * 1.2, q * 1.6, sinf(th) * 1.2, 3u32)
            let nn = up.mul(cosf(th)).add(sd2.mul(sinf(th)))
            k.m[i].vertex(p.add(nn.mul(r * cap * (1.0 + 0.16 * w))), nn, 0.0, 0.0)
        }
    }
    let w1 = sd + 1
    for j in 0..n { for g in 0..sd { let o = s + j * w1 + g; k.m[i].triangle(o, o + 1, o + w1 + 1); k.m[i].triangle(o, o + w1 + 1, o + w1) } }
    for e in 0..2 {
        let row = if e == 0 { s } else { s + n * w1 }; let c = pts[if e == 0 { 0 } else { pts.len - 1 }]; let other = pts[if e == 0 { 1 } else { pts.len - 2 }]
        let nn = c.sub(other).unit(); let b = k.m[i].positions.len(); let r = rad[if e == 0 { 0 } else { rad.len - 1 }]
        k.m[i].vertex(c.add(nn.mul(r * 0.35)), nn, 0.0, 0.0)
        for g in 0..sd { if e == 0 { k.m[i].triangle(b, row + g + 1, row + g) } else { k.m[i].triangle(b, row + g, row + g + 1) } }
    }
    k.done(i, s)
}
