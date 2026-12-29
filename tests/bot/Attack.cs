using System; using System.Collections.Generic; using System.Linq; using System.Reflection; using Starlings.Core;
/// A hostile tester. Everything here is quick: no whole games, only the corners of one.
static class Attack
{
    const float DT = 0.1f; static readonly List<string> f = new List<string>();
    static void Is(bool ok, string what) { if (!ok) lock (f) f.Add(what); }
    static bool Bad(double v) => double.IsNaN(v) || double.IsInfinity(v);
    static bool Near(double a, double b) => Math.Abs(a - b) <= 1e-6 * Math.Max(1, Math.Abs(b));
    static Game At(ActId a, double flock, Phase p, ulong seed = 9, int cap = 100) { var g = new Game(seed) { VisibleCap = cap }; g.DebugSet(a, flock, 0.1f, p); g.Events.Clear(); return g; }
    static void Run(Game g, Pilot p, double seconds, float dt = DT) { for (double t = 0; t < seconds; t += dt) { g.Tick(dt, p != null && (g.Phase == Phase.Evening || g.Phase == Phase.Ending) ? p.Fly(g, dt) : default); g.Events.Clear(); } }
    static void Home(Game g) { for (int i = 0; i < 400 && g.Phase != Phase.Roost; i++) { g.Tick(DT, default); g.Events.Clear(); } }
    static void Sane(Game g, string where)
    {
        var s = g.S; Is(!Bad(s.Flock) && s.Flock >= 1 && s.Flock <= 10000 && s.Flock == Math.Floor(s.Flock) && !Bad(s.Seed) && s.Seed >= 0 && s.Seed <= 1e12 && !Bad(s.Murmur) && s.Murmur >= 0 && s.Murmur <= 1e12 && s.North >= 0 && s.FlockEver >= s.Flock, where + ": numbers out of range");
        Is(!Bad(g.Flock.CenterX) && !Bad(g.Flock.CenterY) && !Bad(g.ViewHint) && !Bad(g.Tension) && !Bad(g.Goal01) && !Bad(g.Dusk01) && g.Flock.Count >= 1 && (int)s.Act < s.ActsOpen && g.ShipsRested >= 0 && s.Leaders.Count <= g.LeaderSlots, where + ": state out of range");
    }

    public static string Only;
    public static List<string> All()
    {
        var parts = new (string, Action)[] { ("money", Money), ("roosts", Roosts), ("short evenings", Short), ("away", Away), ("landfall", Landfall), ("phases", Phases), ("time", Time), ("text", Text), ("storm", Storm), ("odd moments", Odd), ("garbage", Garbage), ("idle", Idle) };
        foreach (var (n, a) in parts) { if (Only != null && !n.StartsWith(Only)) continue; var w = System.Diagnostics.Stopwatch.StartNew(); int c = f.Count; try { a(); } catch (Exception e) { Is(false, n + ": " + e); } Console.WriteLine($"  attack {n}: {(f.Count == c ? "ok" : f.Count - c + " found")} {w.Elapsed.TotalSeconds:0.0}s"); }
        return f;
    }

