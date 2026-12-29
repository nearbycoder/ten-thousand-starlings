using System; using System.Collections.Generic; using System.Diagnostics; using System.Linq; using System.Text; using System.Threading.Tasks; using Starlings.Core;
static class Bot
{
    const float DT = 0.1f; static bool live; static readonly Stopwatch clock = Stopwatch.StartNew();
    sealed class Journal { public string Live; readonly StringBuilder b = new StringBuilder(); public void AppendLine(string s) { b.AppendLine(s); if (Live != null) System.IO.File.AppendAllText(Live, s + "\n"); } public override string ToString() => b.ToString(); }   // -v also writes each line to <player>.log as it happens (LOGS=folder)
    sealed class Report { public string Name; public Journal Log = new Journal(); public List<string> Fails = new List<string>(); public double Hours, WorstGap; public string GapAt = ""; public bool Ended; public double End; public int Lines; }
    static bool Bad(double v) => double.IsNaN(v) || double.IsInfinity(v);
    static string Hm(double s) => $"{(int)(s / 3600)}:{(int)(s / 60) % 60:00}:{(int)s % 60:00}";

    static Report Play(PilotSkill skill, ulong seed, double maxHours, bool verbose)
    {
        var r = new Report { Name = skill + "/" + seed }; var logs = Environment.GetEnvironmentVariable("LOGS"); if (verbose && !string.IsNullOrEmpty(logs)) { r.Log.Live = System.IO.Path.Combine(logs, $"{skill}-{seed}.log"); System.IO.File.Delete(r.Log.Live); } float DT = skill == PilotSkill.Idle ? 0.2f : 0.1f; var g = new Game(seed) { VisibleCap = 60 }; var p = new Pilot(skill, seed) { RoostSeconds = skill == PilotSkill.Careful ? 28 : 34 }; double t = 0, news = 0, firstJoin = -1, firstBuy = -1; var n = new Dictionary<EventKind, int>(); int evenings = 0; double lastSave = 0; string evLog = ""; double[] opened = new double[5]; int buys = 0; double f0 = 1; var src = new Dictionary<string, double>(); double affordable = -1, stormP = 0; double gs0 = 0, gs1 = 0, gm0 = 0, gm1 = 0; var picks = new List<int>(); int dry = 0, dryMax = 0; string dryAt = "";
        // what is within reach: affordable now, or after two more evenings like the last ones
        void Choices() { int c = 0; foreach (var u in Content.Upgrades) { if (!g.Unlocked(u) || g.Level(u.Id) >= u.Max) continue; double have = g.Wallet(u.Pay), inc = u.Pay == Currency.Seed ? Math.Max(gs0, gs1) : u.Pay == Currency.Murmur ? Math.Max(gm0, gm1) : 0; if (g.CanBuy(u) || g.CostOf(u) - have <= 2 * inc) c++; } picks.Add(c); if (c < 2) { dry++; if (dry > dryMax) { dryMax = dry; dryAt = $"{Hm(t)} {g.S.Act} flock {g.S.Flock}"; } } else dry = 0; }
        void News(string why) { double gap = t - news; if (gap > r.WorstGap) { r.WorstGap = gap; r.GapAt = $"{Hm(t)} act {g.S.Act} flock {g.S.Flock} before {why}"; } news = t; }
        g.StartEvening(ActId.Marsh); double peak = 1, beat = 1800;
        try
        {
            while (t < maxHours * 3600)
            {
                LeadInput l = default; if (g.Phase == Phase.Evening || g.Phase == Phase.Ending) l = p.Fly(g, DT);
                if (g.Phase == Phase.Roost) { if (g.CanStartEnding) { g.StartEnding(); News("ending"); } else if (p.Shop(g, 0.25f)) { Choices();  f0 = g.S.Flock; src.Clear(); g.StartEvening(g.S.Act); } }
                { float dt = g.Phase == Phase.Roost ? 0.25f : DT; g.Tick(dt, l); t += dt; }
                if (affordable < 0 && g.S.Seed >= g.CostOf(Content.Find("starling.1"))) affordable = t;
                for (int i = 0; i < g.Events.Count; i++)
                {
                    var e = g.Events[i]; n.TryGetValue(e.Kind, out int c); n[e.Kind] = c + 1; if (Bad(e.Value) || Bad(e.X) || Bad(e.Y)) { r.Fails.Add("bad number in " + e); return r; }
                    switch (e.Kind)
                    {
                        case EventKind.BirdsJoined: src.TryGetValue(g.LastJoin, out double jj); src[g.LastJoin] = jj + e.Value; if (firstJoin < 0) firstJoin = t; if (g.S.Flock > peak * 1.12) { peak = g.S.Flock; News("growth"); } break;
                        case EventKind.UpgradeBought: buys++; if (firstBuy < 0) firstBuy = t; News("buy " + e.Text); break; case EventKind.Milestone: case EventKind.StarLit: case EventKind.ShipRest: case EventKind.StormTurned: News(e.Kind.ToString()); break;
                        case EventKind.GoalDone: r.Log.AppendLine($"  {Hm(t)} WONDER {(ActId)e.A} flock {g.S.Flock} evening {g.S.Evenings}"); News("wonder"); break; case EventKind.ActOpened: opened[e.A] = t; News("act"); break;
                        case EventKind.GoalProgress: if (e.A != 2 || e.Value > stormP + 0.05) { if (e.A == 2) stormP = e.Value; News("progress"); } break; case EventKind.MigrationDone: r.Log.AppendLine($"  {Hm(t)} MIGRATION {g.S.Migrations} led by {g.S.HomeLeader}, north {g.S.North}, flock {g.S.Flock}"); peak = g.S.Flock; News("migration"); break;
                        case EventKind.EveningEnded: evenings++; gs1 = gs0; gm1 = gm0; gs0 = g.EveningSeed; gm0 = g.EveningMurmur; if (verbose && (skill != PilotSkill.Idle || evenings % 8 == 0)) r.Log.AppendLine($"  {Hm(t)} {g.S.Act,-8} {g.EveningT,4:0}s flock {f0,5} > {g.S.Flock,5}  seed +{g.EveningSeed,8:0} ({g.S.Seed,8:0})  murmur +{g.EveningMurmur,6:0.0} ({g.S.Murmur,7:0.0})  goal {g.Goal01:0.00} owned {g.S.Owned.Values.Sum()} joins {string.Join(",", src.OrderByDescending(k => k.Value).Take(6).Select(k => k.Key + ":" + (int)k.Value))}"); break;
                        case EventKind.EndingLanded: r.Ended = true; r.End = t; if (g.S.Flock != 10000) r.Fails.Add("ending flock is " + g.S.Flock); break;
                    }
                }
                g.Events.Clear(); if (Bad(g.S.Flock) || Bad(g.S.Seed) || Bad(g.S.Murmur) || g.S.Flock < 1 || g.S.Flock > 10000 || Bad(g.Flock.CenterX) || Bad(g.Tension) || Bad(g.Goal01)) { r.Fails.Add($"bad state at {Hm(t)}: flock {g.S.Flock} seed {g.S.Seed} x {g.Flock.CenterX}"); return r; }
                if (g.Things.Count > 160) { r.Fails.Add("too many things: " + g.Things.Count); return r; }
                if (t - lastSave > 1200 && g.Phase == Phase.Roost) { lastSave = t; string s = g.Save(); var h = new Game(5) { VisibleCap = 100 }; if (!h.Load(s) || h.LoadMended) r.Fails.Add("save did not load at " + Hm(t)); else if (h.Save() != s) r.Fails.Add("save round trip differs at " + Hm(t)); h = new Game(6); if (!h.Load(g.Export()) || h.Save() != s) r.Fails.Add("export round trip differs"); }
                if (g.Phase == Phase.Credits) break; if (live && t > beat) { beat += 1800; Console.WriteLine($"   .. {r.Name} {Hm(t)} {g.S.Act} flock {g.S.Flock} after {clock.Elapsed.TotalSeconds:0}s"); }
            }
            if (r.Ended) { g.StartEndless(); if (g.Phase != Phase.Roost || !g.S.Endless) r.Fails.Add("endless did not open"); g.StartEvening(ActId.City); for (int i = 0; i < 1500; i++) { g.Tick(DT, p.Fly(g, DT)); g.Events.Clear(); } if (g.S.Flock != 10000) r.Fails.Add("endless flock " + g.S.Flock); }
        }
        catch (Exception e) { r.Fails.Add($"exception at {Hm(t)} {g.S.Act} {g.Phase}: {e}"); }
        r.Hours = t / 3600; r.Lines = g.LinesSeen; var s2 = g.S;
        r.Log.AppendLine($"  first join {firstJoin:0.0}s, first roost affordable {affordable:0}s, first buy {firstBuy:0}s, acts at {string.Join(" ", opened.Skip(1).Select(Hm))}, end {(r.Ended ? Hm(r.End) : "none")}, evenings {s2.Evenings}, buys {buys}, dances {s2.FalconDances}, threads {s2.Threads}, lamps {s2.LampsOut}, lines {r.Lines}/{Game.LinesTotal}");
        r.Log.AppendLine($"  within reach at the tree: {string.Join("", picks.Select(c => c > 9 ? "+" : c.ToString()))}  fewer than two: {picks.Count(c => c < 2)} of {picks.Count}, longest run {dryMax} at {dryAt}"); r.Log.AppendLine($"  worst gap {r.WorstGap:0}s at {r.GapAt}"); r.Log.AppendLine("  events " + string.Join(" ", n.OrderByDescending(k => k.Value).Select(k => k.Key + ":" + k.Value)));
        if (skill != PilotSkill.Idle)
        {
            if (!r.Ended) r.Fails.Add($"no ending in {maxHours} h (act {s2.Act}, flock {s2.Flock})"); if (r.WorstGap > 240) r.Fails.Add($"{r.WorstGap:0}s with nothing new, {r.GapAt}"); if (firstJoin > 5 || firstJoin < 0) r.Fails.Add("first bird took " + firstJoin); if (affordable > 60) r.Fails.Add("first roost affordable at " + affordable); if (opened[1] > 900) r.Fails.Add("first act turn at " + Hm(opened[1]));
            double lo = skill == PilotSkill.Careful ? 2.75 : 2.75, hi = skill == PilotSkill.Careful ? 5.2 : 7; if (r.Ended && (r.End / 3600 < lo || r.End / 3600 > hi)) r.Fails.Add($"length {r.End / 3600:0.00} h, wanted {lo} to {hi}");
        }
        else if (!r.Ended) r.Fails.Add($"the idle player never gets there: {maxHours} h, act {s2.Act}, flock {s2.Flock}, {g.GoalLine}");
        return r;
    }

