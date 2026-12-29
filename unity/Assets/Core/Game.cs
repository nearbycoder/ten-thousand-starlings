using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    /// The whole game's rules. No Unity. The view calls Tick every frame and drains Events.
    /// Game.cs: the public face and small helpers. Game.Evening.cs: an evening, minute by minute. Game.Things.cs: what is in the sky.
    /// Game.Falcon.cs: him. Game.Wonders.cs: each act's set piece. Game.Tree.cs: roosts, migration, echoes. Game.Debug.cs: any state on demand.
    public sealed partial class Game
    {
        public GameState S { get; private set; } = new GameState();
        public FlockSim Flock { get; private set; }
        public List<Thing> Things { get; } = new List<Thing>(128);
        public List<GameEvent> Events { get; } = new List<GameEvent>(256);     // the Director drains and clears this after every Tick
        public Phase Phase { get; private set; } = Phase.Title;

        /// Birds drawn and simulated never exceed this (quality tier: 10000, 6000, 3000, 1200). The number itself is not affected.
        public int VisibleCap = 10000;

        // The evening
        public float EveningT { get; private set; }          // seconds since this evening began
        public float EveningLength { get; private set; } = 50;
        public float Dusk01 { get; private set; } = 0.08f;   // 0 golden hour .. 1 full night: drives all the light
        public float Dawn01 { get; private set; }            // the Crossing only: 0 night .. 1 the pink dawn at landfall
        public float Goal01 { get; private set; }            // progress of the act's wonder
        public double EveningSeed { get; private set; }      // gained this evening
        public double EveningMurmur { get; private set; }
        public double EveningBirds { get; private set; }
        public float Tension { get; private set; }           // 0 calm .. 1 falcon stooping or storm: music and light follow it
        public ActDef Act => Content.Acts[(int)S.Act];
        /// The view height the rules assume: things appear just outside it. 9 for one bird, 58 for ten thousand.
        public float ViewHint { get; private set; } = 9;
        /// True while the lead is in a dash (swifts), for sound and streaks.
        public bool Dashing => dashT > 0;
        public float EndingLeft => Phase == Phase.Ending ? Math.Max(0, EndingSeconds - phaseT) : 0;
        public const float EndingSeconds = 60;

        readonly ulong seed; float clock, phaseT, owed;
        public Game(ulong seed = 1)
        {
            this.seed = seed; S.Rng = Mix(seed); Flock = new FlockSim(seed); CaptureTuning(); Recalc();
            Flock.Reset(1, StartX, StartY); UpdateView(true);
        }
        static ulong Mix(ulong s) { s = (s + 0x9E3779B97F4A7C15UL) * 0xBF58476D1CE4E5B9UL; s ^= s >> 31; return s == 0 ? 88172645463325252UL : s; }
        const float StartX = 16f, StartY = 5.2f;

        public void Tick(float dt, in LeadInput lead)
        {
            if (!(dt > 0)) return; owed += Math.Min(dt, 0.25f); if (owed < 0.0005f) return; dt = Math.Min(owed, 0.25f); owed = 0;   // slivers of time are saved up: nothing below divides by one
            clock += dt; phaseT += dt; if (Events.Count > 4000) Events.Clear();
            LeadInput l = lead; if (float.IsNaN(l.X) || float.IsNaN(l.Y) || float.IsInfinity(l.X) || float.IsInfinity(l.Y)) l = default;
            if (Phase != Phase.Title && Phase != Phase.Credits) S.PlaySeconds += dt;
            UpdateView(false, dt); Hand(dt, l);
            switch (Phase)
            {
                case Phase.Title: Flock.Settle = 0; Flock.Draw = false; Step(dt, l); break;
                case Phase.Evening: EveningTick(dt, ref l); break;
                case Phase.Settling: SettlingTick(dt); break;
                case Phase.Roost: Flock.Settle = 1; l.Active = false; Step(dt, l); break;
                case Phase.Migration: MigrationTick(dt); break;
                case Phase.Ending: EndingTick(dt, l); break;
                case Phase.Credits: Flock.Settle = 1; Flock.Draw = false; l.Active = false; Step(dt, l); break;
            }
            if (Phase != Phase.Title && Phase != Phase.Ending && Phase != Phase.Credits) EchoTick(dt);
            LineTick(dt);
        }

        void SetPhase(Phase p)
        {
            if (p == Phase) return; Phase = p; phaseT = 0; Emit(EventKind.PhaseChanged, 0, 0, 0, (int)p);
        }

        // ---- the flock ---------------------------------------------------------------------------------------
        int Shown => (int)Math.Min(Math.Max(1, VisibleCap), Math.Max(1, S.Flock));
        double Scale => S.Flock / Math.Max(1, Flock.Count);
        float FR = 1.2f, vmax = 16f, speed01;
        void Step(float dt, in LeadInput l)
        {
            int n = Shown; if (Flock.Count != n) Flock.SetCount(n, Flock.CenterX, Flock.CenterY);
            ApplyTuning(dt); Flock.Step(dt, l); FR = Flock.RadiusFor(Flock.Count);
            vmax = Flock.Tuning.MaxSpeed * (1f + 0.055f * Math.Max(0, FR - 1.2f)); speed01 = Flock.MeanSpeed / Math.Max(1, vmax);
        }
        void UpdateView(bool snap, float dt = 0) { float w = ViewFor(Shown); ViewHint = snap ? w : ViewHint + (w - ViewHint) * (1 - (float)Math.Exp(-3 * dt)); }
        /// View height for n visible birds.
        public float ViewFor(int n) { float r = Flock.RadiusFor(Math.Max(1, n)), r1 = Flock.RadiusFor(1), r2 = Flock.RadiusFor(10000); return 9f + 49f * Clamp01((r - r1) / Math.Max(0.1f, r2 - r1)); }
        float HalfW => ViewHint * 0.89f;     // half the width of a 16:9 picture

        // The hand: how fast it moves, and the flick
        float handX, handY, handV, handDX = 1, handDY, dashT, dashCool, boostT, idleT; bool handOn;
        void Hand(float dt, in LeadInput l)
        {
            dashT = Math.Max(0, dashT - dt); dashCool = Math.Max(0, dashCool - dt); boostT = Math.Max(0, boostT - dt);
            if (!l.Active) { handOn = false; handV *= (float)Math.Exp(-13 * dt); idleT += dt; return; }
            float dx = l.X - handX, dy = l.Y - handY, d = Sqrt(dx * dx + dy * dy); if (!handOn) { d = 0; handOn = true; }
            if (d > 0.02f) { idleT = 0; handDX = dx / d; handDY = dy / d; } else idleT += dt; if (l.Gather) idleT = 0;
            float v = d / dt; handV += (v - handV) * Math.Min(1, dt / 0.07f); handX = l.X; handY = l.Y;
            if (Phase == Phase.Evening && fx.Dash && dashCool <= 0 && handV > vmax * 2.1f) { dashT = 0.55f; dashCool = 1.5f; }
        }

        // Tuning: always the flock agent's own numbers, multiplied.
        readonly float[] t0 = new float[12];
        void CaptureTuning() { var t = Flock.Tuning; t0[0] = t.MaxSpeed; t0[1] = t.Accel; t0[2] = t.Cohesion; t0[3] = t.Alignment; t0[4] = t.Lag; t0[5] = t.WaveSpeed; t0[6] = t.SpacingAtOne; t0[7] = t.Swirl; t0[8] = t.Ribbon; t0[9] = t.Ball; t0[10] = t.Sheet; t0[11] = t.Bloom; }
        void ApplyTuning(float dt)
        {
            var t = Flock.Tuning; float sp = fx.Speed * (boostT > 0 ? 1.28f : 1f) * (dashT > 0 ? 1.85f : 1f);
            t.MaxSpeed = t0[0] * sp; t.Accel = t0[1] * fx.Speed * (dashT > 0 ? 2.4f : 1f); t.Cohesion = t0[2] * (fx.Tight ? 1.2f : 1f); t.Alignment = t0[3] * (fx.Ribbon ? 1.35f : 1f);
            t.Lag = t0[4] * (fx.Dash ? 1.45f : 1f) * (fx.Tight ? 0.9f : 1f); t.WaveSpeed = t0[5] * (fx.Tight ? 2f : 1f); t.SpacingAtOne = t0[6] * (fx.Tight ? 0.86f : 1f);
            t.Swirl = t0[7] * (fx.Tumble ? 1.6f : 1f); t.Ribbon = t0[8] * (fx.Ribbon ? 2f : 1f) * (fx.Vee ? 1.3f : 1f); t.Ball = t0[9]; t.Sheet = t0[10] * (fx.Sheet ? 1.9f : 1f); t.Bloom = t0[11] * (fx.BloomCall ? 1.5f : 1f);
            t.JoinRadius = JoinR;
        }
        float JoinR => (2.0f + ViewHint * 0.035f) * fx.Join;

        // ---- gains -------------------------------------------------------------------------------------------
        double Slow => fx.Owl && speed01 < 0.42f ? 2 : 1;
        void GainSeed(double v) { v = Good(v); if (v <= 0) return; S.Seed = Math.Min(1e12, S.Seed + v); S.SeedEver = Math.Min(1e13, S.SeedEver + v); if (Phase == Phase.Evening) EveningSeed += v; }
        void GainMurmur(double v, float x, float y, int src)
        {
            v = Good(v); if (v <= 0) return; v = Math.Round(v * 10) / 10; if (v < 0.1) v = 0.1; S.Murmur = Math.Min(1e12, S.Murmur + v); S.MurmurEver = Math.Min(1e13, S.MurmurEver + v); if (Phase == Phase.Evening) EveningMurmur += v;
            Emit(EventKind.Murmur, x, y, v, src); if (fx.MurmurSeeds) GainSeed(v / Math.Max(0.1, Beauty) * FoodValue * 2.5 * fx.Food);
        }
        static double Good(double v) => double.IsNaN(v) || double.IsInfinity(v) || v < 0 ? 0 : v;

        /// The most the number may be right now. The last of them wait at the far shore.
        public double FlockCap => S.GoalsDone[4] ? 10000 : 9940;
        /// What brought the last birds in (for the balance bot).
        public string LastJoin { get; private set; } = "";
        /// Birds join at x,y. Returns how many did.
        double Join(double n, float x, float y, BirdKind k, bool cap = true, string why = "other")
        {
            LastJoin = why;
            n = Math.Floor(Good(n) + 1e-6); double room = (cap ? FlockCap : 10000) - S.Flock; if (n > room) { double over = n - Math.Max(0, room); n = Math.Max(0, room); GainSeed(over * 3); }
            if (n < 1) return 0; double before = S.FlockEver; S.Flock = Math.Min(10000, Math.Floor(S.Flock + n + 0.5)); S.FlockEver = Math.Max(S.FlockEver, S.Flock); if (Phase == Phase.Evening) EveningBirds += n;
            int want = Shown - Flock.Count, one = Math.Min(want, 48); float r = 0.4f + 0.25f * Flock.RadiusFor((int)Math.Min(n, 10000));
            for (int i = 0; i < one; i++) { float a = Rnd() * 6.283f, q = Sqrt(Rnd()) * r; Flock.Add(x + q * Cos(a), Math.Max(0.6f, y + 0.6f * q * Sin(a)), Flock.HeadingX * 4 + Cos(a) * 2, Flock.HeadingY * 4 + Sin(a) * 2, k == BirdKind.Owl ? BirdKind.Starling : k); }
            if (want > one) Flock.SetCount(Shown, x, y);
            Emit(EventKind.BirdsJoined, x, y, n, (int)k);
            var ms = Content.Milestones; for (int i = 0; i < ms.Length; i++) if (before < ms[i] && S.Flock >= ms[i]) { Emit(EventKind.Milestone, Flock.CenterX, Flock.CenterY, ms[i], i, Content.MilestoneText[i]); quiet = Math.Max(quiet, 5f); }
            if (S.Flock >= 2) Say(When.Join, 2);
            return n;
        }

        // ---- lines: each once, never two at a time -------------------------------------------------------------
        readonly int[] queue = new int[24]; int qHead, qCount; float quiet;
        void Say(When w, int arg = 0, int act = -2)
        {
            if (act == -2) act = (int)S.Act; bool seq = w == When.EveningStart || w == When.Dusk || w == When.FalconMiss || w == When.FalconPerfect || w == When.Idle || w == When.Home || w == When.Rival || w == When.Lamp || w == When.Star || w == When.Feed || w == When.MigrationSouth || w == When.After;
            var ls = Content.Lines;
            for (int i = 0; i < ls.Length; i++)
            {
                var d = ls[i]; if (d.When != w || (d.Act != -1 && d.Act != act) || (seq ? d.Arg > arg : d.Arg != arg) || S.Flags.ContainsKey(d.Key)) continue;
                if (qCount >= queue.Length) return; S.Flags[d.Key] = 1; queue[(qHead + qCount++) % queue.Length] = i; return;
            }
        }
        void LineTick(float dt)
        {
            if (quiet > 0) { quiet -= dt; return; } if (qCount == 0) return;
            var d = Content.Lines[queue[qHead]]; qHead = (qHead + 1) % queue.Length; qCount--; Emit(EventKind.Line, Flock.CenterX, Flock.CenterY, 0, d.Maud ? 1 : 0, d.Text); quiet = 3.4f + d.Text.Length * 0.045f;
        }
        public static int LinesTotal => Content.Lines.Length;
        public int LinesSeen { get { int n = 0; foreach (var d in Content.Lines) if (S.Flags.ContainsKey(d.Key)) n++; return n; } }

        // ---- small things ------------------------------------------------------------------------------------
        void Emit(EventKind k, float x = 0, float y = 0, double v = 0, int a = 0, string t = null) => Events.Add(new GameEvent(k, x, y, v, a, t));
        int Flag(string k) => S.Flags.TryGetValue(k, out var v) ? v : 0;
        float Rnd() { ulong r = S.Rng; r ^= r << 13; r ^= r >> 7; r ^= r << 17; S.Rng = r; return (float)((r >> 40) * (1.0 / 16777216.0)); }
        float Rnd(float a, float b) => a + (b - a) * Rnd();
        static float Clamp01(float v) => v < 0 ? 0 : v > 1 ? 1 : v;
        static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
        static float Lerp(float a, float b, float t) => a + (b - a) * t;
        static float Smooth(float a, float b, float v) { float t = Clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); }
        static float Sqrt(float v) => (float)Math.Sqrt(v);
        static float Sin(float v) => (float)Math.Sin(v);
        static float Cos(float v) => (float)Math.Cos(v);
        static float Dist(float ax, float ay, float bx, float by) { float x = ax - bx, y = ay - by; return Sqrt(x * x + y * y); }
    }
}