    // Nothing you do at the tree makes or loses a single seed.
    static void Money()
    {
        for (int run = 0; run < 24; run++)
        {
            var r = new Random(run); var g = At(ActId.City, 5000, Phase.Roost, (ulong)run + 1); var s = g.S; s.Owned.Clear(); s.Leaders.Clear(); g.Refund("starling.1"); s.Seed = 0; s.Murmur = 0; for (int i = 0; i < 4; i++) s.GoalsDone[i] = true; s.ActsOpen = 5; double seed = 0, murmur = 0, north = 0;
            void Give(double a, double b) { s = g.S; s.Seed += a; s.Murmur += b; seed += a; murmur += b; } Give(Math.Pow(10, 3 + r.Next(6)), Math.Pow(10, 2 + r.Next(4)));
            for (int k = 0; k < 260; k++)
            {
                var u = Content.Upgrades[r.Next(Content.Upgrades.Count)]; double w0 = g.Wallet(u.Pay), c = g.CostOf(u); int l = g.Level(u.Id); bool can = g.CanBuy(u);
                switch (r.Next(7)) { case 0: g.Refund(u.Id); Is(g.Level(u.Id) == 0, "refund left " + u.Id); break; case 1: g.SetLeading(u.Id, r.Next(2) == 0); break; default: bool did = g.Buy(u.Id); Is(did == can, "CanBuy lies about " + u.Id); if (did && u.Either == null) Is(Near(g.Wallet(u.Pay), w0 - c), "price of " + u.Id); if (!did) Is(g.Level(u.Id) == l && g.Wallet(u.Pay) == w0, "refused, but took something: " + u.Id); break; }
                if (k % 90 == 60 && g.CanMigrate) { double n = g.NorthsIfMigrate; string lead = run % 2 == 0 && g.MigrationLeaders.Contains("owl") ? "owl" : g.MigrationLeaders[r.Next(3)]; g.Migrate(lead); north += n; seed = murmur = 0; Is(g.S.Seed == 0 && g.S.Murmur == 0, "south with full pockets"); Home(g); double es = g.S.Seed, em = g.S.Murmur; g.S.Seed = 0; g.S.Murmur = 0; Give(1e7, 1e5); }
                Is(g.S.Leaders.Count <= g.LeaderSlots && g.S.Leaders.All(id => g.Level(id) > 0), "somebody leads who should not"); if (g.S.Seed < 0 || g.S.Murmur < 0 || g.S.North < 0) Is(false, "in debt");
            }
            // through a save, then everything back
            var h = new Game(5) { VisibleCap = 100 }; Is(h.Load(g.Save()), "mid-tree save"); h.OpenRoost(); foreach (var q in new[] { g, h }) { foreach (var u in Content.Upgrades) q.Refund(u.Id); Is(q.S.Owned.Count == 0 && Near(q.S.Seed, seed) && Near(q.S.Murmur, murmur) && Near(q.S.North, north), $"money {run}: {q.S.Seed} of {seed}, {q.S.Murmur} of {murmur}, {q.S.North} of {north}"); }
        }
        // what the owl minded can be let go and taken back for nothing, and only that much of it
        var o = At(ActId.Coast, 900, Phase.Roost); o.S.Owned.Clear(); o.S.Seed = 1e6; o.Buy("starling.1"); o.Buy("starling.1"); o.S.GoalsDone[1] = true; o.Migrate("owl"); Home(o); o.S.Seed = 0; Is(o.Level("starling.1") == 2, "the owl forgot"); o.Refund("starling.1"); Is(o.S.Seed == 0, "minted by the owl"); Is(o.Buy("starling.1") && o.Buy("starling.1") && o.S.Seed == 0, "the owl charges"); Is(!o.Buy("starling.1"), "a free level too many"); double c3 = o.CostOf(Content.Find("starling.1")); o.S.Seed = c3; Is(o.Buy("starling.1") && o.S.Seed == 0, "third level"); o.Refund("starling.1"); Is(o.S.Seed == c3, "third level came back as " + o.S.Seed);
        // the ring brings its thirty once, not once per refund
        var n1 = At(ActId.Coast, 500, Phase.Roost); n1.S.Migrations = 1; n1.S.North = 20; double b0 = n1.S.Flock; for (int i = 0; i < 6; i++) { n1.Buy("north.1"); n1.Refund("north.1"); } Is(n1.S.Flock == b0 + 30 && n1.S.North == 20, "ring birds: " + (n1.S.Flock - b0));
        // a leader that loses its perch stops leading at once
        var p = At(ActId.City, 5000, Phase.Roost); p.S.Owned.Clear(); p.S.Leaders.Clear(); p.S.Seed = 1e9; p.S.Murmur = 1e8; for (int k = 0; k < 4; k++) foreach (var u in Content.Upgrades) if (!u.Leader) p.Buy(u.Id); foreach (var id in new[] { "waxwing.1", "swallow.1", "goose.1" }) p.Buy(id); p.Events.Clear(); Is(p.S.Leaders.Count == 3, "three lead"); p.Refund("starling.7"); Is(p.S.Leaders.Count <= p.LeaderSlots && !Fx(p, "Vee"), "a goose leads from the ground"); Is(p.Events.Any(e => e.Kind == EventKind.LeadersChanged), "nobody was told");
    }
    static readonly FieldInfo fxField = typeof(Game).GetField("fx", BindingFlags.NonPublic | BindingFlags.Instance);
    static object FxOf(Game g) => fxField.GetValue(g);
    static bool Fx(Game g, string n) { var o = FxOf(g); return (bool)o.GetType().GetField(n).GetValue(o); }