    static List<string> Saves()
    {
        var f = new List<string>(); void Is(bool ok, string what) { if (!ok) f.Add("save: " + what); } var g = new Game(3) { VisibleCap = 100 }; g.DebugSet(ActId.City, 4321, 0.4f, Phase.Evening); var p = new Pilot(PilotSkill.Careful, 3); for (int i = 0; i < 900; i++) g.Tick(DT, p.Fly(g, DT)); g.EndEveningEarly(); for (int i = 0; i < 200; i++) g.Tick(DT, default); Is(g.Phase == Phase.Roost, "settled"); Is(g.S.Echoes.Count == 1, "echo recorded");
        g.S.LastSeenUnix = 1798500000; string s = g.Save(); var h = new Game(1); Is(h.Load(s) && h.S.Flock == g.S.Flock && h.S.Echoes[0].Path.Count == g.S.Echoes[0].Path.Count && h.S.LastSeenUnix == 1798500000, "round trip"); Is(h.Save() == s, "stable text"); Is(h.Load(g.Export()), "export"); Is(h.Load("  " + g.Export().Insert(80, "\n") + "\n"), "wrapped export");
        foreach (var junk in new[] { null, "", "hello", "TTS 2", "TTS 2\nflock=NaN\n", "{\"a\":1}", new string('A', 4000), "TTS 9999999999999\nflock=", "#", "TTS 2\n=\n==\n#" }) { var q = new Game(1); Is(!q.Load(junk) && q.S.Flock == 1 && q.Phase == Phase.Title, "junk accepted: " + junk); q.Tick(0.1f, default); }
        var rnd = new Random(4); int kept = 0; for (int i = 0; i < 1500; i++) { var c = s.ToCharArray(); int k = 1 + rnd.Next(12); for (int j = 0; j < k; j++) c[rnd.Next(i % 2 == 0 ? Math.Min(600, c.Length) : c.Length)] = (char)rnd.Next(32, 127); string d = new string(c); if (i % 5 == 0) d = d.Substring(0, rnd.Next(d.Length)); var q = new Game(1) { VisibleCap = 20 }; if (q.Load(d)) { kept++; Is(q.LoadMended || d == s, "damage not noticed"); } var z = q.S; Is(z.Flock >= 1 && z.Flock <= 10000 && !Bad(z.Seed) && (int)z.Act < z.ActsOpen && z.Echoes.All(e => !Bad(e.Seed)), "damaged state out of range"); if (i % 25 == 0) { q.OpenRoost(); q.StartEvening(z.Act); for (int m = 0; m < 30; m++) q.Tick(DT, default); } }
        Is(kept > 700, "mends most damage: " + kept);
        Is(h.Load("TTS 1\nbirds=250\nfood=812.5\nbeauty=33\nacts=2\nact=1\nevenings=9\nroosts=starling.1:2,swallow.1:1,ghost.9:1\nleaders=swallow.1\ndone=10000\n#0") && h.S.Flock == 250 && h.S.Seed == 812.5 && h.S.ActsOpen == 2 && h.Level("starling.1") == 2 && h.IsLeading("swallow.1") && h.Level("ghost.9") == 0, "version 1 migrates");
        Is(h.Load(s.Replace("TTS 2\n", "TTS 7\nfuture=yes\n")) && h.S.Flock == g.S.Flock, "a newer version still opens");
        // money: refunds are free and full, an either/or swaps, leaders fit their slots
        var u = new Game(2); u.DebugSet(ActId.Coast, 1000, 0.2f, Phase.Roost); u.S.Owned.Clear(); u.S.Leaders.Clear(); u.S.Seed = 1e6; u.S.Murmur = 1e5; int got = 0; for (int k = 0; k < 6; k++) foreach (var d in Content.Upgrades) if (u.Buy(d.Id)) got++; Is(got > 30, "can buy the tree: " + got); Is(u.S.Leaders.Count <= u.LeaderSlots, "slots"); foreach (var d in Content.Upgrades) u.Refund(d.Id); Is(Math.Abs(u.S.Seed - 1e6) < 1e-6 && Math.Abs(u.S.Murmur - 1e5) < 1e-6 && u.S.Owned.Count == 0, $"refunds: {u.S.Seed} {u.S.Murmur} {u.S.Owned.Count}");
        foreach (ActId a in Enum.GetValues(typeof(ActId))) foreach (Phase ph in Enum.GetValues(typeof(Phase))) foreach (double n in new[] { 1, 40, 10000.0 }) { var q = new Game(9) { VisibleCap = 120 }; q.DebugSet(a, n, 0.5f, ph); Is(q.Phase == ph, $"DebugSet {a} {ph} gives {q.Phase}"); for (int i = 0; i < 40; i++) q.Tick(DT, default); q.DebugFalcon(); q.Tick(float.NaN, default); q.Tick(5, new LeadInput { Active = true, X = float.NaN }); }
        Is(Content.Upgrades.Count >= 48 && Content.Upgrades.Count(d => d.ChangesVerb) >= 14, "upgrade count"); foreach (var d in Content.Upgrades) foreach (var q in d.Needs) Is(Content.Find(q) != null, d.Id + " needs " + q); foreach (var l in Content.Lines) Is(!l.Text.Contains('\u2014'), "dash in: " + l.Text);
        // no garbage while flying
        var al = new Game(4) { VisibleCap = 400 }; al.DebugSet(ActId.City, 5000, 0.4f, Phase.Evening); var ap = new Pilot(PilotSkill.Careful, 9); for (int i = 0; i < 400; i++) { al.Tick(0.05f, ap.Fly(al, 0.05f)); al.Events.Clear(); } long b0 = GC.GetAllocatedBytesForCurrentThread(); for (int i = 0; i < 600; i++) { var li = new LeadInput { Active = true, X = 60 + 30 * MathF.Sin(i * 0.03f), Y = 12 + 6 * MathF.Sin(i * 0.05f) }; al.Tick(0.05f, li); al.Events.Clear(); } long used = GC.GetAllocatedBytesForCurrentThread() - b0; Is(used < 40000, "Tick allocates " + used / 600 + " bytes a frame"); Console.WriteLine($"saves: {kept}/1500 damaged saves mended, {used} bytes in 600 ticks");
        return f;
    }

