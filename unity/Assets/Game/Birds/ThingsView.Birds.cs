using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;
namespace Starlings
{
    // Lone birds and rival flocks go to the flock view (same paint, same wings). The falcon is ours.
    public sealed partial class ThingsView
    {
        int slotN; const int FalconKind = 13, Kinds = 14, Lods = 4, BatchMax = 250;      // lods 0,1,2 flying, 3 standing
        sealed class Batch { public Mesh mesh; public Material mat; public Matrix4x4 fix = Matrix4x4.identity; public bool fallback; public readonly Matrix4x4[] m = new Matrix4x4[BatchMax]; public readonly Vector4[] a = new Vector4[BatchMax], b = new Vector4[BatchMax]; public int n; public MaterialPropertyBlock block; }
        readonly Batch[] batches = new Batch[Kinds * Lods]; Shader birdShader; Mesh codeBird, codeFalcon, codePerch;
        static readonly int IdA = Shader.PropertyToID("_FxA"), IdB = Shader.PropertyToID("_FxB");
        static readonly Color[] KindTint =
        {
            new Color(.055f,.055f,.075f), new Color(.42f,.30f,.24f), new Color(.075f,.065f,.06f), new Color(.06f,.09f,.20f), new Color(.52f,.36f,.12f), new Color(.08f,.15f,.12f), new Color(.40f,.33f,.27f),
            new Color(.07f,.07f,.09f), new Color(.72f,.74f,.78f), new Color(.30f,.26f,.22f), new Color(.58f,.44f,.28f), new Color(.72f,.34f,.36f), new Color(.92f,.91f,.88f), new Color(.17f,.19f,.24f)
        };
        static readonly float[] KindSpan = { 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2.7f };   // the flock view scales its own kinds

        static string KindName(int k) => k == FalconKind ? "falcon" : ((BirdKind)k).ToString().ToLowerInvariant();

        Batch GetBatch(int kind, int lod)
        {
            int id = kind * Lods + lod; var b = batches[id]; if (b != null) return b;
            b = batches[id] = new Batch { block = new MaterialPropertyBlock() };
            Texture tex = null, nrm = null; Vector4 st = new Vector4(1, 1, 0, 0);
            string name = KindName(kind);
            for (int tr = 0; tr < 3 && !b.mesh; tr++)
            {
                string path = lod == 3 ? (tr > 0 ? null : $"Birds/{name}_perch") : $"Birds/{name}_l{(tr == 0 ? lod : tr == 1 ? 1 : 0)}"; if (path == null) break;
                var go = Resources.Load<GameObject>(path); if (!go) continue; var mf = go.GetComponentInChildren<MeshFilter>(true); if (!mf || !mf.sharedMesh) continue;
                b.mesh = mf.sharedMesh; b.fix = go.transform.worldToLocalMatrix * mf.transform.localToWorldMatrix; var r = mf.GetComponent<MeshRenderer>(); var m = r ? r.sharedMaterial : null;
                if (m) { tex = Grab(m, "baseColorTexture", "_BaseMap", "_MainTex", out st); nrm = Grab(m, "normalTexture", "_BumpMap", "_NormalMap", out _); }
            }
            if (!b.mesh)
            {
                b.fallback = true;
                if (lod == 3) b.mesh = codePerch ? codePerch : codePerch = CodePerch(); else if (kind == FalconKind) b.mesh = codeFalcon ? codeFalcon : codeFalcon = CodeBird(true); else b.mesh = codeBird ? codeBird : codeBird = CodeBird(false);
            }
            b.mat = new Material(birdShader) { enableInstancing = true, hideFlags = HideFlags.DontSave }; b.mat.SetFloat("_HasTex", tex ? 1 : 0); b.mat.SetFloat("_Perch", lod == 3 ? 1 : 0);
            if (tex) { b.mat.SetTexture("_BaseMap", tex); b.mat.SetVector("_BaseMap_ST", st); } if (nrm) b.mat.SetTexture("_NrmMap", nrm);
            return b;
        }
        static Texture Grab(Material m, string a, string b, string c, out Vector4 st)
        {
            st = new Vector4(1, 1, 0, 0); foreach (var n in new[] { a, b, c }) if (m.HasProperty(n)) { var t = m.GetTexture(n); if (t) { var s = m.GetTextureScale(n); var o = m.GetTextureOffset(n); st = new Vector4(s.x, s.y, o.x, o.y); return t; } }
            return null;
        }

