using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    /// Pages of the notebook: pause, settings, controls, the graphics lab, keeping and restoring a save.
    public sealed partial class HudView
    {
        public void OpenPause() { if (_menus.Count > 0) { CloseAll(); return; } Open("pause", PausePage); }

        /// A page over the painting. fill puts things on it; it scrolls when it must.
        Scr Page(string title, string backKey, Action<VisualElement> fill, string first = null, float wide = 560, string backWord = "Back")
        {
            var e = Ui.Box().Fill().Row(Align.Center, Justify.Center); float mw = W - (Slim ? 8 : 40), w = Mathf.Min(mw, wide * Mathf.Lerp(1, Ui.Scale, .6f)), mh = H - (Tiny || Slim ? 8 : 48); var page = Ui.Box().Paper("page", 110, 150, 110, 120).Col(); page.pickingMode = PickingMode.Position; page.style.width = w; page.style.maxHeight = mh; float px = Mathf.Clamp(w * .085f, 28, 58), k = Mathf.Clamp(w / 1024f, .12f, 1.6f); page.style.paddingLeft = page.style.paddingRight = px; page.style.paddingTop = 128 * k + 6; page.style.paddingBottom = 64 * k + 12; if (!D.O.ReducedMotion && !Slim && !Tiny) page.Turn(-.4f);
            var head = Ui.Box().Row(Align.Center, Justify.SpaceBetween); head.style.flexShrink = 0; head.Add(Ui.T(title, Tiny ? 30 : 38, Ui.Ink, Face.Hand)); var back = new Btn("", () => Back(), 20, true, _menus.Count > 0 ? Icon.Back : Icon.Close).K("back"); head.Add(back); var roll = new Scroll(); roll.style.flexGrow = 0; roll.Top(4); fill(roll.V.contentContainer); page.With(head, roll); e.Add(page); return new Scr { E = e, Roll = roll, Veil = true, First = first ?? "back" };
        }

        Scr PausePage() => Page("A pause", "back", p =>
        {
            void Big(string s, string key, Action a) { var b = new Btn(s, a, 25, true, null, false, Face.Text).K(key); b.style.alignSelf = Align.FlexStart; b.style.minHeight = 48; p.Add(b); } var ph = G.Phase; Big(ph == Phase.Title ? "Back to the pier" : "Carry on", "on", () => CloseAll()); if (ph == Phase.Evening) Big("Go home for the night", "home", () => { CloseAll(); GoHome(); });
            Big("Settings", "settings", () => Open("settings", SettingsPage)); Big("How to fly", "controls", () => Open("controls", ControlsPage)); Big("Graphics lab", "lab", () => Open("lab", LabPage)); Big("Keep or restore a save", "save", () => Open("save", SavePage)); Big("Credits", "credits", () => Open("credits2", () => CreditsScreen(true)));
#if !UNITY_WEBGL && !UNITY_ANDROID && !UNITY_IOS
            Big("Leave", "quit", () => D.Quit());
#endif
            p.Add(Ui.T(Tally(), 19, Ui.InkSoft, Face.Hand).Top(12));
        }, "on", 470);
        string Tally() { var s = G.S; if (s.Evenings == 0) return "Page one."; string t = Ui.Whole(s.Flock) + (s.Flock < 2 ? " bird" : " birds") + ", " + Ui.Count(s.Evenings) + (s.Evenings == 1 ? " evening" : " evenings") + ", " + Ui.Span(s.PlaySeconds) + " of looking up."; if (s.FalconDances > 0) t += " The falcon has missed " + (s.FalconDances == 1 ? "once." : Ui.Count(s.FalconDances) + " times."); return t; }

        Scr SettingsPage() => Page("Settings", "back", p =>
        {
            bool n = Slim; var o = D.O; void Head(string s, bool first = false) => p.Add(Ui.T(s, 25, Ui.Rose, Face.Hand).Top(first ? 2 : 14)); string Pct(float v) => Mathf.RoundToInt(v * 100) + "%"; void Done() => o.Touch();
            Head("Sound", true); p.Add(new Slide("Everything", null, () => o.Master, v => { o.Master = v; Done(); }, 0, 1, .05f, Pct, n).K("s.master")); p.Add(new Slide("Music", null, () => o.Music, v => { o.Music = v; Done(); }, 0, 1, .05f, Pct, n)); p.Add(new Slide("Birds and effects", null, () => o.Sfx, v => { o.Sfx = v; Done(); }, 0, 1, .05f, Pct, n)); p.Add(new Slide("Wind and water", null, () => o.Ambience, v => { o.Ambience = v; Done(); }, 0, 1, .05f, Pct, n));
            Head("Picture"); p.Add(new Pick("Quality", "Automatic follows how your machine is doing.", new[] { "Automatic", "Low", "Medium", "High", "Ultra" }, () => o.QualityChoice + 1, v => { o.QualityChoice = v - 1; Done(); }, n)); p.Add(new Slide("Text size", null, () => o.TextScale, v => { o.TextScale = v; Done(); }, .85f, 1.5f, .05f, Pct, n, true).K("s.text"));
#if !UNITY_ANDROID && !UNITY_IOS
            p.Add(new Tick("Full screen", null, () => Screen.fullScreen, v => Screen.fullScreen = v));
#endif
            p.Add(new Tick("Numbers by the flock", "What you just gained, written where it happened.", () => o.ShowNumbers, v => { o.ShowNumbers = v; Done(); }));
            Head("Comfort"); p.Add(new Slide("Camera shake", null, () => o.Shake, v => { o.Shake = v; Done(); }, 0, 1, .1f, Pct, n)); p.Add(new Tick("Less movement", "Calmer camera, no swaying pages.", () => o.ReducedMotion, v => { o.ReducedMotion = v; Done(); })); p.Add(new Tick("No flashes", "Lightning and waves of light are softened.", () => o.NoFlashes, v => { o.NoFlashes = v; Done(); })); p.Add(new Tick("Stronger cues", "Bolder marks and darker shadows behind words. Nothing relies on colour alone.", () => o.HighContrastCues, v => { o.HighContrastCues = v; Done(); }));
            Head("Starting over"); var b = new Btn("Tear out every page", () => Open("wipe", WipePage), 18, true).K("s.wipe"); b.style.alignSelf = Align.FlexStart; p.Add(b);
        }, "s.master", 600);

        Scr WipePage() => Page("Tear it all out?", "back", p =>
        {
            p.Add(Ui.T("Every bird, every roost, every evening. The count goes back to one. Your settings stay. This cannot be undone.", 18, Ui.Ink)); var r = Ui.Box().Row(Align.Center, Justify.FlexStart, true).Top(16); var no = new Btn("Keep the notebook", () => Back(), 21, true, null, true).K("wipe.no"); r.Add(no); var yes = new Btn("Hold to tear it out", null, 18, true, null, false, Face.Bold, Ui.Rose).K("wipe.yes"); float held = 0; bool gone = false; r.Add(yes.Left(20)); var bar = new Sketch((g, w, h) => Draw.Line(g, Ui.Rose, 4, new Vector2(2, h / 2), new Vector2(w - 2, h / 2), 4, 1.4f, Mathf.Clamp01(held)), 200, 12); p.With(r, bar.Top(6)); bool pressed = false; yes.Act = () => pressed = true;
            p.schedule.Execute(() => { if (gone) return; var kb = UnityEngine.InputSystem.Keyboard.current; var pad = UnityEngine.InputSystem.Gamepad.current; bool key = yes.Focused && (kb != null && (kb.enterKey.isPressed || kb.spaceKey.isPressed) || pad != null && pad.buttonSouth.isPressed); if (yes.Down || (pressed && key)) held += .03f; else { held = Mathf.Max(0, held - .06f); pressed = false; } bar.Again(); if (held >= 1) { gone = true; CloseAll(); _actSeen = -1; _hintShown.Clear(); _roostLine = ""; _place_ = -1; _look = null; D.NewGame(); } }).Every(33);
        }, "wipe.no", 520);

        Scr ControlsPage() => Page("How to fly", "back", p =>
        {
            p.Add(Ui.T("They follow where you are thinking. Slow, and they pool. Flick, and they whip round after you.", 17.5f, Ui.Ink)); void R(string what, string how) { var r = Ui.Box().Pad(0, 7); if (Slim) r.Col(); else r.Row(Align.FlexStart); var a = Ui.T(what, 17, Ui.Ink, Face.Bold); if (!Slim) a.style.width = 150 * Ui.Scale; a.style.flexShrink = 0; var b = Ui.T(how, 17, Ui.InkSoft); b.style.flexShrink = 1; if (!Slim) b.style.flexGrow = 1; if (!Slim) b.style.flexBasis = 0; r.With(a, b); r.Add(new Sketch((g, w, h) => Draw.Line(g, Ui.Ink.A(.13f), 1, new Vector2(0, h - 1), new Vector2(w, h - 1), 5, .8f)).At(0, null, 0, 0, null, 3)); p.Add(r); }
            void H(string s) => p.Add(Ui.T(s, 25, Ui.Rose, Face.Hand).Top(12)); H("Leading"); R("Mouse", "Move it. Hold a button to bring everyone in close."); R("Touch", "Drag. The flock flies just above your finger. Rest your finger, or add a second one, to bring everyone in close."); R("Keys", "Arrows or W A S D. Hold space to bring everyone in close. H goes home."); R("Gamepad", "Left stick. Hold A or the right trigger to bring everyone in close. Y goes home.");
            H("Shapes"); R("A ball", "Hold close. The falcon cannot choose."); R("A ribbon", "One long fast line. It fits through gaps."); R("A sheet", "Sweep slowly from side to side. Wide and flat, it leans on the weather."); R("A spiral", "Go round and round. It finds warm air."); R("A bloom", "Hold close, then let go and burst out."); H("Pages"); R("Pause", "Escape or P. Start on a gamepad. The three sliders in the corner."); R("Round the tree", "Point and press, or use the arrows or stick. Enter or A takes what you are looking at. Tab goes to the other things on the page."); R("Back", "Escape, backspace, or B.");
        }, "back", 640);

        static readonly string[] labName = { "Brush noise", "Raised paint", "Shine and matt", "Dark corners", "Soft shadows", "Light through things", "The water's copy", "Light under water", "Edge light", "Mist", "Glow", "Film colours" };
        static readonly string[] labSay = { "Procedural noise. No colour is ever flat.", "Normal maps. Ridges of paint catch the low sun.", "Roughness maps. Wet mud shines, reeds do not.", "Ambient occlusion. Where the light cannot quite get to.", "Soft directional shadows, falling towards you.", "Subsurface scattering. Reeds, wings and leaves, lit from behind.", "Planar reflection. The whole scene, drawn again upside down.", "Caustics. Ripples of light under the pier.", "Fresnel rim light. The last of the sun round every edge.", "Volumetric fog. The distance, and the shafts of light in it.", "Emissive bloom. Lamps, windows, the sun itself.", "ACES tone mapping. How a camera would forgive it." };
        Scr LabPage() => Page("Graphics lab", "back", p =>
        {
            var o = D.O; p.Add(Ui.T("Twelve ways the picture is made. Turn one off and see what it was doing. Hold on to Look to see the scene without the page.", 16.5f, Ui.Ink)); var ticks = new List<Tick>(); var r = Ui.Box().Row(Align.Center, Justify.FlexStart, true); r.Add(new Btn("All on", () => { for (int i = 0; i < 12; i++) o.Lab[i] = true; o.Touch(); foreach (var t in ticks) t.Refresh(); }, 18, true).K("lab.all")); r.Add(new Btn("All off", () => { for (int i = 0; i < 12; i++) o.Lab[i] = false; o.Touch(); foreach (var t in ticks) t.Refresh(); }, 18, true).K("lab.none").Left(14)); var peek = new Btn("Look", null, 18, true).K("lab.look"); r.Add(peek.Left(14)); p.Add(r); var hold = peek; float a = 1; p.schedule.Execute(() => { var kb = UnityEngine.InputSystem.Keyboard.current; var pad = UnityEngine.InputSystem.Gamepad.current; bool look = hold.Down || hold.Focused && (kb != null && (kb.enterKey.isPressed || kb.spaceKey.isPressed) || pad != null && pad.buttonSouth.isPressed); a = Mathf.MoveTowards(a, look ? .04f : 1, .12f); if (_menus.Count > 0 && _menus[_menus.Count - 1].Id == "lab" && _menus[_menus.Count - 1].A >= 1) { _menus[_menus.Count - 1].E.Fade(a); _peek = 1 - a; } }).Every(16);
            for (int i = 0; i < 12; i++) { int k = i; var t = new Tick((i + 1) + ". " + labName[i], labSay[i], () => o.Lab[k], v => { o.Lab[k] = v; o.Touch(); }); t.K("lab." + i); ticks.Add(t); p.Add(t); }
        }, "lab.all", 620);
        float _peek;

        // ---------------------------------------------------------------- a save as text
        Scr SavePage() => Page("Keep a copy", "back", p =>
        {
            p.Add(Ui.T("The game saves itself. This is for moving house: copy the text, keep it somewhere, and paste it in on another machine.", 17, Ui.Ink)); var say = Ui.T(" ", 16.5f, Ui.Moss, Face.Bold); var r = Ui.Box().Row(Align.Center, Justify.FlexStart, true).Top(8); TextField f = null; r.Add(new Btn("Copy my save", () => { string s = D.ExportSave(); WebPage.Copy(s); f?.SetValueWithoutNotify(s); say.style.color = Ui.Moss; say.text = "Copied. " + Ui.Whole(s.Length) + " letters, most of them birds."; }, 20, true, null, true).K("save.copy")); p.Add(r);
            p.Add(Ui.T("Bring one back", 25, Ui.Rose, Face.Hand).Top(16)); f = new TextField { multiline = true, value = "", isDelayed = false }; f.style.height = 104; f.style.marginTop = 4; f.maxLength = 200000; var q = f.Q(className: "unity-base-text-field__input"); foreach (var v in new VisualElement[] { f, q }) if (v != null) { v.style.unityFontDefinition = Ui.Font(Face.Text); v.style.fontSize = 14 * Ui.Scale; v.style.color = Ui.Ink; } f.selectAllOnFocus = true; f.RegisterCallback<FocusInEvent>(_ => Typing = true); f.RegisterCallback<FocusOutEvent>(_ => Typing = false); p.Add(f);
            var r2 = Ui.Box().Row(Align.Center, Justify.FlexStart, true).Top(6); r2.Add(new Btn("Paste", () => { string s = PasteText(); if (string.IsNullOrEmpty(s)) { say.style.color = Ui.Rose; say.text = "Nothing on the clipboard I am allowed to read. Paste into the box instead."; } else { f.value = s; say.text = " "; } }, 18, true).K("save.paste")); r2.Add(new Btn("Use this one", () => { string s = (f.value ?? "").Trim(); if (s.Length < 8) { say.style.color = Ui.Rose; say.text = "The box is empty."; return; } if (D.ImportSave(s)) { CloseAll(); _shown = Math.Floor(G.S.Flock); _countWas = -1; _look = null; _place_ = -1; if (_scene != null) { string id = _scene.Id; SetScene(""); SetScene(id); } } else { say.style.color = Ui.Rose; say.text = "I cannot read that. Nothing has been changed."; } }, 18, true).K("save.use").Left(16)); p.With(r2, say.Top(8));
        }, "save.copy", 580);
#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern string TtsUiPaste(string ask);
        static string PasteText() => TtsUiPaste("Paste your save here");
#else
        static string PasteText() => GUIUtility.systemCopyBuffer;
#endif
    }
}
