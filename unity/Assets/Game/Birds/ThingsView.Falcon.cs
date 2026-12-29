using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // The dance partner. He is always beautiful and always late.
    public sealed partial class ThingsView
    {
        void DrawFalcon(Seen s, float dt)
        {
            var t = s.t; var st = (FalconState)t.State; if (st == FalconState.Away) return; var f = G.Flock; if (st != s.st) { s.st = st; s.stT = 0; }
            float a = s.fade, size = KindSpan[FalconKind] * (t.Variant == 1 ? .85f : 1) * Mathf.Clamp(Mathf.Pow(D.Rig.ViewHeight / 12f, .55f), .9f, 2.3f), v; if (dt > 0) { float k = 1 - Mathf.Exp(-dt * 9); s.vx = Mathf.Lerp(s.vx, (t.X - s.px) / dt, k); s.vy = Mathf.Lerp(s.vy, (t.Y - s.py) / dt, k); s.px = t.X; s.py = t.Y; } v = Mathf.Sqrt(s.vx * s.vx + s.vy * s.vy); if (st == FalconState.Leaving && t.Life > 0 && t.Life < 1) a *= t.Life;
            // where he is looking: along his flight, but in the wind-up along the line he is about to draw
            float lx = s.vx, ly = s.vy; if (st == FalconState.Windup || st == FalconState.Stoop) { lx = t.VX; ly = t.VY; } else if (v < .3f) { lx = s.fx; ly = s.fy; } else if (st == FalconState.Circling) ly *= .6f; float ll = Mathf.Sqrt(lx * lx + ly * ly) + 1e-4f; lx /= ll; ly /= ll; float turnK = 1 - Mathf.Exp(-dt * (st == FalconState.Stoop ? 16 : 6)); s.fx = Mathf.Lerp(s.fx, lx, turnK); s.fy = Mathf.Lerp(s.fy, ly, turnK); if (Mathf.Abs(s.fx) + Mathf.Abs(s.fy) < .05f) s.fx = .2f;
            float ch = Mathf.Clamp01(t.Charge), fold = 0, glide = 1, wing = T * .8f, turn = 0, roll = .45f, x = t.X, y = t.Y;
            // his path, remembered, for the brush marks he leaves
            s.tt += dt; if (s.tn == 0 || s.tt > .035f) { s.tt = 0; int m = s.tx.Length; for (int i = Mathf.Min(s.tn, m - 1); i > 0; i--) { s.tx[i] = s.tx[i - 1]; s.ty[i] = s.ty[i - 1]; } s.tx[0] = x; s.ty[0] = y; if (s.tn < m) s.tn++; }
            switch (st)
            {
                case FalconState.Circling: { float w = s.stT * .8f; glide = Mathf.Repeat(s.stT, 4.2f) < .55f ? .1f : 1; wing = T * 4.2f; turn = Mathf.Sin(w) * .45f; roll = .62f + .16f * Mathf.Sin(w * 1.7f); Trail(s, .10f * U, Slate.FxA(a * .30f), 0, .6f); break; }
                case FalconState.Windup:
                    {   // he stops. The air is held.
                        float tr = Soft ? 0 : ch * ch * .035f; x += Mathf.Sin(T * 61) * tr * size * .4f; y += Mathf.Cos(T * 53) * tr * size * .4f + Mathf.Sin(ch * 1.57f) * .25f * U; fold = Fx.S(0, 1, ch) * .48f; glide = .65f; wing = T * 6f; roll = .75f; Aim(s, ch, a); break;
                    }
                case FalconState.Stoop: { fold = 1; roll = .35f; Aim(s, 1, a * (1 - Mathf.Clamp01(s.stT * 1.6f))); Speed(s, a, size); break; }
                case FalconState.Pass: { fold = Mathf.Lerp(.9f, 0, Fx.Out(s.stT * 3)); roll = 1.15f; Speed(s, a * (1 - Mathf.Clamp01(s.stT * 1.1f)), size); break; }
                case FalconState.Climb:
                    {   // composure is being recovered
                        glide = .05f; wing = T * 6.6f; roll = .5f + .25f * Mathf.Sin(T * 9) * Mathf.Exp(-s.stT * 1.2f); turn = -.25f + .5f * Mathf.Sin(s.stT * 11) * Mathf.Exp(-s.stT * 1.5f);
                        for (int i = 0; i < 3; i++) { float u = s.stT * .9f - i * .16f; if (u <= 0 || u >= 1) continue; paint.Lit = .3f; paint.Add = .15f; paint.Pic(x - s.fx * size * (.6f + u) + (i - 1) * .3f * U, y - s.fy * size * .5f - .2f * U * u, .3f, (.22f + .35f * u) * U, i * 2, FxCanvas.Dab + i, Cream.FxA(a * .55f), u); }
                        for (int i = 0; i < 3; i++) { float an = .7f + i * .5f, pk = Mathf.Exp(-s.stT * .9f) * (.6f + .4f * Mathf.Sin(T * 9)); paint.Lit = 0; paint.Add = .2f; float r = size * .55f; paint.Mark(x + Mathf.Cos(an) * r, y + Mathf.Sin(an) * r + .2f, -.6f, Mathf.Cos(an) * .16f * U, Mathf.Sin(an) * .16f * U, .045f * U, FxCanvas.Fat + i, Cream.FxA(a * pk)); } // three short strokes over his head: well, that did not go to plan
                        break;
                    }
                case FalconState.Leaving: { glide = Mathf.Repeat(s.stT, 1.7f) < .8f ? 0 : 1; wing = T * 4.6f; turn = .35f; roll = .5f; break; }
            }
            s.roll = Mathf.Lerp(s.roll, roll, 1 - Mathf.Exp(-dt * 7));
            // a light behind him in a dark sky, a shadow in a bright one: he is never lost
            paint.Lit = 0; paint.Add = .55f; paint.Pic(x, y, 1.5f, size * .85f, 0, FxCanvas.Pool, Color.Lerp(Cream, Coral, Mathf.Max(ch, st == FalconState.Stoop ? 1 : 0)).FxA(a * (.16f + .25f * ch))); paint.Add = 0; paint.Lit = 1;
            Bird(FalconKind, x, y, -.8f, s.fx, s.fy, turn, s.roll, size, wing, glide, fold, a, .16f + .5f * (st == FalconState.Windup ? ch : 0));
            if (st == FalconState.Windup)
            {   // the glint in his eye
                float g = Soft ? .5f + .5f * ch : Mathf.Pow(ch, 1.5f) * (.8f + .2f * Mathf.Sin(T * 30)); paint.Lit = 0; paint.Add = .85f; float ex = x + s.fx * size * .24f, ey = y + s.fy * size * .24f + .06f * size; paint.Pic(ex, ey, -1.6f, (.22f + .62f * g) * U, T * .6f, FxCanvas.Star8, Cream.FxK(2.4f).FxA(a * (.3f + .7f * g))); paint.Ring(ex, ey, -1.5f, Mathf.Lerp(2.2f, .35f, Fx.S(0, 1, ch)) * U, .05f * U, T, 5.4f, 4, Cream.FxA(a * .7f * ch)); paint.Add = 0; paint.Lit = 1;
            }
        }
        /// The stroke that shows where he will come. It is drawn on as he winds up; the chevrons run along it towards you.
        void Aim(Seen s, float ch, float a)
        {
            var t = s.t; var f = G.Flock; if (s.st == FalconState.Windup) { FalconAim(t, out s.aimX, out s.aimY); }
            float dx = s.aimX - t.X, dy = s.aimY - t.Y, l = Mathf.Sqrt(dx * dx + dy * dy); if (l < .5f) return; dx /= l; dy /= l; float reach = l * 1.22f, on = Fx.S(.05f, .85f, ch), nx = -dy, ny = dx, sag = Mathf.Min(1.6f, l * .05f) * (dx > 0 ? 1 : -1); paint.Lit = .1f; paint.Add = .28f; paint.Path(); const int n = 24;
            for (int i = 0; i <= n; i++) { float u = i / (float)n, d = 1.2f * U + u * (reach - 1.2f * U) * on, b = Fx.Hump(u) * sag; paint.To(t.X + dx * d + nx * b, t.Y + dy * d + ny * b, .5f, (.10f + .16f * ch) * U * (.35f + .65f * Mathf.Sin(u * 2.6f + .35f))); }
            paint.Pull(6, Color.Lerp(Cream, Coral.FxK(1.3f), .35f + .65f * ch).FxA(a * (.45f + .4f * ch)), 0, 0, .55f + .4f * on);
            int c = Mathf.Clamp((int)(l / (1.5f * U)), 3, 9); for (int i = 0; i < c; i++)
            {
                float u = (i + Mathf.Repeat(T * (Calm ? .6f : 2.2f), 1)) / c; if (u > on) continue; float d = 1.4f * U + u * (l - 1.4f * U), b = Fx.Hump(u) * sag, px = t.X + dx * d + nx * b, py = t.Y + dy * d + ny * b, w = .26f * U, k = Fx.Hump(u * .9f + .05f); paint.Add = .4f;
                for (int sd = -1; sd <= 1; sd += 2) paint.Mark(px - dx * w * .5f + nx * sd * w * .5f, py - dy * w * .5f + ny * sd * w * .5f, .4f, (dx - nx * sd) * w * .5f, (dy - ny * sd) * w * .5f, .055f * U, FxCanvas.Fat + ((i * 2 + (sd > 0 ? 1 : 0)) & 7), Cream.FxK(1.1f).FxA(a * k * ch));
            }
            paint.Add = .4f; paint.Ring(s.aimX, s.aimY, .45f, (1.5f - .5f * ch) * U, .07f * U, T * .8f, 5.3f * on, 5, Coral.FxK(1.4f).FxA(a * ch)); paint.Add = 0; paint.Lit = 1;
        }
        /// In the wind-up the rules keep his line in VX, VY: this is where it meets the flock.
        void FalconAim(Thing t, out float x, out float y) { float cx = G.Flock.CenterX - t.X, cy = G.Flock.CenterY - t.Y, d = Mathf.Max(2, cx * t.VX + cy * t.VY); x = t.X + t.VX * d; y = Mathf.Max(.4f, t.Y + t.VY * d); }

        void Trail(Seen s, float w, Color c, float add, float lit)
        {
            if (s.tn < 4) return; paint.Path(); for (int i = 0; i < s.tn; i++) paint.To(s.tx[i], s.ty[i], .4f, w * (1 - i / (float)s.tn) * Mathf.Min(1, i * .3f)); paint.Add = add; paint.Lit = lit; paint.Pull(2, c, .1f, .1f, .95f); paint.Add = 0; paint.Lit = 1;
        }
        void Speed(Seen s, float a, float size)
        {
            if (s.tn < 3 || a <= .01f) return; float dx = s.fx, dy = s.fy, nx = -dy, ny = dx;
            for (int k = 0; k < 5; k++)
            {
                float o = (k - 2) * .17f * size, lag = Mathf.Abs(k - 2) * .12f; paint.Path(); for (int i = 0; i < s.tn; i++) { float u = i / (float)s.tn; paint.To(s.tx[i] - dx * lag * size + nx * o * (1 + u), s.ty[i] - dy * lag * size + ny * o * (1 + u), .2f + k * .05f, (k == 2 ? .16f : .06f) * U * (1 - u) * Mathf.Min(1, .2f + i * .3f)); }
                paint.Add = k == 2 ? .15f : .45f; paint.Lit = .2f; paint.Pull(k + 2, (k == 2 ? Coral : Cream.FxK(1.2f)).FxA(a * (k == 2 ? .6f : .75f)), .05f, .02f, 1);
            }
            paint.Add = 0; paint.Lit = 1;
        }
    }
}
