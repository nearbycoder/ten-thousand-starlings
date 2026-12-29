
// ---------------------------------------------------------------- eleven hundred containers and one man awake
priv fn containership() -> Kit {
    let k = new_kit(0.0, 12.0, 31.0)
    let h = Hull { xs: -43.0, xb: 41.0, low: -1.4, beam: 8.0, deck: 6.6, bow_up: 2.8, stern_up: 0.4, rake: 5.4, counter: 1.6, fine: 0.95, sfull: 2.2 }
    k.hull(BOOT, h, -1.4, 0.9, 0.0); k.hull(WHITE, h, 0.9, 1.08, 0.02); k.hull(TEAL, h, 1.08, 101.0, 0.0)
    k.strake(IRON, h, 101.0, 0.0, 1.0, 0.13); k.strake(TEAL, h, 4.6, 0.02, 0.96, 0.10); k.deck(IRON, h, 0.1)
    for i in 0..34 { let u = 0.05 + i.to_f32() * 0.0265; let a = h.pt(u, 1.2); let b = h.pt(u, 100.98); k.ln(TEAL, a.sub(v(0.0, 0.0, 0.02)), b.sub(v(0.0, 0.0, 0.02)), 0.05) }
    // bays of boxes: each with ribs, doors and corner posts, no two stacks the same height
    let cs = [RED, TEAL, RUST, CREAM, BLACK, COAT, WHITE, BOOT, NET, RUST, RED, TEAL]
    for bay in 0..9 {
        let x = -26.0 + bay.to_f32() * 6.55
        let tall = [5u64, 6u64, 6u64, 5u64, 6u64, 5u64, 5u64, 4u64, 3u64][bay]
        for t in 0..tall {
            let y = 7.3 + t.to_f32() * 2.02 + (if bay > 6 { 0.8 } else { 0.0 })
            let split = hsh(bay * 7 + t, 3) > 0.72
            for q in 0..(if split { 2u64 } else { 1u64 }) {
                let x0 = x + (if q == 1 { 3.1f32 } else { 0.0f32 }); let w = if split { 2.95f32 } else { 6.05f32 }
                let m = cs[(hsh(bay * 11 + t * 3 + q, 5) * 11.99).to_u64()]
                k.bx(m, x0, y, -6.0, x0 + w, y + 1.96, 7.2)
                let n = (w / 0.27).to_u64()
                for r in 0..n { k.bx(m, x0 + 0.12 + r.to_f32() * 0.27, y + 0.14, 7.2, x0 + 0.24 + r.to_f32() * 0.27, y + 1.82, 7.27) }
                k.bx(m, x0, y, 7.18, x0 + 0.13, y + 1.96, 7.34); k.bx(m, x0 + w - 0.13, y, 7.18, x0 + w, y + 1.96, 7.34); k.bx(m, x0, y + 1.82, 7.18, x0 + w, y + 1.96, 7.33); k.bx(m, x0, y, 7.18, x0 + w, y + 0.13, 7.33)
            } }
        k.bx(IRON, x - 0.32, 6.4, 6.6, x - 0.12, 7.3 + 2.02 * tall.to_f32() * 0.8, 7.5); k.ln(IRON, v(x - 0.2, 6.8, 7.5), v(x + 5.9, 11.2, 7.5), 0.045); k.ln(IRON, v(x + 5.9, 6.8, 7.5), v(x + 0.1, 11.2, 7.5), 0.045)
    }
    // the white house aft: one window with the kettle on
    k.bb(WHITE, -38.6, 6.6, -6.0, -29.6, 20.6, 6.4, 0.16)
    for f in 0..6 { let y = 7.6 + f.to_f32() * 2.1; k.bx(WHITE, -39.2, y - 0.62, -6.4, -29.0, y - 0.46, 7.4); k.rail(WHITE, v(-39.1, y - 0.46, 7.3), v(-29.1, y - 0.46, 7.3), 0.95, 1.7, 3)
        for i in 0..6 { k.win(if f == 5 && i == 4 { LIT } else if hsh(f, i) > 0.86 { LITDIM } else { GLASS }, IRON, -37.6 + i.to_f32() * 1.35, y + 0.3, 6.42, 0.62, 0.8) } }
    k.bb(WHITE, -40.4, 20.6, -7.6, -28.4, 23.2, 7.9, 0.14); for i in 0..9 { k.win(if i == 6 { LIT } else if i == 7 { LITDIM } else { GLASS }, IRON, -39.3 + i.to_f32() * 1.22, 21.5, 7.94, 0.98, 1.05) }
    k.bb(WHITE, -40.8, 23.2, -8.0, -28.0, 23.45, 8.2, 0.06)
    k.bb(RED, -42.4, 9.0, -2.4, -39.6, 22.8, 2.6, 0.2); k.bb(BLACK, -42.5, 21.4, -2.5, -39.5, 23.8, 2.7, 0.2); k.bb(WHITE, -42.45, 17.6, -2.45, -39.55, 19.2, 2.65, 0.1)
    k.tb(WHITE, v(-34.0, 23.4, 0.0), v(-34.0, 27.6, 0.0), 0.28, 0.16); k.bb(WHITE, -35.4, 25.4, -0.4, -32.6, 25.7, 0.4, 0.05); k.lamp(LAMP, -34.0, 27.0, 0.4, 0.26); k.sp(REDLAMP, -34.0, 27.8, 0.0, 0.18)
    // orange boat on its slide, foremast
    k.sweep(COAT, [se(-44.6, 8.6, 3.0, 0.3, 0.3), se(-43.6, 9.2, 3.0, 0.95, 0.9), se(-41.4, 10.4, 3.0, 1.05, 1.0), se(-39.9, 11.2, 3.0, 0.5, 0.5)], 18)
    k.tb(WHITE, v(38.6, 9.4, 0.0), v(38.6, 16.4, 0.0), 0.22, 0.12); k.lamp(LAMP, 38.6, 15.6, 0.3, 0.26); k.ln(WHITE, v(37.4, 13.6, 0.0), v(39.8, 13.6, 0.0), 0.06); k.sheer_rail(WHITE, h, 0.86, 0.99, 8, 1.0, 3)
    k.bb(IRON, 34.4, 8.2, -1.0, 36.4, 9.6, 3.0, 0.12)
    let az = h.z_at(40.6, 6.2); k.ln(IRON, v(40.7, 6.8, az + 0.2), v(40.5, 5.0, az + 0.1), 0.16); k.cb(IRON, v(39.8, 5.5, az + 0.3), v(41.3, 5.5, az), 0.5, 0.16)
    for i in 0..9 { k.lamp(LAMP, -27.0 + i.to_f32() * 6.55, 6.95, 7.9, 0.17) }
    move k
}
// ---------------------------------------------------------------- the pilot boat
priv fn pilot() -> Kit {
    let k = new_kit(0.0, 3.4, 9.6)
    let h = Hull { xs: -6.4, xb: 6.0, low: -0.7, beam: 2.1, deck: 1.25, bow_up: 0.95, stern_up: 0.0, rake: 1.7, counter: 0.25, fine: 0.95, sfull: 2.6 }
    k.hull(BLACK, h, -0.7, 0.28, 0.0); k.hull(BLACK, h, 0.28, 100.80, 0.0); k.hull(COAT, h, 100.80, 101.0, 0.015)
    k.strake(RUST, h, 100.82, 0.0, 1.0, 0.14); k.strake(BLACK, h, 101.0, 0.0, 1.0, 0.07); k.deck(PALE, h, 0.1)
    k.bb(COAT, -2.6, 1.2, -1.45, 2.6, 2.35, 1.45, 0.14)
    // wheelhouse with raked glass all round
    k.meshes[COAT].push_quad([v(-1.9, 2.3, 1.3), v(2.0, 2.3, 1.3), v(1.35, 3.75, 1.1), v(-1.7, 3.75, 1.1)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
    k.meshes[COAT].push_quad([v(2.0, 2.3, 1.3), v(2.0, 2.3, -1.3), v(1.35, 3.75, -1.1), v(1.35, 3.75, 1.1)], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 })
    for i in 0..3 { k.bx(if i == 1 { LITDIM } else { LIT }, -1.45 + i.to_f32() * 0.95, 2.72, 1.0, -0.65 + i.to_f32() * 0.95, 3.52, 1.30); k.bx(BLACK, -1.52 + i.to_f32() * 0.95, 2.65, 1.0, -1.45 + i.to_f32() * 0.95, 3.6, 1.33) }
    k.bx(BLACK, 1.33, 2.65, 1.0, 1.40, 3.6, 1.33); k.bx(BLACK, -1.52, 3.52, 1.0, 1.40, 3.6, 1.34); k.bx(BLACK, -1.52, 2.62, 1.0, 1.40, 2.72, 1.34)
    k.bb(WHITE, -2.1, 3.75, -1.35, 1.65, 3.92, 1.35, 0.06); k.ringz(RED, -2.2, 2.7, 1.5, 0.27, 0.08)
    k.tb(WHITE, v(-0.6, 3.9, 0.0), v(-0.8, 6.6, 0.0), 0.10, 0.05); k.ln(WHITE, v(-1.5, 5.4, 0.0), v(0.1, 5.4, 0.0), 0.04); k.bb(WHITE, -1.0, 4.6, -0.6, 0.4, 4.78, 0.6, 0.04)
    k.lamp(LAMP, -0.75, 5.9, 0.15, 0.16); k.sp(REDLAMP, -0.78, 6.25, 0.15, 0.12); k.lamp(LAMP, -2.45, 3.35, 1.4, 0.13); k.dot(LAMP, 1.5, 4.12, 0.9, 0.15, 0.15)
    for i in 0..6 { k.bx(if i < 3 { WHITE } else { RED }, -5.0 - i.to_f32() * 0.16, 3.05 + 0.03 * sinf(i.to_f32()), 0.0, -4.84 - i.to_f32() * 0.16, 3.65 + 0.03 * sinf(i.to_f32()), 0.03) }
    k.ln(WHITE, v(-4.7, 1.25, 0.0), v(-4.9, 3.7, 0.0), 0.04)
    k.sheer_rail(WHITE, h, 0.02, 0.98, 14, 0.85, 2)
    for i in 0..5 { let x = -4.6 + i.to_f32() * 2.2; k.meshes[BLACK].push_mesh(bloodshot.mesh_torus(0.26, 0.11, 20, 9), bloodshot.Transform3D.at(v(x, 0.62, h.z_at(x, 0.7) + 0.12)).pitch(std.f32.PI * 0.5)) }
    move k
}
// ---------------------------------------------------------------- a sea arch, alone, with a light somebody screwed to it
priv fn seaarch() -> Kit {
    let k = new_kit(0.0, 12.5, 31.0)
    let me = bloodshot.Mesh3D {}
    // the opening is a leaning oval 8.6 wide by 9.6 high about (0, 8.6): the rock is a ring of noise around it
    let na = 220u64; let nr = 56u64
    let a0 = -0.44f32; let a1 = std.f32.PI + 0.44
    for i in 0..na + 1 { for j in 0..nr + 1 {
        let a = mixf(a0, a1, i.to_f32() / na.to_f32()); let t = j.to_f32() / nr.to_f32()
        let c = cosf(a); let s = sinf(a)
        let rin = 1.0 + 0.05 * NZ.fbm2(a * 3.0, 4.0, 4u32)
        let inx = 8.7 * c * rin; let iny = 4.6 + 13.4 * s * rin * (if s < 0.0 { 1.35 } else { 1.0 })
        let th = 7.0 + 3.8 * absf3(c) + 3.0 * NZ.fbm2(a * 1.6 + 7.0, 1.0, 4u32) + 0.9 * NZ.fbm2(a * 9.0, 2.0, 4u32) + (if c < 0.0 { 2.5 * absf3(c) } else { 0.0 })
        let oux = inx + c * th * 1.12; let ouy = iny + (0.35 + 0.65 * s) * th * 0.80
        let x = mixf(inx, oux, t); let y = std.num.max<f32>(-2.0, mixf(iny, ouy, t))
        let st = y / 1.9 + 0.8 * NZ.fbm2(x * 0.08, 5.0, 3u32); let f = st - std.f32.floor(st)
        let bulge = 5.0 * powf(c01(4.0 * t * (1.0 - t)), 0.55)
        let z = bulge + 0.9 * sst(0.55, 1.0, f) + 1.8 * NZ.fbm3(x * 0.22, y * 0.30, 9.0, 5u32) + 0.5 * NZ.fbm3(x * 0.9, y * 1.3, 2.0, 4u32)
        me.vertex(v(x + 0.35 * NZ.fbm3(x * 0.5, y * 0.5, 1.0, 3u32), y + 0.35 * NZ.fbm3(x * 0.5, y * 0.5, 6.0, 3u32), z), v(0.0, 0.0, 1.0), a, t)
    } }
    for i in 0..na { for j in 0..nr { let a = i * (nr + 1) + j; me.triangle(a, a + 1, a + nr + 2); me.triangle(a, a + nr + 2, a + nr + 1) } }
    bloodshot.mesh_recompute_normals(mut me)
    let top = 0.0f32; let ti = 0u64
    for i in 0..na + 1 { let p = me.positions[i * (nr + 1) + nr]; if p.y > top { top = p.y; ti = i } }
    // turf and birds' white on the back of it
    for i in 0..900 { let q = (hsh(i, 1) * na.to_f32()).to_u64() * (nr + 1) + nr - (hsh(i, 2) * 5.0).to_u64(); let p = me.positions[q]; if p.y < 10.0 { continue }; let s = 0.3 + 0.6 * hsh(i, 3); k.leaves(if i % 3 == 0 { OLIVE } else { LEAF }, p.x, p.y + 0.1, p.z * 0.6, s, s * 0.35, s, 26, 0.15, 0.3, i * 7) }
    let tp = me.positions[ti * (nr + 1) + nr]
    k.meshes[STONE].push_mesh(me, bloodshot.Transform3D {})
    k.bb(WHITE, tp.x - 0.7, tp.y - 0.8, 0.4, tp.x + 0.7, tp.y + 1.3, 1.9, 0.08); k.tb(LAMP, v(tp.x, tp.y + 1.3, 1.1), v(tp.x, tp.y + 2.1, 1.1), 0.42, 0.42); k.tb(RED, v(tp.x, tp.y + 2.1, 1.1), v(tp.x, tp.y + 2.7, 1.1), 0.62, 0.08)
    for i in 0..6 { let a = i.to_f32() * 1.047; k.ln(RED, v(tp.x + 0.46 * cosf(a), tp.y + 1.3, 1.1 + 0.46 * sinf(a)), v(tp.x + 0.46 * cosf(a), tp.y + 2.1, 1.1 + 0.46 * sinf(a)), 0.03) }
    for i in 0..26 { let r = 0.7 + 1.5 * powf(hsh(i, 30), 2.0); let sx = if i % 2 == 0 { 1.0f32 } else { -1.0f32 }; k.blob(STONE, sx * (10.4 + 8.0 * hsh(i, 31)), -0.5 + 0.2 * r, 4.0 + 2.0 * hsh(i, 32), r * 1.3, r * 0.8, r, 0.5, 1.2 / r, 4u32) }
    for i in 0..16 { let sx = if i % 2 == 0 { 1.0f32 } else { -1.0f32 }; k.leaves(LEAF, sx * (8.6 + 9.5 * hsh(i, 41)), 0.3, 6.0, 1.6, 0.45, 0.6, 160, 0.20, 0.0, 300 + i * 9) }
    move k
}
priv fn absf3(x: f32) -> f32 { if x < 0.0 { -x } else { x } }