    // Every roost and every leader home changes something in the rules, at every level.
    static void Roosts()
    {
        string Print(Game g) { var o = FxOf(g); return string.Join("|", o.GetType().GetFields().Select(q => q.GetValue(o))); }
        foreach (var u in Content.Upgrades) { var g = At(ActId.Crossing, 5000, Phase.Roost); var s = g.S; s.Owned.Clear(); s.Leaders.Clear(); s.Migrations = 1; s.Seed = 1e11; s.Murmur = 1e11; s.North = 1000; foreach (var o in new[] { "starling.4", "starling.7", "starling.9" }) s.Owned[o] = 1; g.Refund("none"); void Need(string id) { var d = Content.Find(id); foreach (var n in d.Needs) { Need(n); if (g.Level(n) == 0) g.Buy(n); } } Need(u.Id); for (int l = g.Level(u.Id); l < u.Max; l++) { string b = Print(g); Is(g.Buy(u.Id), "cannot buy " + u.Id); Is(Print(g) != b, "changes nothing: " + u.Id + " level " + (l + 1)); } }
        foreach (var h in Content.HomeLeaders) { var g = At(ActId.City, 5000, Phase.Roost); string b = Print(g); g.S.Flags["home." + h.Id] = 1; g.Refund("starling.1"); g.S.Seed = 1e9; g.Buy("starling.1"); Is(Print(g) != b, "changes nothing: " + h.Name); }
        // five perches when the usual one is still yours: the Crown is never a dud
        var c = At(ActId.City, 5000, Phase.Roost); foreach (var o in new[] { "starling.4", "starling.7", "north.3" }) c.S.Owned[o] = 1; c.Refund("none"); c.S.Murmur = 1e9; c.S.Owned["starling.9"] = 1; c.S.Seed = 1e9; c.Buy("starling.1"); Is(c.LeaderSlots == 5, "slots: " + c.LeaderSlots);
    }

    // Straight home, every evening: allowed, and worth nothing.
    static void Short()
    {
        var g = At(ActId.Crossing, 5000, Phase.Roost); var s = g.S; s.Owned["starling.10"] = 8; s.Flags["home.goose"] = 1; s.Seed = 1e9; g.Buy("starling.1"); g.StartEvening(ActId.Crossing); g.EndEveningEarly(); Home(g); double f0 = s.Flock; int e0 = s.Echoes.Count;
        for (int i = 0; i < 25; i++) { g.StartEvening(ActId.Crossing); for (int k = 0; k < 80; k++) { g.Tick(DT, default); g.Events.Clear(); } g.EndEveningEarly(); Home(g); }
        double lazy = (s.Flock - f0) / (25 * 8 / 60.0); g.StartEvening(ActId.Crossing); f0 = s.Flock; Run(g, new Pilot(PilotSkill.Careful, 3), 120); double led = (s.Flock - f0) / 2; Is(lazy < led, $"going straight home pays: {lazy:0} birds a minute, {led:0} when you fly"); Is(s.Echoes.Count == e0, "an eight second echo");
        // a very short, very good flight must not become a machine
        var h = At(ActId.City, 3000, Phase.Evening); h.S.Echoes.Clear(); var p = new Pilot(PilotSkill.Careful, 2); Run(h, p, 21); h.EndEveningEarly(); Home(h); if (h.S.Echoes.Count > 0) { double rate = h.RatePerMinute(Currency.Seed), before = h.S.Seed; int lands = 0; for (int i = 0; i < 2400; i++) { h.Tick(DT, default); foreach (var e in h.Events) if (e.Kind == EventKind.EchoLanded) lands++; h.Events.Clear(); } Is(lands <= 6, "short echo landed " + lands + " times in four minutes"); Is(Math.Abs((h.S.Seed - before) / 4 - rate) < rate * 0.05 + 1, "echo pays something other than its rate"); }
        // from the first evening of all
        var q = new Game(8) { VisibleCap = 100 }; for (int i = 0; i < 12; i++) { q.StartEvening(ActId.Marsh); q.Tick(DT, default); q.EndEveningEarly(); Home(q); Sane(q, "short from the start"); } q.StartEvening(ActId.Marsh); Run(q, new Pilot(PilotSkill.Careful, 1), 60); Is(q.S.Flock >= 3, "never recovers from going home early: " + q.S.Flock);
    }

