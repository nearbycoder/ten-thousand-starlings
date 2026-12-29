
@derive(Copy)
priv struct Settings { card: u64, mode: u32, x0: f32, y0: f32, x1: f32, y1: f32 }
priv fn edge(mut p: bloodshot.FilmParams, name: str) -> f32 fails { bloodshot.Error } {
    p.float(bloodshot.FloatParam { name: name.clone(), domain: .Look, initial: 0.0, min: -9999.0, max: 9999.0, help: "Frame edge in units" })?.to_f32()
}
priv fn controls(mut p: bloodshot.FilmParams) -> Settings fails { bloodshot.Error } {
    let a = p.float(bloodshot.FloatParam { name: "card", domain: .Look, initial: 0.0, min: 0.0, max: 99.0, help: "Which model" })?
    let b = p.float(bloodshot.FloatParam { name: "pass", domain: .Look, initial: 0.0, min: 0.0, max: 1.0, help: "0 paint, 1 masks" })?
    let x0 = edge(mut p, "x0")?; let y0 = edge(mut p, "y0")?; let x1 = edge(mut p, "x1")?; let y1 = edge(mut p, "y1")?
    Settings { card: a.to_f32().to_u64(), mode: b.to_f32().to_u32(), x0, y0, x1, y1 }
}
priv struct Rig { ids: Vec<bloodshot.MeshId>, slot: Vec<u64>, maps: Vec<bloodshot.Map3D>, bumps: Vec<bloodshot.Map3D>, cx: f32, cy: f32, h: f32, mode: u32 }

priv fn tn(u: f32, w: f32, px: u32, py: u32, oct: u32, k: u32) -> f32 {
    bloodshot.Noise { seed: 100u32 + k }.fbm2_tile(u, w, bloodshot.TileNoiseOptions { period_x: px, period_y: py, octaves: oct, gain: 0.55 })
}
/// Courses of brick, stone or slate. Returns tone, hue shift and height.
priv fn course(u: f32, w: f32, cols: f32, rows: f32, joint: f32, overlap: bool, k: u32) -> (f32, f32, f32) {
    let fy = w * rows; let row = std.f32.floor(fy)
    let odd = row - 2.0 * std.f32.floor(row * 0.5)
    let jx = (NZ.hash2(row.to_i32(), 7) - 0.5) * 0.12
    let fx = u * cols + odd * 0.5 + jx; let col0 = std.f32.floor(fx)
    let col = col0 - cols * std.f32.floor(col0 / cols)
    let ex = minf(fx - col0, 1.0 - fx + col0) * rows / cols; let fyy = fy - row
    let ey = if overlap { fyy } else { minf(fyy, 1.0 - fyy) }
    let e = minf(ex, ey) + (tn(u, w, 26u32, 26u32, 3u32, k) - 0.5) * joint * 1.2
    let face = sst(joint * 0.35, joint * 1.1, e)
    let a = NZ.hash2(col.to_i32() + 17 * k.to_i32(), row.to_i32()); let b = NZ.hash2(row.to_i32(), col.to_i32() + 31 + k.to_i32())
    let h = face * (0.7 + 0.3 * a) + (if overlap { (1.0 - fyy) * 0.8 } else { 0.0 })
    (mixf(0.62, 0.72 + 0.62 * a, face), (b - 0.5) * face, h)
}
priv fn texel(i: u64, u: f32, w: f32) -> (f32, f32, f32) {
    let g = tn(u, w, 34u32, 34u32, 4u32, 3u32); let big = tn(u, w, 3u32, 3u32, 4u32, 5u32)
    match i {
        0 => {
            let warp = 0.05 * (tn(u, w, 3u32, 2u32, 3u32, 9u32) - 0.5)
            let a = tn(u + warp, w, 26u32, 2u32, 4u32, 11u32); let f = tn(u + warp * 0.5, w, 90u32, 5u32, 3u32, 12u32)
            let crack = sst(0.64, 0.74, tn(u + warp, w, 18u32, 1u32, 3u32, 13u32))
            (0.55 + 0.75 * a + 0.45 * (f - 0.5) + 0.5 * (big - 0.5) - 0.55 * crack, 0.25 * (big - 0.5), 0.7 * a + 0.5 * f - 1.1 * crack)
        }
        1 => {
            let a = tn(u, w, 30u32, 3u32, 4u32, 21u32); let fl = sst(0.60, 0.66, tn(u, w, 9u32, 5u32, 5u32, 22u32)); let run = tn(u, w, 22u32, 1u32, 3u32, 24u32)
            (mixf(0.92 + 0.35 * (big - 0.5) + 0.22 * (g - 0.5) + 0.30 * (run - 0.5), 0.42 + 0.3 * a, fl), 0.35 * fl, (1.0 - fl) * 0.9 + 0.25 * a)
        }
        2 => { let (t, h, z) = course(u, w, 8.0, 24.0, 0.16, false, 1u32); (t * (0.72 + 0.55 * big) + 0.35 * (g - 0.5), h * 0.45, z + 0.3 * g) }
        3 => { let (t, h, z) = course(u, w, 5.0, 8.0, 0.09, false, 2u32); (t * (0.70 + 0.6 * big) + 0.4 * (g - 0.5), h * 0.25, z + 0.5 * g) }
        4 => { let (t, h, z) = course(u, w, 10.0, 14.0, 0.07, true, 3u32); (t * (0.66 + 0.7 * big) + 0.25 * (g - 0.5), h * 0.35, z + 0.15 * g) }
        5 => {
            let a = tn(u, w, 80u32, 6u32, 3u32, 41u32); let b = tn(u, w, 24u32, 5u32, 3u32, 42u32); let band = sst(0.80, 0.98, (w * 4.0) - std.f32.floor(w * 4.0))
            (0.45 + 0.8 * a + 0.4 * (b - 0.5) + 0.5 * (big - 0.5) - 0.25 * band, 0.3 * (b - 0.5), a + 0.6 * b - 0.5 * band)
        }
        6 => { let p = sst(0.35, 0.75, tn(u, w, 7u32, 7u32, 5u32, 51u32)); (0.62 + 0.7 * p + 0.35 * (g - 0.5), 0.3 * (big - 0.5), p + 0.35 * g) }
        7 => { let ru = sst(0.52, 0.66, tn(u, w, 6u32, 4u32, 5u32, 61u32)); (1.05 - 0.35 * ru + 0.3 * (g - 0.5), 0.9 * ru, 0.4 * ru * g) }
        14 => { let a = tn(u + 0.06 * (big - 0.5), w, 12u32, 3u32, 5u32, 71u32); let r = 1.0 - absf(a - 0.5) * 2.0; (0.45 + 0.8 * (1.0 - r * r) + 0.4 * (g - 0.5) + 0.4 * (big - 0.5), 0.2 * (big - 0.5), 1.4 * (1.0 - r * r) + 0.3 * g) }
        _ => { let a = tn(u, w, 9u32, 14u32, 5u32, 81u32); (0.60 + 0.8 * a + 0.4 * (big - 0.5), 0.5 * (big - 0.5), a) }
    }
}
priv const TX: u32 = 384u32
priv fn bake_tile(mut g: bloodshot.Geometry3D, i: u64) -> (bloodshot.Map3D, bloodshot.Map3D) fails { bloodshot.Error } {
    let c = bloodshot.Color2D.fill(TX, TX, bloodshot.Rgba2D {}); let h = bloodshot.Field2D.zeros(TX, TX)
    for y in 0..TX { for x in 0..TX {
        let (t, hue, z) = texel(i, (x.to_f32() + 0.5) / TX.to_f32(), 1.0 - (y.to_f32() + 0.5) / TX.to_f32())
        let q = maxf(0.04, t) / 1.6
        c.set(x, y, bloodshot.Rgba2D { r: c01(q * (1.0 + hue)), g: c01(q), b: c01(q * (1.0 - hue)), a: 1.0 }); h.set(x, y, z)
    } }
    (c.upload_linear(mut g)?, h.to_normal(2.6, bloodshot.Wrap2D.Repeat).upload_normal16(mut g)?)
}

