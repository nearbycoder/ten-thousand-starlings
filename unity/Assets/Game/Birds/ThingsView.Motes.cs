using System;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // Loose marks: motes that fly by themselves, and longer gestures that are drawn on and then let go.
    public sealed partial class ThingsView
    {
        [Flags] enum Mo : byte { None = 0, Along = 1, Pull = 2, Flutter = 4, Upright = 8, Fall = 16, Flap = 32, Twinkle = 64 }
        struct Mote { public float x, y, z, vx, vy, t, life, size, aspect, rot, spin, drag, lift, seed, add, lit; public Color c; public int target; public byte cell; public Mo mode; }
        Mote[] motes = new Mote[2600]; int moteN, moteCap = 2600; int seq;
        float R01() => Fx.H(++seq); float RS() => Fx.H(++seq) * 2f - 1f;

        ref Mote Spawn(float x, float y, float z, float vx, float vy, float life, float size, int cell, in Color c, Mo mode = Mo.None, float add = 0f, float lit = 0.6f)
        {
            int i = moteN < moteCap ? moteN++ : (int)(R01() * (moteCap - 1)); ref Mote m = ref motes[i];
            m.x = x; m.y = y; m.z = z; m.vx = vx; m.vy = vy; m.t = 0; m.life = life; m.size = size; m.aspect = 2.6f; m.rot = R01() * 6.28f; m.spin = 0; m.drag = 1.2f; m.lift = 0; m.seed = R01(); m.add = add; m.lit = lit; m.c = c; m.cell = (byte)cell; m.mode = mode; m.target = -1;
            if ((mode & Mo.Pull) != 0) m.target = (int)(R01() * 9973); return ref m;
        }

        void TickMotes(float dt)
        {
            var f = G.Flock; int fn = f.Count; float calm = Calm ? .55f : 1f;
            for (int i = 0; i < moteN; i++)
            {
                ref Mote m = ref motes[i]; m.t += dt; if (m.t >= m.life) { motes[i] = motes[--moteN]; i--; continue; }
                float p = m.t / m.life;
                if ((m.mode & Mo.Pull) != 0)
                {
                    float tx = f.CenterX, ty = f.CenterY; if (fn > 0) { int k = m.target % fn; tx = f.X[k]; ty = f.Y[k]; }
                    float dx = tx - m.x, dy = ty - m.y, d = Mathf.Sqrt(dx * dx + dy * dy) + 1e-3f, want = 7f + 26f * p + d * 2.2f, k2 = Mathf.Clamp01(dt * (1.5f + 11f * p));
                    float s = Mathf.Sin(m.t * 7f + m.seed * 40f) * (1 - p) * 5f; m.vx += (dx / d * want - dy / d * s - m.vx) * k2; m.vy += (dy / d * want + dx / d * s - m.vy) * k2;
                    if (d < .55f + want * dt) { m.t = Mathf.Max(m.t, m.life * .88f); m.mode &= ~Mo.Pull; m.vx *= .3f; m.vy *= .3f; }
                }
                else { float k = Mathf.Exp(-m.drag * dt); m.vx *= k; m.vy *= k; m.vy += m.lift * dt; }
                if ((m.mode & Mo.Flutter) != 0) { m.vx += Mathf.Sin(m.t * 2.3f + m.seed * 30f) * dt * 2.2f; m.vy += Mathf.Cos(m.t * 3.1f + m.seed * 50f) * dt * 1.1f; m.rot += Mathf.Sin(m.t * 3.7f + m.seed * 20f) * dt * 2f; }
                if ((m.mode & Mo.Fall) != 0) m.vy -= dt * 2.4f;
                m.x += m.vx * dt * (0.55f + .45f * calm); m.y += m.vy * dt * (0.55f + .45f * calm); m.rot += m.spin * dt;
                float grow = Mathf.Min(1, m.t * 9f / Mathf.Max(.25f, m.life)), gone = Fx.S(.55f, 1f, p), sz = m.size * grow; var c = m.c; if ((m.mode & Mo.Twinkle) != 0) c = c.FxK(.75f + .45f * Mathf.Sin(m.t * (Soft ? 3f : 11f) + m.seed * 90f));
                paint.Add = m.add; paint.Lit = m.lit;
                if ((m.mode & Mo.Along) != 0) { float v = Mathf.Sqrt(m.vx * m.vx + m.vy * m.vy) + 1e-4f, ln = sz * Mathf.Min(m.aspect, 1 + v * .16f); paint.Mark(m.x, m.y, m.z, m.vx / v * ln, m.vy / v * ln, sz * .5f, m.cell, c, gone); }
                else if ((m.mode & Mo.Flap) != 0) paint.Pic(m.x, m.y, m.z, sz, Mathf.Sin(m.t * 3f + m.seed * 9f) * .4f, FxCanvas.Moth + ((int)(m.t * 9f + m.seed * 7f) & 1), c, gone, .7f + .3f * Mathf.Sin(m.t * 17f));
                else paint.Pic(m.x, m.y, m.z, sz, (m.mode & Mo.Upright) != 0 ? Mathf.Sin(m.t * 1.3f + m.seed * 20f) * .25f : m.rot, m.cell, c, gone);
            }
            paint.Add = 0; paint.Lit = 1;
        }

        enum Gk : byte { Ring, ChirpRing, Curl, Ripple, Murmur, Streak, Pop, Spiral, Petals, Bell, Link, Rays, Edge }
        struct Gesture { public Gk k; public float x, y, x2, y2, t, dur, r, w, seed, add; public Color c; public bool follow; }
        readonly Gesture[] gest = new Gesture[96]; int gestN;
        void Do(Gk k, float x, float y, float r, float w, float dur, in Color c, float add = .3f, float x2 = 0, float y2 = 0, float delay = 0, bool follow = false)
        {
            int i = gestN < gest.Length ? gestN++ : (int)(R01() * (gest.Length - 1)); gest[i] = new Gesture { k = k, x = x, y = y, r = r, w = w, dur = dur, c = c, add = add, x2 = x2, y2 = y2, t = -delay, seed = R01(), follow = follow };
        }

        /// The path just made, as one body stroke and two loose hairs beside it: a ribbon of light, not a banner.
        void Strands(in Gesture g, in Color c, float gone)
        {
            int a = (int)(g.seed * 7.9f); var l = Color.Lerp(c, Sunlit, .45f).FxK(.85f); l.a = c.a; paint.Pull(a, l.FxA(.34f), .28f + gone * .6f, 0, 1, .7f); paint.Pull((a + 3) & 7, l.FxA(.36f), .2f + gone * .6f, 0, 1, .13f, 1.4f);
        }

        void TickGestures(float dt)
        {
            var f = G.Flock; float calm = Calm ? .6f : 1f; float flow = f.CenterX, floh = f.CenterY;
            for (int i = 0; i < gestN; i++)
            {
                ref Gesture g = ref gest[i]; g.t += dt; if (g.t >= g.dur) { gest[i] = gest[--gestN]; i--; continue; } if (g.t < 0) continue;
                if (g.follow) { g.x += (flow - g.x) * Mathf.Min(1, dt * 5); g.y += (floh - g.y) * Mathf.Min(1, dt * 5); }
                float p = g.t / g.dur, o = Fx.Out(p), gone = Fx.S(.35f, 1f, p); paint.Add = g.add; paint.Lit = 0; var c = g.c; float s0 = g.seed * 6.28f;
                switch (g.k)
                {
                    case Gk.Ring:
                        { float r = g.r * (.25f + .75f * o); paint.Ring(g.x, g.y, -.3f, r, g.w * (1.1f - .7f * p), s0, 5.9f, (int)(g.seed * 7.9f), c, gone); break; }
                    case Gk.ChirpRing:
                        { float r = g.r * (.22f + .78f * o); paint.Ring(g.x, g.y, -.3f, r, g.w * (1.1f - .6f * p), s0, 6.0f, 1, c, gone, g.r * .10f * (1 - p), 13); paint.Ring(g.x, g.y, -.3f, r * .66f, g.w * .7f * (1 - p), s0 + 2, 5.2f, 3, c.FxA(.8f), gone); break; }
                    case Gk.Curl:   // a curl of light from a lone bird up into the flock
                        {
                            float tx = f.CenterX, ty = f.CenterY, dx = tx - g.x, dy = ty - g.y, d = Mathf.Sqrt(dx * dx + dy * dy) + .01f, nx = -dy / d, ny = dx / d, sg = g.seed > .5f ? 1 : -1, head = Fx.S(0, .62f, p) * 1.0f, tail = Fx.S(.25f, 1f, p); paint.Path(); const int n = 26;
                            for (int k = 0; k <= n; k++) { float u = Mathf.Lerp(tail, head, k / (float)n), e = Fx.Hump(u), lp = Mathf.Sin(u * 7.5f) * g.r * .55f * (1 - u) + e * g.r * .5f; paint.To(g.x + dx * u + nx * lp * sg + Mathf.Sin(u * 9f) * g.r * .1f, g.y + dy * u + ny * lp * sg + e * g.r * .35f, -.4f, g.w * Fx.Hump(k / (float)n * .92f + .06f)); }
                            paint.Pull((int)(g.seed * 7.9f), c, gone * .6f, 0, .9f); break;
                        }
                    case Gk.Ripple:  // the wave of dark: soft touches of ink that open like a stone in a pond
                        {
                            paint.Add = 0; float q2 = Mathf.Clamp01(p * 1.1f), r = g.r * (.10f + .90f * Fx.Out(q2)); int n = (int)Mathf.Clamp(20 + g.r * 1.8f, 24, 56);
                            for (int k = 0; k < n; k++)
                            {   // no two touches the same distance out: a shiver, not a target
                                float h = Fx.H(k, (int)(g.seed * 997)), h2 = Fx.H((int)(g.seed * 811), k), h3 = Fx.H(k, k + 5), a = (k + h) * 6.2832f / n + s0, rr = r * (.70f + .42f * h2), l = r * (.10f + .20f * h3), t = a + 1.5708f + (h - .5f) * .5f;
                                paint.Mark(g.x + Mathf.Cos(a) * rr, g.y + Mathf.Sin(a) * rr * .86f, .6f + h, Mathf.Cos(t) * l, Mathf.Sin(t) * l * .86f, g.w * (.22f + .75f * h3 * h3) * (1.2f - .6f * q2), k & 7, c.FxA(.35f + .65f * h), Mathf.Clamp01(Fx.S(.12f, 1f, q2) * (.75f + .6f * h2)));
                            }
                            break;
                        }
                    case Gk.Murmur:  // ribbons of light the flock leaves in the air
                        {
                            float hx = f.HeadingX, hy = f.HeadingY, hl = Mathf.Sqrt(hx * hx + hy * hy); if (hl < .1f) { hx = 1; hy = 0; } else { hx /= hl; hy /= hl; }
                            float cx = g.follow ? g.x : g.x, L = g.r, head = Fx.S(0, .5f, p), tail = Fx.S(.3f, 1f, p); paint.Path(); const int n = 34;
                            for (int k = 0; k <= n; k++) { float u = Mathf.Lerp(tail, head, k / (float)n), a = (u - .5f) * 2 * L, wv = Mathf.Sin(u * 6.6f + s0 + g.t * 1.3f * calm) * g.r * .20f + Mathf.Sin(u * 13f + s0 * 2) * g.r * .05f + (g.seed - .5f) * g.r * .5f; paint.To(cx + hx * a - hy * wv, g.y + hy * a + hx * wv, -.5f + g.seed, g.w * Fx.Hump(k / (float)n * .94f + .04f) * (.7f + .5f * Mathf.Sin(u * 9 + s0))); }
                            Strands(g, c, gone); break;
                        }
                    case Gk.Streak:  // one fast pull from x,y towards x2,y2
                        {   // a bowed pull that thins at both ends: a hand, not a ruler
                            float head = Fx.Out(Mathf.Clamp01(p * 1.6f)), tail = Fx.S(.2f, 1f, p), dx = g.x2 - g.x, dy = g.y2 - g.y, len = Mathf.Sqrt(dx * dx + dy * dy); if (len < .01f) break; float bow = (g.seed - .5f) * .34f, wob = .012f + .02f * g.seed; paint.Path(); const int n = 14;
                            for (int k = 0; k <= n; k++) { float v = k / (float)n, u = Mathf.Lerp(tail, head, v), off = Mathf.Sin(u * 3.1416f) * bow + Mathf.Sin(u * 9.4f + s0) * wob; paint.To(g.x + dx * u - dy * off, g.y + dy * u + dx * off, -.4f, g.w * (1 - .5f * p) * Fx.Hump(v * .94f + .03f)); }
                            paint.Pull((int)(g.seed * 7.9f), c, gone * .7f); break;
                        }
                    case Gk.Pop:
                        { float s = g.r * (Soft ? .6f : 1f) * Mathf.Sin(Mathf.Clamp01(p * 1.15f) * 3.1416f); paint.Add = Mathf.Max(g.add, .7f); paint.Pic(g.x, g.y, -.6f, s, g.seed * .5f + p * .5f * calm, FxCanvas.Star8, c); paint.Pic(g.x, g.y, -.5f, s * 1.5f, g.seed * 6, FxCanvas.Pool, c.FxA(.45f)); break; }
                    case Gk.Spiral:
                        {
                            float head = Fx.Out(p * 1.3f), tail = Fx.S(.35f, 1f, p); paint.Path(); const int n = 60; for (int k = 0; k <= n; k++) { float u = Mathf.Lerp(tail, head, k / (float)n), a = s0 + u * 11f + g.t * .8f * calm, r = g.r * (.12f + .88f * u); paint.To(g.x + Mathf.Cos(a) * r, g.y + Mathf.Sin(a) * r * .8f, -.4f, g.w * Fx.Hump(k / (float)n * .94f + .03f)); }
                            paint.Pull(3, c, gone * .5f); break;
                        }
                    case Gk.Petals:  // the flock opens: curved strokes leaning one way, like a flower
                        { int n = 22; for (int k = 0; k < n; k++) { float h = Fx.H(k, (int)(g.seed * 997)), h2 = Fx.H(k, 19), a = s0 + (k + .7f * h) * 6.2832f / n + o * .35f, r0 = g.r * (.30f + .50f * o) * (.75f + .5f * h2), l = g.r * (.10f + .16f * h) * Fx.Hump(p * .9f + .08f), lean = a + .55f; paint.Mark(g.x + Mathf.Cos(a) * r0, g.y + Mathf.Sin(a) * r0, -.4f, Mathf.Cos(lean) * l, Mathf.Sin(lean) * l, g.w * (.5f + .8f * h2) * (1 - .4f * p), k & 7, c.FxA(.5f + .5f * h), gone); } break; }
                    case Gk.Bell:  // sound you can see: each ring is a struck note
                        { for (int k = 0; k < 4; k++) { float q = Mathf.Clamp01(p * 1.6f - k * .2f); if (q <= 0 || q >= 1) continue; paint.Ring(g.x, g.y, .4f, g.r * (.08f + .92f * q), g.w * (1.2f - q), s0 + k, 6.1f, (k * 2 + 1) & 7, c.FxA(1 - .15f * k), Fx.S(.35f, 1, q), g.r * .035f * (1 - q), 18, .92f); } break; }
                    case Gk.Link:
                        { float h = Fx.S(0, .5f, p); paint.Mark(Mathf.Lerp(g.x, (g.x + g.x2) * .5f, h), Mathf.Lerp(g.y, (g.y + g.y2) * .5f, h), .5f, (g.x2 - g.x) * .5f * h, (g.y2 - g.y) * .5f * h, g.w, 5, c, gone * .4f); break; }
                    case Gk.Rays:  // flicks of a rigger brush, thick where they start and gone where they end
                        { int n = 34; for (int k = 0; k < n; k++) { float h = Fx.H(k, (int)(g.seed * 997)), a = s0 + (k + .6f * h) * 6.2832f / n, l = g.r * (.30f + .70f * Fx.H(k, 7) * Fx.H(k, 8) * 1.4f), r0 = l * (.30f + .70f * o), hl = l * .20f * Fx.Hump(p * .85f + .12f), cs = Mathf.Cos(a), sn = Mathf.Sin(a); paint.Mark(g.x + cs * r0, g.y + sn * r0, -.4f, -cs * hl, -sn * hl, g.w * (.45f + .7f * Fx.H(k, 3)), FxCanvas.Spark, c.FxA(.5f + .5f * h), gone); } break; }
                    case Gk.Edge:  // sparks run round a painted opening. r half width, x2 half height
                        { int n = 30; for (int k = 0; k < n; k++) { float a = k * 6.2832f / n + p * 1.6f * calm, cs = Mathf.Cos(a), sn = Mathf.Sin(a), q = 1 + o * .22f * Fx.H(k, 5), l = .32f * U * Fx.Hump(p); paint.Mark(g.x + cs * g.r * q, g.y + sn * g.x2 * q, -.4f, -sn * l, cs * l, g.w, FxCanvas.Spark, c, gone); } break; }
                }
            }
            paint.Add = 0; paint.Lit = 1;
        }
    }
}
