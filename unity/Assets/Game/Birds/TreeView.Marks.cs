using UnityEngine;
namespace Starlings
{
    /// Small marks: glows, the focus ring, falling leaves, the wires. One dynamic mesh.
    public sealed partial class TreeView
    {
        const int CellGlow = 0, CellRing = 1, CellLeaf = 2, CellLine = 3, MaxMarks = 640;
        Mesh marks; Texture2D atlas; Vector3[] mv; Color[] mc; Vector3[] mt; int markN; Bounds markBounds = new Bounds(new Vector3(-10, 8, 0), new Vector3(90, 60, 30));
        struct Leaf { public Vector3 P, V; public float Age, Life, Spin, A, Size; public Color C; }
        readonly Leaf[] leaves = new Leaf[72]; int leafAt; float gustLeaf = 4;

        void InitMarks()
        {
            marks = new Mesh { name = "tree marks", hideFlags = HideFlags.DontSave }; marks.MarkDynamic(); mv = new Vector3[MaxMarks * 4]; mc = new Color[MaxMarks * 4]; mt = new Vector3[MaxMarks * 4];
            var tri = new int[MaxMarks * 6]; for (int i = 0; i < MaxMarks; i++) { int a = i * 4, b = i * 6; tri[b] = a; tri[b + 1] = a + 2; tri[b + 2] = a + 1; tri[b + 3] = a + 1; tri[b + 4] = a + 2; tri[b + 5] = a + 3; }
            marks.vertices = mv; marks.colors = mc; marks.SetUVs(0, mt); marks.triangles = tri; marks.bounds = markBounds;
        }
        Texture2D Atlas()
        {
            const int S = 128; atlas = new Texture2D(S * 4, S, TextureFormat.RGBA32, true, true) { name = "tree marks", hideFlags = HideFlags.DontSave, wrapMode = TextureWrapMode.Clamp }; var px = new Color32[S * 4 * S];
            for (int y = 0; y < S; y++) for (int x = 0; x < S; x++)
            {
                float u = (x + 0.5f) / S * 2 - 1, v = (y + 0.5f) / S * 2 - 1, r = Mathf.Sqrt(u * u + v * v), a = Mathf.Atan2(v, u);
                float glow = Mathf.Pow(Mathf.Clamp01(1 - r), 2.2f);
                // two brush strokes: thick where the brush lands, dry where it leaves
                float turn = Mathf.Repeat(a / (2 * Mathf.PI) + 0.03f, 0.5f) * 2, th = Mathf.Sin(Mathf.Clamp01(turn / 0.90f) * Mathf.PI); th = Mathf.Pow(Mathf.Max(0, th), 0.55f) * (0.050f + 0.030f * (1 - turn)); float rr = 0.86f - 0.035f * turn;
                float dry = Mathf.PerlinNoise(a * 2.2f + 9, r * 46f); float ring = Mathf.Clamp01((th - Mathf.Abs(r - rr)) * 26f) * Mathf.Lerp(1, Mathf.Clamp01(dry * 2.1f - 0.25f), Mathf.Clamp01(turn * 1.3f - 0.35f)); if (turn > 0.90f) ring = 0;
                float lw = 0.52f * Mathf.Sin(Mathf.Clamp01((v + 1) * 0.5f) * Mathf.PI) * (1 - 0.25f * v) * (1 + 0.16f * Mathf.Sin(v * 19f)), leaf = Mathf.Clamp01((lw - Mathf.Abs(u)) * 14f) * (Mathf.Abs(u) < 0.035f ? 0.7f : 1); if (v < -0.86f) leaf = Mathf.Abs(u) < 0.05f ? 1 : 0;
                float line = Mathf.Clamp01((0.55f - Mathf.Abs(v)) * 5f);
                Put(0, glow); Put(1, ring); Put(2, leaf); Put(3, line); void Put(int c, float q) { byte b = (byte)(Mathf.Clamp01(q) * 255); px[y * S * 4 + c * S + x] = new Color32(b, b, b, 255); }
            }
            atlas.SetPixels32(px); atlas.Apply(true, true); return atlas;
        }
        /// angle in radians. light: 0 paint, lit by the sky; 1 light, added.
        void Mark(int cell, float x, float y, float w, float h, float angle, Color c, float a, float light, float z = 1.5f)
        {
            if (markN >= MaxMarks || a <= 0.003f) return; float s = Mathf.Sin(angle), k = Mathf.Cos(angle); w *= 0.5f; h *= 0.5f; Vector3 ax = new Vector3(k * w, s * w, 0), ay = new Vector3(-s * h, k * h, 0), p = new Vector3(x, y, z); Quad(cell, p - ax - ay, p + ax - ay, p - ax + ay, p + ax + ay, c, a, light);
        }
        void Quad(int cell, Vector3 a0, Vector3 a1, Vector3 a2, Vector3 a3, Color c, float a, float light)
        {
            if (markN >= MaxMarks) return; int o = markN++ * 4; float u0 = cell * 0.25f + 0.004f, u1 = u0 + 0.242f; c.a = a;
            mv[o] = a0; mv[o + 1] = a1; mv[o + 2] = a2; mv[o + 3] = a3; mt[o] = new Vector3(u0, 0.01f, light); mt[o + 1] = new Vector3(u1, 0.01f, light); mt[o + 2] = new Vector3(u0, 0.99f, light); mt[o + 3] = new Vector3(u1, 0.99f, light); mc[o] = mc[o + 1] = mc[o + 2] = mc[o + 3] = c;
        }

