using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;
using UnityEngine.TextCore.Text;
using UnityEngine.UIElements;
using Cursor = UnityEngine.Cursor;
namespace Starlings
{
    public enum Face { Text, Bold, Italic, Title, Hand }

    /// Maud's world, flat: cream words laid on the painting, blue-black ink on torn paper. Colours, letters and small layout helpers.
    public static class Ui
    {
        public static readonly Color Cream = Hex(0xFFF6E4), CreamDim = Hex(0xEFE0C6), Ink = Hex(0x1E2547), InkSoft = Hex(0x4C4B5C), Pencil = Hex(0x6A635C), Gold = Hex(0xFFC867), Rose = Hex(0xB9472F), Plum = Hex(0x140D1C), Moss = Hex(0x4B6331), Sky = Hex(0x9CC6DA);
        public static float Scale = 1f;            // text size chosen in the settings
        public static bool Strong;                 // high contrast cues
        public static Color Hex(uint c, float a = 1) => new Color(((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f, a);
        public static Color A(this Color c, float a) { c.a = a; return c; }

        // ---- letters. Font assets are made from our own files, so nothing ever falls back to Unity's font.
        static readonly FontDefinition[] fonts = new FontDefinition[5]; static bool ready;
        static readonly string[] files = { "Spectral-Medium", "Spectral-SemiBold", "Spectral-MediumItalic", "SortsMillGoudy", "LaBelleAurore" };
        static readonly List<FontAsset> keep = new List<FontAsset>();
        public static void LoadFonts()
        {
            if (ready && keep.Count > 0 && keep.TrueForAll(k => k is not FontAsset a || (a && a.material))) return; ready = true; keep.Clear(); FontAsset serif = null;
            for (int i = 0; i < files.Length; i++)
            {
                var f = Resources.Load<Font>("Fonts/" + files[i]); if (f == null) { Debug.LogWarning("UI font missing: " + files[i]); continue; }
                FontAsset a = null; try { a = FontAsset.CreateFontAsset(f, 80, 12, GlyphRenderMode.SDFAA, 1024, 1024, AtlasPopulationMode.Dynamic, true); } catch (Exception e) { Debug.LogException(e); }
                if (a == null) { fonts[i] = FontDefinition.FromFont(f); continue; }
                a.hideFlags = HideFlags.DontSave; a.name = files[i]; keep.Add(a); if (i == (int)Face.Hand) Comma(a); if (i == 0) serif = a; else if (serif != null) a.fallbackFontAssetTable = new List<FontAsset> { serif };
                fonts[i] = FontDefinition.FromSDFFont(a);
            }
        }
        /// Her comma stands far away from the figures in the font file: 8 ,006. Pull it in on both sides.
        static void Comma(FontAsset a)
        {
            try { if (!a.TryAddCharacters(",") || !a.characterLookupTable.TryGetValue(',', out var c) || c.glyph == null) return; var m = c.glyph.metrics; float em = a.faceInfo.pointSize; c.glyph.metrics = new UnityEngine.TextCore.GlyphMetrics(m.width, m.height, m.horizontalBearingX - em * .22f, m.horizontalBearingY, m.horizontalAdvance - em * .29f); } catch (Exception e) { Debug.LogException(e); }
        }
        public static FontDefinition Font(Face f) => fonts[(int)f];

        /// Words. Sizes are design pixels before the player's text size.
        public static Label T(string s, float size, Color c, Face face = Face.Text, TextAnchor at = TextAnchor.UpperLeft, bool wrap = true)
        {
            var l = new Label(s) { pickingMode = PickingMode.Ignore, enableRichText = false }; var y = l.style; y.unityFontDefinition = Font(face); y.fontSize = size * Scale; y.color = c; y.unityTextAlign = at; y.whiteSpace = wrap ? WhiteSpace.Normal : WhiteSpace.NoWrap; y.flexShrink = wrap ? 1 : 0; l.Pad(0, 0).Mar(0, 0); return l;
        }
        /// Words laid straight on the painting, with a soft painted shadow so they can be read on any sky.
        public static Label Over(string s, float size, Color c, Face face = Face.Text, TextAnchor at = TextAnchor.UpperLeft, bool wrap = true) => T(s, size, c, face, at, wrap).Soft();
        public static Label Soft(this Label l, float a = .82f) { float s = l.style.fontSize.value.value; l.style.textShadow = new TextShadow { offset = new Vector2(0, Mathf.Max(1, s * .045f)), blurRadius = Mathf.Clamp(s * .22f, 3, 14), color = Plum.A(Strong ? 1 : a) }; return l; }
        /// The handwriting is one thin line. On the painting it is written with a fuller pen.
        public static Label Full(this Label l) { l.style.unityFontStyleAndWeight = FontStyle.Bold; return l; }
        /// Shrinks a line that would not fit in its parent. Never grows it.
        public static Label Fit(this Label l, float room = 0)
        {
            float full = l.style.fontSize.value.value; string was = null; float wasRoom = -1;
            void Look() { float r = room > 0 ? room : l.parent != null ? l.parent.contentRect.width : 0; if (float.IsNaN(r) || r <= 1 || l.panel == null || (l.text == was && Mathf.Abs(r - wasRoom) < .5f)) return; was = l.text; wasRoom = r; float now = Mathf.Max(1, l.resolvedStyle.fontSize); float w = l.MeasureTextSize(l.text, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x * full / now; float want = w > r ? Mathf.Floor(full * r / w * 4) / 4 : full; if (Mathf.Abs(want - now) > .2f) l.style.fontSize = want; }
            l.RegisterCallback<GeometryChangedEvent>(_ => Look()); l.RegisterCallback<ChangeEvent<string>>(_ => Look()); return l;
        }

        // ---- layout
        public static E At<E>(this E e, float? l = null, float? t = null, float? r = null, float? b = null, float? w = null, float? h = null) where E : VisualElement { var s = e.style; s.position = Position.Absolute; if (l != null) s.left = l.Value; if (t != null) s.top = t.Value; if (r != null) s.right = r.Value; if (b != null) s.bottom = b.Value; if (w != null) s.width = w.Value; if (h != null) s.height = h.Value; return e; }
        public static E Fill<E>(this E e) where E : VisualElement => e.At(0, 0, 0, 0);
        public static E Size<E>(this E e, float w, float h) where E : VisualElement { if (w > 0) { e.style.width = w; e.style.flexShrink = 0; } if (h > 0) { e.style.height = h; e.style.flexShrink = 0; } return e; }
        public static E Row<E>(this E e, Align a = Align.Center, Justify j = Justify.FlexStart, bool wrap = false) where E : VisualElement { e.style.flexDirection = FlexDirection.Row; e.style.alignItems = a; e.style.justifyContent = j; if (wrap) e.style.flexWrap = Wrap.Wrap; return e; }
        public static E Col<E>(this E e, Align a = Align.Stretch, Justify j = Justify.FlexStart) where E : VisualElement { e.style.flexDirection = FlexDirection.Column; e.style.alignItems = a; e.style.justifyContent = j; return e; }
        public static E Pad<E>(this E e, float x, float y) where E : VisualElement { e.style.paddingLeft = e.style.paddingRight = x; e.style.paddingTop = e.style.paddingBottom = y; return e; }
        public static E Mar<E>(this E e, float x, float y) where E : VisualElement { e.style.marginLeft = e.style.marginRight = x; e.style.marginTop = e.style.marginBottom = y; return e; }
        public static E Top<E>(this E e, float y) where E : VisualElement { e.style.marginTop = y; return e; }
        public static E Left<E>(this E e, float x) where E : VisualElement { e.style.marginLeft = x; return e; }
        public static E Grow<E>(this E e, float g = 1) where E : VisualElement { e.style.flexGrow = g; e.style.flexShrink = 1; e.style.flexBasis = 0; return e; }
        public static E Dead<E>(this E e) where E : VisualElement { e.pickingMode = PickingMode.Ignore; return e; }
        public static E See<E>(this E e, bool on) where E : VisualElement { var d = on ? DisplayStyle.Flex : DisplayStyle.None; if (e.style.display.keyword != StyleKeyword.Undefined || e.style.display.value != d) e.style.display = d; return e; }
        public static E Fade<E>(this E e, float a) where E : VisualElement { a = Mathf.Clamp01(a); if (e.style.opacity.keyword != StyleKeyword.Undefined || Mathf.Abs(e.style.opacity.value - a) > .004f || (a == 0 && e.style.opacity.value != 0) || (a == 1 && e.style.opacity.value != 1)) e.style.opacity = a; return e; }
        public static E Shift<E>(this E e, float x, float y) where E : VisualElement { e.style.translate = new Translate(x, y); return e; }
        public static E Turn<E>(this E e, float deg) where E : VisualElement { e.style.rotate = new Rotate(deg); return e; }
        public static E Zoom<E>(this E e, float s) where E : VisualElement { e.style.scale = new Scale(new Vector3(s, s, 1)); return e; }
        public static E Name<E>(this E e, string n) where E : VisualElement { e.name = n; return e; }
        public static E With<E>(this E e, params VisualElement[] kids) where E : VisualElement { foreach (var k in kids) if (k != null) e.Add(k); return e; }
        public static VisualElement Box() => new VisualElement { pickingMode = PickingMode.Ignore };
        public static VisualElement Gap(float h) { var e = Box(); e.style.height = h; e.style.flexShrink = 0; return e; }

        static readonly Dictionary<string, Texture2D> pics = new Dictionary<string, Texture2D>();
        public static Texture2D Pic(string name) { if (!pics.TryGetValue(name, out var t) || t == null) pics[name] = t = Resources.Load<Texture2D>("UI/" + name); return t; }
        /// A picture stretched over an element in nine slices. The slices keep the shape they have in the picture at this width.
        public static E Paper<E>(this E e, string pic, float sl, float st, float sr, float sb, bool byHeight = false) where E : VisualElement
        {
            var t = Pic(pic); if (t == null) { e.style.backgroundColor = Hex(0xE9DDC2); return e; }
            e.style.backgroundImage = new StyleBackground(t); e.style.backgroundSize = new BackgroundSize(Length.Percent(100), Length.Percent(100)); e.style.unitySliceLeft = (int)sl; e.style.unitySliceTop = (int)st; e.style.unitySliceRight = (int)sr; e.style.unitySliceBottom = (int)sb;
            e.RegisterCallback<GeometryChangedEvent>(v => { float k = byHeight ? v.newRect.height / t.height : v.newRect.width / t.width; if (k > .01f) e.style.unitySliceScale = Mathf.Clamp(k, .12f, 1.6f); }); return e;
        }

        // ---- numbers: 1,204 stays whole, big ones get short
        public static string Num(double v)
        {
            if (double.IsNaN(v)) return "0"; if (double.IsInfinity(v)) return "countless"; bool neg = v < 0; if (neg) v = -v; string s;
            if (v < 10000) s = Group((long)Math.Floor(v + 1e-6)); else if (v < 999500) s = Short(v / 1e3) + "k"; else if (v < 999.5e6) s = Short(v / 1e6) + "m"; else if (v < 999.5e9) s = Short(v / 1e9) + "bn"; else if (v < 1e15) s = Short(v / 1e12) + "tn"; else s = v.ToString("0.0e0", System.Globalization.CultureInfo.InvariantCulture); return neg ? "-" + s : s;
        }
        /// The flock is always written out in full. She counted them.
        public static string Whole(double v) => Group((long)Math.Floor(Math.Max(0, Math.Min(v, 9e17)) + 1e-6));
        static string Short(double v) => (v < 99.95 ? Math.Floor(v * 10 + 1e-6) / 10 : Math.Floor(v)).ToString(v < 99.95 ? "0.#" : "0", System.Globalization.CultureInfo.InvariantCulture);
        static string Group(long n) => n.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture);
        public static string Rate(double v) => v < 10 ? (Math.Floor(v * 10) / 10).ToString("0.#", System.Globalization.CultureInfo.InvariantCulture) : Num(v);
        public static string Span(double sec)
        {
            long m = (long)(sec / 60); if (m < 1) return "a moment"; if (m < 60) return m == 1 ? "a minute" : Count((int)m) + " minutes"; long h = m / 60; if (h < 24) return h == 1 ? "an hour" : Count((int)h) + " hours"; long d = h / 24; return d == 1 ? "a day" : d < 400 ? Count((int)d) + " days" : "a very long time";
        }
        static readonly string[] small = { "no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve" };
        public static string Count(int n) => n >= 0 && n < small.Length ? small[n] : Group(n);
        public static string Bird(BirdKind k) => k switch { BirdKind.Rose => "Rose-coloured starling", BirdKind.White => "White starling", _ => k.ToString() };
        public static string Money(Currency c) => c == Currency.Seed ? "seed" : c == Currency.Murmur ? "murmur" : "north";
        public static float Ease(float x) { x = Mathf.Clamp01(x); return x * x * (3 - 2 * x); }
        public static float Out(float x) { x = 1 - Mathf.Clamp01(x); return 1 - x * x * x; }
    }
}
