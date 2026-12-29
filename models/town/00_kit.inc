/// Cards for act 2, Closing Time: a canal and market town as the shops shut.
/// One film, many models: `--set card=N --set pass=0|1 --set h=.. --set cx=.. --set cy=..`.
/// pass 0 is paint under a soft even sky. pass 1 is only the light the town makes itself.
/// The camera is a very long lens, square on. One unit is one metre, y = 0 is the ground or water.
namespace bloodshot.town

priv fn v(x: f32, y: f32, z: f32) -> bloodshot.V3 { bloodshot.v3(x, y, z) }
priv fn c01(x: f32) -> f32 { ui.clamp01(x) }
priv fn mixf(a: f32, b: f32, t: f32) -> f32 { a + (b - a) * t }
priv fn sst(a: f32, b: f32, x: f32) -> f32 { let t = ui.clamp01((x - a) / (b - a)); t * t * (3.0 - 2.0 * t) }
priv fn sinf(a: f32) -> f32 { std.f32.sin(a) }
priv fn cosf(a: f32) -> f32 { std.f32.cos(a) }
priv fn absf(a: f32) -> f32 { if a < 0.0 { 0.0 - a } else { a } }
priv const PI: f32 = 3.14159265
priv const NZ: bloodshot.Noise = bloodshot.Noise { seed: 1971u32 }
priv fn rnd(i: u64) -> f32 { NZ.hash1(i.to_u32()) }
priv fn px(x: f32, y: f32) -> bloodshot.Point2 { bloodshot.pt2(x, y) }

// Paint box. Index = slot in Kit.
priv const BRICK: u64 = 0
priv const BRICK2: u64 = 1
priv const STONE: u64 = 2
priv const SLATE: u64 = 3
priv const PAINT: u64 = 4
priv const IRON: u64 = 5
priv const GLASS: u64 = 6
priv const LIT: u64 = 7
priv const SHOP: u64 = 8
priv const SIGN: u64 = 9
priv const CLOTH: u64 = 10
priv const BULB: u64 = 11
priv const COBBLE: u64 = 12
priv const FLAT: u64 = 13
priv const DRESS: u64 = 14
priv const STAIN: u64 = 15
priv const NMAT: u64 = 16