        /// One flying bird. (fx,fy) is where the beak points on the flock plane, turn leans the nose to (-) or from (+) the viewer, roll shows the back (+) or the belly (-).
        void Bird(int kind, float x, float y, float z, float fx, float fy, float turn, float roll, float span, float wing, float glide, float fold, float fade, float call)
        {
            if (fade <= 0.01f) return; if (kind != FalconKind) { float fl = 5f / Mathf.Sqrt(fx * fx + fy * fy + 1e-4f); D.Birds.DrawFlying(new Vector3(x, y, z), new Vector3(fx * fl, fy * fl, turn * 5f), (BirdKind)kind, span * Fx.Out(fade), wing, glide, roll, 0, ++slotN); return; }
            float vh = D.Rig.ViewHeight, px = span / vh; int lod = px > .11f ? 0 : px > .035f ? 1 : 2; var b = GetBatch(kind, lod);
            float l = Mathf.Sqrt(fx * fx + fy * fy); if (l < 1e-4f) { fx = 1; fy = 0; } else { fx /= l; fy /= l; }
            float sg = fx < 0 ? -1 : 1; var up = new Vector3(-fy * sg, fx * sg, 0); var f = new Vector3(fx, fy, turn).normalized; up = (up - f * Vector3.Dot(up, f)).normalized; var side = Vector3.Cross(up, f);
            float c = Mathf.Cos(roll), s = Mathf.Sin(roll) * sg; var up2 = up * c + side * s; if (up2.z * roll > 0) up2 = up * c - side * s; var sd2 = Vector3.Cross(up2, f);
            Push(b, kind, new Vector3(x, y, z), sd2 * span, up2 * span, f * span, new Vector4(wing, glide, fold, fade), call);
        }
        /// A standing bird, feet at x,y. face 1 right, -1 left.
        void Perched(int kind, float x, float y, float z, float face, float height, float lean, float fade, float call)
        {
            if (fade <= 0.01f) return; if (kind != FalconKind) { D.Birds.DrawPerched(++slotN, new Vector3(x, y, z), face, (BirdKind)kind, height * Fx.Out(fade), T + slotN * 3.7f); return; }
            var b = GetBatch(kind, 3); float c = Mathf.Cos(lean) * height, s = Mathf.Sin(lean) * height; float dir = b.fallback ? face : -face;   // glTF import mirrors X
            Push(b, kind, new Vector3(x, y, z), new Vector3(c * dir, s, 0), new Vector3(-s * dir, c, 0), new Vector3(0, 0, height * dir), new Vector4(0, 1, 0, fade), call);
        }
        void Push(Batch b, int kind, Vector3 p, Vector3 X, Vector3 Y, Vector3 Z, Vector4 a, float call)
        {
            if (b.n >= BatchMax) Flush(b); var m = new Matrix4x4(X, Y, Z, new Vector4(p.x, p.y, p.z, 1)); b.m[b.n] = m * b.fix; b.a[b.n] = a;
            var t = KindTint[kind]; b.b[b.n] = b.mat.GetFloat("_HasTex") > .5f ? new Vector4(1, 1, 1, call) : new Vector4(t.r, t.g, t.b, call); b.n++;
        }
        void Flush(Batch b)
        {
            if (b.n == 0) return; b.block.SetVectorArray(IdA, b.a); b.block.SetVectorArray(IdB, b.b);
            Graphics.DrawMeshInstanced(b.mesh, 0, b.mat, b.m, b.n, b.block, ShadowCastingMode.Off, false, 0); b.n = 0;
        }
        void FlushBirds() { for (int i = 0; i < batches.Length; i++) if (batches[i] != null) Flush(batches[i]); }

