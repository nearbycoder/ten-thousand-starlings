using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    /// Home. The tree is the screen: prices hang by the roosts you can afford, a page of the notebook tells you about the one you are looking at, and tonight's places are postcards.
    public sealed partial class HudView
    {
        sealed class Tag { public VisualElement E; public Label Name, Price; public Sketch I; public UpgradeDef U; public int State = -1; public float A, Y; public Smudge S; }
        readonly Tag[] _tags = new Tag[10]; readonly List<UpgradeDef> _near = new List<UpgradeDef>(16);
        VisualElement _roost, _tagLayer, _right, _cardHold, _placeHold, _leadHold, _noteHold; Btn _fly; UpgradeDef _look; bool _cardOpen, _treeWired, _treeMode = true; int _place_ = -1; float _roostT; Label _noteLabel; string _noteWas; string _cardKey = ""; float _tagScan; UpgradeDef _tagFocus;

        Label _tip; VisualElement _tipBox; float _tipA; string _tipWas = "";
        void WireTree() { if (_treeWired || D.Tree == null) return; _treeWired = true; D.Tree.Tapped += u => { if (_scene?.Id == "roost" && _menus.Count == 0 && (_keys || !OverUi())) { _treeMode = _keys; Did("perch"); Look(u, true); } }; D.Tree.FocusChanged += u => { if (_scene?.Id == "roost" && _keys && _menus.Count == 0) Look(u, true); }; }
        void Look(UpgradeDef u, bool open) { bool same = _look == u && _cardOpen == open; _look = u; _cardOpen = open && u != null; if (!same) { FocusedPerch = u != null ? u.Id : ""; RoostDirty = true; Clicked?.Invoke(4); } }

        Scr RoostScreen()
        {
            WireTree(); _roost = Ui.Box().Fill(); _cardKey = ""; _roostT = 0; _noteWas = null; if (_place_ < 0 || _place_ >= G.S.ActsOpen) _place_ = Mathf.Clamp((int)G.S.Act, 0, Mathf.Max(0, G.S.ActsOpen - 1)); _treeMode = true;
            // Things pinned to the tree live under everything else, in full screen coordinates.
            _tagLayer = Ui.Box().At(-_area.x, -_area.y, -_area.width, -_area.height); 
            for (int i = 0; i < _tags.Length; i++) { var t = new Tag { E = Ui.Box().At(0, 0).Col(Align.Center) }; t.Name = Ui.Over("", 17, Ui.Cream, Face.Bold, TextAnchor.MiddleCenter, false); t.Price = Ui.Over("", Tiny || Slim ? 16 : 18, Ui.Cream, Face.Bold, TextAnchor.MiddleCenter, false); int k = i; t.I = new Sketch((p, w, h) => { var u = _tags[k].U; if (u == null) return; var ic = u.Pay == Currency.Seed ? Icon.Seed : u.Pay == Currency.Murmur ? Icon.Murmur : Icon.North; Draw.Sign(p, ic, Ui.Plum.A(.7f), new Vector2(w / 2 + .5f, h / 2 + 1.4f), w * .9f); Draw.Sign(p, ic, Money(u.Pay), new Vector2(w / 2, h / 2), w * .9f); }, 19, 19); t.S = new Smudge(.5f, 50 + i).At(-20, -8, -20, -8); t.E.With(t.S, t.Name, Ui.Box().Row(Align.Center, Justify.Center).With(t.I, t.Price.Left(3))); t.E.See(false); _tagLayer.Add(t.E); _tags[i] = t; t.State = -1; }
            _roost.Add(_tagLayer);
            float top = Tiny ? 44 : 60; bool tall = Tall;
            // Who leads tonight.
            float cornerH = (Tiny || Slim ? 178 : 268) * Mathf.Lerp(1, Ui.Scale, .8f) * .545f; _leadHold = Ui.Box().Col(); if (tall) _leadHold.At(0, cornerH + 6, null, null, Mathf.Min(W * .56f, 250)); else _leadHold.At(0, cornerH + (Tiny ? 2 : 14), null, null, Mathf.Min(W * .24f, 290)); _roost.Add(_leadHold);
            // What Maud said about it.
            _noteLabel = Ui.Over("", Tiny || Slim ? 19 : 25, Ui.Cream, Face.Hand, TextAnchor.LowerLeft); _noteHold = Ui.Box().With(new Smudge(.5f, 71).At(-30, -14, -30, -14), _noteLabel); if (!tall) { _noteHold.At(4, null, null, Tiny ? 0 : 8, Mathf.Min(W * .26f, 330)); _roost.Add(_noteHold); } else { _noteLabel.style.unityTextAlign = TextAnchor.LowerCenter; _noteHold.style.marginBottom = 8; _noteHold.style.alignSelf = Align.Center; }
            // Right side or bottom: the page about a roost, or tonight's postcards, and always the way out.
            float rw = tall ? Mathf.Min(W - _area.x - _area.width, 520) : Mathf.Clamp(W * .30f, 268, 400) * Mathf.Lerp(1, Ui.Scale, .35f); _right = Ui.Box().Col(); if (tall) { _right.At(null, null, null, 0, rw); _right.style.left = Length.Percent(50); _right.style.marginLeft = -rw / 2; _right.style.maxHeight = H * .60f; } else _right.At(null, top, 0, 0, rw).style.justifyContent = Justify.FlexEnd;
            _cardHold = Ui.Box().Col(); _cardHold.style.flexShrink = 1; if (!tall) { _cardHold.style.flexGrow = 1; _cardHold.style.justifyContent = Justify.Center; } _placeHold = Ui.Box().Col(Align.Center); if (!tall) { _placeHold.style.flexGrow = 1; _placeHold.style.flexShrink = 1; _placeHold.style.justifyContent = Justify.FlexEnd; } if (tall) _right.Add(_noteHold); _right.With(_cardHold, _placeHold);
            _fly = new Btn("Fly", () => D.Fly((ActId)_place_), Tiny ? 25 : 31, false, null, true, Face.Bold).K("fly"); _fly.style.alignSelf = Align.Center; _fly.style.minWidth = Mathf.Min(rw - 20, Tiny ? 200 : 250); _fly.style.minHeight = Tiny ? 50 : 60; _fly.style.marginTop = Tiny ? 4 : 10; _fly.style.marginBottom = 6; _right.Add(_fly); _roost.Add(_right);
            _tip = Ui.Over("", Tiny || Slim ? 15.5f : 17.5f, Ui.Cream, Face.Italic, TextAnchor.MiddleCenter); _tip.style.maxWidth = tall ? W - 40 : W * .4f; _tipBox = Ui.Box().Col(Align.Center).With(Ui.Box().With(new Smudge(.5f, 72).At(-36, -12, -36, -12), _tip)); if (tall) _tipBox.At(0, H * .16f - 20, 0); else { _tipBox.At(null, null, null, Tiny ? 2 : 10, W * .42f); _tipBox.style.left = W * .44f - W * .21f - _area.x; } _tipBox.Fade(0); _tipA = 0; _tipWas = ""; _roost.Add(_tipBox);
            FillLeaders(); FillPlaces(); RoostDirty = true;
            return new Scr { E = _roost, Tick = RoostTick, First = null, Back = () => { if (_cardOpen) { Look(_look, false); _treeMode = true; Focus(null); return true; } return false; }, Dir = RoostDir };
        }
        static Color Money(Currency c) => c == Currency.Seed ? Ui.Hex(0xFFE3A6) : c == Currency.Murmur ? Ui.Hex(0xE6D8FF) : Ui.Sky;

        bool RoostDir(int dx, int dy)
        {
            if (D.Tree == null) return false; if (_treeMode || _focus == null) { _treeMode = true; Focus(null); var was = D.Tree.Focused; D.Tree.MoveFocus(new Vector2(dx, -dy)); if (was != null && D.Tree.Focused == was && (dx > 0 || dy > 0)) { _treeMode = false; var c = Find(_cardOpen ? "buy" : "fly") ?? Find("fly"); if (c != null) Focus(c); } else if (_look != D.Tree.Focused || !_cardOpen) Look(D.Tree.Focused, true); return true; }
            if (dx < 0) { var was = _focus; Go(dx, dy); if (_focus == was || (_focus != null && _right.Contains(was) && !_right.Contains(_focus))) { Focus(null); _treeMode = true; } return true; } return false;
        }
        /// Enter while looking round the tree.
        bool RoostEnter() { if (_scene?.Id != "roost" || !_treeMode || _menus.Count > 0) return false; if (_look == null || !_cardOpen) { if (D.Tree != null) { if (D.Tree.Focused == null) D.Tree.MoveFocus(Vector2.up); Look(D.Tree.Focused, true); } return true; } if (G.CanBuy(_look)) Buy(_look); else if (G.Level(_look.Id) > 0 && _look.Leader) ToggleLead(_look); else Clicked?.Invoke(2); return true; }

        void RoostTick(float dt)
        {
            _roostT += dt; if (Tall && _roostT < 1.2f) { float view = D.Rig.TreeHeight * 1.12f / Mathf.Max(.3f, D.Rig.Aspect); view = Mathf.Clamp(view, D.Rig.TreeHeight * 1.3f, 44); D.Rig.Hold(new Vector2(D.Rig.TreeFoot.x, D.Rig.TreeFoot.y + D.Rig.TreeHeight * .5f - view * .10f), view, .9f); }
            if (RoostDirty) { RoostDirty = false; FillCard(); FillLeaders(); FillPlaces(); _tagScan = 0; }
            string note = _cardOpen && (Tiny || Tall) || W < 440 && _roostT > 7 ? "" : _roostLine; if (note != _noteWas) { _noteWas = note; _noteLabel.text = note ?? ""; if (Tall && note != null) Balance(_noteLabel, note, true, W - 40); _noteHold.See(!string.IsNullOrEmpty(note)); }
            string tip = _menus.Count > 0 ? "" : _keys ? (D.Device == LeadDevice.Pad ? "Stick looks round the tree. A takes it. Y for tonight." : "Arrows look round the tree. Enter takes it. Tab for tonight.") : !Knows("perch") && !_cardOpen ? (D.Device == LeadDevice.Touch ? "Touch a perch to see who might live there." : "Press a perch to see who might live there.") : ""; if (tip != _tipWas) { _tipWas = tip; if (tip != "") _tip.text = tip; } _tipA = Mathf.MoveTowards(_tipA, tip != "" && _roostT > 1.5f ? 1 : 0, dt * 2.5f); _tipBox.Fade(Ui.Ease(_tipA)); if (Tall) _leadHold.Fade(_keys ? 1 : 1 - Ui.Ease(_tipA));
            // prices: only what you can have now, cheapest first, and never more than a handful
            _tagScan -= dt; if (_tagScan <= 0 || (D.Tree != null && !_cardOpen && D.Tree.Focused != _tagFocus)) { _tagScan = .4f; ScanTags(); if (_buyKeyState != BuyState()) RoostDirty = true; }
            float floor = Tall && !_cardOpen && _placeHold.childCount > 1 ? _tagLayer.WorldToLocal((string.IsNullOrEmpty(_noteWas) ? _placeHold[1] : _noteLabel).worldBound.position).y - 4 : 1e9f; if (float.IsNaN(floor) || floor < 60) floor = 1e9f;      // no price stands in what is written about the place
            for (int i = 0; i < _tags.Length; i++) { var t = _tags[i]; if (t.U == null) continue; var s = Local(t.U); float w = t.E.layout.width, h = t.E.layout.height; if (float.IsNaN(w)) continue; bool below = s.y < H * .5f && false; t.A = Mathf.MoveTowards(t.A, 1, dt * 3); t.E.Fade(Ui.Ease(t.A)); float x = Mathf.Clamp(s.x - w / 2, 4, W - w - 4), y = s.y + (t.U == _tagFocus ? 24 : 15); for (int j = 0; j < i; j++) { var o = _tags[j]; if (o.U == null) continue; var q = o.E.resolvedStyle.translate; if (Mathf.Abs(q.x + o.E.layout.width / 2 - s.x) < (w + o.E.layout.width) / 2 + 2 && Mathf.Abs(q.y - y) < h - 2) y = q.y + h; } if (y > H - 24) y = s.y - 20 - h; t.E.Shift(x, y); if (y + h > floor) t.E.Fade(0); }
        }
        Vector2 Local(UpgradeDef u) { var p = D.Tree.AnchorScreen(u); return new Vector2(p.x / _scale, (_sh - p.y) / _scale); }
        void ScanTags()
        {
            _near.Clear(); foreach (var u in Content.Upgrades) if (G.Visible(u) && G.CanBuy(u) && G.Level(u.Id) < u.Max) _near.Add(u); _near.Sort((a, b) => G.CostOf(a).CompareTo(G.CostOf(b))); if (_near.Count == 0) { UpgradeDef next = null; foreach (var u in Content.Upgrades) if (G.Level(u.Id) < u.Max && G.Unlocked(u) && u.Pay != Currency.North && (next == null || G.CostOf(u) / Math.Max(1, G.Wallet(u.Pay)) < G.CostOf(next) / Math.Max(1, G.Wallet(next.Pay)))) next = u; if (next != null) _near.Add(next); }   // nothing to be had yet: the nearest one still says what it costs
            int max = Tiny || Slim ? 5 : 8; while (_near.Count > max) _near.RemoveAt(_near.Count - 1); _tagFocus = _cardOpen ? _look : D.Tree != null ? D.Tree.Focused : null; if (_tagFocus != null && G.Visible(_tagFocus)) { _near.Remove(_tagFocus); _near.Insert(0, _tagFocus); }
            for (int i = 0; i < _tags.Length; i++)
            {
                var t = _tags[i]; var u = i < _near.Count && D.Tree != null ? _near[i] : null; int st = u == null ? 0 : (u == _tagFocus ? 1 : 0) + G.Level(u.Id) * 4 + (G.CanBuy(u) ? 2 : 0) + 100; if (t.U == u && t.State == st) continue; if (t.U != u) t.A = 0; t.U = u; t.State = st; t.E.See(u != null); if (u == null) continue; bool me = u == _tagFocus; t.Name.See(me); t.Name.text = u.Name; bool full = G.Level(u.Id) >= u.Max; t.Price.parent.See(!full && G.Unlocked(u) && !(me && _cardOpen)); t.Price.text = Ui.Num(G.CostOf(u)); t.I.Again();
            }
        }
        string BuyState() => _look == null ? "" : (G.CanBuy(_look) ? "y" : "n") + (int)Math.Min(1e9, Math.Ceiling(Math.Max(0, G.CostOf(_look) - G.Wallet(_look.Pay)))); string _buyKeyState = "";

        // ---------------------------------------------------------------- the page about one roost
        void FillCard()
        {
            var u = _look; bool on = _cardOpen && u != null; _buyKeyState = BuyState(); _cardHold.See(on); _placeHold.See(!on); if (Tall || Tiny) _fly.See(!on); _fly.style.scale = new Scale(on ? new Vector3(.82f, .82f, 1) : Vector3.one); if (!on) { if (_focus != null && _cardHold.Contains(_focus)) _focus = null; _cardHold.Clear(); return; }
            string f = _focus != null && _cardHold.Contains(_focus) ? _focus.Key : null; if (f != null) _focus = null; _cardHold.Clear(); int lv = G.Level(u.Id); bool full = lv >= u.Max, open = G.Unlocked(u), can = G.CanBuy(u), lead = G.IsLeading(u.Id); float k = Tiny ? .9f : 1;
            var page = Ui.Box().Paper("page", 110, 150, 110, 120).Pad(Tiny ? 24 : 32, 0).Col(); page.style.paddingTop = Tiny ? 40 : 54; page.style.paddingBottom = Tiny ? 22 : 34; page.style.flexShrink = 1; page.pickingMode = PickingMode.Position; if (!D.O.ReducedMotion) page.Turn(Tall ? 0 : .5f);
            var close = new Btn("", () => { Look(_look, false); Focus(null); _treeMode = true; }, 17, true, Icon.Close).K("shut").At(null, Tiny ? 22 : 30, Tiny ? 12 : 18);
            var body = new Scroll(); body.style.flexGrow = 0; var b = body.V; b.Add(Ui.T(u.Name, 33 * k, Ui.Ink, Face.Hand).Pad(0, 0)); b.contentContainer.style.paddingRight = 14; ((Label)b.contentContainer[0]).style.marginRight = 30;
            var kind = Ui.Box().Row().With(Sketch.Of(Icon.Bird, Ui.InkSoft, 17), Ui.T(Ui.Bird(u.Bird), 15, Ui.InkSoft, Face.Italic).Left(5)); if (u.Max > 1) { kind.Add(new Sketch((p, w, h) => { for (int i = 0; i < u.Max; i++) Draw.Line(p, Ui.Ink.A(i < lv ? .9f : .22f), i < lv ? 2.3f : 1.6f, new Vector2(5 + i * 8, 3), new Vector2(4 + i * 8 + Draw.Hash(i) * 2, h - 3), i, .5f); }, 8 + u.Max * 8, 20).Left(12)); kind.Add(Ui.T(lv + " of " + u.Max, 14.5f, Ui.InkSoft).Left(4)); } b.Add(kind.Top(1));
            b.Add(Ui.T(u.Effect, 17.5f * k, Ui.Ink, Face.Bold).Top(8)); b.Add(Ui.T(u.Blurb, 16 * k, Ui.InkSoft, Face.Italic).Top(6));
            if (!string.IsNullOrEmpty(u.Either)) foreach (var o in Content.Upgrades) if (o != u && o.Either == u.Either) b.Add(Ui.T(G.Level(o.Id) > 0 ? "You have " + o.Name + ". Taking this gives it back, in full." : "Either this or " + o.Name + ". You can swap for nothing.", 15 * k, Ui.Rose, Face.Text).Top(6));
            if (!open) foreach (var n in u.Needs) if (G.Level(n) == 0) { var nu = Content.Find(n); b.Add(Ui.Box().Row().With(Sketch.Of(Icon.Lock, Ui.InkSoft, 18), Ui.T("After " + (nu != null ? nu.Name : "something else") + ".", 16 * k, Ui.InkSoft).Left(5)).Top(8)); }
            var acts = Ui.Box().Row(Align.Center, Justify.FlexStart, true).Top(8);
            if (!full && open) { double cost = G.CostOf(u), miss = cost - G.Wallet(u.Pay); var buy = new Btn(can ? "Take it" : "Take it", () => Buy(u), 20 * k, true, null, true, Face.Bold, Ui.Ink, can ? Ui.Hex(0xF4B24E) : Ui.Hex(0xB9AE98)).K("buy").Enable(can); buy.Pad(22, 8); buy.With(Sketch.Of(u.Pay == Currency.Seed ? Icon.Seed : u.Pay == Currency.Murmur ? Icon.Murmur : Icon.North, Ui.Ink, 21).Left(10), Ui.T(Ui.Num(cost), 20 * k, Ui.Ink, Face.Bold, TextAnchor.MiddleLeft, false).Left(3)); acts.Add(buy); buy.style.marginRight = 14; if (!can && miss > 0) { double r = G.RatePerMinute(u.Pay); acts.Add(Ui.T(Ui.Num(Math.Ceiling(miss)) + " " + Ui.Money(u.Pay) + " short" + (r > 0 && miss / r < 90 ? ", or " + Ui.Span(Math.Max(60, miss / r * 60)) : "") + ".", 15 * k, Ui.InkSoft, Face.Italic)); } }
            if (lv > 0 && u.Leader) acts.Add(new Btn(lead ? "Leading tonight" : "Lead tonight", () => ToggleLead(u), 18 * k, true, lead ? Icon.Tick : Icon.Lead).K("lead"));
            if (lv > 0) acts.Add(new Btn("Give it back", () => { G.Refund(u.Id); RoostDirty = true; }, 15.5f * k, true, null, false, Face.Italic).K("refund"));
            page.With(body, acts, close); _cardHold.Add(page); if (f != null) _wantFocus = f; string key = u.Id; if (_cardKey != key) { _cardKey = key; page.Fade(0); float a = 0; page.schedule.Execute(() => { a += .07f; page.Fade(Ui.Ease(a)); if (!D.O.ReducedMotion) page.Shift(0, 14 * (1 - Ui.Out(a))); }).Every(16).Until(() => a >= 1); }
        }
        void Buy(UpgradeDef u) { if (G.Buy(u.Id)) { RoostDirty = true; } else Clicked?.Invoke(2); }
        void ToggleLead(UpgradeDef u)
        {
            bool on = !G.IsLeading(u.Id); if (on && !G.SetLeading(u.Id, true)) { if (G.S.Leaders.Count > 0) { G.SetLeading(G.S.Leaders[0], false); G.SetLeading(u.Id, true); } } else if (!on) G.SetLeading(u.Id, false); RoostDirty = true;
        }
        void RoostEvent(in GameEvent e) { if (e.Kind == EventKind.UpgradeBought || e.Kind == EventKind.LeadersChanged || e.Kind == EventKind.MigrationDone || e.Kind == EventKind.ActOpened) { if (e.Kind == EventKind.ActOpened) _place_ = Mathf.Clamp(e.A, 0, 4); RoostDirty = true; } }

        // ---------------------------------------------------------------- who leads
        void FillLeaders()
        {
            string f = _focus != null && _leadHold.Contains(_focus) ? _focus.Key : null; if (f != null) _focus = null; _leadHold.Clear(); bool any = false; foreach (var u in Content.Upgrades) if (u.Leader && G.Level(u.Id) > 0) { any = true; break; }
            float s = Tiny || Slim ? 15.5f : 17.5f; double seed = G.RatePerMinute(Currency.Seed), mur = G.RatePerMinute(Currency.Murmur); if (any || seed > 0) _leadHold.Add(new Smudge(.42f, 81).At(-30, -12, -20, -14));
            if (any)
            {
                _leadHold.Add(Ui.Over("Leading tonight", s * .92f, Ui.CreamDim, Face.Italic)); int n = 0;
                foreach (var id in G.S.Leaders) { var u = Content.Find(id); if (u == null) continue; n++; var b = new Btn(u.Name, () => { D.Tree?.FocusOn(u); Look(u, true); }, s + 1, false, Icon.Lead).K("lead." + id); b.style.alignSelf = Align.FlexStart; b.style.minHeight = 44; b.style.marginTop = b.style.marginBottom = -3; b.Pad(2, 2); _leadHold.Add(b); }
                int free = G.LeaderSlots - n; if (free > 0) _leadHold.Add(Ui.Over(free == 1 ? "Room for one more." : "Room for " + Ui.Count(free) + " more.", s * .95f, Ui.CreamDim, Face.Text));
            }
            if (seed > 0.05 || mur > .05) _leadHold.Add(Ui.Over("Echoes bring " + Ui.Rate(seed) + " seed" + (mur >= .1 ? " and " + Ui.Rate(mur) + " murmur" : "") + " a minute.", s * .92f, Ui.CreamDim, Face.Italic).Top(any ? 6 : 0)); if (f != null) _wantFocus = f;
        }

        // ---------------------------------------------------------------- where tonight
        static readonly uint[][] skies = { new uint[] { 0x5E7088, 0xD9917E, 0xF6C48E, 0x55604F }, new uint[] { 0x3E3A5C, 0x8C6078, 0xF0AC5E, 0x2E2A36 }, new uint[] { 0x2B3050, 0x4F6478, 0xE9D671, 0x24565C }, new uint[] { 0x141B46, 0x31407E, 0xD98A6A, 0x0F1530 }, new uint[] { 0x0E1634, 0x27406E, 0xC9D8E6, 0x122A48 } };
        VisualElement Postcard(int act, float w, bool blank, bool chosen)
        {
            float h = w * .66f; var card = Ui.Box().Size(w, h); card.Add(Ui.Box().At(3, 5, -3, -5)); card[0].style.backgroundColor = Ui.Plum.A(.38f); card[0].style.borderTopLeftRadius = card[0].style.borderTopRightRadius = card[0].style.borderBottomLeftRadius = card[0].style.borderBottomRightRadius = 3; var face = Ui.Box().Fill(); face.style.backgroundColor = Ui.Hex(0xF3EAD4); face.Pad(w * .035f, w * .035f); card.Add(face); var pic = Ui.Box().Grow(); pic.style.overflow = Overflow.Hidden; face.Add(pic); var t = blank ? null : Ui.Pic("post_" + ((ActId)act).ToString().ToLowerInvariant());
            if (t != null) { pic.style.backgroundImage = new StyleBackground(t); pic.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover); pic.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Center); pic.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Center); }
            else if (blank) { pic.style.backgroundColor = Ui.Hex(0xE4D9BF); pic.Add(new Sketch((p, a, b) => { Draw.Line(p, Ui.InkSoft.A(.45f), 1.2f, new Vector2(a * .52f, b * .12f), new Vector2(a * .52f, b * .88f), 3, .8f); for (int i = 0; i < 3; i++) Draw.Line(p, Ui.InkSoft.A(.4f), 1.2f, new Vector2(a * .60f, b * (.50f + i * .15f)), new Vector2(a * .93f, b * (.50f + i * .15f)), i, .8f); Draw.Loop(p, Ui.InkSoft.A(.5f), 1.2f, new Rect(a * .76f, b * .10f, a * .17f, b * .27f), 4); }).Fill()); }
            else { var sk = skies[Mathf.Clamp(act, 0, 4)]; pic.Add(new Sketch((p, a, b) => { int n = 26; for (int i = 0; i < n; i++) { float v = i / (n - 1f); var c = v < .4f ? Color.Lerp(Ui.Hex(sk[0]), Ui.Hex(sk[1]), v / .4f) : v < .68f ? Color.Lerp(Ui.Hex(sk[1]), Ui.Hex(sk[2]), (v - .4f) / .28f) : Color.Lerp(Ui.Hex(sk[2]), Ui.Hex(sk[3]), Mathf.Clamp01((v - .68f) / .12f)); Draw.Line(p, c, b / n * 1.9f, new Vector2(-3, v * b), new Vector2(a + 3, v * b), i + act * 40, 2.2f); } for (int i = 0; i < 34; i++) { float u = Draw.Hash(i + act * 99) - .5f, q = Draw.Hash(i * 3 + 5) - .5f; Draw.Bird(p, Ui.Hex(0x1A1522), new Vector2(a * (.56f + u * .5f), b * (.34f + q * .3f + u * .2f)), 1.6f + Draw.Hash(i) * 1.8f, .5f); } }).Fill()); }
            if (!blank && act < 5 && G.S.GoalsDone[act]) card.Add(new Sketch((p, a, b) => { Draw.Loop(p, Ui.Rose.A(.9f), 2, new Rect(3, 3, a - 6, b - 6), 9); Draw.Sign(p, Icon.Tick, Ui.Rose, new Vector2(a / 2, b / 2), a * .62f); }, w * .19f, w * .19f).At(null, w * .05f, w * .05f)); return card;
        }
        void FillPlaces()
        {
            string f = _focus != null && _placeHold.Contains(_focus) ? _focus.Key : null; if (f != null) _focus = null; _placeHold.Clear(); int open = Mathf.Clamp(G.S.ActsOpen, 1, 5); _place_ = Mathf.Clamp(_place_, 0, open - 1); var act = Content.Acts[_place_]; bool tight = Tiny; bool tall = Tall; float s = Ui.Scale;
            bool more = open < 5; int show = open + (more ? 1 : 0); float roomW = tall ? Mathf.Min(W - _area.x - _area.width, 520) : Mathf.Clamp(W * .30f, 268, 400) * Mathf.Lerp(1, s, .35f); var words = Ui.Box().Col(tall ? Align.FlexStart : Align.Center); var at = tall ? TextAnchor.UpperLeft : TextAnchor.UpperCenter;
            words.With(tall ? Ui.Over(act.Name, 28, Ui.Cream, Face.Title, at, false).Fit(roomW - Mathf.Min(150, roomW * .38f) - 20) : Ui.Over(act.Name, tight ? 22 : 28, Ui.Cream, Face.Title, at)); bool done = G.S.GoalsDone[_place_]; words.Add(Ui.Over(done ? act.Goal + ". Done." : act.Goal + ".", tight ? 15.5f : 17, Ui.Cream, Face.Text, at)); double r = EchoRate(_place_); if (r > .05) words.Add(Ui.Over("Your echo here brings " + Ui.Rate(r) + " seed a minute.", tight ? 14.5f : 15.5f, Ui.CreamDim, Face.Italic, at)); else if (!tight && (W >= 440 || open == 1)) words.Add(Ui.Over(_place_ == 0 && open == 1 ? act.Subtitle + "." : "Nobody flies here for you yet.", 15.5f, Ui.CreamDim, Face.Italic, at));
            _placeHold.Add(new Smudge(.72f, 91).At(-60, -40, -60, -90)); float big = tall ? Mathf.Min(150, roomW * .38f) : tight ? 128 : Mathf.Min(270, H * .33f); if (s > 1.2f && !tall) big *= .8f; var hero = Postcard(_place_, big, false, true).Turn(-2.2f);
            if (tall) { words.style.flexShrink = 1; words.style.flexGrow = 1; words.style.flexBasis = 0; words.style.marginLeft = 16; _placeHold.Add(Ui.Box().Row(Align.Center).With(hero, words)); _placeHold[1].style.alignSelf = Align.Stretch; } else { if (!tight || s < 1.15f) _placeHold.Add(hero); _placeHold.Add(words.Top(tight ? 4 : 10)); }
            if (show > 1)
            {
                var row = Ui.Box().Row(Align.Center, Justify.Center).Top(tight ? 5 : 14); float tw = Mathf.Min(tight ? 52 : 74, (roomW - 8) / show - 8);
                for (int i = 0; i < show; i++) { int k = i; bool blank = i >= open; var c = new Cardlet(() => { if (blank) return; _place_ = k; RoostDirty = true; }) { Key = "go." + i, Chosen = i == _place_, Off = blank }; c.Add(Postcard(i, tw, blank, false).Turn((Draw.Hash(i + 3) - .5f) * 5)); c.style.width = tw + 8; c.style.minHeight = 48; c.style.alignItems = Align.Center; c.style.justifyContent = Justify.Center; if (blank) c.style.opacity = .7f; row.Add(c); }
                _placeHold.Add(row); if (more && !tight && (W >= 440 || !G.CanMigrate)) _placeHold.Add(Ui.Over("There is somewhere past this. Finish the wonder first.", 17, Ui.Cream, Face.Bold, TextAnchor.UpperCenter).Top(9));
            }
            var extra = Ui.Box().Row(Align.Center, Justify.Center, true); if (G.CanStartEnding) extra.Add(new Btn("One last evening", AskEnding, tight ? 18 : 21, false, Icon.Moon).K("ending")); if (G.CanMigrate) extra.Add(new Btn("Go south for the winter", () => Open("south", SouthPage), tight ? 17 : 19, false, Icon.North).K("south")); if (extra.childCount > 0) _placeHold.Add(extra.Top(2)); if (f != null) _wantFocus = f;
        }
        double EchoRate(int act) { double sum = 0, mine = 0; foreach (var e in G.S.Echoes) { if (e.Seconds <= 1) continue; double v = e.Seed / Math.Max(45, e.Seconds); sum += v; if ((int)e.Act == act) mine += v; } return sum > 0 ? G.RatePerMinute(Currency.Seed) * mine / sum : 0; }
        void AskEnding() => Open("lastone", () => Page("One last evening", "back", p => { p.Add(Ui.T("Ten thousand of you, and nothing to do. No counting, no falcon, nowhere to be. A minute of sky, and it is yours to draw on.", 18, Ui.Ink)); p.Add(Ui.T("Afterwards you can come back to the tree and fly as long as you like.", 16, Ui.InkSoft, Face.Italic).Top(10)); var r = Ui.Box().Row(Align.Center, Justify.FlexStart, true).Top(18); r.Add(new Btn("Go", () => { CloseAll(); G.StartEnding(); }, 24, true, null, true).K("go")); r.Add(new Btn("Not yet", () => Back(), 18, true).K("notyet").Left(18)); p.Add(r); }, "go"));

        /// A small postcard you can press.
        sealed class Cardlet : Ctl
        {
            public bool Chosen; public Cardlet(Action a) { Act = a; generateVisualContent += m => { float w = layout.width, h = layout.height; if (!(w > 2)) return; var p = m.painter2D; if (Focused) Draw.Loop(p, Ui.Gold, 2.6f, new Rect(0, 0, w, h), seed); else if (Chosen) Draw.Line(p, Ui.Gold, 2.6f, new Vector2(8, h - 1), new Vector2(w - 8, h - 1), seed, 1.2f); }; }
            public override void Look() { this.Zoom(Hot || Focused ? 1.07f : 1); base.Look(); }
        }

        // ---------------------------------------------------------------- south
        Scr SouthPage() => Page("Who leads you home?", "back", p =>
        {
            p.Add(Ui.T("You go south. The seed and the murmur stay here, and so do most of the roosts. What you keep is north: a few things you learn on the way, for good.", 16.5f, Ui.Ink)); p.Add(Ui.Box().Row().With(Sketch.Of(Icon.North, Ui.Ink, 22), Ui.T(Ui.Num(G.NorthsIfMigrate) + " north, to spend at the roots of the tree", 17.5f, Ui.Ink, Face.Bold).Left(6)).Top(10)); bool side = !Slim && W > 700; var row = Ui.Box().Top(12); if (side) row.Row(Align.Stretch, Justify.SpaceBetween); else row.Col(); int i = 0;
            foreach (var id in G.MigrationLeaders)
            {
                var l = Content.FindLeader(id); var up = l == null ? Content.Find(id) : null; string name = l != null ? l.Name : up != null ? up.Name : id, eff = l != null ? l.Effect : up?.Effect, blurb = l != null ? l.Blurb : up?.Blurb; string key = id; var c = new Leaf(() => { CloseAll(); G.Migrate(key); }) { Key = "south." + i }; c.Pad(16, 14); c.Col(); if (side) c.Grow(); if (i > 0) { if (side) c.style.marginLeft = 10; else c.style.marginTop = 10; }
                var bk = l != null ? l.Bird : up != null ? up.Bird : BirdKind.Starling; bool him = l != null && l.Falcon; c.Add(new Sketch((g, w, h) => Portrait(g, bk, him, w, h), 0, side ? 74 : 54)); c.Add(Ui.T(name, 25, Ui.Ink, Face.Hand)); c.Add(Ui.T(eff ?? "", 16, Ui.Ink, Face.Bold).Top(4)); c.Add(Ui.T(blurb ?? "", 15, Ui.InkSoft, Face.Italic).Top(6)); row.Add(c); i++;
            }
            p.Add(row); p.Add(Ui.T("The other two will ask again next time.", 15, Ui.InkSoft, Face.Italic).Top(10));
        }, "south.0", 860);
        static void Portrait(Painter2D p, BirdKind k, bool him, float w, float h)
        {
            var c = him ? Ui.Hex(0x3C4452) : k switch { BirdKind.Goose => Ui.Hex(0x5B5246), BirdKind.Owl => Ui.Hex(0x8A6B45), BirdKind.Swallow => Ui.Hex(0x26365E), BirdKind.Gull => Ui.Hex(0x77818A), BirdKind.Rose => Ui.Hex(0xB9657A), BirdKind.White => Ui.Hex(0xA9A294), BirdKind.Swift => Ui.Hex(0x2F2A2C), _ => Ui.Hex(0x23232E) }; float s = him || k == BirdKind.Goose ? h * .62f : h * .5f; Draw.Bird(p, c, new Vector2(Mathf.Min(w * .5f, h * .9f), h * .56f), s, him ? .28f : .5f, -.18f); for (int i = 0; i < 5; i++) Draw.Bird(p, c.A(.4f), new Vector2(Mathf.Min(w * .5f, h * .9f) + h * (.75f + i * .30f), h * (.30f + Draw.Hash(i + (int)k * 7) * .45f)), h * .11f, .5f);
        }
        /// A pale leaf of paper on the page, to be chosen.
        sealed class Leaf : Ctl
        {
            public Leaf(Action a) { Act = a; style.backgroundColor = Ui.Hex(0xFFFAEC, .62f); style.minHeight = 60; generateVisualContent += m => { float w = layout.width, h = layout.height; if (!(w > 2)) return; var p = m.painter2D; var c = Focused || Hot ? Ui.Rose : Ui.Ink.A(.30f); float t = Focused || Hot ? 2.4f : 1.2f; Draw.Line(p, c, t, new Vector2(1, 1), new Vector2(w - 1, 2), seed, 1); Draw.Line(p, c, t, new Vector2(w - 1, 1), new Vector2(w - 2, h - 1), seed + 1, 1); Draw.Line(p, c, t, new Vector2(w, h - 1), new Vector2(1, h - 1), seed + 2, 1); Draw.Line(p, c, t, new Vector2(1, h), new Vector2(1, 1), seed + 3, 1); }; }
        }
    }
}
