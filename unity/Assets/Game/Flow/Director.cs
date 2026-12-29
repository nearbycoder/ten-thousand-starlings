using System;
using System.Collections.Generic;
using System.Diagnostics;
using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Debug = UnityEngine.Debug;
namespace Starlings
{
    /// Boot, clock, input, camera, save, phases, autopilot, captures. Owned by the flow agent.
    /// Order of one frame: read input, run the rules (clamped and substepped), hand out events, then camera, then every module.
    [DefaultExecutionOrder(-1000)]
    public sealed partial class Director : MonoBehaviour
    {
        public static Director I { get; private set; }
        public Game G { get; private set; }
        public Options O { get; private set; } = new Options();
        public Quality Q { get; private set; } = Quality.High;
        public Camera Cam { get; private set; }
        public CameraRig Rig { get; private set; }
        public LeadInput Lead;                       // this frame's input in world units
        public bool Paused;                          // a menu is open; the world still breathes, rules stop
        public WorldView World { get; private set; }
        public FlockView Birds { get; private set; }
        public ThingsView Stuff { get; private set; }
        public TreeView Tree { get; private set; }
        public HudView Hud { get; private set; }
        public AudioView Sound { get; private set; }
        public readonly List<Module> Modules = new List<Module>();
        public bool Capturing;                       // screenshot or trailer mode: no HUD unless asked

        // ---- more public members
        public LeadReader Input { get; private set; }            // Input.Device says what the player is holding: use it for hints
        public LeadDevice Device => Input != null ? Input.Device : LeadDevice.Mouse;
        public Store Saves { get; private set; }
        public Curtain Curtain { get; private set; }             // the painted transition
        public Args Args { get; private set; } = new Args("");
        public AutoPlayer Pilot { get; private set; }
        public QualityGovernor Governor { get; private set; }
        public bool PointerOverUi;                               // the HUD sets this while the pointer is on a panel or button: no gathering then
        public bool Hidden { get; private set; }                 // tab hidden or app paused
        public float Fps { get; private set; } = 60f;
        public int Errors { get; private set; }
        public string LastError { get; private set; } = "";
        public float Speed = 1f;                                 // clock multiplier for tests
        public Func<float, LeadInput> Script;                    // captures and tests lead the flock through this instead of the player
        public float ScriptTime;
        /// Milliseconds per frame, smoothed, by name: "rules", then one per module.
        public readonly Dictionary<string, float> Cost = new Dictionary<string, float>();

        const float MaxFrame = 0.1f, MaxStep = 1f / 25f;
        Phase _phase; ActId _act; bool _booted; float _autosave, _told; int _frame;
        readonly List<GameEvent> _events = new List<GameEvent>(64);
        readonly Stopwatch _sw = new Stopwatch();
        readonly Dictionary<Type, int> _moduleErrors = new Dictionary<Type, int>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Ensure()
        {
            if (I == null && FindAnyObjectByType<Director>() == null && !SkipAutoBoot) new GameObject("Director").AddComponent<Director>();
        }
        public static bool SkipAutoBoot;             // the capture tool makes its own
        public static string BootSpec;               // the capture tool sets this before the Director wakes

        void Awake()
        {
            if (I != null && I != this) { Destroy(gameObject); return; }
            I = this; DontDestroyOnLoad(gameObject);
            Application.logMessageReceived += OnLog;
            Args = BootSpec != null ? new Args(BootSpec) : Args.FromEnvironment();
            Capturing = Args.Has("shot") || Args.Flag("nohud");
            Speed = Mathf.Clamp(Args.Float("speed", 1f), 0.05f, 64f);
            Application.runInBackground = !Application.isMobilePlatform;
            UnityEngine.Input.simulateMouseWithTouches = false;
            Time.maximumDeltaTime = MaxFrame;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;

            // A link that jumps to a state (?act=city) is a look around: it must never write over the player's own notebook.
            Saves = new Store(Args.Has("shot") || Args.Flag("autoplay") || Args.Flag("nosave") || Args.HasState);
            Saves.LoadOptions(O); ApplyLabArgs();
            ulong seed = Args.ULong("seed", (ulong)DateTime.UtcNow.Ticks | 1UL);
            G = new Game(seed);

            MakeCamera();
            Governor = new QualityGovernor(this); Q = Governor.First();
            Rig = Add<CameraRig>("Camera rig");
            Input = new LeadReader(this);
            World = Add<WorldView>("World"); Birds = Add<FlockView>("Flock"); Stuff = Add<ThingsView>("Things");
            Tree = Add<TreeView>("Tree"); Hud = Add<HudView>("Hud"); Sound = Add<AudioView>("Sound");
            Curtain = new GameObject("Curtain").AddComponent<Curtain>(); Curtain.transform.SetParent(transform, false); Curtain.Init(this);

            Saves.LoadGame(G); Art.Need(G.S.Act);                 // does nothing when saves are off
            Governor.Apply(Q);
            foreach (var m in Modules) Guard(m, "Init", () => m.Init(this));
            foreach (var m in Modules) Guard(m, "OnQuality", () => m.OnQuality(Q));
            O.Changed += OptionsChanged; OptionsChanged();
            _phase = G.Phase; _act = G.S.Act;
            foreach (var m in Modules) Guard(m, "OnActChanged", () => m.OnActChanged(_act));
            foreach (var m in Modules) Guard(m, "OnPhase", () => m.OnPhase(_phase, _phase));
            Rig.Snap(); _booted = true;
            if (Args.HasState) ApplyState(Args);
            if (Args.Flag("autoplay")) Pilot = gameObject.AddComponent<AutoPlayer>();
            if (!Args.Has("shot")) { Curtain.CoverPlain(); Curtain.Reveal(1.6f, 0.15f); } Await();
            WebPage.Watch(gameObject.name); WebPage.Status(this);
        }

