using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// The home tree: the upgrade screen as a place in the world. Stands at the landward end of Maud's pier in every act.
    ///
    /// For the HUD:   Focused, AnchorScreen(u), Tapped, FocusChanged, MoveFocus(dir), TapFocused(), FocusOn(u), PlaceOf(u)
    /// For the flock: PerchX/Y/Z are handed to FlockSim here, best places first, so three birds sit together and ten thousand are leaves.
    /// The picture: Resources/Cards/tree/ (models/tree/roost.blood), places on real twigs in Cards/tree/places.json (models/tree/places.py).
    public sealed partial class TreeView : Module
    {
        /// Where the trunk meets the ground.
        public static readonly Vector2 Foot = new Vector2(-14f, 0.3f);
        public const float CardZ = 2f, Tall = 16f;

        // ---------------------------------------------------------------- for the HUD
        public UpgradeDef Focused { get; private set; }
        /// A roost was clicked, tapped, or chosen with TapFocused.
        public event Action<UpgradeDef> Tapped;
        public event Action<UpgradeDef> FocusChanged;
        /// Pointer is close enough to a roost to press it.
        public bool PointerOnRoost { get; private set; }
        /// Screen pixels (bottom left origin) of the middle of this roost's birds, wind and all.
        public Vector2 AnchorScreen(UpgradeDef u)
        {
            int i = IndexOf(u); if (i < 0) return new Vector2(-1e4f, -1e4f);
            return D.Rig.PlaneToScreen(Flat(new Vector3(cur[i].x, cur[i].y + tallOf[(int)u.Bird] * 0.5f, CardZ)));
        }
        /// World place of this roost.
        public Vector2 PlaceOf(UpgradeDef u) { int i = IndexOf(u); return i < 0 ? Foot : (Vector2)cur[i]; }
        public void FocusOn(UpgradeDef u) { if (u == Focused) return; Focused = u; FocusChanged?.Invoke(u); }
        public void TapFocused() { if (Focused != null) Press(Focused); }
        /// Keys and gamepad: step to the next roost in a direction (y up).
        public void MoveFocus(Vector2 dir)
        {
            if (dir.sqrMagnitude < 1e-4f || ups == null) return; dir.Normalize(); keysFocus = true;
            if (Focused == null || !Shown(IndexOf(Focused))) { FocusOn(Best()); return; }
            Vector2 from = cur[IndexOf(Focused)]; UpgradeDef best = null; float bs = 1e9f;
            for (int i = 0; i < ups.Count; i++)
            {
                if (ups[i] == Focused || !Shown(i)) continue;
                Vector2 v = (Vector2)cur[i] - from; float along = Vector2.Dot(v, dir); if (along < 0.15f) continue;
                float across = Mathf.Abs(v.x * dir.y - v.y * dir.x); if (across > along * 2.4f) continue;
                float s = along + across * 2.1f; if (s < bs) { bs = s; best = ups[i]; }
            }
            if (best != null) FocusOn(best);
        }
        UpgradeDef Best()
        {   // the cheapest thing you can have, or anything at all
            UpgradeDef best = null; double c = double.MaxValue; bool can = false;
            for (int i = 0; i < ups.Count; i++)
            {
                if (!Shown(i)) continue; bool b = G.CanBuy(ups[i]); double k = G.CostOf(ups[i]);
                if (best == null || (b && !can) || (b == can && k < c)) { best = ups[i]; c = k; can = b; }
            }
            return best;
        }
        void Press(UpgradeDef u) { FocusOn(u); pressT = 1; Tapped?.Invoke(u); }

        // ---------------------------------------------------------------- the picture
        [Serializable] sealed class CardData { public string name; public float x, y, w, h; }
        [Serializable] sealed class Places
        {
            public List<CardData> cards = new List<CardData>();
            public float[] ax, ay, az; public int[] ab;       // roosts: places on real twigs, and the branch each one belongs to
            public float[] fx, fy;                            // low places: the bench, the lantern, a root, the sign
            public float[] lx, ly;                            // the top boughs, for those who lead tonight
            public float[] px, py, pz; public int[] pb;       // everywhere else a bird could sit, best first
        }
        sealed class Prop
        {
            public string Name; public Texture2D Col; public MaterialPropertyBlock Block = new MaterialPropertyBlock();
            public Vector3 At; public float W, H, X0, Y0; public bool Bends; public float Glow, Hang; public int Order; public Material Mat;
        }
        Places data; readonly List<Prop> props = new List<Prop>(); Material matCard, matSprite; Mesh quad;
        Prop nest, feather, swing, lantern; float time, wind = 0.5f; bool any;

        static readonly int IdCol = Shader.PropertyToID("_Col"), IdNrm = Shader.PropertyToID("_Nrm"), IdExt = Shader.PropertyToID("_Ext"), IdRect = Shader.PropertyToID("_Rect"), IdCard = Shader.PropertyToID("_Card"),
            IdWind = Shader.PropertyToID("_TreeWind"), IdDip = Shader.PropertyToID("_TreeDip"), IdFocus = Shader.PropertyToID("_TreeFocus"), IdLamp = Shader.PropertyToID("_TreeLamp"), IdWorldWind = Shader.PropertyToID("_Wind");

        public override void Init(Director d)
        {
            base.Init(d);
            var t = Resources.Load<TextAsset>("Cards/tree/places"); if (t != null) try { data = JsonUtility.FromJson<Places>(t.text); } catch (Exception e) { Debug.LogWarning("TreeView: places unreadable: " + e.Message); }
            if (data == null || data.ax == null || data.ax.Length == 0) data = Guess();
            matCard = Mat("TreeCard"); matSprite = Mat("TreeSprite"); if (matSprite != null) matSprite.SetTexture("_Atlas", Atlas());
            quad = new Mesh { name = "tree card", hideFlags = HideFlags.DontSave };
            quad.vertices = new[] { new Vector3(-0.5f, 0), new Vector3(0.5f, 0), new Vector3(-0.5f, 1), new Vector3(0.5f, 1) }; quad.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(0, 1), new Vector2(1, 1) };
            quad.triangles = new[] { 0, 2, 1, 1, 2, 3 }; quad.bounds = new Bounds(Vector3.zero, Vector3.one * 60);
            // back to front
            AddProp("post", -12.85f, -0.3f, 2.65f, 0, false); var far = AddProp("post", 19.5f, -0.3f, 2.65f, 0, false); if (far != null) { far.W *= 0.82f; far.H *= 0.82f; far.X0 *= 0.82f; far.Y0 *= 0.82f; }
            AddProp("oak", 0, 0, CardZ, 1, true);
            nest = AddProp("nest", 0, 0, 1.95f, 2, false, keep: false); feather = AddProp("feather", 0, 0, 1.95f, 2, false, keep: false);
            swing = AddProp("swing", 0, 0, 1.92f, 3, false);
            AddProp("bench", -4.35f, 0.16f, 1.6f, 4, false);
            lantern = AddProp("lantern", 1.95f, 0.36f, 1.4f, 5, false);
            AddProp("notebook", 3.15f, 0.22f, 1.3f, 6, false);
            AddProp("bank", 0, 0, 1.0f, 7, false);
            InitRoosts(); InitPerches(); InitMarks();
        }
        static Material Mat(string name)
        {
            var sh = Resources.Load<Shader>(name) ?? Shader.Find("Starlings/" + name); if (sh == null) { Debug.LogWarning("TreeView: shader missing: " + name); return null; }
            return new Material(sh) { hideFlags = HideFlags.DontSave, name = name };
        }
        Prop AddProp(string name, float x, float y, float z, int order, bool bends, bool keep = true)
        {
            var col = Resources.Load<Texture2D>("Cards/tree/" + name + "_col"); if (col == null || matCard == null) return null;
            CardData cd = null; foreach (var c in data.cards) if (c.name == name) cd = c;
            if (cd == null) return null;
            var p = new Prop { Name = name, Col = col, W = cd.w, H = cd.h, X0 = cd.x, Y0 = cd.y, Bends = bends, Order = order, At = new Vector3(Foot.x + x, Foot.y + y, z) };
            col.wrapMode = TextureWrapMode.Clamp;
            p.Mat = new Material(matCard) { hideFlags = HideFlags.DontSave, renderQueue = 2940 + order }; p.Mat.SetTexture(IdCol, col);
            var n = Resources.Load<Texture2D>("Cards/tree/" + name + "_nrm"); var e = Resources.Load<Texture2D>("Cards/tree/" + name + "_ext");
            if (n != null) p.Mat.SetTexture(IdNrm, n); if (e != null) p.Mat.SetTexture(IdExt, e);
            if (keep) props.Add(p); any = true; return p;
        }
        void OnDestroy()
        {
            foreach (var p in props) if (p.Mat) Destroy(p.Mat); if (nest != null && nest.Mat) Destroy(nest.Mat); if (feather != null && feather.Mat) Destroy(feather.Mat);
            if (matCard) Destroy(matCard); if (matSprite) Destroy(matSprite); if (quad) Destroy(quad); if (marks) Destroy(marks); if (atlas) Destroy(atlas);
        }

        /// Until the picture arrives: plausible places in the shape of a crown.
        static Places Guess()
        {
            var p = new Places(); var r = new System.Random(7); int n = 64; p.ax = new float[n]; p.ay = new float[n]; p.az = new float[n]; p.ab = new int[n];
            for (int i = 0; i < n; i++) { float a = i * 2.39996f, q = Mathf.Sqrt((i + 0.5f) / n); p.ax[i] = 3f + Mathf.Cos(a) * q * 7f; p.ay[i] = 9f + Mathf.Sin(a) * q * 5.6f; p.ab[i] = i / 6; }
            p.fx = new[] { -5.2f, -3.6f, 1.95f, 0.7f, 5.9f, 3.2f }; p.fy = new[] { 2.1f, 2.1f, 1.9f, 3.0f, 1.2f, 1.2f }; p.lx = new[] { 5f, 3.6f, 6.6f, 2.4f, 7.8f }; p.ly = new[] { 14.8f, 14.2f, 14f, 13.2f, 12.8f };
            int m = 6000; p.px = new float[m]; p.py = new float[m]; p.pz = new float[m]; p.pb = new int[m];
            for (int i = 0; i < m; i++) { double a = r.NextDouble() * 6.2832, q = Math.Sqrt(r.NextDouble()); p.px[i] = 3f + (float)(Math.Cos(a) * q * 7.4); p.py[i] = 9.3f + (float)(Math.Sin(a) * q * 6.2); p.pz[i] = r.NextDouble() < 0.6 ? -0.08f : 0.1f; }
            return p;
        }

        // ---------------------------------------------------------------- wind and dips: the same sums as TreeCard.shader
        readonly Vector4[] dip = new Vector4[8]; readonly float[] dipT = new float[8], dipA = new float[8]; int dipAt;
        Vector2 Bend(float wx, float wy)
        {
            float t = time, k = wind, x = wx - Foot.x, y = wy - Foot.y, h = y < 0 ? 0 : y > 16 ? 1 : y / 16;
            float reach = (Mathf.Abs(x - y * 0.30f) - 0.8f) / 7f + h * 0.45f; reach = reach < 0 ? 0 : reach > 1 ? 1 : reach; reach *= Mathf.Sqrt(reach);
            float g = Mathf.Sin(t * 0.83f + y * 0.05f) * 0.6f + Mathf.Sin(t * 1.61f + 1.7f) * 0.3f + 0.35f;
            float dx = k * (h * h * 0.24f * g + reach * 0.055f * Mathf.Sin(t * 1.9f + x * 0.8f + y * 0.55f)), dy = k * reach * 0.075f * Mathf.Sin(t * 1.37f + x * 0.52f - y * 0.21f + 1.3f);
            for (int i = 0; i < 8; i++) { if (dip[i].w == 0) continue; float qx = wx - dip[i].x, qy = wy - dip[i].y, r = dip[i].z; dy -= dip[i].w * Mathf.Exp(-(qx * qx + qy * qy) / (r * r)); }
            return new Vector2(dx, dy);
        }
        /// A bough takes a weight: drops, comes back, settles.
        public void Dip(Vector2 at, float radius, float drop) { int i = dipAt; dipAt = (dipAt + 1) & 7; dip[i] = new Vector4(at.x, at.y, Mathf.Max(0.2f, radius), 0); dipT[i] = 0; dipA[i] = drop * (D.O.ReducedMotion ? 0.4f : 1f); }
        void TickDips(float dt)
        {
            for (int i = 0; i < 8; i++)
            {
                if (dipA[i] == 0) continue; dipT[i] += dt; float t = dipT[i]; float s = Mathf.Exp(-t * 2.6f) * Mathf.Sin(t * 9.2f + 0.35f) * 1.25f;
                if (t > 2.4f) { dipA[i] = 0; s = 0; } var d = dip[i]; d.w = dipA[i] * s; dip[i] = d;
            }
        }
        /// A place at depth z as the flock plane would show it from this camera, for screen sums.
        Vector2 Flat(Vector3 p) { var c = D.Cam.transform.position; float s = -c.z / Mathf.Max(0.5f, p.z - c.z); return new Vector2(c.x + (p.x - c.x) * s, c.y + (p.y - c.y) * s); }

        // ---------------------------------------------------------------- every frame
        bool inView;
        public override void Tick(float dt)
        {
            time += dt; var w = Shader.GetGlobalVector(IdWorldWind); float want = Mathf.Clamp(w.x <= 0 ? 0.55f : w.x, 0.25f, 2.2f); if (D.O.ReducedMotion) want *= 0.3f; wind = Mathf.Lerp(wind, want, 1 - Mathf.Exp(-dt * 0.8f));
            TickDips(dt); pressT = Mathf.Max(0, pressT - dt * 3.5f);
            inView = D.Rig.Left < Foot.x + 16f + D.Rig.ViewHeight * 0.1f;
            TickPerches(dt);
            TickRoosts(dt);
            if (inView) { DrawCards(); }
            TickMarks(dt);
        }

        void DrawCards()
        {
            if (!any) return;
            float dusk = Shader.GetGlobalFloat("_Dusk"), flick = 0.90f + 0.10f * Mathf.PerlinNoise(time * 5.3f, 0.2f) + 0.05f * Mathf.Sin(time * 17f) * Mathf.PerlinNoise(time * 2f, 4f), lit = Mathf.Lerp(0.35f, 1f, Mathf.SmoothStep(0, 1, dusk * 1.6f)) * flick;
            Shader.SetGlobalVector(IdWind, new Vector4(time, wind, Foot.x, Foot.y)); Shader.SetGlobalVectorArray(IdDip, dip);
            Shader.SetGlobalVector(IdLamp, new Vector4(Foot.x + 1.95f, Foot.y + 1.0f, 5.2f, lantern != null ? lit * 1.5f : 0));
            Vector4 f = Vector4.zero; if (focusLight > 0.01f) f = new Vector4(focusAt.x, focusAt.y, 1.5f + 0.1f * Mathf.Sin(time * 2.2f), focusLight * 0.75f); Shader.SetGlobalVector(IdFocus, f);
            for (int i = 0; i < props.Count; i++)
            {
                var p = props[i]; Matrix4x4 m;
                if (p.Bends) { m = Matrix4x4.Translate(new Vector3(0, 0, p.At.z)); p.Mat.SetVector(IdRect, new Vector4(p.At.x + p.X0, p.At.y + p.Y0, p.W, p.H)); p.Mat.SetVector(IdCard, new Vector4(1, 0, 1, 1)); }
                else if (p == swing)
                {   // hangs from the long limb, and somebody has just got off it
                    var top = new Vector2(p.At.x + p.X0 + p.W * 0.5f, p.At.y + p.Y0 + p.H); top += Bend(top.x, top.y); float a = (Mathf.Sin(time * 1.28f) * 2.1f + Mathf.Sin(time * 0.41f) * 1.2f) * wind + 0.8f * wind;
                    m = Matrix4x4.TRS(new Vector3(top.x, top.y, p.At.z), Quaternion.Euler(0, 0, a), Vector3.one) * Matrix4x4.Translate(new Vector3(0, -p.H, 0)); p.Mat.SetVector(IdRect, new Vector4(0, 0, p.W, p.H)); p.Mat.SetVector(IdCard, new Vector4(0, 0, 1, 1));
                }
                else { m = Matrix4x4.Translate(new Vector3(p.At.x + p.X0 + p.W * 0.5f, p.At.y + p.Y0, p.At.z)); p.Mat.SetVector(IdRect, new Vector4(0, 0, p.W, p.H)); p.Mat.SetVector(IdCard, new Vector4(0, p == lantern ? lit : 0, 1, 1)); }
                var rp = new RenderParams(p.Mat) { worldBounds = new Bounds(new Vector3(Foot.x + 3, 7, 0), new Vector3(60, 40, 20)), layer = 0, shadowCastingMode = p.Order == 7 ? UnityEngine.Rendering.ShadowCastingMode.Off : UnityEngine.Rendering.ShadowCastingMode.On, receiveShadows = true };
                Graphics.RenderMesh(rp, quad, 0, m);
            }
        }
        /// Nests and feathers: small copies of one card. Each needs its own block, kept in a pool.
        readonly List<MaterialPropertyBlock> blocks = new List<MaterialPropertyBlock>(); int blockAt;
        void DrawSmall(Prop p, Vector3 at, float height, float angle, float fade, float dim, bool hang)
        {
            if (p == null || fade < 0.02f) return; while (blocks.Count <= blockAt) blocks.Add(new MaterialPropertyBlock()); var b = blocks[blockAt++];
            float w = height * p.W / p.H; b.SetVector(IdRect, new Vector4(0, 0, w, height)); b.SetVector(IdCard, new Vector4(0, 0, fade, dim));
            var m = Matrix4x4.TRS(at, Quaternion.Euler(0, 0, angle), Vector3.one); if (hang) m *= Matrix4x4.Translate(new Vector3(0, -height, 0));
            var rp = new RenderParams(p.Mat) { worldBounds = new Bounds(at, Vector3.one * 6), layer = 0, matProps = b }; Graphics.RenderMesh(rp, quad, 0, m);
        }
    }
}
