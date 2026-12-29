priv fn rgb(r: f32, g: f32, b: f32) -> bloodshot.Rgba2D { bloodshot.Rgba2D { r, g, b, a: 1.0 } }
priv fn vary(a: bloodshot.Rgba2D, b: bloodshot.Rgba2D, t: f32) -> bloodshot.Rgba2D {
    rgb(mixf(a.r, b.r, t), mixf(a.g, b.g, t), mixf(a.b, b.b, t))
}
priv fn dim(a: bloodshot.Rgba2D, k: f32) -> bloodshot.Rgba2D { rgb(c01(a.r * k), c01(a.g * k), c01(a.b * k)) }
priv fn tn(u: f32, w: f32, px0: u32, oct: u32) -> f32 {
    NZ.fbm2_tile(u, w, bloodshot.TileNoiseOptions { period_x: px0, period_y: px0, octaves: oct, gain: 0.55 })
}
priv struct Tile { col: bloodshot.Map3D, nrm: bloodshot.Map3D, rgh: bloodshot.Map3D }
priv fn wrapi(a: i32, n: i32) -> i32 { let r = a % n; if r < 0 { r + n } else { r } }

/// kind 0 brick, 1 ashlar, 2 slate, 3 cobbles, 4 brushed paint
priv fn tile(mut g: bloodshot.Geometry3D, kind: u32, n: u32) -> Tile fails { bloodshot.Error } {
    let col = bloodshot.Color2D.zeros(n, n)
    let hgt = bloodshot.Field2D.zeros(n, n)
    let rgh = bloodshot.Field2D.zeros(n, n)
    for y in 0..n { for x in 0..n {
        let u = (x.to_f32() + 0.5) / n.to_f32()
        let w = 1.0 - (y.to_f32() + 0.5) / n.to_f32()
        let big = tn(u, w, 3u32, 4u32)
        let fine = tn(u, w, 24u32, 3u32)
        let h = 0.0f32
        let r = 0.8f32
        let c = rgb(0.5, 0.5, 0.5)
        if kind == 4u32 {
            // Brush drag: long horizontal hairs with dry patches.
            let hair = NZ.fbm2_tile(u, w, bloodshot.TileNoiseOptions { period_x: 5u32, period_y: 70u32, octaves: 3u32, gain: 0.6 })
            let k = 0.70 + 0.22 * big + 0.24 * (hair - 0.5)
            c = rgb(c01(k * 1.02), c01(k), c01(k * 0.97))
            h = 0.6 * hair + 0.4 * fine
            r = 0.45 + 0.35 * big
        } else if kind == 5u32 {
            // Dressed stone: grain, tool marks across, pits, and paler places where it has weathered.
            let tool = NZ.fbm2_tile(u + 0.02 * fine, w, bloodshot.TileNoiseOptions { period_x: 70u32, period_y: 9u32, octaves: 2u32, gain: 0.5 })
            let pit = NZ.worley2_tile(u, w, 34u32, 34u32); let hole = sst(0.0, 0.16, pit.0)
            let k = (0.62 + 0.76 * big) * (0.80 + 0.40 * fine) * (0.72 + 0.28 * hole)
            c = dim(vary(rgb(0.34, 0.285, 0.215), rgb(0.265, 0.245, 0.22), sst(0.35, 0.65, tn(u, w, 6u32, 3u32))), k)
            h = 0.45 * fine + 0.25 * tool + 0.35 * hole + 0.3 * big; r = 0.84
        } else if kind == 3u32 {
            let q = NZ.worley2_tile(u + 0.012 * (fine - 0.5), w + 0.012 * (big - 0.5), 11u32, 13u32)
            let e = sst(0.02, 0.30, q.1)
            h = e * (0.75 + 0.25 * fine)
            let id = NZ.fbm2_tile(u, w, bloodshot.TileNoiseOptions { period_x: 11u32, period_y: 13u32, octaves: 1u32, gain: 0.5 })
            c = dim(vary(rgb(0.15, 0.15, 0.17), rgb(0.26, 0.22, 0.20), sst(0.3, 0.7, id)), (0.25 + 0.85 * e) * (0.75 + 0.5 * fine))
            r = mixf(0.25, 0.62, e * (0.4 + 0.6 * fine))
        } else {
            let nx = if kind == 0u32 { 8.0f32 } else if kind == 1u32 { 3.0f32 } else { 8.0f32 }
            let ny = if kind == 0u32 { 24.0f32 } else if kind == 1u32 { 6.0f32 } else { 12.0f32 }
            let fy = w * ny
            let row = std.f32.floor(fy)
            let ry = row.to_i32()
            let off = if ry % 2 == 0 { 0.0f32 } else { 0.5f32 }
            let wob = 0.05 * (fine - 0.5)
            let fx = u * nx + off
            let cx = std.f32.floor(fx)
            let ix = wrapi(cx.to_i32(), nx.to_i32())
            let tx = fx - cx; let ty = fy - row
            let id = NZ.hash2(ix * 7 + 3, ry * 13 + kind.to_i32() * 97)
            let id2 = NZ.hash2(ix * 31 + 11, ry * 5 + 41)
            // Distance to the joint in brick heights.
            let asp = (1.0 / nx) / (1.0 / ny)
            let dx = std.f32.min(tx, 1.0 - tx) * asp + wob
            let dy = std.f32.min(ty, 1.0 - ty) + wob
            let d = std.f32.min(dx, dy)
            if kind == 0u32 {
                let e = sst(0.05, 0.20, d)
                h = e * (0.7 + 0.18 * id2 + 0.3 * (fine - 0.5))
                let base = if id > 0.90 { rgb(0.13, 0.055, 0.055) } else if id > 0.70 { rgb(0.42, 0.175, 0.085) } else { vary(rgb(0.27, 0.090, 0.052), rgb(0.37, 0.130, 0.070), id2) }
                let mort = rgb(0.23, 0.19, 0.155)
                c = dim(vary(mort, base, e), (0.62 + 0.62 * big) * (0.80 + 0.40 * fine))
                r = mixf(0.95, 0.70 + 0.2 * id2, e)
            } else if kind == 1u32 {
                let e = sst(0.012, 0.06, d)
                h = e * (0.75 + 0.12 * id2 + 0.35 * (fine - 0.5))
                let base = vary(rgb(0.40, 0.335, 0.25), rgb(0.29, 0.255, 0.215), id)
                c = dim(vary(rgb(0.11, 0.095, 0.08), base, e), (0.50 + 0.80 * big) * (0.84 + 0.32 * fine))
                r = 0.86
            } else {
                // Slates: each course laps the one below, so it is high at its lower edge.
                let gap = sst(0.02, 0.06, std.f32.min(tx, 1.0 - tx) * asp)
                let lip = sst(0.0, 0.10, ty)
                h = gap * (0.35 + 0.65 * (1.0 - ty)) * lip
                let base = vary(rgb(0.105, 0.110, 0.140), rgb(0.200, 0.180, 0.200), id * id)
                let moss = sst(0.60, 0.80, big) * 0.55
                c = dim(vary(base, rgb(0.17, 0.16, 0.085), moss), (0.35 + 0.65 * gap * lip) * (0.78 + 0.44 * fine) * (0.85 + 0.3 * id2))
                r = 0.42 + 0.35 * fine
            }
        }
        col.set(x, y, c); hgt.set(x, y, h); rgh.set(x, y, r)
    } }
    let amt = if kind == 4u32 { 2.0f32 } else if kind == 3u32 { 5.0f32 } else { 3.2f32 }
    Tile { col: col.upload_srgb(mut g)?, nrm: hgt.to_normal(amt, .Repeat).upload_normal16(mut g)?, rgh: rgh.upload_linear(mut g)? }
}

