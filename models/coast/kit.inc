/// Cards for act 3, The Front: a chalk and slate coast with a storm coming in.
/// One film, many models: `--set card=N --set pass=0|1 --set cx=.. --set cy=.. --set h=..`.
/// pass 0 is paint under a soft even sky, pass 1 is masks (R light given out, G translucency, B solid).
/// The camera is a very long lens, square on. One unit is one metre, y = 0 is the sea.
namespace bloodshot.NSNAME

priv fn v(x: f32, y: f32, z: f32) -> bloodshot.V3 { bloodshot.v3(x, y, z) }
priv fn c01(x: f32) -> f32 { ui.clamp01(x) }
priv fn mixf(a: f32, b: f32, t: f32) -> f32 { a + (b - a) * t }
priv fn mixv(a: bloodshot.V3, b: bloodshot.V3, t: f32) -> bloodshot.V3 { a.add(b.sub(a).mul(c01(t))) }
priv fn sst(a: f32, b: f32, x: f32) -> f32 { let t = ui.clamp01((x - a) / (b - a)); t * t * (3.0 - 2.0 * t) }
priv fn sinf(a: f32) -> f32 { std.f32.sin(a) }
priv fn cosf(a: f32) -> f32 { std.f32.cos(a) }
priv fn ab(a: f32) -> f32 { std.f32.abs(a) }
priv fn mn(a: f32, b: f32) -> f32 { std.f32.min(a, b) }
priv fn mx(a: f32, b: f32) -> f32 { std.f32.max(a, b) }
priv fn flr(a: f32) -> f32 { std.f32.floor(a) }
priv fn powf(a: f32, b: f32) -> f32 { if a <= 0.0 { 0.0 } else { std.f32.pow(a, b) } }
priv const PI: f32 = 3.14159265
priv const NZ: bloodshot.Noise = bloodshot.Noise { seed: 1971u32 }
priv fn rnd(i: u64) -> f32 { NZ.hash1((i & 0xFFFFFFFu64).to_u32()) }
priv fn sr(i: u64) -> f32 { rnd(i) * 2.0 - 1.0 }
priv fn n3(x: f32, y: f32, z: f32) -> f32 { NZ.perlin3(x, y, z).value }
priv fn f3(x: f32, y: f32, z: f32, o: u32) -> f32 { NZ.fbm3(x, y, z, o) }

// Kinds of stuff. Colour is painted corner by corner.
priv const SOLID: u64 = 0
priv const SMOOTH: u64 = 1
priv const METAL: u64 = 2
priv const LEAF: u64 = 3
priv const CLOTH: u64 = 4
priv const LIT: u64 = 5
priv const GLASS: u64 = 6
priv const CLOUD: u64 = 7
priv const WATER: u64 = 8
priv const FOAM: u64 = 9
priv const NMAT: u64 = 10
@derive(Copy)
priv struct Stuff { rough: f32, emit: f32, trans: f32, mottle: f32, bump: f32, scale: f32 }
priv fn stuff(i: u64) -> Stuff {
    let t: [Stuff; 10] = [
        Stuff { rough: 0.86, emit: 0.0, trans: 0.0, mottle: 0.34, bump: 0.30, scale: 2.2 }
        Stuff { rough: 0.38, emit: 0.0, trans: 0.0, mottle: 0.26, bump: 0.08, scale: 1.6 }
        Stuff { rough: 0.44, emit: 0.0, trans: 0.0, mottle: 0.45, bump: 0.16, scale: 3.0 }
        Stuff { rough: 0.74, emit: 0.0, trans: 0.62, mottle: 0.30, bump: 0.05, scale: 1.2 }
        Stuff { rough: 0.90, emit: 0.0, trans: 0.42, mottle: 0.22, bump: 0.10, scale: 2.0 }
        Stuff { rough: 0.40, emit: 1.0, trans: 0.0, mottle: 0.10, bump: 0.0, scale: 2.0 }
        Stuff { rough: 0.10, emit: 0.0, trans: 0.45, mottle: 0.30, bump: 0.0, scale: 0.8 }
        Stuff { rough: 1.00, emit: 0.0, trans: 0.85, mottle: 0.0, bump: 0.0, scale: 0.1 }
        Stuff { rough: 0.16, emit: 0.0, trans: 0.55, mottle: 0.15, bump: 0.10, scale: 1.6 }
        Stuff { rough: 0.92, emit: 0.0, trans: 0.50, mottle: 0.06, bump: 0.20, scale: 4.0 }
    ]
    t[i]
}

