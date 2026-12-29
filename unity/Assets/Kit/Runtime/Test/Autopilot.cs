using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using Unity.Profiling;
using UnityEngine;

namespace Kit.Test
{
    /// <summary>
    /// Plays the real game from a small script and reports what happened. Off unless asked for:
    ///   desktop   -test "until ready; click 0.5 0.6; wait 2; shot start; quit"   or -test @steps.txt   with -testout folder, -testlimit seconds
    ///   web       ?test=... in the address, or window.__kitTest.run("...") in the console
    /// The game adds its own words once, at start:  Autopilot.Watch("coins", () => run.Coins);  Autopilot.Step("buy", a => { shop.Buy(a[0]); });
    /// Every command is in docs/tests.md. Costs nothing when it is off.
    /// </summary>
    public sealed class Autopilot : MonoBehaviour
    {
        // ---- what a game may add -------------------------------------------------------------------
        static readonly Dictionary<string, Func<object>> watches = new(); static readonly Dictionary<string, Func<string[], IEnumerator>> steps = new();
        /// <summary>A value the script can print and wait for: until coins>=100, expect act==2, until ready.</summary>
        public static void Watch(string name, Func<object> read) => watches[name] = read;
        /// <summary>A named step that takes effect at once.</summary>
        public static void Step(string name, Action<string[]> run) => steps[name] = a => Once(run, a);
        /// <summary>A named step that takes time (yield return null for a frame; other IEnumerators may be yielded too).</summary>
        public static void Step(string name, Func<string[], IEnumerator> run) => steps[name] = run;
        /// <summary>"speed 20". Default sets Time.timeScale. Point it at your RulesClock instead: Autopilot.OnSpeed = n => clock.Speed = n;</summary>
        public static Action<float> OnSpeed = n => Time.timeScale = Mathf.Clamp(n, 0, 100);
        /// <summary>"skip 2h": moves the rules on by that many seconds in one go. The game must set it.</summary>
        public static Action<double> OnSkip;
        /// <summary>Error texts that do not count.</summary>
        public static readonly List<string> Ignore = new();
        /// <summary>True while a script runs. Use it to skip a first-run consent or a random event, never to change the rules.</summary>
        public static bool On => me != null && me.busy;
        public static bool Recording => me != null && me.rec != null;
        /// <summary>Raised with the exit code when a script ends. The editor uses it.</summary>
        public static event Action<int> Finished;
        public static string OutDir = "";

