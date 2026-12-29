@derive(Copy)
priv struct Settings { card: u32, mode: u32, cx: f32, cy: f32, h: f32 }
priv fn num(mut p: bloodshot.FilmParams, name: str, d: f64) -> f32 fails { bloodshot.Error } {
    let a = p.float(bloodshot.FloatParam { name: name.clone(), domain: .Look, initial: d, min: -500.0, max: 500.0, help: name.clone() })?
    a.to_f32()
}
priv fn controls(mut p: bloodshot.FilmParams) -> Settings fails { bloodshot.Error } {
    Settings { card: num(mut p, "card", 0.0)?.to_u32(), mode: num(mut p, "pass", 0.0)?.to_u32(), cx: num(mut p, "cx", 0.0)?, cy: num(mut p, "cy", 5.0)?, h: num(mut p, "h", 12.0)? }
}
priv struct Rig { ids: Vec<bloodshot.MeshId>, used: Vec<bool>, st: Settings }
priv fn expose(r: Rig, mut s: bloodshot.Scene3D) {
    let dist = 4000.0f32
    let mask = r.st.mode == 1u32
    let cam = bloodshot.Camera3D {
        eye: v(r.st.cx, r.st.cy, dist), target: v(r.st.cx, r.st.cy, 0.0)
        fov_y_deg: 2.0 * std.f32.atan(0.5 * r.st.h / dist) * 180.0 / PI, focus_distance: dist
    }
    s.begin(cam, bloodshot.Trace3D {
        spp: if mask { 24u32 } else { 64u32 }, bounces: if mask { 1u32 } else { 4u32 }
        sample_key: .Some(191u64), denoise_passes: 2u32, coverage_filter: 0.62
        environment: if mask { v(0.0, 0.0, 0.0) } else { v(0.60, 0.60, 0.62) }
        zenith: if mask { v(0.0, 0.0, 0.0) } else { v(1.20, 1.20, 1.24) }
        exposure: 1.0
    })
    for i in 0..NMAT {
        if !r.used[i] { continue }
        let p = stuff(i)
        let mat = if mask {
            bloodshot.Material3D { albedo: v(p.emit, p.trans, 1.0), roughness: 1.0, base_ior: 1.0 }
        } else {
            bloodshot.Material3D {
                albedo: v(1.0, 1.0, 1.0), roughness: p.rough
                weather: bloodshot.Weathering { mottle: p.mottle, roughness_breakup: 0.45, micro_bump: p.bump, scale: p.scale }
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
    let k = new_kit()
    model(mut k, st.card)?
    let ids = Vec.with_capacity<bloodshot.MeshId>(NMAT)
    let used = Vec.with_capacity<bool>(NMAT)
    for i in 0..NMAT {
        let m = k.m[i].clone()
        let some = m.positions.len() > 0
        used.push(some)
        if !some { ids.push(g.add(bloodshot.Mesh3D.panel())); continue }
        ids.push(if st.mode == 1u32 { g.add(move m) } else { g.painted_mesh(move m, k.t[i].view_of())? })
    }
    let seq = bloodshot.Seq.new()
    seq.seek(bloodshot.ms(100))
    let rig = Rig { ids: move ids, used: move used, st }
    bloodshot.Scene<Rig> {
        title: "Coast", duration_ns: bloodshot.ms(100), rig: move rig, geometry: move g
        spec: bloodshot.CanvasSpec.hd1080p60(), tl: seq.compile_timeline()?, audio: []
    }
}
priv fn bind_controls(mut p: bloodshot.FilmParams) -> Result<Settings, bloodshot.Error> { try { .Ok(controls(mut p)?) } catch { e => .Err(e) } }
priv fn build_film(s: Settings) -> Result<bloodshot.Scene<Rig>, bloodshot.Error> { try { .Ok(film(s)?) } catch { e => .Err(e) } }
pub fn main() -> u8 {
    provide { bloodshot.FilmHost } { bloodshot.run_parametric_cli(std.os.args(), bind_controls, build_film) }
}
