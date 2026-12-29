using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;

namespace Starlings
{
    /// Echoes: far flocks that fly the paths you flew. Each costs one draw and a handful of numbers.
    public sealed partial class FlockView
    {
        const int MaxEchoes = 6, TrailN = 6;
        Material matEcho; readonly MaterialPropertyBlock[] echoBlock = new MaterialPropertyBlock[MaxEchoes]; readonly Vector4[] trail = new Vector4[TrailN]; readonly float[] echoFade = new float[MaxEchoes];
        static readonly int IdTrail = Shader.PropertyToID("_EchoTrail"), IdSize = Shader.PropertyToID("_EchoSize"), IdLook = Shader.PropertyToID("_EchoLook");
        /// Captures and tests: show this many made-up echoes even when none have been earned.
        public int DebugEchoes;
        /// 0..1: the ending and the title can fade every echo.
        public float EchoAmount = 1f;

        void InitEchoes() { matEcho = Mat("BirdEcho"); for (int i = 0; i < MaxEchoes; i++) echoBlock[i] = new MaterialPropertyBlock(); }
        void DestroyEchoes() { if (matEcho) Destroy(matEcho); }

        void TickEchoes(float dt)
        {
            if (matEcho == null || EchoAmount <= 0.01f) return;
            var list = D.G.S?.Echoes; int have = list != null ? list.Count : 0, n = Mathf.Min(MaxEchoes, Mathf.Max(have, DebugEchoes));
            if (n == 0) return;
            float camX = D.Cam ? D.Cam.transform.position.x : 0; var here = D.G.S.Act;
            for (int i = 0; i < n; i++)
            {
                Echo e = i < have ? list[i] : null; bool near = e != null && e.Act == here || e == null && i == 0;
                float z = near ? 78f : 135f + i * 24f, len = e != null && e.Path.Count >= 8 ? (e.Path.Count / 2 - 1) * 0.5f : 60f;
                float pace = near ? 0.8f : 0.5f, t = (time * pace + i * 17.3f) % len;
                float shown = Mathf.Clamp01(Mathf.Min(t, len - t) / 3f) * EchoAmount; if (shown <= 0.01f) continue;
                Vector2 v = Vector2.zero;
                for (int k = 0; k < TrailN; k++)
                {
                    Vector2 p = PathAt(e, i, Mathf.Max(0, t - k * 0.55f), len);
                    // near: over the same ground you covered. far: only the shape of it, always somewhere on the horizon
                    float x = near ? p.x : camX * 0.9f + (Mathf.Repeat(p.x + i * 47f, 170f) - 85f) * 0.85f, y = near ? 9f + p.y * 1.15f : 20f + p.y * 0.8f + i * 2f;
                    if (k == 1) v = new Vector2(trail[0].x - x, trail[0].y - y);
                    trail[k] = new Vector4(x, y, z, 0);
                }
                float birds = e != null ? Mathf.Clamp(120f + (float)System.Math.Sqrt(System.Math.Max(0, e.Birds)) * 3.2f, 120f, 420f) : 260f, r = 3.2f + birds * 0.011f;
                var b = echoBlock[i];
                b.SetVectorArray(IdTrail, trail); b.SetVector(IdSize, new Vector4(r * 1.9f, r, r, Mathf.Atan2(v.y, Mathf.Abs(v.x) + 0.01f) * 0.6f * Mathf.Sign(v.x)));
                b.SetVector(IdLook, new Vector4(time + i * 31f, near ? 0.62f : 0.72f, shown, 0)); b.SetFloat(IdCount, birds); b.SetFloat(IdMorph, 0);
                Graphics.RenderMesh(new RenderParams(matEcho) { worldBounds = new Bounds(new Vector3(trail[0].x, trail[0].y, z), new Vector3(r * 12 + 40, r * 8 + 30, r * 4)), layer = 0, matProps = b, shadowCastingMode = ShadowCastingMode.Off, receiveShadows = false }, drawn[2].Mesh, 0, Matrix4x4.identity);
            }
        }

        static Vector2 PathAt(Echo e, int i, float t, float len)
        {
            if (e == null || e.Path.Count < 8) { float a = t / len * Mathf.PI * 2; return new Vector2(70 + 46 * Mathf.Sin(a + i), 14 + 7 * Mathf.Sin(a * 3 + i * 2)); }
            float f = t / 0.5f; int n = e.Path.Count / 2, k = Mathf.Clamp((int)f, 0, n - 2); f = Mathf.Clamp01(f - k);
            Vector2 a0 = Pt(e, k - 1, n), b0 = Pt(e, k, n), c0 = Pt(e, k + 1, n), d0 = Pt(e, k + 2, n); float f2 = f * f, f3 = f2 * f;
            return 0.5f * (2 * b0 + (c0 - a0) * f + (2 * a0 - 5 * b0 + 4 * c0 - d0) * f2 + (3 * b0 - a0 - 3 * c0 + d0) * f3);
        }
        static Vector2 Pt(Echo e, int k, int n) { k = Mathf.Clamp(k, 0, n - 1) * 2; return new Vector2(e.Path[k] * 0.1f, e.Path[k + 1] * 0.1f); }
    }
}