        // ---- start ---------------------------------------------------------------------------------
        static Autopilot me; static bool quiet; static float loud = 1; bool busy, stay; int failed; readonly List<string> fails = new(), shots = new(), firstErrors = new(); int errors, exceptions, warnings; float limit = 1800; double clock, started;
        readonly List<float> frames = new(1 << 16); readonly List<string> memory = new(); float nextMemory; ProfilerRecorder used, gc, system; Recorder rec; internal Pointers hands;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            quiet = Array.IndexOf(Environment.GetCommandLineArgs(), "-silent") >= 0; if (quiet) { loud = AudioListener.volume; AudioListener.volume = 0; }
            string s = Arg("-test") ?? FromAddress(); if (!string.IsNullOrEmpty(s)) { Run(s); return; }
#if UNITY_WEBGL && !UNITY_EDITOR
            Make();      // only listens for window.__kitTest.run(...)
#endif
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Clear() { me = null; }
        static Autopilot Make() { if (me) return me; var g = new GameObject("Autopilot") { hideFlags = HideFlags.DontSave }; DontDestroyOnLoad(g); return me = g.AddComponent<Autopilot>(); }
        public static string Arg(string n, string d = null) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : d; }
        static string FromAddress()
        {
            string u = Application.absoluteURL; int q = string.IsNullOrEmpty(u) ? -1 : u.IndexOf('?'); if (q < 0) return null;
            foreach (var p in u.Substring(q + 1).Split('#')[0].Split('&')) if (p.StartsWith("test=")) return Uri.UnescapeDataString(p.Substring(5).Replace('+', ' ')); return null;
        }
        /// <summary>Starts a script from code (the editor's captures do). One at a time.</summary>
        public static void Run(string script)
        {
            var m = Make(); if (m.busy) { Say("busy", "a script is already running"); return; }
            if (script.StartsWith("@")) script = File.ReadAllText(script.Substring(1)); OutDir = Arg("-testout", string.IsNullOrEmpty(OutDir) ? Path.Combine(Application.persistentDataPath, "test") : OutDir);
            if (float.TryParse(Arg("-testlimit", ""), NumberStyles.Float, CultureInfo.InvariantCulture, out var l)) m.limit = l; m.Begin(script);
        }
        void Begin(string script)
        {
            busy = true; stay = false; started = Time.realtimeSinceStartupAsDouble; Application.runInBackground = true; Application.logMessageReceivedThreaded += Heard; hands ??= new Pointers();
            used = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "Total Used Memory"); gc = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "GC Used Memory"); system = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "System Used Memory");
            Say("start", $"{Application.productName} {Application.version} {Application.platform} {SystemInfo.graphicsDeviceType} {SystemInfo.graphicsDeviceName} {Screen.width}x{Screen.height}"); StartCoroutine(Drive(script));
        }
        static void Say(string kind, string text) => Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, null, "{0}", $"TEST {kind} {text}");
        void Heard(string text, string trace, LogType t)
        {
            if (t == LogType.Log) return; lock (firstErrors)
            {
                if (t == LogType.Warning) { warnings++; return; } foreach (var i in Ignore) if (text.Contains(i)) return; if (t == LogType.Exception) exceptions++; else errors++;
                string s = text + (string.IsNullOrEmpty(trace) ? "" : " @ " + string.Join(" < ", trace.Split('\n').Where(x => x.Length > 0).Take(4))); if (firstErrors.Count < 40 && !firstErrors.Contains(s)) firstErrors.Add(s);
            }
        }

        // ---- frames --------------------------------------------------------------------------------
        void Update()
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            if (Time.frameCount > 3 && !told) { told = true; KitTestReady(); } if (told && !busy) { var s = KitTestPoll(); if (!string.IsNullOrEmpty(s)) Run(s); }
#endif
            if (quiet && rec == null) AudioListener.volume = 0;      // -silent, for a Mac: the mixer runs at the right speed, nobody hears it. A film takes its sound from the mixer, so not then
            else if (quiet) AudioListener.volume = loud;
            if (!busy) return; float dt = rec != null ? Time.captureDeltaTime : Time.unscaledDeltaTime; clock += dt; if (rec == null && frames.Count < 2000000) frames.Add(Time.unscaledDeltaTime * 1000);
            if (Time.realtimeSinceStartup >= nextMemory) { nextMemory = Time.realtimeSinceStartup + 5; if (memory.Count < 2000) memory.Add(MemoryNow()); }
        }
#if UNITY_WEBGL && !UNITY_EDITOR
        bool told; [System.Runtime.InteropServices.DllImport("__Internal")] static extern void KitTestReady(); [System.Runtime.InteropServices.DllImport("__Internal")] static extern string KitTestPoll();
