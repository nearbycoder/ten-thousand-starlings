using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
namespace Starlings
{
    /// Parameters from the address bar (?act=city&flock=8000), the command line (act=city flock=8000) or a capture line.
    /// act flock dusk phase seed shot autoplay speed quality mute nohud nosave limit cap lab=6:0
    public sealed class Args
    {
        readonly Dictionary<string, string> _d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        public readonly string Line;
        public Args(string line)
        {
            Line = line ?? "";
            foreach (var w in Line.Split(new[] { ' ', '&', '\t', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            { int i = w.IndexOf('='); if (i < 0) _d[w] = "1"; else _d[w.Substring(0, i)] = Uri.UnescapeDataString(w.Substring(i + 1)); }
        }
        static readonly HashSet<string> Known = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "act", "flock", "dusk", "phase", "seed", "shot", "autoplay", "speed", "quality", "mute", "nohud", "hud", "nosave", "lab", "fps", "calm", "text", "limit", "cap" };
        public static Args FromEnvironment()
        {
            string line = "";
#if UNITY_WEBGL && !UNITY_EDITOR
            string u = Application.absoluteURL ?? ""; int q = u.IndexOf('?'); if (q >= 0) { line = u.Substring(q + 1); int h = line.IndexOf('#'); if (h >= 0) line = line.Substring(0, h); }
#else
            try { foreach (var a in Environment.GetCommandLineArgs()) { var w = a.TrimStart('-'); int i = w.IndexOf('='); if (Known.Contains(i < 0 ? w : w.Substring(0, i))) line += w + " "; } } catch { }
#endif
            return new Args(line);
        }
        public bool Has(string k) => _d.ContainsKey(k);
        public bool Flag(string k) => _d.TryGetValue(k, out var v) && v != "0" && v != "false";
        public string Get(string k, string or) => _d.TryGetValue(k, out var v) ? v : or;
        public float Float(string k, float or) => _d.TryGetValue(k, out var v) && float.TryParse(v, NumberStyles.Float, CultureInfo.InvariantCulture, out var f) ? f : or;
        public int Int(string k, int or) => (int)Float(k, or);
        public ulong ULong(string k, ulong or) => _d.TryGetValue(k, out var v) && ulong.TryParse(v, out var f) ? f : or;
        public T Enum<T>(string k, T or) where T : struct { if (!_d.TryGetValue(k, out var v)) return or; return System.Enum.TryParse<T>(v, true, out var e) ? e : or; }
        public bool HasState => Has("act") || Has("flock") || Has("dusk") || Has("phase");
    }
}
