using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using Starlings.Core;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;
using Debug = UnityEngine.Debug;
namespace Starlings.EditorTools
{
    /// Pictures of the running game without a window. Started by tools/shot.sh, which explains the capture lines. Owned by the flow agent.
    public static class Shot
    {
        sealed class Job { public string File, Out; public List<string> Specs = new List<string>(); public readonly StringBuilder Log = new StringBuilder(); }
        static List<Job> _jobs; static IEnumerator<int> _run; static Stopwatch _all; static readonly Dictionary<string, int> _said = new Dictionary<string, int>(); static StringBuilder _log; static int _frame = -1;
        static RenderTexture _rt, _ui;

        // The worker (tools/shot_worker.sh) keeps one editor per project copy for as long as pictures are wanted. It leaves a file "go" with a list of jobs in the box;
        // we take in the newest art and scripts, play, answer with "finished", and wait for the next. A file "quit" ends it.
        static string Box => Environment.GetEnvironmentVariable("TTS_SHOT_BOX") ?? "";
        static string Stage { get => SessionState.GetString("tts.stage", ""); set => SessionState.SetString("tts.stage", value); }
        static double _poll, _since;
        static string Once => Environment.GetEnvironmentVariable("TTS_SHOT_JOBS") ?? "";     // one batch and out, without a worker
        public static void Run() { Stage = Once != "" ? "fresh" : "wait"; if (Once != "") SessionState.SetString("tts.jobs", Once); EditorSettings.enterPlayModeOptionsEnabled = true; EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload | EnterPlayModeOptions.DisableSceneReload; Hook(); }
        [InitializeOnLoadMethod] static void Again() { if (Stage != "") Hook(); }
        static void Hook() { Director.SkipAutoBoot = true; ShaderUtil.allowAsyncCompilation = false; EditorApplication.update -= Update; EditorApplication.update += Update; Application.logMessageReceived -= Heard; Application.logMessageReceived += Heard; }

