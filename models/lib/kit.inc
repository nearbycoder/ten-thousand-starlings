/// Ten Thousand Starlings, shared card kit. One film, many models: `--set card=N --set pass=0|1`.
/// pass 0 is paint under a soft even sky, pass 1 is masks (red lit, green translucent, blue solid).
/// One unit is one metre, y = 0 is the water line, the camera looks along -Z through a very long lens.
namespace bloodshot.NSNAME

priv fn v(x: f32, y: f32, z: f32) -> bloodshot.V3 { bloodshot.v3(x, y, z) }
priv fn c01(x: f32) -> f32 { ui.clamp01(x) }
priv fn mixf(a: f32, b: f32, t: f32) -> f32 { a + (b - a) * t }
priv fn minf(a: f32, b: f32) -> f32 { if a < b { a } else { b } }
priv fn maxf(a: f32, b: f32) -> f32 { if a > b { a } else { b } }
priv fn absf(a: f32) -> f32 { if a < 0.0 { 0.0 - a } else { a } }
priv fn sst(a: f32, b: f32, x: f32) -> f32 { let t = ui.clamp01((x - a) / (b - a)); t * t * (3.0 - 2.0 * t) }
priv fn sinf(a: f32) -> f32 { std.f32.sin(a) }
priv fn cosf(a: f32) -> f32 { std.f32.cos(a) }
priv const PI: f32 = 3.14159265
priv const NZ: bloodshot.Noise = bloodshot.Noise { seed: 1971u32 }
priv fn px(x: f32, y: f32) -> bloodshot.Point2 { bloodshot.pt2(x, y) }

// The paint box. Index = slot in Kit.
priv const WOOD: u64 = 0      // weathered boards, grain along the length
priv const PAINT: u64 = 1     // old paint over boards, flaking
priv const BRICK: u64 = 2
priv const STONE: u64 = 3
priv const SLATE: u64 = 4     // slates or shingles, courses across
priv const THATCH: u64 = 5
priv const MUD: u64 = 6
priv const METAL: u64 = 7     // painted or rusting iron
priv const PLAIN: u64 = 8     // flat colour with a little play
priv const GLOW: u64 = 9      // gives off light
priv const LEAF: u64 = 10     // light comes through
priv const REED: u64 = 11     // straw, light comes through
priv const CLOTH: u64 = 12
priv const GLASS: u64 = 13
priv const BARK: u64 = 14
priv const EARTH: u64 = 15    // far fields, hills, grass
priv const NMAT: u64 = 16

@derive(Copy)
priv struct Look { rough: f32, emit: f32, trans: f32, tile: f32, bump: f32 }
priv fn look(i: u64) -> Look {
    match i {
        0 => Look { rough: 0.82, emit: 0.0, trans: 0.0, tile: 0.8, bump: 1.0 }
        1 => Look { rough: 0.55, emit: 0.0, trans: 0.0, tile: 1.2, bump: 0.8 }
        2 => Look { rough: 0.88, emit: 0.0, trans: 0.0, tile: 1.8, bump: 1.0 }
        3 => Look { rough: 0.90, emit: 0.0, trans: 0.0, tile: 2.4, bump: 1.0 }
        4 => Look { rough: 0.62, emit: 0.0, trans: 0.0, tile: 2.4, bump: 1.0 }
        5 => Look { rough: 0.95, emit: 0.0, trans: 0.05, tile: 1.6, bump: 1.0 }
        6 => Look { rough: 0.45, emit: 0.0, trans: 0.0, tile: 3.0, bump: 1.0 }
        7 => Look { rough: 0.50, emit: 0.0, trans: 0.0, tile: 1.0, bump: 0.6 }
        8 => Look { rough: 0.75, emit: 0.0, trans: 0.0, tile: 0.0, bump: 0.0 }
        9 => Look { rough: 0.40, emit: 1.0, trans: 0.0, tile: 0.0, bump: 0.0 }
        10 => Look { rough: 0.60, emit: 0.0, trans: 0.62, tile: 0.0, bump: 0.0 }
        11 => Look { rough: 0.78, emit: 0.0, trans: 0.60, tile: 0.0, bump: 0.0 }
        12 => Look { rough: 0.92, emit: 0.0, trans: 0.45, tile: 0.0, bump: 0.0 }
        13 => Look { rough: 0.12, emit: 0.0, trans: 0.10, tile: 0.0, bump: 0.0 }
        14 => Look { rough: 0.92, emit: 0.0, trans: 0.0, tile: 0.9, bump: 1.0 }
        _ => Look { rough: 0.95, emit: 0.0, trans: 0.0, tile: 9.0, bump: 0.6 }
    }
}