        T Add<T>(string name) where T : Module
        {
            var o = new GameObject(name); o.transform.SetParent(transform, false); var m = o.AddComponent<T>(); Modules.Add(m); return m;
        }

        void MakeCamera()
        {
            foreach (var c in FindObjectsByType<Camera>()) if (c.gameObject != gameObject) c.gameObject.SetActive(false);
            var o = new GameObject("Main Camera") { tag = "MainCamera" }; o.transform.SetParent(transform, false); Cam = o.AddComponent<Camera>(); if (!FindAnyObjectByType<AudioListener>()) o.AddComponent<AudioListener>();
            Cam.orthographic = false; Cam.fieldOfView = 30f; Cam.nearClipPlane = 1f; Cam.farClipPlane = 900f; Cam.allowHDR = true; Cam.allowMSAA = true; Cam.depth = 0;
            Cam.clearFlags = CameraClearFlags.SolidColor; Cam.backgroundColor = new Color(0.72f, 0.50f, 0.42f);
            var d = Cam.GetUniversalAdditionalCameraData(); d.renderPostProcessing = true; d.requiresDepthTexture = true; d.requiresColorTexture = true; d.renderShadows = true; d.antialiasing = AntialiasingMode.None; d.dithering = true;
        }

        void Update()
        {
            if (!_booted) return;
            float raw = Time.deltaTime; if (Capturing == false && Hidden) raw = 0; float dt = Mathf.Clamp(raw, 0f, MaxFrame); _frame++;
            Fps = Mathf.Lerp(Fps, 1f / Mathf.Max(1e-4f, Time.unscaledDeltaTime), 0.05f);

            if (Script != null) { ScriptTime += dt; Lead = Script(ScriptTime); } else if (Pilot != null) Lead = Pilot.Think(dt); else Lead = Input.Read(dt);

            if (dt > 0 && !Paused && !Curtain.Holding)
            {
                _sw.Restart(); float left = dt * Speed; int guard = 0;
                while (left > 1e-5f && guard++ < 400)
                {
                    float h = Speed > 1f ? Mathf.Min(left, 1f / 30f) : left <= MaxStep ? left : left <= MaxStep * 2 ? left * 0.5f : Mathf.Min(left, MaxStep);
                    try { G.Tick(h, in Lead); } catch (Exception e) { Oops("rules", e); left = 0; }
                    left -= h; Drain(); Watch();
                    if (Pilot != null && Speed > 1f && left > 1e-5f) Lead = Pilot.Think(h);
                }
                Meter("rules");
            }
            else { Drain(); Watch(); }

            for (int i = 0; i < Modules.Count; i++)
            {
                var m = Modules[i]; _sw.Restart();
                try { m.Tick(dt); } catch (Exception e) { Oops(m, e); }
                Meter(m.name);
            }
            TickArt(); Curtain.Tick(dt);
            Governor.Tick(Time.unscaledDeltaTime);

            _autosave += Time.unscaledDeltaTime; if (_autosave > 10f) { _autosave = 0; SaveNow(); }
            if ((_frame & 15) == 0 || Time.realtimeSinceStartup - _told > 0.5f) { _told = Time.realtimeSinceStartup; WebPage.Status(this); }
        }

        void Meter(string name) { float ms = (float)_sw.Elapsed.TotalMilliseconds; Cost[name] = Cost.TryGetValue(name, out var o) ? Mathf.Lerp(o, ms, 0.1f) : ms; }