priv struct Kit { m: Vec<bloodshot.Mesh3D>, t: Vec<Vec<bloodshot.Paint3D>>, c: bloodshot.V3, vary: f32, x: bloodshot.Transform3D, moved: bool, salt: f32 }
priv fn new_kit() -> Kit {
    let m = Vec.with_capacity<bloodshot.Mesh3D>(NMAT)
    let t = Vec.with_capacity<Vec<bloodshot.Paint3D>>(NMAT)
    for _i in 0..NMAT { m.push(bloodshot.Mesh3D {}); t.push([]) }
    Kit { m: move m, t: move t, c: v(0.8, 0.8, 0.8), vary: 0.18, x: bloodshot.Transform3D {}, moved: false, salt: 0.0 }
}
/// Dip the brush. Linear light colour.
priv fn Kit.ink(mut k: Kit, r: f32, g: f32, b: f32) { k.c = v(r, g, b); k.salt += 3.71 }
priv fn Kit.inkv(mut k: Kit, c: bloodshot.V3) { k.c = c; k.salt += 3.71 }
priv fn Kit.at(mut k: Kit, x: f32, y: f32, z: f32, yaw: f32) { k.x = bloodshot.Transform3D.at(v(x, y, z)).yaw(yaw); k.moved = true }
priv fn Kit.xf(mut k: Kit, t: bloodshot.Transform3D) { k.x = t; k.moved = true }
priv fn Kit.home(mut k: Kit) { k.x = bloodshot.Transform3D {}; k.moved = false }
priv fn Kit.done(mut k: Kit, i: u64, start: u64) {
    let n = k.m[i].positions.len()
    for j in start..n {
        if k.moved {
            k.m[i].positions[j] = k.x.point(k.m[i].positions[j])
            k.m[i].normals[j] = k.x.vector(k.m[i].normals[j]).unit()
        }
        let p = k.m[i].positions[j]
        let a = 1.0 + k.vary * 1.6 * f3(p.x * 0.7 + k.salt, p.y * 0.7, p.z * 0.7, 3u32)
        let w = 1.0 + k.vary * 0.6 * n3(p.x * 0.31 + 9.0, p.y * 0.31 + k.salt, p.z * 0.31)
        k.t[i].push(bloodshot.Paint3D { tint: v(c01(k.c.x * a * w), c01(k.c.y * a), c01(k.c.z * a / w)), source: p })
    }
}
priv fn Kit.bx(mut k: Kit, i: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_box(v(x0, y0, z0), v(x1, y1, z1), 1.0); k.done(i, s)
}
priv fn Kit.bb(mut k: Kit, i: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32, r: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_beveled_aabb(v(x0, y0, z0), v(x1, y1, z1), r, 2); k.done(i, s)
}
priv fn Kit.tb(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r0: f32, r1: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_tube(a, b, bloodshot.TubeOptions { r0, r1, segments: 14, cap: true }); k.done(i, s)
}
priv fn Kit.ln(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_tube(a, b, bloodshot.TubeOptions { r0: r, r1: r, segments: 7, cap: true }); k.done(i, s)
}
priv fn Kit.st(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, hw: f32, hh: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_strut(a, b, hw, hh); k.done(i, s)
}
priv fn Kit.cb(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, sag: f32, r: f32) {
    let s = k.m[i].positions.len(); k.m[i].push_cable(a, b, bloodshot.CableOptions { sag, radius: r, steps: 16, segments: 6 }); k.done(i, s)
}
priv fn Kit.el(mut k: Kit, i: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 3u32), bloodshot.Transform3D.at(v(x, y, z)).scaled(rx, ry, rz)); k.done(i, s)
}
priv fn Kit.ring(mut k: Kit, i: u64, x: f32, y: f32, z: f32, major: f32, minor: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.mesh_torus(major, minor, 40, 8), bloodshot.Transform3D.at(v(x, y, z)).pitch(PI * 0.5)); k.done(i, s)
}
priv fn Kit.turn(mut k: Kit, i: u64, prof: [bloodshot.Profile3D], x: f32, y: f32, z: f32, seg: u64) {
    let s = k.m[i].positions.len(); k.m[i].push_mesh(bloodshot.Mesh3D.lathe(prof, seg), bloodshot.Transform3D.at(v(x, y, z))); k.done(i, s)
}
priv fn Kit.sw(mut k: Kit, i: u64, ks: [bloodshot.Sweep3D], wide: bloodshot.V3, sides: u64, steps: u64) {
    let s = k.m[i].positions.len(); k.m[i].sweep(ks, wide, sides, steps); k.done(i, s)
}
/// A cut-out shape standing with its front face at depth z.
priv fn Kit.cut(mut k: Kit, i: u64, outer: [bloodshot.Point2], holes: [Vec<bloodshot.Point2>], z: f32, depth: f32, bevel: f32) {
    let s = k.m[i].positions.len()
    let me = bloodshot.Mesh3D.extrude_polygon(outer, holes, bloodshot.ExtrudeOptions { depth, bevel, centered: false })
    k.m[i].push_mesh(me, bloodshot.Transform3D.at(v(0.0, 0.0, z - depth))); k.done(i, s)
}
/// A four-corner sheet, anticlockwise seen from the front.
priv fn Kit.quad(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, c: bloodshot.V3, d: bloodshot.V3) {
    let s = k.m[i].positions.len()
    k.m[i].push_quad([a, b, c, d], bloodshot.UV3D { u: 0.0, v: 0.0 }, bloodshot.UV3D { u: 1.0, v: 1.0 }); k.done(i, s)
}
priv fn pf(r: f32, h: f32) -> bloodshot.Profile3D { bloodshot.profile3d(r, h) }
priv fn q2(x: f32, y: f32) -> bloodshot.Point2 { bloodshot.pt2(x, y) }
priv fn sec(p: bloodshot.V3, w: f32, d: f32) -> bloodshot.Sweep3D { bloodshot.section3d(p, w, d) }

