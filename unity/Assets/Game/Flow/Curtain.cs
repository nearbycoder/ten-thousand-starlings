using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace Starlings
{
    /// The painted transition. The last picture is kept as wet canvas in front of the new scene and brushed away in broad strokes.
    /// It sits in front of the camera before post-processing, so bloom and tone mapping treat both pictures alike.
    public sealed class Curtain : MonoBehaviour
    {
        Director D; Mesh _mesh; Material _mat; RenderTexture _pic; float _t, _len = 1.6f, _delay; bool _on, _plain; int _warm; float _seed;
        MeshRenderer _r; Transform _q;
        public bool Active => _on;
        public bool Wait;                                             // keep the canvas up: the new act's pictures are not here yet
        public bool Holding => _on && _t <= 0f && _warm > 0;          // the new scene is still being put together: rules wait
        static readonly int Prog = Shader.PropertyToID("_Prog"), Pic = Shader.PropertyToID("_Pic"), Plain = Shader.PropertyToID("_Plain"), Seed = Shader.PropertyToID("_Seed"), Asp = Shader.PropertyToID("_Asp"), Tint = Shader.PropertyToID("_Tint");

        public void Init(Director d)
        {
            D = d; var sh = Shader.Find("Starlings/Curtain"); if (!sh || !sh.isSupported) return;
            _mat = new Material(sh) { hideFlags = HideFlags.DontSave }; var o = new GameObject("Canvas quad") { layer = 4 }; _q = o.transform; _q.SetParent(transform, false);
            _mesh = new Mesh { name = "Curtain", vertices = new[] { new Vector3(-1, -1, 0), new Vector3(1, -1, 0), new Vector3(1, 1, 0), new Vector3(-1, 1, 0) }, uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }, triangles = new[] { 0, 2, 1, 0, 3, 2 }, bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f) };
            o.AddComponent<MeshFilter>().sharedMesh = _mesh; _r = o.AddComponent<MeshRenderer>(); _r.sharedMaterial = _mat; _r.shadowCastingMode = ShadowCastingMode.Off; _r.receiveShadows = false; _r.lightProbeUsage = LightProbeUsage.Off; _r.enabled = false;
        }
        /// Keep the picture that is on screen now.
        public void Freeze()
        {
            if (!_mat || _on && _t <= 0) return; var cam = D.Cam; int w = Mathf.Max(8, cam.pixelWidth), h = Mathf.Max(8, cam.pixelHeight); float s = Mathf.Min(1f, 1600f / Mathf.Max(w, h)); w = Mathf.Max(8, (int)(w * s)); h = Mathf.Max(8, (int)(h * s));
            if (_pic && (_pic.width != w || _pic.height != h)) { _pic.Release(); Destroy(_pic); _pic = null; }
            if (!_pic) _pic = new RenderTexture(w, h, 24, SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.ARGBHalf) ? RenderTextureFormat.ARGBHalf : RenderTextureFormat.Default) { name = "Curtain picture" };
            var data = cam.GetUniversalAdditionalCameraData(); var to = cam.targetTexture; bool post = data.renderPostProcessing; var proj = cam.projectionMatrix;
            try { cam.targetTexture = _pic; cam.projectionMatrix = proj; data.renderPostProcessing = false; cam.Render(); _plain = false; } catch { _plain = true; }
            finally { cam.targetTexture = to; cam.projectionMatrix = proj; data.renderPostProcessing = post; }
            Put();
        }
        /// Bare canvas (the start of the game).
        public void CoverPlain() { if (!_mat) return; _plain = true; Put(); }
        void Put() { _on = true; _t = 0; _warm = 3; _delay = 0; _seed = Random.value * 50f; _mat.SetFloat(Plain, _plain ? 1 : 0); _mat.SetFloat(Seed, _seed); if (!_plain) _mat.SetTexture(Pic, _pic); _mat.SetFloat(Prog, 0); _r.enabled = true; }
        public void Reveal(float seconds, float delay = 0) { if (!_on) return; _len = D.O.ReducedMotion ? seconds * 0.6f : seconds; _delay = delay; }
        public void Clear() { Wait = false; _on = false; _t = 0; _warm = 0; if (_r) _r.enabled = false; }

        public void Tick(float dt)
        {
            if (!_on) return; dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f); if (Wait) _warm = 3;
            if (_warm > 0) _warm--; else if (_delay > 0) _delay -= dt; else _t += dt;
            float p = Mathf.Clamp01(_t / _len); if (p >= 1f) { Clear(); return; }
            _mat.SetFloat(Prog, p); _mat.SetFloat(Asp, D.Rig.Aspect); _mat.SetFloat("_Calm", D.O.ReducedMotion || _plain ? 1 : 0);   // bare canvas fades: a lone dark stroke over the first picture looks like a fault
        }
    }
}
