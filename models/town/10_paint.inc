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

// ---- Signwriting ------------------------------------------------------------------
// Strokes on a unit body: x to the right, y up, 9 lifts the brush.
priv fn glyph(c: u8) -> Vec<f32> {
    match c {
        65u8 => [0.0, 0.0, 0.40, 1.0, 0.80, 0.0, 9.0, 0.0, 0.15, 0.34, 0.65, 0.34]
        66u8 => [0.06, 0.0, 0.06, 1.0, 0.40, 1.0, 0.58, 0.90, 0.60, 0.74, 0.50, 0.58, 0.06, 0.54, 9.0, 0.0, 0.30, 0.54, 0.54, 0.50, 0.68, 0.34, 0.66, 0.16, 0.50, 0.02, 0.06, 0.0]
        67u8 => [0.72, 0.76, 0.60, 0.94, 0.42, 1.0, 0.22, 0.94, 0.08, 0.74, 0.04, 0.50, 0.08, 0.26, 0.22, 0.06, 0.42, 0.0, 0.60, 0.06, 0.72, 0.24]
        68u8 => [0.06, 0.0, 0.06, 1.0, 0.34, 1.0, 0.58, 0.88, 0.72, 0.64, 0.72, 0.36, 0.58, 0.12, 0.34, 0.0, 0.06, 0.0]
        69u8 => [0.58, 1.0, 0.06, 1.0, 0.06, 0.0, 0.60, 0.0, 9.0, 0.0, 0.06, 0.53, 0.46, 0.53]
        70u8 => [0.58, 1.0, 0.06, 1.0, 0.06, 0.0, 9.0, 0.0, 0.06, 0.53, 0.46, 0.53]
        71u8 => [0.72, 0.76, 0.60, 0.94, 0.42, 1.0, 0.22, 0.94, 0.08, 0.74, 0.04, 0.50, 0.08, 0.26, 0.22, 0.06, 0.42, 0.0, 0.62, 0.06, 0.74, 0.20, 0.74, 0.46, 0.50, 0.46]
        72u8 => [0.06, 0.0, 0.06, 1.0, 9.0, 0.0, 0.70, 0.0, 0.70, 1.0, 9.0, 0.0, 0.06, 0.53, 0.70, 0.53]
        73u8 => [0.12, 0.0, 0.12, 1.0]
        74u8 => [0.46, 1.0, 0.46, 0.22, 0.36, 0.04, 0.20, 0.0, 0.06, 0.10, 0.03, 0.24]
        75u8 => [0.06, 0.0, 0.06, 1.0, 9.0, 0.0, 0.66, 1.0, 0.10, 0.44, 9.0, 0.0, 0.24, 0.58, 0.70, 0.0]
        76u8 => [0.06, 1.0, 0.06, 0.0, 0.58, 0.0]
        77u8 => [0.04, 0.0, 0.10, 1.0, 0.45, 0.16, 0.80, 1.0, 0.86, 0.0]
        78u8 => [0.06, 0.0, 0.06, 1.0, 0.70, 0.0, 0.70, 1.0]
        79u8 => [0.42, 1.0, 0.20, 0.94, 0.07, 0.74, 0.03, 0.50, 0.07, 0.26, 0.20, 0.06, 0.42, 0.0, 0.64, 0.06, 0.77, 0.26, 0.81, 0.50, 0.77, 0.74, 0.64, 0.94, 0.42, 1.0]
        80u8 => [0.06, 0.0, 0.06, 1.0, 0.42, 1.0, 0.60, 0.90, 0.64, 0.72, 0.56, 0.54, 0.40, 0.46, 0.06, 0.46]
        82u8 => [0.06, 0.0, 0.06, 1.0, 0.42, 1.0, 0.60, 0.90, 0.63, 0.74, 0.55, 0.58, 0.40, 0.51, 0.06, 0.51, 9.0, 0.0, 0.36, 0.51, 0.70, 0.0]
        83u8 => [0.58, 0.80, 0.50, 0.95, 0.32, 1.0, 0.14, 0.95, 0.06, 0.78, 0.12, 0.62, 0.32, 0.53, 0.52, 0.42, 0.62, 0.25, 0.54, 0.06, 0.34, 0.0, 0.14, 0.05, 0.05, 0.22]
        84u8 => [0.0, 1.0, 0.70, 1.0, 9.0, 0.0, 0.35, 1.0, 0.35, 0.0]
        85u8 => [0.06, 1.0, 0.06, 0.28, 0.16, 0.06, 0.38, 0.0, 0.60, 0.06, 0.70, 0.28, 0.70, 1.0]
        86u8 => [0.0, 1.0, 0.38, 0.0, 0.76, 1.0]
        87u8 => [0.0, 1.0, 0.26, 0.0, 0.52, 0.90, 0.78, 0.0, 1.04, 1.0]
        88u8 => [0.02, 1.0, 0.70, 0.0, 9.0, 0.0, 0.68, 1.0, 0.0, 0.0]
        89u8 => [0.0, 1.0, 0.36, 0.50, 0.72, 1.0, 9.0, 0.0, 0.36, 0.50, 0.36, 0.0]
        90u8 => [0.04, 1.0, 0.64, 1.0, 0.02, 0.0, 0.66, 0.0]
        38u8 => [0.74, 0.42, 0.52, 0.08, 0.28, 0.0, 0.08, 0.10, 0.06, 0.30, 0.44, 0.68, 0.44, 0.88, 0.30, 1.0, 0.16, 0.88, 0.18, 0.68, 0.74, 0.0]
        39u8 => [0.12, 1.0, 0.06, 0.74]
        46u8 => [0.08, 0.04, 0.10, 0.02]
        49u8 => [0.06, 0.80, 0.24, 1.0, 0.24, 0.0]
        55u8 => [0.0, 1.0, 0.56, 1.0, 0.18, 0.0]
        56u8 => [0.30, 0.54, 0.10, 0.70, 0.12, 0.92, 0.30, 1.0, 0.48, 0.92, 0.50, 0.70, 0.30, 0.54, 0.06, 0.34, 0.08, 0.08, 0.30, 0.0, 0.52, 0.08, 0.54, 0.34, 0.30, 0.54]
        57u8 => [0.50, 0.62, 0.30, 0.42, 0.10, 0.56, 0.08, 0.80, 0.28, 1.0, 0.50, 0.84, 0.50, 0.40, 0.36, 0.0]
        _ => []
    }
}
priv fn gwide(c: u8) -> f32 {
    if c == 32u8 { return 0.42 }
    if c == 73u8 || c == 39u8 || c == 46u8 { return 0.24 }
    let g = glyph(c)
    let w = 0.3f32
    let i = 0u64
    while i + 1 < g.len() { if g[i] < 5.0 && g[i] > w { w = g[i] }; i = i + 2 }
    w
}
priv fn text_wide(s: str) -> f32 {
    let w = 0.0f32
    for i in 0..s.len() { w = w + gwide(s.byte(i)) + 0.20 }
    w - 0.20
}
/// Paint one line of lettering. (x, y) is the left end of the baseline, in pixels from the top left.
priv fn letters(mut d: bloodshot.Color2D, s: str, x: f32, y: f32, hpx: f32, squeeze: f32, bold: f32, ink: bloodshot.Rgba2D, serif: bool) {
    let cur = x
    for i in 0..s.len() {
        let c = s.byte(i)
        let g = glyph(c)
        let has = false
        let lx = 0.0f32; let ly = 0.0f32
        let j = 0u64
        while j + 1 < g.len() {
            if g[j] > 5.0 { has = false; j = j + 2; continue }
            let shake = 0.6 * (rnd(i * 97 + j * 13 + s.len()) - 0.5)
            let x1 = cur + g[j] * hpx * squeeze + shake; let y1 = y - g[j + 1] * hpx + shake
            if has {
                let dx = absf(x1 - lx); let dy = absf(y1 - ly)
                let steep = dy / (dx + dy + 0.001)
                // A flat brush: broad on the way down, thin across, and N and A lean the right way.
                let w = hpx * bold * mixf(0.42, 1.0, steep)
                d.draw_line(px(lx, ly), px(x1, y1), w, ink)
            }
            // Serifs where a stem meets the line.
            let end = has == false || j + 3 >= g.len() || g[j + 2] > 5.0
            if serif && end && (g[j + 1] < 0.01 || g[j + 1] > 0.99) && c != 83u8 && c != 67u8 && c != 79u8 && c != 71u8 && c != 38u8 && c != 56u8 {
                let sw = hpx * 0.13
                d.draw_line(px(x1 - sw, y1), px(x1 + sw, y1), hpx * bold * 0.42, ink)
            }
            lx = x1; ly = y1; has = true
            j = j + 2
        }
        cur = cur + (gwide(c) + 0.20) * hpx * squeeze
    }
}
priv fn boxfill(mut d: bloodshot.Color2D, x0: f32, y0: f32, x1: f32, y1: f32, c: bloodshot.Rgba2D) {
    let a = std.f32.max(0.0, x0).to_u32(); let b = std.f32.max(0.0, y0).to_u32()
    let e = std.f32.min(d.w.to_f32(), x1).to_u32(); let f = std.f32.min(d.h.to_f32(), y1).to_u32()
    for y in b..f { for x in a..e {
        let n = NZ.fbm2(x.to_f32() * 0.021, y.to_f32() * 0.055 + c.r * 90.0, 3u32)
        d.set(x, y, dim(c, 1.0 + 0.22 * n))
    } }
}
/// One fascia board: ground, gold line, block shadow, letters.
priv fn board(mut d: bloodshot.Color2D, slot: u64, s: str, small: str, ground: bloodshot.Rgba2D, ink: bloodshot.Rgba2D, shade: bloodshot.Rgba2D, serif: bool) {
    let cw = 1024.0f32; let ch = 128.0f32
    let ox = if slot % 2 == 0 { 0.0f32 } else { 1024.0f32 }
    let oy = (slot / 2).to_f32() * 128.0
    boxfill(mut d, ox, oy, ox + cw, oy + ch, ground)
    let ln = dim(ink, 0.8)
    d.draw_line(px(ox + 16.0, oy + 11.0), px(ox + cw - 16.0, oy + 11.0), 3.0, ln)
    d.draw_line(px(ox + 16.0, oy + ch - 11.0), px(ox + cw - 16.0, oy + ch - 11.0), 3.0, ln)
    d.draw_line(px(ox + 16.0, oy + 11.0), px(ox + 16.0, oy + ch - 11.0), 3.0, ln)
    d.draw_line(px(ox + cw - 16.0, oy + 11.0), px(ox + cw - 16.0, oy + ch - 11.0), 3.0, ln)
    let hs = if small.len() > 0 { 58.0f32 } else { 72.0f32 }
    let full = text_wide(s)
    let sq = std.f32.min(1.25, (cw - 110.0) / (full * hs))
    let base = if small.len() > 0 { oy + 78.0 } else { oy + 100.0 }
    let x = ox + 0.5 * (cw - full * hs * sq)
    letters(mut d, s, x + 5.0, base + 5.0, hs, sq, 0.21, shade, serif)
    letters(mut d, s, x, base, hs, sq, 0.21, ink, serif)
    if small.len() > 0 {
        let sh = 19.0f32
        let w2 = text_wide(small)
        letters(mut d, small, ox + 0.5 * (cw - w2 * sh * 1.25), oy + 108.0, sh, 1.25, 0.20, ink, false)
    }
    // Weather: rain has thinned the paint from the bottom edge up.
    for y in oy.to_u32()..(oy + ch).to_u32() { for xx in ox.to_u32()..(ox + cw).to_u32() {
        let q = NZ.fbm2(xx.to_f32() * 0.035, y.to_f32() * 0.012, 4u32)
        let p = d.get(xx, y)
        d.set(xx, y, dim(p, 0.96 + 0.20 * q))
    } }
}
priv fn signs(mut g: bloodshot.Geometry3D) -> bloodshot.Map3D fails { bloodshot.Error } {
    let d = bloodshot.Color2D.fill(2048u32, 2048u32, rgb(0.1, 0.1, 0.1))
    let gold = rgb(0.80, 0.52, 0.14); let cream = rgb(0.80, 0.68, 0.45); let white = rgb(0.82, 0.78, 0.68)
    let blk = rgb(0.015, 0.014, 0.016)
    board(mut d, 0, "THE GOLDEN FRY", "FISH AND CHIPS FRIED TO ORDER", rgb(0.36, 0.035, 0.025), cream, blk, true)
    board(mut d, 1, "J. BRAITHWAITE & SONS", "IRONMONGERS   PARAFFIN   KEYS CUT", rgb(0.018, 0.062, 0.045), gold, blk, true)
    board(mut d, 2, "THE WOOL SHOP", "", rgb(0.055, 0.075, 0.190), white, blk, true)
    board(mut d, 3, "HOBBS  BAKER", "HOT BREAD AT SIX", rgb(0.60, 0.40, 0.20), rgb(0.12, 0.035, 0.02), rgb(0.38, 0.22, 0.09), true)
    board(mut d, 4, "THE LOCK KEEPER", "", rgb(0.030, 0.050, 0.040), gold, blk, true)
    board(mut d, 5, "ALES & STOUTS", "", rgb(0.030, 0.050, 0.040), cream, blk, true)
    board(mut d, 6, "TELEPHONE", "", rgb(0.80, 0.76, 0.62), rgb(0.02, 0.02, 0.02), rgb(0.6, 0.56, 0.45), false)
    board(mut d, 7, "WREN & CO. TAILORS", "", rgb(0.050, 0.030, 0.045), gold, blk, true)
    board(mut d, 8, "MARIGOLD", "", rgb(0.045, 0.110, 0.055), rgb(0.86, 0.55, 0.10), blk, true)
    board(mut d, 9, "CANAL STREET", "", rgb(0.70, 0.66, 0.54), blk, rgb(0.5, 0.46, 0.38), false)
    board(mut d, 10, "ALBION MILL", "", rgb(0.36, 0.30, 0.23), rgb(0.70, 0.62, 0.48), rgb(0.10, 0.07, 0.06), false)
    board(mut d, 11, "CHEMIST", "", rgb(0.030, 0.100, 0.100), cream, blk, true)
    board(mut d, 12, "BOOKS BOUGHT & SOLD", "", rgb(0.13, 0.035, 0.030), gold, blk, true)
    board(mut d, 13, "GREENGROCER", "", rgb(0.10, 0.17, 0.05), cream, blk, true)
    board(mut d, 14, "TEA", "", rgb(0.55, 0.42, 0.22), rgb(0.30, 0.03, 0.02), rgb(0.35, 0.24, 0.12), true)
    board(mut d, 15, "OPEN", "", rgb(0.70, 0.64, 0.48), rgb(0.35, 0.03, 0.02), rgb(0.4, 0.34, 0.24), false)
    d.upload_srgb(mut g)?
}
