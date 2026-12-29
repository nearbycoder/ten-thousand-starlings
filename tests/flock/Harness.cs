// Plays scripted pointer paths through the flock and writes raw frames for sheet.py, checks the promises, and times the step.
// run.sh sheets <out> [name...]   |   run.sh test   |   run.sh time
using System; using System.Collections.Generic; using System.Diagnostics; using System.IO; using Starlings.Core;
static class Harness
{
    delegate void Path(float t, FlockSim f, ref LeadInput l);
    sealed class Scene { public string Name; public int N; public float View, T0, T1; public int Shots = 9; public Path P; public float CX = 60, CY = 20; public bool Follow = true; public Action<FlockSim> Init; }
    static float S(float a) => (float)Math.Sin(a); static float C(float a) => (float)Math.Cos(a);
    static readonly (float, float)[] Word = MakeWord();
    static (float, float)[] MakeWord() { // a looping "hi" and a heart, joined
        var p = new List<(float, float)>(); for (int i = 0; i <= 60; i++) { float a = i / 60f * 6.283f; float x = 16 * (float)Math.Pow(Math.Sin(a), 3), y = 13 * C(a) - 5 * C(2 * a) - 2 * C(3 * a) - C(4 * a); p.Add((x * 0.95f, y * 0.95f)); } return p.ToArray(); }
    static List<Scene> Scenes()
    {
        var L = new List<Scene>();
        foreach (int n in new[] { 1, 10, 200, 2000, 10000 })
        {
            float v = n == 1 ? 9 : n == 10 ? 12 : n == 200 ? 24 : n == 2000 ? 40 : 58, r = v * 0.5f, k = n >= 2000 ? 1.35f : 1;
            float cy = v * 0.5f;
            void A(string name, float t0, float t1, Path p, int shots = 9, bool follow = true) => L.Add(new Scene { Name = name + "_" + n, N = n, View = v, T0 = t0, T1 = t1, P = p, Shots = shots, CY = cy, Follow = follow });
            A("still", 1, 12, (float t, FlockSim f, ref LeadInput l) => { l.X = 60; l.Y = cy; });
            A("drift", 2, 13, (float t, FlockSim f, ref LeadInput l) => { l.X = 60 + r * 0.9f * S(t * 0.6f / k); l.Y = cy + r * 0.35f * S(t * 0.9f / k + 1); });
            A("fast", 0.6f, 5, (float t, FlockSim f, ref LeadInput l) => { l.X = 60 + (n >= 2000 ? 34 : 17) * t; l.Y = cy + r * 0.45f * S(t * 1.1f); });
            A("flick", 1.0f, 4.5f, (float t, FlockSim f, ref LeadInput l) => { l.X = t < 1 ? 60 : 60 + v * 0.55f; l.Y = cy + (t < 1 ? 0 : v * 0.18f); if (t > 2.4f) { l.X = 60 - v * 0.2f; l.Y = cy - v * 0.15f; } });
            A("circle", 1, 9, (float t, FlockSim f, ref LeadInput l) => { float a = Math.Min(t, 5.8f) * 6.283f / (n >= 2000 ? 1.9f : 1.5f), q = r * 0.42f; l.X = 60 + q * C(a); l.Y = cy + q * S(a); });
            A("sweep", 1, 8, (float t, FlockSim f, ref LeadInput l) => { l.X = 60 + r * 0.95f * S(t * 6.283f / (n >= 2000 ? 2.2f : 1.7f)); l.Y = cy + r * 0.08f * S(t); });
            A("gather", 0.4f, 7, (float t, FlockSim f, ref LeadInput l) => { l.X = 60 + 0.3f * r * S(t * 0.7f); l.Y = cy; l.Gather = t > 1 && t < 4.6f; });
            A("wave", 1.0f, 2.1f, (float t, FlockSim f, ref LeadInput l) => { l.X = 60 + r * 0.2f * S(t); l.Y = cy; if (t > 1 && t < 1 + 1 / 60f) f.Startle(f.CenterX + f.SpreadX * 0.9f, f.CenterY + f.SpreadY * 0.5f, 1); if (t > 1.1f && t < 1.5f) f.Repel(f.CenterX + f.SpreadX * (1.5f - (t - 1.1f) * 6), f.CenterY + 0.2f * r, 1.2f + v * 0.05f, 1); });
            if (n >= 200) A("land", 0.5f, 14, (float t, FlockSim f, ref LeadInput l) => { l.X = 60; l.Y = cy; f.Settle = t > 1 && t < 12.5f ? 1 : 0; });
            if (n >= 2000) A("draw", 1, 9.5f, (float t, FlockSim f, ref LeadInput l) => { f.Draw = true; float u = Math.Max(0, (t - 0.8f) / 4f) * 60; int i = Math.Min((int)u, 59); var a = Word[i]; var b = Word[Math.Min(i + 1, 60)]; float fr = Math.Min(1, u - i); float q = v / 58f; l.X = 60 + q * (a.Item1 + (b.Item1 - a.Item1) * fr); l.Y = cy + q * (a.Item2 + (b.Item2 - a.Item2) * fr); if (u > 60) { l.X = 60 + (u - 60) * 0.5f; } }, 9, false);
        }
        foreach (var s in L) s.Init = f => { int m = 3000; f.PerchX = new float[m]; f.PerchY = new float[m]; f.PerchZ = new float[m]; for (int i = 0; i < m; i++) { float a = i * 2.39996f, q = (float)Math.Sqrt((i + 0.5f) / m); f.PerchX[i] = 72 + q * C(a) * s.View * 0.2f; f.PerchY[i] = s.View * 0.24f + (float)Math.Round(q * S(a) * 6) / 6 * s.View * 0.17f; } };
        return L;
    }
    static int Main(string[] args)
    {
        string mode = args.Length > 0 ? args[0] : "test"; if (mode == "sheets") return Sheets(args); if (mode == "land") { Landing(); return bad; } if (mode == "time") return Time(); if (mode == "trail") return Trail(args[1]); return Test();
    }
    static int Sheets(string[] a)
    {
        Directory.CreateDirectory(a[1]);
        foreach (var s in Scenes())
        {
            bool want = a.Length < 3; for (int i = 2; i < a.Length; i++) if (s.Name == a[i] || s.Name.StartsWith(a[i] + "_") || s.Name.EndsWith("_" + a[i])) want = true; if (!want) continue;
            var f = new FlockSim(7); s.Init(f); f.SetBounds(-1000, 0.6f, 1000, 200); f.Reset(s.N, s.CX, s.CY); var l = new LeadInput { X = s.CX, Y = s.CY, Active = true };
            if (Environment.GetEnvironmentVariable("KINDS") != null) { f.KindShare[1] = 0.1f; f.KindShare[4] = 0.1f; }
            using var w = new BinaryWriter(File.Create(System.IO.Path.Combine(a[1], s.Name + ".raw"))); w.Write(s.N); w.Write(s.Shots); w.Write(s.View); w.Write(s.CY);
            float t = -3; int shot = 0; var log = new List<string>();
            while (shot < s.Shots)
            {
                l.Gather = false; l.Active = true; s.P(Math.Max(t, 0), f, ref l); f.Step(1 / 60f, l); t += 1 / 60f;
                float at = s.T0 + (s.T1 - s.T0) * shot / (s.Shots - 1); if (t < at) continue; shot++;
                w.Write(t); w.Write(l.X); w.Write(l.Y); w.Write(s.Follow ? (f.CenterX + l.X) / 2 : s.CX); w.Write(f.CenterY); w.Write((int)f.Shape); w.Write(f.ShapeQuality); w.Write(f.Elongation); w.Write(f.Tightness); w.Write(f.MeanSpeed);
                for (int i = 0; i < s.N; i++) { w.Write(f.X[i]); w.Write(f.Y[i]); w.Write(f.Z[i]); w.Write(f.VX[i]); w.Write(f.VY[i]); w.Write(f.VZ[i]); w.Write(f.Bank[i]); w.Write(f.Shade[i]); w.Write(f.Glide[i]); w.Write(f.Wing[i]); }
            }
        }
        return 0;
    }
    // One bird's path against the pointer's, as text for trail.py
    static int Trail(string file)
    {
        using var w = new StreamWriter(file); foreach (var s in Scenes()) { if (s.N != 1) continue; var f = new FlockSim(7); f.Reset(1, s.CX, s.CY); var l = new LeadInput { X = s.CX, Y = s.CY, Active = true }; for (float t = -1; t < 6; t += 1 / 60f) { l.Gather = false; s.P(Math.Max(0, t), f, ref l); f.Step(1 / 60f, l); w.WriteLine($"{s.Name} {t:0.000} {l.X:0.000} {l.Y:0.000} {f.X[0]:0.000} {f.Y[0]:0.000} {f.Z[0]:0.000} {f.Bank[0]:0.000} {f.Glide[0]:0.000} {f.Wing[0]:0.000}"); } }
        return 0;
    }
    static int Time()
    {
        foreach (int n in new[] { 1, 60, 250, 1000, 3000, 6000, 10000 })
        {
            var f = new FlockSim(3); f.Reset(n, 0, 20); var l = new LeadInput { X = 0, Y = 20, Active = true }; for (int i = 0; i < 300; i++) { l.X = 20 * S(i * 0.05f); f.Step(1 / 60f, l); }
            double best = 1e9; int q = 0; for (int c = 0; c < 20; c++) { var w = Stopwatch.StartNew(); for (int i = 0; i < 40; i++, q++) { l.X = 20 * S(q * 0.05f); l.Y = 20 + 8 * C(q * 0.05f); if (q % 60 == 0) f.Startle(0, 20, 1); f.Step(1 / 60f, l); } best = Math.Min(best, w.Elapsed.TotalMilliseconds / 40); } Console.WriteLine($"{n,6} birds  {best:0.000} ms a step (best of 20 runs)");
        }
        return 0;
    }
    static int bad; static void Check(bool ok, string what) { Console.WriteLine((ok ? "  ok    " : "  FAIL  ") + what); if (!ok) bad++; }
    static void Landing()
    {
        foreach (int n in new[] { 1, 8, 200, 10000 }) { var f = new FlockSim(4); f.Reset(n, 40, 20); int m = 1500; f.PerchX = new float[m]; f.PerchY = new float[m]; f.PerchZ = new float[m]; for (int i = 0; i < m; i++) { f.PerchX[i] = 60 + i % 20; f.PerchY[i] = 6 + i % 9; } var l = new LeadInput { X = 40, Y = 20, Active = true }; for (int i = 0; i < 60; i++) f.Step(1 / 60f, l); f.Settle = 1; float t = 0, half = 0; while (f.Landed < n && t < 40) { f.Step(1 / 60f, l); t += 1 / 60f; if (half == 0 && f.Landed >= n / 2) half = t; } Check(f.Landed == n && t < 20, $"{n} landed in {t:0.0} s, half by {half:0.0}"); f.Settle = 0; for (int i = 0; i < 240; i++) f.Step(1 / 60f, l); Check(f.Landed == 0, "and flew again"); }
        foreach (int n in new[] { 1, 40, 10000 }) { var f = new FlockSim(3); f.Reset(n, 180, 25); f.PerchX = new float[400]; f.PerchY = new float[400]; for (int i = 0; i < 400; i++) { f.PerchX[i] = 2 + i % 7; f.PerchY[i] = 4 + i % 11; } var l = new LeadInput { Active = true, X = 4, Y = 9 }; float t = 0; while (f.Landed < n * 0.97f && t < 30) { t += 1 / 60f; f.Settle = Math.Min(1, t / 0.8f); f.Step(1 / 60f, l); } Check(t < f.SettleSeconds + 2.5f, $"{n} home from the far end in {t:0.0} s"); }
    }
    static int Test()
    {
        // same seed, same flight
        ulong Hash(int n, float dt) { var f = new FlockSim(5); f.Reset(n, 0, 10); var l = new LeadInput { Active = true }; ulong h = 14695981039346656037UL; for (int i = 0; i < 300; i++) { l.X = 10 * S(i * dt * 2); l.Y = 10 + 4 * C(i * dt); l.Gather = i % 100 > 70; if (i == 50) f.Startle(0, 10, 1); f.Step(dt, l); } for (int i = 0; i < n; i++) { h = (h ^ (uint)BitConverter.SingleToInt32Bits(f.X[i])) * 1099511628211UL; h = (h ^ (uint)BitConverter.SingleToInt32Bits(f.Y[i])) * 1099511628211UL; } return h; }
        Check(Hash(800, 1 / 60f) == Hash(800, 1 / 60f), "deterministic");
        foreach (float dt in new[] { 1 / 144f, 1 / 60f, 1 / 30f, 0.05f, 0.1f, 0.25f }) foreach (int n in new[] { 1, 30, 900, 10000 })
        {
            var f = new FlockSim(9); f.SetBounds(0, 0.6f, 170, 46); f.Reset(n, 20, 8); var l = new LeadInput { Active = true }; float t = 0, worst = 0, low = 99, fastest = 0, rough = 0; int bads = 0; float pvx = 0;
            while (t < 24) { t += dt; int leg = (int)(t / 3); l.Gather = leg == 3; l.X = leg == 0 ? 20 : leg == 1 ? 20 + 40 * (t - 3) : leg == 2 ? 100 + 9 * C(t * 4) : leg == 3 ? 100 : leg == 4 ? 0 : leg == 5 ? 90 + 20 * S(t * 3) : 165; l.Y = leg == 2 ? 14 + 9 * S(t * 4) : leg == 4 ? -5 : leg == 6 ? 60 : 12; if (leg == 5) f.Repel(90, 12, 4, 1); if (leg == 6) f.Push(150, 30, 20, 20, 30, 40); if ((int)(t * 2) != (int)((t - dt) * 2)) f.Startle(f.CenterX, f.CenterY, 1);
                f.Step(dt, l); for (int i = 0; i < n; i += 1 + n / 200) { float x = f.X[i], y = f.Y[i]; if (float.IsNaN(x + y + f.Z[i] + f.VX[i] + f.Bank[i] + f.Wing[i] + f.Glide[i] + f.Shade[i])) bads++; low = Math.Min(low, y); worst = Math.Max(worst, Math.Max(Math.Abs(f.X[i] - 85) - 85, Math.Max(y - 46, Math.Abs(f.Z[i]) - 14))); fastest = Math.Max(fastest, Math.Abs(f.VX[i])); } if (float.IsNaN(f.Elongation + f.Angle + f.Spin + f.Tightness + f.Field[500])) bads++; rough += Math.Abs(f.VX[0] - pvx) * 0; pvx = f.VX[0]; }
            Check(bads == 0 && low >= 0.59f && worst < 10 && fastest < 90, $"dt {dt:0.000} n {n}: low {low:0.00}, beyond the edge {worst:0.0}, fastest {fastest:0}");
        }
        // shapes answer the hand at every size and step
        foreach (float dt in new[] { 1 / 60f, 0.1f }) foreach (int n in new[] { 1, 10, 200, 2000, 10000 })
        {
            float v = n == 1 ? 9 : n == 10 ? 12 : n == 200 ? 24 : n == 2000 ? 40 : 58, r = v / 2; var got = new Dictionary<string, string>();
            void Run(string name, FlockShape want, Func<float, (float, float, bool)> p, float T) { var f = new FlockSim(2); f.Reset(n, 0, r); var l = new LeadInput { X = 0, Y = r, Active = true }; for (float t = -2; t < 0; t += dt) f.Step(dt, l); float held = 0, first = -1; int flips = 0; var last = f.Shape; for (float t = 0; t < T; t += dt) { var q = p(t); l.X = q.Item1; l.Y = q.Item2; l.Gather = q.Item3; f.Step(dt, l); if (f.Shape == want) { held += dt; if (first < 0) first = t; } if (f.Shape != last) { flips++; last = f.Shape; } } Check(held > (want == FlockShape.Bloom ? 0.8f : T * 0.35f) && flips <= 5, $"dt {dt:0.00} n {n} {name}: held {held:0.0} of {T} s, first at {first:0.0}, changes {flips}"); }
            float per = n >= 2000 ? 1.9f : 1.5f, fast = n >= 2000 ? 30 : 15;
            Run("still is loose", FlockShape.Loose, t => (0, r, false), 5); Run("ball", FlockShape.Ball, t => (0, r, true), 4); Run("ribbon", FlockShape.Ribbon, t => (fast * t, r, false), 5);
            Run("spiral", FlockShape.Spiral, t => (r * 0.42f * C(t * 6.283f / per), r + r * 0.42f * S(t * 6.283f / per), false), 7);
            Run("bloom", FlockShape.Bloom, t => { float u = Math.Min(t, 4.5f); return (r * 0.42f * C(u * 6.283f / per), r + r * 0.42f * S(u * 6.283f / per), false); }, 8); Run("sheet", FlockShape.Sheet, t => (r * 0.95f * S(t * 6.283f / (n >= 2000 ? 2.2f : 1.7f)), r, false), 7);
        }
        { var f = new FlockSim(4); f.Reset(2000, 50, 20); var l = new LeadInput { X = 50, Y = 20, Active = true }; for (int i = 0; i < 200; i++) f.Step(1 / 60f, l); int c = 0; float x = f.CenterX + 2, y = f.CenterY; for (int i = 0; i < f.Count; i++) { float dx = f.X[i] - x, dy = f.Y[i] - y; if (dx * dx + dy * dy < 9) c++; } int g = f.CountInside(x, y, 3); Check(Math.Abs(c - g) < 0.12f * c + 4, $"CountInside {g} against {c}"); Check(f.ShareInBox(f.CenterX - 60, 0, f.CenterX + 60, 60) > 0.97f, "ShareInBox everything " + f.ShareInBox(f.CenterX - 60, 0, f.CenterX + 60, 60)); Check(f.Density(f.CenterX, f.CenterY) > 0.2f && f.Density(500, 5) == 0, "Density " + f.Density(f.CenterX, f.CenterY));
          f.KindShare[1] = 0.2f; f.KindShare[12] = 0.0001f; for (int i = 0; i < 400; i++) f.Step(1 / 60f, l); int a = 0, b = 0; for (int i = 0; i < f.Count; i++) { if (f.Kind[i] == 1) a++; if (f.Kind[i] == 12) b++; } Check(a == 400 && b == 1, $"kinds: {a} waxwings, {b} white"); }
        Landing();
        // no jitter: from one frame to the next a bird's velocity changes smoothly
        foreach (int n in new[] { 1, 10, 200, 2000, 10000 }) { var f = new FlockSim(6); f.Reset(n, 0, 20); var l = new LeadInput { Active = true, X = 0, Y = 20 }; double jerk = 0, acc = 0; int c = 0; var a = new float[n]; var b = new float[n]; for (int i = 0; i < 420; i++) { float t = i / 60f; l.X = 9 * S(t * 1.3f); l.Y = 20 + 4 * S(t * 0.9f); f.Step(1 / 60f, l); for (int k = 0; k < n; k++) { if (i > 180) { double e = Math.Abs(f.VX[k] - 2 * a[k] + b[k]); jerk += e; acc += Math.Abs(f.VX[k] - a[k]); c++; } b[k] = a[k]; a[k] = f.VX[k]; } } Check(jerk / c < 0.12, $"smooth with {n}: velocity change {acc / c:0.000} a frame, uneven by {jerk / c:0.0000}"); }
        { var f = new FlockSim(3); f.Reset(50, 30, 10); f.Settle = 1; var l = new LeadInput(); float t = 0; while (f.Landed < 50 && t < 30) { f.Step(1 / 60f, l); t += 1 / 60f; } Check(f.Landed == 50, $"lands with no perches given, {t:0.0} s"); }
        { var f = new FlockSim(1); f.SetCount(5, 0, 5); f.Add(3, 5, 1, 0, BirdKind.Goose); var l = new LeadInput { Active = true, X = 0, Y = 5 }; for (int i = 0; i < 100; i++) f.Step(1 / 60f, l); Check(f.Count == 6 && f.Kind[5] == (byte)BirdKind.Goose, "a goose stays a goose"); f.SetCount(3, 0, 0); f.Step(0.02f, l); f.SetCount(0, 0, 0); f.Step(0.02f, l); f.SetCount(10000, 0, 9); f.Step(0.02f, l); Check(f.Count == 10000, "from nobody to everybody"); }
        Console.WriteLine(bad == 0 ? "flock: all good" : $"flock: {bad} FAILED"); return bad == 0 ? 0 : 1;
    }
}