        static void Update()
        {
            if (EditorApplication.isPlaying) { if (Stage == "play" || Stage == "enter") Playing(); return; }
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            double now = EditorApplication.timeSinceStartup;
            switch (Stage)
            {
                case "wait":
                    if (now - _poll < 0.15) return; _poll = now;
                    if (File.Exists(Box + "/quit")) { Stage = ""; EditorApplication.Exit(0); return; }
                    if (!File.Exists(Box + "/go")) return;
                    SessionState.SetString("tts.jobs", File.ReadAllText(Box + "/go").Trim()); File.Delete(Box + "/go"); Stage = "fresh"; _since = now; Debug.Log("SHOT taking in changes"); AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); return;
                case "fresh":
                    if (now - _since < 0.3) return;
                    if (EditorUtility.scriptCompilationFailed) Debug.Log("SHOT scripts do not compile in the editor: the old ones are running");
                    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); RenderSettings.skybox = null; Director.SkipAutoBoot = true; _run = null; _jobs = null; _log = null; _frame = -1; _shadersTold = false; Stage = "enter"; EditorApplication.isPlaying = true; return;
                case "enter": if (now - _since > 60) { Stage = "done"; } return;
                case "done": if (Once != "") { Stage = ""; EditorApplication.Exit(0); return; } Stage = "wait"; File.WriteAllText(Box + "/finished", "ok"); return;
            }
        }
        static void Playing()
        {
            if (Stage == "enter") { Stage = "play"; _all = Stopwatch.StartNew(); _run = Work().GetEnumerator(); }
            if (_run == null || Time.frameCount == _frame) return; _frame = Time.frameCount;
            try { if (_run.MoveNext()) return; } catch (Exception e) { Debug.Log("SHOT broke: " + e); if (_jobs != null) foreach (var j in _jobs) if (!File.Exists(j.File + ".done")) Finish(j, "  the capture tool broke: " + e); }
            Debug.Log("SHOT finished in " + _all.Elapsed.TotalSeconds.ToString("0.0") + " s"); _run = null; Time.captureDeltaTime = 0; Stage = "done"; _log = null; EditorApplication.isPlaying = false;
        }

        static void Heard(string msg, string stack, LogType t)
        {
            if (t == LogType.Log && !msg.StartsWith("FLOW") && !msg.StartsWith("AUTOPILOT") && !msg.StartsWith("DBG")) return; if (t == LogType.Warning && !msg.StartsWith("DBG")) return; if (_log == null) return;
            _said.TryGetValue(msg, out int n); _said[msg] = n + 1; if (n > 0 || _said.Count > 24) return;
            string at = t == LogType.Log ? "" : string.Join(" < ", (stack ?? "").Split('\n').Where(l => l.Contains("Assets/") || l.Contains("Starlings.")).Take(3).Select(l => l.Trim()));
            _log.AppendLine("  " + (t == LogType.Log ? "" : t.ToString().ToUpperInvariant() + " ") + (msg.Length > 500 ? msg.Substring(0, 500) : msg) + (at == "" ? "" : "\n      at " + at));
        }

        static void Finish(Job j, string extra = "") { File.WriteAllText(j.File + ".out", j.Log + extra + (extra == "" ? "" : "\n")); File.WriteAllText(j.File + ".done", "ok"); }

        static IEnumerable<int> Work()
        {
            _jobs = new List<Job>();
            foreach (var f in SessionState.GetString("tts.jobs", "").Split(new[] { ':', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            { var l = File.ReadAllLines(f); if (l.Length == 0) continue; var j = new Job { File = f, Out = l[0].Trim() }; foreach (var s in l.Skip(1)) if (s.Trim() != "") j.Specs.Add(s.Trim()); if (j.Specs.Count == 0) j.Specs.Add("act=marsh"); _jobs.Add(j); }
            float wait = Time.realtimeSinceStartup; Time.captureDeltaTime = 1f / 30f; _log = new StringBuilder(); var boot = _log;
            Director.BootSpec = "shot=1 seed=7 nosave=1 mute=1"; new GameObject("Director").AddComponent<Director>(); yield return 0; var d = Director.I; if (d == null) throw new Exception("the Director did not start");
            foreach (var j in _jobs)
            {
                _log = j.Log; if (boot.Length > 0) { _log.AppendLine("  while starting:"); _log.Append(boot); } int k = 0;
                foreach (var spec in j.Specs)
                {
                    k++; string png = j.Out + (j.Specs.Count > 1 ? "-" + k : "") + ".png"; _said.Clear(); var sw = Stopwatch.StartNew(); var a = new Args(spec);
                    var it = One(d, a, png, j).GetEnumerator(); bool more = true;
                    while (more) { try { more = it.MoveNext(); } catch (Exception e) { _log.AppendLine("  capture failed: " + e); more = false; } if (more) yield return 0; }
                    foreach (var s in _said) if (s.Value > 1 && !s.Key.StartsWith("DBG")) _log.AppendLine("  x" + s.Value + " " + s.Key.Split('\n')[0]);
                    _log.AppendLine("  took " + sw.Elapsed.TotalSeconds.ToString("0.0") + " s");
                }
                ShaderReport(); Finish(j);
            }
        }

        static bool _shadersTold; static string _shaderText = "";
        static void ShaderReport()
        {
            if (!_shadersTold)
            {
                _shadersTold = true; var b = new StringBuilder();
                foreach (var g in AssetDatabase.FindAssets("t:Shader", new[] { "Assets" }))
                {
                    var p = AssetDatabase.GUIDToAssetPath(g); var s = AssetDatabase.LoadAssetAtPath<Shader>(p); if (!s) continue; int n = 0;
                    foreach (var m in ShaderUtil.GetShaderMessages(s)) if (m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error && n++ < 4) b.AppendLine($"  SHADER ERROR {p} line {m.line} ({Path.GetFileName(m.file)}): {m.message} {m.messageDetails}");
                    if (n == 0 && ShaderUtil.ShaderHasError(s)) b.AppendLine("  SHADER ERROR " + p + " (no message)");
                }
                _shaderText = b.ToString();
            }
            _log.Append(_shaderText);
        }

        static IEnumerable<int> One(Director d, Args a, string png, Job j)
        {
            var c = CultureInfo.InvariantCulture; int frames = Mathf.Clamp(a.Int("frames", 1), 1, 64); float every = a.Float("every", 0.1f);
            string[] sz = a.Get("size", frames > 1 ? "640x360" : "1920x1080").Split('x'); int w = Mathf.Clamp(int.Parse(sz[0], c), 64, 4096), h = Mathf.Clamp(int.Parse(sz[1], c), 64, 4096); bool hud = a.Flag("hud");
            Target(d, w, h, hud); d.Restage(a); var g = d.G;
            if (a.Has("x") || a.Has("y")) { int n = Mathf.Max(1, g.Flock.Count); float x = a.Float("x", g.Flock.CenterX), y = a.Float("y", 8); g.Flock.Reset(n, x, y); g.Flock.CenterX = x; g.Flock.CenterY = y; }
            d.Rig.Release(); if (a.Has("cam")) { var v = a.Get("cam", "20,8,20").Split(',').Select(q => float.Parse(q, c)).ToArray(); d.Rig.Hold(new Vector2(v[0], v[1]), v.Length > 2 ? v[2] : 20, 0.01f); }
            d.Rig.Snap(); if (a.Has("falcon")) g.DebugFalcon(); if (a.Has("spawn")) foreach (var k in a.Get("spawn", "").Split(',')) if (Enum.TryParse<ThingKind>(k, true, out var tk)) g.DebugSpawn(tk, d.Rig.ViewHeight * 0.3f, d.Rig.ViewHeight * 0.1f, a.Float("amount", 5));
            d.Script = Path_(d, a.Get("lead", "still"), a.Flag("gather"));
            float t = Mathf.Max(0.07f, a.Float("t", 4f)); int steps = Mathf.CeilToInt(t * 30f); Time.captureDeltaTime = 1f / 30f;
            for (int i = 0; i < steps; i++) { if (i == 2 && a.Has("cam")) d.Rig.Snap(); yield return 0; if (d.Hud && i == 1) Target(d, w, h, hud); }
            if (a.Has("video"))     // video=8 fps=30: a film next to the picture, every frame drawn in full however long it takes
            {
                int fps = Mathf.Clamp(a.Int("fps", 30), 10, 60), n = Mathf.CeilToInt(a.Float("video", 4f) * fps); string mp4 = Path.ChangeExtension(png, ".mp4"); Directory.CreateDirectory(Path.GetDirectoryName(mp4)); Texture2D fr = null; Time.captureDeltaTime = 1f / fps;
                var ff = Process.Start(new ProcessStartInfo("/opt/homebrew/bin/ffmpeg", $"-y -loglevel error -f rawvideo -pix_fmt rgba -s {w}x{h} -r {fps} -i - -vf vflip -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p \"{mp4}\"") { UseShellExecute = false, RedirectStandardInput = true });
                for (int i = 0; i < n; i++) { yield return 0; if (!a.Flag("curtain")) d.Curtain.Clear(); fr = Grab(d, w, h, hud, fr); var raw = fr.GetRawTextureData(); ff.StandardInput.BaseStream.Write(raw, 0, raw.Length); }
                ff.StandardInput.Close(); ff.WaitForExit(); _log.AppendLine($"{mp4}  {n} frames"); Time.captureDeltaTime = 1f / 30f;
            }
            Texture2D pic = null, sheet = null; int cols = Mathf.CeilToInt(Mathf.Sqrt(frames)); if (frames == 12) cols = 4; int rows = (frames + cols - 1) / cols;
            for (int f = 0; f < frames; f++)
            {
                if (f > 0) { int n = Mathf.Max(1, Mathf.RoundToInt(every * 60f)); Time.captureDeltaTime = every / n; for (int i = 0; i < n; i++) yield return 0; }
                if (hud) yield return 0; if (!a.Flag("curtain")) d.Curtain.Clear(); pic = Grab(d, w, h, hud, pic); if (frames == 1) break;
                sheet ??= new Texture2D(cols * w + (cols - 1) * 4, rows * h + (rows - 1) * 4, TextureFormat.RGB24, false); sheet.SetPixels((f % cols) * (w + 4), (rows - 1 - f / cols) * (h + 4), w, h, pic.GetPixels());
            }
            if (a.Has("pair"))      // the same moment again without technique N: <name>.png and <name>-off.png
            {
                int q = Mathf.Clamp(a.Int("pair", 0), 0, 11); Time.captureDeltaTime = 1e-5f; for (int i = 0; i < 4; i++) yield return 0; pic = Grab(d, w, h, hud, pic);
                d.O.Lab[q] = false; d.O.Touch(); for (int i = 0; i < 6; i++) yield return 0; d.Curtain.Clear(); var off = Grab(d, w, h, hud, null); File.WriteAllBytes(png.Replace(".png", "-off.png"), off.EncodeToPNG()); d.O.Lab[q] = true; d.O.Touch(); for (int i = 0; i < 2; i++) yield return 0;
            }
            Time.captureDeltaTime = 1f / 30f; var made = sheet ? sheet : pic;
            if (a.Has("crop")) { var v = a.Get("crop", "0,0,1,1").Split(',').Select(q => float.Parse(q, c)).ToArray(); int cx = Mathf.Clamp((int)(v[0] * made.width), 0, made.width - 8), cy = Mathf.Clamp((int)(v[1] * made.height), 0, made.height - 8), cw = Mathf.Clamp((int)(v[2] * made.width), 8, made.width - cx), ch = Mathf.Clamp((int)(v[3] * made.height), 8, made.height - cy); var cut = new Texture2D(cw, ch, TextureFormat.RGB24, false); cut.SetPixels(made.GetPixels(cx, cy, cw, ch)); made = cut; }
            Directory.CreateDirectory(Path.GetDirectoryName(png)); File.WriteAllBytes(png, made.EncodeToPNG());
            _log.AppendLine($"{png}  [{a.Line}]");
            _log.AppendLine($"  {g.S.Act} {g.Phase} dusk {g.Dusk01:0.00} flock {g.S.Flock:0} drawn {g.Flock.Count} at {g.Flock.CenterX:0.0},{g.Flock.CenterY:0.0} spread {g.Flock.SpreadX:0.0}x{g.Flock.SpreadY:0.0} {g.Flock.Shape} {g.Flock.ShapeQuality:0.00} | camera focus {d.Rig.Focus.x:0.0},{d.Rig.Focus.y:0.0} view {d.Rig.ViewHeight:0.0} eye {d.Rig.EyeY:0.0} | things {g.Things.Count}");
            _log.AppendLine("  cpu ms: " + string.Join("  ", d.Cost.Select(q => q.Key + " " + q.Value.ToString("0.00"))) + "  total " + d.Cost.Values.Sum().ToString("0.00"));
            if (a.Flag("time")) { var sw = Stopwatch.StartNew(); for (int i = 0; i < 12; i++) Cameras(d); Read(_rt, 4, 4, null); _log.AppendLine($"  draw ms at {w}x{h}: {sw.Elapsed.TotalMilliseconds / 12:0.0} (cpu submit and gpu, all cameras)"); }
        }

        static void Target(Director d, int w, int h, bool hud)
        {
            if (!_rt || _rt.width != w || _rt.height != h) { if (_rt) _rt.Release(); _rt = new RenderTexture(w, h, 32, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Shot" }; _rt.Create(); if (_ui) _ui.Release(); _ui = new RenderTexture(w, h, 32, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Shot HUD" }; _ui.Create(); }
            d.Cam.targetTexture = _rt; foreach (var p in Resources.FindObjectsOfTypeAll<PanelSettings>()) { if (EditorUtility.IsPersistent(p) && !UnityEngine.Object.FindObjectsByType<UIDocument>().Any(u => u.panelSettings == p)) continue; p.targetTexture = _ui; p.clearColor = true; p.colorClearValue = Color.clear; }
        }
        static void Cameras(Director d)
        {
            var l = Camera.allCameras.Where(x => x.enabled).OrderBy(x => x == d.Cam ? 1000f : x.targetTexture ? x.depth - 500 : 1100 + x.depth).ToArray();
            foreach (var x in l) { bool own = x.targetTexture; if (!own) x.targetTexture = _rt; x.Render(); if (!own) x.targetTexture = null; }
        }
        static Texture2D Read(RenderTexture rt, int w, int h, Texture2D into) { if (!into || into.width != w || into.height != h) into = new Texture2D(w, h, TextureFormat.RGBA32, false); var was = RenderTexture.active; RenderTexture.active = rt; into.ReadPixels(new Rect(0, 0, w, h), 0, 0, false); RenderTexture.active = was; return into; }
        static float[] _lin; static Texture2D _over;
        static Texture2D Grab(Director d, int w, int h, bool hud, Texture2D into)
        {
            Cameras(d); into = Read(_rt, w, h, into); if (!hud) return into;
            _over = Read(_ui, w, h, _over); if (_lin == null) { _lin = new float[256]; for (int i = 0; i < 256; i++) _lin[i] = Mathf.GammaToLinearSpace(i / 255f); }
            var A = into.GetPixels32(); var B = _over.GetPixels32();
            for (int i = 0; i < A.Length; i++) { var u = B[i]; if (u.a == 0) continue; float k = 1 - u.a / 255f; var s = A[i]; s.r = G8(_lin[u.r] + _lin[s.r] * k); s.g = G8(_lin[u.g] + _lin[s.g] * k); s.b = G8(_lin[u.b] + _lin[s.b] * k); A[i] = s; }
            into.SetPixels32(A); return into;
        }
        static byte G8(float v) => (byte)Mathf.Clamp(Mathf.LinearToGammaSpace(Mathf.Clamp01(v)) * 255f + 0.5f, 0, 255);

        /// Scripted hands.
        static Func<float, LeadInput> Path_(Director d, string how, bool gather)
        {
            var o = new Vector2(d.G.Flock.CenterX, Mathf.Max(3f, d.G.Flock.CenterY)); float R() => d.Rig.ViewHeight * 0.26f; how = how.ToLowerInvariant(); var fixedAt = Vector2.zero; bool at = false;
            if (how.Contains(",")) { var v = how.Split(','); fixedAt = new Vector2(float.Parse(v[0], CultureInfo.InvariantCulture), float.Parse(v[1], CultureInfo.InvariantCulture)); at = true; }
            return t =>
            {
                var r = new LeadInput { Active = how != "none", Gather = gather || how == "gather" }; Vector2 p = o; float s = R();
                if (at) p = fixedAt;
                else switch (how)
                {
                    case "circle": p = o + new Vector2(Mathf.Cos(t * 1.9f), Mathf.Sin(t * 1.9f)) * s; break;
                    case "sweep": p = o + new Vector2(t * 9f, Mathf.Sin(t * 0.9f) * s * 0.7f); break;
                    case "figure8": p = o + new Vector2(Mathf.Sin(t * 1.3f) * s * 1.6f, Mathf.Sin(t * 2.6f) * s * 0.7f); break;
                    case "flick": p = o + new Vector2((Mathf.Repeat(t, 3.2f) < 1.6f ? 1 : -1) * s * 1.7f, Mathf.Sin(t * 1.7f) * s * 0.5f); break;
                    default: p = o + new Vector2(Mathf.Sin(t * 0.7f), Mathf.Sin(t * 1.1f)) * 0.6f; break;
                }
                r.X = p.x; r.Y = Mathf.Max(0.5f, p.y); return r;
            };
        }
    }
}