        void Drain()
        {
            if (G.Events.Count == 0) return;
            _events.Clear(); _events.AddRange(G.Events); G.Events.Clear();
            for (int k = 0; k < _events.Count; k++)
            {
                var e = _events[k]; Pilot?.Saw(in e);
                for (int i = 0; i < Modules.Count; i++) { var m = Modules[i]; try { m.OnEvent(in e); } catch (Exception x) { Oops(m, x); } }
                if (e.Kind == EventKind.EveningEnded || e.Kind == EventKind.UpgradeBought || e.Kind == EventKind.MigrationDone || e.Kind == EventKind.EndingLanded || e.Kind == EventKind.GoalDone) _autosave = Mathf.Max(_autosave, 9f);
            }
        }

        /// Phase and act are watched rather than trusted to events, so a jump from anywhere (loading, tests, the ending) is always handed on.
        void Watch()
        {
            if (G.S.Act != _act)
            {
                Curtain.Freeze();                                 // the last picture, while the views still hold it
                _act = G.S.Act; Art.Need(_act); Await(); foreach (var m in Modules) try { m.OnActChanged(_act); } catch (Exception e) { Oops(m, e); }
                if (G.Phase != _phase) PassPhase();
                Rig.Snap(); Curtain.Reveal(1.9f, 0.1f);
            }
            else if (G.Phase != _phase) PassPhase();
        }
        // The browser fetches each act's pictures when they are needed (Art.cs). Until they are here the canvas stays up and the rules wait; after three failed tries we play on with
        // painted stand-ins, and swap the real ones in when they come. Everywhere else Ready is always true.
        int _await; float _tidy;
        void Await() { _await = Art.Ready(_act) ? 0 : 1; Curtain.Wait = _await == 1; _tidy = 1f; }
        void TickArt()
        {
            Art.Tick(_act, G.S.ActsOpen); if (_tidy > 0 && (_tidy -= Time.unscaledDeltaTime) <= 0) Resources.UnloadUnusedAssets();      // the act before is gone from the screen now
            Hud.OnTheWay(_await == 1 ? Mathf.Min(.99f, Art.Progress(_act)) : 1, Time.unscaledDeltaTime); if (_await == 0) return;
            if (Art.Ready(_act))
            {
                if (_await == 2) Curtain.Freeze(); _await = 0; Curtain.Wait = false; foreach (var m in Modules) Guard(m, "OnActChanged", () => m.OnActChanged(_act)); Rig.Snap(); Curtain.Reveal(1.9f, 0.1f);
            }
            else if (_await == 1 && Art.Failed(_act)) { _await = 2; Curtain.Wait = false; }
        }
        void PassPhase()
        {
            var from = _phase; _phase = G.Phase; if (_phase == Phase.Title) EmptySky();
            foreach (var m in Modules) try { m.OnPhase(from, _phase); } catch (Exception e) { Oops(m, e); }
        }

        /// The title has the tree, the sky and the flock, nothing to gather: what an evening left behind goes at once instead of fading over the name.
        void EmptySky() { G.Things.Clear(); if (Stuff) Guard(Stuff, "OnActChanged", () => Stuff.OnActChanged(_act)); }

        // ---------------------------------------------------------------- things the HUD and the tree may ask for
        /// Start the evening in this act (from the title or the tree).
        public void Fly(ActId act) { G.StartEvening(act); Drain(); Watch(); }
        /// From the title: a new player goes straight out; a returning one goes out too, to where they were.
        public void Begin() { if (G.Phase == Phase.Title) Fly(G.S.Act); }
        /// Forget everything and start again. Options stay.
        public void NewGame()
        {
            Curtain.Freeze(); Saves.Wipe(); G = new Game((ulong)DateTime.UtcNow.Ticks | 1UL); G.VisibleCap = Governor.Cap(Q); _act = G.S.Act; Art.Need(_act); Await(); _phase = G.Phase; _leftAt = 0; Input.Forget(); EmptySky();
            foreach (var m in Modules) { Guard(m, "OnActChanged", () => m.OnActChanged(_act)); Guard(m, "OnPhase", () => m.OnPhase(_phase, _phase)); }
            Paused = false; Rig.Snap(); Curtain.Reveal(1.8f, 0.1f);
        }
        /// Import a save from text. False (and nothing changed) when it cannot be read.
        public bool ImportSave(string text)
        {
            var test = new Game(1); bool ok; try { ok = test.Load(text); } catch { ok = false; } if (!ok) return false;
            Curtain.Freeze(); G.Load(text); G.VisibleCap = Governor.Cap(Q); Input.Forget(); EmptySky(); Watch(); Rig.Snap(); Saves.SaveGame(G); Curtain.Reveal(1.6f, 0.1f); return true;
        }
        public string ExportSave() => G.Save();
        /// Nothing is written before the first evening: a page that was only looked at is not a game to continue, and a notebook we could not read stays as it was until the player really starts again.
        public void SaveNow() { if (_booted && !(G.Phase == Phase.Title && !Saves.Exists && G.S.PlaySeconds <= 0)) Saves.SaveGame(G); }
        public void Quit() { SaveNow(); Saves.SaveOptions(O);
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#elif !UNITY_WEBGL
            Application.Quit();
#endif
        }

