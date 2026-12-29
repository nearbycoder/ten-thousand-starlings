// ---- The film: one still, chosen by parameters ---------------------------------------
@derive(Copy)
priv struct Settings { card: u32, mode: u32, h: f32, cx: f32, cy: f32 }
priv fn num(mut p: bloodshot.FilmParams, name: str, initial: f64) -> f32 fails { bloodshot.Error } {
    p.float(bloodshot.FloatParam { name: name.clone(), domain: .All, initial, min: -500.0, max: 500.0, help: "Frame" })?.to_f32()
}
priv fn controls(mut p: bloodshot.FilmParams) -> Settings fails { bloodshot.Error } {
    let card = p.integer(bloodshot.IntParam { name: "card", initial: 0, min: 0, max: 60, help: "Which model" })?
    let mode = p.integer(bloodshot.IntParam { name: "pass", initial: 0, min: 0, max: 3, help: "0 paint, 1 mask, 2 light it makes" })?
    let h = num(mut p, "h", 13.0)?
    let cx = num(mut p, "cx", 12.7)?
    let cy = num(mut p, "cy", 6.0)?
    Settings { card: card.to_u32(), mode: mode.to_u32(), h, cx, cy }
}
pub struct Rig { priv ids: Vec<bloodshot.MeshId>, priv used: Vec<bool>, priv t: Vec<Tile>, priv lit: bloodshot.Map3D, priv shop: bloodshot.Map3D, priv sign: bloodshot.Map3D, priv stain: bloodshot.Map3D, priv st: Settings }

