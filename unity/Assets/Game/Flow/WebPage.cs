using Starlings.Core;
using UnityEngine;
#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif
namespace Starlings
{
    /// The browser around the game (Assets/Plugins/WebGL/Starlings.jslib). Everything here does nothing on other platforms.
    /// window.__starlings = { phase, act, flock, fps, errors, lastError, evenings, autopilot, done, ok }
    public static class WebPage
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void TtsWatch(string obj); [DllImport("__Internal")] static extern void TtsPut(string k, string v); [DllImport("__Internal")] static extern string TtsGet(string k);
        [DllImport("__Internal")] static extern void TtsFlush(); [DllImport("__Internal")] static extern void TtsStatus(string phase, string act, double flock, float fps, int errors, string last, int evenings, string pilot, int done, int cap);
        [DllImport("__Internal")] static extern int TtsCalm(); [DllImport("__Internal")] static extern float TtsWide(); [DllImport("__Internal")] static extern int TtsMobile(); [DllImport("__Internal")] static extern float TtsMemory(); [DllImport("__Internal")] static extern void TtsCopy(string t);
        public static void Watch(string o) => TtsWatch(o); public static void Put(string k, string v) => TtsPut(k, v); public static string Get(string k) => TtsGet(k); public static void Flush() => TtsFlush();
        /// Width of the picture on the page in CSS pixels.
        public static float Wide => TtsWide(); public static bool Calm => TtsCalm() != 0; public static bool Mobile => TtsMobile() != 0; public static float MemoryGb => TtsMemory(); public static void Copy(string t) => TtsCopy(t);
        public static void Status(Director d) { var g = d.G; TtsStatus(g.Phase.ToString(), g.S.Act.ToString(), g.S.Flock, d.Fps, d.Errors, d.LastError, g.S.Evenings, d.Pilot ? d.Pilot.Line : "", d.Pilot && d.Pilot.Done ? (d.Pilot.Ok ? 1 : 2) : 0, g.VisibleCap); }
#else
        public static void Watch(string o) { } public static void Put(string k, string v) { } public static string Get(string k) => ""; public static void Flush() { }
        public static float Wide => 0; public static bool Calm => false; public static bool Mobile => Application.isMobilePlatform; public static float MemoryGb => SystemInfo.systemMemorySize / 1024f; public static void Copy(string t) => GUIUtility.systemCopyBuffer = t;
        public static void Status(Director d) { }
#endif
    }
}
