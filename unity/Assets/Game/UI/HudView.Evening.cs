using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    /// While the flock is out: Maud's count on a torn corner of her notebook, a sun going down on a line, and very little else.
    public sealed partial class HudView
    {
        VisualElement _corner, _money, _sky, _home; Label _count, _place, _seed, _murmur, _north, _goalName, _hint; Sketch _tally, _dial, _goal, _seedIcon, _murmurIcon; VisualElement _northRow, _hintBox, _goalBox; Btn _homeBtn, _gear; Label _milestone, _milestoneText; VisualElement _mile;
        double _shown = 1, _shownSeed, _shownMurmur; int _countWas = -1; long _seedWas = -1, _murmurWas = -1, _northWas = -1; float _kick, _seedKick, _murmurKick, _playA, _mileT = -1, _newStroke = 1; float _duskWas = -1, _goalWas = -1, _goalKick; int _goalAct = -1;

        void BuildEvening()
        {
            _countWas = -1; _seedWas = _murmurWas = _northWas = -1; _duskWas = _goalWas = -1; _goalAct = -1; float s = Ui.Scale; bool tight = Tiny || Slim;
            // The corner of the page. It is stuck to the very corner of the screen, outside the safe margin.
            float cw = (tight ? 178 : 268) * Mathf.Lerp(1, s, .8f), ch = cw * .545f; _corner = Ui.Box().At(-_area.x - 2, -_area.y - 2, null, null, cw + _area.x, ch + _area.y); var paper = Ui.Box().Fill(); var t = Ui.Pic("corner"); if (t != null) { paper.style.backgroundImage = new StyleBackground(t); paper.style.backgroundSize = new BackgroundSize(Length.Percent(100), Length.Percent(100)); } else paper.style.backgroundColor = Ui.Hex(0xE9DDC2);
            _corner.Add(paper); _corner.style.transformOrigin = new TransformOrigin(0, 0); float px = _area.x + (tight ? 4 : 6), py = _area.y;
            _place = Ui.T("", tight ? 15 : 18, Ui.InkSoft, Face.Hand, TextAnchor.UpperLeft, false).At(px, py - (tight ? 4 : 6)).Fit(cw - (tight ? 40 : 62)); _count = Ui.T("1", tight ? 44 : 68, Ui.Ink, Face.Hand, TextAnchor.UpperLeft, false).At(px, py + (tight ? 2 : 1) * s); _count.style.transformOrigin = new TransformOrigin(Length.Percent(0), Length.Percent(80)); _count.style.letterSpacing = 0; Long(false);
            _tally = new Sketch(PaintTally).At(px, py + (tight ? 56 : 90) * Mathf.Lerp(1, s, .95f), null, null, cw - (tight ? 46 : 66), tight ? 20 : 26); _corner.With(_place, _count, _tally); _play.Add(_corner);
            // Seed and murmur, top right, beside the way out.
            _money = Ui.Box().At(null, 0, tight ? 48 : 58, null).Row(Align.Center, Justify.FlexEnd); _money.Add(new Smudge(.46f, 4).At(-34, -16, -26, -16));
            _seed = Ui.Over("0", Slim ? 16 : tight ? 18 : 23, Ui.Cream, Face.Bold, TextAnchor.MiddleLeft, false); _murmur = Ui.Over("0", Slim ? 16 : tight ? 18 : 23, Ui.Cream, Face.Bold, TextAnchor.MiddleLeft, false); _north = Ui.Over("0", Slim ? 16 : tight ? 18 : 23, Ui.Cream, Face.Bold, TextAnchor.MiddleLeft, false); float ic = (tight ? 21 : 27) * Mathf.Lerp(1, s, .7f);
            _seedIcon = Sketch.Of(Icon.Seed, Ui.Hex(0xFFE3A6), ic, true); _murmurIcon = Sketch.Of(Icon.Murmur, Ui.Hex(0xE6D8FF), ic, true); _northRow = Ui.Box().Row().With(Sketch.Of(Icon.North, Ui.Sky, ic * .9f, true), _north.Left(5)).Left(Slim ? 8 : tight ? 12 : 22);
            _money.With(Ui.Box().Row().With(_seedIcon, _seed.Left(5)), Ui.Box().Row().With(_murmurIcon, _murmur.Left(6)).Left(Slim ? 8 : tight ? 12 : 22), _northRow); _money.style.height = 46; _play.Add(_money);
            if (W < 440) { _money.style.flexDirection = FlexDirection.Column; _money.style.alignItems = Align.FlexEnd; _money.style.justifyContent = Justify.FlexStart; _money.style.height = StyleKeyword.Auto; _money.style.top = 9; _money[2].style.marginLeft = _northRow.style.marginLeft = 0; }   // big sums would run into the page: one under the other
            _gear = new Btn("", OpenPause, tight ? 20 : 22, false, Icon.Gear).K("gear").At(null, 0, -4); _play.Add(_gear);
            // The sun going down on a thin line, and the wonder underneath it.
            float dw = Slim ? W - _area.x - _area.width : Mathf.Clamp(W - 2 * cw - (Tiny ? 84 : 40), 280, 660); float top = Slim ? ch + 6 : 0; _sky = Ui.Box().At(null, top, null, null).Col(Align.Center); if (Slim) { _sky.style.left = 0; _sky.style.right = 0; } else { _sky.style.left = Length.Percent(50); _sky.style.marginLeft = -dw / 2 + (Tiny ? 4 : 0); _sky.style.width = dw; }
            _dial = new Sketch(PaintDial, Slim ? 150 : 190, tight ? 30 : 38); _goalBox = Ui.Box().Col(Align.Center); _goalBox.style.width = Length.Percent(100); _goalName = Ui.Over("", tight ? 16 : 18.5f, Ui.Cream, Face.Text, TextAnchor.MiddleCenter).Soft(.95f); _goalName.style.maxWidth = Length.Percent(100); var goalLine = Ui.Box().With(new Smudge(.66f, 9).At(-46, tight ? -34 : -44, -46, -26), _goalName); goalLine.style.maxWidth = Length.Percent(100); _goal = new Sketch(PaintGoal, Slim ? 190 : 230, 14); _goalBox.With(goalLine, _goal); _sky.With(_dial, _goalBox); _play.Add(_sky);
            // A hint, once, if it is needed.
            _hint = Ui.Over("", tight ? 18 : 21, Ui.Cream, Face.Text, TextAnchor.MiddleCenter); _hintBox = Ui.Box().At(0, null, 0, Slim ? 66 : Tiny ? 40 : 74).Col(Align.Center); _hint.style.maxWidth = Mathf.Min(560, W - 40); var hb = Ui.Box().With(new Smudge(.76f, 21).At(-64, -26, -64, -26), _hint); _hintBox.Add(hb); _hintBox.Fade(0); _play.Add(_hintBox);
            _homeBtn = new Btn("Go home", GoHome, tight ? 17 : 19, false, Icon.Home).K("home").At(null, null, 0, -4); _play.Add(_homeBtn);
            // Big round numbers.
            _mile = Ui.Box().At(0, Slim ? 190 : Tiny ? 96 : 150, 0).Col(Align.Center); _milestone = Ui.Over("", tight ? 58 : 92, Ui.Cream, Face.Hand, TextAnchor.MiddleCenter, false); _milestoneText = Ui.Over("", tight ? 18 : 22, Ui.Cream, Face.Italic, TextAnchor.MiddleCenter); _milestoneText.style.maxWidth = Mathf.Min(620, W - 40);
            var mb = Ui.Box().Col(Align.Center).With(new Smudge(.5f, 33).At(-90, -26, -90, -26), _milestone, new Sketch((p, w, h) => { float u = Ui.Out((_mileT - .35f) / .7f); Draw.Line(p, Ui.Plum.A(.5f), 5, new Vector2(4, h * .5f + 1.5f), new Vector2(w - 4, h * .5f + 1), 3, 2.4f, u); Draw.Line(p, Ui.Gold, 2.6f, new Vector2(4, h * .5f), new Vector2(w - 4, h * .5f), 3, 2.4f, u); }, tight ? 130 : 210, 12).Name("line"), _milestoneText.Top(4)); _mile.Add(mb); _mile.Fade(0); _play.Add(_mile);
            _play.Fade(_playA);
        }

        // ---------------------------------------------------------------- drawing
        void PaintTally(Painter2D p, float w, float h)
        {
            int n = Mathf.Min(60, Mathf.FloorToInt((float)_shown + .001f)); float fade = G.S.Flock > 60 ? Mathf.Clamp01(1 - (float)(_shown - 60) / 12) : 1; if (fade <= 0) { Draw.Line(p, Ui.Ink.A(.55f), 2, new Vector2(2, 5), new Vector2(Mathf.Min(w, _count.layout.width + 12), 4), 12, 1.6f); return; }
            float gap = Mathf.Min(6.2f, (w - 4) / (6 * 5.6f)), hh = h * .74f, x = 3; var c = Ui.Ink.A(.86f * fade); float lw = Mathf.Clamp(gap * .3f, 1.1f, 2f); int perRow = 30; int rows = Mathf.CeilToInt(n / (float)perRow); if (rows > 1) hh = h * .46f;
            for (int i = 0; i < n; i++)
            {
                int row = i / perRow, k = i % perRow; int g = k / 5, m = k % 5; float gx = x + g * gap * 5.6f, y = 2 + row * (hh + 3), u = i == n - 1 ? Mathf.Clamp01(_newStroke) : 1; float j = Draw.Hash(i * 7) - .5f, q = Draw.Hash(i * 13 + 1) - .5f;
                if (m < 4) Draw.Line(p, c, lw, new Vector2(gx + m * gap + j * 1.6f, y + q * 2), new Vector2(gx + m * gap + q * 2.2f - 1, y + hh + j * 2), i, .5f, u); else Draw.Line(p, c, lw, new Vector2(gx - gap * .7f, y + hh * .80f + j * 2), new Vector2(gx + gap * 3.7f, y + hh * .14f + q * 2), i, .7f, u);
            }
        }
        void PaintDial(Painter2D p, float w, float h)
        {
            float d = Mathf.Clamp01(_duskWas), y = h * .70f, r = h * .235f; var line = Ui.Cream.A(.9f); float x = Mathf.Lerp(w * .22f, w * .72f, d), sy = Mathf.Lerp(r * 1.05f + 1, y + r * 1.15f, Mathf.Clamp01(d * 1.02f)); var sun = Color.Lerp(Ui.Hex(0xFFE0A0), Ui.Hex(0xFF8A5A), Mathf.Clamp01(d * 1.15f));
            Draw.Line(p, Ui.Plum.A(.45f), 3.4f, new Vector2(2, y + 1.2f), new Vector2(w - 2, y + 1.2f), 2, .7f); float up = y - sy; // how much is above the line
            if (up > -r) { p.fillColor = sun; p.BeginPath(); if (up >= r) p.Arc(new Vector2(x, sy), r, 0, 360); else { float a = Mathf.Asin(Mathf.Clamp(up / r, -1, 1)) * Mathf.Rad2Deg; p.Arc(new Vector2(x, sy), r, 180 - a, 360 + a); p.ClosePath(); } p.Fill(); for (int i = 0; i < 3; i++) { float k = Mathf.Clamp01(1 - Mathf.Abs(up) / (r * 5)) * .8f; float ww = r * (1.1f - i * .28f); Draw.Line(p, sun.A(k * (.8f - i * .2f)), 1.6f, new Vector2(x - ww, y + 3.4f + i * 3), new Vector2(x + ww, y + 3.4f + i * 3), i, .4f); } }
            else { float k = Mathf.Clamp01((d - .94f) * 14); Draw.Sign(p, Icon.Moon, Ui.Cream.A(k), new Vector2(w * .30f, y - r * 1.5f), r * 2.1f); }
            for (int i = 0; i < 5; i++) { float k = Mathf.Clamp01((d - .55f - i * .07f) * 6); if (k > 0) Draw.Dot(p, Ui.Cream.A(k * .85f), new Vector2(w * (.44f + Draw.Hash(i + 3) * .5f), 2 + Draw.Hash(i + 19) * y * .55f), .9f + Draw.Hash(i) * .7f); }
            Draw.Line(p, line, 1.5f, new Vector2(2, y), new Vector2(w - 2, y), 2, .7f);
        }
        void PaintGoal(Painter2D p, float w, float h)
        {
            float g = Mathf.Clamp01(_goalWas), y = h * .5f; Draw.Line(p, Ui.Plum.A(.5f), 5.5f, new Vector2(3, y + 1), new Vector2(w - 3, y + 1), 41, 1.1f); Draw.Line(p, Ui.Cream.A(.55f), 1.3f, new Vector2(3, y), new Vector2(w - 3, y), 41, 1.1f); if (g > .003f) Draw.Line(p, g >= .999f ? Ui.Gold : Ui.Hex(0xFFDFA8), 4.2f + _goalKick * 2, new Vector2(3, y), new Vector2(w - 3, y), 41, 1.1f, g);
            for (int i = 0; i <= 4; i++) { float x = 3 + (w - 6) * i / 4f; Draw.Line(p, Ui.Cream.A(.6f), 1.2f, new Vector2(x, y - 4), new Vector2(x + .5f, y + 4), i + 60, .3f); }
            if (g > .003f && g < .999f) Draw.Bird(p, Ui.Cream, new Vector2(3 + (w - 6) * g, y - 1), 7, .5f);
        }

        // ---------------------------------------------------------------- moving
        void TickEvening(float dt, float real)
        {
            var ph = G.Phase; bool on = ph == Phase.Evening || ph == Phase.Settling || ph == Phase.Roost; bool fly = ph == Phase.Evening; float want = on && _menus.Count == 0 ? 1 : ph == Phase.Title && _menus.Count == 0 ? .999f : on ? .0f : 0;
            _playA = Mathf.MoveTowards(_playA, want, real / (want > _playA ? .7f : .3f)); _play.Fade(Ui.Ease(_playA)); bool title = ph == Phase.Title; _corner.See(!title); _money.See(on && (fly || ph != Phase.Settling)); _sky.See(fly); _hintBox.See(fly); _homeBtn.See(fly && (G.S.Evenings > 0 || G.EveningT > 20)); _gear.See(ph != Phase.Migration && ph != Phase.Credits && ph != Phase.Ending); if (_playA <= 0) return;
            // the count
            double c = Math.Floor(G.S.Flock + 1e-6); double gap = c - _shown; if (Math.Abs(gap) > 0) { double step = Math.Max(real * 9, Math.Abs(gap) * (1 - Math.Exp(-real * 5))); _shown = Math.Abs(gap) <= step ? c : _shown + Math.Sign(gap) * step; } int shown = (int)Math.Floor(_shown + 1e-6);
            if (shown != _countWas) { bool up = shown > _countWas && _countWas >= 0; _countWas = shown; _count.text = Ui.Whole(shown); if (shown >= 1000 != _long) Long(shown >= 1000); if (up) { _kick = 1; _newStroke = 0; } _tally.Again(); string place = PlaceLine(); if (_place.text != place) _place.text = place; }
            if (_newStroke < 1) { _newStroke += real * 5; if (_shown < 75) _tally.Again(); } _kick = Mathf.MoveTowards(_kick, 0, real * 3.2f); float kk = _kick * _kick * (D.O.ReducedMotion ? 0 : 1); _count.Zoom(1 + kk * .10f).Turn(-1.5f - kk * 2f);
            Total(_seed, ref _shownSeed, G.S.Seed, ref _seedWas, ref _seedKick, _seedIcon, real); Total(_murmur, ref _shownMurmur, G.S.Murmur, ref _murmurWas, ref _murmurKick, _murmurIcon, real); long nn = (long)G.S.North; if (nn != _northWas) { _northWas = nn; _north.text = Ui.Num(nn); _northRow.See(nn > 0 || G.S.Migrations > 0); }
            if (!fly) { Milestone(real); return; }
            float du = Mathf.Clamp01(G.Dusk01); if (Mathf.Abs(du - _duskWas) > .0025f) { _duskWas = du; _dial.Again(); }
            float go = G.Goal01; _goalKick = Mathf.MoveTowards(_goalKick, 0, real * 1.6f); if (Mathf.Abs(go - _goalWas) > .0015f || _goalKick > 0) { if (go > _goalWas + .01f && _goalWas >= 0) _goalKick = 1; _goalWas = _goalWas < 0 ? go : Mathf.MoveTowards(_goalWas, go, real * .5f); _goal.Again(); }
            int part = GoalPart(), key = (int)G.S.Act * 64 + (G.S.GoalsDone[(int)G.S.Act] ? 32 : 0) + part; _goalSwap = Mathf.MoveTowards(_goalSwap, 1, real * 2.6f); _goalName.Fade(Ui.Ease(_goalSwap)); if (key != _goalAct) { _goalAct = key; bool done = G.S.GoalsDone[(int)G.S.Act]; string gt = done ? G.Act.Goal + ". Done." : part > 0 ? _goalParts[part - 1] : G.Act.Goal + "."; _goalName.text = gt ?? ""; _goalSwap = 0; _goalName.Fade(0); _goal.See(!done); }
            bool first = G.S.Evenings <= 1 && G.S.Act == ActId.Marsh && G.S.Flock < 6; _goalBox.Fade(first ? 0 : Ui.Ease((G.EveningT - 3) / 2));
            Hints(dt, real); Milestone(real);
        }
        /// Four figures and a comma are written a little smaller and lower, so they stay clear of the name of the place.
        bool _long; void Long(bool on) { _long = on; bool tight = Tiny || Slim; _count.style.fontSize = (tight ? on ? 37 : 44 : on ? 58 : 68) * Ui.Scale; _count.style.top = _area.y + (tight ? on ? 8 : 3 : on ? 13 : 5) * Ui.Scale; }
        /// The goal for a while, then what to do about it, one sentence at a time: one short line is all anybody reads while flying.
        readonly List<string> _goalParts = new List<string>(); int _goalPartsAct = -1; float _goalSwap;
        int GoalPart()
        {
            if (_goalPartsAct != (int)G.S.Act) { _goalPartsAct = (int)G.S.Act; _goalParts.Clear(); foreach (var raw in (G.Act.GoalHint ?? "").Split(new[] { ". " }, StringSplitOptions.RemoveEmptyEntries)) { string p = raw.TrimEnd('.', ' ') + "."; int last = _goalParts.Count - 1; if (last >= 0 && _goalParts[last].Length + p.Length < 44) _goalParts[last] += " " + p; else _goalParts.Add(p); } }
            if (_goalParts.Count == 0 || G.S.GoalsDone[(int)G.S.Act]) return 0; float u = G.EveningT % (12f + 7f * _goalParts.Count) - 12f; return u < 0 ? 0 : Mathf.Min(_goalParts.Count, 1 + (int)(u / 7f));
        }
        string PlaceLine() => G.S.Endless ? G.Act.Name + ", any evening" : G.Act.Name;
        void Total(Label l, ref double shown, double v, ref long was, ref float kick, VisualElement icon, float dt)
        {
            double gap = v - shown; if (gap != 0) { double step = Math.Max(dt * 14, Math.Abs(gap) * (1 - Math.Exp(-dt * 7))); shown = Math.Abs(gap) <= step ? v : shown + Math.Sign(gap) * step; } long k = (long)Math.Floor(shown + 1e-6); if (k != was) { if (k > was && was >= 0) kick = 1; was = k; l.text = Ui.Num(shown); }
            if (kick > 0) { kick = Mathf.MoveTowards(kick, 0, dt * 3); float e = kick * kick * (D.O.ReducedMotion ? 0 : 1); icon.Zoom(1 + e * .28f).Turn(e * -9); }
        }
        void Milestone(float dt)
        {
            if (_mileT < 0) return; _mileT += dt; float a = _mileT < .4f ? _mileT / .4f : _mileT > 4.6f ? 1 - (_mileT - 4.6f) / .9f : 1; _mile.Fade(Ui.Ease(a)); if (!D.O.ReducedMotion) _milestone.Zoom(1 + .14f * (1 - Ui.Out(_mileT / .5f))).Turn(-2); if (_mileT < 1.3f) _mile.Q("line")?.MarkDirtyRepaint(); if (_mileT > 5.5f) { _mileT = -1; _mile.Fade(0); }
        }
        void GoHome() { if (G.Phase == Phase.Evening) { Clicked?.Invoke(1); G.EndEveningEarly(); } }
        void EveningPhase(Phase from, Phase to) { if (to == Phase.Evening) { _roostLine = ""; _shown = Math.Floor(G.S.Flock); _countWas = -1; _hintT = 0; _hintId = null; _hintBox?.Fade(0); _goalWas = -1; _goalAct = -1; if (from != to) ActCard(); } if (from == to) { _shown = Math.Floor(G.S.Flock); _shownSeed = G.S.Seed; _shownMurmur = G.S.Murmur; } }
        void EveningEvent(in GameEvent e)
        {
            switch (e.Kind)
            {
                case EventKind.Milestone: if (e.Value < 10) { if (!string.IsNullOrEmpty(e.Text)) Say(e.Text, true, 4); break; } _mileT = 0; _milestone.text = Ui.Whole(e.Value); _milestoneText.text = Trim(e.Text, _milestone.text); break;
                case EventKind.GoalProgress: _goalKick = 1; break;
                case EventKind.BirdsJoined: Did("join"); break;
                case EventKind.Fed: Did("feed"); break;
                case EventKind.Threaded: if (e.Value > .3) Did("arch"); break;
                case EventKind.ThermalCharged: Did("warm"); break;
                case EventKind.FalconMiss: Did("falcon"); break;
                case EventKind.LampOut: Did("lamp"); break;
                case EventKind.GustRide: Did("gust"); break;
                case EventKind.StormTurned: Did("storm"); break;
                case EventKind.RivalJoined: Did("rival"); break;
                case EventKind.StarLit: Did("star"); break;
                case EventKind.ShipRest: Did("ship"); break;
            }
        }
        /// The caption starts with the number, which is already on the card in big letters.
        static string Trim(string s, string num) { if (string.IsNullOrEmpty(s)) return ""; if (s.StartsWith(num)) { s = s.Substring(num.Length).TrimStart('.', ' '); } return s; }

        // ---------------------------------------------------------------- hints: one at a time, only if you have not done it, and never again once you have
        float _hintT, _hintRest = 1.5f, _heldFor, _movedFor; string _hintId; float _hintA; readonly Dictionary<string, int> _hintShown = new Dictionary<string, int>();
        bool Knows(string id) => G.S.Flags.ContainsKey("ui." + id); void Did(string id) { if (!Knows(id)) G.S.Flags["ui." + id] = 1; if (_hintId == id) _hintT = Mathf.Max(_hintT, 100); }
        string Say4(string mouse, string touch, string keys, string pad) => D.Device == LeadDevice.Touch ? touch : D.Device == LeadDevice.Keys ? keys : D.Device == LeadDevice.Pad ? pad : mouse;
        void Hints(float dt, float real)
        {
            if (D.Lead.Active && G.Flock.MeanSpeed > 2) { _movedFor += dt; if (_movedFor > 1.6f) Did("move"); } if (D.Lead.Gather) { _heldFor += dt; if (_heldFor > .9f) Did("hold"); } else _heldFor = 0;
            if (_hintId != null) { _hintT += real; bool gone = _hintT > 9 || _line != null; _hintA = Mathf.MoveTowards(_hintA, gone ? 0 : 1, real * 2.6f); _hintBox.Fade(Ui.Ease(_hintA)); if (gone && _hintA <= 0) { _hintId = null; _hintRest = 3.5f; } return; }
            _hintRest -= real; if (_hintRest > 0 || _mileT >= 0 || _line != null) return; string id = null, text = null; float t = G.EveningT; int n = (int)G.S.Flock;
            if (!Knows("move")) { if (t > 1.2f) { id = "move"; text = Say4("Move, and it follows.", "Drag a finger. The bird flies just above it.", "Steer with the arrow keys, or W A S D.", "Steer with the left stick."); } }
            else if (!Knows("join") && t > 3 && Near(ThingKind.Straggler, 40)) { id = "join"; text = "Somebody is out there on their own. Fly past."; }
            else if (!Knows("hold") && n >= 6) { id = "hold"; text = Say4("Hold the button and everyone comes in close.", "Rest your finger and everyone comes in close.", "Hold space and everyone comes in close.", "Hold A and everyone comes in close."); }
            else if (!Knows("feed") && n >= 3 && Near(ThingKind.Midges, 26)) { id = "feed"; text = "That haze is midges. Fly through your dinner."; }
            else if (!Knows("falcon") && Near(ThingKind.Falcon, 60)) { id = "falcon"; text = "Stay close together, and be somewhere else when he arrives."; }
            else if (!Knows("warm") && n >= 5 && Near(ThingKind.Thermal, 22)) { id = "warm"; text = "Warm air. Fly round and round in it."; }
            else if (!Knows("arch") && n >= 8 && Near(ThingKind.Arch, 24)) { id = "arch"; text = "A long fast flight pulls you thin. Thin things fit through gaps."; }
            else if (!Knows("lamp") && Near(ThingKind.Lamp, 26)) { id = "lamp"; text = "Crowd a light and stay with it. It will give up first."; }
            else if (!Knows("gust") && Near(ThingKind.Gust, 30)) { id = "gust"; text = "Fly the way the wind is going."; }
            else if (!Knows("storm") && Near(ThingKind.Storm, 80)) { id = "storm"; text = "Sweep slowly from side to side. Wide and flat holds the weather up."; }
            else if (!Knows("rival") && Near(ThingKind.Rival, 40)) { id = "rival"; text = "Match their shape and they will come with you."; }
            else if (!Knows("star") && Near(ThingKind.Star, 40)) { id = "star"; text = "Gather under a star until it lights."; }
            else if (!Knows("ship") && Near(ThingKind.Ship, 50)) { id = "ship"; text = "Everyone is tired. Hold close over the ship and let them land."; }
            else if (!Knows("home") && G.S.Evenings <= 1 && t > 75) { id = "home"; text = "You can go home whenever you like. The tree is worth seeing."; G.S.Flags["ui.home"] = 1; }
            if (id == null) return; _hintShown.TryGetValue(id, out int k); if (k >= 3) return; _hintShown[id] = k + 1; _hintId = id; _hintT = 0; _hint.text = text;
        }
        bool Near(ThingKind k, float r) { float x = G.Flock.CenterX, y = G.Flock.CenterY; var l = G.Things; for (int i = 0; i < l.Count; i++) { var t = l[i]; if (t.Kind == k && t.Alive && t.State != 2 && (t.X - x) * (t.X - x) + (t.Y - y) * (t.Y - y) < (r + t.R) * (r + t.R)) return true; } return false; }

        // ---------------------------------------------------------------- merged popups near the flock
        sealed class Pop { public VisualElement E; public Label L; public Sketch I; public double V; public float T = 99, X, Y; public int Kind; public string Was; }
        readonly Pop[] _pops = new Pop[8];
        void BuildPops() { for (int i = 0; i < _pops.Length; i++) { var p = new Pop { E = Ui.Box().At(0, 0).Row() }; p.L = Ui.Over("", Slim || Tiny ? 22 : 27, Ui.Cream, Face.Hand, TextAnchor.MiddleLeft, false); int k = i; p.I = new Sketch((g, w, h) => { var q = _pops[k]; Icon ic = q.Kind == 0 ? Icon.Bird : q.Kind == 1 ? Icon.Seed : Icon.Murmur; var c = PopColour(q.Kind); Draw.Sign(g, ic, Ui.Plum.A(.6f), new Vector2(w / 2 + .6f, h / 2 + 1.4f), w * .86f); Draw.Sign(g, ic, c, new Vector2(w / 2, h / 2), w * .86f); }, 22, 22); p.E.With(p.L, p.I.Left(3)); p.E.See(false); _pop.Add(p.E); _pops[i] = p; } }
        static Color PopColour(int k) => k == 0 ? Ui.Cream : k == 1 ? Ui.Hex(0xFFE3A6) : Ui.Hex(0xE6D8FF);
        void ClearPops() { foreach (var p in _pops) if (p != null) { p.T = 99; p.E.See(false); } }
        void PopEvent(in GameEvent e)
        {
            int kind = e.Kind == EventKind.BirdsJoined || e.Kind == EventKind.RivalJoined ? 0 : e.Kind == EventKind.Fed ? 1 : e.Kind == EventKind.Murmur ? 2 : -1; if (kind < 0 || !D.O.ShowNumbers || e.Value <= 0 || G.Phase == Phase.Ending) return; Pop free = null;
            foreach (var p in _pops) { if (p.T < (kind == 1 ? .75f : 1.0f) && p.Kind == kind && (p.X - e.X) * (p.X - e.X) + (p.Y - e.Y) * (p.Y - e.Y) < D.Rig.ViewHeight * D.Rig.ViewHeight * .16f) { p.V += e.Value; p.T = Mathf.Min(p.T, .16f); p.X = Mathf.Lerp(p.X, e.X, .3f); p.Y = Mathf.Lerp(p.Y, e.Y, .3f); Word(p); return; } if (free == null || p.T > free.T) free = p; }
            free.Kind = kind; free.V = e.Value; free.T = 0; free.X = e.X; free.Y = e.Y + D.Rig.ViewHeight * .03f; free.L.style.color = PopColour(kind); free.I.Again(); Word(free); free.E.See(true);
        }
        static void Word(Pop p) { if (p.V < .95) { if (p.Was != "+") { p.Was = p.L.text = "+"; } return; } string s = "+" + Ui.Num(System.Math.Max(1, p.V + .0001)); if (s != p.Was) { p.Was = s; p.L.text = s; } }
        void TickPops(float dt, float real)
        {
            bool calm = D.O.ReducedMotion; foreach (var p in _pops) { if (p.T >= 99) continue; p.T += Mathf.Max(dt, D.Paused ? 0 : 0); float life = 1.7f; if (p.T > life) { p.T = 99; p.E.See(false); continue; } var s = ToPanel(new Vector2(p.X, p.Y)); float w = p.E.layout.width, h = p.E.layout.height; if (float.IsNaN(w)) w = 40; float up = calm ? 0 : Ui.Out(p.T / life) * 44; p.E.Shift(Mathf.Clamp(s.x - w * .5f, 6, W - w - 6), Mathf.Clamp(s.y - h - 10 - up, 6, H - 40)); p.E.Fade(Mathf.Clamp01(p.T / .1f) * Mathf.Clamp01((life - p.T) / .5f)); p.E.Zoom(calm ? 1 : 1 + .3f * (1 - Ui.Out(p.T / .22f))); }
        }
        Vector2 ToPanel(Vector2 world) { var p = D.Rig.PlaneToScreen(world); return new Vector2(p.x / _scale, (_sh - p.y) / _scale); }

        // ---------------------------------------------------------------- captions: what is said, low on the picture
        Label _said, _hers; VisualElement _saidBox; readonly Queue<(string s, bool maud, float t)> _lines = new Queue<(string, bool, float)>(); string _line; float _lineT, _lineFor; VisualElement _act; Label _actName, _actSub; float _actT = -1;
        void BuildCaptions()
        {
            float mw = Mathf.Min(W - 48, 940); _said = Ui.Over("", Slim || Tiny ? 19 : 22, Ui.Cream, Face.Italic, TextAnchor.MiddleCenter).Soft(1f).Full(); _hers = Ui.Over("", Slim ? 22 : Tiny ? 21 : 26, Ui.Cream, Face.Hand, TextAnchor.MiddleCenter).Soft(.95f).Full(); _said.style.maxWidth = _hers.style.maxWidth = mw; _saidBox = Ui.Box().At(0, null, 0, Slim ? 124 : Tiny ? 48 : 92).Col(Align.Center).With(Ui.Box().With(new Smudge(.80f, 17).At(-80, -30, -80, -30), _said, _hers)); _saidBox.Fade(0); _cap.Add(_saidBox); PlaceCaption();
            _actName = Ui.Over("", Slim ? 40 : Tiny ? 42 : 66, Ui.Cream, Face.Title, TextAnchor.MiddleCenter).Fit(W - 40); _actSub = Ui.Over("", Slim || Tiny ? 18 : 22, Ui.CreamDim, Face.Italic, TextAnchor.MiddleCenter); _act = Ui.Box().At(0, null, 0).Col(Align.Center); _act.style.top = Length.Percent(Slim ? 34 : Tiny ? 34 : 30); _act.Add(Ui.Box().Col(Align.Center).With(new Smudge(.5f, 13).At(-90, -26, -90, -26), _actName, _actSub.Top(2))); _act.Fade(0); _cap.Add(_act);
            if (_line != null) SetLine(_line, _lineMaud);
        }
        /// While the page with the day's count is out, what is said stands clear of it: above it on a tall screen, beside it on a wide one.
        bool _capBeside; void PlaceCaption() { bool c = _capBeside; _saidBox.style.bottom = c && Tall ? H * .53f : Slim ? 124 : Tiny ? 48 : 92; _saidBox.style.right = c && !Tall ? PageWide() + (Tiny ? 16 : 48) : 0; }
        bool _lineMaud; void SetLine(string s, bool maud) { _line = s; _lineMaud = maud; _said.See(!maud); _hers.See(maud); var l = maud ? _hers : _said; l.text = s;
            // Two lines of about the same length, never one word left over.
            float room = Mathf.Min(W - 48 - (_capBeside && !Tall ? PageWide() + 20 : 0), 960); Balance(l, s, maud, room); }
        static void Balance(Label l, string s, bool maud, float room) { float est = s.Length * l.style.fontSize.value.value * (maud ? .51f : .45f); int n = Mathf.CeilToInt(est / room); l.style.maxWidth = n > 1 ? Mathf.Min(room, est / n * 1.18f) : room; }
        void ClearCaptions() { _lines.Clear(); _line = null; _saidBox?.Fade(0); _act?.Fade(0); _actT = -1; _mileT = -1; _mile?.Fade(0); }
        void Say(string s, bool maud, float t) { if (string.IsNullOrEmpty(s) || _lines.Count > 3) return; _lines.Enqueue((s, maud, t)); }
        void ActCard() { if (G.S.Endless && G.S.Evenings > 0 && _actSeen == (int)G.S.Act) return; if (_actSeen == (int)G.S.Act) return; _actSeen = (int)G.S.Act; _actT = 0; _actName.text = G.Act.Name; _actSub.text = G.Act.Subtitle; }
        int _actSeen = -1;
        void CaptionEvent(in GameEvent e) { if (e.Kind == EventKind.Line && G.Phase != Phase.Ending) Say(e.Text, e.A == 1, 3.2f + Mathf.Min(6, (e.Text ?? "").Length * .052f)); else if (e.Kind == EventKind.GoalDone && e.A >= 0 && e.A < 5) { _mileT = 0; _milestone.text = "Done"; _milestoneText.text = Content.Acts[e.A].Goal; } }
        void TickCaptions(float dt)
        {
            if (_actT >= 0) { if (_menus.Count == 0) _actT += dt; if (_mileT >= 0 && _mileT < 3 && _actT < 4.4f) _actT = _actT < .8f ? -.01f : 5.0f; float a = _actT < .5f ? 0 : _actT < 1.6f ? (_actT - .5f) / 1.1f : _actT > 4.4f ? 1 - (_actT - 4.4f) / 1.2f : 1; _act.Fade(Ui.Ease(a)); _actName.style.letterSpacing = D.O.ReducedMotion ? 0 : Mathf.Lerp(-2, 2, Mathf.Clamp01(_actT / 5.6f)); if (_actT > 5.6f) { _actT = -1; _act.Fade(0); } }
            bool beside = G.Phase == Phase.Settling; if (beside != _capBeside && (_line == null || beside)) { _capBeside = beside; PlaceCaption(); if (_line != null) SetLine(_line, _lineMaud); }
            bool roost = G.Phase == Phase.Roost || G.Phase == Phase.Credits; _cap.See(_menus.Count == 0); if (_menus.Count > 0) return; if (roost && _line == null) { if (_lines.Count > 0 && G.Phase == Phase.Roost) { var r = _lines.Dequeue(); _roostLine = r.s; _roostMaud = r.maud; } return; }
            if (_line == null) { if (_lines.Count == 0 || (_actT >= 0 && _actT < 4.8f) || _hintId != null) { if (_hintId != null && _lines.Count > 0 && _hintT > 5) _hintT = 100; return; } var n = _lines.Dequeue(); SetLine(n.s, n.maud); _lineT = 0; _lineFor = n.t; } _lineT += dt; if (roost) _lineT = Mathf.Max(_lineT, _lineFor); float k = _lineT < .5f ? _lineT / .5f : _lineT > _lineFor ? 1 - (_lineT - _lineFor) / .7f : 1; _saidBox.Fade(Ui.Ease(k)); if (_lineT > _lineFor + .7f) { _line = null; _saidBox.Fade(0); }
        }
        string _roostLine = ""; bool _roostMaud;
    }
}
