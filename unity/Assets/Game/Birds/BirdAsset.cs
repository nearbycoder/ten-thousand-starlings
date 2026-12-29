using System;
using System.Collections.Generic;
using UnityEngine;
namespace Starlings
{
    /// The one loader for sculpted birds and props: Resources/Birds/<name>.bytes made by tools/birds.py from bloodshot's GLB, plus <name>_col, _nrm, _orm, _ext textures.
    /// Unity space: a flying bird has its nose at +Z, wings along X, up +Y, wingspan 1. A perched bird stands on y = 0, faces +Z (the converter turns it), height 1. uv1.x of the mesh is the part (0 body, 1 wing, 2 tail, 3 bill, 4 legs).
    public sealed class BirdAsset
    {
        public Mesh Mesh; public Texture2D Col, Nrm, Orm, Ext;
        static readonly Dictionary<string, BirdAsset> cache = new Dictionary<string, BirdAsset>();
        /// Null when there is no such model.
        public static BirdAsset Load(string name)
        {
            if (cache.TryGetValue(name, out var a) && (a == null || a.Mesh)) return a;
            a = null; var t = Resources.Load<TextAsset>("Birds/" + name);
            if (t) { var m = Read(t.bytes, name); if (m) a = new BirdAsset { Mesh = m, Col = Tex(name, "_col"), Nrm = Tex(name, "_nrm"), Orm = Tex(name, "_orm"), Ext = Tex(name, "_ext") }; Resources.UnloadAsset(t); }
            cache[name] = a; return a;
        }
        static Texture2D Tex(string n, string s) => Resources.Load<Texture2D>("Birds/" + n + s);
        static Mesh Read(byte[] d, string name)
        {
            if (d == null || d.Length < 12 || d[0] != 'B' || d[1] != 'R' || d[2] != 'D' || d[3] != '1') return null;
            int nv = BitConverter.ToInt32(d, 4), ni = BitConverter.ToInt32(d, 8), o = 12; if (nv <= 0 || ni <= 0 || d.Length < 12 + nv * 36 + ni * 4) return null;
            var p = new Vector3[nv]; var n = new Vector3[nv]; var u = new Vector2[nv]; var s = new Vector2[nv]; var t = new int[ni];
            float F() { float v = BitConverter.ToSingle(d, o); o += 4; return v; }
            for (int i = 0; i < nv; i++) { p[i] = new Vector3(F(), F(), F()); n[i] = new Vector3(F(), F(), F()); u[i] = new Vector2(F(), F()); s[i] = new Vector2(F(), 0); }
            for (int i = 0; i < ni; i++) { t[i] = BitConverter.ToInt32(d, o); o += 4; }
            var m = new Mesh { name = name, indexFormat = nv > 65535 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 };
            m.SetVertices(p); m.SetNormals(n); m.SetUVs(0, u); m.SetUVs(1, s); m.SetTriangles(t, 0); m.RecalculateBounds(); m.RecalculateTangents(); return m;
        }
    }
}
