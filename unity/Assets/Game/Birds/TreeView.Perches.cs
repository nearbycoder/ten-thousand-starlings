using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// Where ten thousand birds come down: twigs first, then the pier rail, the wires and the reeds. Order matters: bird 0 takes place 0,
    /// so a few birds sit together on one good bough and a whole flock is spread evenly, like leaves.
    public sealed partial class TreeView
    {
        float[] bx, by, bz, outX, outY, outZ; byte[] sway; int perchCount; bool perching;
        /// How many places there are.
        public int PerchCount => perchCount;

        void InitPerches() { BuildPerches(ActId.Marsh); }
        void PerchAct(ActId act) { BuildPerches(act); HandOver(); }
        void PerchPhase(Phase to) { HandOver(); }
        void HandOver()
        {
            var f = G?.Flock; if (f == null || outX == null) return;
            f.PerchX = outX; f.PerchY = outY; f.PerchZ = outZ;
        }

        void BuildPerches(ActId act)
        {
            var r = new System.Random(97); int n = FlockSim.Max; if (bx == null) { bx = new float[n]; by = new float[n]; bz = new float[n]; outX = new float[n]; outY = new float[n]; outZ = new float[n]; sway = new byte[n]; }
            var ex = new List<Vector3>(); Elsewhere(ex, act, r);
            int m = data.px != null ? data.px.Length : 0, a = 0, e = 0; if (m == 0) { perchCount = 0; return; }
            for (int i = 0; i < n; i++)
            {
                // the first few hundred all want the tree; after that every fifth bird has to make do with a railing
                bool other = e < ex.Count && i > 260 && (i % 5 == 0 || a >= m);
                if (other) { var p = ex[e++]; bx[i] = p.x; by[i] = p.y; bz[i] = p.z; sway[i] = 0; }
                else
                {
                    int j = a % m, lap = a / m; a++; float jx = lap == 0 ? 0 : ((float)r.NextDouble() - 0.5f) * 0.42f, jy = lap == 0 ? 0 : ((float)r.NextDouble() - 0.5f) * 0.30f;
                    bx[i] = Foot.x + data.px[j] + jx; by[i] = Foot.y + data.py[j] + jy; bz[i] = CardZ + (data.pz != null && data.pz.Length > j ? data.pz[j] : -0.06f) + (lap == 0 ? 0 : 0.05f); sway[i] = 1;
                }
            }
            perchCount = n; Array.Copy(bx, outX, n); Array.Copy(by, outY, n); Array.Copy(bz, outZ, n);
        }

        [Serializable] sealed class ActFile { public List<ActLayer> layers; }
        [Serializable] sealed class ActLayer { public string card, tag; public float x, y, z, w, gap; public int repeat; }
        /// Railings, wires and reeds: read from the act's own composition so birds land on what is really there.
        void Elsewhere(List<Vector3> to, ActId act, System.Random r)
        {
            // the telegraph wires behind the tree
            for (int s = 0; s < WireCount; s++) for (float t = 0.02f; t < 0.98f; t += 0.010f + 0.012f * (float)r.NextDouble()) { var p = Wire(s, t); to.Add(new Vector3(p.x, p.y, p.z - 0.05f)); }
            // the swing seat and the bench back
            for (int i = 0; i < 9; i++) to.Add(new Vector3(Foot.x - 5.6f + i * 0.31f, Foot.y + 2.02f, 1.5f));
            var ta = Resources.Load<TextAsset>("Acts/" + act.ToString().ToLowerInvariant()); ActFile f = null; if (ta != null) try { f = JsonUtility.FromJson<ActFile>(ta.text); } catch { }
            if (f != null && f.layers != null) foreach (var l in f.layers)
            {
                if (l.card == null || l.x > 90 || l.z < -4 || l.z > 16) continue; string c = l.card.ToLowerInvariant(); bool rail = c.Contains("pier") || c.Contains("rail") || c.Contains("jetty") || c.Contains("wall") || c.Contains("quay"), reed = c.Contains("reed");
                if (!rail && !reed) continue; var tex = Resources.Load<Texture2D>("Cards/" + l.card + "_col"); if (tex == null) continue; float h = l.w * tex.height / tex.width; int copies = Mathf.Clamp(l.repeat, 1, 6);
                for (int q = 0; q < copies; q++)
                {
                    float x0 = l.x + q * (l.w + l.gap) - l.w * 0.5f; int birds = rail ? Mathf.RoundToInt(l.w * 3.2f) : Mathf.RoundToInt(l.w * 1.6f); birds = Mathf.Min(birds, 260);
                    for (int i = 0; i < birds; i++)
                    {
                        float x = x0 + l.w * (0.03f + 0.94f * (float)r.NextDouble()); if (x > 80) continue; float top = Top(tex, (x - x0) / l.w); if (top < 0.05f) continue;
                        to.Add(new Vector3(x, l.y + top * h * (rail ? 1f : 0.55f + 0.4f * (float)r.NextDouble()), l.z - 0.08f));
                    }
                }
            }
            for (int i = to.Count - 1; i > 0; i--) { int j = r.Next(i + 1); (to[i], to[j]) = (to[j], to[i]); }
        }
        /// Height 0..1 of the top edge of a picture at u, when it can be read. Unreadable textures give their nominal rail.
        static float Top(Texture2D t, float u)
        {
            if (!t.isReadable) return 0.93f; int x = Mathf.Clamp((int)(u * t.width), 0, t.width - 1); for (int y = t.height - 1; y > 0; y -= 3) if (t.GetPixel(x, y).a > 0.6f) return y / (float)t.height; return 0;
        }

        void TickPerches(float dt)
        {
            if (perchCount == 0) return; var f = G.Flock; if (f.PerchX != outX) HandOver();
            bool need = f.Settle > 0.001f || f.Landed > 0; if (!need) return;
            // Landed birds ride the wind with their twigs. A slow sine is the same for near twigs, so three calls in four can be shared.
            int n = Mathf.Min(perchCount, Mathf.Max(1, f.Count)); if (D.O.ReducedMotion && (Time.frameCount & 1) == 1) return;
            for (int i = 0; i < n; i++)
            {
                if (sway[i] == 0) continue; float wx = bx[i], wy = by[i]; var b = Bend(wx, wy); outX[i] = wx + b.x; outY[i] = wy + b.y;
            }
        }

        // ---------------------------------------------------------------- telegraph wires: pole to pole, behind the tree
        const int WireCount = 4;
        Vector3 Wire(int s, float t)
        {
            float x0 = Foot.x - 13.35f + (s % 2) * 1.0f, x1 = Foot.x + 19.11f + (s % 2) * 0.82f, y0 = 10.15f - (s / 2) * 0.95f, y1 = 8.33f - (s / 2) * 0.78f; float x = Mathf.Lerp(x0, x1, t), sag = 1.05f + 0.18f * s;
            return new Vector3(x, Mathf.Lerp(y0, y1, t) - sag * 4 * t * (1 - t) + 0.05f * wind * Mathf.Sin(time * 1.1f + s + t * 6f) * Mathf.Sin(t * Mathf.PI), 2.6f);
        }
    }
}