    static void Away()
    {
        var g = At(ActId.City, 3000, Phase.Evening); var p = new Pilot(PilotSkill.Careful, 3); Run(g, p, 90); g.EndEveningEarly(); Home(g); double rate = g.RatePerMinute(Currency.Seed); Is(rate > 0, "no echo to be away with");
        foreach (double t in new[] { -1e18, -3600, -1, 0, 29, double.NaN, double.NegativeInfinity }) { double b = g.S.Seed; g.CreditAway(t); Is(g.S.Seed == b, "clock " + t + " paid"); }
        foreach (double t in new[] { 1e9, 1e300, double.PositiveInfinity }) { double b = g.S.Seed; g.CreditAway(t); Is(g.S.Seed - b <= rate * 720 * 1.001 && g.S.Seed > b, "clock " + t + " paid " + (g.S.Seed - b)); }
        // a night away in the middle of an evening is not part of that evening
        g.S.Echoes[0].Seed = 1; g.S.Echoes[0].Murmur = 0; g.S.Echoes.Add(new Echo { Act = ActId.Town, Seed = 1e7, Seconds = 60 }); g.StartEvening(ActId.City); Run(g, p, 30); double es = g.EveningSeed; g.CreditAway(43200); Is(g.EveningSeed == es, "the night counted as this evening"); Run(g, p, 30); g.EndEveningEarly(); Is(g.S.Echoes[0].Seed < 1e7, "an echo of a whole night: " + g.S.Echoes[0].Seed);
        g.S.Seed = 1e12; g.S.Murmur = 1e12; g.CreditAway(1e6); Sane(g, "rich and away"); Is(new Game(1).Load(g.Save()), "rich save");
    }

    static void Landfall()
    {
        foreach (double n in new double[] { 9000, 9001, 9500, 9939, 9940 }) foreach (int cap in new[] { 60, 1200 })
        {
            if (cap > 60 && n != 9940) continue; var g = At(ActId.Crossing, n, Phase.Roost, (ulong)n, cap); g.S.FlockEver = n; g.S.Flags["x.ship"] = 5; g.S.Flags["x.stars"] = 0x7FFF; g.S.EndingSeen = g.S.GoalsDone[4] = false; var p = new Pilot(PilotSkill.Careful, 4); int big = 0, done = 0; double before = 0;
            g.StartEvening(ActId.Crossing); for (int i = 0; i < 2600 && g.Phase != Phase.Roost; i++) { if (!g.S.GoalsDone[4]) { before = g.S.Flock; } g.Tick(DT, g.Phase == Phase.Evening ? p.Fly(g, DT) : default); foreach (var e in g.Events) { if (e.Kind == EventKind.Milestone && e.Value == 10000) big++; if (e.Kind == EventKind.GoalDone) done++; } g.Events.Clear(); Is(g.S.GoalsDone[4] || g.S.Flock <= 9940, "ten thousand too early"); }
            Is(done == 1 && big == 1 && g.S.Flock == 10000 && before < 10000, $"landfall from {n}: {g.S.Flock}, done {done}, said {big}"); Is(g.Phase == Phase.Roost && g.CanStartEnding && !g.CanMigrate, "the last evening is not on offer"); string s = g.Save(); var h = new Game(3) { VisibleCap = 60 }; h.Load(s); h.OpenRoost(); Is(h.CanStartEnding, "or not after a save");
            if (cap > 60 || n != 9000) continue; h.StartEnding(); Is(h.Phase == Phase.Ending, "ending"); h.Buy("starling.1"); h.Refund("starling.1"); Run(h, p, 30); var k = new Game(2) { VisibleCap = 60 }; k.Load(h.Save()); k.OpenRoost(); Is(k.CanStartEnding && k.S.Flock == 10000, "closed the game in the last evening"); for (int i = 0; i < 900 && h.Phase == Phase.Ending; i++) { h.Tick(DT, default); h.Events.Clear(); } Is(h.Phase == Phase.Credits && h.S.EndingSeen && h.S.Flock == 10000, "credits");
            var c = new Game(2) { VisibleCap = 60 }; c.Load(h.Save()); c.OpenRoost(); Is(c.S.Endless && c.Phase == Phase.Roost, "closed the game in the credits"); c.StartEvening(ActId.Marsh); Run(c, p, 20); Is(c.S.Flock == 10000 && c.Phase == Phase.Evening, "nothing after the credits");
        }
    }