        // ---- meshes made in code, used until the painted ones are in ------------------------------------------------------
        static Mesh CodeBird(bool falcon)
        {
            var v = new List<Vector3>(); var c = new List<Color>(); var t = new List<int>(); const int S = 8;
            float[] z = { .27f, .235f, .20f, .15f, .06f, -.06f, -.16f, -.22f }, r = { .006f, .016f, .040f, .046f, .062f, .056f, .030f, .016f }; if (falcon) for (int i = 0; i < r.Length; i++) r[i] *= 1.05f;
            for (int i = 0; i < z.Length; i++) for (int j = 0; j < S; j++) { float a = j * 6.2832f / S; v.Add(new Vector3(Mathf.Cos(a) * r[i], Mathf.Sin(a) * r[i] * .92f + (i < 4 ? .012f : 0), z[i])); float g = Mathf.Sin(a) < -.2f && falcon ? 2.6f : i < 2 ? 2.2f : 1f; c.Add(new Color(g, g, g)); }
            for (int i = 0; i < z.Length - 1; i++) for (int j = 0; j < S; j++) { int a = i * S + j, b = i * S + (j + 1) % S, d = a + S, e = b + S; t.Add(a); t.Add(b); t.Add(d); t.Add(b); t.Add(e); t.Add(d); }
            float[] sp = { .04f, .12f, .22f, .32f, .42f, .50f }, le = falcon ? new[] { .10f, .135f, .15f, .10f, .0f, -.13f } : new[] { .09f, .12f, .125f, .085f, .01f, -.085f }, te = falcon ? new[] { -.08f, -.07f, -.05f, -.07f, -.11f, -.15f } : new[] { -.09f, -.085f, -.06f, -.07f, -.09f, -.10f };
            for (int s = -1; s <= 1; s += 2)
            {
                int o = v.Count; for (int i = 0; i < sp.Length; i++) for (int k = 0; k < 3; k++) { v.Add(new Vector3(sp[i] * s, .012f + (k == 1 ? .012f : 0) * (1 - i * .15f), Mathf.Lerp(le[i], te[i], k * .5f))); float g = k == 2 ? 1.5f : 1f; c.Add(new Color(g, g, g)); }
                for (int i = 0; i < sp.Length - 1; i++) for (int k = 0; k < 2; k++) { int a = o + i * 3 + k, b = a + 1, d = a + 3, e = d + 1; t.Add(a); t.Add(s > 0 ? d : b); t.Add(s > 0 ? b : d); t.Add(b); t.Add(s > 0 ? d : e); t.Add(s > 0 ? e : d); }
            }
            int q = v.Count; float tl = falcon ? -.42f : -.34f, tw = falcon ? .055f : .075f; v.Add(new Vector3(-.018f, 0, -.18f)); v.Add(new Vector3(.018f, 0, -.18f)); v.Add(new Vector3(-tw, 0, tl)); v.Add(new Vector3(0, .004f, tl + .02f)); v.Add(new Vector3(tw, 0, tl)); for (int i = 0; i < 5; i++) c.Add(Color.white);
            t.AddRange(new[] { q, q + 3, q + 2, q, q + 1, q + 3, q + 1, q + 4, q + 3 });
            return Bake(v, c, t);
        }
        static Mesh CodePerch()
        {
            var v = new List<Vector3>(); var c = new List<Color>(); var t = new List<int>(); const int S = 8;
            Vector2[] p = { new Vector2(.47f, .84f), new Vector2(.30f, .87f), new Vector2(.20f, .90f), new Vector2(.10f, .80f), new Vector2(.05f, .60f), new Vector2(-.02f, .42f), new Vector2(-.14f, .26f), new Vector2(-.30f, .10f), new Vector2(-.40f, .02f) }; float[] r = { .008f, .03f, .11f, .13f, .20f, .22f, .15f, .06f, .03f };
            for (int i = 0; i < p.Length; i++) { var d = (p[Mathf.Min(i + 1, p.Length - 1)] - p[Mathf.Max(0, i - 1)]).normalized; for (int j = 0; j < S; j++) { float a = j * 6.2832f / S; var n = new Vector2(-d.y, d.x) * Mathf.Cos(a) * r[i]; v.Add(new Vector3(p[i].x + n.x, p[i].y + n.y, Mathf.Sin(a) * r[i])); float g = i < 2 ? 2.4f : 1; c.Add(new Color(g, g, g)); } }
            for (int i = 0; i < p.Length - 1; i++) for (int j = 0; j < S; j++) { int a = i * S + j, b = i * S + (j + 1) % S, d = a + S, e = b + S; t.Add(a); t.Add(d); t.Add(b); t.Add(b); t.Add(d); t.Add(e); }
            for (int s = -1; s <= 1; s += 2) { int q = v.Count; v.Add(new Vector3(.03f, .26f, s * .05f)); v.Add(new Vector3(.0f, .26f, s * .05f)); v.Add(new Vector3(.03f, 0, s * .06f)); v.Add(new Vector3(.07f, 0, s * .06f)); for (int i = 0; i < 4; i++) c.Add(new Color(3, 1.6f, 1.2f)); t.AddRange(new[] { q, q + 1, q + 2, q, q + 2, q + 3 }); }
            return Bake(v, c, t);
        }
        static Mesh Bake(List<Vector3> v, List<Color> c, List<int> t)
        {
            var m = new Mesh { hideFlags = HideFlags.DontSave }; m.SetVertices(v); m.SetColors(c); m.SetUVs(0, new Vector2[v.Count]); m.SetTriangles(t, 0); m.RecalculateNormals(); var tan = new Vector4[v.Count]; for (int i = 0; i < tan.Length; i++) tan[i] = new Vector4(1, 0, 0, 1); m.tangents = tan; m.bounds = new Bounds(Vector3.zero, Vector3.one * 4); return m;
        }
    }
}
