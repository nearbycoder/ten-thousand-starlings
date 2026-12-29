using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    public enum BurstKind { Join, Feed, Down, Gold, Silver, Ink, Leaves, Sparks, Ring, Feathers, Glow, Festival, Spray }

    /// Everything in Game.Things and every answer the world gives: lone birds, midges, down, warm air, the falcon, openings, lamps, wind, bells, stars.
    /// All of it is brush marks in one mesh (ThingsView.Paint.cs) plus a few instanced birds (ThingsView.Birds.cs).
    /// Others may call Burst(kind, pos, strength) and Stretch(seconds, speed).
    public sealed partial class ThingsView : Module
    {
        FxCanvas paint; Material mat; Texture2D brush; float T; float U = 1; bool Calm, Soft; Quality q = Quality.High;
        float x0, x1, y0, y1;                                     // what the camera sees, with a margin
        static readonly Color Cream = Fx.Lin(1f, .95f, .82f), Gold = Fx.Lin(1f, .78f, .36f), Amber = Fx.Lin(1f, .62f, .24f), Straw = Fx.Lin(.93f, .84f, .60f), Coral = Fx.Lin(.95f, .42f, .30f), Rose = Fx.Lin(.94f, .56f, .52f),
            Silver = Fx.Lin(.84f, .91f, 1f), Violet = Fx.Lin(.62f, .56f, .86f), Ink = Fx.Lin(.10f, .09f, .15f), Rim = Fx.Lin(1f, .84f, .62f), Moss = Fx.Lin(.42f, .46f, .24f), Rust = Fx.Lin(.72f, .34f, .16f), Berry = Fx.Lin(.84f, .16f, .10f), Reed = Fx.Lin(.46f, .38f, .22f), Slate = Fx.Lin(.30f, .34f, .46f);

        sealed class Seen { public readonly Thing t = new Thing(); public bool sat; public float fade, near, last, call, pop; public int mark; public readonly float[] tx = new float[28], ty = new float[28]; public int tn; public float tt, fx = 1, fy; public FalconState st; public float last2, stT, roll, aimX, aimY, px, py, vx, vy; }
        Color Sunlit = Fx.Lin(1f, .86f, .62f); float sunSide = 1, bright;   // the colour the low light has just now, never brighter than paint
        void ReadLight()
        {
            var c = Shader.GetGlobalVector(SunColId); float m = Mathf.Max(c.x, Mathf.Max(c.y, c.z)), sx = Shader.GetGlobalVector(SunDirId).x; sunSide = Mathf.Clamp(sx * 3f, -1, 1);
            var h = Shader.GetGlobalVector(SkyHorId); bright = Fx.S(.14f, .45f, h.x * .25f + h.y * .6f + h.z * .15f);   // light does not show on a bright sky: small things turn to silhouettes there
            if (m > .02f) Sunlit = Color.Lerp(new Color(c.x / m, c.y / m, c.z / m, 1), Cream, .25f);
        }
        static readonly int SunColId = Shader.PropertyToID("_SunCol"), SunDirId = Shader.PropertyToID("_SunDir"), SkyHorId = Shader.PropertyToID("_SkyHor");
        readonly Dictionary<int, Seen> byId = new Dictionary<int, Seen>(128); readonly List<Seen> seen = new List<Seen>(128); readonly Stack<Seen> spare = new Stack<Seen>(128); int mark;
        readonly List<Thing> demo = new List<Thing>(); bool showDemo;

        public override void Init(Director d)
        {
            base.Init(d); birdShader = Resources.Load<Shader>("FxBird"); var sh = Resources.Load<Shader>("FxPaint"); mat = new Material(sh) { hideFlags = HideFlags.DontSave };
            var bytes = Resources.Load<TextAsset>("Fx/brush"); brush = new Texture2D(2, 2, TextureFormat.RGBA32, true, true) { name = "Brush", hideFlags = HideFlags.DontSave };
            if (bytes) { brush.LoadImage(bytes.bytes, true); Resources.UnloadAsset(bytes); } brush.wrapMode = TextureWrapMode.Clamp; brush.filterMode = FilterMode.Trilinear; brush.anisoLevel = 4; mat.SetTexture("_Brush", brush);
            paint = new FxCanvas("Marks", transform, mat, 7000, 0);
        }
        void OnDestroy() { paint?.Kill(); if (mat) Destroy(mat); if (trainMat) Destroy(trainMat); if (trainQuad) Destroy(trainQuad); if (brush) Destroy(brush); foreach (var b in batches) if (b != null) Destroy(b.mat); }
        public override void OnQuality(Quality ql) { q = ql; int i = (int)ql; if (paint != null) paint.Budget = Mathf.Min(paint.MaxQuads, new[] { 1800, 3200, 5600, 7000 }[i]); moteCap = new[] { 500, 1000, 2000, 2600 }[i]; moteN = Mathf.Min(moteN, moteCap); }
        public override void OnActChanged(ActId act) { moteN = 0; gestN = 0; foreach (var s in seen) spare.Push(s); seen.Clear(); byId.Clear(); }

        public override void Tick(float dt)
        {
            if (paint == null) return; T += dt; Calm = D.O.ReducedMotion; Soft = D.O.NoFlashes || D.O.ReducedMotion; U = Mathf.Pow(Mathf.Clamp(D.Rig.ViewHeight / 11f, .8f, 6f), .62f); TickStretch();
            float hw = D.Rig.ViewWidth * .5f + 3, hh = D.Rig.ViewHeight * .5f + 3; x0 = D.Rig.Focus.x - hw; x1 = D.Rig.Focus.x + hw; y0 = D.Rig.Focus.y - hh; y1 = D.Rig.Focus.y + hh;
            paint.Begin(); mark++; slotN = 0; ReadLight();
            bool out_ = G.Phase == Phase.Evening || G.Phase == Phase.Settling || G.Phase == Phase.Ending || G.Phase == Phase.Title || G.Phase == Phase.Migration;
            bool want = D.Args.Has("fxdemo"); if (want != showDemo) { showDemo = want; demoReady = false; demo.Clear(); } if (showDemo) TickDemo(dt);
            if (out_) { Note(G.Things); if (showDemo) Note(demo); }
            for (int i = 0; i < seen.Count; i++)
            {
                var s = seen[i]; bool on = s.mark == mark; s.fade = Mathf.MoveTowards(s.fade, on ? 1 : 0, dt * (on ? 1.6f : 3.2f));
                if (!on && s.fade <= 0) { byId.Remove(s.t.Id); seen[i] = seen[seen.Count - 1]; seen.RemoveAt(seen.Count - 1); spare.Push(s); i--; continue; }
                Draw(s, dt);
            }
            TrainTick(); TickGestures(dt); TickMotes(dt); paint.End(); FlushBirds();
        }
        void Note(List<Thing> l)
        {
            for (int i = 0; i < l.Count; i++)
            {   // a copy of our own: the rules use their things again as soon as they are gone
                var t = l[i]; if (!t.Alive) continue;
                if (!byId.TryGetValue(t.Id, out var s)) { s = spare.Count > 0 ? spare.Pop() : new Seen(); byId[t.Id] = s; seen.Add(s); s.fade = t.Age > 1.5f ? 1 : 0; s.near = 0; s.last = t.Amount; s.last2 = t.Charge; s.call = Fx.H(t.Id) * 3f; s.pop = 0; s.tn = 0; s.tt = 0; s.st = FalconState.Away; s.stT = 0; s.roll = .5f; s.aimX = s.px = t.X; s.aimY = s.py = t.Y; s.vx = 1; s.vy = 0; s.sat = false; }
                var o = s.t; o.Id = t.Id; o.Kind = t.Kind; o.Variant = t.Variant; o.X = t.X; o.Y = t.Y; o.Z = t.Z; o.VX = t.VX; o.VY = t.VY; o.R = t.R; o.R2 = t.R2; o.Amount = t.Amount; o.Max = t.Max; o.Charge = t.Charge; o.Age = t.Age; o.Life = t.Life; o.State = t.State; o.Bird = t.Bird; o.Alive = true;
                s.mark = mark;
            }
        }
        bool Off(Thing t, float extra) => t.X + extra < x0 || t.X - extra > x1 || t.Y + extra < y0 || t.Y - extra > y1;

        void Draw(Seen s, float dt)
        {
            var t = s.t; var f = G.Flock; float dx = t.X - f.CenterX, dy = t.Y - f.CenterY, reach = Mathf.Max(f.SpreadX, f.SpreadY) * .7f, d = Mathf.Max(0, Mathf.Sqrt(dx * dx + dy * dy) - reach);
            s.near = Mathf.Lerp(s.near, 1 - Mathf.Clamp01((d - t.R) / (t.R + 5f)), 1 - Mathf.Exp(-dt * 5)); s.pop = Mathf.MoveTowards(s.pop, 0, dt * 1.4f); s.call += dt; if (dt > 0) s.stT += dt;
            float ext = Mathf.Max(t.R, t.R2) + 6 * U; if (t.Kind != ThingKind.Falcon && t.Kind != ThingKind.Storm && t.Kind != ThingKind.Train && Off(t, ext)) { s.last = t.Amount; return; }
            switch (t.Kind)
            {
                case ThingKind.Straggler: DrawStraggler(s, dt); break;
                case ThingKind.Midges: DrawMidges(s, dt); break;
                case ThingKind.Seeds: DrawSeeds(s, dt); break;
                case ThingKind.Berries: DrawBerries(s, dt); break;
                case ThingKind.Thermal: DrawThermal(s, dt); break;
                case ThingKind.Falcon: DrawFalcon(s, dt); break;
                case ThingKind.Arch: DrawArch(s, dt); break;
                case ThingKind.Lamp: DrawLamp(s, dt); break;
                case ThingKind.Gust: DrawGust(s, dt); break;
                case ThingKind.Storm: DrawStorm(s, dt); break;
                case ThingKind.Rival: DrawRival(s, dt); break;
                case ThingKind.Bell: DrawBell(s, dt); break;
                case ThingKind.Ship: DrawShip(s, dt); break;
                case ThingKind.Star: DrawStar(s, dt); break;
                case ThingKind.Train: DrawTrain(s, dt); break;
                case ThingKind.Glimmer: DrawGlimmer(s, dt); break;
            }
            s.last = t.Amount;
        }

        // ---- a very short stretch of time, for the moments that earn it ----------------------------------------------------
        float stretchLeft, stretchTotal, stretchTo = 1; bool stretching;
        /// Slow the clock to `speed` for `seconds` of real time, then ease back. Nothing in reduced motion or when a test runs the clock.
        public void Stretch(float seconds, float speed)
        {
            if (D.O.ReducedMotion || D.Pilot != null || D.Paused || (!stretching && Mathf.Abs(D.Speed - 1) > .01f)) return; stretching = true; stretchTotal = stretchLeft = Mathf.Clamp(seconds, .02f, .5f); stretchTo = Mathf.Clamp(speed, .1f, 1);
        }
        void TickStretch()
        {
            if (!stretching) return; stretchLeft -= Time.unscaledDeltaTime; if (stretchLeft <= 0) { stretching = false; D.Speed = 1; return; }
            D.Speed = Mathf.Lerp(1, stretchTo, Fx.S(0, .55f, stretchLeft / stretchTotal));
        }

        // ---- a puff of something, for anyone --------------------------------------------------------------------------------
        public void Burst(BurstKind kind, Vector2 pos, float strength = 1f)
        {
            float s = Mathf.Clamp(strength, .05f, 4f), x = pos.x, y = pos.y; int n = (int)((Calm ? 7 : 16) * s * (q == Quality.Low ? .5f : 1f)) + 2;
            switch (kind)
            {
                case BurstKind.Join: Do(Gk.ChirpRing, x, y, 1.3f * U * s, .055f * U, .75f, Cream.FxA(.6f), .35f); Scatter(x, y, n, 3.2f * U, .10f * U, .8f, FxCanvas.Spark, Cream, Mo.Pull | Mo.Along, .55f, 0); break;
                case BurstKind.Feed: Scatter(x, y, n, 2.2f * U, .07f * U, .55f, FxCanvas.Spark, Gold.FxK(1.5f), Mo.Pull | Mo.Along, .7f, 0); break;
                case BurstKind.Down: Scatter(x, y, n, 1.6f * U, .20f * U, 2.4f, FxCanvas.Down, Cream, Mo.Flutter | Mo.Upright, .15f, .8f); break;
                case BurstKind.Gold: Scatter(x, y, n, 5f * U, .13f * U, .9f, FxCanvas.Spark, Gold.FxK(1.8f), Mo.Along, .75f, 0); break;
                case BurstKind.Silver: Scatter(x, y, n, 4f * U, .13f * U, 1.1f, FxCanvas.Glint, Silver.FxK(1.5f), Mo.Twinkle, .8f, 0); break;
                case BurstKind.Ink: Scatter(x, y, n, 4f * U, .22f * U, .9f, FxCanvas.Dab, Ink, Mo.Along, 0, .4f); break;
                case BurstKind.Leaves: Scatter(x, y, n, 4f * U, .16f * U, 2.6f, FxCanvas.Leaf, Rust, Mo.Flutter | Mo.Fall, 0, 1f); break;
                case BurstKind.Sparks: Scatter(x, y, n, 7f * U, .11f * U, .6f, FxCanvas.Spark, Amber.FxK(2.2f), Mo.Along | Mo.Fall, .85f, 0); break;
                case BurstKind.Ring: Do(Gk.Ring, x, y, 2.4f * U * s, .07f * U, .8f, Cream.FxA(.7f), .35f); break;
                case BurstKind.Feathers: Scatter(x, y, Mathf.Max(1, n / 5), 2.2f * U, .28f * U, 3.4f, FxCanvas.Feather, Slate, Mo.Flutter | Mo.Fall, 0, .9f); break;
                case BurstKind.Glow: Do(Gk.Pop, x, y, 1.6f * U * s, 0, .6f, Gold.FxK(1.4f), .8f); break;
                case BurstKind.Spray: Scatter(x, y, n, 4.5f * U, .12f * U, .9f, FxCanvas.Splat, Silver, Mo.Fall, .3f, .7f); break;
                case BurstKind.Festival: Do(Gk.Rays, x, y, 7f * U * s, .14f * U, 1.5f, Gold.FxK(1.3f), .55f); Scatter(x, y, n * 2, 8f * U, .15f * U, 2.2f, FxCanvas.Star8, Gold.FxK(1.6f), Mo.Twinkle | Mo.Flutter, .8f, 0); break;
            }
        }
        void Scatter(float x, float y, int n, float speed, float size, float life, int cell, Color c, Mo mode, float add, float lit)
        {
            for (int i = 0; i < n; i++)
            {
                float a = R01() * 6.2832f, v = speed * (.25f + .75f * R01()); int cl = cell == FxCanvas.Dab ? cell + (int)(R01() * 5.9f) : cell == FxCanvas.Leaf ? cell + (int)(R01() * 2.9f) : cell == FxCanvas.Down ? cell + (R01() > .5f ? 1 : 0) : cell;
                ref var m = ref Spawn(x + Mathf.Cos(a) * .15f * U, y + Mathf.Sin(a) * .15f * U, -.6f + RS() * .8f, Mathf.Cos(a) * v, Mathf.Sin(a) * v, life * (.6f + .7f * R01()), size * (.6f + .8f * R01()), cl, c.FxK(.8f + .4f * R01()), mode, add, lit); m.spin = RS() * 2.5f; m.drag = 2.2f;
            }
        }
    }
}