/// One blade of grass or a reed: rooted at p, leaning, tapering, lit through.
priv fn Kit.blade(mut k: Kit, i: u64, p: bloodshot.V3, h: f32, w: f32, lean: f32, fwd: f32, c: bloodshot.V3) {
    let b = k.m[i].positions.len()
    let n = v(0.25 * lean, 0.45, 0.86).unit()
    let mid = p.add(v(lean * h * 0.28, h * 0.58, fwd * h * 0.25))
    let tip = p.add(v(lean * h * 0.95, h * (1.0 - 0.32 * ab(lean)), fwd * h * 0.7))
    k.m[i].vertex(p.sub(v(w * 0.5, 0.0, 0.0)), n, 0.0, 0.0)
    k.m[i].vertex(p.add(v(w * 0.5, 0.0, 0.0)), n, 1.0, 0.0)
    k.m[i].vertex(mid.sub(v(w * 0.36, 0.0, 0.0)), n, 0.0, 0.5)
    k.m[i].vertex(mid.add(v(w * 0.36, 0.0, 0.0)), n, 1.0, 0.5)
    k.m[i].vertex(tip, n, 0.5, 1.0)
    k.m[i].triangle(b, b + 1, b + 3); k.m[i].triangle(b, b + 3, b + 2); k.m[i].triangle(b + 2, b + 3, b + 4)
    for j in 0..5u64 {
        let t = if j < 2 { 0.55f32 } else if j < 4 { 1.0 } else { 1.35 }
        k.t[i].push(bloodshot.Paint3D { tint: v(c01(c.x * t), c01(c.y * t), c01(c.z * t)), source: k.m[i].positions[b + j] })
    }
}
/// Sculpt: mesh a field and paint every corner of it.
priv fn Kit.sdf(mut k: Kit, i: u64, f: F, lo: bloodshot.V3, hi: bloodshot.V3, cell: f32, paint: (bloodshot.V3, bloodshot.V3) -> bloodshot.V3) fails { bloodshot.Error } {
    let d = hi.sub(lo).mul(1.0 / cell)
    let r = bloodshot.sdf_mesh_field(f, bloodshot.SdfGrid { min: lo, max: hi, nx: d.x.to_u32(), ny: d.y.to_u32(), nz: d.z.to_u32(), lipschitz: 2.6 })?
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(r.mesh, bloodshot.Transform3D {})
    for j in s..k.m[i].positions.len() {
        let p = k.m[i].positions[j]
        let c = paint(p, k.m[i].normals[j])
        k.t[i].push(bloodshot.Paint3D { tint: v(c01(c.x), c01(c.y), c01(c.z)), source: p })
    }
}
/// Grass on everything in SOLID that faces the sky and was painted green, from corner `s` on.
priv fn Kit.sward(mut k: Kit, s: u64, share: f32, h: f32, w: f32) {
    let n = k.m[SOLID].positions.len()
    for j in s..n {
        let c = k.t[SOLID][j].tint
        if c.y < c.x * 1.04 || rnd(j * 7 + 1) > share { continue }
        let p = k.m[SOLID].positions[j]
        let l = 0.5 + 0.45 * n3(p.x * 0.5, p.y * 0.5, 3.0) + 0.4 * sr(j * 7 + 2)
        let g = 0.85 + 0.6 * rnd(j * 7 + 3)
        let straw = if rnd(j * 7 + 4) > 0.72 { 1.0f32 } else { 0.0 }
        let c2 = mixv(c.mul(g * 1.15), v(0.42, 0.34, 0.15), straw * 0.75)
        k.blade(LEAF, p.sub(v(0.0, 0.05, 0.0)), h * (0.55 + 0.9 * rnd(j * 7 + 5)), w, l, 0.5, c2)
    }
}