priv struct Kit {
    m: Vec<bloodshot.Mesh3D>
    t: Vec<Vec<bloodshot.Paint3D>>
    c: bloodshot.V3
    x: bloodshot.Transform3D
    moved: bool
}
priv fn new_kit() -> Kit {
    let m = Vec.with_capacity<bloodshot.Mesh3D>(NMAT)
    let t = Vec.with_capacity<Vec<bloodshot.Paint3D>>(NMAT)
    for _i in 0..NMAT { m.push(bloodshot.Mesh3D {}); t.push([]) }
    Kit { m: move m, t: move t, c: v(1.0, 1.0, 1.0), x: bloodshot.Transform3D {}, moved: false }
}
/// Dip the brush.
priv fn Kit.ink(mut k: Kit, r: f32, g: f32, b: f32) { k.c = v(r, g, b) }
priv fn Kit.white(mut k: Kit) { k.c = v(1.0, 1.0, 1.0) }
/// Stand the next pieces somewhere else.
priv fn Kit.at(mut k: Kit, x: f32, y: f32, z: f32, yaw: f32) {
    k.x = bloodshot.Transform3D.at(v(x, y, z)).yaw(yaw); k.moved = true
}
priv fn Kit.home(mut k: Kit) { k.x = bloodshot.Transform3D {}; k.moved = false }
priv fn Kit.done(mut k: Kit, i: u64, start: u64) {
    let n = k.m[i].positions.len()
    for j in start..n {
        if k.moved {
            k.m[i].positions[j] = k.x.point(k.m[i].positions[j])
            k.m[i].normals[j] = k.x.vector(k.m[i].normals[j]).unit()
        }
        let p = k.m[i].positions[j]
        k.t[i].push(bloodshot.Paint3D { tint: k.c, source: p })
    }
}
priv fn uvs(i: u64) -> f32 { if i == SLATE { 0.4166667 } else if i == COBBLE { 0.4 } else if i <= STONE { 0.4166667 } else { 0.35 } }
priv fn Kit.bx(mut k: Kit, i: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_box_world_uv(v(x0, y0, z0), v(x1, y1, z1), uvs(i))
    k.done(i, s)
}
priv fn Kit.bb(mut k: Kit, i0: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32, r: f32) {
    // a single stone is dressed stone, without the joints of a wall, and no two are cut from the same place
    let i = if i0 == STONE { DRESS } else { i0 }
    let s = k.m[i].positions.len()
    k.m[i].push_beveled_aabb(v(x0, y0, z0), v(x1, y1, z1), r, 1)
    if i == DRESS || i == PAINT || i == FLAT { let n = k.m[i].positions.len(); let o = NZ.hash2((x0 * 97.0).to_i32(), (y0 * 89.0).to_i32()); for j in s..n { let p = k.m[i].positions[j]; let side = absf(k.m[i].normals[j].x) > 0.7; let up = absf(k.m[i].normals[j].y) > 0.7; k.m[i].uvs[j] = bloodshot.UV3D { u: (if side { p.z } else { p.x }) * 0.35 + o * 7.0, v: (if up { p.z } else { p.y }) * 0.35 + o * 3.0 } } }
    k.done(i, s)
}
/// Skin a body through ellipses. p holds x, y, z, half width, half depth for each, from the bottom up; fold ruffles the hem.
priv fn Kit.loft(mut k: Kit, i: u64, p: [f32], fold: f32, seed: f32) {
    let me = bloodshot.Mesh3D {}; let n = p.len / 5; let m = 22u64
    for r in 0..n { for a in 0..m + 1 {
        let t = 6.2831853 * a.to_f32() / m.to_f32(); let e = r * 5; let h = 1.0 - r.to_f32() / (n - 1).to_f32()
        let w = 1.0 + fold * h * (0.6 * sinf(t * 5.0 + seed) + 0.4 * sinf(t * 9.0 + seed * 2.3 + r.to_f32() * 0.5))
        let c = cosf(t); let s = sinf(t); let sc = std.f32.sqrt(absf(c)) * (if c < 0.0 { -1.0f32 } else { 1.0 }); let ss = std.f32.sqrt(absf(s)) * (if s < 0.0 { -1.0f32 } else { 1.0 }); let cx = mixf(c, sc, 0.22); let cz = mixf(s, ss, 0.22)
        let lo = if r == 0 { 0u64 } else { r - 1 }; let hi = if r + 1 == n { r } else { r + 1 }; let dy = p[hi * 5 + 1] - p[lo * 5 + 1]; let dr = p[hi * 5 + 3] - p[lo * 5 + 3]; let sl = if absf(dy) < 0.0001 { 0.0f32 } else { std.f32.max(-3.0, std.f32.min(3.0, 0.0 - dr / dy)) }
        let nn = v(c / std.f32.max(0.02, p[e + 3]) * 0.1 - fold * h * 2.0 * cosf(t * 5.0 + seed) * s, sl * 0.8, s / std.f32.max(0.02, p[e + 4]) * 0.1)
        me.vertex(v(p[e] + p[e + 3] * w * cx, p[e + 1], p[e + 2] + p[e + 4] * w * cz), nn.unit(), a.to_f32() * 0.05 + seed, p[e + 1] * 0.5)
    } }
    for r in 0..n - 1 { for a in 0..m { let q = r * (m + 1) + a; me.triangle(q, q + m + 2, q + 1); me.triangle(q, q + m + 1, q + m + 2) } }
    let s = k.m[i].positions.len(); k.m[i].push_mesh(me, bloodshot.Transform3D {}); k.done(i, s)
}
priv fn Kit.tb(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r0: f32, r1: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_tube(a, b, bloodshot.TubeOptions { r0, r1, segments: 14, cap: true })
    k.done(i, s)
}
priv fn Kit.ln(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_tube(a, b, bloodshot.TubeOptions { r0: r, r1: r, segments: 7, cap: true })
    k.done(i, s)
}
priv fn Kit.st(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, hw: f32, hh: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_strut(a, b, hw, hh)
    k.done(i, s)
}
priv fn Kit.cb(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, sag: f32, r: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_cable(a, b, bloodshot.CableOptions { sag, radius: r, steps: 16, segments: 6 })
    k.done(i, s)
}
priv fn Kit.el(mut k: Kit, i: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 3u32), bloodshot.Transform3D.at(v(x, y, z)).scaled(rx, ry, rz))
    k.done(i, s)
}
priv fn Kit.sp(mut k: Kit, i: u64, x: f32, y: f32, z: f32, r: f32) { k.el(i, x, y, z, r, r, r) }
/// A flat four-corner sheet with UVs in metres from its first corner.
priv fn Kit.quad(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, c: bloodshot.V3, d: bloodshot.V3) {
    let s = k.m[i].positions.len()
    let u = uvs(i)
    let w = b.sub(a).length() * u
    let h = d.sub(a).length() * u
    let u0 = a.x * u
    k.m[i].push_quad([a, b, c, d], bloodshot.UV3D { u: u0, v: 0.0 }, bloodshot.UV3D { u: u0 + w, v: h })
    k.done(i, s)
}
/// A picture from an atlas, facing the camera. Cell (cx, cy) of (nx, ny), row 0 at the top.
priv fn Kit.pic(mut k: Kit, i: u64, x0: f32, y0: f32, x1: f32, y1: f32, z: f32, cx: f32, cy: f32, nx: f32, ny: f32, flip: bool) {
    let s = k.m[i].positions.len()
    let e = 0.002f32
    let ua = if flip { (cx + 1.0) / nx - e } else { cx / nx + e }
    let ub = if flip { cx / nx + e } else { (cx + 1.0) / nx - e }
    k.m[i].push_quad([v(x0, y0, z), v(x1, y0, z), v(x1, y1, z), v(x0, y1, z)],
        bloodshot.UV3D { u: ua, v: 1.0 - (cy + 1.0) / ny + e }, bloodshot.UV3D { u: ub, v: 1.0 - cy / ny - e })
    k.done(i, s)
}
/// A cut-out shape standing at front depth z.
priv fn Kit.cut(mut k: Kit, i: u64, outer: [bloodshot.Point2], holes: [Vec<bloodshot.Point2>], z: f32, depth: f32, bevel: f32) {
    let s = k.m[i].positions.len()
    let me = bloodshot.Mesh3D.extrude_polygon(outer, holes, bloodshot.ExtrudeOptions {
        depth, bevel, uv_scale: uvs(i), centered: false })
    k.m[i].push_mesh(me, bloodshot.Transform3D.at(v(0.0, 0.0, z - depth)))
    k.done(i, s)
}
priv fn Kit.turn(mut k: Kit, i: u64, prof: [bloodshot.Profile3D], x: f32, y: f32, z: f32, seg: u64) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.Mesh3D.lathe_profile(prof, bloodshot.LatheOptions { segments: seg.to_u32(), crease_deg: 38.0 }), bloodshot.Transform3D.at(v(x, y, z)))
    if i <= STONE || i == SLATE || i == BRICK2 {
        // courses keep their size round a turret; on a cone they narrow as they climb
        let r = 0.1f32; for j in 0..prof.len { r = std.f32.max(r, prof[j].radius) }
        for j in s..k.m[i].positions.len() { let p = k.m[i].positions[j]; k.m[i].uvs[j] = bloodshot.UV3D { u: std.f32.atan2(p.x - x, p.z - z) * r * (if i == SLATE { 0.62f32 } else { 1.0 }) * uvs(i), v: (p.y - y) * uvs(i) } }
    }
    k.done(i, s)
}
/// Ring facing the camera.
priv fn Kit.ring(mut k: Kit, i: u64, x: f32, y: f32, z: f32, major: f32, minor: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.mesh_torus(major, minor, 28, 8), bloodshot.Transform3D.at(v(x, y, z)).pitch(PI * 0.5))
    k.done(i, s)
}
priv fn pf(r: f32, h: f32) -> bloodshot.Profile3D { bloodshot.profile3d(r, h) }
priv fn rect(x0: f32, y0: f32, x1: f32, y1: f32) -> Vec<bloodshot.Point2> { [px(x0, y0), px(x1, y0), px(x1, y1), px(x0, y1)] }
/// Doorway or arch outline: flat sides, round head.
priv fn arch(x: f32, hw: f32, y0: f32, spring: f32, rise: f32, n: u64) -> Vec<bloodshot.Point2> {
    let out = Vec.with_capacity<bloodshot.Point2>(n + 3)
    out.push(px(x - hw, y0)); out.push(px(x + hw, y0))
    for i in 0..n + 1 {
        let a = PI * i.to_f32() / n.to_f32()
        out.push(px(x + hw * cosf(a), spring + rise * sinf(a)))
    }
    out
}
