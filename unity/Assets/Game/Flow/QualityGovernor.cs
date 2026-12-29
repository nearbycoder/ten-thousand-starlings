using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace Starlings
{
    /// Picks a quality tier from the machine, then trusts the clock more than the name of the graphics card.
    /// It steps down soon when frames are late, up only after a long calm stretch, and never up again to a tier that has already failed today.
    public sealed class QualityGovernor
    {
        readonly Director D; float _slow, _fast, _wait = 6f; int _ceiling = 3; float _avg = 0.016f; int _crawl; float _scale = 1f;
        public QualityGovernor(Director d) { D = d; }
        static readonly int[] Caps = { 1200, 3000, 6000, 10000 };
        public int Cap(Quality q) => Mathf.Clamp(D.Args.Int("cap", Test), 1, Caps[(int)q]);
        public int Test = 10000;                      // the autopilot in a hurry draws fewer birds; the rules count them all the same
        public bool Automatic => D.O.QualityChoice < 0 && !D.Args.Has("quality") && !D.Args.Has("shot");
        public float FrameMs => _avg * 1000f;

        public Quality First()
        {
            if (D.Args.Has("quality")) return D.Args.Enum("quality", Quality.High);
            if (D.O.QualityChoice >= 0) return (Quality)Mathf.Clamp(D.O.QualityChoice, 0, 3);
            if (D.Args.Has("shot")) return Quality.High;
            int kept = Store.AutoQuality; int guess = (int)Guess(); return (Quality)(kept >= 0 ? Mathf.Clamp(kept, 0, Mathf.Min(3, guess + 1)) : guess);
        }
        static Quality Guess()
        {
            bool web = Application.platform == RuntimePlatform.WebGLPlayer, mobile = Application.isMobilePlatform || WebPage.Mobile; string gpu = (SystemInfo.graphicsDeviceName ?? "").ToLowerInvariant(); int vram = SystemInfo.graphicsMemorySize;
            if (gpu.Contains("swiftshader") || gpu.Contains("llvmpipe") || gpu.Contains("basic render")) return Quality.Low;
            if (mobile) return SystemInfo.processorCount >= 8 && WebPage.MemoryGb >= 6 && !web ? Quality.Medium : Quality.Low;
            bool weak = gpu.Contains("intel") && !gpu.Contains("arc"), strong = gpu.Contains("rtx") || gpu.Contains("radeon rx") || gpu.Contains("rx 6") || gpu.Contains("rx 7") || gpu.Contains("rx 9") || gpu.Contains("m1 ") || gpu.Contains("m2") || gpu.Contains("m3") || gpu.Contains("m4") || gpu.Contains("m5") || gpu.Contains("arc");
            if (web) return weak ? Quality.Low : strong ? Quality.High : Quality.Medium;
            if (weak) return Quality.Medium; if (strong && (vram == 0 || vram >= 6000)) return Quality.Ultra; return vram >= 3500 ? Quality.High : Quality.Medium;
        }

        public void Apply(Quality q)
        {
            int i = (int)q; if (QualitySettings.GetQualityLevel() != i && QualitySettings.names.Length > i) QualitySettings.SetQualityLevel(i, true);
            if (D.G != null) D.G.VisibleCap = Cap(q);
            bool phone = Application.isMobilePlatform; int fps = D.Args.Int("fps", 0);
            if (!Application.isBatchMode) { QualitySettings.vSyncCount = fps > 0 || phone ? 0 : 1; Application.targetFrameRate = fps > 0 ? fps : phone ? 60 : -1; }
            _scale = 1f; Scale(); _slow = _fast = 0; _wait = 4f;
        }
        // Render scale is set for the size of the screen: a 4K screen does not need four times the paint.
        void Scale()
        {
            if (!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset a)) return; int i = (int)D.Q; float px = (float)Mathf.Max(1, Screen.width) * Mathf.Max(1, Screen.height);
            if (D.Args.Has("shot")) { a.renderScale = 1f; return; }
            float budget = new[] { 1.0e6f, 1.9e6f, 3.9e6f, 8.4e6f }[i]; float s = Mathf.Clamp(Mathf.Sqrt(budget / px), 0.5f, 1f) * _scale; a.renderScale = Mathf.Max(0.45f, Mathf.Round(s * 20f) / 20f);
        }
        int _w, _h;
        public void Tick(float real)
        {
            if (Screen.width != _w || Screen.height != _h) { _w = Screen.width; _h = Screen.height; Scale(); }
            if (D.Hidden || !D.Focused || real <= 0 || D.Speed != 1f || Application.isBatchMode) return;
            // One long frame is a hiccup (a tab coming back, a level going up). Five in a row is a machine on its knees, and that is when stepping down matters most.
            if (real > 0.5f) { if (++_crawl < 5) return; real = 0.5f; _avg = Mathf.Max(_avg, 0.1f); } else _crawl = 0;
            _avg = Mathf.Lerp(_avg, real, 0.04f); if (_wait > 0) { _wait -= real; return; } if (!Automatic || D.Curtain.Holding) return;
            bool phone = Application.isMobilePlatform || WebPage.Mobile; float late = phone ? 1f / 28f : 1f / 47f, easy = phone ? 1f / 50f : 1f / 57f;
            if (_avg > late) { _slow += real; _fast = 0; } else if (_avg < easy) { _fast += real; _slow = Mathf.Max(0, _slow - real * 2); } else { _slow = Mathf.Max(0, _slow - real); _fast = 0; }
            if (_slow > 3.5f)
            {
                _slow = 0; _wait = 4f;
                if (_scale > 0.8f && _avg < late * 1.5f) { _scale = 0.78f; Scale(); return; }                       // a little softer first
                if (D.Q > Quality.Low) { _ceiling = (int)D.Q - 1; _scale = 1f; D.SetQuality(D.Q - 1); Store.AutoQuality = (int)D.Q; }
                else if (_scale > 0.6f) { _scale = 0.62f; Scale(); }
            }
            else if (_fast > 45f)
            {
                _fast = 0; if (_scale < 1f) { _scale = 1f; Scale(); return; }
                // With vertical sync the clock cannot tell how much room is left, so a step up is a careful try, one at a time.
                if ((int)D.Q < _ceiling && (int)D.Q < 3 && !phone) { int was = _ceiling; D.SetQuality(D.Q + 1); _ceiling = was; _wait = 3f; Store.AutoQuality = (int)D.Q; }
            }
        }
    }
}
