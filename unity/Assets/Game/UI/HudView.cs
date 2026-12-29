using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;
namespace Starlings
{
    /// All text and menus. Owned by the UI agent. This file: the panel, layers, safe areas, focus for keys and gamepad, and the stack of pages.
    /// Everything is built from code: UiKit (letters, colours), UiDraw (pen), UiControls (buttons). Parts: HudView.Evening, .Roost, .Story (title, landing, migration, away, credits), .Menus.
    public sealed partial class HudView : Module
    {
        // ---- for the others
        public bool MenuOpen => _menus.Count > 0;                       // a notebook page is over the picture
        public string FocusedPerch { get; private set; } = "";           // the roost being looked at on the tree
        public event Action<int> Clicked;                               // 0 hover, 1 press, 2 refused, 3 nudge, 4 page opens, 5 page closes: for sound
        public bool Hush;                                               // no HUD at all (trailers)

        UIDocument _doc; PanelSettings _panel; VisualElement _root, _safe, _play, _pop, _stage, _cap, _veil, _menu; float _scale = 1, W = 1280, H = 720; int _sw, _sh; Rect _area; float _builtText = -1; bool _builtStrong; bool _keys;   // _keys: the last thing touched was a key or stick, so focus shows
        bool Tall => W < H; bool Tiny => H < 480; bool Slim => W < 560;
        internal float Safe(int side) => side == 0 ? _area.xMin : side == 1 ? _area.yMin : side == 2 ? _area.width : _area.height;

        /// One screen or page: something to show, how it moves, and what "back" does there.
        sealed class Scr { public string Id; public VisualElement E; public Action<float> Tick; public Func<bool> Back; public string First; public Scroll Roll; public float A; public bool Dying, Veil; public Func<int, int, bool> Dir; public Action OnClose; public float Age; public Func<Scr> Again; }
        readonly List<Scr> _menus = new List<Scr>(); Scr _scene; readonly List<Scr> _leaving = new List<Scr>();
        Ctl _focus; readonly Dictionary<string, string> _lastFocus = new Dictionary<string, string>(); readonly List<Ctl> _scan = new List<Ctl>(128);

        public override void Init(Director d)
        {
            base.Init(d); Ui.LoadFonts(); Ui.Scale = Mathf.Clamp(D.O.TextScale, .85f, 1.5f); Ui.Strong = D.O.HighContrastCues;
            var src = Resources.Load<PanelSettings>("UI/Panel"); _panel = src != null ? Instantiate(src) : ScriptableObject.CreateInstance<PanelSettings>(); _panel.name = "Maud's notebook"; if (_panel.themeStyleSheet == null) _panel.themeStyleSheet = Resources.Load<ThemeStyleSheet>("UI/Theme");
            _panel.scaleMode = PanelScaleMode.ConstantPixelSize; _panel.sortingOrder = 50; _panel.clearColor = false;
            var o = new GameObject("Page"); o.SetActive(false); o.transform.SetParent(transform, false); _doc = o.AddComponent<UIDocument>(); _doc.panelSettings = _panel; o.SetActive(true);
            _root = _doc.rootVisualElement; _root.Fill().Dead(); _root.style.unityFontDefinition = Ui.Font(Face.Text); _root.style.color = Ui.Cream;
            _root.focusable = false; _root.RegisterCallback<NavigationMoveEvent>(e => { e.StopPropagation(); _root.focusController?.IgnoreEvent(e); }, TrickleDown.TrickleDown); _root.RegisterCallback<NavigationSubmitEvent>(e => { if (!Typing) e.StopPropagation(); }, TrickleDown.TrickleDown);
            Ctl.Heard = (c, k) => { if (k == 0) return; Clicked?.Invoke(k); };
            Measure(true); D.O.Changed += () => { bool s = Ui.Strong != D.O.HighContrastCues; if (s || Mathf.Abs(_builtText - D.O.TextScale) > .001f) _rebuild = true; };
        }
        bool _rebuild;