    // A save from every phase of every act opens, plays on, and loses nothing.
    static void Phases()
    {
        foreach (ActId a in Enum.GetValues(typeof(ActId))) foreach (Phase ph in Enum.GetValues(typeof(Phase)))
        {
            var g = At(a, a == ActId.Marsh ? 60 : 3000, ph, 7, 60); var p = new Pilot(PilotSkill.Careful, 5); Run(g, p, 6); Sane(g, $"{a} {ph}"); string s = g.Save(); var h = new Game(4) { VisibleCap = 60 }; Is(h.Load(s) && !h.LoadMended && h.Phase == Phase.Title, $"save from {a} {ph}"); Is(h.Save() == s, $"save from {a} {ph} changes when read"); Is(h.S.Flock == g.S.Flock && h.S.Seed == g.S.Seed && h.S.Murmur == g.S.Murmur, $"{a} {ph} lost something");
            Run(h, p, 1); h.OpenRoost(); Is(h.Phase == Phase.Roost, $"{a} {ph} does not reach the tree"); h.StartEvening(h.S.Act); Is(h.Phase == Phase.Evening, $"{a} {ph} does not fly again"); Run(h, p, 8); Sane(h, $"{a} {ph} again");
            var d = new Game(4) { VisibleCap = 60 }; d.Load(g.Export()); d.StartEvening(d.S.Act); Is(d.Phase == Phase.Evening, $"{a} {ph} straight out from the title"); Run(d, p, 2);
        }
        // the wonder, then the plug pulled before anybody was home
        var w = At(ActId.Marsh, 150, Phase.Evening); w.S.GoalsDone[0] = true; w.S.ActsOpen = 2; var x = new Game(1) { VisibleCap = 60 }; x.Load(w.Save()); x.OpenRoost(); Is(x.S.Act == ActId.Town, "the next act is not suggested after a crash");
    }

    static void Time()
    {
        // the first things of an evening come once, however the first frames fall
        int Count(float first, float next) { var g = At(ActId.City, 3000, Phase.Roost, 11); g.S.Flags.Remove("short"); g.S.Owned["starling.10"] = 2; g.S.Seed = 1e9; g.Buy("starling.1"); g.StartEvening(ActId.City); g.Tick(first, default); g.Tick(next, default); g.Tick(next, default); return g.Things.Count(t => t.Kind == ThingKind.Straggler); } int one = Count(0.05f, 0.05f); foreach (var (a, b) in new[] { (0.001f, 0.1f), (0.004f, 0.034f), (0.25f, 0.001f), (0.0001f, 0.25f) }) Is(Count(a, b) == one, $"frames {a} {b}: {Count(a, b)} waiting, not {one}");
        foreach (float dt in new[] { 1e-40f, float.Epsilon, 1e-9f, 0f, -1f, float.NaN, float.NegativeInfinity }) { var g = At(ActId.Coast, 2500, Phase.Evening); for (int i = 0; i < 300; i++) { g.Tick(dt, new LeadInput { Active = true, X = 50 + i, Y = 12 }); } g.Tick(DT, new LeadInput { Active = true, X = 60, Y = 12 }); Run(g, new Pilot(PilotSkill.Careful, 1), 5); Sane(g, "dt " + dt); }
        foreach (float dt in new[] { 0.25f, 3f, 1e9f, float.PositiveInfinity }) { var g = At(ActId.Town, 700, Phase.Evening); for (int i = 0; i < 1500; i++) { g.Tick(dt, new LeadInput { Active = true, X = 50 + 40 * MathF.Sin(i * 0.2f), Y = 12, Gather = i % 50 < 9 }); g.Events.Clear(); } Sane(g, "dt " + dt); Is(g.Phase == Phase.Roost, "dt " + dt + " ends in " + g.Phase); }
        // a minute is a minute at any frame rate
        foreach (float dt in new[] { 1 / 1000f, 1 / 240f, 1 / 30f, 0.2f }) { var g = At(ActId.Marsh, 60, Phase.Roost, 3, 20); g.StartEvening(ActId.Marsh); int k = (int)Math.Round(10 / dt); for (int i = 0; i < k; i++) { g.Tick(dt, default); g.Events.Clear(); } Is(Math.Abs(g.EveningT - 10) < 0.3, $"ten seconds at {dt} took {g.EveningT}"); }
        foreach (var l in new[] { new LeadInput { Active = true, X = float.NaN }, new LeadInput { Active = true, X = 1e30f, Y = -1e30f }, new LeadInput { Active = true, X = float.PositiveInfinity, Y = 3, Gather = true }, new LeadInput { Active = true, X = -1e9f, Y = 1e9f, Gather = true } }) { var g = At(ActId.City, 4000, Phase.Evening); for (int i = 0; i < 200; i++) { g.Tick(DT, i % 3 == 0 ? l : new LeadInput { Active = true, X = 100, Y = 10 }); g.Events.Clear(); } Sane(g, $"a hand at {l.X} {l.Y}"); }
    }