priv fn expose(r: Rig, mut s: bloodshot.Scene3D) {
    let dist = 3000.0f32
    let cam = bloodshot.Camera3D {
        eye: v(r.cx, r.cy, dist), target: v(r.cx, r.cy, 0.0)
        fov_y_deg: 2.0 * std.f32.atan(0.5 * r.h / dist) * 180.0 / PI, focus_distance: dist
    }
    let mask = r.mode == 1u32; let dark = v(0.0, 0.0, 0.0)
    s.begin(cam, bloodshot.Trace3D {
        spp: if mask { 24u32 } else { 48u32 }, bounces: if mask { 1u32 } else { 4u32 }
        sample_key: .Some(191u64), denoise_passes: 2u32, coverage_filter: 0.62
        environment: if mask { dark } else { v(0.62, 0.62, 0.64) }
        zenith: if mask { dark } else { v(1.15, 1.15, 1.18) }
    })
    for j in 0..r.ids.len() {
        let i = r.slot[j]; let p = look(i)
        let m = if mask {
            bloodshot.Material3D { albedo: v(p.emit, p.trans, 1.0), roughness: 1.0, base_ior: 1.0 }
        } else if p.tile > 0.0 {
            bloodshot.Material3D { albedo: v(1.0, 1.0, 1.0), roughness: p.rough, albedo_map: r.maps[j], normal_map: r.bumps[j], normal_strength: p.bump }
        } else {
            bloodshot.Material3D { albedo: v(1.0, 1.0, 1.0), roughness: p.rough }
        }
        s.instance(r.ids[j], bloodshot.Transform3D {}, m)
    }
}
impl bloodshot.Painter for Rig {
    fn draw(r: Rig, _sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        v.stack("card", ui.Box { w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut _v => expose(r, mut stage.scene3d) }
    }
}
priv fn film(st: Settings) -> bloodshot.Scene<Rig> fails { bloodshot.Error } { stand(model(st.card), st)? }
priv fn rd(bytes: [u8], i: u64) -> f32 { std.f32.from_bits(std.bytes.load_u32_le(bytes, i * 4)) }
/// A model from a sheet of little-endian f32 words: frame, then for each paint slot its vertices and triangles.
priv fn sheet(bytes: [u8]) -> Kit {
    let at = 0u64
    let k = new_kit(rd(bytes, 0), rd(bytes, 1), rd(bytes, 2), rd(bytes, 3)); at = 4
    for i in 0..NMAT {
        let nv = rd(bytes, at).to_u64(); let ni = rd(bytes, at + 1).to_u64(); at += 2
        for _q in 0..nv {
            k.m[i].vertex(v(rd(bytes, at), rd(bytes, at + 1), rd(bytes, at + 2)), v(rd(bytes, at + 3), rd(bytes, at + 4), rd(bytes, at + 5)), rd(bytes, at + 6), rd(bytes, at + 7))
            k.t[i].push(bloodshot.Paint3D { tint: v(rd(bytes, at + 8), rd(bytes, at + 9), rd(bytes, at + 10)), source: v(rd(bytes, at), rd(bytes, at + 1), rd(bytes, at + 2)) }); at += 11
        }
        for q in 0..ni / 3 { k.m[i].triangle(rd(bytes, at + q * 3).to_u64(), rd(bytes, at + q * 3 + 1).to_u64(), rd(bytes, at + q * 3 + 2).to_u64()) }
        at += ni
    }
    k
}
priv fn stand(move k: Kit, st: Settings) -> bloodshot.Scene<Rig> fails { bloodshot.Error } {
    let g = bloodshot.Geometry3D {}
    if st.x1 > st.x0 { k.x0 = st.x0; k.y0 = st.y0; k.x1 = st.x1; k.y1 = st.y1 }
    let ids: Vec<bloodshot.MeshId> = []; let slot: Vec<u64> = []; let maps: Vec<bloodshot.Map3D> = []; let bumps: Vec<bloodshot.Map3D> = []
    for i in 0..NMAT {
        let m = k.m[i].clone()
        if m.indices.len() == 0 { continue }
        let p = look(i); let paint = k.t[i].clone()
        if p.tile > 0.0 {
            for q in 0..paint.len() { let c = paint[q].tint.mul(1.6); paint[q].tint = v(c01(c.x), c01(c.y), c01(c.z)) }
        }
        if p.tile > 0.0 && st.mode == 0u32 { let (a, b) = bake_tile(mut g, i)?; maps.push(a); bumps.push(b) } else { maps.push(bloodshot.Map3D {}); bumps.push(bloodshot.Map3D {}) }
        slot.push(i)
        ids.push(if st.mode == 0u32 { g.painted_mesh(move m, paint.view_of())? } else { g.add(move m) })
    }
    let seq = bloodshot.Seq.new()
    seq.seek(bloodshot.ms(100))
    let rig = Rig { ids: move ids, slot: move slot, maps: move maps, bumps: move bumps, cx: 0.5 * (k.x0 + k.x1), cy: 0.5 * (k.y0 + k.y1), h: k.y1 - k.y0, mode: st.mode }
    bloodshot.Scene<Rig> {
        title: "Card", duration_ns: bloodshot.ms(100), rig: move rig, geometry: move g
        spec: bloodshot.CanvasSpec.hd1080p60(), tl: seq.compile_timeline()?, audio: []
    }
}
priv fn bind_controls(mut p: bloodshot.FilmParams) -> Result<Settings, bloodshot.Error> { try { .Ok(controls(mut p)?) } catch { e => .Err(e) } }
priv fn build_film(s: Settings) -> Result<bloodshot.Scene<Rig>, bloodshot.Error> { try { .Ok(film(s)?) } catch { e => .Err(e) } }
pub fn main() -> u8 {
    provide { bloodshot.FilmHost } {
        let path = std.sys.Env.var("TTS_MESH") ?? ""
        if path.len == 0 { return bloodshot.run_parametric_cli(std.os.args(), bind_controls, build_film) }
        try {
            let raw = std.sys.Fs.read(path)?
            let mode = if (std.sys.Env.var("TTS_PASS") ?? "") == "1" { 1u32 } else { 0u32 }
            bloodshot.run_cli(stand(sheet(raw.view_of()), Settings { card: 0, mode, x0: 0.0, y0: 0.0, x1: 0.0, y1: 0.0 })?)
        } catch { _ => { std.sys.Stdio.eprintln("cannot read sheet '$path'"); 1u8 } }
    }
}