        /// A few of last year's leaves let go.
        public void Leaves(Vector2 at, int n)
        {
            for (int i = 0; i < n; i++)
            {
                ref var l = ref leaves[leafAt]; leafAt = (leafAt + 1) % leaves.Length; l.P = new Vector3(at.x + (R01() - 0.5f) * 0.9f, at.y + (R01() - 0.3f) * 0.5f, 1.2f + R01() * 0.6f); l.V = new Vector3(0.3f + R01() * 0.8f, 0.5f * R01(), 0);
                l.Age = 0; l.Life = 5 + 3 * R01(); l.A = R01() * 6.28f; l.Spin = (R01() - 0.5f) * 5; l.Size = 0.17f + 0.13f * R01(); l.C = Color.Lerp(new Color(0.34f, 0.12f, 0.03f), new Color(0.62f, 0.36f, 0.10f), R01());
            }
        }
        /// Somebody has moved in: a ring of light that opens and goes.
        void Burst(Vector2 at) { burstAt = at; burstT = 1; }
        Vector2 burstAt; float burstT;

        void TickMarks(float dt)
        {
            if (inView)
            {
                for (int s = 0; s < WireCount; s++) for (int i = 0; i < 26; i++) { Vector3 a = Wire(s, i / 26f), b = Wire(s, (i + 1) / 26f); float th = Mathf.Max(0.028f, D.Rig.ViewHeight * 0.0011f); var up = new Vector3(0, th, 0); Quad(CellLine, a - up, b - up, a + up, b + up, new Color(0.035f, 0.032f, 0.036f), 0.92f, 0); }
                gustLeaf -= dt * wind; if (gustLeaf < 0) { gustLeaf = 5 + 6 * R01(); Leaves(new Vector2(Foot.x + 1 + R01() * 7, Foot.y + 5 + R01() * 7), 1); }
                float ground = Foot.y + 0.15f;
                for (int i = 0; i < leaves.Length; i++)
                {
                    ref var l = ref leaves[i]; if (l.Life <= 0) continue; l.Age += dt; if (l.Age > l.Life) { l.Life = 0; continue; }
                    if (l.P.y > ground || l.P.x > Foot.x + 9) { l.V.y = Mathf.Lerp(l.V.y, -1.05f - 0.5f * Mathf.Sin(l.A), dt * 2); l.V.x = Mathf.Lerp(l.V.x, 0.9f * wind + 1.1f * Mathf.Sin(l.A * 0.7f + i), dt * 1.5f); l.A += l.Spin * dt; l.P += l.V * dt; if (l.P.y < 0.02f) { l.P.y = 0.02f; l.V.y = 0; } }
                    float flat = 0.35f + 0.65f * Mathf.Abs(Mathf.Cos(l.A * 1.3f)); Mark(CellLeaf, l.P.x, l.P.y, l.Size * flat, l.Size * 1.5f, l.A, l.C, Mathf.Clamp01(l.Life - l.Age) * Mathf.Clamp01(l.Age * 6), 0, l.P.z);
                }
                if (burstT > 0) { burstT = Mathf.Max(0, burstT - dt * 1.5f); float q = 1 - burstT, e = 1 - (1 - q) * (1 - q), k = D.O.NoFlashes ? 0.35f : 1; Mark(CellRing, burstAt.x, burstAt.y + 0.3f, 0.8f + 3.6f * e, 0.8f + 3.6f * e, q * 1.3f, new Color(1, 0.86f, 0.58f), burstT * 0.8f * k, 1); Mark(CellGlow, burstAt.x, burstAt.y + 0.3f, 3.4f, 3.4f, 0, new Color(1, 0.72f, 0.36f), burstT * burstT * 0.7f * k, 1); }
            }
            if (markN > 0 && matSprite != null)
            {
                for (int i = markN * 4; i < lastMarks * 4; i++) mv[i] = Vector3.zero; lastMarks = markN; int n = markN * 4;
                marks.SetVertices(mv, 0, mv.Length); marks.SetColors(mc, 0, mc.Length); marks.SetUVs(0, mt, 0, mt.Length); marks.bounds = markBounds;
                Graphics.RenderMesh(new RenderParams(matSprite) { worldBounds = markBounds, layer = 0 }, marks, 0, Matrix4x4.identity);
            }
            markN = 0;
        }
        int lastMarks;
    }
}
