using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    // What is in the sky, and what happens when the flock meets it.
    public sealed partial class Game
    {
        readonly Stack<Thing> pool = new Stack<Thing>(64); int nextId = 1;
        Thing Spawn(ThingKind k, float x, float y, float r)
        {
            Thing t = pool.Count > 0 ? pool.Pop() : new Thing();
            t.Id = nextId++; t.Kind = k; t.Variant = 0; t.X = x; t.Y = y; t.Z = 0; t.VX = t.VY = 0; t.R = t.R2 = r; t.Amount = t.Max = 1; t.Charge = 0; t.Age = 0; t.Life = -1; t.State = 0; t.Bird = BirdKind.Starling; t.Alive = true; t.T0 = t.T1 = 0; Things.Add(t); return t;
        }
        void ClearThings() { for (int i = 0; i < Things.Count; i++) { Things[i].Alive = false; pool.Push(Things[i]); } Things.Clear(); fal = null; train = storm = null; }
        void FadeThings(float dt) { for (int i = Things.Count - 1; i >= 0; i--) { var t = Things[i]; t.Age += dt; t.X += t.VX * dt; t.Y += t.VY * dt; if (t.Kind == ThingKind.Falcon) t.Y += dt * 9; } }
        Thing Near(ThingKind k, float x, float y, float r) { Thing best = null; float bd = r; for (int i = 0; i < Things.Count; i++) { var t = Things[i]; if (t.Kind != k || !t.Alive || t.State == 2) continue; float d = Dist(t.X, t.Y, x, y); if (d < bd) { bd = d; best = t; } } return best; }
        /// The nearest live thing of a kind, or null. For the bot, the autopilot and hints.
        public Thing Nearest(ThingKind k, float x, float y, float within = 1e9f) => Near(k, x, y, within);

        // ---- how much there is --------------------------------------------------------------------------------
        static readonly float[] actFood = { 1f, 1.8f, 3f, 4.4f, 5.5f }, groupMin = { 1f, 1f, 1f, 1.1f, 1.3f }, groupFrac = { 0.008f, 0.0018f, 0.0009f, 0.00045f, 0.00022f };
        float FoodValue => (float)((1.0 + 0.35 * Math.Pow(Math.Min(S.Flock, 10000), 0.62)) * actFood[(int)S.Act]);
        /// Share of new birds still to be found here: 1 plenty .. near 0 when this place has given all it can.
        public float Plenty { get { float cap = Content.Capacity[(int)S.Act]; float p = 1f - (float)(S.Flock / cap); return Math.Max(S.Flock >= FlockCap ? 0.02f : 0.05f, p <= 0 ? 0 : (float)Math.Pow(p, 0.6)); } }
        double GroupSize { get { int a = (int)S.Act; double g = (groupMin[a] + groupFrac[a] * Math.Min(S.Flock, Content.Capacity[a])) * fx.Group * Plenty * (a > 0 ? 0.88 : 1); return Math.Max(1, g); } }

        // ---- spawning: always something within a screen or two, ahead of the flock ------------------------------
        bool opened; float foodT, stragT, thermT, gustT, rivalT, rareT, bellT, trailT; int rareN;
        void ResetSpawner()
        {
            foodT = 0; stragT = 0; thermT = S.Evenings == 0 ? 24 : 9; gustT = 6; rivalT = S.Evenings < 3 ? 30 : 14; rareT = (S.Evenings < 2 ? 200 : Rnd(45, 130)) / fx.RareRate; trailT = 2; bloomCallT = 0; opened = false; circleT = circleCool = tumbleCool = lowT = 0; chain = 0; paid = false; held = FlockShape.Loose; for (int i = 0; i < 6; i++) shapeCool[i] = 0;
        }
        static readonly float[] stragEvery = { 8f, 10f, 13f, 15f, 16f };
        /// How much of a wide window the player really sees: 1 at 16:9, less on a phone held upright. New things come that much nearer. The view sets it.
        public float Narrow = 1;
        float SpawnX(bool near)
        {
            float w = HalfW * Clamp(Narrow, 0.42f, 1), cx = Flock.CenterX, dir = speed01 > 0.15f && Math.Abs(Flock.HeadingX) > 0.3f ? Math.Sign(Flock.HeadingX) : Rnd() < 0.6f ? 1 : -1; if (Rnd() < 0.22f) dir = -dir;
            float x = near ? cx + dir * Rnd(0.35f, 0.95f) * w : cx + dir * Rnd(1.05f, 1.5f) * w; float x1 = Act.Width - 5; if (x > x1 || x < 5) x = near ? cx - dir * Rnd(0.35f, 0.95f) * w : cx - dir * Rnd(1.05f, 1.5f) * w; return Clamp(x, 5, x1);
        }
        float SkyY(float lo, float hi) { float v = ViewHint; return Clamp(Rnd(lo, hi) * v, 1.4f, Act.Height - 5); }
        int CountNear(ThingKind k, float r) { int n = 0; for (int i = 0; i < Things.Count; i++) { var t = Things[i]; if (t.Kind == k && t.Alive && t.State != 2 && Math.Abs(t.X - Flock.CenterX) < r) n++; } return n; }
        Thing MakeFood(ThingKind k, float x, float y)
        {
            float r = k == ThingKind.Midges ? 0.95f + FR * 0.36f : k == ThingKind.Seeds ? 0.8f + FR * 0.32f : 0.9f + FR * 0.3f; var t = Spawn(k, x, y, r * Rnd(0.85f, 1.2f)); float v = FoodValue * Rnd(0.75f, 1.3f) * (k == ThingKind.Midges ? 1f : k == ThingKind.Seeds ? 1.25f : 2.2f); if (k == ThingKind.Seeds) v *= fx.SeedPay; if (k == ThingKind.Berries) v *= fx.BerryPay;
            t.Amount = t.Max = v; t.VX = k == ThingKind.Berries ? 0 : Rnd(-0.6f, 0.6f); t.VY = k == ThingKind.Seeds ? -0.12f : 0; t.T1 = Rnd(0, 6.28f); return t;
        }
        Thing MakeStraggler(float x, float y, double n)
        {
            n = Math.Max(1, Math.Floor(n + Rnd())); var t = Spawn(ThingKind.Straggler, x, y, 0.5f + Flock.RadiusFor((int)Math.Min(n, 600)) * 0.7f); t.Amount = t.Max = (float)n; t.VX = Rnd(-1.4f, 1.4f); t.VY = 0; t.T1 = Rnd(0, 6.28f); float q = Rnd(); int own = (int)(q * 12.99f);
            t.Bird = Rnd() < 0.7f || Flock.KindShare[own] < 0.02f || own == 0 ? BirdKind.Starling : (BirdKind)own; if ((S.Act == ActId.Marsh || S.Act == ActId.Coast) && t.Id % 3 != 0 && y < 5.5f && ViewHint < 26) { t.Variant = 1; t.VX = 0; t.Y = 1.7f + (t.Id % 5) * 0.3f; }   // things: some sit on a reed and call
            return t;
        }
        Thing MakeThermal(float x) { var t = Spawn(ThingKind.Thermal, Clamp(x, 8, Act.Width - 8), 0, 2.2f + FR * 1.05f); t.R2 = ViewHint * 0.42f; t.Y = t.R2; t.Life = 40; Say(When.Thermal); return t; }

        void SpawnTick(float dt)
        {
            float w = HalfW, reach = w * 1.6f * Clamp(Narrow, 0.42f, 1); int a = (int)S.Act;   // on a phone, birds far outside the picture must not hold back new ones
            bool first = S.Evenings <= 1, idle = !handOn;
            if (!opened)
            {
                opened = true; bool full = Flag("short") == 0;   // after an evening cut short, nobody new has had time to turn up and wait
                float cx = Flock.CenterX, cy = Flock.CenterY;
                if (first) { var s = MakeStraggler(cx + 6, cy + 1.2f, 1); s.Amount = s.Max = 1; s.VX = -1.2f; s.Bird = BirdKind.Starling; s.T0 = 1; MakeFood(ThingKind.Midges, cx + 2.6f, cy - 1.2f); MakeFood(ThingKind.Midges, cx - 3.6f, cy + 0.4f); MakeFood(ThingKind.Midges, cx + 9.5f, cy + 0.6f); MakeFood(ThingKind.Seeds, cx + 13f, cy + 2.4f); MakeStraggler(cx + 15, cy + 0.4f, 1); }
                else
                {
                    for (int i = 0; i < 4; i++) MakeFood(Pick(a), SpawnX(true), SkyY(0.12f, 0.6f)); MakeStraggler(cx + w * 0.6f, SkyY(0.3f, 0.6f), GroupSize);
                    if (fx.Waiting > 0 && full) for (int i = 0; i < 2; i++) { var s = MakeStraggler(cx + (i * 2 - 1) * w * 0.4f, cy + 2, fx.Waiting * 0.5); s.T0 = 1; }
                    if (fx.Skein && full) for (int i = 0; i < 3; i++) { var s = MakeStraggler(cx + (i - 1) * w * 0.3f + 2, cy + w * 0.18f + i, GroupSize * 1.3); s.Bird = BirdKind.Goose; }
                }
                if (a != 4) for (int i = 0; i < Content.BerrySpots.Length; i++) if (i % 2 == S.Evenings % 2 || fx.BerryRate > 1) MakeFood(ThingKind.Berries, Content.BerrySpots[i] * Act.Width, 1.3f + 0.05f * ViewHint);
            }
            foodT -= dt; if (foodT <= 0) { foodT = 1f; int have = CountNear(ThingKind.Midges, reach) + CountNear(ThingKind.Seeds, reach), want = (first ? 5 : 4 + (a > 1 ? 1 : 0)) + (fx.SeedRate > 1 ? 2 : 0); if (have < want) { var t = MakeFood(fx.SeedRate > 1 && Rnd() < 0.4f ? ThingKind.Seeds : Pick(a), SpawnX(first || idle), SkyY(0.1f, 0.62f)); if (idle) { t.X = Flock.CenterX + Rnd(-1, 1) * w * 0.7f; t.Y = Clamp(Flock.CenterY + Rnd(-1, 1) * FR * 3, 1.4f, Act.Height - 5); } } }
            stragT -= dt; if (stragT <= 0) { stragT = (first ? 4.6f : stragEvery[a]) * Rnd(0.8f, 1.25f) * (fx.Trail ? 0.72f : 1f); if (CountNear(ThingKind.Straggler, reach) < (fx.Trail ? 4 : 3)) MakeStraggler(SpawnX(false), SkyY(0.22f, 0.66f), GroupSize * Rnd(0.65f, 1.45f)); }
            thermT -= dt; if (thermT <= 0) { thermT = 30f / fx.ThermalRate * Rnd(0.8f, 1.2f); if (CountNear(ThingKind.Thermal, w * 2) == 0) MakeThermal(SpawnX(false)); }
            if (a >= 2) { gustT -= dt; if (gustT <= 0) { gustT = 15f * Rnd(0.8f, 1.3f); if (CountNear(ThingKind.Gust, w * 2) < 2) { var g = Spawn(ThingKind.Gust, SpawnX(false), SkyY(0.3f, 0.7f), w * Rnd(0.55f, 0.8f)); g.R2 = 1.6f + FR * 0.6f; g.VX = (Rnd() < 0.62f ? 1 : -1) * 1.5f; g.T1 = Math.Sign(g.VX); g.Life = 26; } } }
            if (a >= 2 || fx.TrailRival) { rivalT -= dt; if (rivalT <= 0) { rivalT = (a >= 3 ? 34f : 46f) / fx.RivalRate * Rnd(0.8f, 1.2f); if (CountNear(ThingKind.Rival, w * 3) == 0) { var v = Spawn(ThingKind.Rival, SpawnX(false), SkyY(0.35f, 0.65f), 1); double n = Math.Floor(GroupSize * Rnd(3.5f, 5.5f)); v.Amount = v.Max = (float)Math.Max(5, n); v.R = 1.2f + Flock.RadiusFor((int)Math.Min(n, 2000)); v.R2 = v.R * 0.6f; float q = Rnd(); v.Variant = (int)(q < 0.25f ? FlockShape.Ball : q < 0.5f ? FlockShape.Ribbon : q < 0.75f ? FlockShape.Sheet : FlockShape.Spiral); v.VX = Math.Sign(Flock.CenterX - v.X) * vmax * 0.16f; v.Life = 34; v.T1 = Rnd(0, 6); v.Bird = BirdKind.Starling; } } }
            rareT -= dt; if (rareT <= 0) { rareT = Rnd(110, 200) / fx.RareRate; var g = Spawn(ThingKind.Glimmer, SpawnX(false), SkyY(0.4f, 0.7f), 0.8f + FR * 0.12f); g.Variant = rareN < 0 ? 0 : (int)(Rnd() * 3.999f); if (S.Evenings < 6) g.Variant = 2 + (S.Evenings & 1); g.VX = Rnd(-1.6f, 1.6f); g.VY = g.Variant == 3 ? 0.35f : 0; g.Life = 45; }
            // waxwings: a berry every so often, hanging where you have been
            if (fx.Trail) { trailT -= dt; if (trailT <= 0 && speed01 > 0.12f) { trailT = 1.6f; int n = 0; Thing old = null; for (int i = 0; i < Things.Count; i++) { var t = Things[i]; if (t.Kind == ThingKind.Berries && t.Variant == 1) { n++; if (old == null || t.Age > old.Age) old = t; } } if (n >= 12 && old != null) old.Alive = false; var b = Spawn(ThingKind.Berries, Flock.CenterX - Flock.HeadingX * FR, Flock.CenterY - Flock.HeadingY * FR, 0.5f + FR * 0.12f); b.Variant = 1; b.Amount = b.Max = FoodValue * 0.8f * fx.BerryPay; b.Life = 22; } }
            bloomCallT -= dt;
        }
        ThingKind Pick(int act) { float q = Rnd(); float m = act == 0 ? 0.72f : act == 1 ? 0.6f : 0.5f; return q < m ? ThingKind.Midges : ThingKind.Seeds; }

        // ---- meeting them -------------------------------------------------------------------------------------
        void ThingsTick(float dt, in LeadInput l)
        {
            float cx = Flock.CenterX, cy = Flock.CenterY, w = HalfW, keep = w * 2.6f; int n = Math.Max(1, Flock.Count);
            for (int i = 0; i < Things.Count; i++)
            {
                var t = Things[i]; if (!t.Alive) continue; t.Age += dt; if (t.Life > 0) { t.Life -= dt; if (t.Life <= 0) { t.Alive = false; continue; } }
                switch (t.Kind)
                {
                    case ThingKind.Midges: case ThingKind.Seeds: case ThingKind.Berries: FoodTick(t, dt, cx, cy, n); break;
                    case ThingKind.Straggler: StragglerTick(t, dt, cx, cy); break;
                    case ThingKind.Thermal: ThermalTick(t, dt, cx, cy, n); break;
                    case ThingKind.Gust: GustTick(t, dt, cx, cy, n); break;
                    case ThingKind.Rival: RivalTick(t, dt, cx, cy); break;
                    case ThingKind.Glimmer: t.X += t.VX * dt; t.Y += t.VY * dt; if (Dist(t.X, t.Y, cx, cy) < t.R + FR * 0.8f + 0.8f) GlimmerFound(t); break;
                    case ThingKind.Arch: ArchTick(t, dt, cx, cy); break;
                    case ThingKind.Lamp: LampTick(t, dt, n); break;
                    case ThingKind.Bell: BellTick(t, dt, n); break;
                    case ThingKind.Star: StarTick(t, dt, cx, cy, n); break;
                    case ThingKind.Ship: ShipTick(t, dt, cx, cy, n); break;
                }
                if (t.Alive && Roams(t) && Math.Abs(t.X - cx) > keep) t.Alive = false;
            }
            for (int i = Things.Count - 1; i >= 0; i--) if (!Things[i].Alive) { pool.Push(Things[i]); Things[i] = Things[Things.Count - 1]; Things.RemoveAt(Things.Count - 1); }
        }
        static bool Roams(Thing t) => t.Kind == ThingKind.Midges || t.Kind == ThingKind.Seeds || t.Kind == ThingKind.Straggler || t.Kind == ThingKind.Thermal || t.Kind == ThingKind.Gust || t.Kind == ThingKind.Rival || t.Kind == ThingKind.Glimmer;

        void FoodTick(Thing t, float dt, float cx, float cy, int n)
        {
            bool trail = t.Kind == ThingKind.Berries && t.Variant == 1; if (t.Kind != ThingKind.Berries) { t.X += (t.VX + 0.5f * Sin(t.T1 + t.Age * 0.9f)) * dt; t.Y = Clamp(t.Y + (t.VY + 0.35f * Sin(t.T1 * 1.7f + t.Age * 1.3f)) * dt, 1.1f, Act.Height - 3); if (t.VY > 0) t.VY *= 1 - Math.Min(1, dt * 1.2f); if (!handOn) { float dx = cx - t.X, dy = cy - t.Y, d = Sqrt(dx * dx + dy * dy) + 0.1f; t.X += dx / d * dt * 0.7f; t.Y += dy / d * dt * 0.35f; } }
            if (trail && (!fx.TrailEat || t.Age < 3.5f)) return;
            float reach = t.R + 0.55f; bool sheet = Flock.Shape == FlockShape.Sheet; if (sheet) reach *= fx.Sheet ? 2f : 1.4f; if (fx.Dash && dashT > 0) reach *= 1.3f; if (Dist(t.X, t.Y, cx, cy) > reach + FR * 3.4f + 2) return;
            float share = Flock.CountInside(t.X, t.Y, reach) / (float)n; if (share <= 0) return; float rate = Math.Min(1f, 0.12f + share * 3.2f) * 1.1f * fx.Sweep; float bite = Math.Min(t.Amount, t.Max * rate * dt); t.Amount -= bite; t.State = 1;
            double pay = bite * fx.Food * Slow * (speed01 > 0.8f ? fx.FastPay : 1) * (t.Y < 4.5f + 0.06f * ViewHint ? fx.LowPay : 1); GainSeed(pay); t.T0 += (float)pay; t.Charge += dt;
            if (t.Amount <= t.Max * 0.02f) { Emit(EventKind.Fed, t.X, t.Y, t.T0, (int)t.Kind); t.T0 = 0; t.Alive = false; if (S.Flock >= 2) Say(When.Feed, 1); } else if (t.Charge > 0.3f) { Emit(EventKind.Fed, t.X, t.Y, t.T0, (int)t.Kind); t.T0 = 0; t.Charge = 0; }
        }

        void StragglerTick(Thing t, float dt, float cx, float cy)
        {
            float dx = cx - t.X, dy = cy - t.Y, d = Sqrt(dx * dx + dy * dy) + 0.01f, join = JoinR + FR * 0.85f + t.R * 0.4f, see = (join * 1.5f + 2.5f + ViewHint * 0.05f) * (1.25f - 0.25f * Clamp(Narrow, 0, 1)); bool come = d < see || t.T0 > 0 || t.State == 1 && d < see * 1.8f; float sp = 3.2f + FR * 0.4f;
            if (fx.Trail && d < HalfW * 1.25f) { come = true; sp *= 0.8f; } if (bloomCallT > 0 && d < HalfW * 1.5f) { come = true; sp = vmax * 0.9f; } if (fx.DashDrag && dashT > 0 && d < see * 1.8f) { come = true; sp = vmax * 1.3f; }
            if (come) { t.State = 1; float k = Math.Min(1, dt * 3); t.VX += (dx / d * sp - t.VX) * k; t.VY += (dy / d * sp - t.VY) * k; }
            else if (t.Variant == 1) { t.State = 0; t.VX = t.VY = 0; }   // still sitting
            else { t.State = 0; t.VY += (0.5f * Sin(t.T1 + t.Age * 0.8f) - t.VY) * dt; t.VX = Clamp(t.VX, -2, 2); }
            t.X += t.VX * dt; t.Y = Clamp(t.Y + t.VY * dt, 1.2f, Act.Height - 3);
            if (d < join) { t.Alive = false; Join(t.Amount * Slow, t.X, t.Y, t.Bird, true, "straggler"); }
        }

        void ThermalTick(Thing t, float dt, float cx, float cy, int n)
        {
            if (t.State == 0)
            {
                bool inside = Math.Abs(cx - t.X) < t.R + FR * 0.5f && cy < t.Y + t.R2 + FR; bool turning = Flock.SpiralWeight > 0.4f || Flock.Shape == FlockShape.Spiral;
                if (inside) t.Charge += dt / (turning ? 1.7f : 7.5f); else t.Charge = Math.Max(0, t.Charge - dt * 0.06f);
                if (t.Charge >= 1) { t.Charge = 1; t.State = 1; t.T0 = 4.5f * fx.ThermalSecs; t.Life = t.T0 + 2; Emit(EventKind.ThermalCharged, t.X, t.Y); GainMurmur(Beauty * 0.45 * Slow, t.X, t.Y, (int)FlockShape.Spiral);
                    float top = Math.Min(Act.Height - 6, ViewHint * 0.72f), w = HalfW * 0.55f; int k = 3; for (int i = 0; i < k; i++) { var f = MakeFood(ThingKind.Seeds, t.X + (i - (k - 1) * 0.5f) * w * 0.55f, top + Rnd(-1, 1) * FR * 0.4f); f.Amount = f.Max = f.Max * 1.8f * fx.ThermalPay; f.Variant = 1; }
                    int s = fx.ThermalBirds ? 3 : 1; for (int i = 0; i < s; i++) MakeStraggler(t.X + (i - (s - 1) * 0.5f) * w * 0.7f + Rnd(-1, 1), top + 1, GroupSize * 1.4); }
                return;
            }
            t.T0 -= dt; if (t.T0 <= 0) { t.State = 2; return; } if (Math.Abs(cx - t.X) < t.R * 1.6f) { Flock.Push(t.X, t.Y, t.R * 2, t.R2 * 1.6f, 0, 14f + vmax * 0.35f); if (t.T1 < 10) { t.T1 = 10; Emit(EventKind.ThermalRide, t.X, cy, fx.ThermalPay); } }
        }

        void GustTick(Thing t, float dt, float cx, float cy, int n)
        {
            t.X += t.VX * dt; float dir = t.T1, share = Flock.ShareInBox(t.X - t.R, t.Y - t.R2 - 1, t.X + t.R, t.Y + t.R2 + 1); Flock.Push(t.X, t.Y, t.R, t.R2 + 1, dir * (fx.Ride ? 26f : 13f), 0); if (share < 0.25f) { t.T0 = Math.Max(0, t.T0 - dt); return; } Say(When.Gust);
            bool with = Flock.HeadingX * dir > 0.3f && speed01 > 0.25f, hang = speed01 < 0.3f; if (with || (hang && fx.Hang)) t.T0 += dt; t.State = 1; if (fx.GustFeed && with) GainSeed(FoodValue * 0.5 * fx.Food * dt); if (fx.Hang && hang) { t.Charge += dt; if (t.Charge > 2.2f) { t.Charge = 0; var s = MakeStraggler(t.X - dir * t.R, t.Y, GroupSize); s.VX = dir * 9; s.T0 = 1; } }
            if (t.T0 > 1.1f && t.T1 != 0 && t.Max == 1) { t.Max = 2; Emit(EventKind.GustRide, cx, cy, share); GainMurmur(Beauty * (fx.Ride ? 1.1 : 0.3) * Slow, cx, cy, 100); if (fx.Ride) { boostT = 2; GainSeed(FoodValue * 1.5 * fx.Food); } }
        }

        void RivalTick(Thing t, float dt, float cx, float cy)
        {
            float dx = cx - t.X, dy = cy - t.Y, d = Sqrt(dx * dx + dy * dy) + 0.01f; t.X += t.VX * dt; t.Y = Clamp(t.Y + Sin(t.T1 + t.Age * 0.6f) * dt * 1.2f, 3, Act.Height - 5); if (fx.Trail && fx.TrailRival) { t.X += dx / d * dt * vmax * 0.22f; t.Y += dy / d * dt * vmax * 0.1f; }
            if (d > t.R + FR * 1.5f + HalfW * 0.24f) { t.Charge = Math.Max(0, t.Charge - dt * 0.05f); return; } t.State = 1; Say(When.Rival, 0); bool match = (int)Flock.Shape == t.Variant || (fx.RivalAny && Flock.Shape != FlockShape.Loose); t.X += dx / d * dt * 2; t.Life = Math.Max(t.Life, 6);
            t.Charge += dt * (match ? 0.65f : fx.Vee || fx.TrailRival ? 0.24f : 0.055f); if (t.Charge < 1) return; t.Alive = false; Emit(EventKind.RivalJoined, t.X, t.Y, t.Amount); GainMurmur(Beauty * (match ? 1.4 : 0.4) * Slow, t.X, t.Y, t.Variant); Join(t.Amount * Slow, t.X, t.Y, t.Bird, true, "rival"); Say(When.Rival, 1); Flock.Startle(t.X, t.Y, 0.4f);
        }

        void GlimmerFound(Thing t)
        {
            t.Alive = false; Emit(EventKind.GlimmerFound, t.X, t.Y, 1, t.Variant); Say(When.Glimmer, t.Variant); double g = GroupSize;
            if (t.Variant == 0) { Join(Math.Max(2, g * 3), t.X, t.Y, BirdKind.White); GainMurmur(Beauty * 2, t.X, t.Y, 101); } else if (t.Variant == 1) { Join(Math.Max(1, g * 1.5), t.X, t.Y, BirdKind.Rose); GainMurmur(Beauty * 3, t.X, t.Y, 101); } else if (t.Variant == 2) { GainMurmur(Beauty * 2.5, t.X, t.Y, 101); boostT = 4; } else GainSeed(FoodValue * 12 * fx.Food);
        }

        void ArchTick(Thing t, float dt, float cx, float cy)
        {
            t.T0 -= dt; float side = cx - t.X, near = t.R + FR * 1.6f + 3; if (Math.Abs(side) > near) { t.T1 = side; t.Charge = Math.Max(0, t.Charge - dt * 2); return; }
            float sh = Flock.ShareInBox(t.X - near, t.Y - t.R2, t.X + near, t.Y + t.R2); t.Charge += (sh - t.Charge) * Math.Min(1, dt * 10); bool crossed = t.T1 != 0 && Math.Sign(side) != Math.Sign(t.T1); t.T1 = side; if (!crossed || t.T0 > 0 || speed01 < 0.12f) return;
            sh = Math.Max(sh, t.Charge); if (sh < 0.3f) return; t.T0 = 5; S.Threads++; Emit(EventKind.Threaded, t.X, t.Y, sh, t.Id); archChainN = EveningT - archChainT < 14 ? Math.Min(archChainN + 1, 3) : 0; archChainT = EveningT; double c = fx.Chain ? Math.Pow(1.5, archChainN) : 1;
            GainMurmur(Beauty * 0.9 * Math.Pow(sh, 1.4) * fx.ArchPay * c * (Flock.Shape == FlockShape.Ribbon ? 1.3 : 1), t.X, t.Y, (int)FlockShape.Ribbon); boostT = fx.ArchPay > 1 ? 3f : 1.8f; Say(When.Thread);
            if (fx.ArchBirds) { var s = MakeStraggler(t.X + Math.Sign(side) * 3, t.Y + 1, GroupSize * 1.2); s.T0 = 1; } if (fx.ArchJoin) Join(Math.Max(1, GroupSize * 0.7), t.X, t.Y, BirdKind.Swallow, true, "arch"); ArchThreaded(t, sh);
        }
        float archChainT = -99; int archChainN;

        void BellTick(Thing t, float dt, int n)
        {
            t.T0 -= dt; if (t.T0 > 0) return; float sh = Flock.CountInside(t.X, t.Y, t.R) / (float)n; if (sh < 0.12f) return; t.T0 = 9; t.State = 1; Emit(EventKind.BellRung, t.X, t.Y, Clamp01(0.2f + sh), t.Id); GainMurmur(Beauty * 0.5, t.X, t.Y, 102); Say(When.Bell); Flock.Startle(t.X, t.Y, 0.3f);
        }
    }
}
