priv fn blot(mut d: bloodshot.Color2D, x: f32, y: f32, r: f32, c: bloodshot.Rgba2D) { d.draw_disc(px(x, y), r, c) }
priv fn bar(mut d: bloodshot.Color2D, x0: f32, y0: f32, x1: f32, y1: f32, w: f32, c: bloodshot.Rgba2D) { d.draw_line(px(x0, y0), px(x1, y1), w, c) }
/// Lamplight on the back wall of a room.
priv fn glowwall(mut d: bloodshot.Color2D, x0: f32, y0: f32, w: f32, h: f32, lx: f32, ly: f32, near: bloodshot.Rgba2D, away: bloodshot.Rgba2D, r: f32) {
    for y in y0.to_u32()..(y0 + h).to_u32() { for x in x0.to_u32()..(x0 + w).to_u32() {
        let dx = (x.to_f32() - x0 - lx * w) / h; let dy = (y.to_f32() - y0 - ly * h) / h
        let q = 1.0 / (1.0 + (dx * dx + dy * dy) / (r * r))
        let n = NZ.fbm2(x.to_f32() * 0.02, y.to_f32() * 0.03, 3u32)
        d.set(x, y, dim(vary(away, near, q), 1.0 + 0.16 * n))
    } }
}
/// Hanging cloth, lit from behind.
priv fn drape(mut d: bloodshot.Color2D, x0: f32, x1: f32, y0: f32, y1: f32, c: bloodshot.Rgba2D, folds: f32, seed: f32) {
    for y in y0.to_u32()..y1.to_u32() { for x in x0.to_u32()..x1.to_u32() {
        let u = (x.to_f32() - x0) / (x1 - x0); let w = (y.to_f32() - y0) / (y1 - y0)
        let f = 0.5 + 0.5 * sinf(u * folds * 6.283 + 1.4 * NZ.fbm2(u * 3.0 + seed, w * 1.5, 2u32))
        d.set(x, y, dim(c, (0.42 + 0.75 * f * f) * (1.06 - 0.32 * w)))
    } }
}
/// 4 x 2 upstairs windows, 256 x 384 each.
priv fn rooms(mut g: bloodshot.Geometry3D) -> bloodshot.Map3D fails { bloodshot.Error } {
    let d = bloodshot.Color2D.fill(1024u32, 768u32, rgb(0.0, 0.0, 0.0))
    let warm = rgb(1.0, 0.66, 0.26); let deep = rgb(0.42, 0.17, 0.045); let ink = rgb(0.07, 0.028, 0.012)
    // 0 a table lamp and open curtains
    glowwall(mut d, 0.0, 0.0, 256.0, 384.0, 0.62, 0.62, warm, deep, 0.42)
    drape(mut d, 0.0, 62.0, 0.0, 384.0, rgb(0.62, 0.20, 0.09), 3.0, 1.0); drape(mut d, 200.0, 256.0, 0.0, 384.0, rgb(0.62, 0.20, 0.09), 3.0, 2.0)
    bar(mut d, 158.0, 300.0, 158.0, 384.0, 8.0, ink); bar(mut d, 128.0, 262.0, 142.0, 214.0, 14.0, rgb(1.0, 0.88, 0.6)); bar(mut d, 142.0, 220.0, 176.0, 220.0, 20.0, rgb(1.0, 0.90, 0.62)); bar(mut d, 134.0, 254.0, 184.0, 254.0, 30.0, rgb(1.0, 0.86, 0.52))
    // 1 drawn, amber
    drape(mut d, 256.0, 384.0, 0.0, 384.0, rgb(0.98, 0.50, 0.14), 5.0, 3.0); drape(mut d, 384.0, 512.0, 0.0, 384.0, rgb(1.0, 0.54, 0.16), 5.0, 4.0)
    bar(mut d, 384.0, 0.0, 384.0, 384.0, 5.0, rgb(1.0, 0.80, 0.42))
    // 2 half net, a plant on the sill
    glowwall(mut d, 512.0, 0.0, 256.0, 384.0, 0.4, 0.2, rgb(1.0, 0.76, 0.38), rgb(0.56, 0.28, 0.09), 0.5)
    drape(mut d, 512.0, 768.0, 190.0, 384.0, rgb(0.92, 0.66, 0.36), 11.0, 5.0)
    bar(mut d, 512.0, 190.0, 768.0, 190.0, 4.0, ink)
    for i in 0..9 { let a = -2.5 + 0.24 * i.to_f32(); bar(mut d, 706.0, 330.0, 706.0 + 70.0 * cosf(a - 0.3), 330.0 + 88.0 * sinf(a), 9.0, rgb(0.06, 0.055, 0.015)) }
    blot(mut d, 706.0, 352.0, 24.0, rgb(0.16, 0.05, 0.02))
    // 3 someone looking out
    glowwall(mut d, 768.0, 0.0, 256.0, 384.0, 0.5, 0.35, warm, rgb(0.48, 0.21, 0.06), 0.55)
    blot(mut d, 884.0, 190.0, 34.0, ink); bar(mut d, 884.0, 224.0, 884.0, 244.0, 26.0, ink); bar(mut d, 862.0, 300.0, 906.0, 300.0, 100.0, ink); bar(mut d, 862.0, 384.0, 906.0, 384.0, 104.0, ink)
    drape(mut d, 768.0, 818.0, 0.0, 384.0, rgb(0.34, 0.30, 0.16), 3.0, 6.0); drape(mut d, 978.0, 1024.0, 0.0, 384.0, rgb(0.34, 0.30, 0.16), 3.0, 7.0)
    // 4 a tree with coloured lights
    glowwall(mut d, 0.0, 384.0, 256.0, 384.0, 0.3, 0.3, warm, deep, 0.45)
    for i in 0..15 { let q = i.to_f32() / 14.0; let y = 470.0 + 270.0 * q; let w = 12.0 + 84.0 * q; bar(mut d, 150.0 - w, y + 10.0, 150.0, y - 16.0, 16.0, rgb(0.025, 0.060, 0.020)); bar(mut d, 150.0 + w, y + 10.0, 150.0, y - 16.0, 16.0, rgb(0.025, 0.060, 0.020)) }
    for i in 0..34 {
        let q = rnd(i * 3 + 1); let w = (12.0 + 78.0 * q) * (2.0 * rnd(i * 7 + 2) - 1.0)
        let c = if i % 4 == 0 { rgb(1.0, 0.12, 0.06) } else if i % 4 == 1 { rgb(0.25, 0.62, 1.0) } else if i % 4 == 2 { rgb(1.0, 0.82, 0.3) } else { rgb(0.35, 1.0, 0.3) }
        blot(mut d, 150.0 + w, 474.0 + 266.0 * q, 6.0, c)
    }
    blot(mut d, 150.0, 454.0, 11.0, rgb(1.0, 0.9, 0.5))
    // 5 drawn, red
    drape(mut d, 256.0, 384.0, 384.0, 768.0, rgb(0.80, 0.20, 0.075), 6.0, 8.0); drape(mut d, 384.0, 512.0, 384.0, 768.0, rgb(0.84, 0.23, 0.085), 6.0, 9.0)
    // 6 pendant lamp, pictures, back of a chair
    glowwall(mut d, 512.0, 384.0, 256.0, 384.0, 0.5, 0.33, rgb(1.0, 0.80, 0.44), rgb(0.52, 0.26, 0.08), 0.42)
    bar(mut d, 640.0, 384.0, 640.0, 480.0, 4.0, ink); bar(mut d, 612.0, 502.0, 668.0, 502.0, 20.0, rgb(0.28, 0.08, 0.03)); blot(mut d, 640.0, 518.0, 13.0, rgb(1.0, 0.95, 0.75))
    boxfill(mut d, 540.0, 540.0, 584.0, 600.0, rgb(0.20, 0.09, 0.03)); boxfill(mut d, 547.0, 547.0, 577.0, 593.0, rgb(0.55, 0.42, 0.20)); boxfill(mut d, 700.0, 556.0, 740.0, 596.0, rgb(0.20, 0.09, 0.03))
    bar(mut d, 660.0, 700.0, 730.0, 700.0, 70.0, ink)
    // 7 the television
    glowwall(mut d, 768.0, 384.0, 256.0, 384.0, 0.25, 0.7, rgb(0.42, 0.60, 0.80), rgb(0.075, 0.075, 0.12), 0.32)
    drape(mut d, 768.0, 806.0, 384.0, 768.0, rgb(0.22, 0.16, 0.18), 2.0, 11.0); drape(mut d, 970.0, 1024.0, 384.0, 768.0, rgb(0.22, 0.16, 0.18), 3.0, 12.0)
    d.upload_srgb(mut g)?
}
priv fn shelf(mut d: bloodshot.Color2D, x0: f32, x1: f32, y: f32, c: bloodshot.Rgba2D) { bar(mut d, x0, y, x1, y, 7.0, c); bar(mut d, x0, y + 7.0, x1, y + 7.0, 4.0, dim(c, 0.3)) }
/// 2 x 3 shop interiors, 1024 x 512 each.
priv fn shops(mut g: bloodshot.Geometry3D) -> bloodshot.Map3D fails { bloodshot.Error } {
    let d = bloodshot.Color2D.fill(2048u32, 1536u32, rgb(0.0, 0.0, 0.0))
    let ink = rgb(0.055, 0.026, 0.014)
    // 0 the chip shop: white tile, steel range, a menu, two people working
    glowwall(mut d, 0.0, 0.0, 1024.0, 512.0, 0.5, 0.15, rgb(1.0, 0.92, 0.66), rgb(0.74, 0.52, 0.25), 0.9)
    for i in 0..22 { bar(mut d, i.to_f32() * 48.0, 0.0, i.to_f32() * 48.0, 300.0, 2.0, rgb(0.60, 0.42, 0.22)) }
    for i in 0..8 { bar(mut d, 0.0, i.to_f32() * 40.0, 1024.0, i.to_f32() * 40.0, 2.0, rgb(0.60, 0.42, 0.22)) }
    boxfill(mut d, 90.0, 40.0, 420.0, 190.0, rgb(0.035, 0.030, 0.028))
    letters(mut d, "COD", 112.0, 82.0, 24.0, 1.0, 0.16, rgb(1.0, 0.9, 0.7), false); letters(mut d, "HADDOCK", 112.0, 124.0, 24.0, 1.0, 0.16, rgb(1.0, 0.9, 0.7), false); letters(mut d, "PEAS", 112.0, 166.0, 24.0, 1.0, 0.16, rgb(0.6, 0.9, 0.3), false)
    letters(mut d, "1.7", 340.0, 82.0, 24.0, 1.0, 0.16, rgb(1.0, 0.6, 0.3), false); letters(mut d, "1.9", 340.0, 124.0, 24.0, 1.0, 0.16, rgb(1.0, 0.6, 0.3), false); letters(mut d, ".8", 350.0, 166.0, 24.0, 1.0, 0.16, rgb(1.0, 0.6, 0.3), false)
    boxfill(mut d, 480.0, 190.0, 1024.0, 330.0, rgb(0.42, 0.36, 0.28)); bar(mut d, 480.0, 196.0, 1024.0, 196.0, 8.0, rgb(1.0, 0.90, 0.66))
    for i in 0..5 { boxfill(mut d, 500.0 + i.to_f32() * 104.0, 214.0, 588.0 + i.to_f32() * 104.0, 300.0, rgb(1.0, 0.66, 0.20)); for j in 0..26 { let a = i * 100 + j; bar(mut d, 506.0 + i.to_f32() * 104.0 + 74.0 * rnd(a), 268.0 + 28.0 * rnd(a + 500), 512.0 + i.to_f32() * 104.0 + 70.0 * rnd(a + 900), 266.0 + 28.0 * rnd(a + 700), 5.0, rgb(0.95, 0.72, 0.24)) } }
    boxfill(mut d, 0.0, 330.0, 1024.0, 512.0, rgb(0.50, 0.10, 0.055)); bar(mut d, 0.0, 332.0, 1024.0, 332.0, 14.0, rgb(1.0, 0.86, 0.60))
    for i in 0..2 { let x = 620.0 + 230.0 * i.to_f32(); bar(mut d, x, 250.0, x, 350.0, 96.0, rgb(0.90, 0.82, 0.66)); blot(mut d, x, 162.0, 32.0, rgb(0.62, 0.32, 0.18)); bar(mut d, x - 26.0, 140.0, x + 26.0, 140.0, 26.0, rgb(0.95, 0.90, 0.78)) }
    // 1 the ironmonger: everything hangs
    glowwall(mut d, 1024.0, 0.0, 1024.0, 512.0, 0.4, 0.3, rgb(1.0, 0.66, 0.27), rgb(0.42, 0.19, 0.06), 0.7)
    for i in 0..4 { let y = 120.0 + 104.0 * i.to_f32(); shelf(mut d, 1024.0, 2048.0, y, rgb(0.22, 0.09, 0.035)) }
    for i in 0..60 {
        let y = 116.0 + 104.0 * (i % 4).to_f32(); let x = 1040.0 + 980.0 * rnd(i * 5 + 1); let h = 30.0 + 44.0 * rnd(i * 5 + 2)
        let c = if i % 5 == 0 { rgb(0.55, 0.09, 0.04) } else if i % 5 == 1 { rgb(0.10, 0.18, 0.12) } else if i % 5 == 2 { rgb(0.70, 0.48, 0.18) } else if i % 5 == 3 { rgb(0.36, 0.33, 0.30) } else { ink }
        bar(mut d, x, y - h, x, y - 14.0, 18.0 + 18.0 * rnd(i * 5 + 3), c)
    }
    for i in 0..15 { let x = 1056.0 + 66.0 * i.to_f32(); let l = 70.0 + 90.0 * rnd(i + 80); bar(mut d, x, 0.0, x, l, 6.0, ink); if i % 3 == 0 { bar(mut d, x - 20.0, l, x + 20.0, l, 16.0, rgb(0.30, 0.28, 0.27)) } else if i % 3 == 1 { blot(mut d, x, l + 8.0, 20.0, rgb(0.45, 0.24, 0.09)) } else { bar(mut d, x, l, x, l + 34.0, 24.0, rgb(0.24, 0.23, 0.24)) } }
    bar(mut d, 1500.0, 330.0, 1500.0, 512.0, 116.0, rgb(0.28, 0.22, 0.14)); blot(mut d, 1500.0, 238.0, 36.0, rgb(0.58, 0.30, 0.16)); bar(mut d, 1468.0, 214.0, 1532.0, 214.0, 18.0, rgb(0.16, 0.14, 0.12))
    // 2 the wool shop: pigeonholes of colour
    glowwall(mut d, 0.0, 512.0, 1024.0, 512.0, 0.5, 0.2, rgb(1.0, 0.82, 0.50), rgb(0.62, 0.34, 0.14), 0.9)
    for j in 0..5 { for i in 0..13 {
        let x = 26.0 + 77.0 * i.to_f32(); let y = 528.0 + 82.0 * j.to_f32()
        let q = rnd(i * 17 + j * 53); let s = (i * 3 + j * 5) % 7
        let c = if s == 0 { rgb(0.80, 0.10, 0.08) } else if s == 1 { rgb(0.95, 0.60, 0.10) } else if s == 2 { rgb(0.12, 0.30, 0.55) } else if s == 3 { rgb(0.80, 0.70, 0.52) } else if s == 4 { rgb(0.10, 0.34, 0.24) } else if s == 5 { rgb(0.62, 0.20, 0.36) } else { rgb(0.42, 0.22, 0.52) }
        boxfill(mut d, x, y, x + 70.0, y + 72.0, rgb(0.20, 0.09, 0.04))
        for b in 0..5 { let bx = x + 16.0 + 19.0 * (b % 3).to_f32() + (if b > 2 { 9.0f32 } else { 0.0 }); let by = y + (if b > 2 { 34.0f32 } else { 56.0 }); blot(mut d, bx, by, 13.0, dim(c, 0.75 + 0.5 * rnd(b + i * 5 + j * 71) + 0.1 * q)); bar(mut d, bx - 7.0, by - 6.0, bx + 7.0, by + 4.0, 2.5, dim(c, 1.6)); bar(mut d, bx - 8.0, by + 1.0, bx + 5.0, by + 8.0, 2.5, dim(c, 0.4)) }
    } }
    boxfill(mut d, 0.0, 944.0, 1024.0, 1024.0, rgb(0.36, 0.17, 0.07))
    for i in 0..3 { let x = 190.0 + 310.0 * i.to_f32(); let c = if i == 0 { rgb(0.86, 0.50, 0.08) } else if i == 1 { rgb(0.16, 0.34, 0.52) } else { rgb(0.70, 0.14, 0.12) }; bar(mut d, x, 860.0, x, 930.0, 96.0, c); bar(mut d, x - 60.0, 850.0, x - 78.0, 930.0, 30.0, dim(c, 0.8)); bar(mut d, x + 60.0, 850.0, x + 78.0, 930.0, 30.0, dim(c, 0.8)); for q in 0..5 { bar(mut d, x - 44.0, 846.0 + 20.0 * q.to_f32(), x + 44.0, 846.0 + 20.0 * q.to_f32(), 4.0, dim(c, if q % 2 == 0 { 1.7 } else { 0.5 })) }; blot(mut d, x, 798.0, 12.0, ink) }
    // 3 the bakery
    glowwall(mut d, 1024.0, 512.0, 1024.0, 512.0, 0.5, 0.2, rgb(1.0, 0.80, 0.42), rgb(0.62, 0.31, 0.10), 0.9)
    for j in 0..3 { let y = 640.0 + 108.0 * j.to_f32(); shelf(mut d, 1040.0, 2032.0, y, rgb(0.42, 0.19, 0.07)); for i in 0..13 { let x = 1070.0 + 76.0 * i.to_f32() + 8.0 * rnd(i + j * 40); let h = 15.0 + 14.0 * rnd(i * 3 + j * 29); let c = vary(rgb(0.78, 0.38, 0.11), rgb(0.50, 0.19, 0.05), rnd(i * 11 + j * 7)); bar(mut d, x - 15.0, y - h - 4.0, x + 15.0, y - h - 4.0, h * 2.0, c); bar(mut d, x - 12.0, y - h - 13.0, x + 12.0, y - h - 13.0, 9.0, dim(c, 1.5)); bar(mut d, x - 7.0, y - h - 16.0, x - 2.0, y - h + 2.0, 3.0, dim(c, 0.5)); bar(mut d, x + 4.0, y - h - 16.0, x + 9.0, y - h + 2.0, 3.0, dim(c, 0.5)) } }
    boxfill(mut d, 1024.0, 900.0, 2048.0, 1024.0, rgb(0.72, 0.56, 0.34))
    for i in 0..5 { let x = 1130.0 + 200.0 * i.to_f32(); bar(mut d, x, 880.0, x, 920.0, 8.0, rgb(0.9, 0.86, 0.75)); bar(mut d, x - 52.0, 878.0, x + 52.0, 878.0, 9.0, rgb(1.0, 0.95, 0.84)); let c = if i % 3 == 0 { rgb(0.95, 0.70, 0.60) } else if i % 3 == 1 { rgb(0.98, 0.92, 0.76) } else { rgb(0.35, 0.13, 0.06) }; bar(mut d, x - 26.0, 852.0, x + 26.0, 852.0, 44.0, c); bar(mut d, x - 30.0, 834.0, x + 30.0, 834.0, 10.0, dim(c, 1.25)); blot(mut d, x, 824.0, 8.0, rgb(0.86, 0.05, 0.03)) }
    // 4 the pub: bottles, brass, heads
    glowwall(mut d, 0.0, 1024.0, 1024.0, 512.0, 0.5, 0.3, rgb(1.0, 0.62, 0.20), rgb(0.50, 0.17, 0.04), 0.8)
    for j in 0..2 { let y = 1140.0 + 92.0 * j.to_f32(); shelf(mut d, 200.0, 830.0, y, rgb(0.18, 0.06, 0.02)); for i in 0..25 { let x = 216.0 + 25.0 * i.to_f32(); let c = if i % 4 == 0 { rgb(0.10, 0.22, 0.06) } else if i % 4 == 1 { rgb(0.70, 0.28, 0.05) } else if i % 4 == 2 { rgb(0.95, 0.76, 0.40) } else { rgb(0.30, 0.07, 0.03) }; bar(mut d, x, y - 44.0, x, y - 12.0, 13.0, c); bar(mut d, x, y - 62.0, x, y - 48.0, 5.0, c) } }
    boxfill(mut d, 0.0, 1390.0, 1024.0, 1536.0, rgb(0.20, 0.065, 0.025)); bar(mut d, 0.0, 1392.0, 1024.0, 1392.0, 12.0, rgb(0.95, 0.56, 0.18))
    for i in 0..4 { let x = 330.0 + 70.0 * i.to_f32(); bar(mut d, x, 1330.0, x, 1384.0, 9.0, rgb(0.95, 0.66, 0.24)) }
    for i in 0..5 { let x = 110.0 + 200.0 * i.to_f32() + 40.0 * rnd(i + 3); bar(mut d, x - 26.0, 1420.0, x + 26.0, 1420.0, 104.0, ink); bar(mut d, x - 26.0, 1530.0, x + 26.0, 1530.0, 110.0, ink); blot(mut d, x, 1330.0, 30.0, ink) }
    // 5 books, lamps, a cat
    glowwall(mut d, 1024.0, 1024.0, 1024.0, 512.0, 0.35, 0.35, rgb(1.0, 0.70, 0.30), rgb(0.44, 0.19, 0.06), 0.7)
    for j in 0..4 { let y = 1130.0 + 106.0 * j.to_f32(); shelf(mut d, 1030.0, 2040.0, y, rgb(0.17, 0.065, 0.026)); let x = 1040.0f32; let q = 0u64; while x < 2024.0 { let w = 10.0 + 14.0 * rnd(q * 3 + j * 300); let h = 50.0 + 34.0 * rnd(q * 3 + 1 + j * 300); let s = (rnd(q * 3 + 2 + j * 300) * 6.0).to_u64(); let c = if s == 0 { rgb(0.46, 0.06, 0.04) } else if s == 1 { rgb(0.07, 0.15, 0.24) } else if s == 2 { rgb(0.62, 0.42, 0.16) } else if s == 3 { rgb(0.07, 0.18, 0.09) } else if s == 4 { rgb(0.74, 0.62, 0.42) } else { rgb(0.22, 0.09, 0.05) }; boxfill(mut d, x, y - h - 4.0, x + w, y - 4.0, c); bar(mut d, x + 3.0, y - h * 0.75, x + w - 3.0, y - h * 0.75, 3.0, dim(c, 2.0)); x = x + w + 2.0; q = q + 1 } }
    bar(mut d, 1690.0, 1480.0, 1740.0, 1480.0, 66.0, ink); blot(mut d, 1760.0, 1440.0, 24.0, ink); bar(mut d, 1744.0, 1428.0, 1746.0, 1410.0, 9.0, ink); bar(mut d, 1772.0, 1428.0, 1776.0, 1410.0, 9.0, ink); bar(mut d, 1660.0, 1490.0, 1636.0, 1440.0, 10.0, ink)
    d.upload_srgb(mut g)?
}