        // ---------------------------------------------------------------- size of the page
        /// Design pixels: about a CSS pixel on a phone or laptop, growing with big windows so the words stay the same size to the eye.
        void Measure(bool force)
        {
            int w = Mathf.Max(64, D.Cam ? D.Cam.pixelWidth : Screen.width), h = Mathf.Max(64, D.Cam ? D.Cam.pixelHeight : Screen.height); var sa = Screen.safeArea; if (!force && w == _sw && h == _sh && !_rebuild && sa == _saWas) return; _sw = w; _sh = h; _saWas = sa; _rebuild = false;
            float dpr = 1, dpi = Screen.dpi; if (!D.Capturing && !D.Args.Has("shot")) { if (Application.platform == RuntimePlatform.WebGLPlayer) { float css = WebPage.Wide; dpr = Mathf.Clamp(css > 60 ? w / css : 1, .5f, 4); }   // a phone's browser calls itself a mobile platform too, with a dpi of its own invention
                else if (Application.isMobilePlatform) dpr = Mathf.Clamp((dpi > 60 ? dpi : 320) / 160f, 1, 4.5f); }
            float cw = w / dpr, ch = h / dpr; float shortSide = Mathf.Min(cw, ch); float k = shortSide >= 600 ? Mathf.Clamp(Mathf.Min(ch / 760f, cw / 760f), .9f, 5f) : shortSide < 350 ? Mathf.Max(.72f, shortSide / 350f) : 1; _scale = dpr * k; _panel.scale = _scale; W = w / _scale; H = h / _scale;
            bool real = Screen.width == w && Screen.height == h && sa.width > 1; _area = real ? new Rect(sa.xMin / _scale, (h - sa.yMax) / _scale, (w - sa.xMax) / _scale, sa.yMin / _scale) : new Rect(0, 0, 0, 0); float m = Mathf.Min(W, H) < 480 ? 10 : 20; _area = new Rect(Mathf.Max(m, _area.x + 4), Mathf.Max(m * .7f, _area.y + 2), Mathf.Max(m, _area.width + 4), Mathf.Max(m * .8f, _area.height + 2));
            Build();
        }
        Rect _saWas;
        void Build()
        {
            _builtText = Mathf.Clamp(D.O.TextScale, .85f, 1.5f); Ui.Scale = Mathf.Min(1.6f, _builtText * (Mathf.Min(W, H) < 480 ? 1.2f : 1)); Ui.Strong = D.O.HighContrastCues; string f = _focus != null ? _focus.Key : null; _focus = null; _root.Clear(); _leaving.Clear();
            _safe = Ui.Box().At(_area.x, _area.y, _area.width, _area.height); _play = Ui.Box().Fill(); _pop = Ui.Box().Fill(); _cap = Ui.Box().Fill(); _stage = Ui.Box().Fill(); _veil = Ui.Box().Fill(); _veil.style.backgroundColor = Ui.Plum; _veil.Fade(0); _menu = Ui.Box().Fill();
            _root.With(_pop, _safe, _veil, _menu); _safe.With(_play, _stage, _cap); BuildEvening(); BuildCaptions(); BuildPops();
            string scene = _scene?.Id; _scene = null; if (scene != null) { SetScene(scene); if (_scene != null) { _scene.A = 1; _scene.E.Fade(1); } }
            for (int i = 0; i < _menus.Count; i++) { var m = _menus[i]; var n = m.Again(); n.Again = m.Again; n.A = 1; n.OnClose = m.OnClose; if (m.Roll != null && n.Roll != null) { var at = m.Roll.V.scrollOffset; var nr = n.Roll; nr.V.schedule.Execute(() => nr.V.scrollOffset = at).ExecuteLater(40); } _menus[i] = n; _menu.Add(n.E); n.E.See(i == _menus.Count - 1); }
            if (f != null) _wantFocus = f; _veilA = -1;
        }
        string _wantFocus; float _veilA;
        bool OverUi() { var pt = Pointer.current; if (pt == null || _root.panel == null) return false; var p = pt.position.ReadValue(); var hit = _root.panel.Pick(new Vector2(p.x / _scale, (_sh - p.y) / _scale)); return hit != null && hit != _root; }

