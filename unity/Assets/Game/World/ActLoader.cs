using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;
namespace Starlings
{
    [Serializable] public sealed class ActFile { public string act; public LayerFile[] layers; public GroundFile[] grounds; public ArchFile[] arches; public LampFile[] lamps; }
    [Serializable] public sealed class LayerFile { public string card; public float x, y, z, w; public bool flip; public float sway; public bool shadow = true; public float glow = 1; public string tint = "#ffffff"; public int repeat; public float gap, jitter; public string tag = ""; public float blur; }
    [Serializable] public sealed class GroundFile { public string tex; public float x0, x1, z0, z1, y, tile = 5, edge = 1, wet; public string tint = ""; }
    [Serializable] public sealed class ArchFile { public float x, y, hw, hh; public string tag; }
    [Serializable] public sealed class LampFile { public float x, y, z, r = 5, warm = 1; public string tag = ""; }

    public sealed class Card { public Transform T; public Renderer R; public Material M; public string Tag; public Vector3 At; public float W, H, Sway, Seed; public bool Front; }
    public struct Lamp { public Vector4 Pos; public Vector3 Rgb; public float At, Seed; public string Tag; }

    /// Builds the painted place of one act out of its cards. Missing pictures are painted by the shader until they arrive.
    public sealed class ActLoader
    {
        public readonly List<Card> Cards = new List<Card>(); public readonly List<Card> Movers = new List<Card>(); public readonly List<Lamp> Lamps = new List<Lamp>(); public readonly List<GroundFile> Grounds = new List<GroundFile>(); public ActFile File; public Texture2D Shore; public Vector4 ShoreRect;
        readonly Transform _root; readonly Shader _card, _ground; readonly Mesh _quad; readonly List<UnityEngine.Object> _made = new List<UnityEngine.Object>();
        static readonly int Col = Shader.PropertyToID("_Col"), Nrm = Shader.PropertyToID("_Nrm"), Ext = Shader.PropertyToID("_Ext"), Tint = Shader.PropertyToID("_Tint"), SizeId = Shader.PropertyToID("_Size"), Anim = Shader.PropertyToID("_Anim"), Opt = Shader.PropertyToID("_Opt"), LampIx = Shader.PropertyToID("_LampIx"), Shift = Shader.PropertyToID("_Shift");
        public const int MaxLamps = 48;

        public ActLoader(Transform root) { _root = root; _card = Resources.Load<Shader>("WorldCard"); _ground = Resources.Load<Shader>("WorldGround"); _quad = Grid(2, 14); }
        static Mesh Grid(int nx, int ny)
        {
            var v = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>(); for (int y = 0; y <= ny; y++) for (int x = 0; x <= nx; x++) { float a = x / (float)nx, b = y / (float)ny; v.Add(new Vector3(a - 0.5f, b, 0)); u.Add(new Vector2(a, b)); }
            for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) { int i = y * (nx + 1) + x; t.Add(i); t.Add(i + nx + 1); t.Add(i + 1); t.Add(i + 1); t.Add(i + nx + 1); t.Add(i + nx + 2); }
            var m = new Mesh { name = "Card", hideFlags = HideFlags.DontSave }; m.SetVertices(v); m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateBounds(); return m;
        }
        public void Clear()
        {
            foreach (var o in _made) if (o != null) UnityEngine.Object.Destroy(o); _made.Clear(); Cards.Clear(); Movers.Clear(); Lamps.Clear(); Grounds.Clear(); File = null;
        }
        static Color Hex(string s) => !string.IsNullOrEmpty(s) && ColorUtility.TryParseHtmlString(s[0] == '#' ? s : "#" + s, out var c) ? c : Color.white;
        static float Rnd(int a, float b) { double d = Math.Sin(a * 12.9898 + b * 78.233) * 43758.5453; return (float)(d - Math.Floor(d)); }

