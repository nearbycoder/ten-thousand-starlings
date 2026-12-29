using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;

namespace Starlings
{
    /// Bird shapes: sculpted ones from Resources/Birds (made by tools/birdmesh.py from the bloodshot GLBs), with drawn-in-code birds as the fallback.
    public sealed partial class FlockView
    {
        // How the starling mesh is bent into each kind when it has no mesh of its own, and how it flies.
        // x size against a starling, y wing chord, z extra sweep of the hand, w tail length
        public static readonly Vector4[] KindShape =
        {
            new Vector4(1.00f, 1.00f, 0.00f, 1.00f), // Starling
            new Vector4(0.98f, 1.05f, 0.02f, 1.05f), // Waxwing
            new Vector4(1.12f, 0.62f, 0.16f, 0.85f), // Swift
            new Vector4(1.00f, 0.80f, 0.11f, 1.75f), // Swallow
            new Vector4(0.80f, 1.12f, 0.02f, 1.10f), // Goldfinch
            new Vector4(1.55f, 1.35f,-0.03f, 0.95f), // Lapwing
            new Vector4(0.98f, 0.86f, 0.07f, 0.85f), // Dunlin
            new Vector4(1.50f, 1.22f,-0.01f, 1.10f), // Jackdaw
            new Vector4(1.90f, 0.72f, 0.08f, 0.85f), // Gull
            new Vector4(2.20f, 0.92f, 0.03f, 0.80f), // Goose
            new Vector4(1.80f, 1.45f,-0.03f, 0.75f), // Owl
            new Vector4(1.00f, 1.00f, 0.00f, 1.00f), // Rose
            new Vector4(1.06f, 1.00f, 0.00f, 1.00f), // White
        };
        // x tail fork, y flap size (radians each way), z how much the hand folds on the way up, w body fatness
        public static readonly Vector4[] KindShape2 =
        {
            new Vector4(0.00f, 0.78f, 1.00f, 1.00f), new Vector4(0.00f, 0.80f, 1.00f, 1.12f), new Vector4(0.25f, 0.62f, 0.25f, 0.90f),
            new Vector4(0.95f, 0.72f, 0.60f, 0.90f), new Vector4(0.22f, 0.90f, 1.20f, 1.08f), new Vector4(0.00f, 0.95f, 0.80f, 1.05f),
            new Vector4(0.00f, 0.70f, 0.55f, 1.05f), new Vector4(0.00f, 0.78f, 0.70f, 1.02f), new Vector4(0.00f, 0.52f, 0.45f, 0.95f),
            new Vector4(0.00f, 0.55f, 0.35f, 1.15f), new Vector4(0.00f, 0.70f, 0.60f, 1.35f), new Vector4(0.00f, 0.78f, 1.00f, 1.00f), new Vector4(0.00f, 0.78f, 1.00f, 1.00f),
        };
        // wingbeats per starling wingbeat
        static readonly float[] KindBeat = { 1f, 1f, 1.35f, 0.8f, 1.15f, 0.42f, 1.1f, 0.6f, 0.36f, 0.42f, 0.34f, 1f, 1f };

        sealed class Chunk { public Mesh Mesh; public int PerChunk; public Material Mat; public Vector4 Head = new Vector4(0.12f, 0.70f, 0.84f, 0); }
        readonly Chunk[] chunks = new Chunk[KindCount * Lods];      // sculpted, may be empty
        readonly Chunk[] drawn = new Chunk[Lods];                   // drawn in code, always there
        Mesh smearMesh; const int SmearPerChunk = 2048;
        readonly List<UnityEngine.Object> made = new List<UnityEngine.Object>();
        static readonly int[] PerLod = { 8, 128, 512, 64 };

