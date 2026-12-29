using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    /// Anything that can be pressed or moved to with a stick. Focus is ours, so keyboard, gamepad, mouse and touch all behave the same on every platform.
    public abstract class Ctl : VisualElement
    {
        public Action Act; public Func<int, bool> Nudge; public bool Off, Focused, Hot, Down; public string Key = ""; protected int seed; static int seeds; public float Lit; protected bool onPaper;
        public static Action<Ctl, int> Heard;   // sounds and "last used a pointer": 0 hover, 1 press, 2 refused, 3 nudge
        protected Ctl()
        {
            seed = ++seeds; pickingMode = PickingMode.Position; style.flexShrink = 0;
            RegisterCallback<PointerEnterEvent>(e => { if (e.pointerType == UnityEngine.UIElements.PointerType.touch) return; Hot = true; Look(); });
            RegisterCallback<PointerLeaveEvent>(_ => { Hot = false; Down = false; Look(); });
            RegisterCallback<PointerDownEvent>(_ => { Down = true; Look(); }); RegisterCallback<PointerUpEvent>(_ => { Down = false; Look(); });
            RegisterCallback<PointerCancelEvent>(_ => { Down = Hot = false; Look(); });
            RegisterCallback<ClickEvent>(e => { e.StopPropagation(); Press(); });
        }
        public virtual void Press() { Down = false; if (Off) { Heard?.Invoke(this, 2); return; } Heard?.Invoke(this, 1); Act?.Invoke(); }
        public bool Move(int d) { if (Nudge == null || Off) return false; bool r = Nudge(d); if (r) Heard?.Invoke(this, 3); return r; }
        public virtual void Look() { MarkDirtyRepaint(); }
    }

    /// Words you can press. On the painting: cream letters with an underline that draws itself. On paper: ink. Big: a loaded brush stroke with the word on it.
    public sealed class Btn : Ctl
    {
        public readonly Label Word; readonly Sketch pic; readonly bool brush; readonly Color colour; readonly VisualElement paint;
        public Btn(string text, Action act, float size = 19, bool paper = false, Icon? icon = null, bool stroke = false, Face face = Face.Bold, Color? tint = null, Color? brushColour = null)
        {
            Act = act; onPaper = paper; brush = stroke; colour = tint ?? (paper ? Ui.Ink : stroke ? Ui.Ink : Ui.Cream); this.Row(Align.Center, Justify.Center); style.minHeight = 46; style.minWidth = 46; this.Pad(stroke ? 34 : 8, stroke ? 12 : 4);
            if (stroke)
            {
                paint = Ui.Box().At(paper ? -6 : -12, -4, paper ? -10 : -40, -4); /* the stroke runs dry on the right, so it goes on past the word */ var t = Ui.Pic("stroke"); if (t != null) { paint.style.backgroundImage = new StyleBackground(t); paint.style.backgroundSize = new BackgroundSize(Length.Percent(100), Length.Percent(100)); paint.style.unityBackgroundImageTintColor = brushColour ?? Ui.Gold; } else paint.style.backgroundColor = brushColour ?? Ui.Gold; Add(paint);
            }
            if (icon != null) { float s = size * Ui.Scale * (string.IsNullOrEmpty(text) ? 1.25f : 1.05f); pic = Sketch.Of(icon.Value, colour, s, !paper && !stroke); Add(pic); if (!string.IsNullOrEmpty(text)) pic.style.marginRight = 8; }
            Word = Ui.T(text ?? "", size, colour, face, TextAnchor.MiddleCenter, false); if (!paper && !stroke) Word.Soft(.95f); if (!string.IsNullOrEmpty(text)) Add(Word);
            generateVisualContent += Paint;
        }
        public Btn K(string key) { Key = key; name = key; return this; }
        public Btn Set(string text) { if (Word.text != text) Word.text = text; return this; }
        public Btn Enable(bool on) { if (Off == on) { Off = !on; Look(); } return this; }
        public override void Look() { style.opacity = Off ? .42f : 1; if (paint != null) { float s = Down ? .97f : Hot || Focused ? 1.05f : 1; paint.style.scale = new Scale(new Vector3(s, s, 1)); } this.Shift(0, Down && !Off ? 1.5f : 0); MarkDirtyRepaint(); }
        void Paint(MeshGenerationContext m)
        {
            float w = layout.width, h = layout.height; if (!(w > 2)) return; var p = m.painter2D; var c = onPaper || brush ? Ui.Rose : Ui.Gold;
            if (Focused) { var r = brush ? new Rect(-10, -8, w + 20, h + 16) : new Rect(-3, 1, w + 6, h - 2); if (!onPaper) Draw.Loop(p, Ui.Plum.A(.55f), Ui.Strong ? 7 : 5, r, seed); Draw.Loop(p, brush && !onPaper ? Ui.Cream : c, Ui.Strong ? 3.4f : 2.4f, r, seed); }
            else if (!brush && !Off && Word.parent == this) { float x0 = Word.layout.xMin, x1 = Word.layout.xMax, y = Mathf.Min(h - 3, Word.layout.yMax + 1); if (Hot || Down) Draw.Line(p, c, 2.2f, new Vector2(x0 - 1, y), new Vector2(x1 + 2, y), seed, 1.4f); else if (onPaper) Draw.Line(p, colour.A(.38f), 1.2f, new Vector2(x0, y), new Vector2(x1, y), seed, 1f); }
            else if (Hot && Word.parent != this) Draw.Loop(p, c.A(.8f), 1.8f, new Rect(2, 2, w - 4, h - 4), seed);
        }
    }

    /// One line of a settings page: words on the left, the thing itself on the right.
    public abstract class RowCtl : Ctl
    {
        protected readonly Label Word, Value; protected readonly VisualElement right; protected RowCtl(string text, string note, bool narrow)
        {
            onPaper = true; Key = text; style.minHeight = 48; this.Pad(8, 5); if (narrow) this.Col(); else this.Row(Align.Center, Justify.SpaceBetween); var left = Ui.Box(); left.style.flexShrink = 1; left.style.flexGrow = narrow ? 0 : 1; left.style.marginRight = narrow ? 0 : 14; Word = Ui.T(text, 17, Ui.Ink, Face.Bold); left.Add(Word); if (note != null) left.Add(Ui.T(note, 14.5f, Ui.InkSoft)); Add(left);
            right = Ui.Box().Row(Align.Center, narrow ? Justify.FlexStart : Justify.FlexEnd); right.style.flexShrink = 0; Add(right); Value = Ui.T("", 17, Ui.Ink, Face.Text, TextAnchor.MiddleRight, false); generateVisualContent += m => { float w = layout.width, h = layout.height; if (!(w > 2)) return; if (Focused) Draw.Loop(m.painter2D, Ui.Rose, Ui.Strong ? 3.4f : 2.2f, new Rect(-4, 0, w + 8, h), seed); else Draw.Line(m.painter2D, Ui.Ink.A(Hot ? .5f : .14f), Hot ? 1.6f : 1, new Vector2(8, h - 1), new Vector2(w - 8, h - 1), seed, .8f); };
        }
        public RowCtl K(string key) { Key = key; return this; }
    }
    /// A pencil line with a bird sitting on it. Slide the bird.
    public sealed class Slide : RowCtl
    {
        readonly Sketch rail; readonly Func<float> get; readonly Action<float> set; readonly float lo, hi, step; readonly Func<float, string> say; bool drag; readonly bool lazy; float held = float.NaN; float Now => float.IsNaN(held) ? get() : held;
        public Slide(string text, string note, Func<float> get, Action<float> set, float lo, float hi, float step, Func<float, string> say, bool narrow, bool lazy = false) : base(text, note, narrow)
        {
            this.lazy = lazy;
            this.get = get; this.set = set; this.lo = lo; this.hi = hi; this.step = step; this.say = say;
            rail = new Sketch((p, w, h) => { float t = Mathf.InverseLerp(lo, hi, Now), x = 12 + t * (w - 24), y = h * .62f; Draw.Line(p, Ui.Ink.A(.35f), 1.6f, new Vector2(8, y), new Vector2(w - 8, y), 5, 1); Draw.Line(p, Ui.Ink, 2.6f, new Vector2(8, y), new Vector2(x, y), 5, 1); Perched(p, new Vector2(x, y), Focused || Hot || drag ? 1.15f : 1); }, 190, 46) { pickingMode = PickingMode.Position };
            Value.style.width = 58 * Ui.Scale; right.With(rail, Value); Say(); Nudge = d => { Put(get() + d * step); return true; };
            rail.RegisterCallback<PointerDownEvent>(e => { drag = true; rail.CapturePointer(e.pointerId); At(e.localPosition.x); e.StopPropagation(); }); rail.RegisterCallback<PointerMoveEvent>(e => { if (drag) { At(e.localPosition.x); e.StopPropagation(); } });
            rail.RegisterCallback<PointerUpEvent>(e => { if (drag) { drag = false; rail.ReleasePointer(e.pointerId); if (!float.IsNaN(held)) { float v = held; held = float.NaN; set(v); } Heard?.Invoke(this, 3); rail.Again(); } e.StopPropagation(); }); rail.RegisterCallback<PointerCaptureOutEvent>(_ => drag = false);
        }
        static void Perched(Painter2D p, Vector2 o, float s) { s *= 11; Vector2 V(float x, float y) => o + new Vector2(x, y) * s; p.fillColor = Ui.Ink; p.BeginPath(); p.MoveTo(V(1.05f, -1.28f)); p.LineTo(V(.62f, -1.48f)); p.BezierCurveTo(V(.30f, -1.75f), V(-.02f, -1.45f), V(-.10f, -1.15f)); p.BezierCurveTo(V(-.45f, -.95f), V(-.80f, -.40f), V(-1.25f, .35f)); p.LineTo(V(-.92f, .38f)); p.LineTo(V(-.42f, -.18f)); p.BezierCurveTo(V(.10f, -.02f), V(.55f, -.45f), V(.60f, -1.05f)); p.ClosePath(); p.Fill(); Draw.Dot(p, Ui.Hex(0xE9DDC2), V(.40f, -1.32f), 1.3f); Draw.Pen(p, Ui.Ink, 1.3f); p.BeginPath(); p.MoveTo(V(0, -.15f)); p.LineTo(V(.05f, 0)); p.MoveTo(V(.18f, -.2f)); p.LineTo(V(.22f, 0)); p.Stroke(); }
        void At(float x) => Put(Mathf.Lerp(lo, hi, Mathf.InverseLerp(12, rail.contentRect.width - 12, x)));
        void Put(float v) { v = Mathf.Clamp(Mathf.Round(v / step) * step, lo, hi); if (drag && lazy) held = v; else if (Mathf.Abs(v - get()) > 1e-4f) set(v); Say(); }
        void Say() { Value.text = say(Now); rail.Again(); }
        public override void Press() { }
        public override void Look() { base.Look(); rail?.Again(); }
    }
    /// A box to tick, by hand.
    public sealed class Tick : RowCtl
    {
        readonly Sketch box; public readonly Func<bool> Get;
        public Tick(string text, string note, Func<bool> get, Action<bool> set) : base(text, note, false)
        {
            Get = get; box = new Sketch((p, w, h) => { Pen(p, w, h); if (get()) { Draw.Sign(p, Icon.Tick, Ui.Rose, new Vector2(w / 2 + 2, h / 2 - 3), 30); } }, 34, 34); right.Add(box); Act = () => { set(!get()); box.Again(); }; Nudge = d => { if (get() == d > 0) return false; set(d > 0); box.Again(); return true; };
        }
        void Pen(Painter2D p, float w, float h) { Draw.Line(p, Ui.Ink, 1.7f, new Vector2(5, 7), new Vector2(w - 5, 6), seed, 1); Draw.Line(p, Ui.Ink, 1.7f, new Vector2(w - 5, 5), new Vector2(w - 6, h - 5), seed + 1, 1); Draw.Line(p, Ui.Ink, 1.7f, new Vector2(w - 5, h - 6), new Vector2(5, h - 5), seed + 2, 1); Draw.Line(p, Ui.Ink, 1.7f, new Vector2(6, h - 5), new Vector2(5, 5), seed + 3, 1); }
        public void Refresh() => box.Again();
    }
    /// One of a few words. Press to go round, or step with left and right.
    public sealed class Pick : RowCtl
    {
        public Pick(string text, string note, string[] words, Func<int> get, Action<int> set, bool narrow) : base(text, note, narrow)
        {
            var a = Sketch.Of(Icon.Left, Ui.Ink, 18); var b = Sketch.Of(Icon.Right, Ui.Ink, 18); Value.style.unityTextAlign = TextAnchor.MiddleCenter; Value.style.minWidth = 104 * Ui.Scale; Value.text = words[Mathf.Clamp(get(), 0, words.Length - 1)]; right.With(a, Value, b);
            void Go(int d) { int n = (get() + d + words.Length) % words.Length; set(n); Value.text = words[n]; } Act = () => Go(1); Nudge = d => { Go(d); return true; };
        }
    }

    /// A page that scrolls by finger, wheel, stick or keys, with a thin pencil mark to say how far down you are.
    public sealed class Scroll : VisualElement
    {
        public readonly ScrollView V = new ScrollView(ScrollViewMode.Vertical); readonly Sketch mark; readonly Color c;
        public Scroll(bool paper = true)
        {
            c = paper ? Ui.Ink : Ui.Cream; this.Col(); style.flexShrink = 1; style.flexGrow = 1; pickingMode = PickingMode.Ignore; V.verticalScrollerVisibility = ScrollerVisibility.Hidden; V.horizontalScrollerVisibility = ScrollerVisibility.Hidden; V.mouseWheelScrollSize = 60; V.touchScrollBehavior = ScrollView.TouchScrollBehavior.Clamped; V.style.flexGrow = 1; V.contentContainer.style.paddingRight = 12; V.contentContainer.style.paddingLeft = 4; Add(V);
            mark = new Sketch((p, w, h) => { float all = V.contentContainer.layout.height, see = V.contentViewport.layout.height; if (!(all > see + 2)) return; float k = see / all, y = V.scrollOffset.y / Mathf.Max(1, all - see) * (1 - k) * h; Draw.Line(p, c.A(.16f), 1.2f, new Vector2(w / 2, 2), new Vector2(w / 2, h - 2), 3, .7f); Draw.Line(p, c.A(.75f), 3, new Vector2(w / 2, y + 3), new Vector2(w / 2, y + k * h - 3), 7, .7f); }).At(null, 0, -3, 0, 8); Add(mark);
            V.verticalScroller.valueChanged += _ => mark.Again(); V.contentContainer.RegisterCallback<GeometryChangedEvent>(_ => mark.Again()); V.contentViewport.RegisterCallback<GeometryChangedEvent>(_ => mark.Again());
        }
        public void Show(VisualElement e) { if (!V.Contains(e)) return; var r = e.ChangeCoordinatesTo(V.contentContainer, new Rect(0, 0, e.layout.width, e.layout.height)); float see = V.contentViewport.layout.height, y = V.scrollOffset.y; if (r.yMin < y + 12) y = r.yMin - 12; else if (r.yMax > y + see - 12) y = r.yMax - see + 12; else return; V.scrollOffset = new Vector2(0, Mathf.Clamp(y, 0, Mathf.Max(0, V.contentContainer.layout.height - see))); }
        public void By(float d) => V.scrollOffset = new Vector2(0, Mathf.Clamp(V.scrollOffset.y + d, 0, Mathf.Max(0, V.contentContainer.layout.height - V.contentViewport.layout.height)));
        public bool AtEnd => V.scrollOffset.y >= V.contentContainer.layout.height - V.contentViewport.layout.height - 1;
    }
}
