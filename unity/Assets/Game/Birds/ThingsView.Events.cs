using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // The world's answer to everything that happens. Small things answer quietly; the rare ones fill the sky.
    public sealed partial class ThingsView
    {
        float fedAt, joinAt; readonly System.Collections.Generic.List<Thing> demoEmpty = new System.Collections.Generic.List<Thing>();
        Thing FindThing(int id) { for (int i = 0; i < G.Things.Count; i++) if (G.Things[i].Id == id) return G.Things[i]; for (int i = 0; i < seen.Count; i++) if (seen[i].t.Id == id) return seen[i].t; return null; }

        public override void OnEvent(in GameEvent e)
        {
            if (paint == null) return; var f = G.Flock; float x = e.X, y = e.Y, v = Mathf.Clamp01((float)e.Value), sp = Mathf.Max(1.5f, Mathf.Max(f.SpreadX, f.SpreadY)); var c = new Vector2(f.CenterX, f.CenterY);
            switch (e.Kind)
            {
                case EventKind.BirdsJoined:
                    {   // a chirp you can see, a curl of light up into the flock
                        int n = Mathf.Clamp((int)e.Value, 1, 40); if (T - joinAt < .05f && n < 3) { Scatter(x, y, 3, 3, .10f * U, .7f, FxCanvas.Spark, Cream.FxK(1.3f), Mo.Pull | Mo.Along, .55f, 0); break; } joinAt = T; float k = 1 + Mathf.Log(n, 2) * .22f;
                        Do(Gk.ChirpRing, x, y, 1.5f * U * k, .055f * U, .85f, Cream.FxA(.65f), .35f); int curls = Mathf.Min(1 + n / 4, 5); for (int i = 0; i < curls; i++) Do(Gk.Curl, x + RS() * .5f, y + RS() * .5f, 1.8f * U * k, .12f * U, 1.05f + R01() * .3f, (i & 1) == 0 ? Gold.FxK(1.35f) : Cream.FxK(1.2f), .5f, 0, 0, i * .07f);
                        Scatter(x, y, 6 + n / 2, 3.4f * U, .11f * U, .9f, FxCanvas.Spark, Cream.FxK(1.5f), Mo.Pull | Mo.Along, .6f, 0); if (n > 2) Scatter(x, y, 2 + n / 8, 1.6f * U, .20f * U, 2.6f, FxCanvas.Feather, Slate, Mo.Flutter | Mo.Fall, 0, .9f); break;
                    }
                case EventKind.Fed:
                    { if (T - fedAt < .07f) break; fedAt = T; var k = (ThingKind)e.A; if (k == ThingKind.Seeds) Scatter(x, y, 1, 2, .13f * Mathf.Sqrt(U), 1.2f, FxCanvas.Down, Cream.FxK(.85f), Mo.Pull | Mo.Upright, .15f, .7f); else if (k == ThingKind.Berries) Scatter(x, y, 3, 2.6f, .10f * U, .7f, FxCanvas.Berry, Fx.Lin(.84f, .16f, .10f).FxK(1.4f), Mo.Pull, .05f, .9f); else Scatter(x, y, 2, 2.2f, .055f * U, .6f, FxCanvas.Spark, Gold.FxK(2f), Mo.Pull | Mo.Along, .7f, 0); break; }
                case EventKind.Murmur:
                    {
                        float m = Mathf.Clamp((float)e.Value, .5f, 60), k = Mathf.Sqrt(m); int n = Mathf.Clamp(1 + (int)(k * .8f), 1, Calm ? 2 : 6); float r = Mathf.Max(sp * 1.15f, 3f * U); for (int i = 0; i < n; i++) Do(Gk.Murmur, c.x + RS() * r * .2f, c.y + RS() * r * .3f, r * (.8f + .3f * R01()), (.07f + .02f * Mathf.Min(k, 5)) * U, 1.7f + R01() * .5f, i % 3 == 0 ? Gold.FxK(1.4f) : i % 3 == 1 ? Silver.FxK(1.25f) : Violet.FxK(1.5f), .5f, 0, 0, i * .11f, true);
                        Scatter(c.x, c.y, 4 + n * 2, r * 1.1f, .12f * U, 1.2f, FxCanvas.Glint, Silver.FxK(1.4f), Mo.Twinkle, .8f, 0); break;
                    }
                case EventKind.BlackWave: Wave(x, y, Mathf.Lerp(.45f, 1, v), sp); if (v > .55f) Stretch(.12f + .10f * v, .2f); break;   // the breath the world holds
                case EventKind.FalconAppears: Do(Gk.Ring, x, y, 3.2f * U, .10f * U, 1.4f, Coral, .25f); Do(Gk.Ring, x, y, 2.1f * U, .07f * U, 1.4f, Cream, .3f, 0, 0, .15f); break;
                case EventKind.FalconWindup: Do(Gk.Pop, x, y, 1.1f * U, 0, .5f, Cream.FxK(1.6f), .85f); break;
                case EventKind.FalconStoop: { for (int i = 0; i < 7; i++) { float ox = RS() * 1.4f * U, oy = RS() * 1.4f * U; Do(Gk.Streak, x + ox, y + oy, 0, .07f * U, .5f, i == 0 ? Coral.FxK(1.2f) : Cream, .4f, Mathf.Lerp(x, c.x, .75f) + ox * .5f, Mathf.Lerp(y, c.y, .75f) + oy * .5f, i * .02f); } D.Rig.Shake(.10f); break; }
                case EventKind.FalconMiss:
                    {
                        Scatter(x, y, 1 + (int)(v * 3), 2.5f * U, .34f * U, 3.8f, FxCanvas.Feather, Slate.FxK(1.3f), Mo.Flutter | Mo.Fall, 0, 1); // his, not ours
                        if (v > .5f) { Do(Gk.Rays, x, y, (4 + 5 * v) * U, .13f * U, 1f, Gold.FxK(1.4f), .55f); Do(Gk.ChirpRing, x, y, 3.4f * U, .16f * U, 1f, Gold.FxK(1.5f), .5f); Scatter(x, y, (int)(26 * v), 8f * U, .13f * U, 1.1f, FxCanvas.Spark, Gold.FxK(2.2f), Mo.Along, .75f, 0); }
                        D.Rig.Shake(.16f + .22f * v); break;
                    }
                case EventKind.FalconLeaves: Do(Gk.Ring, x, y, 1.6f * U, .08f * U, .9f, Cream, .3f); break;
                case EventKind.Threaded:
                    {
                        var t = FindThing(e.A); float hw = t != null ? Mathf.Max(.6f, t.R) : 2, hh = t != null ? Mathf.Max(.6f, t.R2) : 2, tx = t != null ? t.X : x, ty = t != null ? t.Y : y; float dir = f.HeadingX < 0 ? -1 : 1; Do(Gk.Edge, tx, ty, hw, .07f * U, .9f, Gold.FxK(2f), .7f, hh); Do(Gk.Ring, tx, ty, Mathf.Max(hw, hh) * 1.5f, .07f * U, 1f, Gold.FxK(1.2f).FxA(.7f), .45f, 0, 0, .05f);
                        for (int i = 0; i < 12; i++) { float oy = RS() * hh * .8f, d = (3 + 6 * R01()) * U * (.5f + v); Do(Gk.Streak, tx - dir * hw * .5f, ty + oy * .5f, 0, (.05f + .06f * R01()) * U, .7f + .3f * R01(), (i & 1) == 0 ? Gold.FxK(1.5f) : Cream.FxK(1.2f), .5f, tx + dir * d, ty + oy * 1.6f + RS() * U, i * .02f); }
                        Scatter(tx, ty, (int)(10 + 22 * v), 7 * U, .12f * U, 1, FxCanvas.Spark, Gold.FxK(2f), Mo.Along, .75f, 0); D.Rig.Shake(.08f * v); break;
                    }
                case EventKind.ThermalCharged: Do(Gk.Spiral, x, y, 4.5f * U, .16f * U, 1.4f, Gold.FxK(1.5f), .5f); Up(x, y, 16, Gold.FxK(1.5f)); Burst(BurstKind.Leaves, new Vector2(x, y), 1.4f); D.Rig.Shake(.06f); break;
                case EventKind.ThermalRide: Up(x, y, 7, Straw.FxK(1.3f)); break;
                case EventKind.LampOut:
                    {
                        var t = FindThing(e.A); float r = t != null ? Mathf.Max(1, t.R) : 2; if (t != null) { x = t.X; y = t.Y; } Do(Gk.Ring, x, y, r * 1.3f, .12f * U, .9f, Amber.FxK(1.3f), .4f); Do(Gk.Ripple, x, y, r * 1.6f, .5f * U, .9f, Ink.FxA(.45f), 0);
                        int n = Calm ? 6 : 14; for (int i = 0; i < n; i++) { ref var m = ref Spawn(x + RS() * r * .4f, y + RS() * r * .3f, -.4f + RS() * .5f, RS() * 1.2f, 1.2f + R01() * 2.2f, 2.2f + 1.6f * R01(), .17f * U * (.7f + .6f * R01()), FxCanvas.Moth, Gold.FxK(1.7f), Mo.Flap | Mo.Flutter, .6f, 0); m.lift = .7f; m.drag = .6f; } break;
                    }
                case EventKind.BellRung: { var t = FindThing(e.A); if (t != null) { x = t.X; y = t.Y; } for (int i = 0; i < seen.Count; i++) if (seen[i].t.Id == e.A) seen[i].pop = 2.2f; Do(Gk.Bell, x, y, Mathf.Lerp(13, 8, v) * Mathf.Sqrt(U), .20f * U, 2.6f, Gold.FxK(1.35f), .4f); Scatter(x, y, 8, 3 * U, .11f * U, 1.1f, FxCanvas.Glint, Gold.FxK(1.7f), Mo.Twinkle, .8f, 0); break; }
                case EventKind.ShapeMade: Shape((FlockShape)e.A, v, c, sp); break;
                case EventKind.GustRide: { float vx = f.HeadingX, vy = f.HeadingY; for (int i = 0; i < 9; i++) { float ox = RS() * sp, oy = RS() * sp * .7f, d = (4 + 4 * R01()) * U; Do(Gk.Streak, x + ox - vx * d * .4f, y + oy - vy * d * .4f, 0, .08f * U, .8f, Silver.FxK(1.2f), .4f, x + ox + vx * d, y + oy + vy * d, i * .04f); } break; }
                case EventKind.StormTurned: Do(Gk.Rays, x, y, 22, .5f, 2.8f, Gold.FxK(1.4f), .6f); Do(Gk.Ring, x, y, 18, .5f, 2.2f, Cream.FxK(1.2f), .5f); Do(Gk.Rays, x, y, 13, .3f, 2.2f, Cream.FxK(1.3f), .6f, 0, 0, .3f); Scatter(x, y, 60, 14, .22f, 2.4f, FxCanvas.Spark, Gold.FxK(2), Mo.Along, .7f, 0); D.Rig.Shake(.3f); break;
                case EventKind.RivalJoined: { int n = Calm ? 4 : 10; for (int i = 0; i < n; i++) Do(Gk.Curl, x + RS() * 3 * U, y + RS() * 2 * U, 2.6f * U, .16f * U, 1.4f + .4f * R01(), i % 3 == 0 ? Violet.FxK(1.6f) : i % 3 == 1 ? Gold.FxK(1.4f) : Cream.FxK(1.2f), .5f, 0, 0, i * .06f); Do(Gk.ChirpRing, x, y, 5 * U, .22f * U, 1.2f, Cream.FxK(1.2f), .4f); Scatter(x, y, 34, 7 * U, .13f * U, 1.2f, FxCanvas.Spark, Cream.FxK(1.7f), Mo.Pull | Mo.Along, .6f, 0); D.Rig.Shake(.08f); break; }
                case EventKind.ShipRest: for (int i = 0; i < 3; i++) Do(Gk.Ring, x, y, (3 + i * 1.6f) * U, .13f * U, 1.6f, Amber.FxK(1.5f), .45f, 0, 0, i * .18f); Scatter(x, y, 14, 2.4f * U, .20f * U, 2.2f, FxCanvas.Flame, Gold.FxK(2), Mo.Flutter | Mo.Upright, .7f, 0); break;
                case EventKind.StarLit: Do(Gk.Pop, x, y, 2.3f * U, 0, 1.1f, Silver.FxK(2f), .9f); Do(Gk.Rays, x, y, 5 * U, .09f * U, 1.5f, Silver.FxK(1.6f), .75f); Do(Gk.Ring, x, y, 3 * U, .09f * U, 1.4f, Cream.FxK(1.3f), .5f); Scatter(x, y, 14, 3.4f * U, .13f * U, 1.8f, FxCanvas.Glint, Silver.FxK(1.8f), Mo.Twinkle, .85f, 0); break;
                case EventKind.GlimmerFound: Burst(BurstKind.Festival, new Vector2(x, y), .9f); Do(Gk.Spiral, x, y, 3.5f * U, .14f * U, 1.6f, Cream.FxK(1.4f), .5f); Do(Gk.Curl, x, y, 2.4f * U, .16f * U, 1.4f, Rose.FxK(1.5f), .5f); break;
                case EventKind.GoalDone: case EventKind.EndingLanded: Wonder(c, sp); break;
                case EventKind.Milestone:
                    { float k = Mathf.Clamp(Mathf.Log10(Mathf.Max(10, (float)e.Value)) * .45f, .45f, 1.8f), r = Mathf.Max(sp * 1.5f, 3.4f * U); Do(Gk.Ring, c.x, c.y, r, .16f * U * k, 1.4f, Gold.FxK(1.5f), .45f, 0, 0, 0, true); Do(Gk.Petals, c.x, c.y, r * 1.1f, .10f * U * k, 1.5f, Cream.FxK(1.3f), .5f, 0, 0, .08f, true); Scatter(c.x, c.y, (int)(18 * k), r * 1.6f, .14f * U, 1.6f, FxCanvas.Star8, Gold.FxK(1.8f), Mo.Twinkle, .8f, 0); break; }
                case EventKind.EchoLanded: Do(Gk.Ring, x, y, 1.6f * U, .08f * U, .9f, Gold, .35f); Scatter(x, y, 6, 2 * U, .09f * U, .9f, FxCanvas.Spark, Gold.FxK(1.6f), Mo.Along, .7f, 0); break;
                case EventKind.MigrationDone: case EventKind.EndingStarted: { for (int i = 0; i < 8; i++) Do(Gk.Murmur, c.x, c.y, Mathf.Max(sp * 1.4f, 8), .22f * U, 3.2f, i % 2 == 0 ? Gold.FxK(1.4f) : Silver.FxK(1.3f), .5f, 0, 0, i * .22f, true); break; }
            }
        }

        void Wave(float x, float y, float s, float sp)
        {
            float r = Mathf.Max(6 * U, sp * 2.1f) * (.7f + .5f * s); Do(Gk.Ripple, x, y, r, (.9f + 1.1f * s) * U * .5f, 1.15f, Ink.FxA(.50f * s), 0); if (s > .7f) Do(Gk.Ripple, x, y, r * .8f, .8f * U * s * .5f, 1.1f, Ink.FxA(.45f * s), 0, 0, 0, .16f);
            int n = (int)((Calm ? 3 : 7) * s); for (int i = 0; i < n; i++) { float a = R01() * 6.28f, q0 = r * .16f, q1 = r * (.5f + .4f * R01()), cs = Mathf.Cos(a), sn = Mathf.Sin(a); Do(Gk.Streak, x + cs * q0, y + sn * q0, 0, (.05f + .07f * R01()) * U, .75f, Ink.FxA(.4f * s), 0, x + cs * q1, y + sn * q1, .02f * i); }
        }
        void Up(float x, float y, int n, Color c) { for (int i = 0; i < n; i++) { float ox = RS() * 2.4f * U, d = (4 + 5 * R01()) * U; Do(Gk.Streak, x + ox, y - 2 * U + RS() * U, 0, (.07f + .07f * R01()) * U, .9f + .3f * R01(), (i & 1) == 0 ? c : Cream, .45f, x + ox * .6f, y + d, i * .03f); } }

        void Shape(FlockShape s, float v, Vector2 c, float sp)
        {
            float r = Mathf.Max(sp * 1.25f, 2.6f * U), w = (.045f + .04f * v) * U, L = 1.3f; var a = Color.Lerp(Gold, Sunlit, .5f).FxA(.34f + .36f * v); var b = Color.Lerp(Cream, Sunlit, .4f).FxA(.28f + .32f * v);
            switch (s)
            {
                case FlockShape.Ball: for (int i = 0; i < 3; i++) Do(Gk.Ring, c.x, c.y, r * (1 + .16f * i), w * (1 - .2f * i), L, i == 1 ? b : a, .4f, 0, 0, i * .07f, true); break;
                case FlockShape.Ribbon: for (int i = 0; i < 4; i++) Do(Gk.Murmur, c.x, c.y, r * 1.5f, w * 1.2f, L + .3f, i % 2 == 0 ? a : b, .45f, 0, 0, i * .08f, true); break;
                case FlockShape.Sheet: for (int i = 0; i < 6; i++) { float oy = ((i + .5f + RS() * .45f) / 6 * 2 - 1) * r * .5f, ln = Mathf.Min(r * (.30f + .4f * R01()), 5f * U), sh = RS() * r * .7f, tilt = RS() * r * .06f; Do(Gk.Streak, c.x + sh - ln, c.y + oy - tilt, 0, w * (.5f + .6f * R01()), L, i % 2 == 0 ? a : b, .4f, c.x + sh + ln, c.y + oy + tilt, i * .05f); } break;   // loose pulls, never ruled lines
                case FlockShape.Spiral: Do(Gk.Spiral, c.x, c.y, r * 1.2f, w * 1.3f, L + .4f, a, .45f, 0, 0, 0, true); Do(Gk.Spiral, c.x, c.y, r, w, L + .3f, b, .45f, 0, 0, .1f, true); break;
                case FlockShape.Bloom: Do(Gk.Petals, c.x, c.y, r * 1.35f, w * 1.5f, L + .2f, a, .45f, 0, 0, 0, true); Do(Gk.Petals, c.x, c.y, r * .95f, w * 1.2f, L, b, .45f, 0, 0, .1f, true); break;
            }
        }
        void Wonder(Vector2 c, float sp)
        {
            float r = Mathf.Max(sp * 2, 9 * U); for (int i = 0; i < 2; i++) Do(Gk.Ring, c.x, c.y, r * (.7f + .5f * i), .15f * U, 2.4f, i % 2 == 0 ? Gold.FxK(1.6f) : Cream.FxK(1.3f), .5f, 0, 0, i * .22f, true); Do(Gk.Rays, c.x, c.y, r * 1.5f, .24f * U, 2.6f, Gold.FxK(1.5f), .6f); Do(Gk.Rays, c.x, c.y, r, .16f * U, 2.4f, Rose.FxK(1.4f), .55f, 0, 0, .35f); Do(Gk.Petals, c.x, c.y, r * 1.1f, .22f * U, 2.6f, Cream.FxK(1.4f), .5f, 0, 0, .5f, true);
            for (int i = 0; i < 9; i++) Do(Gk.Murmur, c.x, c.y, r * 1.1f, .16f * U, 3, i % 3 == 0 ? Gold.FxK(1.5f) : i % 3 == 1 ? Silver.FxK(1.4f) : Violet.FxK(1.7f), .5f, 0, 0, .3f + i * .16f, true); Scatter(c.x, c.y, Calm ? 40 : 130, r * 1.5f, .18f * U, 3.4f, FxCanvas.Star8, Gold.FxK(1.9f), Mo.Twinkle | Mo.Flutter, .8f, 0); D.Rig.Shake(.2f);
        }

        // ---- a showcase, for captures: fxdemo=all, or a list such as fxdemo=falcon,thermal, or fxdemo=ev:FalconMiss ------------------
        float demoT; int demoFired = -1; bool demoReady;
        void TickDemo(float dt)
        {
            string spec = D.Args.Get("fxdemo", "all"); demoT += dt; float cx = D.Args.Float("fxx", D.Rig.Focus.x), cy = D.Args.Float("fxy", D.Rig.Focus.y), W = D.Rig.ViewWidth, H = D.Rig.ViewHeight;
            if (!demoReady)
            {
                demoReady = true; demoT = 0; demoFired = -1; int id = 900000; var kinds = (ThingKind[])System.Enum.GetValues(typeof(ThingKind)); int n = 0; foreach (var k in kinds) if (spec == "all" || spec.ToLowerInvariant().Contains(k.ToString().ToLowerInvariant())) n++;
                int cols = Mathf.Min(n, Mathf.Max(1, Mathf.CeilToInt(Mathf.Sqrt(n * 2.2f)))), rows = Mathf.Max(1, Mathf.CeilToInt(n / (float)Mathf.Max(1, cols))), j = 0;
                foreach (var k in kinds)
                {
                    if (!(spec == "all" || spec.ToLowerInvariant().Contains(k.ToString().ToLowerInvariant()))) continue; int col = j % cols, row = j / cols; j++; var t = new Thing { Id = id++, Kind = k, X = cx - W * .5f + W * (col + .5f) / cols, Y = cy + H * .5f - H * (row + .5f) / rows, R = 1.8f, R2 = 1.8f, Amount = 1, Max = 1, Age = 0, Variant = D.Args.Int("fxv", 0), Bird = (BirdKind)D.Args.Int("fxb", 0) };
                    switch (k) { case ThingKind.Straggler: t.Amount = D.Args.Int("fxn", 3); break; case ThingKind.Midges: t.R = 2.4f; break; case ThingKind.Thermal: t.R = 1.8f; t.R2 = 4; break; case ThingKind.Gust: t.R = 5; t.R2 = 2; t.VX = 4; break; case ThingKind.Storm: t.R = 5; t.R2 = 4; break; case ThingKind.Rival: t.R = 3; t.Amount = 120; if (t.Variant == 0) t.Variant = 4; break; case ThingKind.Arch: t.R2 = 2.6f; break; case ThingKind.Falcon: t.X = cx + W * .3f; t.Y = cy + H * .3f; t.VX = -.76f; t.VY = -.65f; break; case ThingKind.Star: t.State = 1; break; }
                    demo.Add(t);
                }
            }
            float s = D.Args.Float("fxc", -1); foreach (var t in demo) { t.Age += dt; t.Charge = s >= 0 ? s : Mathf.Repeat(demoT * .3f, 1); if (t.Kind == ThingKind.Falcon) { t.State = D.Args.Int("fxs", 1); if (t.State == 3) { t.X += t.VX * dt * 22; t.Y += t.VY * dt * 22; } else if (t.State == 1) { t.VX = Mathf.Cos(demoT) * 4; t.VY = Mathf.Sin(demoT * 2) * 1.2f; } } }
            if (spec.StartsWith("ev:") && System.Enum.TryParse<EventKind>(spec.Substring(3), true, out var ek)) { int k = (int)(demoT / Mathf.Max(.2f, D.Args.Float("fxevery", 2.5f))); if (k != demoFired) { demoFired = k; OnEvent(new GameEvent(ek, cx, cy, D.Args.Float("fxval", 1), D.Args.Int("fxa", 1))); } }
        }
    }
}