    static void Text()
    {
        var g = At(ActId.City, 4321, Phase.Evening); Run(g, new Pilot(PilotSkill.Careful, 3), 60); g.EndEveningEarly(); Home(g); string s = g.Save(), x = g.Export();
        for (int i = 0; i < s.Length; i += Math.Max(1, s.Length / 700)) { var h = new Game(1) { VisibleCap = 20 }; bool ok = h.Load(s.Substring(0, i)); Sane(h, "cut at " + i); if (i > 200) Is(ok && h.LoadMended && h.S.Flock == g.S.Flock, "cut at " + i + " was lost"); }
        for (int i = 0; i < x.Length; i += Math.Max(1, x.Length / 300)) { var h = new Game(1) { VisibleCap = 20 }; h.Load(x.Substring(0, i)); Sane(h, "export cut at " + i); }
        // one smudged character anywhere in the part that matters never loses the count by more than the smudge
        for (int i = 6; i < 420; i++) { var c = s.ToCharArray(); if (c[i] == '\n') continue; c[i] = '?'; var h = new Game(1) { VisibleCap = 20 }; Is(h.Load(new string(c)) && h.LoadMended, "smudge at " + i + " lost everything"); Sane(h, "smudge at " + i); }
        foreach (string w in new[] { s.Replace("\n", "\r\n"), "\uFEFF" + s, "\n\n " + s + " \n", "\"" + x + "\"", "```" + x + "```", string.Join("\n", Enumerable.Range(0, x.Length / 60 + 1).Select(i => x.Substring(i * 60, Math.Min(60, x.Length - i * 60)))), x.TrimEnd('=') }) { var h = new Game(1) { VisibleCap = 20 }; Is(h.Load(w) && h.S.Flock == g.S.Flock && h.S.Echoes.Count == g.S.Echoes.Count && !h.LoadMended, "pasted oddly: " + w.Substring(0, 12).Replace("\n", "/")); }
        string t = s; for (int i = 0; i < 6; i++) { var h = new Game((ulong)i + 1) { VisibleCap = 20 }; h.Load(i % 2 == 0 ? t : SaveText.ToExport(t)); t = h.Save(); } Is(t == s, "six times round is not the same");
        var de = System.Globalization.CultureInfo.CurrentCulture; try { System.Globalization.CultureInfo.CurrentCulture = new System.Globalization.CultureInfo("de-DE"); var h = new Game(1) { VisibleCap = 20 }; Is(h.Load(s) && h.Save() == s, "German commas"); } catch (System.Globalization.CultureNotFoundException) { } finally { System.Globalization.CultureInfo.CurrentCulture = de; }
        // version 1, with everything it could hold, and played on
        var o = new Game(1) { VisibleCap = 60 }; Is(o.Load("TTS 1\nbirds=640\nfood=9000.5\nbeauty=77\nbest=640\nacts=2\nact=1\nevenings=22\nplay=5000\nroosts=starling.1:3,starling.2:9,swallow.1:1,ghost.9:1\nleaders=swallow.1,ghost.9,swallow.1\ndone=10000\nprogress=1,0.5,0,0,0\nflags=town.lamps:1\n#0") && o.S.Flock == 640 && o.S.Seed == 9000.5 && o.S.Murmur == 77 && o.Level("starling.2") == 3 && o.S.Leaders.Count == 1 && o.S.ActsOpen == 2, "version 1"); o.OpenRoost(); o.StartEvening(ActId.Town); Run(o, new Pilot(PilotSkill.Careful, 1), 60); Sane(o, "version 1 plays on"); Is(o.Save().StartsWith("TTS " + SaveText.Current), "and is saved as the present version");
    }

