using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace Starlings
{
    /// The painted place: cards, sky, water, light, fog, post. Owned by the world agent.
    /// Everything here is light on paint: the sky is a canvas that is always being painted (SkyPainter), the water is a mirror broken by brush dabs, the act is a stack of cards (ActLoader), the hours come from ColorScript.
    public sealed partial class WorldView : Module
    {
        // ---- for the other views
        public Light0 Now;                                   // this moment's light (linear HDR)
        public ActLoader Place { get; private set; }         // cards, lamps, arches of this act
        public float Dusk { get; private set; }              // smoothed
        public float Flash { get; private set; }             // lightning 0..1: thunder follows
        public event Action<float> Lightning;                // strength, when a bolt falls
        public Vector3 SunDir { get; private set; } = Vector3.forward;
        public float Lit(float x, float y, float z) { float s = 0; for (int i = 0; i < Place.Lamps.Count; i++) { var p = Place.Lamps[i].Pos; float d = new Vector3(p.x - x, p.y - y, p.z - z).magnitude / Mathf.Max(0.1f, p.w); s += Mathf.Clamp01(1 - d * 0.5f) * _lampOn[i]; } return s; }

        SkyPainter _sky; Light _sun; Camera _mirror; RenderTexture _refl; Volume _vol; Bloom _bloom; Tonemapping _tone; ColorAdjustments _adj; Vignette _vig; FilmGrain _grain; WhiteBalance _wb;
        Texture2D _noise, _dabs, _strokes, _flock; readonly byte[] _flockPx = new byte[FlockSim.FieldCols * FlockSim.FieldRows];
        Transform _water, _skyQuad, _shaft, _storm; Renderer _shaftR, _stormR, _glowR; readonly List<Transform> _mist = new List<Transform>(); readonly List<Renderer> _mistR = new List<Renderer>(); readonly List<Transform> _rain = new List<Transform>(); readonly List<Renderer> _rainR = new List<Renderer>();
        readonly Vector4[] _lampPos = new Vector4[ActLoader.MaxLamps], _lampRgb = new Vector4[ActLoader.MaxLamps], _nearPos = new Vector4[4], _nearRgb = new Vector4[4], _dims = new Vector4[8], _rings = new Vector4[10]; readonly float[] _lampOn = new float[ActLoader.MaxLamps], _ringAge = new float[10];
        float _time, _flashT = 6, _waveAge = 99, _waveK, _ringT, _stormK, _stormX, _stormBroken, _endT, _flashSeed, _flashX, _bolt; Vector2 _waveAt; int _ringSlot, _cards; Quality _q = Quality.High; ActId _act; bool _jump = true; Phase _ph; Vector3 _light = Vector3.forward;

        static class Id
        {
            static int P(string s) => Shader.PropertyToID(s);
            public static readonly int SunDir = P("_SunDir"), LightDir = P("_LightDir"), SunCol = P("_SunCol"), AmbTop = P("_AmbTop"), AmbBot = P("_AmbBot"), SkyHor = P("_SkyHor"), SkyMid = P("_SkyMid"), SkyZen = P("_SkyZen"), FogCol = P("_FogCol"), FogParams = P("_FogParams"), Exposure = P("_Exposure"), LampCol = P("_LampCol"), Dusk = P("_Dusk"), WaterTint = P("_WaterTint"), PaintTime = P("_PaintTime"),
                Lab0 = P("_Lab0"), Lab1 = P("_Lab1"), Lab2 = P("_Lab2"), FlockTex = P("_FlockTex"), FlockRect = P("_FlockRect"), FlockWave = P("_FlockWave"), Flash = P("_Flash"), Wind = P("_Wind"), LampPos = P("_LampPos"), LampRgb = P("_LampRgb"), LampCount = P("_LampCount"), NearPos = P("_NearPos"), NearRgb = P("_NearRgb"), Dims = P("_Dims"), DimCount = P("_DimCount"),
                SkyGlow = P("_SkyGlow"), CloudLit = P("_CloudLit"), CloudDark = P("_CloudDark"), SkyPar = P("_SkyPar"), SkySun = P("_SkySun"), SkyShape = P("_SkyShape"), ReflTex = P("_ReflTex"), ReflVP = P("_ReflVP"), ReflPar = P("_ReflPar"), WaterPar = P("_WaterPar"), Rings = P("_Rings"), RingCount = P("_RingCount"), MistPar = P("_MistPar"), ShaftPar = P("_ShaftPar"), StormPar = P("_StormPar"), RainPar = P("_RainPar");
        }

        public override void Init(Director d)
        {
            base.Init(d);
            _noise = PaintTextures.Noise(); _dabs = PaintTextures.Dabs(); _strokes = PaintTextures.Strokes(); Shader.SetGlobalTexture("_PaintNoise", _noise); Shader.SetGlobalTexture("_PaintDabs", _dabs);
            _flock = new Texture2D(FlockSim.FieldCols, FlockSim.FieldRows, TextureFormat.R8, false, true) { name = "Flock field", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; Shader.SetGlobalTexture(Id.FlockTex, _flock);
            _sky = new SkyPainter(_strokes); var cards = new GameObject("Cards"); cards.transform.SetParent(transform, false); Place = new ActLoader(cards.transform);
            var s = new GameObject("Sun"); s.transform.SetParent(transform, false); _sun = s.AddComponent<Light>(); _sun.type = LightType.Directional; _sun.shadows = LightShadows.Soft; _sun.shadowStrength = 1; _sun.intensity = 1; RenderSettings.sun = _sun; RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black;
            Build(); MakeMirror(); MakePost();
        }

        // ---- making the things that are always there
        Renderer Obj(string n, Mesh m, string shader, int layer, out Transform t)
        {
            var o = new GameObject(n); o.transform.SetParent(transform, false); o.layer = layer; o.AddComponent<MeshFilter>().sharedMesh = m; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = new Material(Resources.Load<Shader>(shader)) { hideFlags = HideFlags.DontSave }; r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; t = o.transform; return r;
        }
        static Mesh Quad(float y0) { var m = new Mesh { name = "Quad", hideFlags = HideFlags.DontSave }; m.vertices = new[] { new Vector3(-0.5f, y0, 0), new Vector3(0.5f, y0, 0), new Vector3(0.5f, y0 + 1, 0), new Vector3(-0.5f, y0 + 1, 0) }; m.uv = new[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up }; m.triangles = new[] { 0, 2, 1, 0, 3, 2 }; m.RecalculateBounds(); return m; }
        void Build()
        {
            var quad = Quad(-0.5f); var up = Quad(0); Obj("Sky", quad, "WorldSky", 0, out _skyQuad); _skyQuad.localScale = new Vector3(2600, 1500, 1);
            {   // water: finer near us, a wide fan to the horizon
                const int NX = 72, NZ = 72; var v = new Vector3[(NX + 1) * (NZ + 1)]; var t = new int[NX * NZ * 6]; int k = 0;
                for (int j = 0; j <= NZ; j++) { float w = j / (float)NZ, z = -112 + 130 * Mathf.Min(1, w * 1.7f) + 860 * Mathf.Pow(Mathf.Max(0, w - 0.5f) * 2, 2.4f), half = 60 + (z + 112) * 0.72f; for (int i = 0; i <= NX; i++) v[j * (NX + 1) + i] = new Vector3((i / (float)NX * 2 - 1) * half, 0, z); }
                for (int j = 0; j < NZ; j++) for (int i = 0; i < NX; i++) { int a = j * (NX + 1) + i; t[k++] = a; t[k++] = a + NX + 1; t[k++] = a + 1; t[k++] = a + 1; t[k++] = a + NX + 1; t[k++] = a + NX + 2; }
                var m = new Mesh { name = "Water", hideFlags = HideFlags.DontSave }; m.vertices = v; m.triangles = t; m.bounds = new Bounds(new Vector3(0, 0, 400), new Vector3(3000, 20, 2000)); Obj("Water", m, "WorldWater", 4, out _water);
            }
            _shaftR = Obj("Light shafts", quad, "WorldShaft", 4, out _shaft); _stormR = Obj("Storm", up, "WorldStorm", 0, out _storm); _stormR.enabled = false;
            foreach (var z in new[] { 13f, 46f, 105f, 2.6f, 200f }) { var r = Obj("Mist", up, "WorldMist", z < 20 ? 4 : 0, out var t); t.localPosition = new Vector3(0, -0.3f, z); _mist.Add(t); _mistR.Add(r); }
            for (int i = 0; i < 2; i++) { var r = Obj("Rain", quad, "WorldRain", 4, out var t); t.localPosition = new Vector3(0, 0, i == 0 ? -4 : 11); _rain.Add(t); _rainR.Add(r); }
            {
                int n = ActLoader.MaxLamps; var v = new Vector3[n * 4]; var t = new int[n * 6]; for (int i = 0; i < n; i++) { v[i * 4] = new Vector3(-1, -1, i); v[i * 4 + 1] = new Vector3(1, -1, i); v[i * 4 + 2] = new Vector3(1, 1, i); v[i * 4 + 3] = new Vector3(-1, 1, i); int a = i * 4, b = i * 6; t[b] = a; t[b + 1] = a + 2; t[b + 2] = a + 1; t[b + 3] = a; t[b + 4] = a + 3; t[b + 5] = a + 2; }
                var m = new Mesh { name = "Glow", hideFlags = HideFlags.DontSave }; m.vertices = v; m.triangles = t; m.bounds = new Bounds(Vector3.zero, Vector3.one * 5000); _glowR = Obj("Lamp glow", m, "WorldGlow", 0, out _);
            }
        }
        void MakeMirror()
        {
            var o = new GameObject("Mirror camera"); o.transform.SetParent(transform, false); _mirror = o.AddComponent<Camera>(); _mirror.enabled = false; _mirror.depth = -20; _mirror.clearFlags = CameraClearFlags.SolidColor; _mirror.allowMSAA = false; _mirror.allowHDR = true; _mirror.useOcclusionCulling = false; _mirror.cullingMask = 1;
            var a = _mirror.GetUniversalAdditionalCameraData(); a.renderPostProcessing = false; a.renderShadows = false; a.requiresColorTexture = false; a.requiresDepthTexture = false; a.antialiasing = AntialiasingMode.None; a.volumeLayerMask = 0; if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset u && u.rendererDataList.Length > 1) a.SetRenderer(1);
        }
        void MakePost()
        {
            var o = new GameObject("Post"); o.transform.SetParent(transform, false); _vol = o.AddComponent<Volume>(); _vol.isGlobal = true; _vol.priority = 10; var p = ScriptableObject.CreateInstance<VolumeProfile>(); p.hideFlags = HideFlags.DontSave; _vol.sharedProfile = p;
            _bloom = p.Add<Bloom>(true); _bloom.threshold.value = 1.15f; _bloom.intensity.value = 0.55f; _bloom.scatter.value = 0.62f; _bloom.clamp.value = 24; _bloom.tint.value = Color.white; _bloom.highQualityFiltering.value = false; _bloom.dirtIntensity.value = 0;
            _tone = p.Add<Tonemapping>(true); _tone.mode.value = TonemappingMode.ACES; _adj = p.Add<ColorAdjustments>(true); _adj.contrast.value = 6; _adj.hueShift.value = 0; _adj.colorFilter.value = Color.white; _vig = p.Add<Vignette>(true); _vig.color.value = new Color(0.03f, 0.02f, 0.05f); _vig.intensity.value = 0.24f; _vig.smoothness.value = 0.55f; _vig.rounded.value = false; _grain = p.Add<FilmGrain>(true); _grain.type.value = FilmGrainLookup.Thin1; _grain.intensity.value = 0.14f; _grain.response.value = 0.75f;
        }

        // ---- changes
        public override void OnQuality(Quality q)
        {
            _q = q; _sky.Size(q == Quality.Low ? 1280 : q == Quality.Medium ? 1792 : 2560); _bloom.highQualityFiltering.value = q >= Quality.High; for (int i = 0; i < _mistR.Count; i++) _mistR[i].enabled = i < (q == Quality.Low ? 2 : q == Quality.Medium ? 3 : 5); _shaftR.enabled = q != Quality.Low; _sky.Fill();
        }
        public override void OnActChanged(ActId act)
        {
            _act = act; Place.Load(act, Content.Acts[(int)act].Width); for (int i = 0; i < Place.Lamps.Count; i++) _lampOn[i] = 0; _jump = true; _stormK = act == ActId.Coast ? 1 : 0; _stormX = Content.Acts[(int)act].Width * 0.80f; _stormBroken = 0;
        }
        public override void OnPhase(Phase from, Phase to) { if (to == Phase.Ending && _ph != Phase.Ending) _endT = 0; _ph = to; }
        public override void OnEvent(in GameEvent e)
        {
            if (e.Kind == EventKind.BlackWave) { _waveAt = new Vector2(e.X, e.Y); _waveAge = 0; _waveK = Mathf.Clamp01((float)e.Value); }
            if (e.Kind == EventKind.StormTurned) Strike(1f);
        }
        void Strike(float k) { if (D.O.NoFlashes) k *= 0.16f; Flash = Mathf.Max(Flash, k); _flashSeed = UnityEngine.Random.value * 9; _flashX = D.Rig.Focus.x + UnityEngine.Random.Range(-0.1f, 0.42f) * D.Rig.ViewHeight * 2.4f; _bolt = UnityEngine.Random.value < 0.7f ? 1 : 0; Lightning?.Invoke(k); }

        static Vector4 V(Vector3 v, float w = 0) => new Vector4(v.x, v.y, v.z, w);
        public override void Tick(float dt)
        {
            if (Place == null || _sky == null) return; float vdt = Mathf.Min(dt, 0.1f); _time += vdt * (D.O.ReducedMotion ? 0.5f : 1); var cam = D.Cam; var rig = D.Rig;
            // the hour
            float want = Mathf.Clamp01(G.Dusk01); if (_jump || Mathf.Abs(want - Dusk) > 0.30f) { if (_jump || Mathf.Abs(want - Dusk) > 0.02f) _sky.Fill(); Dusk = want; } else Dusk = Mathf.MoveTowards(Dusk, want, vdt * 0.12f);
            Now = ColorScript.At(_act, Dusk);
            if (_ph == Phase.Ending || _ph == Phase.Credits) { _endT += vdt; var e = ColorScript.Sample(ColorScript.Ending, _endT / 55f); Now = Light0.Mix(Now, e, Mathf.SmoothStep(0, 1, _endT / 9f)); }
            float az = Now.SunAz * Mathf.Deg2Rad, el = Now.SunEl * Mathf.Deg2Rad; var q = new Vector2(Mathf.Tan(az), Mathf.Tan(el) / Mathf.Cos(az)); SunDir = new Vector3(q.x, q.y, 1).normalized; _light = new Vector3(q.x, Mathf.Max(q.y, 0.20f), 1).normalized; _sun.transform.rotation = Quaternion.LookRotation(-_light); _sun.color = Color.white;
            Move(); Storms(vdt); Lamps(vdt); FlockField(vdt); Rings(vdt); Globals(q); Follow(cam, rig); _sky.Tick(vdt); if (_jump) { _jump = false; } Mirror(cam); Post();
        }

        /// Waves come and go, clouds slide, and now and then a whale breathes.
        void Move()
        {
            var m = Place.Movers; float calm = D.O.ReducedMotion ? 0.4f : 1;
            for (int i = 0; i < m.Count; i++)
            {
                var c = m[i]; var p = c.At; float s = c.Seed * 6.28f + p.x * 0.05f + p.z * 0.11f;
                switch (c.Tag)
                {
                    case "swell": p.x += Mathf.Sin(_time * 0.21f + s) * 1.6f * calm; p.y += (Mathf.Sin(_time * 0.55f + s) * 0.24f - 0.05f) * calm * Mathf.Min(1.6f, c.W / 40f); break;
                    case "wave": { float u = Mathf.Repeat(_time * 0.085f + c.Seed, 1); p.x += (u - 0.5f) * 5f * calm; p.y += (Mathf.Sin(u * Mathf.PI) - 0.8f) * c.H * 0.55f * calm; break; }
                    case "whale": { float u = Mathf.Repeat(_time / 19f + c.Seed, 1); p.y -= c.H * 1.1f * (1 - Mathf.SmoothStep(0, 1, Mathf.Clamp01(Mathf.Sin(u * Mathf.PI) * 2.2f - 0.7f))); p.x += (u - 0.5f) * 7f; break; }
                    case "cloud": p.x += Mathf.Sin(_time * 0.013f + s) * 6f + _stormBroken * 26f; p.y += Mathf.Sin(_time * 0.05f + s) * 0.8f; break;
                }
                c.T.position = p;
            }
        }
        void Storms(float dt)
        {
            Thing st = null; var th = G.Things; for (int i = 0; i < th.Count; i++) if (th[i].Kind == ThingKind.Storm && th[i].Alive) { st = th[i]; break; }
            bool coast = _act == ActId.Coast; float k = coast ? st != null ? 1 : 0.85f : 0; _stormK = Mathf.MoveTowards(_stormK, k, dt * 0.4f);
            if (st != null) { _stormX = Mathf.Lerp(_stormX, st.X - st.R * 0.2f, 1 - Mathf.Exp(-dt * 1.5f)); _stormBroken = Mathf.Lerp(_stormBroken, Mathf.Clamp01(st.State == 2 ? 1 : st.Charge), 1 - Mathf.Exp(-dt * 1.2f)); }
            else if (coast) { float back = Mathf.Max(D.Rig.Focus.x + D.Rig.ViewHeight * 0.42f, Content.Acts[2].Width * 0.62f); _stormX = Mathf.Lerp(_stormX, back, 1 - Mathf.Exp(-dt * 0.5f)); _stormBroken = Mathf.Lerp(_stormBroken, G.S.GoalsDone[2] ? 0.75f : 0.1f, 1 - Mathf.Exp(-dt * 0.3f)); }
            Flash = Mathf.Max(0, Flash - dt * (Flash > 0.6f ? 5.5f : 2.6f)); if (coast && dt > 0) { _flashT -= dt * (1 + G.Tension * 1.5f); if (_flashT <= 0) { _flashT = UnityEngine.Random.Range(5f, 12f); Strike(UnityEngine.Random.Range(0.45f, 1f)); } }
        }
        void Lamps(float dt)
        {
            var l = Place.Lamps; int n = Mathf.Min(l.Count, ActLoader.MaxLamps), dims = 0; var th = G.Things; for (int i = 0; i < th.Count && dims < 8; i++) { var t = th[i]; if (t.Kind != ThingKind.Lamp) continue; float left = t.Max > 0 ? Mathf.Clamp01(t.Amount / t.Max) : 1; if (left > 0.985f) continue; _dims[dims++] = new Vector4(t.X, t.Y, Mathf.Max(1, t.R * 1.15f), 1 - left); }
            Vector2 f = new Vector2(G.Flock.CenterX, G.Flock.CenterY); float d0 = 1e9f, d1 = 1e9f, d2 = 1e9f, d3 = 1e9f; for (int i = 0; i < 4; i++) { _nearPos[i] = new Vector4(0, -999, 0, 1); _nearRgb[i] = Vector4.zero; }
            for (int i = 0; i < n; i++)
            {
                var a = l[i]; float on = Now.Lamps > a.At ? 1 : 0; _lampOn[i] = _jump ? on : Mathf.MoveTowards(_lampOn[i], on, dt * (on > _lampOn[i] ? 1.6f : 0.8f)); float k = _lampOn[i]; if (k > 0.02f && k < 0.9f && on > 0) k *= Mathf.Sin(_time * 47 + a.Seed) > -0.2f ? 1 : 0.25f;   // they stutter as they catch
                k *= 0.94f + 0.06f * Mathf.Sin(_time * 7.3f + a.Seed) * Mathf.Sin(_time * 3.1f + a.Seed * 2); if (a.Tag.Contains("neon") || a.Tag.Contains("sign")) k *= Mathf.PerlinNoise(_time * 2.2f, a.Seed) > 0.24f ? 1 : 0.35f; if (a.Tag == "red") k *= Mathf.Sin(_time * 1.5f + a.Pos.x * 0.35f) > -0.3f ? 1 : 0.12f; if (a.Tag == "lighthouse" || a.Tag.Contains("beacon")) k *= 0.35f + 1.1f * Mathf.Pow(0.5f + 0.5f * Mathf.Sin(_time * 0.9f + a.Seed), 6);
                for (int j = 0; j < dims; j++) { float dd = new Vector2(a.Pos.x - _dims[j].x, a.Pos.y - _dims[j].y).magnitude / _dims[j].z; k *= 1 - _dims[j].w * Mathf.SmoothStep(1, 0, Mathf.Clamp01((dd - 0.6f) / 0.6f)); }
                _lampPos[i] = a.Pos; _lampRgb[i] = V(a.Rgb * k); float q = (new Vector2(a.Pos.x, a.Pos.y) - f).sqrMagnitude + a.Pos.z * a.Pos.z; int s = q < d0 ? 0 : q < d1 ? 1 : q < d2 ? 2 : q < d3 ? 3 : 4; if (s == 4) continue;
                for (int m = 3; m > s; m--) { _nearPos[m] = _nearPos[m - 1]; _nearRgb[m] = _nearRgb[m - 1]; } _nearPos[s] = _lampPos[i]; _nearRgb[s] = _lampRgb[i]; if (s <= 2) d3 = d2; if (s <= 1) d2 = d1; if (s == 0) d1 = d0; if (s == 0) d0 = q; else if (s == 1) d1 = q; else if (s == 2) d2 = q; else d3 = q;
            }
            Shader.SetGlobalVectorArray(Id.LampPos, _lampPos); Shader.SetGlobalVectorArray(Id.LampRgb, _lampRgb); Shader.SetGlobalFloat(Id.LampCount, n); Shader.SetGlobalVectorArray(Id.NearPos, _nearPos); Shader.SetGlobalVectorArray(Id.NearRgb, _nearRgb); Shader.SetGlobalVectorArray(Id.Dims, _dims); Shader.SetGlobalFloat(Id.DimCount, dims);
        }
        void FlockField(float dt)
        {
            var f = G.Flock.Field; for (int i = 0; i < _flockPx.Length; i++) { float v = f[i]; _flockPx[i] = v <= 0 ? (byte)0 : v >= 1 ? (byte)255 : (byte)(v * 255); } _flock.SetPixelData(_flockPx, 0); _flock.Apply(false, false);
            Shader.SetGlobalVector(Id.FlockRect, new Vector4(G.Flock.FieldX0, G.Flock.FieldY0, G.Flock.FieldW, G.Flock.FieldH)); _waveAge += dt; float s = _waveK * Mathf.Clamp01(1 - _waveAge / 2.2f); Shader.SetGlobalVector(Id.FlockWave, new Vector4(_waveAt.x, _waveAt.y, _waveAge * G.Flock.Tuning.WaveSpeed, s));
        }
        void Rings(float dt)
        {
            for (int i = 0; i < _rings.Length; i++) { _ringAge[i] += dt; float a = _ringAge[i]; _rings[i].z = 0.25f + a * 1.5f; _rings[i].w = a < 3 ? Mathf.Clamp01(1 - a / 3f) * Mathf.Clamp01(a * 6) : 0; }
            _ringT -= dt; if (_ringT > 0 || G.Flock.Count == 0) return; _ringT = 0.14f; var fl = G.Flock; int row = Mathf.FloorToInt((0.8f - fl.FieldY0) / Mathf.Max(0.01f, fl.FieldH) * FlockSim.FieldRows); int col = UnityEngine.Random.Range(0, FlockSim.FieldCols); float x = fl.FieldX0 + (col + 0.5f) / FlockSim.FieldCols * fl.FieldW; bool hit = row >= 0 && row < FlockSim.FieldRows && fl.Field[row * FlockSim.FieldCols + col] > 0.04f;
            if (!hit && fl.Count < 60 && fl.CenterY - fl.SpreadY * 0.7f < 1.3f) { hit = true; x = fl.CenterX + UnityEngine.Random.Range(-1f, 1f) * fl.SpreadX * 0.5f; }
            if (hit) { _rings[_ringSlot] = new Vector4(x, UnityEngine.Random.Range(-1.6f, 1.2f), 0.2f, 0); _ringAge[_ringSlot] = 0; _ringSlot = (_ringSlot + 1) % _rings.Length; }
        }
        void Globals(Vector2 q)
        {
            var o = D.O; float L(Tech t) => o.On(t) ? 1 : 0; Shader.SetGlobalVector(Id.Lab0, new Vector4(L(Tech.Noise), L(Tech.NormalMap), L(Tech.Roughness), L(Tech.AO))); Shader.SetGlobalVector(Id.Lab1, new Vector4(L(Tech.SoftShadows), L(Tech.Subsurface), L(Tech.PlanarReflection), L(Tech.Caustics))); Shader.SetGlobalVector(Id.Lab2, new Vector4(L(Tech.FresnelRim), L(Tech.VolumetricFog), L(Tech.Bloom), L(Tech.ACES)));
            Shader.SetGlobalVector(Id.SunDir, V(SunDir, Now.SunSize)); Shader.SetGlobalVector(Id.LightDir, V(_light)); Shader.SetGlobalVector(Id.SunCol, V(Now.Sun, Now.Moon)); Shader.SetGlobalVector(Id.AmbTop, V(Now.AmbTop)); Shader.SetGlobalVector(Id.AmbBot, V(Now.AmbBot)); Shader.SetGlobalVector(Id.SkyHor, V(Now.Hor)); Shader.SetGlobalVector(Id.SkyMid, V(Now.Mid)); Shader.SetGlobalVector(Id.SkyZen, V(Now.Zen)); Shader.SetGlobalVector(Id.SkyGlow, V(Now.Glow));
            Shader.SetGlobalVector(Id.CloudLit, V(Now.CloudLit)); Shader.SetGlobalVector(Id.CloudDark, V(Now.CloudDark)); Shader.SetGlobalVector(Id.FogCol, V(Now.Fog)); Shader.SetGlobalVector(Id.FogParams, new Vector4(Now.FogDens, Now.FogFall, Now.FogStart, Now.FogMax)); Shader.SetGlobalFloat(Id.Exposure, Now.Exposure); Shader.SetGlobalVector(Id.LampCol, V(Now.Lamp, Now.Lamps)); Shader.SetGlobalFloat(Id.Dusk, Dusk); Shader.SetGlobalVector(Id.WaterTint, V(Now.Water)); Shader.SetGlobalFloat(Id.PaintTime, _time + 40);
            Shader.SetGlobalVector(Id.SkyPar, new Vector4(Now.Cover, Now.Stars, Now.Aurora, _act == ActId.Coast ? 0.26f * (1 - 0.6f * _stormBroken) : 0)); Shader.SetGlobalVector(Id.SkySun, new Vector4(q.x, q.y, Now.SunSize, Now.Moon)); int a = (int)_act; Shader.SetGlobalVector(Id.SkyShape, new Vector4(new[] { 2.6f, 2.0f, 1.5f, 2.4f, 2.8f }[a], new[] { 0.62f, 0.70f, 0.80f, 0.62f, 0.55f }[a], new[] { 0.75f, 0.8f, 1.15f, 0.8f, 0.9f }[a], a * 0.37f + 0.1f));
            Shader.SetGlobalVector(Id.Flash, new Vector4(Flash, _flashX, _flashSeed, _bolt)); Shader.SetGlobalVector(Id.Wind, new Vector4(Now.Wind * (o.ReducedMotion ? 0.4f : 1), 0, 1, 0)); float rough = _act == ActId.Coast ? 1.15f : _act == ActId.Crossing ? 1.0f : _act == ActId.Marsh ? 0.55f : 0.72f; Shader.SetGlobalVector(Id.ReflPar, new Vector4(o.On(Tech.PlanarReflection) ? 1 : 0, rough, 0, 0)); Shader.SetGlobalVector(Id.WaterPar, new Vector4(Now.Swell, Now.Foam, 1, 0)); Shader.SetGlobalVectorArray(Id.Rings, _rings); int live = 0; for (int i = 0; i < _rings.Length; i++) if (_rings[i].w > 0.01f) live = i + 1; Shader.SetGlobalFloat(Id.RingCount, live);
            Shader.SetGlobalVector(Id.MistPar, new Vector4(Now.Mist, 0, 0, 0)); Shader.SetGlobalVector(Id.ShaftPar, new Vector4(Now.Shaft, 0, 0, 0)); Shader.SetGlobalVector(Id.RainPar, new Vector4(Now.Rain, _act == ActId.Coast ? 0.42f : 0.12f, 0, 0));
        }
        void Follow(Camera cam, CameraRig rig)
        {
            var p = cam.transform.position; if (cam.farClipPlane < 900) cam.farClipPlane = 900; float D0 = -p.z, asp = Mathf.Max(cam.aspect, 0.5f); _skyQuad.position = new Vector3(p.x, Mathf.Max(0, p.y), p.z + 860); _water.position = new Vector3(p.x, 0, 0);
            for (int i = 0; i < _mist.Count; i++) { var t = _mist[i]; float z = t.position.z, w = (D0 + z) * 0.56f * asp + 30; float h = z < 5 ? 3.2f : 5 + z * 0.075f; t.position = new Vector3(p.x, z < 5 ? -0.1f : -0.4f, z); t.localScale = new Vector3(w, h, 1); _mistR[i].forceRenderingOff = Now.Mist < 0.02f || !D.O.On(Tech.VolumetricFog); }
            _shaft.position = new Vector3(rig.Focus.x, rig.Focus.y, p.z + 3); float sh = 3 * 0.536f * 1.5f; _shaft.localScale = new Vector3(sh * asp * 1.4f, sh * 1.6f, 1); _shaft.position = new Vector3(p.x, p.y + (rig.Focus.y - p.y) * 3 / Mathf.Max(1, D0), p.z + 3); _shaftR.forceRenderingOff = Now.Shaft < 0.02f || !D.O.On(Tech.VolumetricFog);
            float sz = 96; bool storm = _stormK > 0.01f; _stormR.enabled = storm; if (storm) { float w = (D0 + sz) * 0.56f * asp + 60; _storm.position = new Vector3(p.x, -0.5f, sz); _storm.localScale = new Vector3(w, 30 + (D0 + sz) * 0.42f, 1); float fx = p.x + (_stormX - p.x) * (D0 + sz) / D0; Shader.SetGlobalVector(Id.StormPar, new Vector4(fx + _stormBroken * 16, _stormBroken, _stormK, 0)); }
            for (int i = 0; i < _rain.Count; i++) { bool on = Now.Rain > 0.02f && !(i == 1 && _q == Quality.Low); _rainR[i].enabled = on; if (!on) continue; float z = _rain[i].position.z, w = (D0 + z) * 0.56f * asp + 4; _rain[i].position = new Vector3(rig.Focus.x, rig.Focus.y + 4, z); _rain[i].localScale = new Vector3(w, (D0 + z) * 0.62f + 10, 1); }
        }

        /// The real mirror: the same scene seen from under the water, drawn first, then laid on the surface.
        void Mirror(Camera cam)
        {
            bool on = D.O.On(Tech.PlanarReflection); _mirror.enabled = on; float k = _q == Quality.Low ? 0.28f : _q == Quality.Medium ? 0.38f : _q == Quality.High ? 0.5f : 0.6f; int w = Mathf.Clamp(Mathf.RoundToInt(cam.pixelWidth * k), 64, 1600), h = Mathf.Clamp(Mathf.RoundToInt(cam.pixelHeight * k), 64, 1200);
            if (_refl == null || Mathf.Abs(_refl.width - w) > 8 || Mathf.Abs(_refl.height - h) > 8) { if (_refl != null) { _mirror.targetTexture = null; _refl.Release(); Destroy(_refl); } _refl = new RenderTexture(w, h, 24, RenderTextureFormat.DefaultHDR) { name = "Mirror", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, useMipMap = false }; _refl.Create(); _mirror.targetTexture = _refl; Shader.SetGlobalTexture(Id.ReflTex, _refl); }
            if (!on) return; var t = cam.transform; var p = t.position; var e = t.eulerAngles; _mirror.transform.SetPositionAndRotation(new Vector3(p.x, -p.y, p.z), Quaternion.Euler(-e.x, e.y, -e.z)); _mirror.nearClipPlane = cam.nearClipPlane; _mirror.farClipPlane = cam.farClipPlane; _mirror.backgroundColor = new Color(Now.Hor.x, Now.Hor.y, Now.Hor.z);
            var m = cam.projectionMatrix; m.m12 = -m.m12; _mirror.projectionMatrix = m; var vp = m * _mirror.worldToCameraMatrix; Shader.SetGlobalMatrix(Id.ReflVP, vp);
            // keep what is under the water out of it
            var w2c = _mirror.worldToCameraMatrix; Vector3 n = w2c.MultiplyVector(Vector3.up).normalized, c0 = w2c.MultiplyPoint(new Vector3(p.x, 0.02f, p.z + 20)); _mirror.projectionMatrix = _mirror.CalculateObliqueMatrix(new Vector4(n.x, n.y, n.z, -Vector3.Dot(c0, n)));
        }
        void Post()
        {
            var o = D.O; bool b = o.On(Tech.Bloom), a = o.On(Tech.ACES); _bloom.active = b; _tone.mode.value = a ? TonemappingMode.ACES : TonemappingMode.None; _adj.postExposure.value = Mathf.Log(Mathf.Max(0.05f, Now.Exposure * (a ? 1.12f : 0.92f)), 2); _adj.saturation.value = (Now.Sat - 1) * 100; _bloom.threshold.value = Mathf.Lerp(1.25f, 0.85f, Dusk); _bloom.intensity.value = Mathf.Lerp(0.42f, 0.70f, Dusk);
        }
        void OnDestroy() { _sky?.Free(); if (_refl != null) { _refl.Release(); Destroy(_refl); } }
    }
}
