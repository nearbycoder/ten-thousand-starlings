using System;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;
namespace Starlings
{
    /// Every effect is a brush mark. All marks of one canvas live in one mesh and one draw call. Colours are LINEAR and may be over 1.
    /// Blending is premultiplied: Add = 0 is paint, Add = 1 is light, anything between is both.
    public sealed class FxCanvas
    {
        [StructLayout(LayoutKind.Sequential)]
        struct V { public float x, y, z, r, g, b, a, u, v, gone, add, ax, ay, lit, seed; }

        public readonly int MaxQuads; public int Count { get; private set; } public int Budget;
        readonly V[] v; readonly Mesh mesh; readonly GameObject go; readonly VertexAttributeDescriptor[] layout;
        public static readonly Vector4[] Cell = BuildCells();       // u0, v0 (bottom), u1, v1 (top)
        public const int Long = 0, Fat = 8, Dab = 16, Midge = 22, Leaf = 24, Down = 27, Berries = 29, Berry = 30, Glint = 31, Star8 = 32, Moth = 33, Pool = 35, Feather = 36, Mist = 37, FarBird = 39, Flame = 41, Spark = 42, Splat = 43, SoftStar = 44, Snow = 45, Chirp = 46, Solid = 47;

        // state for the next marks
        public float Add, Lit = 1f, Gone;

        static Vector4[] BuildCells()
        {
            var c = new Vector4[48]; const float U = 1f / 16f, p = 0.0012f;
            Vector4 R(float x, float y, float w, float h) => new Vector4(x * U + p, 1f - (y + h) * U + p, (x + w) * U - p, 1f - y * U - p);
            for (int i = 0; i < 8; i++) c[i] = R((i % 2) * 8, i / 2, 8, 1);
            for (int i = 0; i < 8; i++) c[8 + i] = R((i % 4) * 4, 4 + (i / 4) * 2, 4, 2);
            for (int i = 0; i < 32; i++) c[16 + i] = R((i % 8) * 2, 8 + (i / 8) * 2, 2, 2);
            return c;
        }

