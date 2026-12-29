using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    // The tree: roosts, who leads, refunds, echoes, and going south.
    public sealed partial class Game
    {
        /// Everything the owned roosts add up to. Rebuilt when the tree changes, read every frame.
        struct Fx
        {
            public float Join, Speed, Sweep, Food, Group, SeedPay, FastPay, LowPay, BerryPay, BerryRate, SeedRate, ThermalPay, ThermalRate, RareRate, RivalRate, FalconRate, Evening, WavePay, ArchPay, Beauty, EchoPay, StormPow, LampPow, LampNeed, StarPow, ShipPow, WindupPlus, ThermalSecs;
            public int Slots, StoopPlus, Waiting;
            public bool Tight, Ribbon, Chain, ArchBirds, ArchJoin, Circle, Tumble, ThermalBirds, Charm, Quick, Trail, TrailEat, TrailRival, Dash, DashDrag, DashPerfect, Steal, Wake, Owl, EchoBirds, Sheet, TurnWave, Ride, Hang, GustFeed, Vee, BloomCall, RivalAny, White, WaveBirds, MurmurSeeds, ShapeBirds, Skein, Unblown, FalconHome, Minded;
        }
        Fx fx;

        static readonly string[] homeKeys = { "home.goose", "home.owl", "home.swallow", "home.gull", "home.rose", "home.jackdaw", "home.white", "home.swift", "home.falcon" };
        public const int MaxSlots = 5;
        bool Lead(string id) => S.Leaders.Contains(id) && Level(id) > 0;
        void Recalc()
        {
            var f = new Fx(); int L(string id) => Level(id); bool H(string id) => L(id) > 0;
            f.Slots = Math.Min(MaxSlots, 1 + L("starling.4") + L("starling.7") + L("starling.9") + L("north.3")); bool cut = false; while (S.Leaders.Count > f.Slots) { S.Leaders.RemoveAt(S.Leaders.Count - 1); cut = true; } if (cut) Emit(EventKind.LeadersChanged);   // before anything asks who leads
            f.Join = 1f + 0.55f * L("starling.1"); f.Speed = 1f; f.Sweep = 1f + 0.5f * L("starling.2"); f.Food = (1f + 0.4f * L("starling.2")) * (1f + 0.5f * L("gull.2")) * (float)Math.Pow(2, L("north.2"));
            f.Group = (1f + 0.4f * L("starling.3")) * (1f + 0.33f * L("north.1")); f.SeedPay = H("goldfinch.2") ? 2.5f : 1; f.FastPay = H("swift.2") ? 2f : 0.75f; f.LowPay = H("dunlin.3") ? 3 : 1;
            f.BerryPay = H("waxwing.2") ? 2 : 1; f.BerryRate = H("waxwing.2") ? 2 : 1; f.SeedRate = H("goldfinch.4") ? 2 : 1; f.ThermalPay = H("lapwing.2") ? 2 : 1; f.ThermalSecs = H("lapwing.2") ? 1.6f : 1; f.ThermalRate = H("jackdaw.3") ? 2 : 1;
            f.RareRate = H("jackdaw.4") ? 3 : 1; f.RivalRate = H("goose.2") ? 2 : 1; f.FalconRate = H("starling.8") ? 2 : 1; f.Evening = 15f * L("starling.5"); f.WavePay = H("starling.6") ? 1.5f : 1; f.ArchPay = H("swallow.2") ? 2 : 1;
            f.Beauty = (float)Math.Pow(2, L("north.4")); f.EchoPay = (H("owl.3") ? 2f : 1f) * (H("north.5") ? 2f : 1f); f.StormPow = H("dunlin.4") ? 1.5f : 1; f.LampPow = Lead("jackdaw.1") ? 2 : 1; f.ShipPow = H("goose.3") ? 2 : 1; f.StarPow = 1; f.LampNeed = 1;
            f.WindupPlus = H("owl.2") ? 0.8f : 0; f.StoopPlus = H("owl.2") ? 2 : 0;
            f.Tight = H("starling.6"); f.Ribbon = Lead("swallow.1"); f.Chain = H("swallow.3"); f.ArchBirds = H("swallow.4"); f.Circle = Lead("lapwing.1"); f.Tumble = H("lapwing.3"); f.ThermalBirds = H("lapwing.4");
            f.Charm = Lead("goldfinch.1"); f.Quick = H("goldfinch.3"); f.Trail = Lead("waxwing.1"); f.TrailEat = H("waxwing.3"); f.TrailRival = H("waxwing.4"); f.Dash = Lead("swift.1"); f.DashDrag = H("swift.3"); f.DashPerfect = H("swift.4");
            f.Steal = Lead("jackdaw.1"); f.Wake = H("jackdaw.2"); f.Owl = Lead("owl.1"); f.EchoBirds = H("owl.4"); f.Sheet = Lead("dunlin.1"); f.TurnWave = H("dunlin.2"); f.Ride = Lead("gull.1"); f.Hang = H("gull.3"); f.GustFeed = H("gull.4");
            f.Vee = Lead("goose.1"); f.BloomCall = Lead("rose.1"); f.RivalAny = H("rose.2"); f.White = Lead("white.1"); f.WaveBirds = H("white.2"); f.Waiting = 30 * L("starling.10");
            if (f.Vee) f.Speed *= 1.12f; if (f.Ride) f.Speed *= 1.05f;
            f.Minded = Flag("home.owl") > 0; f.Skein = Flag("home.goose") > 0; f.ArchJoin = Flag("home.swallow") > 0; if (Flag("home.gull") > 0) f.Evening += 30; f.ShapeBirds = Flag("home.rose") > 0; f.MurmurSeeds = Flag("home.jackdaw") > 0;
            if (Flag("home.white") > 0) { f.LampPow *= 2; f.StarPow = 2; } if (Flag("home.swift") > 0) { f.Speed *= 1.25f; f.Unblown = true; } f.FalconHome = Flag("home.falcon") > 0;
            fx = f;
            MixKinds();
        }

        /// How the flock looks: who lives on the tree, and who leads.
        void MixKinds()
        {
            var k = Flock.KindShare; for (int i = 0; i < k.Length; i++) k[i] = 0; float sum = 0;
            foreach (var u in Content.Upgrades)
            {
                int l = Level(u.Id); if (l == 0 || u.Pay == Currency.North || u.Bird == BirdKind.Starling || u.Bird == BirdKind.Owl) continue; int b = (int)u.Bird;
                float w = u.Bird == BirdKind.White ? 0.0001f : u.Bird == BirdKind.Rose ? 0.012f : 0.014f; k[b] += w; if (u.Leader && S.Leaders.Contains(u.Id)) k[b] += u.Bird == BirdKind.White ? 0.0001f : 0.11f;
            }
            for (int i = 1; i < k.Length; i++) sum += k[i]; if (sum > 0.62f) { float q = 0.62f / sum; for (int i = 1; i < k.Length; i++) k[i] *= q; sum = 0.62f; } k[0] = 1 - sum;
        }

        // ---- buying ------------------------------------------------------------------------------------------
        public int Level(string id) => id != null && S.Owned.TryGetValue(id, out var n) ? n : 0;
        public bool Unlocked(UpgradeDef u)
        {
            if (u == null) return false; if (u.Pay == Currency.North) { if (S.Migrations == 0) return false; } else if ((int)u.Act >= S.ActsOpen) return false;
            foreach (var n in u.Needs) if (Level(n) == 0) return false; return true;
        }
        /// Shown on the tree (maybe not affordable): everything you could buy next, everything you own, and one step beyond.
        public bool Visible(UpgradeDef u)
        {
            if (u == null) return false; if (Level(u.Id) > 0) return true; if (Unlocked(u)) return true;
            if (u.Pay == Currency.North) return S.Migrations > 0; if ((int)u.Act >= S.ActsOpen || S.Evenings < 2) return false;
            foreach (var n in u.Needs) if (Level(n) > 0) return true; else { var p = Content.Find(n); if (p != null && Unlocked(p)) return true; } return false;
        }
        public double CostOf(UpgradeDef u) => u == null ? 0 : Level(u.Id) < Kept(u.Id) ? 0 : CostAt(u, Level(u.Id));
        /// Levels the owl minded over a winter: they were paid for once, so they never cost again and never pay back.
        int Kept(string id) { if (fx.Minded == false) return 0; if (!keptKey.TryGetValue(id, out var k)) keptKey[id] = k = "kept." + id; return Flag(k); }
        static readonly Dictionary<string, string> keptKey = new Dictionary<string, string>(64);
        double Paid(UpgradeDef u, int level) => Math.Max(0, Spent(u, level) - Spent(u, Math.Min(level, Kept(u.Id))));
        static double CostAt(UpgradeDef u, int level) { double c = u.Cost * Math.Pow(u.CostGrowth, Math.Min(level, u.Max - 1)); return c < 1000 ? Math.Round(c) : Math.Round(c / 10) * 10; }
        static double Spent(UpgradeDef u, int level) { double s = 0; for (int i = 0; i < level; i++) s += CostAt(u, i); return s; }
        public double Wallet(Currency c) => c == Currency.Seed ? S.Seed : c == Currency.Murmur ? S.Murmur : S.North;
        void Pay(Currency c, double v) { if (c == Currency.Seed) S.Seed = Math.Max(0, S.Seed + v); else if (c == Currency.Murmur) S.Murmur = Math.Max(0, S.Murmur + v); else S.North = Math.Max(0, S.North + v); }
        UpgradeDef Other(UpgradeDef u) { if (string.IsNullOrEmpty(u.Either)) return null; foreach (var o in Content.Upgrades) if (o != u && o.Either == u.Either && Level(o.Id) > 0) return o; return null; }
        public bool CanBuy(UpgradeDef u)
        {
            if (u == null || Level(u.Id) >= u.Max || !Unlocked(u) || Phase == Phase.Ending) return false; double have = Wallet(u.Pay); var o = Other(u); if (o != null && o.Pay == u.Pay) have += Paid(o, Level(o.Id)); return have >= CostOf(u);
        }
        public bool Buy(string id)
        {
            var u = Content.Find(id); if (!CanBuy(u)) return false; var o = Other(u); if (o != null) Refund(o.Id);
            double cost = CostOf(u); Pay(u.Pay, -cost); int l = Level(id) + 1; S.Owned[id] = l; Recalc();
            if (u.Leader && l == 1 && S.Leaders.Count < fx.Slots) { S.Leaders.Add(id); Emit(EventKind.LeadersChanged); }
            Recalc(); Emit(EventKind.UpgradeBought, u.TreeX, u.TreeY, cost, l, id);
            if (id == "north.1" && Flag("ring") < l) { S.Flags["ring"] = l; Join(30, 4 - HalfW * 0.5f, 9, BirdKind.Starling, true, "ring"); }   // they come at once, and once only
            Say(When.Bought); Say(When.BoughtBird, (int)u.Bird); return true;
        }
        /// Free and full. Anything that grew from it comes back too.
        public void Refund(string id)
        {
            var u = Content.Find(id); int l = Level(id); if (u == null || l == 0 || Phase == Phase.Ending) return;
            foreach (var c in Content.Upgrades) if (Level(c.Id) > 0) foreach (var n in c.Needs) if (n == id) { Refund(c.Id); break; }
            Pay(u.Pay, Paid(u, l)); S.Owned.Remove(id); if (S.Leaders.Remove(id)) Emit(EventKind.LeadersChanged); Recalc();
        }
        public int LeaderSlots => fx.Slots;
        public bool IsLeading(string id) => S.Leaders.Contains(id);
        public bool SetLeading(string id, bool on)
        {
            var u = Content.Find(id); if (u == null || !u.Leader || Level(id) == 0) return false; if (on == S.Leaders.Contains(id)) return true;
            if (on) { if (S.Leaders.Count >= fx.Slots) return false; S.Leaders.Add(id); } else S.Leaders.Remove(id);
            Recalc(); Emit(EventKind.LeadersChanged); return true;
        }

        // ---- echoes ------------------------------------------------------------------------------------------
        const float EchoShare = 0.16f;
        readonly float[] echoT = new float[5];
        public double RatePerMinute(Currency c)
        {
            double r = 0; foreach (var e in S.Echoes) if (e.Seconds > 1) r += (c == Currency.Seed ? e.Seed : c == Currency.Murmur ? e.Murmur : 0) / Math.Max(45, e.Seconds) * 60; return Good(r * EchoShare * fx.EchoPay);
        }
        /// Where an echo's leader is right now, for drawing it far away. False when there is none.
        public bool EchoAt(int index, out float x, out float y, out float t01)
        {
            x = y = t01 = 0; if (index < 0 || index >= S.Echoes.Count) return false; var e = S.Echoes[index]; int n = e.Path.Count / 2; if (n < 2) return false;
            float t = echoT[(int)e.Act] / 0.5f; int i = Math.Min(n - 2, (int)t); float f = Clamp01(t - i); x = Lerp(e.Path[2 * i], e.Path[2 * i + 2], f) * 0.1f; y = Lerp(e.Path[2 * i + 1], e.Path[2 * i + 3], f) * 0.1f; t01 = Clamp01(echoT[(int)e.Act] / Math.Max(1, e.Seconds)); return true;
        }
        void EchoTick(float dt)
        {
            for (int i = 0; i < S.Echoes.Count; i++)
            {
                var e = S.Echoes[i]; if (e.Seconds <= 1) continue; double k = EchoShare * fx.EchoPay * dt / Math.Max(45, e.Seconds);
                double s = Good(e.Seed * k), m = Good(e.Murmur * k); S.Seed = Math.Min(1e12, S.Seed + s); S.SeedEver = Math.Min(1e13, S.SeedEver + s); S.Murmur = Math.Min(1e12, S.Murmur + m); S.MurmurEver = Math.Min(1e13, S.MurmurEver + m);
                int a = (int)e.Act; echoT[a] += dt; if (echoT[a] < Math.Max(45, e.Seconds)) continue; echoT[a] = 0;   // a very short flight does not land more often than it pays
                Emit(EventKind.EchoLanded, 0, 0, e.Seed * EchoShare * fx.EchoPay, a); if (S.Echoes.Count > 1 || (int)S.Act != a) Say(When.Echo);
                if (fx.EchoBirds && Phase == Phase.Evening) Join(Math.Max(1, e.Birds * 0.05), Flock.CenterX - HalfW * 0.6f, Flock.CenterY + 3, BirdKind.Starling, true, "echo");
            }
        }

        /// Time away, credited in full up to twelve hours. Adds an AwayReturn event.
        public void CreditAway(double seconds)
        {
            if (double.IsNaN(seconds) || seconds < 30) return; seconds = Math.Min(seconds, 12 * 3600); double s = RatePerMinute(Currency.Seed) / 60 * seconds, m = RatePerMinute(Currency.Murmur) / 60 * seconds;
            s = Good(s); m = Good(m); if (s + m < 1) return; S.Seed = Math.Min(1e12, S.Seed + s); S.SeedEver = Math.Min(1e13, S.SeedEver + s); S.Murmur = Math.Min(1e12, S.Murmur + m); S.MurmurEver = Math.Min(1e13, S.MurmurEver + m);   // not part of this evening, or the next echo would repeat a whole night
            Emit(EventKind.AwayReturn, 0, 0, seconds, 0, "Your echoes flew every evening without you. " + Num(s) + " seed, " + Num(m) + " murmur.");
        }
        static string Num(double v) => Math.Floor(v).ToString("N0", System.Globalization.CultureInfo.InvariantCulture);

        // ---- south -------------------------------------------------------------------------------------------
        public bool CanMigrate => (Phase == Phase.Roost) && S.Migrations < 3 && S.Migrations < WondersBut(4) - 1 && !S.Endless && !S.GoalsDone[4];   // ten thousand of you have nothing left to go south for
        int WondersBut(int upTo) { int n = 0; for (int i = 0; i < upTo; i++) if (S.GoalsDone[i]) n++; return n; }
        public string[] MigrationLeaders => CanMigrate ? Content.LeaderOffers[Math.Min(S.Migrations, 2)] : Array.Empty<string>();
        public double NorthsIfMigrate => Math.Floor(2 + Math.Sqrt(Math.Max(0, S.Flock) / 150));
        /// How many birds the next run would begin with.
        public double FlockAfterMigration => 12 + 12 * S.Migrations + 30 * Level("north.1");
        public void Migrate(string leaderId)
        {
            if (!CanMigrate) return; var offers = MigrationLeaders; if (Array.IndexOf(offers, leaderId) < 0) leaderId = offers[0];
            S.North += NorthsIfMigrate; S.Migrations++; S.HomeLeader = leaderId; S.Flags["home." + leaderId] = 1;
            var keep = new Dictionary<string, int>(); foreach (var kv in S.Owned) { var u = Content.Find(kv.Key); if (u == null) continue; if (u.Pay == Currency.North) keep[kv.Key] = kv.Value; else if (Flag("home.owl") > 0 && u.Act == ActId.Marsh && u.Pay == Currency.Seed) { keep[kv.Key] = kv.Value; S.Flags["kept." + kv.Key] = Math.Max(Kept(kv.Key), kv.Value); } }
            S.Owned = keep; S.Leaders.RemoveAll(id => !S.Owned.ContainsKey(id)); S.Seed = 0; S.Murmur = 0; S.Flock = FlockAfterMigration; Recalc();
            S.Act = (ActId)Math.Min(S.ActsOpen - 1, 4); ClearThings(); SetPhase(Phase.Migration); Say(When.MigrationSouth, S.Migrations - 1);
            Flock.Settle = 0; southDone = false;
        }
        bool southDone; const float SouthSeconds = 9f;
        void MigrationTick(float dt)
        {
            // they leave to the right and come back from the left
            Flock.Settle = 0; float w = HalfW * 2; var l = new LeadInput { Active = true, X = Clamp(phaseT < SouthSeconds * 0.5f ? 10 + phaseT * 22 : -30 + (phaseT - SouthSeconds * 0.5f) * 12, -40, 60 + w), Y = 14 };
            if (phaseT >= SouthSeconds * 0.5f && !southDone) { southDone = true; Flock.Reset(Shown, -34, 14); }
            Flock.SetBounds(-60, 0.6f, 200, 60); Step(dt, l); if (phaseT >= SouthSeconds) ComeHome();
        }
        void ComeHome()
        {
            if (Phase != Phase.Migration) return; if (!southDone) { southDone = true; Flock.Reset(Shown, 6, 12); }
            Emit(EventKind.MigrationDone, 0, 0, S.Migrations); Say(When.MigrationHome, S.Migrations - 1); SetPhase(Phase.Roost);
        }
    }
}
