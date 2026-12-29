using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    /// The title, the landing, coming back after a while, and the last page.
    public sealed partial class HudView
    {
        // ---------------------------------------------------------------- title: the name over the live scene, and a bird that is already yours
        float _titleMoved; Vector2 _titleWas; bool _titleSeen;
        Scr TitleScreen()
        {
            _titleMoved = 0; _titleSeen = false; var e = Ui.Box().Fill(); bool tall = Tall; float big = tall ? Mathf.Min(W * .158f, 86) : Mathf.Min(H * .175f, W * .088f); var box = Ui.Box().Col(tall ? Align.Center : Align.FlexStart); var at = tall ? TextAnchor.MiddleCenter : TextAnchor.MiddleLeft; if (tall) box.At(0, null, 0).style.top = Length.Percent(11); else { box.At().style.left = Length.Percent(41); box.style.top = Length.Percent(Tiny ? 13 : 20); }
            float keep = Ui.Scale; Ui.Scale = 1; var a = Ui.Over("Ten Thousand", big, Ui.Cream, Face.Title, at, false).Soft(.7f); var b = Ui.Over("Starlings", big * 1.34f, Ui.Cream, Face.Title, at, false).Soft(.7f); Ui.Scale = keep; b.style.marginTop = -big * .34f; b.style.marginLeft = tall ? 0 : big * .02f; var flock = new Sketch((p, w, h) => { for (int i = 0; i < 46; i++) { float u = i / 45f, r = Mathf.Sin(u * Mathf.PI), x = w * (.02f + u * .96f), y = h * (.62f + Mathf.Sin(u * 5.2f + .4f + _t * .22f) * .20f + (Draw.Hash(i) - .5f) * .42f * r); Draw.Bird(p, Ui.Cream.A(.25f + .75f * r), new Vector2(x, y), h * (.035f + .075f * r * Draw.Hash(i * 5 + 1) + .02f), .25f + .5f * Mathf.Abs(Mathf.Sin(_t * (5 + Draw.Hash(i) * 3) + i))); } }, big * 5.6f, big * .62f);
            box.With(new Smudge(.46f, 5).At(-big * .7f, -big * .3f, -big * .7f, -big * .5f), a, b, flock); bool back = Returning; var line = Ui.Over(back ? "Maud has kept your place. " + Ui.Whole(G.S.Flock) + (G.S.Flock < 2 ? " bird." : " birds.") : "", Tiny ? 19 : 26, Ui.Cream, Face.Hand, at); line.style.maxWidth = Mathf.Min(W - 40, 620); if (back) box.Add(line.Top(Tiny ? 2 : 8));
            var hint = Ui.Over(D.Device == LeadDevice.Touch ? "Drag a finger across the sky." : "Move. That one is you.", Tiny ? 19 : 23, Ui.Cream, Face.Italic, at); if (back) { var go = new Btn("Continue", () => D.Begin(), Tiny ? 25 : 30, false, null, true).K("continue"); go.style.alignSelf = tall ? Align.Center : Align.FlexStart; box.Add(go.Top(Tiny ? 8 : 18)); } else box.Add(hint.Top(Tiny ? 4 : 12)); e.Add(box); if (!string.IsNullOrEmpty(D.Saves?.Note)) e.Add(Ui.Over(D.Saves.Note, 15, Ui.CreamDim, Face.Italic, TextAnchor.LowerCenter).At(0, null, 0, 6));
            float t = 0; LeadDevice dev = D.Device; float drawn = 0; return new Scr
            {
                E = e, First = back ? "continue" : null, Tick = dt =>
                {
                    t += dt; drawn += dt; if (drawn > .05f) { drawn = 0; flock.Again(); } if (!back) { hint.Fade(Ui.Ease((t - 1.4f) / 1f) * (.72f + .28f * Mathf.Sin(t * 2.1f))); if (dev != D.Device) { dev = D.Device; hint.text = Say4("Move. That one is you.", "Drag a finger across the sky.", "Arrow keys, or W A S D. That one is you.", "Left stick. That one is you."); } }
                    if (_menus.Count > 0 || D.Curtain != null && D.Curtain.Holding) return; var l = D.Lead; var now = new Vector2(l.X, l.Y); if (!l.Active) { _titleSeen = false; return; } if (!_titleSeen) { _titleSeen = true; _titleWas = now; if (D.Device == LeadDevice.Mouse) return; }
                    float d = Mathf.Min((now - _titleWas).magnitude, 2); _titleWas = now; if (D.PointerOverUi) return; if (back) { if (l.Gather && t > .6f && D.Device != LeadDevice.Pad && D.Device != LeadDevice.Keys) D.Begin(); return; } if (t > .5f) _titleMoved += d + (D.Device == LeadDevice.Keys || D.Device == LeadDevice.Pad ? ((now - new Vector2(G.Flock.CenterX, G.Flock.CenterY)).magnitude > 1.5f ? dt * 8 : 0) : 0) + (l.Gather ? dt * 14 : 0); if (_titleMoved > 5) D.Begin();
                }
            };
        }
        bool Returning => G.S.Evenings > 0 || G.S.Flock > 1.5 || (D.Saves != null && D.Saves.Exists);

        // ---------------------------------------------------------------- the landing: she counts them in. Press anything to be told at once
        Scr SettleScreen()
        {
            var e = Ui.Box().Fill(); bool tight = Tiny || Slim; float pw = tight ? 286 : 360; pw *= Mathf.Lerp(1, Ui.Scale, .75f); pw = Mathf.Min(pw, W - _area.x - _area.width); var page = Ui.Box().Paper("page", 110, 150, 110, 120).Col(); page.At(null, null, null, null, pw); if (Tall) { page.style.left = Length.Percent(50); page.style.marginLeft = -pw / 2; page.style.bottom = 40; } else { page.style.right = Tiny ? 8 : 40; page.style.bottom = Tiny ? 0 : 50; } page.style.paddingLeft = page.style.paddingRight = tight ? 28 : 38; page.style.paddingTop = tight ? 44 : 58; page.style.paddingBottom = tight ? 26 : 42; if (!D.O.ReducedMotion) page.Turn(1.4f); page.pickingMode = PickingMode.Position;
            double birds = G.EveningBirds, seed = G.EveningSeed, mur = G.EveningMurmur; float ht = tight ? 25 : 32; page.Add(Ui.T(G.S.Evenings > 0 ? "Evening " + Ui.Count(G.S.Evenings) + ", home" : "Home", ht * .82f, Ui.InkSoft, Face.Hand)); var rows = new List<(Label l, double v, string w, VisualElement e)>();
            void Row(double v, string one, string many, Icon ic) { if (v < 1 && many != "birds") return; var l = Ui.T("0", ht * 1.12f, Ui.Ink, Face.Hand, TextAnchor.MiddleRight, false); l.style.width = 104 * Ui.Scale; var r = Ui.Box().Row(Align.Center).With(l, Ui.T(Math.Floor(v) == 1 ? one : many, ht * .86f, Ui.Ink, Face.Hand, TextAnchor.MiddleLeft, false).Left(10), Sketch.Of(ic, Ui.InkSoft, ht * .7f).Left(8)); page.Add(r); rows.Add((l, Math.Floor(v), many, r)); }
            Row(birds, "bird came with you", "birds came with you", Icon.Bird); Row(seed, "seed", "seed", Icon.Seed); Row(mur, "murmur", "murmur", Icon.Murmur); page.Add(new Sketch((p, w, h) => { Draw.Line(p, Ui.Ink, 2, new Vector2(4, h * .4f), new Vector2(w * .8f, h * .4f), 8, 1.6f, Mathf.Clamp01((_settleT - 1.6f) * 2)); }, 0, 12)); var total = Ui.T("", ht * 1.5f, Ui.Ink, Face.Hand, TextAnchor.MiddleLeft, false).Fit(pw - 70); page.Add(total); e.Add(page); var skip = Ui.Over(D.Device == LeadDevice.Touch ? "Tap to go on" : "Press anything to go on", 16, Ui.CreamDim, Face.Italic, TextAnchor.MiddleCenter).At(0, null, 0, 4); e.Add(skip); _settleT = 0; bool all = false;
            void Set(float u) { for (int i = 0; i < rows.Count; i++) { float k = Ui.Out((u - .35f - i * .42f) / 1.0f); string s = Ui.Num(Math.Floor(rows[i].v * k + 1e-6)); if (rows[i].l.text != s) rows[i].l.text = s; rows[i].e.Fade(Mathf.Clamp01((u - .2f - i * .42f) / .25f)); } string tt = Ui.Whole(G.S.Flock) + (G.S.Flock < 2 ? " in all" : " in all"); if (total.text != tt) total.text = tt; total.Fade(Mathf.Clamp01((u - 1.8f) / .35f)); if (u < 3) page[page.childCount - 2].MarkDirtyRepaint(); }
            Set(0); return new Scr { E = e, Tick = dt => { _settleT += dt; Set(all ? 9 : _settleT); skip.Fade(Ui.Ease((_settleT - 1) / .6f)); bool press = D.Input != null && D.Input.AnyPress && !D.PointerOverUi || _okPressed; if (press && _settleT > .45f) { if (!all && _settleT < 2.4f) { all = true; page[page.childCount - 2].MarkDirtyRepaint(); } else G.FinishSettling(); } } };
        }
        float _settleT; bool _okPressed = false;

        // ---------------------------------------------------------------- going south, coming back
        Scr MigrationScreen() { var e = Ui.Box().Fill(); return new Scr { E = e }; }

        // ---------------------------------------------------------------- after a while away: choose how to come back
        double _awaySecs; string _awayText; bool _awayDue;
        void StoryEvent(in GameEvent e)
        {
            switch (e.Kind)
            {
                case EventKind.AwayReturn: _awaySecs = e.Value; _awayText = e.Text; _awayDue = true; break;
                case EventKind.EndingLanded: _landed = true; break;
            }
        }
        bool _landed;
        void TickStory(float dt) { if (_awayDue && _menus.Count == 0 && G.Phase != Phase.Ending && G.Phase != Phase.Settling && G.Phase != Phase.Migration && !(D.Curtain != null && D.Curtain.Holding)) { _awayDue = false; if (_awaySecs >= 120 && D.Pilot == null) Open("away", AwayPage); } }
        Scr AwayPage() => Page(_awaySecs > 5400 ? "While you were out" : "Back already", "back", p =>
        {
            p.Add(Ui.T(_awaySecs >= 43200 ? "You were gone for half a day, at least. The birds managed." : "You were gone for " + Ui.Span(_awaySecs) + ". The birds managed.", 24, Ui.Ink, Face.Hand)); p.Add(Ui.T(string.IsNullOrEmpty(_awayText) ? "The evenings you flew went on without you." : _awayText, 17.5f, Ui.Ink).Top(10)); p.Add(Ui.T(G.Phase == Phase.Evening ? "They are still up. Where do you want to come in?" : "The light is about right. Where do you want to come in?", 16.5f, Ui.InkSoft, Face.Italic).Top(10)); bool side = !Slim && W > 640; var row = Ui.Box().Top(12); if (side) row.Row(Align.Stretch); else row.Col();
            Leaf L(string t, string d, Icon ic, string key, Action a) { var c = new Leaf(a) { Key = key }; c.Pad(16, 12); c.Col(); if (side) c.Grow(); c.With(Sketch.Of(ic, Ui.Ink, 34), Ui.T(t, 24, Ui.Ink, Face.Hand), Ui.T(d, 15.5f, Ui.InkSoft)); return c; }
            var x = L("At the front", "Straight out, leading, to " + G.Act.Name + ".", Icon.Fly, "away.fly", () => { CloseAll(); if (G.Phase != Phase.Evening) D.Fly(G.S.Act); }); var y = L("At the tree", "Sit down first. See what they brought.", Icon.Home, "away.tree", () => { CloseAll(); if (G.Phase == Phase.Evening) G.EndEveningEarly(); else if (G.Phase == Phase.Title) { D.Fly(G.S.Act); G.EndEveningEarly(); G.FinishSettling(); } }); if (side) y.style.marginLeft = 12; else y.style.marginTop = 12; row.With(x, y); p.Add(row);
        }, "away.fly", 640);

        // ---------------------------------------------------------------- credits
        static readonly (string head, string body)[] credits =
        {
            ("Ten Thousand Starlings", "A game about being one of them."),
            ("For", "Maud, who counted. And Len, who did the tens."),
            ("Rules, birds, light, words, sound", "Written and built with Claude, by Anthropic, for nearbycoder."),
            ("Every branch, brick, boat and bird", "Modelled and path-traced with bloodshot, then painted over in the engine. No asset packs. No image generators."),
            ("The engine", "Unity 7, with the Universal Render Pipeline and UI Toolkit."),
            ("The letters", "La Belle Aurore, by Kimberly Geswein. Spectral, by Production Type. Sorts Mill Goudy, by Barry Schwartz. All three under the SIL Open Font License."),
            ("The way they fly", "Every bird watches about seven neighbours. That is from the work of the STARFLAG project in Rome, and from Craig Reynolds, whose boids worked it out on paper first."),
            ("The falcon", "He was never going to catch you. He would like it known that he was not trying."),
            ("The real ones", "Starlings have fallen by more than half in Britain since the 1970s. They still gather at dusk, from October to March, over piers and reed beds. Go and look. Take a flask."),
            ("", "Thank you for flying."),
        };
        Scr CreditsScreen(bool page)
        {
            var e = Ui.Box().Fill(); var roll = new Scroll(false); float w = Mathf.Min(W - _area.x - _area.width, 640); roll.At(null, 0, null, page ? 60 : 64, w); roll.style.left = Length.Percent(50); roll.style.marginLeft = -w / 2; e.Add(new Smudge(.55f, 61).At(null, -40, null, -40)); e[0].style.left = Length.Percent(50); e[0].style.width = w * 1.5f; e[0].style.marginLeft = -w * .75f; e.Add(roll); var c = roll.V.contentContainer; c.pickingMode = PickingMode.Position; c.Add(Ui.Gap(H * (page ? .25f : .72f))); int i = 0;
            foreach (var (h, b) in credits) { bool first = i++ == 0; if (first) c.Add(Ui.Over(h, 50, Ui.Cream, Face.Title, TextAnchor.UpperCenter)); else if (h != "") c.Add(Ui.Over(h, 16, Ui.CreamDim, Face.Italic, TextAnchor.UpperCenter)); c.Add(Ui.Over(b, h == "" || first ? 27 : 20, Ui.Cream, h == "" ? Face.Hand : Face.Text, TextAnchor.UpperCenter).Top(first ? 6 : 3)); c.Add(Ui.Gap(first ? 90 : 46)); }
            if (!page) { c.Add(Ui.Over("The last count: " + Ui.Whole(Math.Max(G.S.Flock, G.S.FlockEver)) + ". Evenings: " + Ui.Whole(G.S.Evenings) + ". Near misses: " + Ui.Whole(G.S.FalconDances) + ".", 24, Ui.Cream, Face.Hand, TextAnchor.UpperCenter)); } c.Add(Ui.Gap(H * .42f)); var foot = Ui.Box().At(0, null, 0, 0).Row(Align.Center, Justify.Center, true); if (page) foot.Add(new Btn("Back", () => Back(), 20, false, Icon.Back).K("back")); else { foot.Add(new Btn("Fly on, any evening", () => G.StartEndless(), 21, false, Icon.Fly).K("endless")); } e.Add(foot); float wait = 0, last = 0;
            return new Scr { E = e, Roll = roll, First = page ? "back" : "endless", Veil = page, Tick = dt => { float y = roll.V.scrollOffset.y; if (Mathf.Abs(y - last) > .6f) wait = 1.6f; wait -= dt; if (wait <= 0 && !roll.AtEnd) { roll.By(dt * (D.O.ReducedMotion ? 24 : 34)); y = roll.V.scrollOffset.y; } last = y; } };
        }
    }
}