    // The number is the same on every machine, but how many birds are really there is not. Does an evening pay the same with 60 on screen as with ten thousand?
    static void Scale(string[] a)
    {
        int[] caps = a.Contains("full") ? new[] { 60, 100, 300, 1200, 3000, 10000 } : new[] { 40, 60, 100, 300, 1200 };
        foreach (var (act, flock) in new[] { (ActId.Marsh, 60.0), (ActId.Town, 500), (ActId.Coast, 1800), (ActId.City, 4500), (ActId.Crossing, 7000) }) foreach (int cap in caps)
        {
            if (cap > flock && cap > 60) continue; double b = 0, s = 0, m = 0, sec = 0; int threads = 0, lamps = 0, dances = 0; var w = Stopwatch.StartNew(); long ticks = 0;
            for (ulong k = 1; k <= 2; k++) { var g = new Game(k) { VisibleCap = cap }; g.DebugSet(act, flock, 0.1f, Phase.Roost); g.StartEvening(act); var p = new Pilot(PilotSkill.Careful, k); while (g.Phase == Phase.Evening && g.EveningT < 130) { g.Tick(DT, p.Fly(g, DT)); g.Events.Clear(); ticks++; } b += g.EveningBirds; s += g.EveningSeed; m += g.EveningMurmur; sec += g.EveningT; threads += g.S.Threads; lamps += g.S.LampsOut; dances += g.S.FalconDances; }
            Console.WriteLine($"{act,-9} {flock,5} birds, {cap,5} drawn: per minute {b * 60 / sec,7:0.0} birds {s * 60 / sec,10:0} seed {m * 60 / sec,8:0.0} murmur   threads {threads} lamps {lamps} dances {dances}   {w.Elapsed.TotalMilliseconds * 1000 / ticks:0} us a tick");
        }
    }