    // The front always comes, whatever it gave last time.
    static void Storm()
    {
        foreach (float had in new[] { 0f, 0.6f, 0.969f, 0.975f, 0.995f, 1f }) { var g = At(ActId.Coast, 2400, Phase.Roost, 5); g.S.GoalsDone[2] = false; g.S.GoalProgress[2] = had; var p = new Pilot(PilotSkill.Careful, 6); for (int e = 0; e < 3 && !g.S.GoalsDone[2]; e++) { g.StartEvening(ActId.Coast); for (int i = 0; i < 2600 && g.Phase != Phase.Roost; i++) { g.Tick(DT, g.Phase == Phase.Evening ? p.Fly(g, DT) : default); g.Events.Clear(); } } Is(g.S.GoalsDone[2], "the storm at " + had + " never turned"); }
        var q = At(ActId.Coast, 2400, Phase.Roost, 5); q.S.GoalsDone[2] = false; q.S.GoalProgress[2] = 0; q.StartEvening(ActId.Coast); Run(q, new Pilot(PilotSkill.Careful, 6), 45); var h = new Game(1) { VisibleCap = 60 }; h.Load(q.Save()); Is(q.S.GoalsDone[2] || h.S.GoalProgress[2] > 0.02f, "closed the game facing the storm, and it forgot");
        // the sixth lamp first, the 350th bird after
        var t = At(ActId.Town, 340, Phase.Evening, 5); t.S.GoalsDone[1] = false; foreach (var l in t.Things.Where(k => k.Kind == ThingKind.Lamp)) l.Amount = 0.0005f; Run(t, new Pilot(PilotSkill.Careful, 6), 1); t.S.Flock = 349; for (int i = 0; i < 700 && t.Things.Any(k => k.Kind == ThingKind.Lamp && k.State != 2); i++) { var l = t.Things.First(k => k.Kind == ThingKind.Lamp && k.State != 2); t.Tick(DT, new LeadInput { Active = true, X = l.X + MathF.Cos(i * .3f) * 2, Y = l.Y + MathF.Sin(i * .3f) * 2 }); t.S.Flock = Math.Min(t.S.Flock, 349); t.Events.Clear(); } t.S.Flock = 360; Run(t, null, 1); Is(t.S.Flags.ContainsKey("town.lamps"), "six lamps out did not count");
    }

    static void Odd()
    {
        // every button in every phase
        foreach (ActId a in new[] { ActId.Marsh, ActId.Coast, ActId.Crossing }) foreach (Phase ph in Enum.GetValues(typeof(Phase))) for (int b = 0; b < 12; b++)
        {
            var g = At(a, 3000, ph, 7, 40); g.S.Seed = 1e6; g.S.Murmur = 1e5; double fl = g.S.Flock; int mig = g.S.Migrations; g.Tick(DT, default); g.Events.Clear();
            switch (b) { case 0: g.StartEvening(ActId.Marsh); break; case 1: g.StartEvening((ActId)17); g.StartEvening((ActId)(-3)); break; case 2: g.EndEveningEarly(); break; case 3: g.FinishSettling(); break; case 4: g.Migrate("goose"); g.Migrate("goose"); Is(g.S.Migrations <= mig + 1, "went south twice"); if (ph != Phase.Roost) Is(g.S.Migrations == mig, "went south from " + ph); break; case 5: g.Migrate(null); g.Migrate("nobody"); break; case 6: g.StartEnding(); break; case 7: g.StartEndless(); break; case 8: g.OpenRoost(); break; case 9: foreach (var u in Content.Upgrades) g.Buy(u.Id); foreach (var u in Content.Upgrades) g.Refund(u.Id); break; case 10: g.Buy(null); g.Buy("no.1"); g.Refund(null); g.SetLeading(null, true); break; case 11: g.CreditAway(5000); g.DebugFalcon(); break; }
            Run(g, new Pilot(PilotSkill.Sloppy, 3), 14); Sane(g, $"button {b} in {a} {ph}"); if (g.S.Migrations == mig) Is(g.S.Flock >= fl, $"button {b} in {a} {ph} lost birds"); if (g.Phase != Phase.Evening && g.Phase != Phase.Settling) Is(g.Things.Count == 0 || g.Phase == Phase.Settling, $"things left in the sky: button {b} in {a} {ph}");
        }
        // act to act with him already falling, a storm on, a train running
        var h = At(ActId.Coast, 2500, Phase.Evening); h.S.GoalsDone[2] = false; for (int i = 0; i < 30; i++) { h.DebugFalcon(); Run(h, new Pilot(PilotSkill.Careful, 2), 2.2); h.EndEveningEarly(); Is(h.Falcon == null || h.Falcon.State == (int)FalconState.Leaving, "he fell into the next evening"); if (i % 2 == 0) h.FinishSettling(); else Home(h); Is(h.Falcon == null && h.Storm == null && h.Train == null && !h.SetPiece && h.Tension == 0 && h.Things.Count == 0, "something came home with you"); h.StartEvening((ActId)(i % 3)); Is(h.Phase == Phase.Evening, "act change"); Is(h.Things.Select(t => t.Id).Distinct().Count() == h.Things.Count && h.Things.Distinct().Count() == h.Things.Count, "the same thing twice"); }
        // the visible cap may change at any moment; the number may not
        var v = At(ActId.City, 9000, Phase.Evening, 3, 3000); foreach (int c in new[] { 1200, 0, -5, 1, 10000, 60 }) { v.VisibleCap = c; Run(v, null, 0.5); Is(v.S.Flock >= 9000 && v.Flock.Count >= 1, "cap " + c); }
        // the leash on the last leg holds from both ends, and endless has none
        var z = At(ActId.Crossing, 5000, Phase.Evening); z.S.Flags["x.ship"] = 1; for (int i = 0; i < 900; i++) { z.Tick(DT, new LeadInput { Active = true, X = 880, Y = 12 }); z.Events.Clear(); if (z.Phase != Phase.Evening) break; Is(z.Flock.CenterX < 370, "over the leg"); if (z.Flock.CenterX >= 370) break; }
    }

