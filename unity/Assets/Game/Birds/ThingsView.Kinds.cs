using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // What each thing looks like. Every one has a shape or a movement of its own, never only a colour.
    public sealed partial class ThingsView
    {
        float Night => Mathf.Clamp01(G.Dusk01);
        bool Zoomed => D.Rig.ViewHeight < 20;

        // ---- a lone bird, calling ------------------------------------------------------------------------------------------
        void DrawStraggler(Seen s, float dt)
        {
            var t = s.t; int kind = (int)t.Bird, n = Mathf.Clamp(Mathf.RoundToInt(t.Amount), 1, q == Quality.Low ? 8 : 22); float a = s.fade, size = KindSpan[kind] * BirdSize, spread = Mathf.Max(.5f, t.R * .55f);
            bool wet = G.S.Act == ActId.Marsh || G.S.Act == ActId.Coast, sits = wet && t.Variant == 1 && t.State == 0;
            float period = 2.6f + Fx.H(t.Id) * 1.4f, ph = s.call / period, beat = ph - Mathf.Floor(ph), call = Mathf.Exp(-beat * 5f) * (beat < .02f ? beat * 50 : 1), hot = Mathf.Max(call, s.near); int calls = (int)ph;
            float dx = G.Flock.CenterX - t.X, dy = G.Flock.CenterY - t.Y, dl = Mathf.Sqrt(dx * dx + dy * dy) + .01f; dx /= dl; dy /= dl;
            // the soft light they stand in, a loose brush ring, and the call itself, aimed at you
            paint.Add = .75f; paint.Lit = 0; paint.Pic(t.X, t.Y, .9f, (1.25f + .25f * hot) * U * (1 + spread * .3f), t.Id, FxCanvas.Pool, Sunlit.FxA(a * (.10f + .16f * hot)));
            paint.Add = .25f; float rr = (.95f + spread * .55f) * U * (1.0f - .12f * s.near); paint.Ring(t.X, t.Y, .6f, rr, .036f * U * (1 + .4f * hot), T * .22f + t.Id, 4.2f, t.Id & 7, Color.Lerp(Cream, Sunlit, .6f).FxA(a * (.07f + .30f * hot)), .30f);
            if (beat < .5f && !Soft || beat < .8f && Soft) { float p = beat / (Soft ? .8f : .5f), r = (.55f + .75f * p) * U; paint.Pic(t.X + dx * r, t.Y + dy * r, -.6f, .62f * U * (.6f + .5f * p), Mathf.Atan2(dy, dx), FxCanvas.Chirp, Cream.FxK(1.2f).FxA(a * (1 - p)), p * .5f); }
            paint.Add = .8f; paint.Pic(t.X + .35f * size, t.Y + (.55f * size) + .1f, -.7f, .42f * U * (.35f + .65f * hot), .2f + .1f * Mathf.Sin(T * 2), FxCanvas.Glint, Cream.FxK(1.7f).FxA(a * (.35f + .65f * hot)));
            paint.Add = 0; paint.Lit = 1;
            for (int i = 0; i < n; i++)
            {
                float h = Fx.H(t.Id, i), h2 = Fx.H(t.Id, i + 50);
                if (sits && i < 5)
                {
                    float px = t.X + (i == 0 ? 0 : (h - .5f) * spread * 3.4f), top = t.Y - .30f * size + (i == 0 ? 0 : (h2 - .6f) * 1.2f), sway = Mathf.Sin(T * 1.1f + h * 9) * .07f * (Calm ? .4f : 1), bx = px + sway, face = dx > 0 ? 1 : -1; if (Fx.H(i, calls) > .8f) face = -face;
                    ReedStem(px, bx, top, .5f + h * .2f, a, h);
                    float hop = Mathf.Max(0, Mathf.Sin(call * 3.1f)) * .05f * size + s.near * .06f * size * Mathf.Abs(Mathf.Sin(T * 13 + h * 7));
                    Perched(kind, bx, top + hop, .3f + h * .2f, face, .56f * size, sway * -.8f + .10f * call * face, a, .35f + .65f * hot);
                }
                else
                {   // loitering: slow loops, one bird after another
                    float w = (.55f + .35f * h) * (Calm ? .6f : 1f) * (1 + s.near * .7f) * (h2 > .5f ? 1 : -1), an = T * w + h * 6.28f, rx = spread * (.35f + .85f * h2) + .25f, ry = rx * .5f, z = Mathf.Sin(an) * .8f;
                    float x = t.X + Mathf.Cos(an) * rx, y = t.Y + Mathf.Sin(an * 2) * ry * .35f + Mathf.Sin(an + h) * ry * .4f, vx = -Mathf.Sin(an) * rx * w, vy = (Mathf.Cos(an * 2) * .7f + Mathf.Cos(an + h) * .4f) * ry * w; if (n == 1) { x = t.X + (x - t.X) * .8f; }
                    float gl = Fx.S(.35f, .8f, .5f + .5f * Mathf.Sin(T * .9f + h * 20));
                    Bird(kind, x, y, z, vx, vy * .8f, Mathf.Cos(an) * .5f, .55f + .35f * Mathf.Sin(an * 1.3f), size, T * (5.2f + h * 2.2f) + h, gl * (1 - s.near), 0, a, .35f + .65f * hot);
                }
            }
        }
        /// Birds agent draws the flock at this span; ours match.
        float BirdSize => D.Birds.Span;

        void ReedStem(float x, float bx, float top, float z, float a, float h)
        {
            if (top < .2f) return; paint.Lit = 1; paint.Add = 0; paint.Path(); for (int k = 0; k <= 6; k++) { float u = k / 6f; paint.To(Mathf.Lerp(x - (bx - x), bx, u * u) + (h - .5f) * .4f * (1 - u), top * u - .15f, z, Mathf.Lerp(.055f, .03f, u)); } paint.Pull(1, Reed.FxA(a), 0, .05f, .7f);
            paint.Mark(bx + .02f, top - .28f, z - .05f, .02f, .24f, .075f, FxCanvas.Fat + 2, Rust.FxK(.7f).FxA(a)); // the seed head it holds on to
            paint.Path(); float d = h > .5f ? 1 : -1; for (int k = 0; k <= 5; k++) { float u = k / 5f; paint.To(x + d * u * (.5f + h), top * .35f + u * (.9f - u * .55f) * top * .5f, z + .05f, .055f * Mathf.Sin((u * .9f + .1f) * 3.1f)); } paint.Pull(4, Moss.FxA(a), 0, .05f, .8f);
        }

        static readonly Color Umber = Fx.Lin(.30f, .17f, .13f), Dusky = Fx.Lin(.62f, .43f, .40f);
        // ---- midges: gold dust that is alive -------------------------------------------------------------------------------
        void DrawMidges(Seen s, float dt)
        {
            var t = s.t; float left = Mathf.Clamp01(t.Amount / Mathf.Max(.01f, t.Max)), R = Mathf.Max(.8f, t.R), a = s.fade; int full = (int)(Mathf.Clamp(30 + R * 15, 34, 90) * (q == Quality.Low ? .5f : q == Quality.Medium ? .75f : 1)), n = (int)(full * left + .5f);
            float bx = Mathf.Sin(T * .31f + t.Id) * R * .16f, by = Mathf.Sin(T * .43f + t.Id * 2) * R * .12f, sz = Mathf.Lerp(.034f, .125f, Mathf.Clamp01((D.Rig.ViewHeight - 9) / 45));
            var f = G.Flock; float px = f.CenterX - t.X, py = f.CenterY - t.Y, pl = Mathf.Sqrt(px * px + py * py) + .01f; px /= pl; py /= pl; float pull = s.near * R * .35f, low = Fx.S(.6f, 3.0f, t.Y);
            // the haze they hang in: a breath of warm air, never a lamp
            var warm = Color.Lerp(Amber, Sunlit, .6f); paint.Add = .7f; paint.Lit = 0; paint.Pic(t.X + bx, t.Y + by, 1.2f, R * 1.15f, t.Id, FxCanvas.Pool, warm.FxA(a * low * (.035f + .06f * left + .05f * s.near)));
            float speed = Calm ? .4f : .75f;
            for (int i = 0; i < n; i++)
            {   // a loose standing column, thick in the middle and thin at the edge
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id + 3), w = (.5f + .9f * h) * speed, a1 = T * w + h2 * 6.28f, a2 = T * w * 1.37f + h * 40, a3 = T * w * .61f + h * 77, r = R * (.12f + .88f * h2 * h2), jx = Mathf.Sin(T * 5.3f * speed + h * 90) * .05f, jy = Mathf.Cos(T * 6.1f * speed + h2 * 70) * .06f;
                float column = Mathf.Sin(T * 1.2f * speed + h * 6.28f) * .22f * R; // midges dance up and down together
                float x = t.X + bx + (Mathf.Cos(a1) * .58f + Mathf.Cos(a3) * .40f) * r + jx + px * pull * h, y = t.Y + by + (Mathf.Sin(a2) * .52f + Mathf.Sin(a3 * 1.3f + 2) * .40f) * r + column + jy + py * pull * h, z = .3f + Mathf.Sin(a1) * R * .3f;
                float vx = -Mathf.Sin(a1) * r * w + Mathf.Cos(T * 5.3f + h * 90) * .2f, vy = Mathf.Cos(a2) * r * .7f * w - Mathf.Sin(T * 6.1f + h2 * 70) * .3f, v = Mathf.Sqrt(vx * vx + vy * vy) + .01f;
                float lit = .5f + .5f * Mathf.Sin(T * (1.6f + 2.4f * h) * speed + h2 * 50); lit *= lit * lit; float k = a * Fx.S(.5f, 2.4f, y) * (.42f + .50f * lit); var c = Color.Lerp(h > .55f ? Straw : warm, Cream, lit * .5f).FxK(.62f + (Soft ? .3f : .8f) * lit); float sc = sz * (.7f + .7f * h2 * h), dk = i % 5 < 3 ? bright : 0; c = Color.Lerp(c, Umber, dk); k = Mathf.Lerp(k, a * Fx.S(.5f, 2.4f, y) * (.50f + .25f * h), dk);
                if (Zoomed && (i % 4) == 0) { paint.Add = .25f * (1 - dk); paint.Pic(x, y, z, sc * 1.9f, Mathf.Sin(T * 3 + h * 9) * .5f, FxCanvas.Midge + ((int)(T * 17 + h * 9) & 1), c.FxA(k)); }
                else { paint.Add = .35f * (1 - dk); float l = sc * (1.05f + Mathf.Min(.7f, v * .16f)); paint.Mark(x, y, z, vx / v * l, vy / v * l, sc * .72f, FxCanvas.Dab + i % 6, c.FxA(k)); }
                if ((i & 15) == 3) { paint.Add = .9f; paint.Pic(x, y, z + .1f, sc * 4f, 0, FxCanvas.Pool, warm.FxA(k * .22f * lit)); }
            }
            Eaten(s, full, left, R, 0, sz, bx, by);
        }
        /// What left the cloud since last frame flies into real birds.
        void Eaten(Seen s, int full, float left, float R, int what, float sz, float bx, float by)
        {
            var t = s.t; float lost = s.last - t.Amount; if (lost <= 0 || t.Max <= 0) return; s.pop += lost / t.Max * full; int n = Mathf.Min(24, (int)s.pop); s.pop -= n;
            for (int i = 0; i < n; i++)
            {
                float a = R01() * 6.28f, r = R * Mathf.Sqrt(R01()) * .9f, x = t.X + bx + Mathf.Cos(a) * r, y = t.Y + by + Mathf.Sin(a) * r * .8f;
                if (what == 0) Spawn(x, y, RS(), -Mathf.Sin(a) * 4, Mathf.Cos(a) * 4, .55f + .5f * R01(), sz * 1.7f, FxCanvas.Spark, Gold.FxK(1.15f).FxA(.75f), Mo.Pull | Mo.Along, .55f, 0);
                else if (what == 1) Spawn(x, y, RS(), RS() * 3, 1 + R01() * 3, .8f + .6f * R01(), .15f * Mathf.Sqrt(U), FxCanvas.Down + (i & 1), Cream.FxK(.85f).FxA(.8f), Mo.Pull | Mo.Upright, .15f, .7f);
                else Spawn(x, y, RS(), RS() * 3, 2 + R01() * 3, .6f + .4f * R01(), .13f * U, FxCanvas.Berry, Berry.FxK(1.3f), Mo.Pull, .05f, .9f);
            }
        }

        // ---- thistledown ---------------------------------------------------------------------------------------------------
        void DrawSeeds(Seen s, float dt)
        {
            var t = s.t; float left = Mathf.Clamp01(t.Amount / Mathf.Max(.01f, t.Max)), R = Mathf.Max(.8f, t.R), a = s.fade; int full = (int)(Mathf.Clamp(9 + R * 6, 11, 32) * (q == Quality.Low ? .7f : 1)), n = Mathf.CeilToInt(full * left); float sz = .175f * Mathf.Sqrt(U), wind = 1 + s.near;
            bool head = t.Variant == 0 && G.S.Act == ActId.Marsh && s.aimY < 3.4f; if (head) Thistle(s.aimX, 1.7f + .5f * Fx.H(t.Id), a, left, t.Id);
            for (int i = 0; i < n; i++)
            {
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id + 9), cyc = T * (.05f + .05f * h) * (Calm ? .5f : 1) * wind + h2, u = cyc - Mathf.Floor(cyc), x, y, k = Fx.Hump(u);
                if (head && (i & 3) == 3) { x = Mathf.Lerp(s.aimX, t.X, u) + Mathf.Sin(T * .8f + h * 20) * .3f; y = Mathf.Lerp(2f, t.Y, Mathf.Sqrt(u)) + Mathf.Sin(T * .6f + h2 * 30) * .3f; }   // some still leaving the plant
                else { x = t.X + (u - .5f) * R * 2.1f; y = t.Y + (h - .5f) * R * 1.5f + Mathf.Sin(T * .7f + h2 * 30 + u * 5) * .35f; }
                float glow = .6f + .4f * Mathf.Sin(T * .9f + h * 40), z = (h - .5f) * R; float dk = bright * (i % 3 == 0 ? .1f : .8f); paint.Lit = .7f * (1 - dk); paint.Add = .15f * (1 - dk); paint.Pic(x, y, z, sz * (.65f + .7f * h2), Mathf.Sin(T * .8f + h * 30) * .35f + .2f, FxCanvas.Down + (i & 1), Color.Lerp(Cream.FxK(.80f + .30f * glow), Dusky, dk).FxA(a * k * .85f));
                if ((i & 7) == 0) { paint.Lit = 0; paint.Add = .85f; paint.Pic(x, y + sz * .1f, z + .1f, sz * 1.1f, 0, FxCanvas.Pool, Sunlit.FxA(a * k * .10f * glow)); }
            }
            paint.Add = 0; paint.Lit = 1; Eaten(s, full * 2, left, R, 1, sz, 0, 0);
        }
        void Thistle(float x, float y, float a, float left, int id)
        {
            float sway = Mathf.Sin(T * .9f + id) * .08f * (Calm ? .4f : 1); paint.Lit = 1; paint.Add = 0;
            for (int j = 0; j < 3; j++)
            {
                float ox = (j - 1) * .42f, ty = y * (j == 1 ? 1 : .68f + .1f * j), hx = x + ox * 1.4f + sway; if (ty < .3f) ty = .3f;
                paint.Path(); for (int k = 0; k <= 5; k++) { float u = k / 5f; paint.To(Mathf.Lerp(x + ox * .3f, hx, u * u), ty * u - .1f, .5f, .045f * (1.2f - .5f * u)); } paint.Pull(0, Moss.FxA(a), 0, .05f, .7f);
                for (int k = 0; k < 4; k++) { float u = .2f + k * .18f, sd = (k & 1) == 0 ? 1 : -1; paint.Mark(Mathf.Lerp(x + ox * .3f, hx, u * u) + sd * .16f, ty * u + .06f, .45f, sd * .17f, .10f, .05f, FxCanvas.Fat + ((k + j) & 7), Moss.FxK(.9f).FxA(a)); }
                paint.Pic(hx, ty + .02f, .4f, .14f, 0, FxCanvas.Dab + j, Fx.Lin(.50f, .26f, .46f).FxA(a));
                paint.Add = .25f; for (int k = 0; k < 5; k++) paint.Pic(hx + Mathf.Sin(k * 1.3f - 2.6f) * .10f, ty + .14f + Mathf.Cos(k * 1.3f - 2.6f) * .06f, .35f, .20f * Mathf.Lerp(.4f, 1, left), (k - 2) * -.45f, FxCanvas.Down + (k & 1), Cream.FxK(1.3f).FxA(a)); paint.Add = 0;
            }
        }

        // ---- rowan and haw -------------------------------------------------------------------------------------------------
        void DrawBerries(Seen s, float dt)
        {
            var t = s.t; float left = Mathf.Clamp01(t.Amount / Mathf.Max(.01f, t.Max)), R = Mathf.Max(.7f, t.R), a = s.fade; int full = Mathf.Clamp((int)(5 + R * 4), 6, 18), n = Mathf.CeilToInt(full * left); float sway = Mathf.Sin(T * .8f + t.Id) * .06f, sz = Mathf.Clamp(.21f * Mathf.Sqrt(U), .20f, .46f);
            paint.Lit = 1; paint.Add = 0;
            bool air = t.Variant == 1 || t.Y > 5; float foot = t.Y - R * .55f; if (!air && t.Y < 6) for (int k = 0; k < 3; k++) { paint.Path(); for (int j = 0; j <= 5; j++) { float u = j / 5f; paint.To(t.X + (k - 1) * .5f * (1 - u) * (1 - u) + Mathf.Sin(u * 3.1f + k * 2) * .14f + sway * u * .5f, Mathf.Lerp(-.1f, foot + .1f, u), .5f + k * .05f, .085f * (1.3f - .6f * u)); } paint.Pull(k * 2 + 1, Fx.Lin(.22f, .15f, .13f).FxA(a), 0, .06f, .7f); }
            for (int b = 0; b < (air ? 1 : 3); b++)
            {   // arching twigs
                float an = 2.5f - b * .95f + Fx.H(t.Id, b) * .3f, len = R * (1.1f + .3f * Fx.H(b, t.Id)); paint.Path(); for (int k = 0; k <= 8; k++) { float u = k / 8f; paint.To(t.X + Mathf.Cos(an) * len * u + sway * u, t.Y - R * .55f + Mathf.Sin(an) * len * u - u * u * R * .35f, .4f, .06f * (1.1f - u)); } paint.Pull(b * 2, Fx.Lin(.26f, .17f, .14f).FxA(a), 0, .06f, .75f);
                for (int k = 0; k < 7; k++) { float u = .25f + k * .11f, sd = (k & 1) == 0 ? 1 : -1, x = t.X + Mathf.Cos(an) * len * u + sway * u, y = t.Y - R * .55f + Mathf.Sin(an) * len * u - u * u * R * .35f; paint.Pic(x + sd * sz * .5f, y + sz * .25f, .3f, sz * .75f, an - 1.57f + sd * -1.0f + Mathf.Sin(T * 1.7f + k) * .1f, FxCanvas.Leaf + (k % 3), (k % 3 == 0 ? Rust.FxK(.42f) : k % 3 == 1 ? Amber.FxK(.26f) : Moss.FxK(.5f)).FxA(a)); }
            }
            for (int i = 0; i < n; i++)
            {
                float h = Fx.H(t.Id, i + 20), h2 = Fx.H(i, t.Id + 21), an = 2.5f - (i % 3) * .95f + Fx.H(t.Id, i % 3) * .3f, len = R * (1.1f + .3f * Fx.H(i % 3, t.Id)), u = .3f + .7f * h, x = t.X + Mathf.Cos(an) * len * u + sway * u, y = t.Y - R * .55f + Mathf.Sin(an) * len * u - u * u * R * .35f - sz * .8f;
                paint.Pic(x, y, .1f - h2 * .2f, sz * (.8f + .4f * h2), Mathf.Sin(T * 1.4f + h * 20) * .12f, FxCanvas.Berries, Berry.FxK(.20f + .16f * h2).FxA(a)); paint.Pic(x - sz * .12f, y + sz * .14f, -.12f, sz * (.42f + .2f * h2), h * 6, FxCanvas.Berries, Berry.FxK(.55f).FxA(a));
                paint.Add = .8f; paint.Lit = 0; paint.Pic(x + sz * .3f, y + sz * .4f, -.2f, sz * .30f * (.5f + .5f * Mathf.Sin(T * 1.9f + h * 30)), .3f, FxCanvas.Glint, Cream.FxA(a * .8f)); paint.Add = 0; paint.Lit = 1;
            }
            Eaten(s, full * 3, left, R, 2, sz, 0, 0);
        }

        // ---- warm air ------------------------------------------------------------------------------------------------------
        void DrawThermal(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, R = Mathf.Max(1.2f, t.R), H = Mathf.Max(4f, t.R2 > 1.5f ? t.R2 * 2 : 14f), bot = t.R2 > 1.5f ? t.Y - t.R2 : Mathf.Max(.2f, t.Y - H * .5f), ch = Mathf.Clamp01(t.Charge), lift = t.State == 1 ? 1 : 0; float e = Mathf.Max(ch, lift);
            s.tt += dt * (.35f + 1.9f * e) * (Calm ? .45f : 1f); int n = (int)(Mathf.Lerp(9, 20, e) * (q == Quality.Low ? .6f : 1)); var c = Color.Lerp(Straw, Gold.FxK(1.5f), e); paint.Lit = 0;
            paint.Add = .7f; paint.Mark(t.X, bot + H * .5f, 1.6f, 0, H * .55f, R * 1.15f, FxCanvas.Mist, Amber.FxA(a * (.10f + .18f * e)));
            for (int i = 0; i < n; i++)
            {   // each pull winds round the column and climbs
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id), sp = s.tt * (.20f + .14f * h) + h2, u0 = sp - Mathf.Floor(sp), turns = Mathf.Lerp(.55f, .95f, e), a0 = h * 6.28f + s.tt * 1.1f, len = .16f + .10f * h; float k = Fx.Hump(u0); if (k < .03f) continue;
                paint.Path(); const int m = 14; float back = 0;
                for (int j = 0; j <= m; j++)
                {
                    float v = j / (float)m, u = u0 * (1 - len) + v * len, an = a0 + (u0 * 2 + v * turns) * 6.28f, r = R * (.62f + .42f * u + .10f * Mathf.Sin(u * 9 + h * 6)) * (1 - .25f * e * (1 - u)), cz = Mathf.Sin(an); back += cz;
                    paint.To(t.X + Mathf.Cos(an) * r + Mathf.Sin(u * 5 + T * .4f) * R * .10f, bot + u * H + cz * R * .10f, cz * R * .6f, .085f * U * (.6f + .6f * h2) * Fx.Hump(v * .94f + .03f) * (1 + .4f * e), .62f - .38f * cz);
                }
                paint.Add = .30f + .35f * e; paint.Pull(i & 7, c.FxA(a * k * (.42f + .55f * e)));
            }
            int nl = (int)(Mathf.Lerp(7, 24, e) * (q == Quality.Low ? .5f : 1)); paint.Add = 0; paint.Lit = 1;
            for (int i = 0; i < nl; i++)
            {
                float h = Fx.H(t.Id + 5, i), h2 = Fx.H(i, t.Id + 6), sp = s.tt * (.11f + .10f * h) + h2, u = sp - Mathf.Floor(sp), an = s.tt * (1.6f + h) + h2 * 20, r = R * (.35f + .7f * h) * (.7f + .4f * u);
                paint.Pic(t.X + Mathf.Cos(an) * r, bot + u * H, Mathf.Sin(an) * R * .5f, (.12f + .08f * h2) * U, an * 1.3f, FxCanvas.Leaf + i % 3, (i % 3 == 0 ? Rust : i % 3 == 1 ? Amber.FxK(.8f) : Moss).FxA(a * Fx.Hump(u)), 0, .35f + .65f * Mathf.Abs(Mathf.Cos(an * 1.7f)));
            }
            // the winding-up ring: closes as the charge grows, so you can see how much is left to do
            if (ch > .02f && lift == 0) { paint.Lit = 0; paint.Add = .5f; paint.Ring(t.X, t.Y, -.8f, R * 1.12f, .06f * U, 1.57f, -6.28f * ch, 0, Gold.FxK(1.2f).FxA(a * .8f), .1f, 0, 9, .42f); }
            paint.Lit = 1; paint.Add = 0;
        }

        // ---- a gap worth threading -----------------------------------------------------------------------------------------
        void DrawArch(Seen s, float dt)
        {   // a lit edge, pulled in a few long dry strokes that do not meet. From afar it is nearly nothing; it warms as the flock comes near
            var t = s.t; float a = s.fade, hw = Mathf.Max(.6f, t.R), hh = Mathf.Max(.6f, t.R2), ch = Mathf.Clamp01(t.Charge), near = s.near * s.near, e = Mathf.Max(near * .4f, ch), done = t.State == 2 ? .4f : 1, vis = a * done * (.035f + .30f * near + .45f * ch); paint.Lit = 0;
            var c = Color.Lerp(Color.Lerp(Sunlit, Cream, .35f), Gold.FxK(1.3f), ch * .7f); float slow = Calm ? .4f : 1, sq = Mathf.Sqrt(U);
            paint.Add = .75f; paint.Pic(t.X, t.Y, 1.4f, Mathf.Min(hw, hh) * 1.4f, 0, FxCanvas.Pool, Sunlit.FxA(a * done * (.10f * near + .18f * ch)), 0, hw / Mathf.Min(hw, hh));
            const int arcs = 7, m = 12;
            for (int i = 0; i < arcs; i++)
            {
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id), span = 6.2832f / arcs * (.50f + .42f * h), a0 = (i + .25f * h2) * 6.2832f / arcs + 1.7f + T * .025f * slow, breathe = .72f + .28f * Mathf.Sin(T * .8f * slow + i * 1.9f), off = 1 + .05f * (h2 - .5f); paint.Path();
                for (int j = 0; j <= m; j++)
                {
                    float v = j / (float)m, an = a0 + span * v, cs = Mathf.Cos(an), sn = Mathf.Sin(an), pw = .72f, ex = Mathf.Sign(cs) * Mathf.Pow(Mathf.Abs(cs), pw), ey = Mathf.Sign(sn) * Mathf.Pow(Mathf.Abs(sn), sn > 0 ? 1f : pw), wob = off + .012f * Mathf.Sin(an * 5 + h * 20); // round at the top, squarer at the foot
                    float facing = .55f + .45f * Mathf.Clamp(cs * sunSide + sn * .5f, -1, 1); paint.To(t.X + ex * hw * wob, t.Y + ey * hh * wob, .4f + (h - .5f) * .5f, .050f * sq * (.55f + .6f * h) * (.25f + .75f * Fx.Hump(v * .9f + .06f)), facing * Mathf.Min(1, v * 5 + .1f));
                }
                paint.Add = .35f + .3f * e; paint.Pull((i * 3 + t.Id) & 7, c.FxA(vis * breathe), .22f - .15f * e, 0, .95f);
            }
            // little pulls of the brush through the gap say which way
            if (near > .02f) for (int i = 0; i < 3; i++) { float u = T * .32f * slow + i / 3f; u -= Mathf.Floor(u); float dir = G.Flock.CenterX < t.X ? 1 : -1; paint.Add = .4f; paint.Mark(t.X + dir * (u - .5f) * hw * 1.6f, t.Y + (i - 1) * hh * .22f, .3f, dir * hw * .16f, 0, .030f * U, i * 2, c.FxA(a * done * near * Fx.Hump(u) * (.22f + .3f * ch)), .2f); }
            paint.Add = 0; paint.Lit = 1;
        }

        // ---- lamps and lit windows -----------------------------------------------------------------------------------------
        void DrawLamp(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, on = Mathf.Clamp01(t.Amount / Mathf.Max(.01f, t.Max)), R = Mathf.Max(1, t.R), z = Mathf.Min(t.Z, 2f) - .5f, dimming = Mathf.Clamp01(t.Charge), fl = 1 - .12f * dimming * (Soft ? 0 : 1) * (.5f + .5f * Mathf.Sin(T * 17)); paint.Lit = 0;
            if (on > .02f)
            {
                paint.Add = .9f; paint.Pic(t.X, t.Y, z + .3f, R * (.28f + .34f * on), t.Id, FxCanvas.Pool, Amber.FxK(1.1f).FxA(a * on * (.20f + .2f * s.near) * fl)); paint.Pic(t.X, t.Y, z, .38f * U * (.4f + .6f * on), .4f, FxCanvas.Star8, Gold.FxK(2.2f).FxA(a * on * fl));
                paint.Add = .3f; paint.Ring(t.X, t.Y, z - .1f, R * .62f, .042f * U, 1.57f, 6.1f * on, 2, Gold.FxA(a * .5f * Fx.S(.25f, .85f, s.near)), .22f); // how much light is left, as a ring that empties
            }
            int n = Mathf.RoundToInt(Mathf.Lerp(3, 12, Mathf.Max(dimming, 1 - on)) * (t.State == 2 ? .5f : 1)); paint.Add = .55f;
            for (int i = 0; i < n; i++) { float h = Fx.H(t.Id, i), an = T * (1.1f + h) * (h > .5f ? 1 : -1) * (Calm ? .5f : 1) + h * 40, r = R * (.18f + .35f * h) * (1 + .3f * Mathf.Sin(T * 2.3f + h * 9)); paint.Pic(t.X + Mathf.Cos(an) * r, t.Y + Mathf.Sin(an * 1.3f) * r * .8f + (1 - on) * R * .4f, z - .2f, .11f * U * (.8f + .4f * h), Mathf.Sin(T * 2 + h * 9) * .5f, FxCanvas.Moth + ((int)(T * 11 + h * 7) & 1), Cream.FxK(1.3f).FxA(a * .8f), 0, .6f + .4f * Mathf.Sin(T * 19 + h * 30)); }
            paint.Add = 0; paint.Lit = 1;
        }

        // ---- wind, as a painter would draw it --------------------------------------------------------------------------------
        void DrawGust(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, L = Mathf.Max(3, t.R), H = Mathf.Max(1, t.R2), v = Mathf.Sqrt(t.VX * t.VX + t.VY * t.VY), dx = v > .1f ? t.VX / v : 1, dy = v > .1f ? t.VY / v : 0, e = Mathf.Max(s.near * .7f, t.State == 1 ? 1 : 0); int n = Mathf.Clamp((int)(5 + H * 1.6f), 6, 16); s.tt += dt * (.24f + .16f * e) * (Calm ? .5f : 1); paint.Lit = .25f;
            for (int i = 0; i < n; i++)
            {
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id + 2), sp = s.tt * (.8f + .5f * h) + h2, u0 = sp - Mathf.Floor(sp), row = ((i + .5f) / n * 2 - 1) * H * .85f, k = Fx.Hump(u0); bool curl = (i % 3) == 1; const int m = 30; paint.Path(); float cr = (.45f + .5f * h) * Mathf.Sqrt(U), dir = h2 > .5f ? 1 : -1;
                for (int j = 0; j <= m; j++)
                {
                    float w = j / (float)m, along, off; if (curl && w > .62f) { float q2 = (w - .62f) / .38f, an = -1.57f + q2 * 4.9f, rr = cr * (1 - .62f * q2); along = .62f * L * .75f + Mathf.Cos(an) * rr; off = (Mathf.Sin(an) * rr + cr) * dir; } else { along = w * L * .75f; off = 0; }
                    float px = -L + u0 * L * 1.45f + along - L * .1f, wv = Mathf.Sin(px * .35f + T * .9f + h * 6) * H * .14f + row + off; paint.To(t.X + dx * px - dy * wv, t.Y + dy * px + dx * wv, (h - .5f) * 2, .115f * U * (.6f + .8f * h) * Fx.Hump(w * .95f + .03f));
                }
                paint.Add = .30f + .2f * e; paint.Pull(i & 7, Cream.FxA(a * k * (.45f + .45f * e)));
            }
            paint.Lit = 1; for (int i = 0; i < 9; i++) { float h = Fx.H(t.Id + 8, i), sp = s.tt * (1.1f + h) + h * 7, u = sp - Mathf.Floor(sp), px = (u * 2 - 1) * L, wv = (Fx.H(i, 4) * 2 - 1) * H * .8f + Mathf.Sin(u * 14 + h * 9) * .5f; paint.Add = 0; paint.Pic(t.X + dx * px - dy * wv, t.Y + dy * px + dx * wv, -.5f, .13f * U, u * 22 + h * 6, FxCanvas.Leaf + i % 3, Rust.FxA(a * Fx.Hump(u)), 0, .4f + .6f * Mathf.Abs(Mathf.Sin(u * 20))); }
            paint.Add = 0;
        }

        // ---- the edge of the storm (the cloud and the rain are the world's; this is the front you lean on) ----------------------
        void DrawStorm(Seen s, float dt)
        {
            var t = s.t; if (t.State == 0) return; var f = G.Flock; float a = s.fade, front = t.X - t.R * .5f, ch = Mathf.Clamp01(t.Charge), gone = t.State == 2 ? 1 : 0; if (front - 14 > x1 && gone == 0) return; s.tt += dt * (Calm ? .4f : 1); float push = Mathf.Clamp01((t.Charge - s.last2) / Mathf.Max(dt, .001f) * 30); s.last2 = t.Charge; s.pop = Mathf.Lerp(s.pop, push, 1 - Mathf.Exp(-dt * 3)); int n = q == Quality.Low ? 10 : 22;
            if (gone == 0) for (int i = 0; i < n; i++)
            {   // cold air rolling off the front, towards you
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id), u = Mathf.Repeat(s.tt * (.16f + .14f * h) + h2, 1), y = 1.5f + h * 30, x = front + 8 - u * 26, k = Fx.Hump(u); bool curl = i % 3 == 0; paint.Path(); for (int j = 0; j <= 18; j++) { float w = j / 18f, an = curl && w > .6f ? (w - .6f) * 11 : 0, rr = curl && w > .6f ? 1.3f * (1 - (w - .6f) * 1.6f) : 0; paint.To(x - Mathf.Min(w, .6f) * 7 - Mathf.Sin(an) * rr, y + Mathf.Sin(w * 5 + s.tt + h * 9) * .35f + (curl && w > .6f ? (1.3f - Mathf.Cos(an) * rr) - 0 : 0), h * 2 - 1, .11f * U * Fx.Hump(w * .94f + .03f)); }
                paint.Lit = .3f; paint.Add = .25f; paint.Pull(i & 7, Silver.FxA(a * k * .5f));
            }
            // where a wide flock is leaning on it, the edge catches fire
            float e = Mathf.Max(s.pop, ch * .4f); paint.Lit = 0; for (int i = 0; i < 16; i++) { float h = Fx.H(i, 91), y = Mathf.Lerp(2, 32, (i + h) / 16f), near = Mathf.Exp(-Mathf.Pow((y - f.CenterY) / (4 + f.SpreadY * 1.5f), 2)), br = .7f + .3f * Mathf.Sin(T * 2 + i); paint.Add = .6f; paint.Mark(front + Mathf.Sin(y * .3f + T * .5f) * 1.6f + gone * 8, y, 1f, .35f, (1.2f + h) * Mathf.Sqrt(U), .26f * Mathf.Sqrt(U), FxCanvas.Fat + (i & 7), Gold.FxK(1.4f).FxA(a * br * Mathf.Clamp01(e * near * 1.4f + ch * .25f))); }
            if (gone == 0 && s.pop < .2f && Mathf.Abs(f.CenterX - front) < D.Rig.ViewWidth) for (int i = 0; i < 6; i++) { float u = Mathf.Repeat(T * .25f + i / 6f, 1), dir = (i & 1) == 0 ? 1 : -1; paint.Add = .35f; paint.Mark(f.CenterX + dir * u * f.SpreadX * 2.2f, f.CenterY + (i - 2.5f) * .5f * U, -.5f, dir * 1.3f * U, 0, .06f * U, i, Cream.FxA(a * Fx.Hump(u) * .55f)); } // spread out: strokes that open sideways from the flock
            paint.Add = 0; paint.Lit = 1;
        }

        // ---- another flock, holding a shape and waiting for you to answer it -----------------------------------------------------
        void DrawRival(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, R = Mathf.Max(2, t.R), ch = Mathf.Clamp01(t.Charge); int n = (int)(Mathf.Clamp(40 + Mathf.Sqrt(Mathf.Max(1, t.Amount)) * 9, 40, 230) * (q == Quality.Low ? .35f : q == Quality.Medium ? .65f : 1)), kind = (int)t.Bird; var shape = (FlockShape)Mathf.Clamp(t.Variant, 0, 5); float sp = (Calm ? .5f : 1) * (1 + .6f * ch), size = KindSpan[kind] * BirdSize * .8f;
            paint.Lit = 0; paint.Add = .7f; paint.Pic(t.X, t.Y, 2f, R * 1.7f, 0, FxCanvas.Pool, Violet.FxA(a * (.16f + .3f * ch))); paint.Add = .3f; if (ch > .03f) paint.Ring(t.X, t.Y, 1.2f, R * 1.45f, .13f * U, 1.57f, -6.1f * ch, 5, Color.Lerp(Silver, Gold.FxK(1.4f), ch).FxA(a * .7f), .1f); paint.Lit = 1; paint.Add = 0;
            float facing = t.VX < 0 ? -1 : 1;
            for (int i = 0; i < n; i++)
            {
                float h = Fx.H(t.Id, i), h2 = Fx.H(i, t.Id), u = (i + .5f) / n, w = T * sp, x, y, z = (h2 - .5f) * R * .5f, vx, vy;
                switch (shape)
                {
                    case FlockShape.Ball: { float an = w * (1.0f + .5f * h) + h * 6.28f, r = R * .62f * Mathf.Pow(h2, .4f), b = h * 9 + w * .3f; x = Mathf.Cos(an) * r; y = Mathf.Sin(an) * r * .55f + Mathf.Sin(b) * r * .6f; vx = -Mathf.Sin(an); vy = Mathf.Cos(an) * .55f; break; }
                    case FlockShape.Ribbon: { float q2 = (u * 2 - 1) * R * 1.35f; x = q2; y = Mathf.Sin(q2 * 1.5f / R * 2 - w * 1.6f) * R * .3f + (h - .5f) * R * .16f; vx = facing; vy = Mathf.Cos(q2 * 3f / R - w * 1.6f) * .7f; break; }
                    case FlockShape.Sheet: { x = (h * 2 - 1) * R * 1.3f; y = (h2 - .5f) * R * .30f + Mathf.Sin(x / R * 2.4f + w) * R * .14f; z = (Fx.H(i, 5) - .5f) * R; vx = facing; vy = Mathf.Cos(x / R * 2.4f + w) * .2f; break; }
                    case FlockShape.Spiral: { float an = u * 13f - w * 1.7f, r = R * (.15f + .95f * u) + (h - .5f) * .3f; x = Mathf.Cos(an) * r; y = Mathf.Sin(an) * r * .72f; vx = Mathf.Sin(an); vy = -Mathf.Cos(an) * .72f; break; }
                    case FlockShape.Bloom: { float an = h * 6.28f, b = .65f + .35f * Mathf.Sin(w * .8f), r = R * (.35f + .8f * h2) * b * (1 + .25f * Mathf.Cos(an * 5)); x = Mathf.Cos(an) * r; y = Mathf.Sin(an) * r * .85f; vx = Mathf.Cos(an); vy = Mathf.Sin(an); break; }
                    default: { float an = w * (.6f + .5f * h) + h * 6.28f; x = Mathf.Cos(an) * R * (.4f + .6f * h2); y = Mathf.Sin(an * 1.7f) * R * .4f; vx = -Mathf.Sin(an); vy = Mathf.Cos(an * 1.7f) * .5f; break; }
                }
                Bird(kind, t.X + x, t.Y + y, z, vx + .001f, vy, (h - .5f) * .8f, .5f + .5f * Mathf.Sin(w * 1.1f + h * 8), size, T * (5.5f + 2 * h) + h2, h > .7f ? .8f : 0, 0, a, .12f + .5f * ch);
            }
        }

        // ---- bells you can see -------------------------------------------------------------------------------------------------
        void DrawBell(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, R = Mathf.Max(1, t.R), sw = Mathf.Sin(T * 1.6f + t.Id) * (.10f + .5f * s.pop) * (Calm ? .5f : 1), e = Mathf.Max(s.near, Mathf.Clamp01(s.pop)); paint.Lit = 0;
            for (int side = -1; side <= 1; side += 2) for (int k = 0; k < 3; k++) { float br = .5f + .5f * Mathf.Sin(T * 2.2f - k * .9f); paint.Add = .35f; paint.Ring(t.X, t.Y, .2f, R * (.55f + .28f * k), .05f * U * (1.2f - k * .2f), (side > 0 ? -.55f : 2.59f) + sw, 1.1f, k * 2 + 1, Gold.FxK(1.1f).FxA(a * (.26f + .55f * e) * (1 - .25f * k) * (.6f + .4f * br)), .05f); }
            paint.Add = .8f; paint.Pic(t.X, t.Y, .5f, R * .8f, 0, FxCanvas.Pool, Gold.FxA(a * (.14f + .35f * e))); paint.Add = 0; paint.Lit = 1;
        }

        // ---- ships: a string of lights, a place to rest ------------------------------------------------------------------------------
        void DrawShip(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, R = Mathf.Max(2, t.R), e = Mathf.Max(s.near, t.State > 0 ? 1 : 0), bob = Mathf.Sin(T * .7f + t.Id) * .12f, z = Mathf.Min(1.2f, t.Z - .3f); paint.Lit = 0; float top = Mathf.Max(3f, t.Y);
            for (int i = 0; i < 9; i++) { float u = i / 8f * 2 - 1, x = t.X + u * R, y = top + bob + (1 - u * u) * 1.1f - 1.0f, tw = .8f + .2f * Mathf.Sin(T * 2.1f + i * 1.7f), k = (.10f + .10f * e) * Mathf.Sqrt(U); paint.Add = .9f; paint.Pic(x, y, z, k * 5f, i, FxCanvas.Pool, Amber.FxA(a * .34f * tw)); paint.Add = .6f; paint.Pic(x, y, z - .05f, k * 1.3f, 0, FxCanvas.Flame, Gold.FxK(2.4f * tw).FxA(a)); }
            paint.Add = .3f; paint.Path(); for (int i = 0; i <= 16; i++) { float u = i / 8f - 1; paint.To(t.X + u * R, top + bob + (1 - u * u) * 1.1f - .86f, z + .1f, .02f * U); } paint.Pull(0, Slate.FxA(a), 0, .1f, .6f);
            paint.Add = .8f; paint.Pic(t.X, top + 1.6f + bob, z, .5f * U * (.7f + .3f * e), .1f, FxCanvas.Glint, Cream.FxK(1.8f).FxA(a * (.6f + .4f * e)));
            for (int i = 0; i < 6; i++) { float u = (i + .5f) / 6 * 2 - 1, wv = Mathf.Sin(T * 1.3f + i * 2) * .3f; paint.Add = .75f; paint.Mark(t.X + u * R + wv, .06f, z - .4f, .55f + .4f * Fx.H(i, 3), 0, .10f, i, Amber.FxK(1.3f).FxA(a * .5f)); } // its lights on the sea
            if (e > .02f) { paint.Add = .35f; paint.Ring(t.X, top, z - .3f, R * 1.15f, .07f * U, 1.57f, 6.28f * Mathf.Clamp01(Mathf.Max(t.Charge, t.State > 0 ? 1 : 0)), 3, Gold.FxK(1.2f).FxA(a * .8f)); }
            paint.Add = 0; paint.Lit = 1;
        }

        // ---- stars --------------------------------------------------------------------------------------------------------------
        void DrawStar(Seen s, float dt)
        {
            var t = s.t; bool lit = t.State > 0; float a = s.fade, tw = .75f + .25f * Mathf.Sin(T * 1.7f + t.Id * 2.1f), k = lit ? 1 : .38f + .25f * s.near + .4f * t.Charge, sz = (.62f + .3f * Fx.H(t.Id)) * U; float z = Mathf.Min(6, Mathf.Max(1, t.Z)); paint.Lit = 0;
            paint.Add = .9f; paint.Pic(t.X, t.Y, z + .3f, sz * (lit ? 2.6f : 1.3f), t.Id, FxCanvas.Pool, Silver.FxA(a * k * .40f * tw)); paint.Pic(t.X, t.Y, z, sz * k * (lit ? 1.15f : .8f), .05f * Mathf.Sin(T * .6f + t.Id), lit ? FxCanvas.Star8 : FxCanvas.Glint, Silver.FxK(lit ? 2.4f : 1.2f).FxA(a * (.5f + .5f * k)));
            if (!lit) { paint.Add = .4f; paint.Ring(t.X, t.Y, z - .1f, sz * 1.5f, .05f * U, T * .3f + t.Id, 1.6f + 4.6f * Mathf.Clamp01(t.Charge), 2, Silver.FxA(a * (.35f + .5f * s.near)), .1f); }
            else // join the nearest lit star on the left: a constellation grows as you go
            {
                Seen best = null; float bd = 26f * 26f; for (int i = 0; i < seen.Count; i++) { var o = seen[i]; if (o == s || o.t.Kind != ThingKind.Star || o.t.State == 0 || o.t.X >= t.X) continue; float dx = o.t.X - t.X, dy = o.t.Y - t.Y, d = dx * dx + dy * dy; if (d < bd) { bd = d; best = o; } }
                if (best != null) { float l = Mathf.Sqrt(bd), ux = (best.t.X - t.X) / l, uy = (best.t.Y - t.Y) / l, g = sz * 1.1f; if (l > g * 2.4f) { s.pop = Mathf.Min(1, s.pop); s.tt = Mathf.Min(1, s.tt + dt * .8f); float hl = (l - g * 2) * .5f * s.tt; paint.Add = .6f; paint.Mark(t.X + ux * (g + hl), t.Y + uy * (g + hl), z + .2f, ux * hl, uy * hl, .045f * U, 5, Silver.FxA(a * .55f * tw)); } }
            }
            paint.Add = 0; paint.Lit = 1;
        }

        // ---- one-off wonders ------------------------------------------------------------------------------------------------------
        void DrawGlimmer(Seen s, float dt)
        {
            var t = s.t; float a = s.fade, bob = Mathf.Sin(T * .9f + t.Id) * .25f, x = t.X, y = t.Y + bob, k = Mathf.Sqrt(U); paint.Lit = 0; paint.Add = .8f; paint.Pic(x, y, .8f, 1.5f * U, T * .1f, FxCanvas.Pool, Cream.FxA(a * (.30f + .3f * s.near)));
            for (int i = 0; i < 7; i++) { float h = Fx.H(t.Id, i), u = T * (.35f + .2f * h) + h; u -= Mathf.Floor(u); float an = h * 6.28f * 3 + T * .5f; paint.Pic(x + Mathf.Cos(an) * (.6f + .7f * u) * k, y + Mathf.Sin(an) * (.6f + .7f * u) * k, -.5f, .20f * k * Fx.Hump(u), h * 3, FxCanvas.Glint, Cream.FxK(1.8f).FxA(a)); }
            paint.Add = 0; paint.Lit = 1; bool bird = t.Bird == BirdKind.White || t.Bird == BirdKind.Rose;
            if (!bird && t.Variant == 2) Kite(x, y, k, a, t.Id); else if (!bird && t.Variant == 3) Balloon(x, y, k, a);
            else { float an = T * .8f, vx = Mathf.Cos(an); int kd = bird ? (int)t.Bird : (int)BirdKind.White; Bird(kd, x + Mathf.Sin(an) * .7f, y, 0, vx, .25f * Mathf.Sin(an * 2), Mathf.Sin(an) * .6f, .7f, 1.15f * KindSpan[kd] * k, T * 5.4f, .4f + .4f * Mathf.Sin(T * .7f), 0, a, .8f); }
        }
        void Kite(float x, float y, float k, float a, int id)
        {
            float r = .25f + Mathf.Sin(T * 1.1f) * .15f, cs = Mathf.Cos(r), sn = Mathf.Sin(r); void P(float ax, float ay, float bx, float by, float w, int cell, Color c) { float mx = (ax + bx) * .5f * k, my = (ay + by) * .5f * k, dx = (bx - ax) * .5f * k, dy = (by - ay) * .5f * k; paint.Mark(x + mx * cs - my * sn, y + mx * sn + my * cs, -.1f, dx * cs - dy * sn, dx * sn + dy * cs, w * k, cell, c.FxA(a)); }
            for (int i = 0; i < 5; i++) { float u = (i + .5f) / 5, w = Mathf.Lerp(.05f, .5f, 1 - Mathf.Abs(u - .36f) / .64f); P(-w, .7f - u * 1.6f, 0, .72f - u * 1.6f, .19f, FxCanvas.Fat + i, Coral); P(0, .72f - u * 1.6f, w, .7f - u * 1.6f, .19f, FxCanvas.Fat + ((i + 3) & 7), Gold); }
            P(0, .85f, 0, -.95f, .03f, 0, Ink); P(-.55f, .16f, .55f, .16f, .025f, 1, Ink);
            paint.Path(); for (int i = 0; i <= 20; i++) { float u = i / 20f; paint.To(x + sn * k + Mathf.Sin(u * 9 - T * 4) * .28f * u * k + u * k * .8f, y - (.95f + u * 1.7f) * k, 0, .02f * k); } paint.Pull(0, Ink.FxA(a), 0, .1f, .7f);
            for (int i = 1; i < 5; i++) { float u = i / 5f, tx = x + sn * k + Mathf.Sin(u * 9 - T * 4) * .28f * u * k + u * k * .8f, ty = y - (.95f + u * 1.7f) * k; paint.Pic(tx, ty, -.15f, .13f * k, u * 5 + T, FxCanvas.Moth + 1, ((i & 1) == 0 ? Rose : Silver).FxA(a)); }
        }
        void Balloon(float x, float y, float k, float a)
        {
            paint.Path(); for (int i = 0; i <= 14; i++) { float u = i / 14f; paint.To(x + Mathf.Sin(u * 7 - T * 1.8f) * .16f * u * k, y - (.42f + u * 1.7f) * k, .1f, .018f * k); } paint.Pull(1, Ink.FxA(a), 0, .1f, .7f);
            paint.Pic(x, y, 0, .95f * k, 3.14f + Mathf.Sin(T * .9f) * .1f, FxCanvas.Berry, Coral.FxK(1.2f).FxA(a)); paint.Add = .7f; paint.Lit = 0; paint.Mark(x - .2f * k, y + .25f * k, -.1f, .10f * k, .16f * k, .07f * k, FxCanvas.Fat + 1, Cream.FxA(a * .8f)); paint.Add = 0; paint.Lit = 1;
        }
    }
}