    static int Main(string[] a)
    {
        if (a.Contains("scale")) { Scale(a); return 0; }
        var sw = Stopwatch.StartNew(); live = a.Contains("-v") || a.Contains("live"); bool v = a.Contains("-v"); ulong seed = 1; foreach (var x in a) if (ulong.TryParse(x, out var q)) seed = q; bool quick = a.Contains("quick");
        bool play = a.Contains("play"); foreach (var x in a) if (x.StartsWith("only=")) { Attack.Only = x.Substring(5); quick = true; } var saves = Task.Run(() => play || Attack.Only != null ? new List<string>() : Saves()); var hostile = Task.Run(() => play ? new List<string>() : Attack.All()); if (quick) { int no = 0; foreach (var f in saves.Result.Concat(hostile.Result).Distinct().Take(60)) { no++; Console.WriteLine("FAIL " + f); } Console.WriteLine($"{(no == 0 ? "PASS" : no + " FAILURES")} in {sw.Elapsed.TotalSeconds:0}s"); return no == 0 ? 0 : 1; }
        var jobs = new List<Task<Report>> { Task.Run(() => Play(PilotSkill.Careful, seed, 6, v)), Task.Run(() => Play(PilotSkill.Sloppy, seed + 10, 8, v)), Task.Run(() => Play(PilotSkill.Idle, seed + 20, 24, v)) }; if (a.Contains("many")) for (ulong i = 1; i < 4; i++) { ulong k = seed + i; jobs.Add(Task.Run(() => Play(PilotSkill.Careful, k, 6, false))); jobs.Add(Task.Run(() => Play(PilotSkill.Sloppy, k + 10, 8, false))); }
         int bad = 0; while (jobs.Count > 0) { int k = Task.WaitAny(jobs.ToArray()); var r = jobs[k].Result; jobs.RemoveAt(k); Console.WriteLine($"== {r.Name}: {(r.Ended ? "ended at " + Hm(r.End) : "played " + Hm(r.Hours * 3600))}"); Console.Write(r.Log); foreach (var f in r.Fails) { bad++; Console.WriteLine("  FAIL " + f); } }
        List<string> sf; try { sf = saves.Result.Concat(hostile.Result).ToList(); } catch (Exception e) { sf = new List<string> { e.ToString() }; } foreach (var f in sf.Distinct().Take(60)) { bad++; Console.WriteLine("FAIL " + f); }
        Console.WriteLine($"{(bad == 0 ? "PASS" : bad + " FAILURES")} in {sw.Elapsed.TotalSeconds:0}s"); return bad == 0 ? 0 : 1;
    }
}