priv fn expose(r: Rig, mut s: bloodshot.Scene3D) {
    let d = r.st.h * 60.0
    let up = if r.st.card >= 90u32 { true } else { false }
    let eye = if up { v(r.st.cx, d, r.st.cy) } else { v(r.st.cx, r.st.cy, d) }
    let aim = if up { v(r.st.cx, 0.0, r.st.cy) } else { v(r.st.cx, r.st.cy, 0.0) }
    let cam0 = bloodshot.Camera3D.photograph(eye, aim, d, 0.024, 0.024 * 60.0, 0.0)
    let cam = if up { cam0.with_up(v(0.0, 0.0, -1.0)) } else { cam0 }
    let sky = if r.st.mode == 0u32 { v(1.0, 1.0, 1.0) } else { v(0.0, 0.0, 0.0) }
    let ground = if r.st.mode == 0u32 { v(0.55, 0.53, 0.52) } else { v(0.0, 0.0, 0.0) }
    s.begin_shutter(cam, cam, bloodshot.Trace3D {
        spp: if r.st.mode == 1u32 { 24u32 } else { 72u32 }, bounces: if r.st.mode == 1u32 { 1u32 } else { 3u32 }
        sample_key: .Some(7u64), denoise_passes: if r.st.mode == 1u32 { 1u32 } else { 2u32 }
        environment: ground, zenith: sky, exposure: 1.0, firefly_limit: 6.0
    })
    for i in 0..NMAT {
        if !r.used[i] { continue }
        let m = if r.st.mode == 1u32 {
            let e = if i == BULB { 1.0f32 } else { 0.0 }
            let t = if i == CLOTH { 0.55f32 } else { 0.0 }
            bloodshot.Material3D { albedo: v(e, t, 1.0), roughness: 1.0, base_ior: 1.0 }
        } else if i == LIT || i == SHOP || i == STAIN {
            let map = if i == LIT { r.lit } else if i == SHOP { r.shop } else { r.stain }
            if r.st.mode == 2u32 { bloodshot.Material3D { albedo: v(0.0, 0.0, 0.0), base_ior: 1.0, roughness: 1.0, emissive_map: map, emission: v(1.3, 1.3, 1.3) } }
            else { bloodshot.Material3D { albedo: v(0.96, 0.96, 0.96), albedo_map: map, roughness: 0.16 } }
        } else if i == BULB {
            if r.st.mode == 2u32 { bloodshot.Material3D { albedo: v(0.0, 0.0, 0.0), emission: v(6.0, 4.6, 2.6) } } else { bloodshot.Material3D { albedo: v(0.98, 0.80, 0.46), roughness: 0.3 } }
        } else if i == SIGN {
            bloodshot.Material3D { albedo: v(1.0, 1.0, 1.0), albedo_map: r.sign, roughness: 0.42 }
        } else if i == GLASS {
            bloodshot.Material3D { albedo: v(0.050, 0.062, 0.088), roughness: 0.08, base_ior: 1.5 }
        } else if i == IRON {
            bloodshot.Material3D { albedo: v(1.0, 1.0, 1.0), roughness: 0.42, albedo_map: r.t[4].col, normal_map: r.t[4].nrm, normal_strength: 0.6 }
        } else if i == PAINT || i == FLAT || i == CLOTH {
            let q = r.t[4]
            bloodshot.Material3D { albedo: v(1.0, 1.0, 1.0), roughness: if i == PAINT { 0.40 } else { 0.80 }, albedo_map: q.col, normal_map: q.nrm, normal_strength: 0.7 }
        } else {
            let q = if i == BRICK || i == BRICK2 { r.t[0] } else if i == STONE { r.t[1] } else if i == SLATE { r.t[2] } else if i == DRESS { r.t[5] } else { r.t[3] }
            bloodshot.Material3D {
                albedo: if i == BRICK2 { v(0.74, 0.70, 0.80) } else { v(1.0, 1.0, 1.0) }
                roughness: 1.0, albedo_map: q.col, normal_map: q.nrm, roughness_map: q.rgh
            }
        }
        s.instance(r.ids[i], bloodshot.Transform3D {}, m)
    }
}
impl bloodshot.Painter for Rig {
    fn draw(r: Rig, _sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        v.stack("card", ui.Box { w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut _v => expose(r, mut stage.scene3d) }
    }
}
/// Hand-mixed colour: every piece drifts a little warm or cool, and dirt gathers low down.
priv fn drift(p: bloodshot.V3, i: u64) -> bloodshot.V3 {
    let a = NZ.fbm3(p.x * 0.33 + i.to_f32() * 3.7, p.y * 0.33, p.z * 0.33, 3u32)
    let b = NZ.fbm3(p.x * 0.9 + 40.0, p.y * 0.9, p.z * 0.9 + i.to_f32(), 3u32)
    let k = 1.0 + 0.20 * a + 0.14 * b
    v(k * (1.0 + 0.07 * a), k, k * (1.0 - 0.08 * a))
}
priv fn film(st: Settings) -> bloodshot.Scene<Rig> needs { std.sys.Fs } fails { bloodshot.Error } {
    let g = bloodshot.Geometry3D {}
    let k = new_kit()
    model(mut k, st.card)
    let t = Vec.with_capacity<Tile>(6)
    let px0 = if st.mode == 1u32 { 8u32 } else { 768u32 }
    for i in 0..6u32 { t.push(tile(mut g, i, px0)?) }
    // painted by art.py
    let lit = bloodshot.load_pbr_pack_from_dir(mut g, "target/townpaint/rooms", 1.0)?.albedo
    let shop = bloodshot.load_pbr_pack_from_dir(mut g, "target/townpaint/shops", 1.0)?.albedo
    let sign = bloodshot.load_pbr_pack_from_dir(mut g, "target/townpaint/signs", 1.0)?.albedo
    let stain = bloodshot.load_pbr_pack_from_dir(mut g, "target/townpaint/stain", 1.0)?.albedo
    let ids = Vec.with_capacity<bloodshot.MeshId>(NMAT)
    let used = Vec.with_capacity<bool>(NMAT)
    for i in 0..NMAT {
        if k.m[i].positions.len() == 0 { used.push(false); ids.push(g.add(bloodshot.Mesh3D.panel())); continue }
        let paint = Vec.with_capacity<bloodshot.Paint3D>(k.t[i].len())
        for q in k.t[i] {
            let d = drift(q.source, i)
            let flat = i == LIT || i == SHOP || i == SIGN || i == BULB || i == STAIN
            paint.push(if flat { bloodshot.Paint3D { source: q.source } } else { bloodshot.Paint3D { tint: v(c01(q.tint.x * d.x), c01(q.tint.y * d.y), c01(q.tint.z * d.z)), source: q.source } })
        }
        used.push(true)
        let m = k.m[i].clone()
        ids.push(if st.mode == 1u32 { g.add(move m) } else { g.painted_mesh(move m, paint.view_of())? })
    }
    let seq = bloodshot.Seq.new()
    seq.seek(bloodshot.ms(100))
    bloodshot.Scene<Rig> {
        title: "Closing Time", duration_ns: bloodshot.ms(100), rig: Rig { ids: move ids, used: move used, t: move t, lit, shop, sign, stain, st }, geometry: move g
        spec: bloodshot.CanvasSpec.hd1080p60(), tl: seq.compile_timeline()?, audio: []
    }
}
priv fn bind_controls(mut p: bloodshot.FilmParams) -> Result<Settings, bloodshot.Error> {
    try { .Ok(controls(mut p)?) } catch { e => .Err(e) }
}
/// The usual parametric main, but the scene may read files (the pictures behind the glass).
pub fn run(args: Vec<str>) -> u8 needs {
    std.sys.Fs, std.sys.Process, std.sys.Env, std.sys.Stdio, std.sys.Clock,
    ui.WindowHost, bloodshot.Host, bloodshot.TextHost
} {
    let params = try { bloodshot.FilmParams.parse(args)? } catch { u => return cli.report(u) }
    try {
        params.apply_cli_overrides()?
        let pose = match bind_controls(mut params) { .Ok(p) => p
            .Err(e) => fail e }
        let .Some(opts) = params.finish()? else { return 0u8 }
        bloodshot.run_scene_cli(film(pose)?, opts)
    } catch {
        e => { std.sys.Stdio.eprintln("town: ${e.detail}"); 1u8 }
    }
}
pub fn main() -> u8 {
    provide { bloodshot.FilmHost } { run(std.os.args()) }
}