        void BuildMeshes()
        {
            for (int l = 0; l < Lods; l++) drawn[l] = Merge(l == 3 ? Geo.Perched() : Geo.Flying(l), PerLod[l], "bird drawn l" + l);
            string[] suffix = { "_l0", "_l1", "_l2", "_perch" };
            for (int k = 0; k < KindCount; k++)
                for (int l = 0; l < Lods; l++)
                {
                    string name = ((BirdKind)k).ToString().ToLowerInvariant() + suffix[l];
                    var bytes = Resources.Load<TextAsset>("Birds/" + name);
                    if (bytes == null) continue;
                    var g = Geo.Read(bytes.bytes); if (g == null) continue;
                    var c = Merge(g, Mathf.Clamp(60000 / Mathf.Max(1, g.P.Count), 1, PerLod[l]), "bird " + name);
                    var col = Resources.Load<Texture2D>("Birds/" + name + "_col");
                    if (matBird != null)
                    {
                        var m = new Material(matBird) { hideFlags = HideFlags.DontSave, name = "Bird " + name }; made.Add(m);
                        m.SetFloat("_BirdCull", (float)CullMode.Back);                      // sculpted birds are closed, drawn ones are sheets
                        if (col != null) { m.SetTexture("_BirdCol", col); m.SetFloat("_BirdHasTex", 1); }
                        if (g.C != null) m.SetFloat("_BirdHasTex", 2);
                        var ext = Resources.Load<Texture2D>("Birds/" + name + "_ext"); if (ext != null) { m.SetTexture("_BirdExt", ext); m.SetFloat("_BirdHasExt", 1); }
                        var nrm = Resources.Load<Texture2D>("Birds/" + name + "_nrm"); if (nrm != null) { m.SetTexture("_BirdNrm", nrm); m.SetFloat("_BirdHasNrm", 1); }
                        var orm = Resources.Load<Texture2D>("Birds/" + name + "_orm"); if (orm != null) { m.SetTexture("_BirdOrm", orm); m.SetFloat("_BirdHasOrm", 1); }
                        c.Mat = m;
                    }
                    if (l == 3) c.Head = g.Neck();
                    chunks[k * Lods + l] = c;
                    Resources.UnloadAsset(bytes);
                }
            BuildSmear();
        }

        /// The best mesh there is: this kind's own, or the starling bent to match (morph).
        Chunk MeshFor(int kind, int lod, out bool morph)
        {
            morph = false; var c = chunks[kind * Lods + lod]; if (c != null) return c;
            morph = true; if (lod != 0 || kind == 0) { c = chunks[lod]; if (c != null) return c; }
            return drawn[lod];
        }

        void DestroyMeshes() { foreach (var o in made) if (o) Destroy(o); made.Clear(); }

