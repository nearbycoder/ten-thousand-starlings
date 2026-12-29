
@derive(Copy)
priv struct Settings { card: u32, mode: u32 }
priv fn controls(mut p: bloodshot.FilmParams) -> Settings fails { bloodshot.Error } {
    let a = p.float(bloodshot.FloatParam { name: "card", domain: .Look, initial: 0.0, min: 0.0, max: 99.0, help: "Which model" })?
    let b = p.float(bloodshot.FloatParam { name: "pass", domain: .Look, initial: 0.0, min: 0.0, max: 3.0, help: "0 paint, 1 masks, 2 clay" })?
    Settings { card: a.to_f32().to_u32(), mode: b.to_f32().to_u32() }
}
priv struct Rig { ids: Vec<bloodshot.MeshId>, used: Vec<bool>, card: bloodshot.MeshId, cx: f32, cy: f32, h: f32, mode: u32 }

priv fn expose(r: Rig, mut s: bloodshot.Scene3D) {
    let dist = 4000.0f32
    let cam = bloodshot.Camera3D {
        eye: v(r.cx, r.cy, dist), target: v(r.cx, r.cy, 0.0)
        fov_y_deg: 2.0 * std.f32.atan(0.5 * r.h / dist) * 180.0 / std.f32.PI, focus_distance: dist
    }
    s.begin(cam, bloodshot.Trace3D {
        spp: if r.mode == 1u32 { 24u32 } else { 64u32 }, bounces: if r.mode == 1u32 { 1u32 } else { 4u32 }
        sample_key: .Some(191u64), denoise_passes: 2u32, coverage_filter: 0.62
        environment: if r.mode == 1u32 { v(0.0, 0.0, 0.0) } else { v(0.62, 0.62, 0.64) }
        zenith: if r.mode == 1u32 { v(0.0, 0.0, 0.0) } else { v(1.15, 1.15, 1.18) }
        exposure: 1.0
    })
    for i in 0..NMAT {
        if !r.used[i] { continue }
        let p = pig(i)
        let mat = if r.mode == 1u32 {
            bloodshot.Material3D { albedo: v(p.emit, p.trans, 1.0), roughness: 1.0, base_ior: 1.0 }
        } else if r.mode == 2u32 {
            bloodshot.Material3D { albedo: v(0.8, 0.8, 0.8), roughness: 1.0, base_ior: 1.0 }
        } else {
            bloodshot.Material3D {
                albedo: v(1.0, 1.0, 1.0), roughness: p.rough, metallic: 0.0
                weather: bloodshot.Weathering { mottle: 0.5 * p.vary, roughness_breakup: 0.5, micro_bump: 0.12, scale: 1.6 * p.freq }
            }
        }
        s.instance(r.ids[i], bloodshot.Transform3D {}, mat)
    }
}
impl bloodshot.Painter for Rig {
    fn draw(r: Rig, _sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        v.stack("card", ui.Box { w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut _v => expose(r, mut stage.scene3d) }
    }
}
priv fn film(st: Settings) -> bloodshot.Scene<Rig> fails { bloodshot.Error } {
    let g = bloodshot.Geometry3D {}
    let k = model(st.card)
    let ids = Vec.with_capacity<bloodshot.MeshId>(NMAT)
    let used = Vec.with_capacity<bool>(NMAT)
    for i in 0..NMAT {
        let m = k.meshes[i].clone()
        if m.positions.len() == 0 {
            used.push(false)
            ids.push(g.add(bloodshot.Mesh3D.panel()))
            continue
        }
        let p = pig(i)
        let paint = Vec.with_capacity<bloodshot.Paint3D>(m.positions.len())
        for q in m.positions {
            let n = NZ.fbm3(q.x * p.freq, q.y * p.freq, q.z * p.freq + i.to_f32() * 7.3, 4u32)
            let w = NZ.fbm3(q.x * p.freq * 0.31 + 40.0, q.y * p.freq * 0.31, q.z * p.freq * 0.31, 3u32)
            let a = std.num.max<f32>(0.15, 1.0 + p.vary * (1.1 * n + 0.8 * w))
            let warm = 1.0 + 0.22 * p.vary * w
            paint.push(bloodshot.Paint3D { tint: v(c01(p.r * a * warm), c01(p.g * a), c01(p.b * a / warm)), source: q })
        }
        used.push(true)
        ids.push(if st.mode == 0u32 { g.painted_mesh(move m, paint.view_of())? } else { g.add(move m) })
    }
    let seq = bloodshot.Seq.new()
    seq.seek(bloodshot.ms(100))
    let rig = Rig { ids: move ids, used: move used, card: g.add(bloodshot.Mesh3D.panel()), cx: k.cx, cy: k.cy, h: k.h, mode: st.mode }
    bloodshot.Scene<Rig> {
        title: "Crossing", duration_ns: bloodshot.ms(100), rig: move rig, geometry: move g
        spec: bloodshot.CanvasSpec.hd1080p60(), tl: seq.compile_timeline()?, audio: []
    }
}
priv fn bind_controls(mut p: bloodshot.FilmParams) -> Result<Settings, bloodshot.Error> {
    try { .Ok(controls(mut p)?) } catch { e => .Err(e) }
}
priv fn build_film(s: Settings) -> Result<bloodshot.Scene<Rig>, bloodshot.Error> {
    try { .Ok(film(s)?) } catch { e => .Err(e) }
}
pub fn main() -> u8 {
    provide { bloodshot.FilmHost } { bloodshot.run_parametric_cli(std.os.args(), bind_controls, build_film) }
}