        // ---------------------------------------------------------------- every frame
        public override void Tick(float dt)
        {
            if (_root == null) return; float real = dt;
            Measure(false); bool show = !(Hush || (D.Capturing && !D.Args.Flag("hud"))); _root.See(show);
            if (!ReferenceEquals(_argsWas, D.Args)) { _argsWas = D.Args; Stage(D.Args.Get("ui", "")); }
            _t += real; ReadKeys(real);
            if (_scene != null) Run(_scene, real, _menus.Count == 0 ? 1 : .0f);
            for (int i = 0; i < _menus.Count; i++) Run(_menus[i], real, i == _menus.Count - 1 ? 1 : 0);
            for (int i = _leaving.Count - 1; i >= 0; i--) { var s = _leaving[i]; s.A -= real / .22f; s.E.Fade(Ui.Ease(s.A)); if (s.A <= 0 || s.E.parent == null) { s.E.RemoveFromHierarchy(); _leaving.RemoveAt(i); } }
            float v = _menus.Count > 0 && _menus[_menus.Count - 1].Veil ? .62f * (1 - _peek) : 0; if (_menus.Count == 0) _peek = 0; if (_veilA < 0) _veilA = v; _veilA = Mathf.MoveTowards(_veilA, v, real * 3); _veil.Fade(_veilA);
            TickEvening(dt, real); TickCaptions(real); TickPops(dt, real); TickStory(real);
            if (_wantFocus != null) { var c = Find(_wantFocus); if (c != null && c.layout.width > 0) { Focus(c, true); _wantFocus = null; } }
            // Tell the flock when the pointer is on a button.
            D.PointerOverUi = MenuOpen || (show && OverUi());
        }
        float _t; Args _argsWas;
        /// For pictures and tests: ui=pause, settings, controls, lab, save, wipe, credits, away, south, lastone, or a roost id. ui=...,keys shows the focus.
        void Stage(string what)
        {
            while (_menus.Count > 0) Close(); foreach (var l in _leaving) l.E.RemoveFromHierarchy(); _leaving.Clear(); _keys = what.Contains("keys"); _look = null; _cardOpen = false; _place_ = -1; if (_scene != null && G.Phase == Phase.Roost) { SetScene(""); SetScene("roost"); } ClearCaptions(); if (what == "") return;
            switch (what.Split(',')[0]) { case "pause": OpenPause(); break; case "settings": Open("settings", SettingsPage); break; case "controls": Open("controls", ControlsPage); break; case "lab": Open("lab", LabPage); break; case "save": Open("save", SavePage); break; case "wipe": Open("wipe", WipePage); break; case "credits": Open("credits2", () => CreditsScreen(true)); break; case "away": _awaySecs = 21000; _awayText = "Your echoes flew every evening without you. 1,204 seed, 86 murmur."; Open("away", AwayPage); break; case "south": Open("south", SouthPage); break; case "lastone": AskEnding(); break; case "milestone": _mileT = 0; _milestone.text = "1,000"; _milestoneText.text = "Used the comma. I have not needed the comma since 1998."; Say("From the pier you look like handwriting.", false, 9); break; default: var u = Content.Find(what.Split(',')[0]); if (u != null) { D.Tree?.FocusOn(u); Look(u, true); } break; }
            D.Paused = false;
        }
        void Run(Scr s, float dt, float want) { s.Age += dt; if (s.A != want) { s.A = Mathf.MoveTowards(s.A, want, dt / (D.O.ReducedMotion ? .12f : .28f)); s.E.Fade(Ui.Ease(s.A)); } if (want > 0) s.Tick?.Invoke(dt); }

        // ---------------------------------------------------------------- pages
        void SetScene(string id)
        {
            if (_scene != null) { if (_scene.Id == id) return; _scene.OnClose?.Invoke(); if (_scene.E.parent != null) { _leaving.Add(_scene); Kill(_scene.E); } _scene = null; } if (_focus != null && _menus.Count == 0) Focus(null);
            Scr s = id switch { "title" => TitleScreen(), "settle" => SettleScreen(), "roost" => RoostScreen(), "migration" => MigrationScreen(), "credits" => CreditsScreen(false), _ => null }; if (s == null) return;
            s.Id = id; s.E.Fade(0); _stage.Add(s.E); _scene = s; if (s.First != null && _menus.Count == 0) _wantFocus = s.First;
        }
        static void Kill(VisualElement e) { e.pickingMode = PickingMode.Ignore; foreach (var c in e.Children()) Kill(c); }
        void Open(string id, Func<Scr> make, Action onClose = null)
        {
            if (_menus.Count > 0) { var t = _menus[_menus.Count - 1]; if (t.Id == id) return; if (_focus != null) _lastFocus[t.Id] = _focus.Key; } else { if (_focus != null && _scene != null) _lastFocus[_scene.Id] = _focus.Key; _pausedBefore = D.Paused; }
            Focus(null); var s = make(); s.Again = () => { var n = make(); n.Id = id; return n; }; s.Id = id; s.OnClose = onClose; s.E.Fade(0); foreach (var m in _menus) m.E.See(false); _menus.Add(s); _menu.Add(s.E); D.Paused = true; Clicked?.Invoke(4); _wantFocus = s.First ?? "back";
        }
        bool _pausedBefore;
        public bool Back()
        {
            if (_menus.Count == 0) { if (_scene?.Back != null && _scene.Back()) return true; return false; }
            var s = _menus[_menus.Count - 1]; if (s.Back != null && s.Back()) return true; Close(); return true;
        }
        void Close()
        {
            if (_menus.Count == 0) return; Typing = false; var s = _menus[_menus.Count - 1]; _menus.RemoveAt(_menus.Count - 1); _leaving.Add(s); Kill(s.E); Clicked?.Invoke(5); Focus(null); s.OnClose?.Invoke();
            if (_menus.Count > 0) { var t = _menus[_menus.Count - 1]; t.E.See(true); _wantFocus = _lastFocus.TryGetValue(t.Id, out var k) ? k : t.First; } else { D.Paused = _pausedBefore && false; if (_scene != null && _lastFocus.TryGetValue(_scene.Id, out var k)) _wantFocus = k; }
        }
        void CloseAll() { while (_menus.Count > 0) Close(); foreach (var s in _leaving) s.A = Mathf.Min(s.A, .5f); }