        public FxCanvas(string name, Transform parent, Material mat, int maxQuads, int layer)
        {
            MaxQuads = Budget = Mathf.Min(maxQuads, 16000); v = new V[MaxQuads * 4];
            layout = new[] { new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.Float32, 4),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.Float32, 4) };
            mesh = new Mesh { name = name, hideFlags = HideFlags.DontSave }; mesh.MarkDynamic(); mesh.SetVertexBufferParams(v.Length, layout); mesh.SetIndexBufferParams(MaxQuads * 6, IndexFormat.UInt16);
            var ix = new ushort[MaxQuads * 6];
            for (int i = 0, k = 0; i < MaxQuads; i++) { int b = i * 4; ix[k++] = (ushort)b; ix[k++] = (ushort)(b + 1); ix[k++] = (ushort)(b + 2); ix[k++] = (ushort)b; ix[k++] = (ushort)(b + 2); ix[k++] = (ushort)(b + 3); }
            mesh.SetIndexBufferData(ix, 0, 0, ix.Length, Flags); mesh.subMeshCount = 1; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f);
            go = new GameObject(name) { layer = layer }; go.transform.SetParent(parent, false); go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>(); mr.sharedMaterial = mat; mr.shadowCastingMode = ShadowCastingMode.Off; mr.receiveShadows = false; mr.lightProbeUsage = LightProbeUsage.Off; mr.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        const MeshUpdateFlags Flags = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers | MeshUpdateFlags.DontResetBoneBounds;

        public void Begin() { Count = 0; Add = 0; Lit = 1; Gone = 0; }
        public void End()
        {
            if (Count > 0) mesh.SetVertexBufferData(v, 0, 0, Count * 4, 0, Flags);
            mesh.SetSubMesh(0, new SubMeshDescriptor(0, Count * 6) { bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f), firstVertex = 0, vertexCount = Count * 4 }, Flags);
            if (go.activeSelf != Count > 0) go.SetActive(Count > 0);
        }
        public void Kill() { if (mesh) UnityEngine.Object.Destroy(mesh); }

        /// One mark. (dx,dy) is the half length vector along the pull of the brush, w the half width across it.
        public void Mark(float x, float y, float z, float dx, float dy, float w, int cell, in Color c, float gone = 0f)
        {
            if (Count >= Budget || c.a <= 0.002f) return;
            float l = Mathf.Sqrt(dx * dx + dy * dy); if (l < 1e-5f) return; float ax = dx / l, ay = dy / l, px = -ay * w, py = ax * w;
            var q = Cell[cell]; int i = Count++ * 4;
            Put(i, x - dx - px, y - dy - py, z, c, q.x, q.y, gone, ax, ay); Put(i + 1, x - dx + px, y - dy + py, z, c, q.x, q.w, gone, ax, ay);
            Put(i + 2, x + dx + px, y + dy + py, z, c, q.z, q.w, gone, ax, ay); Put(i + 3, x + dx - px, y + dy - py, z, c, q.z, q.y, gone, ax, ay);
        }
        /// An upright little picture (leaf, down, midge, glint), turned by rot radians.
        public void Pic(float x, float y, float z, float size, float rot, int cell, in Color c, float gone = 0f, float squashX = 1f)
        {
            if (Count >= Budget || c.a <= 0.002f) return;
            float cs = Mathf.Cos(rot), sn = Mathf.Sin(rot), dx = cs * size * squashX, dy = sn * size * squashX, px = -sn * size, py = cs * size;
            var q = Cell[cell]; int i = Count++ * 4;
            Put(i, x - dx - px, y - dy - py, z, c, q.x, q.y, gone, cs, sn); Put(i + 1, x - dx + px, y - dy + py, z, c, q.x, q.w, gone, cs, sn);
            Put(i + 2, x + dx + px, y + dy + py, z, c, q.z, q.w, gone, cs, sn); Put(i + 3, x + dx - px, y + dy - py, z, c, q.z, q.y, gone, cs, sn);
        }
        void Put(int i, float x, float y, float z, in Color c, float tu, float tv, float gone, float ax, float ay)
        {
            ref V p = ref v[i]; p.x = x; p.y = y; p.z = z; p.r = c.r; p.g = c.g; p.b = c.b; p.a = c.a; p.u = tu; p.v = tv; p.gone = gone + Gone; p.add = Add; p.ax = ax; p.ay = ay; p.lit = Lit; p.seed = 0;
        }

        // ---- ribbons: one long pull of the brush along a path -------------------------------------------------------------
        const int MaxP = 96; readonly float[] rx = new float[MaxP], ry = new float[MaxP], rz = new float[MaxP], rw = new float[MaxP], ra = new float[MaxP]; int rn;
        public void Path() { rn = 0; }
        public void To(float x, float y, float z, float w, float a = 1f) { if (rn >= MaxP) return; rx[rn] = x; ry[rn] = y; rz[rn] = z; rw[rn] = w; ra[rn] = a; rn++; }
        /// Lay the path down. u0..u1 is the part of the stroke picture used, so a path can be drawn on, or run on, by moving them.
        public void Pull(int cell, in Color c, float gone = 0f, float u0 = 0f, float u1 = 1f, float thin = 1f, float beside = 0f)
        {
            if (rn < 2 || c.a <= 0.002f) return; var q = Cell[cell]; float pnx = 0, pny = 0, pcx = 0, pcy = 0; bool have = false;
            for (int i = 0; i < rn; i++)
            {
                int a = Mathf.Max(0, i - 1), b = Mathf.Min(rn - 1, i + 1); float tx = rx[b] - rx[a], ty = ry[b] - ry[a], l = Mathf.Sqrt(tx * tx + ty * ty); if (l > 1e-5f) { tx /= l; ty /= l; } else { tx = 1; ty = 0; }
                float nx = -ty * rw[i] * thin, ny = tx * rw[i] * thin, sx = -ty * rw[i] * beside, sy = tx * rw[i] * beside, cx = rx[i] + sx, cy = ry[i] + sy;
                if (have && Count < Budget)
                {
                    int k = Count++ * 4, o = i - 1; float ua = Mathf.Lerp(q.x, q.z, Mathf.Lerp(u0, u1, o / (rn - 1f))), ub = Mathf.Lerp(q.x, q.z, Mathf.Lerp(u0, u1, i / (rn - 1f)));
                    Color ca = c, cb = c; ca.a *= ra[o]; cb.a *= ra[i];
                    Put(k, pcx - pnx, pcy - pny, rz[o], ca, ua, q.y, gone, tx, ty); Put(k + 1, pcx + pnx, pcy + pny, rz[o], ca, ua, q.w, gone, tx, ty);
                    Put(k + 2, cx + nx, cy + ny, rz[i], cb, ub, q.w, gone, tx, ty); Put(k + 3, cx - nx, cy - ny, rz[i], cb, ub, q.y, gone, tx, ty);
                }
                pnx = nx; pny = ny; pcx = cx; pcy = cy; have = true;
            }
        }
        /// A ring pulled in one go by hand: a wet start, a dry end, never quite round and never quite closed. chirp > 0 makes its edge sing like a sound wave.
        public void Ring(float x, float y, float z, float r, float w, float start, float arc, int cell, in Color c, float gone = 0f, float chirp = 0f, float waves = 9f, float squash = 1f)
        {
            int n = Mathf.Clamp((int)(22 + r * 3), 22, 64); if (chirp > 0) n = MaxP - 1; Path(); float full = Mathf.Clamp01(Mathf.Abs(arc) / 6.28f), k = .045f * full;
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n, a = start + arc * t, rr = r * (1 + k * (t - .5f) * 1.4f + .022f * Mathf.Sin(a * 2 + cell) + .014f * Mathf.Sin(a * 3 + cell * 2.3f)); if (chirp > 0) rr += chirp * Mathf.Sin(t * waves * 6.2832f) * Mathf.Sin(t * 3.1416f);
                To(x + Mathf.Cos(a) * rr, y + Mathf.Sin(a) * rr * squash, z, w * (1.15f - .75f * t) * (.62f + .38f * Mathf.Sin(t * 7f + cell)) * Mathf.Min(1, .25f + t * 9));
            }
            Pull(cell, c, gone);
        }
        /// A ring of separate touches of the brush, each laid along the edge. Softer than Ring, for large quiet things.
        public void Dabbed(float x, float y, float z, float r, float w, float seed, int n, in Color c, float gone, float squash = 1f)
        {
            for (int i = 0; i < n; i++)
            {
                float h = Fx.H(i, (int)(seed * 997)), h2 = Fx.H((int)(seed * 811), i), a = (i + .7f * h) * 6.2832f / n + seed * 6.28f, rr = r * (1 + (h2 - .5f) * .16f), l = r * 3.1416f / n * (1.1f + 1.5f * h), t = a + 1.5708f + (h - .5f) * .22f;
                Mark(x + Mathf.Cos(a) * rr, y + Mathf.Sin(a) * rr * squash, z + h * .4f, Mathf.Cos(t) * l, Mathf.Sin(t) * l * squash, w * (.35f + .75f * h2), i * 5 & 7, c.FxA(.45f + .55f * h2), Mathf.Clamp01(gone * (.8f + .5f * h)));
            }
        }
    }

    static class Fx
    {
        public static Color Lin(float r, float g, float b, float a = 1f, float k = 1f) { var c = new Color(r, g, b, 1f).linear; return new Color(c.r * k, c.g * k, c.b * k, a); }
        public static Color FxA(this Color c, float a) { c.a *= a; return c; }
        public static Color FxK(this Color c, float k) { c.r *= k; c.g *= k; c.b *= k; return c; }
        public static float H(int i) { uint x = (uint)i * 2654435761u; x ^= x >> 15; x *= 2246822519u; x ^= x >> 13; x *= 3266489917u; x ^= x >> 16; return (x & 0xFFFFFF) / 16777216f; }
        public static float H(int i, int j) => H(i * 7919 + j * 104729 + 13);
        public static float S(float a, float b, float x) { float t = Mathf.Clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }
        public static float Out(float t) { t = 1 - Mathf.Clamp01(t); return 1 - t * t * t; }
        public static float Hump(float t) => Mathf.Sin(Mathf.Clamp01(t) * 3.14159f);
    }
}