        public void SetQuality(Quality q)
        {
            if (q == Q && _booted) { Governor.Apply(q); return; }
            Q = q; Governor.Apply(q); foreach (var m in Modules) Guard(m, "OnQuality", () => m.OnQuality(q));
        }
        void OptionsChanged()
        {
            if (O.QualityChoice >= 0 && (int)Q != O.QualityChoice && !Args.Has("quality")) SetQuality((Quality)Mathf.Clamp(O.QualityChoice, 0, 3));
            AudioListener.volume = Args.Flag("mute") ? 0f : 1f;
            Saves.SaveOptions(O);
        }
        void ApplyLabArgs()
        {
            // lab=6:0,4:0 or lab=PlanarReflection:0 or lab=none
            string s = Args.Get("lab", ""); if (s == "") return;
            if (s == "none") { for (int i = 0; i < 12; i++) O.Lab[i] = false; return; }
            if (s == "all") { for (int i = 0; i < 12; i++) O.Lab[i] = true; return; }
            foreach (var part in s.Split(','))
            {
                var kv = part.Split(':'); int i = int.TryParse(kv[0], out var n) ? n : Enum.TryParse<Tech>(kv[0], true, out var t) ? (int)t : -1;
                if (i >= 0 && i < 12) O.Lab[i] = kv.Length > 1 && kv[1] != "0";
            }
        }

        /// Jump to any state: act, flock, dusk, phase. Used by the address bar, the command line and the capture tool.
        public void ApplyState(Args a)
        {
            var act = a.Enum("act", ActId.Marsh); var phase = a.Enum("phase", Phase.Evening);
            G.DebugSet(act, a.Float("flock", 1), a.Float("dusk", 0.25f), phase); Drain(); Watch(); Rig.Snap();
        }
        /// The capture tool: a fresh state for one picture. Everything a previous picture changed is put back.
        public void Restage(Args a)
        {
            Saves.Off = true; Args = a; Capturing = !a.Flag("hud"); for (int i = 0; i < 12; i++) O.Lab[i] = true; ApplyLabArgs();
            Speed = Mathf.Max(0.01f, a.Float("speed", 1)); Script = null; ScriptTime = 0; Paused = false; Curtain.Clear();
            G = new Game(a.ULong("seed", 7)); var q = a.Enum("quality", Quality.High); if (q != Q) SetQuality(q); else G.VisibleCap = Governor.Cap(q);
            O.TextScale = a.Float("text", 1f); O.ReducedMotion = a.Flag("calm"); O.Touch();
            EmptySky(); ApplyState(a);
        }

        // ---------------------------------------------------------------- the page, the phone, the window
        void Away(bool hidden)
        {
            if (hidden == Hidden) return; Hidden = hidden; AudioListener.pause = hidden;
            if (hidden) { SaveNow(); Saves.SaveOptions(O); _leftAt = Now; }
            else { Input?.Forget(); double s = Now - _leftAt; if (_leftAt > 0 && s > 60 && G != null && !Args.Has("shot")) { G.CreditAway(s); Drain(); } }
        }
        double _leftAt; static double Now => DateTimeOffset.UtcNow.ToUnixTimeSeconds();
        public void OnPageHide() => Away(true);                   // called from the browser
        public void OnPageShow() => Away(false);
        public void OnContextLost() { SaveNow(); }
        void OnApplicationPause(bool p) { if (_booted && !Application.isEditor) Away(p); }
        void OnApplicationFocus(bool f) { if (!_booted || Application.isEditor) return; Focused = f; if (!f) { SaveNow(); Input?.Forget(); } }
        public bool Focused { get; private set; } = true;
        void OnApplicationQuit() { SaveNow(); Saves?.SaveOptions(O); }
        void OnDestroy() { Application.logMessageReceived -= OnLog; if (I == this) I = null; }

        // ---------------------------------------------------------------- nothing one part does may stop the rest
        void Guard(Module m, string what, Action a) { try { a(); } catch (Exception e) { Debug.LogError("FLOW " + m.name + "." + what + " failed"); Oops(m, e); } }
        void Oops(Module m, Exception e) { var t = m.GetType(); _moduleErrors.TryGetValue(t, out int n); _moduleErrors[t] = n + 1; if (n < 3) Debug.LogException(e, m); else Errors++; }
        void Oops(string who, Exception e) { _moduleErrors.TryGetValue(typeof(Game), out int n); _moduleErrors[typeof(Game)] = n + 1; if (n < 3) Debug.LogException(e); else Errors++; }
        void OnLog(string msg, string stack, LogType type)
        {
            if (type != LogType.Exception && type != LogType.Error && type != LogType.Assert) return;
            Errors++; LastError = msg;
        }
    }
}
