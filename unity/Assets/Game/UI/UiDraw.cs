using System;
using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    public enum Icon { Seed, Murmur, North, Bird, Gear, Home, Back, Close, Tick, Lock, Fly, Moon, Lead, Left, Right, Pause, Hand, Wind }

    /// Everything here is drawn by hand, or at least by a hand that shakes a little. No icon files, no emoji.
    public static class Draw
    {
        public static float Hash(int n) { unchecked { uint h = (uint)n * 2654435761u; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; h ^= h >> 16; return (h & 0xFFFFFF) / 16777215f; } }
        public static float N(float x, int seed) { int i = Mathf.FloorToInt(x); float f = x - i; f = f * f * (3 - 2 * f); return Mathf.Lerp(Hash(i + seed * 131), Hash(i + 1 + seed * 131), f) * 2 - 1; }
        public static void Pen(Painter2D p, Color c, float w) { p.strokeColor = c; p.lineWidth = w; p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round; }
        /// A ruled line by someone without a ruler.
        public static void Line(Painter2D p, Color c, float w, Vector2 a, Vector2 b, int seed, float amp = 1f, float upTo = 1f)
        {
            float len = Vector2.Distance(a, b); if (len < .5f || upTo <= 0) return; Pen(p, c, w); int n = Mathf.Clamp((int)(len / 9), 2, 60); Vector2 d = (b - a) / len, q = new Vector2(-d.y, d.x); p.BeginPath();
            for (int i = 0; i <= n; i++) { float t = Mathf.Min((float)i / n, 1) * upTo; var v = a + d * (len * t) + q * (N(t * len / 26f, seed) * amp); if (i == 0) p.MoveTo(v); else p.LineTo(v); }
            p.Stroke();
        }
        /// A pencil ring round something, ends not quite meeting.
        public static void Loop(Painter2D p, Color c, float w, Rect r, int seed, float upTo = 1f)
        {
            Pen(p, c, w); p.BeginPath(); int n = 44; float turn = 1.09f * upTo; Vector2 o = r.center; float px = 3.2f;
            for (int i = 0; i <= n; i++) { float t = (float)i / n * turn; float a = t * Mathf.PI * 2 - 2.3f; float k = 1 + N(t * 5, seed) * .025f + (t - .5f) * .035f; float cx = Mathf.Cos(a), sy = Mathf.Sin(a); float e = Mathf.Pow(Mathf.Pow(Mathf.Abs(cx), px) + Mathf.Pow(Mathf.Abs(sy), px), -1 / px); var v = o + new Vector2(cx * e * r.width * .5f * k, sy * e * r.height * .5f * (k + (t - .5f) * .05f)); if (i == 0) p.MoveTo(v); else p.LineTo(v); }
            p.Stroke();
        }
        public static void Dot(Painter2D p, Color c, Vector2 o, float r) { p.fillColor = c; p.BeginPath(); p.Arc(o, r, 0, 360); p.Fill(); }
        /// A small flying bird, wings up by lift -1..1. s is half the wingspan.
        public static void Bird(Painter2D p, Color c, Vector2 o, float s, float lift = .45f, float tilt = 0)
        {
            float ca = Mathf.Cos(tilt), sa = Mathf.Sin(tilt); Vector2 V(float x, float y) => o + new Vector2(x * ca - y * sa, x * sa + y * ca) * s; p.fillColor = c; p.BeginPath(); p.MoveTo(V(-1, -lift)); p.BezierCurveTo(V(-.62f, -lift * 1.25f), V(-.28f, -lift * .5f), V(-.10f, -.10f)); p.BezierCurveTo(V(-.05f, -.20f), V(.05f, -.20f), V(.10f, -.10f)); p.BezierCurveTo(V(.28f, -lift * .5f), V(.62f, -lift * 1.25f), V(1, -lift)); p.BezierCurveTo(V(.66f, -lift * .72f), V(.36f, .02f), V(.13f, .12f)); p.LineTo(V(.10f, .36f)); p.LineTo(V(0, .28f)); p.LineTo(V(-.10f, .36f)); p.LineTo(V(-.13f, .12f)); p.BezierCurveTo(V(-.36f, .02f), V(-.66f, -lift * .72f), V(-1, -lift)); p.ClosePath(); p.Fill();
        }
        /// Icons live in a unit square, centre at zero.
        public static void Sign(Painter2D p, Icon k, Color c, Vector2 o, float s, float t = 0)
        {
            Vector2 V(float x, float y) => o + new Vector2(x, y) * s; float w = Mathf.Max(1.2f, s * .075f);
            void L(float lw, float ax, float ay, float bx, float by) { Pen(p, c, w * lw); p.BeginPath(); p.MoveTo(V(ax, ay)); p.LineTo(V(bx, by)); p.Stroke(); }
            void C3(float lw, float ax, float ay, float bx, float by, float cx, float cy, float dx, float dy) { Pen(p, c, w * lw); p.BeginPath(); p.MoveTo(V(ax, ay)); p.BezierCurveTo(V(bx, by), V(cx, cy), V(dx, dy)); p.Stroke(); }
            switch (k)
            {
                case Icon.Seed: // thistledown: one seed under a fan of threads
                    for (int i = 0; i < 9; i++) { float a = Mathf.Lerp(-1.22f, 1.22f, i / 8f); float r = .52f + .05f * Mathf.Cos(i * 2.4f); var e = V(Mathf.Sin(a) * r, .10f - Mathf.Cos(a) * r); Pen(p, c, w * .62f); p.BeginPath(); p.MoveTo(V(0, .10f)); p.QuadraticCurveTo(V(Mathf.Sin(a) * r * .35f, .10f - Mathf.Cos(a) * r * .62f), e); p.Stroke(); Dot(p, c, e, w * .55f); }
                    p.fillColor = c; p.BeginPath(); p.MoveTo(V(0, .06f)); p.BezierCurveTo(V(.12f, .18f), V(.09f, .36f), V(0, .50f)); p.BezierCurveTo(V(-.09f, .36f), V(-.12f, .18f), V(0, .06f)); p.ClosePath(); p.Fill(); break;
                case Icon.Murmur: // the shape a flock makes: a long comma of birds
                    for (int i = 0; i < 15; i++) { float u = i / 14f; float x = Mathf.Lerp(-.50f, .48f, u), y = Mathf.Sin(u * 5.0f + .5f + t) * .17f * (1.15f - u * .5f) - .02f; float r = Mathf.Sin(Mathf.Clamp01(u * 1.05f + .06f) * Mathf.PI); Dot(p, c, V(x, y), w * (.55f + r * .85f)); if (r > .35f) { Dot(p, c, V(x - .02f, y - .15f * r), w * (.4f + r * .45f)); Dot(p, c, V(x + .03f, y + .15f * r), w * (.4f + r * .5f)); } }
                    break;
                case Icon.North: p.fillColor = c; p.BeginPath(); for (int i = 0; i < 8; i++) { float a = i * Mathf.PI / 4 - Mathf.PI / 2, r = i % 2 == 1 ? .13f : i % 4 == 0 ? .54f : .34f; var v = V(Mathf.Cos(a) * r, Mathf.Sin(a) * r); if (i == 0) p.MoveTo(v); else p.LineTo(v); } p.ClosePath(); p.Fill(); break;
                case Icon.Bird: case Icon.Fly: Bird(p, c, V(0, .10f), s * .54f, .55f + Mathf.Sin(t) * .3f); break;
                case Icon.Gear: // three sliders on a paint-box lid reads better than a cog at this size
                    for (int i = 0; i < 3; i++) { float y = -.30f + i * .30f, x = i == 0 ? .16f : i == 1 ? -.18f : .06f; L(1, -.44f, y, x - .13f, y); L(1, x + .13f, y, .44f, y); Pen(p, c, w); p.BeginPath(); p.Arc(V(x, y), s * .10f, 0, 360); p.Stroke(); } break;
                case Icon.Home: // the bare tree
                    C3(1.5f, .02f, .50f, -.02f, .30f, .04f, .16f, 0, -.04f); C3(1, 0, .10f, -.10f, -.06f, -.26f, -.08f, -.38f, -.22f); C3(1, 0, .02f, .12f, -.12f, .24f, -.10f, .40f, -.26f); C3(1, 0, -.02f, -.02f, -.20f, -.10f, -.30f, -.12f, -.48f); C3(1, .01f, -.06f, .06f, -.22f, .10f, -.30f, .15f, -.46f); L(.8f, -.22f, -.09f, -.24f, -.30f); L(.8f, .24f, -.12f, .26f, -.32f); L(1, -.20f, .50f, .24f, .50f); break;
                case Icon.Back: L(1.2f, .36f, 0, -.36f, 0); L(1.2f, -.36f, 0, -.10f, -.24f); L(1.2f, -.36f, 0, -.10f, .24f); break;
                case Icon.Close: L(1.2f, -.28f, -.28f, .28f, .28f); L(1.2f, .28f, -.28f, -.28f, .28f); break;
                case Icon.Tick: Pen(p, c, w * 1.4f); p.BeginPath(); p.MoveTo(V(-.32f, .02f)); p.LineTo(V(-.10f, .28f)); p.LineTo(V(.38f, -.32f)); p.Stroke(); break;
                case Icon.Lock: Pen(p, c, w); p.BeginPath(); p.Arc(V(0, -.08f), s * .20f, 180, 360); p.Stroke(); p.fillColor = c; p.BeginPath(); p.MoveTo(V(-.30f, -.06f)); p.LineTo(V(.30f, -.06f)); p.LineTo(V(.27f, .38f)); p.LineTo(V(-.27f, .38f)); p.ClosePath(); p.Fill(); break;
                case Icon.Moon: p.fillColor = c; p.BeginPath(); p.Arc(V(0, 0), s * .38f, 40, 290); p.BezierCurveTo(V(-.12f, -.26f), V(-.10f, .16f), V(.29f, .245f)); p.ClosePath(); p.Fill(); break;
                case Icon.Lead: Bird(p, c, V(0, -.16f), s * .34f, .55f); Bird(p, c, V(-.27f, .16f), s * .22f, .5f); Bird(p, c, V(.27f, .16f), s * .22f, .5f); break;
                case Icon.Left: L(1.4f, .14f, -.28f, -.14f, 0); L(1.4f, -.14f, 0, .14f, .28f); break;
                case Icon.Right: L(1.4f, -.14f, -.28f, .14f, 0); L(1.4f, .14f, 0, -.14f, .28f); break;
                case Icon.Pause: L(2, -.15f, -.26f, -.15f, .26f); L(2, .15f, -.26f, .15f, .26f); break;
                case Icon.Hand: Pen(p, c, w); p.BeginPath(); p.Arc(V(0, 0), s * .16f, 0, 360); p.Stroke(); p.BeginPath(); p.Arc(V(0, 0), s * (.28f + .16f * Mathf.Repeat(t * .4f, 1)), 0, 360); p.Stroke(); break;
                case Icon.Wind: C3(1, -.46f, -.10f, -.1f, -.22f, .1f, .02f, .30f, -.12f); C3(1, .30f, -.12f, .44f, -.24f, .34f, -.36f, .22f, -.30f); C3(1, -.40f, .14f, -.1f, .02f, .16f, .26f, .46f, .10f); break;
            }
        }
    }

    /// A picture drawn by a function.
    public class Sketch : VisualElement
    {
        public Action<Painter2D, float, float> Art; public Sketch(Action<Painter2D, float, float> art, float w = 0, float h = 0) { Art = art; pickingMode = PickingMode.Ignore; this.Size(w, h); generateVisualContent += c => { float W = contentRect.width, H = contentRect.height; if (W > 0 && H > 0 && !float.IsNaN(W)) Art?.Invoke(c.painter2D, W, H); }; }
        public static Sketch Of(Icon k, Color c, float s, bool shadow = false) => new Sketch((p, w, h) => { if (shadow) { Draw.Sign(p, k, Ui.Plum.A(.35f), new Vector2(w / 2, h / 2 + 2.2f), s); Draw.Sign(p, k, Ui.Plum.A(.5f), new Vector2(w / 2 + .6f, h / 2 + 1.1f), s); } Draw.Sign(p, k, c, new Vector2(w / 2, h / 2), s); }, s * 1.12f, s * 1.12f);
        public void Again() => MarkDirtyRepaint();
    }

    /// The soft painted shadow behind words: a smudge with no edge, thicker in the middle, a little uneven like a glaze.
    public sealed class Smudge : VisualElement
    {
        const int NX = 26, NY = 11; float a; readonly int seed; readonly Color c; static readonly ushort[] idx = Make();
        public Smudge(float alpha = .5f, int seed = 1, Color? tint = null) { a = alpha; this.seed = seed; c = tint ?? Ui.Plum; pickingMode = PickingMode.Ignore; generateVisualContent += Paint; }
        static ushort[] Make() { var t = new ushort[(NX - 1) * (NY - 1) * 6]; int k = 0; for (int y = 0; y < NY - 1; y++) for (int x = 0; x < NX - 1; x++) { ushort i = (ushort)(y * NX + x); t[k++] = i; t[k++] = (ushort)(i + 1); t[k++] = (ushort)(i + NX); t[k++] = (ushort)(i + 1); t[k++] = (ushort)(i + NX + 1); t[k++] = (ushort)(i + NX); } return t; }
        void Paint(MeshGenerationContext m)
        {
            var r = contentRect; if (!(r.width > 1) || !(r.height > 1)) return; float al = Mathf.Min(.94f, a * (Ui.Strong ? 1.5f : .70f)); var d = m.Allocate(NX * NY, idx.Length); float px = Mathf.Clamp(1 - 1.6f * r.height / r.width, .28f, .64f);   // the edge is as soft as the patch is high, so long lines stay readable to their ends
            for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { float u = (float)x / (NX - 1) * 2 - 1, v = (float)y / (NY - 1) * 2 - 1; float ex = 1 - Ui.Ease((Mathf.Abs(u) - px) / (1 - px)), ey = 1 - Ui.Ease((Mathf.Abs(v) - .22f) / .78f); float n = .86f + .14f * Draw.N(x * .8f + y * 3.1f, seed); var q = c; q.a = al * ex * ey * n; d.SetNextVertex(new Vertex { position = new Vector3((u * .5f + .5f) * r.width, (v * .5f + .5f) * r.height, Vertex.nearZ), tint = q }); }
            d.SetAllIndices(idx);
        }
    }
}