        public void Load(ActId act, float width)
        {
            Clear(); string name = act.ToString().ToLowerInvariant(); var txt = Resources.Load<TextAsset>("Acts/" + name);
            if (txt != null) { try { File = JsonUtility.FromJson<ActFile>(txt.text); } catch (Exception e) { Debug.LogWarning("Act file " + name + ": " + e.Message); } }
            if (File == null) File = new ActFile(); if (File.layers == null) File.layers = Array.Empty<LayerFile>(); if (File.grounds == null) File.grounds = Array.Empty<GroundFile>(); if (File.lamps == null) File.lamps = Array.Empty<LampFile>(); if (File.arches == null) File.arches = Array.Empty<ArchFile>();
            int k = 0;
            foreach (var l in File.lamps) { if (Lamps.Count >= MaxLamps) break; float sd = Rnd(k++, 3); Lamps.Add(new Lamp { Pos = new Vector4(l.x, l.y, l.z, Mathf.Max(0.5f, l.r)), Rgb = LampColour(l), At = 0.05f + 0.8f * sd, Seed = sd * 40, Tag = l.tag ?? "" }); }
            bool far = false; foreach (var l in File.layers) { if (string.IsNullOrEmpty(l.card)) continue; if (l.z > 180) far = true; AddLayer(l, width, ref k); }
            if (!far && act != ActId.Crossing) for (int i = 0; i < 3; i++) StandIn(1, -420 + i * 60, 0, 330 - i * 80, width + 840, 34 - i * 8, 7 + i, 0);
            if (File.layers.Length == 0 && (act == ActId.Marsh || act == ActId.Coast)) for (int i = 0; i < 9; i++) StandIn(2, i * width / 8f - 6, -0.3f, i % 2 == 0 ? 5 : -3.5f, 13, 3.6f, i, 0.8f);
            foreach (var g in File.grounds) AddGround(g);
            MakeShore(width);
        }
        static Vector3 LampColour(LampFile l)
        {
            if (l.tag != null && (l.tag.Contains("neon") || l.tag.Contains("sign"))) return Light0.C("ff3aa6", 2.6f); if (l.tag != null && l.tag.Contains("green")) return Light0.C("5affa0", 2f); if (l.tag != null && l.tag.Contains("red")) return Light0.C("ff4030", 2.2f);
            return Vector3.Lerp(Light0.C("cfe0ff", 1.9f), Light0.C("ffa648", 2.5f), Mathf.Clamp01(l.warm));
        }
        void AddLayer(LayerFile l, float width, ref int k)
        {
            var col = Art.Load<Texture2D>("Cards/" + l.card + "_col"); if (col == null && !(l.z >= 60 && l.w > 50 && l.y < 1) && !l.card.Contains("reed")) return;    // only the far land gets a stand-in; a missing prop is simply not there yet
            var nrm = Art.Load<Texture2D>("Cards/" + l.card + "_nrm"); var ext = Art.Load<Texture2D>("Cards/" + l.card + "_ext");
            float w = l.w > 0 ? l.w : 8, h = col != null ? w * Art.Aspect(l.card, col) : w * 0.4f; int from = 0, to = Mathf.Max(1, l.repeat); float step = Mathf.Max(0.5f, w + l.gap);
            if (l.repeat > 1 && l.z > 90) { float half = 74f * (1 + l.z / 108f); while (l.x + from * step > -half && from > -40) from--; while (l.x + to * step < width + half && to < 60) to++; }   // the horizon has no ends
            for (int i = from; i < to; i++)
            {
                float r1 = Rnd(i + k * 7, l.z), r2 = Rnd(i * 3 + k, l.x); bool flip = l.flip ^ ((i & 1) != 0); float jx = (r1 - 0.5f) * l.jitter, s = 1 + (r2 - 0.5f) * 0.24f * Mathf.Min(1, l.jitter * 0.3f);
                Make(col, nrm, ext, 0, new Vector3(l.x + i * step + jx, l.y, l.z), w * s, h * s, flip, l, Rnd(k++, 9));
            }
        }
        void StandIn(int kind, float x, float y, float z, float w, float h, int seed, float sway) { Make(null, null, null, kind, new Vector3(kind == 1 ? x + w * 0.5f : x, y, z), w, h, false, new LayerFile { sway = sway, tag = "standin" }, Rnd(seed, 5)); }
        void Make(Texture2D col, Texture2D nrm, Texture2D ext, int kind, Vector3 at, float w, float h, bool flip, LayerFile l, float seed)
        {
            var o = new GameObject(string.IsNullOrEmpty(l.card) ? "Stand-in" : l.card); o.transform.SetParent(_root, false); o.transform.position = at; o.AddComponent<MeshFilter>().sharedMesh = _quad; var r = o.AddComponent<MeshRenderer>(); var m = new Material(_card) { hideFlags = HideFlags.DontSave }; _made.Add(m); _made.Add(o);
            if (col == null && kind == 0) kind = l.sway > 0.3f && w < 30 ? 2 : 1;
            if (col != null) m.SetTexture(Col, col); if (nrm != null) m.SetTexture(Nrm, nrm); if (ext != null) m.SetTexture(Ext, ext);
            bool front = at.z < -0.5f; string tag = l.tag ?? ""; float spin = tag.Contains("sails") ? 0.16f : tag.Contains("spin") ? 0.4f : 0, bob = tag == "boat" ? 1 : tag.Contains("ship") ? 0.3f : tag.Contains("buoy") ? 2.2f : 0, sway = l.sway; if (tag.Contains("smoke")) sway = Mathf.Max(sway, 1.4f);
            bool soft = front || tag.Contains("smoke") || tag == "cloud"; m.SetFloat("_Src", soft ? (float)BlendMode.SrcAlpha : 1); m.SetFloat("_Dst", soft ? (float)BlendMode.OneMinusSrcAlpha : 0); m.SetFloat("_A2C", soft ? 0 : 1); m.renderQueue = !soft ? 2450 : !front && at.z > 6 ? 2600 : 3000;   // far soft things before the tree (2940), which does not write depth: a cloud once cut it in two
            m.SetVector(SizeId, new Vector4(w, h, flip ? -1 : 1, seed)); m.SetVector(Anim, new Vector4(sway, spin, bob, l.blur > 0 ? l.blur : front ? 0.8f : 0)); m.SetVector(Opt, new Vector4(l.glow, nrm != null && ext != null ? 1 : 0, kind, Mathf.Min(1.2f, w * 0.05f))); m.SetVector(Shift, Vector4.zero);
            var c = Hex(l.tint); if (front) c = new Color(c.r * 0.72f, c.g * 0.72f, c.b * 0.76f, c.a); m.SetColor(Tint, c); m.SetVector(LampIx, Nearest(at + new Vector3(0, h * 0.5f, 0), Mathf.Max(w, h) * 0.5f));
            r.sharedMaterial = m; r.shadowCastingMode = l.shadow && at.z < 80 && at.z > -3 && !soft ? ShadowCastingMode.TwoSided : ShadowCastingMode.Off; r.receiveShadows = true; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            float pad = Mathf.Max(w, h) * (spin != 0 ? 0.5f : 0.12f) + 1; r.localBounds = new Bounds(new Vector3(0, h * 0.5f, 0), new Vector3(w + pad * 2, h + pad * 2, 1)); o.layer = 0;
            var card = new Card { T = o.transform, R = r, M = m, Tag = tag, At = at, W = w, H = h, Sway = sway, Seed = seed, Front = front }; Cards.Add(card); if (tag == "swell" || tag == "wave" || tag == "whale" || tag == "cloud") Movers.Add(card);
        }
        Vector4 Nearest(Vector3 at, float half)
        {
            var ix = new Vector4(-1, -1, -1, -1); var d = new Vector4(1e9f, 1e9f, 1e9f, 1e9f);
            for (int i = 0; i < Lamps.Count; i++)
            {
                Vector3 p = Lamps[i].Pos; float q = Mathf.Max(0, Vector2.Distance(p, at) - half) + Mathf.Abs(p.z - at.z) * 0.8f; if (q > Lamps[i].Pos.w * 2.2f) continue;
                for (int j = 0; j < 4; j++) if (q < d[j]) { for (int m = 3; m > j; m--) { d[m] = d[m - 1]; ix[m] = ix[m - 1]; } d[j] = q; ix[j] = i; break; }
            }
            return ix;
        }
        void AddGround(GroundFile g)
        {
            var col = string.IsNullOrEmpty(g.tex) ? null : Art.Load<Texture2D>("Cards/" + g.tex + "_col"); var nrm = string.IsNullOrEmpty(g.tex) ? null : Art.Load<Texture2D>("Cards/" + g.tex + "_nrm"); Grounds.Add(g);
            float len = g.x1 - g.x0; if (len <= 0 || g.z1 <= g.z0) return; int n = Mathf.Clamp(Mathf.CeilToInt(len / 14f), 1, 40);
            for (int i = 0; i < n; i++)
            {
                float a = g.x0 + len * i / n, b = g.x0 + len * (i + 1) / n; var mesh = new Mesh { name = "Ground", hideFlags = HideFlags.DontSave }; mesh.vertices = new[] { new Vector3(a, g.y, g.z0), new Vector3(b, g.y, g.z0), new Vector3(b, g.y, g.z1), new Vector3(a, g.y, g.z1) }; mesh.triangles = new[] { 0, 2, 1, 0, 3, 2 }; mesh.RecalculateBounds();
                var o = new GameObject("Ground"); o.transform.SetParent(_root, false); o.layer = 4; o.AddComponent<MeshFilter>().sharedMesh = mesh; var r = o.AddComponent<MeshRenderer>(); var m = new Material(_ground) { hideFlags = HideFlags.DontSave }; _made.Add(m); _made.Add(o); _made.Add(mesh);
                if (col != null) m.SetTexture(Col, col); if (nrm != null) m.SetTexture(Nrm, nrm); m.SetVector("_Rect", new Vector4(g.x0, g.x1, g.z0, g.z1)); m.SetVector("_Par", new Vector4(Mathf.Max(0.5f, g.tile), g.edge, g.wet, col != null && nrm != null ? 1 : 0)); m.SetColor(Tint, Hex(g.tint)); m.SetVector(LampIx, Nearest(new Vector3((a + b) * 0.5f, g.y, (g.z0 + g.z1) * 0.5f), 7));
                r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            }
        }
        /// A small map of the water: where things stand in it and where the ground begins, for foam, dark feet and shallows.
        void MakeShore(float width)
        {
            const int W = 256, H = 64; float x0 = -50, x1 = width + 50, z0 = -14, z1 = 82; ShoreRect = new Vector4(x0, z0, 1 / (x1 - x0), 1 / (z1 - z0)); var r = new float[W * H]; var g = new float[W * H];
            foreach (var c in Cards)
            {
                if (c.At.y > 0.25f || c.At.z > z1 || c.At.z < z0 || c.Tag == "standin" && c.W > 60) continue; float rr = c.W * 0.40f;
                for (int j = 0; j < H; j++) { float z = z0 + (j + 0.5f) / H * (z1 - z0), dz = z - c.At.z; if (Mathf.Abs(dz) > 5) continue; float a = Mathf.Exp(-dz * dz * (dz < 0 ? 0.45f : 1.2f)); for (int i = 0; i < W; i++) { float x = x0 + (i + 0.5f) / W * (x1 - x0), dx = Mathf.Max(0, Mathf.Abs(x - c.At.x) - rr); if (dx > 3) continue; int q = j * W + i; r[q] = Mathf.Max(r[q], a * Mathf.Exp(-dx * dx * 0.8f) * (c.Sway > 0.2f ? 0.6f : 0.85f)); } }
            }
            foreach (var d in Grounds) for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { float z = z0 + (j + 0.5f) / H * (z1 - z0), x = x0 + (i + 0.5f) / W * (x1 - x0); float e = Mathf.Max(Mathf.Max(d.z0 - z, z - d.z1), Mathf.Max(d.x0 - x, x - d.x1)); g[j * W + i] = Mathf.Max(g[j * W + i], Mathf.Exp(-Mathf.Max(0, e + 0.6f) * 0.55f)); }
            var px = new Color32[W * H]; for (int i = 0; i < px.Length; i++) px[i] = new Color32((byte)(Mathf.Clamp01(r[i]) * 255), (byte)(Mathf.Clamp01(g[i]) * 255), 0, 255);
            if (Shore == null) Shore = new Texture2D(W, H, TextureFormat.RGBA32, false, true) { name = "Shore", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; Shore.SetPixels32(px); Shore.Apply(false); Shader.SetGlobalTexture("_ShoreTex", Shore); Shader.SetGlobalVector("_ShoreRect", ShoreRect);
        }
    }
}