        // ---------------------------------------------------------------- focus
        VisualElement Scope => _menus.Count > 0 ? _menus[_menus.Count - 1].E : _scene != null && _scene.Id != "settle" ? _scene.E : null;
        void Collect() { _scan.Clear(); var s = Scope; if (s != null) Gather(s); }
        void Gather(VisualElement e) { if (e.resolvedStyle.display == DisplayStyle.None || e.resolvedStyle.visibility == Visibility.Hidden) return; if (e is Ctl c && c.pickingMode == PickingMode.Position && c.worldBound.width > 1) _scan.Add(c); int n = e.hierarchy.childCount; for (int i = 0; i < n; i++) Gather(e.hierarchy[i]); }
        Ctl Find(string key) { Collect(); foreach (var c in _scan) if (c.Key == key) return c; return key == null && _scan.Count > 0 ? _scan[0] : null; }
        void Focus(Ctl c, bool quiet = false)
        {
            if (_focus == c && (c == null || c.Focused == _keys)) return; if (_focus != null) { _focus.Focused = false; _focus.Look(); } _focus = c; if (c == null) return; c.Focused = _keys; c.Look(); if (_keys) { var s = _menus.Count > 0 ? _menus[_menus.Count - 1] : _scene; s?.Roll?.Show(c); OnFocus?.Invoke(c); if (!quiet) Clicked?.Invoke(0); }
        }
        Action<Ctl> OnFocus;
        void Go(int dx, int dy)
        {
            Collect(); if (_scan.Count == 0) { (_menus.Count > 0 ? _menus[_menus.Count - 1] : _scene)?.Roll?.By(dy * 90); return; }
            if (_focus == null || !_scan.Contains(_focus)) { Focus(Find(_wantFocus) ?? _scan[0]); return; } if (!_focus.Focused) { Focus(_focus); return; }
            if (dx != 0 && _focus.Move(dx)) return; var a = _focus.worldBound; Vector2 o = a.center; Ctl best = null; float bs = float.MaxValue;
            foreach (var c in _scan)
            {
                if (c == _focus) continue; var b = c.worldBound; float along, across; if (dx != 0) { along = dx > 0 ? b.center.x - o.x : o.x - b.center.x; across = Mathf.Max(0, Mathf.Max(b.yMin - a.yMax, a.yMin - b.yMax)) * 2 + Mathf.Abs(b.center.y - o.y) * .6f; } else { along = dy > 0 ? b.center.y - o.y : o.y - b.center.y; across = Mathf.Max(0, Mathf.Max(b.xMin - a.xMax, a.xMin - b.xMax)) * 2 + Mathf.Abs(b.center.x - o.x) * .35f; }
                if (along < 3) continue; float s = along + across * 1.6f; if (s < bs) { bs = s; best = c; }
            }
            if (best != null) Focus(best); else (_menus.Count > 0 ? _menus[_menus.Count - 1] : _scene)?.Roll?.By(dy * 90);
        }
        void Tab(int d) { Collect(); if (_scan.Count == 0) return; int i = _focus == null ? -1 : _scan.IndexOf(_focus); i = i < 0 ? (d > 0 ? 0 : _scan.Count - 1) : (i + d + _scan.Count) % _scan.Count; Focus(_scan[i]); }
        public bool Typing;
        float _hold; Vector2Int _dir;
        void ReadKeys(float dt)
        {
            var kb = Keyboard.current; var pad = Gamepad.current; var ms = Mouse.current; var ts = Touchscreen.current; bool lead = G.Phase == Phase.Evening && _menus.Count == 0; bool nav = _menus.Count > 0 || (_scene != null && !lead);
            if ((ms != null && (ms.delta.ReadValue().sqrMagnitude > 4 || ms.leftButton.wasPressedThisFrame)) || (ts != null && ts.primaryTouch.press.wasPressedThisFrame)) { if (_keys) { _keys = false; if (_focus != null) { _focus.Focused = false; _focus.Look(); } } }
            bool esc = false, start = false, ok = false, tab = false, shift = false; var v = Vector2Int.zero;
            if (kb != null)
            {
                esc = kb.escapeKey.wasPressedThisFrame || kb.backspaceKey.wasPressedThisFrame && !Typing && nav; shift = kb.shiftKey.isPressed;
                if (!Typing) { start = kb.pKey.wasPressedThisFrame && G.Phase != Phase.Ending; tab = kb.tabKey.wasPressedThisFrame; ok = kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame; if (kb.leftArrowKey.isPressed || kb.aKey.isPressed) v.x--; if (kb.rightArrowKey.isPressed || kb.dKey.isPressed) v.x++; if (kb.upArrowKey.isPressed || kb.wKey.isPressed) v.y--; if (kb.downArrowKey.isPressed || kb.sKey.isPressed) v.y++; if (lead && kb.hKey.wasPressedThisFrame) GoHome(); }
            }
            bool bdown = false; if (pad != null)
            {
                bdown = pad.buttonEast.wasPressedThisFrame; start |= pad.startButton.wasPressedThisFrame; ok |= pad.buttonSouth.wasPressedThisFrame; var s = pad.leftStick.ReadValue(); var dp = pad.dpad.ReadValue(); if (s.x < -.5f || dp.x < -.5f) v.x = -1; else if (s.x > .5f || dp.x > .5f) v.x = 1; if (s.y > .5f || dp.y > .5f) v.y = -1; else if (s.y < -.5f || dp.y < -.5f) v.y = 1;
                float r = pad.rightStick.ReadValue().y; if (Mathf.Abs(r) > .2f) (_menus.Count > 0 ? _menus[_menus.Count - 1] : _scene)?.Roll?.By(-r * 900 * dt); if (pad.buttonNorth.wasPressedThisFrame) { if (lead) GoHome(); else if (_scene?.Id == "roost" && _menus.Count == 0) { _keys = true; _treeMode = false; var f = Find("fly"); if (f != null) Focus(f); } }
            }
            if (start) { if (_menus.Count > 0) CloseAll(); else if (G.Phase != Phase.Ending || kb != null) OpenPause(); return; }
            if (esc || (bdown && nav)) { if (!Back() && G.Phase != Phase.Credits) OpenPause(); return; }
            if (!nav) { _dir = Vector2Int.zero; return; }
            if (tab) { _keys = true; Tab(shift ? -1 : 1); return; }
            if (v.x != 0 && v.y != 0) v.y = 0; if (v == Vector2Int.zero) { _dir = v; _hold = 0; }
            else { bool go = false; if (v != _dir) { _dir = v; _hold = .36f; go = true; } else { _hold -= dt; if (_hold <= 0) { _hold = .11f; go = true; } } if (go) { _keys = true; if (!((_menus.Count > 0 ? _menus[_menus.Count - 1] : _scene)?.Dir?.Invoke(v.x, v.y) ?? false)) Go(v.x, v.y); } }
            if (ok && RoostEnter()) { _keys = true; return; }
            if (ok && (_scene == null || _scene.Id != "settle" || _menus.Count > 0)) { _keys = true; if (_focus == null || !_focus.Focused) { var c = _focus ?? Find(_wantFocus ?? (_menus.Count > 0 ? _menus[_menus.Count - 1].First : _scene?.First)); Focus(c); if (c == null) return; if (_scene != null && _scene.Id != "title" && _scene.Id != "roost" && _menus.Count == 0) return; } _focus.Press(); }
        }

        // ---------------------------------------------------------------- phases and events
        public override void OnPhase(Phase from, Phase to)
        {
            if (_root == null) return; if (from != to && _menus.Count > 0) CloseAll();
            SetScene(to switch { Phase.Title => "title", Phase.Settling => "settle", Phase.Roost => "roost", Phase.Migration => "migration", Phase.Credits => "credits", _ => "" });
            EveningPhase(from, to); if (to == Phase.Ending) { ClearCaptions(); ClearPops(); }
        }
        public override void OnActChanged(ActId act) { ClearPops(); if (_scene != null && _scene.Id == "roost") RoostDirty = true; }
        bool RoostDirty;
        public override void OnEvent(in GameEvent e) { if (_root == null) return; EveningEvent(in e); CaptionEvent(in e); PopEvent(in e); RoostEvent(in e); StoryEvent(in e); }
    }
}