    static void Garbage()
    {
        string s = At(ActId.Crossing, 5000, Phase.Roost).Save(); string Set(string t, string k, string v) => string.Join("\n", t.Split('\n').Select(l => l.StartsWith(k + "=") ? k + "=" + v : l));
        foreach (var (k, v) in new[] { ("evenings", "2147483647"), ("evenings", "-7"), ("flags", "x.ship:-5,x.stars:-1,act.4:-9"), ("flags", "x.ship:99,x.stars:2147483647"), ("flags", "kept.starling.1:50,home.owl:1,kept.nothing:3"), ("migrations", "-1"), ("migrations", "99"), ("open", "-4"), ("act", "77"), ("seed", "1e300"), ("seed", "-5"), ("flock", "1e9"), ("flock", "0"), ("flock", "12.7"), ("done", "11111"), ("done", "00001"), ("progress", "9,9,9,9,9"), ("progress", "x,NaN"), ("owned", "starling.10:999,white.2:1"), ("leaders", "starling.1,white.1,white.1"), ("rng", "0"), ("ended", "1"), ("endless", "1"), ("seen", "-99999999999"), ("dances", "2147483647"), ("threads", "2147483647"), ("home", "nobody"), ("play", "1e99") })
        { var g = new Game(1) { VisibleCap = 40 }; Is(g.Load(Set(s, k, v)), $"{k}={v} was refused"); Sane(g, $"{k}={v}"); g.OpenRoost(); foreach (var u in Content.Upgrades) g.CostOf(u); for (int e = 0; e < 2; e++) { g.StartEvening(g.S.Act); Run(g, new Pilot(PilotSkill.Careful, 1), 12); g.EndEveningEarly(); Home(g); } Sane(g, $"{k}={v} played"); }
    }

    // Hands off: they lead themselves, the hand takes them back at once, and nothing is made that has to be swept up.
    static void Idle()
    {
        var g = At(ActId.Marsh, 40, Phase.Evening, 4); Run(g, null, 3); Is(!g.Drifting, "gave up on you after three seconds"); Run(g, null, 6); Is(g.Drifting, "nobody led"); g.Tick(DT, new LeadInput { Active = true, X = 30, Y = 6 }); g.Tick(DT, new LeadInput { Active = true, X = 31, Y = 6 }); Is(!g.Drifting, "would not give the flock back"); for (int i = 0; i < 100; i++) g.Tick(DT, new LeadInput { Active = true, X = 31, Y = 6 }); Is(!g.Drifting, "a still hand is still a hand"); for (int i = 0; i < 40; i++) g.Tick(DT, new LeadInput { Active = true, X = 31, Y = 6 }); Is(g.Drifting, "asleep at the pointer"); for (int i = 0; i < 300; i++) { g.Tick(DT, new LeadInput { Active = true, X = 31, Y = 6, Gather = true }); g.Events.Clear(); } Is(!g.Drifting, "let go of a held ball");
        foreach (ActId a in Enum.GetValues(typeof(ActId))) foreach (bool hand in new[] { true, false })
        {
            var al = At(a, 5000, Phase.Evening, 6, 300); al.S.Seed = 1e11; al.S.Murmur = 1e11; al.S.Migrations = 3; al.S.North = 99; for (int k = 0; k < 8; k++) foreach (var u in Content.Upgrades) al.Buy(u.Id); void Go(int n) { for (int i = 0; i < n; i++) { al.Tick(0.05f, hand ? new LeadInput { Active = true, X = 60 + 30 * MathF.Sin(i * 0.05f), Y = 12 + 6 * MathF.Sin(i * 0.11f), Gather = i % 200 > 170 } : default); al.Events.Clear(); } }
            Go(500); long b0 = GC.GetAllocatedBytesForCurrentThread(); Go(900); long used = GC.GetAllocatedBytesForCurrentThread() - b0; Is(used < 4000, $"{a} {(hand ? "flying" : "drifting")}: {used} bytes in 900 ticks");
        }
    }
}