        Chunk Merge(Geo g, int per, string name)
        {
            int nv = g.P.Count, ni = g.T.Count;
            var p = new Vector3[nv * per]; var n = new Vector3[nv * per]; var u = new Vector2[nv * per]; var s = new Vector2[nv * per]; var t = new int[ni * per]; var c = g.C != null ? new Color[nv * per] : null;
            for (int b = 0; b < per; b++)
            {
                for (int i = 0; i < nv; i++) { int o = b * nv + i; p[o] = g.P[i]; n[o] = g.N[i]; u[o] = g.U[i]; s[o] = new Vector2(b, g.Part[i]); if (c != null) c[o] = g.C[i]; }
                for (int i = 0; i < ni; i++) t[b * ni + i] = b * nv + g.T[i];
            }
            var m = new Mesh { name = name, hideFlags = HideFlags.DontSave, indexFormat = nv * per > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            m.SetVertices(p); m.SetNormals(n); m.SetUVs(0, u); m.SetUVs(1, s); if (c != null) m.SetColors(c); m.SetTriangles(t, 0, false);
            m.bounds = Everywhere; m.UploadMeshData(true); made.Add(m);
            return new Chunk { Mesh = m, PerChunk = per };
        }

        void BuildSmear()
        {   // one tapering brush stroke behind each bird
            var p = new Vector3[SmearPerChunk * 4]; var s = new Vector2[SmearPerChunk * 4]; var t = new int[SmearPerChunk * 6];
            for (int b = 0; b < SmearPerChunk; b++)
            {
                int o = b * 4, q = b * 6;
                p[o] = new Vector3(-1, 0, 0); p[o + 1] = new Vector3(1, 0, 0); p[o + 2] = new Vector3(-1, 1, 0); p[o + 3] = new Vector3(1, 1, 0);
                for (int i = 0; i < 4; i++) s[o + i] = new Vector2(b, 0);
                t[q] = o; t[q + 1] = o + 2; t[q + 2] = o + 1; t[q + 3] = o + 1; t[q + 4] = o + 2; t[q + 5] = o + 3;
            }
            smearMesh = new Mesh { name = "bird smears", hideFlags = HideFlags.DontSave };
            smearMesh.SetVertices(p); smearMesh.SetUVs(1, s); smearMesh.SetTriangles(t, 0, false); smearMesh.bounds = Everywhere; smearMesh.UploadMeshData(true); made.Add(smearMesh);
        }

        // ---------------------------------------------------------------------------------------------------------------------
        /// A bird as plain lists. Nose +Z, wings along X, up +Y, span 1 (flying) or feet at 0 and height 1 (perched). Part: 0 body, 1 wing, 2 tail, 3 bill, 4 legs, 5 folded wing.
        sealed class Geo
        {
            public readonly List<Vector3> P = new List<Vector3>(), N = new List<Vector3>(); public readonly List<Vector2> U = new List<Vector2>();
            public readonly List<float> Part = new List<float>(); public readonly List<int> T = new List<int>(); public List<Color> C;

            int V(float x, float y, float z, float u, float v, float part) { P.Add(new Vector3(x, y, z)); N.Add(Vector3.zero); U.Add(new Vector2(u, v)); Part.Add(part); return P.Count - 1; }
            void Tri(int a, int b, int c) { T.Add(a); T.Add(b); T.Add(c); }

            // Half wing outline of a starling: x out from the middle, then where the front and back edges are
            static readonly float[] Wx = { 0.030f, 0.080f, 0.130f, 0.185f, 0.235f, 0.300f, 0.370f, 0.430f, 0.475f, 0.500f };
            static readonly float[] Wf = { 0.078f, 0.092f, 0.108f, 0.120f, 0.112f, 0.080f, 0.036f,-0.010f,-0.052f,-0.089f };
            static readonly float[] Wb = {-0.110f,-0.124f,-0.120f,-0.113f,-0.112f,-0.116f,-0.118f,-0.116f,-0.106f,-0.094f };
            static float At(float[] ys, float x)
            {
                for (int i = 1; i < Wx.Length; i++) if (x <= Wx[i]) { float t = (x - Wx[i - 1]) / (Wx[i] - Wx[i - 1]); return Mathf.Lerp(ys[i - 1], ys[i], t); }
                return ys[ys.Length - 1];
            }

            void Wing(int side, float[] xs, int ny, bool feathers)
            {
                int nx = xs.Length, start = P.Count;
                for (int i = 0; i < nx; i++)
                {
                    float x = xs[i], f = At(Wf, x), b = At(Wb, x);
                    if (feathers && i > 0 && i < nx - 1 && x > 0.06f)
                    {   // each quill ends in its own rounded tip
                        float q = x < 0.2f ? x * 46f : x * 34f; q -= Mathf.Floor(q); b += (x < 0.2f ? 0.003f : 0.007f) * Mathf.Abs(q * 2 - 1) * Mathf.Abs(q * 2 - 1);
                    }
                    for (int j = 0; j <= ny; j++)
                    {
                        float t = j / (float)ny, z = Mathf.Lerp(f, b, t);
                        float y = 0.016f * Mathf.Sin(Mathf.PI * Mathf.Min(1f, t * 1.25f)) * (1.2f - x * 1.8f) + 0.006f * (1 - t);
                        V(side * x, y, z, x * 2f, t, 1);
                    }
                }
                for (int i = 0; i < nx - 1; i++)
                    for (int j = 0; j < ny; j++)
                    {
                        int a = start + i * (ny + 1) + j, c = a + ny + 1;
                        if (side > 0) { Tri(a, c, a + 1); Tri(a + 1, c, c + 1); } else { Tri(a, a + 1, c); Tri(a + 1, c + 1, c); }
                    }
            }

            /// Rings of ellipses along z (or along a curve in the zy plane)
            void Tube(float[] z, float[] y, float[] rx, float[] ry, int sides, Func<int, float> part, bool closeStart, bool closeEnd)
            {
                int start = P.Count, n = z.Length;
                for (int i = 0; i < n; i++)
                {
                    int a = Mathf.Max(0, i - 1), b = Mathf.Min(n - 1, i + 1); var dir = new Vector2(z[b] - z[a], y[b] - y[a]); dir = dir.sqrMagnitude < 1e-9f ? new Vector2(1, 0) : dir.normalized;
                    for (int s = 0; s < sides; s++)
                    {
                        float ang = s * Mathf.PI * 2f / sides, c = Mathf.Cos(ang), v = Mathf.Sin(ang);
                        V(c * rx[i], y[i] + v * ry[i] * dir.x, z[i] - v * ry[i] * dir.y, i / (float)(n - 1), s / (float)sides, part(i));
                    }
                }
                for (int i = 0; i < n - 1; i++)
                    for (int s = 0; s < sides; s++)
                    {
                        int a = start + i * sides + s, b = start + i * sides + (s + 1) % sides, c = a + sides, d = b + sides;
                        Tri(a, b, c); Tri(b, d, c);
                    }
                if (closeStart) for (int s = 1; s < sides - 1; s++) Tri(start, start + s + 1, start + s);
                if (closeEnd) { int e = start + (n - 1) * sides; for (int s = 1; s < sides - 1; s++) Tri(e, e + s, e + s + 1); }
            }

            void Tail(int nx, int ny)
            {
                int start = P.Count;
                for (int j = 0; j <= ny; j++)
                    for (int i = 0; i <= nx; i++)
                    {
                        float t = j / (float)ny, s = i / (float)nx * 2 - 1, w = Mathf.Lerp(0.030f, 0.050f, Mathf.Pow(t, 0.9f));
                        float z = Mathf.Lerp(-0.130f, -0.298f, t) + t * t * 0.004f * (1 - Mathf.Abs(s));
                        V(s * w, 0.004f - 0.006f * s * s * t, z, s * 0.5f + 0.5f, t, 2);
                    }
                for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { int a = start + j * (nx + 1) + i, c = a + nx + 1; Tri(a, a + 1, c); Tri(a + 1, c + 1, c); }
            }

            static float[] Even(float a, float b, int n) { var r = new float[n]; for (int i = 0; i < n; i++) r[i] = Mathf.Lerp(a, b, i / (float)(n - 1)); return r; }

            public static Geo Flying(int lod)
            {
                var g = new Geo();
                if (lod == 2)
                {   // about 34 triangles
                    float[] xs = { 0.03f, 0.185f, 0.34f, 0.5f };
                    g.Wing(1, xs, 1, false); g.Wing(-1, xs, 1, false);
                    g.Tube(new[] { -0.17f, -0.05f, 0.09f, 0.185f, 0.262f }, new[] { 0f, -0.004f, -0.004f, 0.006f, 0.000f }, new[] { 0.020f, 0.054f, 0.062f, 0.043f, 0.004f }, new[] { 0.018f, 0.047f, 0.054f, 0.040f, 0.004f }, 4, i => i == 4 ? 3 : 0, false, false);
                    g.Tail(1, 1);
                }
                else if (lod == 1)
                {
                    float[] xs = { 0.03f, 0.08f, 0.13f, 0.185f, 0.235f, 0.30f, 0.37f, 0.43f, 0.475f, 0.5f };
                    g.Wing(1, xs, 3, false); g.Wing(-1, xs, 3, false); Body(g, 8, false); g.Tail(2, 1);
                }
                else
                {
                    var xs = Even(0.03f, 0.5f, 72);
                    g.Wing(1, xs, 7, true); g.Wing(-1, xs, 7, true); Body(g, 18, true); g.Tail(12, 5);
                }
                g.Normals(); return g;
            }

            static void Body(Geo g, int sides, bool fine)
            {
                float[] z = { -0.185f, -0.150f, -0.100f, -0.040f, 0.030f, 0.085f, 0.130f, 0.165f, 0.195f, 0.215f, 0.228f, 0.250f, 0.278f };
                float[] y = { 0.002f, 0.000f, -0.003f, -0.006f, -0.008f, -0.006f, -0.001f, 0.005f, 0.006f, 0.004f, 0.001f, -0.001f, -0.004f };
                float[] rx = { 0.008f, 0.027f, 0.042f, 0.055f, 0.062f, 0.058f, 0.048f, 0.042f, 0.036f, 0.025f, 0.012f, 0.0068f, 0.0012f };
                float[] ry = { 0.006f, 0.022f, 0.035f, 0.047f, 0.054f, 0.052f, 0.044f, 0.039f, 0.034f, 0.024f, 0.012f, 0.0062f, 0.0012f };
                if (!fine)
                {
                    int[] keep = { 0, 2, 4, 5, 7, 8, 10, 12 }; float[] Pick(float[] a) { var r = new float[keep.Length]; for (int i = 0; i < r.Length; i++) r[i] = a[keep[i]]; return r; }
                    g.Tube(Pick(z), Pick(y), Pick(rx), Pick(ry), sides, i => i >= 6 ? 3 : 0, true, true); return;
                }
                g.Tube(z, y, rx, ry, sides, i => i >= 10 ? 3 : 0, true, true);
            }

            public static Geo Perched()
            {
                var g = new Geo();
                float[] z = { -0.215f, -0.150f, -0.050f, 0.030f, 0.075f, 0.100f, 0.125f, 0.165f, 0.205f, 0.235f, 0.300f, 0.400f };
                float[] y = { 0.250f, 0.330f, 0.420f, 0.520f, 0.640f, 0.750f, 0.840f, 0.890f, 0.885f, 0.865f, 0.850f, 0.825f };
                float[] rx = { 0.040f, 0.100f, 0.165f, 0.190f, 0.170f, 0.130f, 0.112f, 0.106f, 0.078f, 0.036f, 0.022f, 0.004f };
                float[] ry = { 0.030f, 0.095f, 0.160f, 0.190f, 0.175f, 0.135f, 0.112f, 0.104f, 0.076f, 0.036f, 0.022f, 0.004f };
                g.Tube(z, y, rx, ry, 10, i => i >= 9 ? 3 : 0, true, true);
                for (int s = -1; s <= 1; s += 2)
                {   // the folded wing lies along the flank and crosses the root of the tail
                    int o = g.P.Count; float[] wz = { 0.085f, 0.020f, -0.080f, -0.200f, -0.335f }, wy = { 0.660f, 0.560f, 0.430f, 0.300f, 0.180f }, ww = { 0.050f, 0.135f, 0.140f, 0.085f, 0.010f }, wx = { 0.150f, 0.196f, 0.182f, 0.115f, 0.040f };
                    for (int i = 0; i < 5; i++)
                    {
                        Vector2 d = new Vector2(-0.62f, 0.78f) * ww[i];
                        g.V(s * wx[i] * 0.80f, wy[i] + d.y, wz[i] + d.x, i / 4f, 0, 5); g.V(s * (wx[i] + 0.012f), wy[i], wz[i], i / 4f, 0.5f, 5); g.V(s * wx[i] * 0.86f, wy[i] - d.y, wz[i] - d.x, i / 4f, 1, 5);
                    }
                    for (int i = 0; i < 4; i++) for (int j = 0; j < 2; j++) { int a = o + i * 3 + j; if (s > 0) { g.Tri(a, a + 1, a + 3); g.Tri(a + 1, a + 4, a + 3); } else { g.Tri(a, a + 3, a + 1); g.Tri(a + 1, a + 3, a + 4); } }
                    g.Tube(new[] { 0.000f, 0.028f, -0.004f }, new[] { 0.360f, 0.170f, 0.012f }, new[] { 0.040f, 0.015f, 0.012f }, new[] { 0.040f, 0.015f, 0.012f }, 4, i => 4, false, false); Shift(g, 12, s * 0.065f);
                    g.Tube(new[] { -0.050f, 0.000f, 0.090f }, new[] { 0.008f, 0.014f, 0.006f }, new[] { 0.006f, 0.016f, 0.020f }, new[] { 0.006f, 0.010f, 0.004f }, 4, i => 4, false, false); Shift(g, 12, s * 0.065f);
                }
                int t0 = g.P.Count; g.V(-0.040f, 0.270f, -0.200f, 0, 0, 2); g.V(0.040f, 0.270f, -0.200f, 1, 0, 2); g.V(-0.055f, 0.085f, -0.400f, 0, 1, 2); g.V(0.055f, 0.085f, -0.400f, 1, 1, 2); g.Tri(t0, t0 + 1, t0 + 2); g.Tri(t0 + 1, t0 + 3, t0 + 2);
                g.Normals(); return g;
            }
            static void Shift(Geo g, int last, float dx) { for (int i = g.P.Count - last; i < g.P.Count; i++) g.P[i] += new Vector3(dx, 0, 0); }

            /// Where a sculpted perched bird turns its head: over the middle of the skull.
            public Vector4 Neck()
            {
                float top = 0; for (int i = 0; i < P.Count; i++) if (Part[i] < 0.5f) top = Mathf.Max(top, P[i].y);
                float sum = 0; int n = 0; for (int i = 0; i < P.Count; i++) if (Part[i] < 0.5f && P[i].y > top * 0.80f) { sum += P[i].z; n++; }
                return new Vector4(n > 0 ? sum / n : 0.12f, top * 0.68f, top * 0.86f, 0);
            }

            void Normals()
            {
                for (int i = 0; i < T.Count; i += 3) { int a = T[i], b = T[i + 1], c = T[i + 2]; var n = Vector3.Cross(P[b] - P[a], P[c] - P[a]); N[a] += n; N[b] += n; N[c] += n; }
                for (int i = 0; i < N.Count; i++) { var n = N[i]; if ((Part[i] == 1 || Part[i] == 2) && n.y < 0) n = -n; N[i] = n.sqrMagnitude < 1e-16f ? Vector3.up : n.normalized; }
            }

            /// "BRD2", vertex count, index count, then position 3f, normal 3f, uv 2f, part 1f, linear colour 3f (or -1) for each vertex, then the indices as ints. Little endian.
            public static Geo Read(byte[] d)
            {
                try
                {
                    if (d == null || d.Length < 12 || d[0] != 'B' || d[1] != 'R' || d[2] != 'D' || d[3] != '2') return null;
                    int nv = BitConverter.ToInt32(d, 4), ni = BitConverter.ToInt32(d, 8), o = 12; if (nv <= 0 || ni <= 0 || d.Length < 12 + nv * 48 + ni * 4) return null;
                    var g = new Geo(); float F() { float v = BitConverter.ToSingle(d, o); o += 4; return v; }
                    for (int i = 0; i < nv; i++) { g.P.Add(new Vector3(F(), F(), F())); g.N.Add(new Vector3(F(), F(), F())); g.U.Add(new Vector2(F(), F())); g.Part.Add(F()); float r = F(), gr = F(), b = F(); if (i == 0 && r >= 0) g.C = new List<Color>(nv); g.C?.Add(new Color(r, gr, b, 1)); }
                    for (int i = 0; i < ni; i++) { g.T.Add(BitConverter.ToInt32(d, o)); o += 4; }
                    return g;
                }
                catch (Exception e) { Debug.LogWarning("FlockView: bad bird mesh: " + e.Message); return null; }
            }
        }
    }
}