#endif
        string MemoryNow()
        {
            long rss = 0; try { if (Application.platform == RuntimePlatform.LinuxPlayer || Application.platform == RuntimePlatform.LinuxEditor) rss = long.Parse(File.ReadAllText("/proc/self/statm").Split(' ')[1]) * 4096; else if (Application.platform == RuntimePlatform.OSXPlayer || Application.platform == RuntimePlatform.OSXEditor) { using var me = System.Diagnostics.Process.GetCurrentProcess(); rss = me.WorkingSet64; } } catch { }
            string M(long b) => (b / 1048576.0).ToString("0.0", CultureInfo.InvariantCulture); return $"{{\"t\":{N(Time.realtimeSinceStartupAsDouble - started)},\"usedMB\":{M(used.LastValue)},\"gcMB\":{M(gc.Valid && gc.LastValue > 0 ? gc.LastValue : GC.GetTotalMemory(false))},\"systemMB\":{M(system.LastValue)},\"rssMB\":{M(rss)}}}";
        }

        // ---- the script ----------------------------------------------------------------------------
        static IEnumerator Once(Action<string[]> f, string[] a) { f(a); yield return null; }
        class Stop : Exception { public Stop(string m) : base(m) { } }
        IEnumerator Drive(string script)
        {
            // The stack is walked by hand so that an exception in a step is a line in the report and not a silent stop.
            var stack = new Stack<IEnumerator>(); stack.Push(Block(script)); yield return null;
            while (stack.Count > 0)
            {
                if (Time.realtimeSinceStartupAsDouble - started > limit) { Fail($"stopped after {limit} s"); break; }
                object y = null; bool more; try { more = stack.Peek().MoveNext(); if (more) y = stack.Peek().Current; } catch (Exception e) { if (e is not Stop) Debug.LogException(e); Fail(e.Message); break; }
                if (!more) { stack.Pop(); continue; } if (y is IEnumerator inner) { stack.Push(inner); continue; } yield return y;
            }
            hands.Release(); if (rec != null) { rec.Finish(); rec = null; } int code = failed + errors + exceptions > 0 ? 1 : 0; Report(code); Application.logMessageReceivedThreaded -= Heard; used.Dispose(); gc.Dispose(); system.Dispose(); busy = false; Say("done", code == 0 ? "ok" : $"failed {failed} errors {errors} exceptions {exceptions}");
            yield return null; Finished?.Invoke(code); if (!stay && Application.platform != RuntimePlatform.WebGLPlayer && !Application.isEditor) Application.Quit(code);
        }
        void Fail(string why) { failed++; fails.Add(why); Say("FAIL", why); }

        /// <summary>Commands end with ; or a new line. # starts a remark. { } hold the body of repeat.</summary>
        static List<string> Split(string s)
        {
            var o = new List<string>(); var b = new StringBuilder(); int deep = 0; bool quote = false, remark = false;
            foreach (char c in s) { if (remark) { if (c != '\n') continue; remark = false; } if (c == '"') quote = !quote; if (!quote) { if (c == '#' && (b.Length == 0 || (b[^1] == ' ' && deep == 0 && b.ToString().Trim().Length == 0))) { remark = true; continue; } if (c == '{') deep++; if (c == '}') deep--; if (deep == 0 && (c == ';' || c == '\n')) { if (b.ToString().Trim().Length > 0) o.Add(b.ToString().Trim()); b.Clear(); continue; } } b.Append(c); }
            if (b.ToString().Trim().Length > 0) o.Add(b.ToString().Trim()); return o;
        }
        static string[] Words(string s) { var o = new List<string>(); var b = new StringBuilder(); bool q = false, any = false; foreach (char c in s) { if (c == '"') { q = !q; any = true; continue; } if (char.IsWhiteSpace(c) && !q) { if (b.Length > 0 || any) o.Add(b.ToString()); b.Clear(); any = false; } else b.Append(c); } if (b.Length > 0 || any) o.Add(b.ToString()); return o.ToArray(); }
        IEnumerator Block(string s) { foreach (var line in Split(s)) { if (quitting) yield break; yield return Do(line); } }
        bool quitting;
        IEnumerator Do(string line)
        {
            string body = null; int k = line.IndexOf('{'); if (k >= 0 && line.EndsWith("}")) { body = line.Substring(k + 1, line.Length - k - 2); line = line.Substring(0, k); }
            var w = Words(line); if (w.Length == 0) yield break; var a = w.Skip(1).ToArray(); float F(int i, float d = 0) => i < a.Length ? Num(a[i]) : d; if (body == null || w[0] != "repeat") Say("step", line);
            switch (w[0])
            {
                case "wait": yield return Pause(F(0, 1)); break;
                case "frames": for (int i = 0; i < (int)F(0, 1); i++) yield return null; break;
                case "until": { double end = clock + F(1, 30); while (!Is(a[0])) { if (clock > end) { Fail($"waited {F(1, 30)} s for {a[0]}, it is {Now(a[0])}"); break; } yield return null; } break; }
                case "expect": if (!Is(a[0])) Fail($"expected {a[0]}, it is {Now(a[0])}"); break;
                case "repeat":
                    if (int.TryParse(a[0], out int times)) { for (int i = 0; i < times && !quitting; i++) yield return Block(body); }
                    else { double end = clock + F(1, 600); while (!Is(a[0]) && !quitting) { if (clock > end) { Fail($"repeated for {F(1, 600)} s without {a[0]}, it is {Now(a[0])}"); break; } yield return Block(body); yield return null; } }
                    break;
                case "press": case "hold": { float d = F(1, w[0] == "hold" ? 1 : .08f); foreach (var key in a[0].Split('+')) hands.Key(key, true); yield return Pause(d); foreach (var key in a[0].Split('+')) hands.Key(key, false); yield return null; break; }
                case "down": hands.Key(a[0], true); yield return null; break;
                case "up": hands.Key(a[0], false); yield return null; break;
                case "pad": { yield return Pad(a[0], F(1, .1f)); break; }
                case "stick": hands.Stick(a[0] == "right", new Vector2(F(1), F(2))); yield return Pause(F(3, .5f)); hands.Stick(a[0] == "right", Vector2.zero); yield return null; break;
                case "move": hands.Move(Spot(a, 0, out _)); yield return null; break;
                case "click": case "tap": case "rightclick": { bool touch = w[0] == "tap"; int b = w[0] == "rightclick" ? 1 : 0; var p = Spot(a, 0, out int n); if (!touch) { hands.Move(p); yield return null; } hands.Press(p, true, touch, b); yield return Pause(F(n, .06f)); hands.Press(p, false, touch, b); yield return null; yield return null; break; }
                case "drag": case "swipe":
                    {
                        bool touch = w[0] == "swipe"; var p = Spot(a, 0, out int n); var q = Spot(a, n, out int m); float d = F(m, .6f), t = 0; if (!touch) { hands.Move(p); yield return null; } hands.Press(p, true, touch, 0); yield return null;
                        while (t < d) { t += rec != null ? Time.captureDeltaTime : Time.unscaledDeltaTime; float e = Mathf.Clamp01(t / d); hands.Slide(Vector2.Lerp(p, q, e * e * (3 - 2 * e)), touch); yield return null; } hands.Press(q, false, touch, 0); yield return null; break;
                    }
                case "scroll": hands.Scroll(F(0, -1)); yield return null; break;
                case "speed": OnSpeed(F(0, 1)); break;
                case "skip": if (OnSkip == null) Fail("skip: the game has not set Autopilot.OnSkip"); else OnSkip(F(0)); yield return null; break;
                case "shot": yield return Shot(a.Length > 0 ? a[0] : "shot" + (shots.Count + 1)); break;
                case "state": Say("state", State()); break;
                case "rec": if (a.Length > 0 && a[0] == "stop") { if (rec != null) { rec.Finish(); Say("video", rec.File); rec = null; } } else { rec = Recorder.Begin(OutDir, a.Length > 1 ? a[1] : "video", (int)F(2, 60)); if (rec == null) Fail("cannot record here"); yield return null; } break;
                case "clearframes": frames.Clear(); break;      // measure from here
                case "size": Screen.SetResolution((int)F(0), (int)F(1), false); yield return null; yield return null; yield return null; break;
                case "log": Say("log", string.Join(" ", a)); break;
                case "stay": stay = true; break;
                case "quit": quitting = true; yield break;
                default: if (steps.TryGetValue(w[0], out var f)) yield return f(a); else throw new Stop($"no command or step called {w[0]}. The game has: {string.Join(", ", steps.Keys)}"); break;
            }
        }
        IEnumerator Pause(float s) { double end = clock + s; do yield return null; while (clock < end - 1e-4); }
        IEnumerator Pad(string b, float d) { hands.Pad(b, true); yield return Pause(d); hands.Pad(b, false); yield return null; }
        static float Num(string s)
        {
            float k = 1; string t = s; if (t.EndsWith("ms")) { k = .001f; t = t[..^2]; } else if (t.EndsWith("h")) { k = 3600; t = t[..^1]; } else if (t.EndsWith("m")) { k = 60; t = t[..^1]; } else if (t.EndsWith("d")) { k = 86400; t = t[..^1]; } else if (t.EndsWith("s")) t = t[..^1];
            if (!float.TryParse(t, NumberStyles.Float, CultureInfo.InvariantCulture, out float v)) throw new Stop($"not a number: {s}"); return v * k;
        }
        /// <summary>Two numbers (0 to 1 from the top left), or #name, .class or "words" of a UI Toolkit element, or @watch that gives a Vector3 in the world or a Vector2 on the screen.</summary>
        Vector2 Spot(string[] a, int i, out int next)
        {
            next = i + 1; if (i >= a.Length) throw new Stop("where? give x y, #name, .class, \"words\" or @watch");
            if (a[i].StartsWith("@")) { var v = watches.TryGetValue(a[i].Substring(1), out var f) ? f() : throw new Stop("no watch " + a[i]); if (v is Vector2 s) return s; if (v is Transform tr) v = tr.position; if (v is Vector3 p && Camera.main) return Camera.main.WorldToScreenPoint(p); throw new Stop(a[i] + " is not a place"); }
            if (i + 1 < a.Length && float.TryParse(a[i], NumberStyles.Float, CultureInfo.InvariantCulture, out float x) && float.TryParse(a[i + 1], NumberStyles.Float, CultureInfo.InvariantCulture, out float y)) { next = i + 2; return new Vector2(x * Screen.width, (1 - y) * Screen.height); }
            return Screens.Find(a[i]) ?? throw new Stop("nothing on screen called " + a[i]);
        }
        static readonly string[] OPS = { ">=", "<=", "==", "!=", ">", "<" };
        static object Now(string c) { foreach (var o in OPS) { int i = c.IndexOf(o); if (i > 0) { c = c[..i]; break; } } c = c.TrimStart('!'); if (c.StartsWith("#") || c.StartsWith(".")) return Screens.Find(c) != null; return watches.TryGetValue(c, out var f) ? f() : throw new Stop($"nothing is watched as {c}. The game has: {string.Join(", ", watches.Keys)}"); }
        static bool Is(string c)
        {
            object v = Now(c); foreach (var o in OPS)
            {
                int i = c.IndexOf(o); if (i <= 0) continue; string r = c[(i + o.Length)..]; int cmp; if (AsNumber(v, out double x) && double.TryParse(r, NumberStyles.Float, CultureInfo.InvariantCulture, out double y)) cmp = x.CompareTo(y); else cmp = string.CompareOrdinal(Convert.ToString(v, CultureInfo.InvariantCulture)?.ToLowerInvariant(), r.ToLowerInvariant());
                return o switch { ">=" => cmp >= 0, "<=" => cmp <= 0, "==" => cmp == 0, "!=" => cmp != 0, ">" => cmp > 0, _ => cmp < 0 };
            }
            bool yes = v is bool b ? b : AsNumber(v, out double n) ? n != 0 : v != null && !(v is string s && s.Length == 0); return c.StartsWith("!") ? !yes : yes;
        }
        static bool AsNumber(object v, out double d) { d = 0; if (v is bool || v == null) return false; if (v is IConvertible && v is not string && v is not Enum) { d = Convert.ToDouble(v, CultureInfo.InvariantCulture); return true; } return double.TryParse(Convert.ToString(v, CultureInfo.InvariantCulture), NumberStyles.Float, CultureInfo.InvariantCulture, out d); }

        // ---- results -------------------------------------------------------------------------------
        IEnumerator Shot(string name)
        {
            shots.Add(name); if (Application.platform == RuntimePlatform.WebGLPlayer) { yield return null; Say("shot", name); yield return Pause(.35f); yield break; }      // the browser takes it
            string f = Path.Combine(OutDir, name + ".png"); Directory.CreateDirectory(OutDir); Texture2D t; if (Application.isBatchMode) { yield return null; t = Capture.Everything(Capture.Width, Capture.Height); } else { yield return new WaitForEndOfFrame(); t = Capture.Opaque(ScreenCapture.CaptureScreenshotAsTexture()); }
            File.WriteAllBytes(f, t.EncodeToPNG()); Destroy(t); Say("shot", f);
        }
        static string N(double v) => double.IsNaN(v) || double.IsInfinity(v) ? "\"" + v + "\"" : v.ToString("0.###", CultureInfo.InvariantCulture);
        static string Q(string s) { var b = new StringBuilder("\""); foreach (char c in s ?? "") b.Append(c switch { '"' => "\\\"", '\\' => "\\\\", '\n' => "\\n", '\r' => "", '\t' => " ", _ => c < 32 ? "" : c.ToString() }); return b.Append('"').ToString(); }
        static string Json(object v) => v switch { null => "null", bool b => b ? "true" : "false", string s => s.StartsWith("{") || s.StartsWith("[") ? s : Q(s), Enum e => Q(e.ToString()), IConvertible c => N(Convert.ToDouble(c, CultureInfo.InvariantCulture)), IFormattable f => Q(f.ToString(null, CultureInfo.InvariantCulture)), _ => Q(v.ToString()) };
        /// <summary>Every watched value as one JSON object. A watch that returns a string starting with { or [ is put in as it is.</summary>
        public static string State() { var b = new StringBuilder("{"); foreach (var w in watches) { string v; try { v = Json(w.Value()); } catch (Exception e) { v = Q("threw " + e.Message); } if (b.Length > 1) b.Append(','); b.Append(Q(w.Key)).Append(':').Append(v); } return b.Append('}').ToString(); }
        void Report(int code)
        {
            var g = frames.Skip(Math.Min(30, frames.Count / 2)).OrderBy(x => x).ToList(); float P(double p) => g.Count == 0 ? 0 : g[Math.Min(g.Count - 1, (int)(g.Count * p))]; memory.Add(MemoryNow()); var b = new StringBuilder();
            lock (firstErrors) b.Append($"{{\"ok\":{(code == 0 ? "true" : "false")},\"game\":{Q(Application.productName)},\"version\":{Q(Application.version)},\"platform\":{Q(Application.platform.ToString())},\"api\":{Q(SystemInfo.graphicsDeviceType.ToString())},\"gpu\":{Q(SystemInfo.graphicsDeviceName)},\"size\":\"{Screen.width}x{Screen.height}\",\"quality\":{Q(QualitySettings.names.Length > 0 ? QualitySettings.names[QualitySettings.GetQualityLevel()] : "")},\"seconds\":{N(Time.realtimeSinceStartupAsDouble - started)},\"failed\":[{string.Join(",", fails.Select(Q))}],\"errors\":{errors},\"exceptions\":{exceptions},\"warnings\":{warnings},\"messages\":[{string.Join(",", firstErrors.Select(Q))}],\"frames\":{{\"count\":{g.Count},\"fps\":{N(g.Count > 0 ? 1000 * g.Count / g.Sum() : 0)},\"p50\":{N(P(.5))},\"p95\":{N(P(.95))},\"p99\":{N(P(.99))},\"worst\":{N(P(1))}}},\"memory\":[{string.Join(",", memory)}],\"shots\":[{string.Join(",", shots.Select(Q))}],\"state\":{State()}}}");
            if (Application.platform != RuntimePlatform.WebGLPlayer) { try { Directory.CreateDirectory(OutDir); File.WriteAllText(Path.Combine(OutDir, "report.json"), b.ToString()); } catch (Exception e) { Say("FAIL", "no report: " + e.Message); } } Say("report", b.ToString());
        }
    }
}
