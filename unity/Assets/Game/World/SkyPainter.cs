using UnityEngine;
using UnityEngine.Rendering;
namespace Starlings
{
    /// Keeps a canvas of sky and never stops painting on it: a few hundred strokes a minute, each one drawn along the flow of the clouds.
    public sealed class SkyPainter
    {
        public RenderTexture Canvas, Ridge; readonly Material _mat; readonly Mesh _many, _few; readonly CommandBuffer _cb = new CommandBuffer { name = "Paint the sky" }; readonly MaterialPropertyBlock _mpb = new MaterialPropertyBlock();
        static readonly int Batch = Shader.PropertyToID("_Batch"), Rect = Shader.PropertyToID("_CanvasRect");
        public readonly Vector4 Area = new Vector4(-0.80f, -0.02f, 0.80f, 0.58f);
        const int Few = 72, ManyN = 1500; const float Every = 0.11f, Lasts = 0.42f; readonly float[] _born = new float[6]; readonly float[] _seed = new float[6]; readonly float[] _size = new float[6]; float _t, _next; int _slot; uint _s = 1; int _fills;

        public SkyPainter(Texture2D strokes)
        {
            _mat = new Material(Resources.Load<Shader>("WorldStroke")) { hideFlags = HideFlags.DontSave }; _mat.SetTexture("_PaintStrokes", strokes); _many = Quads(ManyN); _few = Quads(Few); for (int i = 0; i < 6; i++) _born[i] = -99;
            Shader.SetGlobalVector(Rect, Area);
        }
        static Mesh Quads(int n)
        {
            var v = new Vector3[n * 4]; var t = new int[n * 6]; for (int i = 0; i < n; i++) { v[i * 4] = new Vector3(-1, -1, i); v[i * 4 + 1] = new Vector3(1, -1, i); v[i * 4 + 2] = new Vector3(1, 1, i); v[i * 4 + 3] = new Vector3(-1, 1, i); int a = i * 4, b = i * 6; t[b] = a; t[b + 1] = a + 1; t[b + 2] = a + 2; t[b + 3] = a; t[b + 4] = a + 2; t[b + 5] = a + 3; }
            var m = new Mesh { name = "Strokes", hideFlags = HideFlags.DontSave }; m.vertices = v; m.triangles = t; m.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f); m.UploadMeshData(true); return m;
        }
        public void Size(int w)
        {
            int h = Mathf.RoundToInt(w * (Area.w - Area.y) / (Area.z - Area.x)); if (Canvas != null && Canvas.width == w) return; Free();
            Canvas = new RenderTexture(w, h, 0, SystemInfo.IsFormatSupported(UnityEngine.Experimental.Rendering.GraphicsFormat.R16G16B16A16_SFloat, UnityEngine.Experimental.Rendering.GraphicsFormatUsage.Blend) ? RenderTextureFormat.ARGBHalf : RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { name = "Sky canvas", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
            Ridge = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { name = "Sky ridges", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp }; Canvas.Create(); Ridge.Create();
            Shader.SetGlobalTexture("_SkyCanvas", Canvas); Shader.SetGlobalTexture("_SkyRidge", Ridge); _fills = 2;
        }
        public void Free() { if (Canvas != null) { Canvas.Release(); Object.Destroy(Canvas); } if (Ridge != null) { Ridge.Release(); Object.Destroy(Ridge); } Canvas = Ridge = null; }
        /// The whole canvas again, at once (a new act, a jump in time).
        public void Fill() { _fills = 2; }
        float Rnd() { _s = _s * 1664525u + 1013904223u; return (_s >> 8) / 16777216f * 97f; }
        void Coat(Mesh m, float seed, float progress, float size, float body)
        {
            _mpb.SetVector(Batch, new Vector4(seed, progress, size, body));
            _cb.SetRenderTarget(Canvas); _cb.DrawMesh(m, Matrix4x4.identity, _mat, 0, 0, _mpb); _cb.SetRenderTarget(Ridge); _cb.DrawMesh(m, Matrix4x4.identity, _mat, 0, 1, _mpb);
        }
        public void Tick(float dt)
        {
            if (Canvas == null) return; if (!Canvas.IsCreated()) { Canvas.Create(); Ridge.Create(); _fills = 2; }
            _cb.Clear(); _t += dt; bool any = false;
            if (_fills > 0) { _fills--; any = true; Coat(_many, Rnd(), 1, 4.2f, 1); Coat(_many, Rnd(), 1, 2.4f, 1); for (int i = 0; i < 2; i++) Coat(_many, Rnd(), 1, 1.55f, 1); for (int i = 0; i < 4; i++) Coat(_many, Rnd(), 1, 1f, 1); }
            if (dt > 0)
            {
                _next -= dt; if (_next <= 0) { _next = Every; _born[_slot] = _t; _seed[_slot] = Rnd(); _size[_slot] = _slot % 3 == 0 ? 1.5f : 1f; _slot = (_slot + 1) % 6; }
                for (int i = 0; i < 6; i++) { float k = (_t - _born[i]) / Lasts; if (k >= 0 && k < 1.15f) { any = true; Coat(_few, _seed[i], Mathf.Clamp01(k), _size[i], 0); } }
            }
            if (any) Graphics.ExecuteCommandBuffer(_cb);
        }
    }
}