priv struct Kit {
    m: Vec<bloodshot.Mesh3D>
    t: Vec<Vec<bloodshot.Paint3D>>
    c: bloodshot.V3            // colour on the brush
    vary: f32                  // how much it wanders
    x: bloodshot.Transform3D   // where the next piece stands
    tide: f32                  // below this height things go dark, green and wet (-99 = off)
    n: u64                     // dice
    x0: f32, y0: f32, x1: f32, y1: f32
}
priv fn new_kit(x0: f32, y0: f32, x1: f32, y1: f32) -> Kit {
    let m = Vec.with_capacity<bloodshot.Mesh3D>(NMAT)
    let t = Vec.with_capacity<Vec<bloodshot.Paint3D>>(NMAT)
    for _i in 0..NMAT { m.push(bloodshot.Mesh3D {}); t.push([]) }
    Kit { m: move m, t: move t, c: v(0.5, 0.5, 0.5), vary: 0.25, x: bloodshot.Transform3D {}, tide: -99.0, n: 1, x0, y0, x1, y1 }
}
/// Next number from the dice, 0 to 1.
priv fn Kit.r(mut k: Kit) -> f32 { k.n = k.n + 1; NZ.hash1(k.n.to_u32()) }
priv fn Kit.rr(mut k: Kit, a: f32, b: f32) -> f32 { a + (b - a) * k.r() }
/// Dip the brush. Linear light, not sRGB.
priv fn Kit.ink(mut k: Kit, r: f32, g: f32, b: f32) { k.c = v(r, g, b) }
/// The same colour, a shade lighter or darker, for one board among many.
priv fn Kit.shade(mut k: Kit, base: bloodshot.V3, amount: f32) {
    let q = 1.0 + (k.r() - 0.5) * 2.0 * amount
    let w = 1.0 + (k.r() - 0.5) * 0.7 * amount
    k.c = v(base.x * q * w, base.y * q, base.z * q / w)
}
priv fn Kit.at(mut k: Kit, x: f32, y: f32, z: f32, yaw: f32) { k.x = bloodshot.Transform3D.at(v(x, y, z)).yaw(yaw) }
priv fn Kit.lean(mut k: Kit, x: f32, y: f32, z: f32, roll: f32) {
    k.x = bloodshot.Transform3D.at(v(x, y, z)).rotated_about(v(0.0, 0.0, 1.0), roll)
}
priv fn Kit.home(mut k: Kit) { k.x = bloodshot.Transform3D {} }
priv fn Kit.done(mut k: Kit, i: u64, start: u64) {
    let n = k.m[i].positions.len()
    for j in start..n {
        let p = k.x.point(k.m[i].positions[j])
        k.m[i].positions[j] = p
        k.m[i].normals[j] = k.x.vector(k.m[i].normals[j]).unit()
        let a = NZ.fbm3(p.x * 1.3, p.y * 1.3, p.z * 1.3, 3u32)
        let b = NZ.fbm3(p.x * 0.35 + 31.0, p.y * 0.35, p.z * 0.35, 2u32)
        let q = 1.0 + k.vary * (0.9 * a + 0.8 * b)
        let w = 1.0 + k.vary * 0.35 * b
        let c = v(k.c.x * q * w, k.c.y * q, k.c.z * q / w)
        if k.tide > -90.0 {
            let e = k.tide + 0.22 * NZ.fbm3(p.x * 5.0, p.y * 2.0, p.z * 5.0, 3u32)
            let wet = 1.0 - sst(e - 0.10, e + 0.16, p.y)
            let weed = wet * sst(-0.25, 0.35, NZ.fbm3(p.x * 7.0, p.y * 3.0, p.z * 7.0 + 9.0, 2u32) + 0.3 * (e - p.y))
            c = c.lerp(v(c.x * 0.30, c.y * 0.30, c.z * 0.30), wet)
            c = c.lerp(v(0.040, 0.062, 0.018), weed * 0.85)
            let line = 1.0 - c01(absf(p.y - e - 0.10) / 0.10)
            c = c.lerp(v(0.42, 0.40, 0.33), line * 0.45 * sst(-0.1, 0.3, NZ.fbm3(p.x * 14.0, p.y * 14.0, p.z * 14.0, 2u32)))
        }
        k.t[i].push(bloodshot.Paint3D { tint: v(c01(c.x), c01(c.y), c01(c.z)), source: p })
    }
}
priv fn Kit.bx(mut k: Kit, i: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_box_world_uv(v(x0, y0, z0), v(x1, y1, z1), uvs(i)); k.done(i, s)
}
priv fn Kit.bb(mut k: Kit, i: u64, x0: f32, y0: f32, z0: f32, x1: f32, y1: f32, z1: f32, r: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_beveled_aabb(v(x0, y0, z0), v(x1, y1, z1), r, 2); k.done(i, s)
}
priv fn uvs(i: u64) -> f32 { let t = look(i).tile; if t > 0.0 { 1.0 / t } else { 1.0 } }
priv fn Kit.tb(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r0: f32, r1: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_tube(a, b, bloodshot.TubeOptions { r0, r1, segments: 14, cap: true }); k.done(i, s)
}
/// A thin wire, line or stick.
priv fn Kit.ln(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_tube(a, b, bloodshot.TubeOptions { r0: r, r1: r, segments: 6, cap: true }); k.done(i, s)
}
/// Rope or cable with a sag.
priv fn Kit.cb(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, sag: f32, r: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_cable(a, b, bloodshot.CableOptions { sag, radius: r, steps: 18, segments: 7 }); k.done(i, s)
}
priv fn Kit.el(mut k: Kit, i: u64, x: f32, y: f32, z: f32, rx: f32, ry: f32, rz: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 3u32), bloodshot.Transform3D.at(v(x, y, z)).scaled(rx, ry, rz)); k.done(i, s)
}
priv fn Kit.sp(mut k: Kit, i: u64, x: f32, y: f32, z: f32, r: f32) { k.el(i, x, y, z, r, r, r) }
/// A lump pushed about by noise: a stone, a clod, a knot of weed.
priv fn Kit.lump(mut k: Kit, i: u64, c: bloodshot.V3, rx: f32, ry: f32, rz: f32, rough: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.Mesh3D.icosphere(1.0, 4u32), bloodshot.Transform3D.at(c).scaled(rx, ry, rz))
    let f = 1.6 / maxf(maxf(rx, ry), rz)
    for j in s..k.m[i].positions.len() {
        let p = k.m[i].positions[j]
        let q = NZ.fbm3(p.x * f + c.x, p.y * f, p.z * f + c.z, 4u32)
        k.m[i].positions[j] = c.add(p.sub(c).mul(1.0 + rough * q))
    }
    k.done(i, s)
}
/// Ring facing the camera.
priv fn Kit.ring(mut k: Kit, i: u64, x: f32, y: f32, z: f32, major: f32, minor: f32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.mesh_torus(major, minor, 30, 8), bloodshot.Transform3D.at(v(x, y, z)).pitch(PI * 0.5)); k.done(i, s)
}
priv fn pf(r: f32, h: f32) -> bloodshot.Profile3D { bloodshot.profile3d(r, h) }
/// Turned on a lathe about the upright through (x, y, z).
priv fn Kit.turn(mut k: Kit, i: u64, prof: [bloodshot.Profile3D], x: f32, y: f32, z: f32, seg: u32) {
    let s = k.m[i].positions.len()
    k.m[i].push_mesh(bloodshot.Mesh3D.lathe_profile(prof, bloodshot.LatheOptions { segments: seg, crease_deg: 32.0 }), bloodshot.Transform3D.at(v(x, y, z)))
    let t = maxf(look(i).tile, 0.01)
    for j in s..k.m[i].positions.len() {
        let p = k.m[i].positions[j]
        let a = std.f32.atan2(p.x - x, p.z - z)
        k.m[i].uvs[j] = bloodshot.UV3D { u: a * 2.4 / t, v: p.y / t }
    }
    k.done(i, s)
}
/// A cut-out outline standing with its face at depth z.
priv fn Kit.cut(mut k: Kit, i: u64, outer: [bloodshot.Point2], holes: [Vec<bloodshot.Point2>], z: f32, depth: f32, bevel: f32) {
    let s = k.m[i].positions.len()
    let me = bloodshot.Mesh3D.extrude_polygon(outer, holes, bloodshot.ExtrudeOptions { depth, bevel, uv_scale: uvs(i), centered: false })
    k.m[i].push_mesh(me, bloodshot.Transform3D.at(v(0.0, 0.0, z - depth))); k.done(i, s)
}
/// A sawn timber from a to b. `side` is the way its width runs, hw and hh are half sizes.
/// It bows, its edges are worn, its ends are ragged and it has its own piece of grain.
priv fn Kit.bar(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, side: bloodshot.V3, hw: f32, hh: f32, warp: f32) {
    let d = b.sub(a); let len = d.length(); if len < 0.001 { return }
    let z = d.mul(1.0 / len); let y = z.cross(side).unit(); let x = y.cross(z).unit()
    let n = maxf(2.0, minf(48.0, len / 0.14)).to_u64()
    let s = k.m[i].positions.len()
    let seed = k.r() * 97.0; let tu = k.r() * 5.0; let tv = k.r() * 5.0; let t = uvs(i)
    let bow = (k.r() - 0.5) * warp; let bow2 = (k.r() - 0.5) * warp
    let b2 = minf(hw, hh) * 0.28
    let sx: [f32; 8] = [hw, hw, hw - b2, 0.0 - hw + b2, 0.0 - hw, 0.0 - hw, 0.0 - hw + b2, hw - b2]
    let sy: [f32; 8] = [0.0 - hh + b2, hh - b2, hh, hh, hh - b2, 0.0 - hh + b2, 0.0 - hh, 0.0 - hh]
    let per: [f32; 9] = [0.0, 2.0 * hh, 2.0 * hh, 2.0 * hh + 2.0 * hw, 2.0 * hh + 2.0 * hw, 4.0 * hh + 2.0 * hw, 4.0 * hh + 2.0 * hw, 4.0 * hh + 4.0 * hw, 4.0 * hh + 4.0 * hw]
    for q in 0..8 {
        let q1 = (q + 1) % 8
        let ex = sx[q1] - sx[q]; let ey = sy[q1] - sy[q]
        let nn = x.mul(ey).add(y.mul(0.0 - ex)).unit()
        let base = k.m[i].positions.len()
        for j in 0..n + 1 {
            let u = j.to_f32() / n.to_f32()
            let arch = 4.0 * u * (1.0 - u)
            for e in 0..2 {
                let qq = if e == 0 { q } else { q1 }
                let w = NZ.fbm3(seed + u * len * 1.4, qq.to_f32() * 1.7, seed, 3u32)
                let end = if j == 0 || j == n { 0.94 + 0.05 * w } else { 1.0 + 0.10 * w }
                let along = u * len + (if j == 0 { 0.0 - 0.03 * w * 3.0 } else if j == n { 0.03 * w * 3.0 } else { 0.0 }) * minf(1.0, hw * 6.0)
                let p = a.add(z.mul(along)).add(x.mul(sx[qq] * end + bow * arch)).add(y.mul(sy[qq] * end + bow2 * arch))
                k.m[i].vertex(p, nn, (per[if e == 0 { q } else { q + 1 }] + tu) * t, (u * len + tv) * t)
            }
        }
        for j in 0..n {
            let o = base + j * 2
            k.m[i].triangle(o, o + 1, o + 3); k.m[i].triangle(o, o + 3, o + 2)
        }
    }
    for e in 0..2 {
        let c = if e == 0 { a } else { b }; let nn = if e == 0 { z.mul(-1.0) } else { z }
        let base = k.m[i].positions.len()
        k.m[i].vertex(c, nn, tu * t, tv * t)
        for q in 0..8 { k.m[i].vertex(c.add(x.mul(sx[q] * 0.94)).add(y.mul(sy[q] * 0.94)), nn, (tu + sx[q]) * t, (tv + sy[q] * 0.2) * t) }
        for q in 0..8 {
            let q1 = (q + 1) % 8
            if e == 0 { k.m[i].triangle(base, base + 1 + q1, base + 1 + q) } else { k.m[i].triangle(base, base + 1 + q, base + 1 + q1) }
        }
    }
    k.done(i, s)
}
/// A round pole: driven pile, trunk, spar. It wanders a little and has knots.
priv fn Kit.pole(mut k: Kit, i: u64, a: bloodshot.V3, b: bloodshot.V3, r0: f32, r1: f32, wander: f32) {
    let d = b.sub(a); let len = d.length(); if len < 0.001 { return }
    let z = d.mul(1.0 / len)
    let hint = if absf(z.y) > 0.9 { v(1.0, 0.0, 0.0) } else { v(0.0, 1.0, 0.0) }
    let x = z.cross(hint).unit(); let y = z.cross(x).unit()
    let n = maxf(3.0, minf(60.0, len / maxf(0.12, r0 * 0.9))).to_u64(); let sd = 16u64
    let s = k.m[i].positions.len(); let seed = k.r() * 91.0; let t = uvs(i); let tu = k.r() * 3.0
    for j in 0..n + 1 {
        let u = j.to_f32() / n.to_f32(); let rr = mixf(r0, r1, u)
        let wx = wander * NZ.fbm3(seed, u * len * 0.5, 3.0, 2u32) * u; let wy = wander * NZ.fbm3(seed + 9.0, u * len * 0.5, 7.0, 2u32) * u
        for q in 0..sd + 1 {
            let g = 2.0 * PI * (q % sd).to_f32() / sd.to_f32()
            let w = NZ.fbm3(seed + cosf(g) * 1.6, u * len * 1.1, sinf(g) * 1.6, 3u32)
            let n0 = x.mul(cosf(g)).add(y.mul(sinf(g)))
            let r = rr * (1.0 + 0.16 * w)
            k.m[i].vertex(a.add(z.mul(u * len)).add(x.mul(wx)).add(y.mul(wy)).add(n0.mul(r)), n0, (q.to_f32() / sd.to_f32() * maxf(1.0, std.f32.round(2.0 * PI * r0 * t)) + tu), u * len * t)
        }
    }
    let w1 = sd + 1
    for j in 0..n { for q in 0..sd {
        let o = s + j * w1 + q
        k.m[i].triangle(o, o + w1 + 1, o + 1); k.m[i].triangle(o, o + w1, o + w1 + 1)
    } }
    let base = k.m[i].positions.len(); let u1 = wander
    let top = s + n * w1
    let ctr = v(0.0, 0.0, 0.0)
    for q in 0..sd { ctr = ctr.add(k.m[i].positions[top + q].mul(1.0 / sd.to_f32())) }
    k.m[i].vertex(ctr.add(z.mul(r1 * 0.18)), z, 0.1 + u1 * 0.0, 0.1)
    for q in 0..sd + 1 { let p = k.m[i].positions[top + q]; k.m[i].vertex(p, z, 0.1 + 0.02 * q.to_f32(), 0.12) }
    for q in 0..sd { k.m[i].triangle(base, base + 2 + q, base + 1 + q) }
    k.done(i, s)
}
/// A leaf-thin blade from p along a bending path. bend is how far the tip falls over.
priv fn Kit.blade(mut k: Kit, i: u64, p: bloodshot.V3, dir: bloodshot.V3, len: f32, wid: f32, bend: f32, face: f32) {
    let s = k.m[i].positions.len(); let n = 7u64
    let side = v(cosf(face), 0.0, sinf(face)); let d = dir.unit(); let fall = v(d.x * 2.0 + 0.001, 0.0, d.z).unit()
    let nn = v(0.0 - sinf(face) * 0.7, 0.15, cosf(face)).unit()
    let nf = if nn.z < 0.0 { nn.mul(-1.0) } else { nn }
    let q = p
    for j in 0..n + 1 {
        let u = j.to_f32() / n.to_f32()
        let w = wid * (if u < 0.25 { 0.55 + 1.8 * u } else { 1.0 - sst(0.25, 1.0, u) * 0.94 })
        let dd = d.add(fall.mul(bend * u * u * 1.6)).sub(v(0.0, bend * u * u * 0.9, 0.0)).unit()
        k.m[i].vertex(q.sub(side.mul(w)), nf.sub(side.mul(0.35)).unit(), 0.0, u)
        k.m[i].vertex(q.add(side.mul(w)), nf.add(side.mul(0.35)).unit(), 1.0, u)
        q = q.add(dd.mul(len / n.to_f32()))
    }
    for j in 0..n { let o = s + j * 2; k.m[i].triangle(o, o + 1, o + 3); k.m[i].triangle(o, o + 3, o + 2) }
    k.done(i, s)
}
/// One reed: stem, two or three leaves and a plume that leans with the wind.
priv fn Kit.reed(mut k: Kit, x: f32, y: f32, z: f32, h: f32, lean: f32, base: bloodshot.V3, plume: bloodshot.V3) {
    let l = lean + k.rr(-0.10, 0.10); let zz = k.rr(-0.08, 0.08)
    let a = v(x, y, z); let m1 = v(x + l * h * 0.30, y + h * 0.55, z + zz); let b = v(x + l * h, y + h * 0.985, z + zz * 2.0)
    k.shade(base, 0.35)
    let r = k.rr(0.006, 0.010)
    k.ln(REED, a, m1, r); k.ln(REED, m1, b, r * 0.7)
    let nl = 2 + (k.r() * 3.0).to_u64()
    for j in 0..nl {
        let u = k.rr(0.18, 0.80); let p = if u < 0.55 { a.lerp(m1, u / 0.55) } else { m1.lerp(b, (u - 0.55) / 0.45) }
        let sd = if k.r() < 0.35 { -1.0f32 } else { 1.0f32 }
        k.shade(base, 0.45)
        k.blade(REED, p, v(sd * k.rr(0.35, 0.8) + l, 1.0, k.rr(-0.3, 0.3)), k.rr(0.35, 0.75), k.rr(0.010, 0.019), k.rr(0.5, 1.7), k.rr(-0.9, 0.9))
        if j > 9 { return }
    }
    let np = 15u64; let L = k.rr(0.20, 0.34)
    for j in 0..np {
        let u = j.to_f32() / np.to_f32()
        k.shade(plume, 0.35)
        let p = b.add(v(l * L * u, L * u * 0.92, 0.0))
        k.blade(REED, p, v(0.55 + l + k.rr(-0.55, 0.45), 1.0 - 0.3 * u, k.rr(-0.5, 0.5)), L * k.rr(0.30, 0.62) * (1.15 - 0.6 * u), 0.012 * (1.25 - 0.6 * u), k.rr(0.7, 1.9), k.rr(-0.7, 0.7))
    }
}
/// A bed of reeds between x0 and x1, thinning to the ends.
priv fn Kit.bed(mut k: Kit, x0: f32, x1: f32, y: f32, z0: f32, z1: f32, n: u64, h0: f32, h1: f32, lean: f32, base: bloodshot.V3, plume: bloodshot.V3) {
    for i in 0..n {
        let u = k.r(); let x = mixf(x0, x1, u); let z = mixf(z0, z1, k.r())
        let e = sst(0.0, 0.18, u) * sst(0.0, 0.18, 1.0 - u)
        let clump = 0.72 + 0.45 * NZ.fbm3(x * 0.8, z * 0.5, 4.0, 2u32)
        let h = mixf(h0, h1, k.r()) * mixf(0.42, 1.0, e) * clump
        if k.r() > 0.35 + 0.65 * e { continue }
        k.reed(x, y, z, h, lean, base, plume)
        if i > 9000 { return }
    }
}
/// Bare winter branches. depth counts down, twigs end in a haze of fine whips.
priv fn Kit.branch(mut k: Kit, i: u64, p: bloodshot.V3, d: bloodshot.V3, len: f32, r: f32, depth: u64, lift: f32, spread: f32) {
    let n = 5u64; let q = p; let dir = d.unit(); let rr = r
    for j in 0..n {
        let kx = k.rr(-1.0, 1.0); let ky = k.rr(-1.0, 1.0); let kz = k.rr(-1.0, 1.0)
        dir = dir.add(v(kx * 0.20, ky * 0.14 + lift * 0.12, kz * 0.20)).unit()
        let e = q.add(dir.mul(len / n.to_f32())); let r2 = maxf(0.006, rr * 0.86)
        let s = k.m[i].positions.len()
        k.m[i].push_tube(q, e, bloodshot.TubeOptions { r0: rr, r1: r2, segments: if rr > 0.05 { 10 } else { 5 }, cap: rr > 0.05 }); k.done(i, s)
        q = e; rr = r2
        if depth > 0 && j > 0 {
            let kids = if depth > 2 { 1u64 } else { 2u64 }
            for _c in 0..kids {
                let a = v(k.rr(-1.0, 1.0), k.rr(-0.25, 0.9), k.rr(-1.0, 1.0)).unit()
                let nd = dir.add(a.mul(spread)).unit()
                k.branch(i, q, nd, len * k.rr(0.46, 0.72), rr * k.rr(0.50, 0.68), depth - 1, lift, spread)
            }
        }
    }
}
/// Window: dark frame, four panes, optional light behind.
priv fn Kit.win(mut k: Kit, lit: bool, frame: bloodshot.V3, x: f32, y: f32, z: f32, w: f32, h: f32) {
    if lit { k.ink(1.0, 0.56, 0.20) } else { k.ink(0.030, 0.040, 0.055) }
    k.bx(if lit { GLOW } else { GLASS }, x - w * 0.5, y, z - 0.10, x + w * 0.5, y + h, z - 0.05)
    k.c = frame; let f = minf(w, h) * 0.07
    k.bb(PAINT, x - w * 0.5 - f, y - f, z - 0.1, x - w * 0.5, y + h + f, z + 0.03, 0.006); k.bb(PAINT, x + w * 0.5, y - f, z - 0.1, x + w * 0.5 + f, y + h + f, z + 0.03, 0.006)
    k.bb(PAINT, x - w * 0.5 - f, y + h, z - 0.1, x + w * 0.5 + f, y + h + f, z + 0.035, 0.006); k.bb(PAINT, x - w * 0.5 - f * 1.6, y - f * 1.4, z - 0.1, x + w * 0.5 + f * 1.6, y, z + 0.07, 0.006)
    k.bx(PAINT, x - f * 0.3, y, z - 0.06, x + f * 0.3, y + h, z); k.bx(PAINT, x - w * 0.5, y + h * 0.5 - f * 0.3, z - 0.06, x + w * 0.5, y + h * 0.5 + f * 0.3, z)
}
/// A storm lantern hanging from its ring at (x, y, z).
priv fn Kit.lantern(mut k: Kit, x: f32, y: f32, z: f32, s: f32) {
    k.ink(0.045, 0.040, 0.036)
    k.ring(METAL, x, y - 0.05 * s, z, 0.05 * s, 0.008 * s)
    k.turn(METAL, [pf(0.0, 0.0), pf(0.03 * s, -0.01 * s), pf(0.05 * s, -0.07 * s), pf(0.12 * s, -0.12 * s), pf(0.12 * s, -0.14 * s), pf(0.0, -0.14 * s)], x, y - 0.09 * s, z, 20u32)
    k.turn(METAL, [pf(0.0, 0.0), pf(0.13 * s, 0.0), pf(0.13 * s, -0.04 * s), pf(0.10 * s, -0.09 * s), pf(0.0, -0.09 * s)], x, y - 0.48 * s, z, 20u32)
    for q in 0..4 { let a = PI * 0.5 * q.to_f32() + 0.5; k.ln(METAL, v(x + 0.115 * s * cosf(a), y - 0.22 * s, z + 0.115 * s * sinf(a)), v(x + 0.12 * s * cosf(a), y - 0.49 * s, z + 0.12 * s * sinf(a)), 0.007 * s) }
    k.ink(1.0, 0.62, 0.24)
    k.turn(GLOW, [pf(0.0, 0.0), pf(0.075 * s, 0.0), pf(0.10 * s, -0.10 * s), pf(0.085 * s, -0.22 * s), pf(0.06 * s, -0.25 * s), pf(0.0, -0.25 * s)], x, y - 0.23 * s, z, 20u32)
}
/// Gable roof in slates, shingles or thatch: ridge along X from x0 to x1, eaves at ye, ridge at yr, depth from zc.
priv fn Kit.roof(mut k: Kit, i: u64, x0: f32, x1: f32, ye: f32, yr: f32, zc: f32, half: f32, thick: f32) {
    let s = k.m[i].positions.len(); let t = uvs(i); let nx = 40u64; let ny = 14u64
    let nn = v(0.0, half, yr - ye).unit(); let sl = std.f32.hypot(half, yr - ye)
    for j in 0..ny + 1 { for q in 0..nx + 1 {
        let u = q.to_f32() / nx.to_f32(); let w = j.to_f32() / ny.to_f32()
        let b = thick * 0.35 * NZ.fbm3(u * (x1 - x0) * 0.7, w * 2.0, 5.0, 3u32) - 0.05 * sinf(u * PI) * w * minf(1.0, (x1 - x0) * 0.2)
        let p = v(mixf(x0, x1, u), mixf(ye, yr, w), zc + half * (1.0 - w)).add(nn.mul(b + thick)).add(v(0.0, if j == 0 { 0.05 * NZ.fbm3(u * 31.0, 2.0, 1.0, 2u32) } else { 0.0 }, 0.0))
        k.m[i].vertex(p, nn, mixf(x0, x1, u) * t, w * sl * t)
    } }
    let w1 = nx + 1
    for j in 0..ny { for q in 0..nx { let o = s + j * w1 + q; k.m[i].triangle(o, o + 1, o + w1 + 1); k.m[i].triangle(o, o + w1 + 1, o + w1) } }
    k.done(i, s)
    k.bb(i, x0, ye - thick * 0.4, zc + half - 0.06, x1, ye + thick, zc + half + 0.02, 0.02)
}
