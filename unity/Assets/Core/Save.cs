using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
namespace Starlings.Core
{
    /// The save is plain text: "TTS 2", then key=value lines, then "#" and a checksum. Written and read by hand.
    /// Reading never throws. A line that is damaged is skipped, the rest is kept, and everything is put back inside sensible limits.
    /// Export text is the same thing in base64, so it survives being pasted anywhere. Load takes either.
    public static class SaveText
    {
        public const int Current = 2;
        static readonly CultureInfo C = CultureInfo.InvariantCulture;

        public static string Write(GameState s)
        {
            var b = new StringBuilder(8192); b.Append("TTS ").Append(Current).Append('\n');
            void D(string k, double v) => b.Append(k).Append('=').Append(v.ToString("R", C)).Append('\n'); void I(string k, long v) => b.Append(k).Append('=').Append(v.ToString(C)).Append('\n'); void T(string k, string v) => b.Append(k).Append('=').Append(v).Append('\n');
            D("flock", s.Flock); D("best", s.FlockEver); D("seed", s.Seed); D("murmur", s.Murmur); D("north", s.North); D("seedever", s.SeedEver); D("murmurever", s.MurmurEver); I("act", (int)s.Act); I("open", s.ActsOpen); I("migrations", s.Migrations); T("home", Clean(s.HomeLeader)); I("evenings", s.Evenings); D("play", Math.Round(s.PlaySeconds, 1)); I("dances", s.FalconDances); I("threads", s.Threads); I("lamps", s.LampsOut); I("ended", s.EndingSeen ? 1 : 0); I("endless", s.Endless ? 1 : 0); I("seen", s.LastSeenUnix); b.Append("rng=").Append(s.Rng.ToString(C)).Append('\n');
            b.Append("done="); for (int i = 0; i < 5; i++) b.Append(s.GoalsDone[i] ? '1' : '0'); b.Append('\n'); b.Append("progress="); for (int i = 0; i < 5; i++) { if (i > 0) b.Append(','); b.Append(s.GoalProgress[i].ToString("0.####", C)); } b.Append('\n');
            b.Append("owned="); Dict(b, s.Owned); b.Append('\n'); b.Append("leaders="); for (int i = 0; i < s.Leaders.Count; i++) { if (i > 0) b.Append(','); b.Append(Clean(s.Leaders[i])); } b.Append('\n'); b.Append("flags="); Dict(b, s.Flags); b.Append('\n');
            foreach (var e in s.Echoes) { var raw = new byte[e.Path.Count * 2]; for (int i = 0; i < e.Path.Count; i++) { raw[2 * i] = (byte)(e.Path[i] & 255); raw[2 * i + 1] = (byte)(e.Path[i] >> 8 & 255); } b.Append("echo=").Append((int)e.Act).Append(';').Append(e.Seed.ToString("R", C)).Append(';').Append(e.Murmur.ToString("R", C)).Append(';').Append(e.Birds.ToString("R", C)).Append(';').Append(e.Seconds.ToString("0.##", C)).Append(';').Append(Convert.ToBase64String(raw)).Append('\n'); }
            string body = b.ToString(); return body + "#" + Sum(body);
        }
        static void Dict(StringBuilder b, Dictionary<string, int> d) { bool first = true; foreach (var kv in d) { if (!first) b.Append(','); first = false; b.Append(Clean(kv.Key)).Append(':').Append(kv.Value.ToString(C)); } }
        static string Clean(string s) { if (string.IsNullOrEmpty(s)) return ""; foreach (char c in s) if (c == ',' || c == ':' || c == ';' || c == '=' || c == '\n' || c == '\r') { var q = new StringBuilder(); foreach (char k in s) if (!(k == ',' || k == ':' || k == ';' || k == '=' || k == '\n' || k == '\r')) q.Append(k); return q.ToString(); } return s; }
        static string Sum(string s) { ulong h = 14695981039346656037UL; for (int i = 0; i < s.Length; i++) { h ^= s[i]; h *= 1099511628211UL; } return h.ToString("x16", C); }

        public static string ToExport(string save) => string.IsNullOrEmpty(save) ? "" : Convert.ToBase64String(Encoding.UTF8.GetBytes(save));
        static string Unwrap(string t)
        {
            if (t == null) return null; t = t.Trim(' ', '\n', '\r', '\t', '\uFEFF', '"', '`'); if (t.StartsWith("TTS", StringComparison.Ordinal)) return t;
            try { var q = new StringBuilder(t.Length); foreach (char c in t) if (c > ' ') q.Append(c); while (q.Length % 4 != 0) q.Append('='); return Encoding.UTF8.GetString(Convert.FromBase64String(q.ToString())); } catch (Exception) { return t; }
        }

        /// Null when nothing usable is left. intact = the checksum matched.
        public static GameState Read(string text, out bool intact)
        {
            intact = false;
            try
            {
                text = Unwrap(text); if (string.IsNullOrEmpty(text) || text.Length > 4000000) return null; text = text.Replace("\r\n", "\n"); int h = text.LastIndexOf('#'); if (h > 0) { string body = text.Substring(0, h); intact = Sum(body) == text.Substring(h + 1).Trim(); }
                var s = new GameState(); int version = Current; bool flock = false; int good = 0;
                foreach (var line in text.Split('\n'))
                {
                    if (line.StartsWith("TTS", StringComparison.Ordinal)) { if (line.Length > 4 && int.TryParse(line.Substring(4), NumberStyles.Integer, C, out int v) && v > 0) version = v; continue; }
                    int e = line.IndexOf('='); if (e <= 0) continue; string k = line.Substring(0, e), val = line.Substring(e + 1);
                    if (version < 2) { if (k == "birds") k = "flock"; else if (k == "food") k = "seed"; else if (k == "beauty") k = "murmur"; else if (k == "acts") k = "open"; else if (k == "roosts") k = "owned"; }   // version 1 used these names
                    bool ok = true;
                    switch (k)
                    {
                        case "flock": ok = Num(val, out s.Flock); flock |= ok; break; case "best": ok = Num(val, out s.FlockEver); break; case "seed": ok = Num(val, out s.Seed); break; case "murmur": ok = Num(val, out s.Murmur); break; case "north": ok = Num(val, out s.North); break; case "seedever": ok = Num(val, out s.SeedEver); break; case "murmurever": ok = Num(val, out s.MurmurEver); break; case "play": ok = Num(val, out s.PlaySeconds); break;
                        case "act": { ok = Int(val, out int n); if (ok) s.Act = (ActId)Math.Max(0, Math.Min(4, n)); break; } case "open": ok = Int(val, out s.ActsOpen); break; case "migrations": ok = Int(val, out s.Migrations); break; case "home": s.HomeLeader = val; break; case "evenings": ok = Int(val, out s.Evenings); break; case "dances": ok = Int(val, out s.FalconDances); break; case "threads": ok = Int(val, out s.Threads); break; case "lamps": ok = Int(val, out s.LampsOut); break; case "ended": s.EndingSeen = val == "1"; break; case "endless": s.Endless = val == "1"; break;
                        case "seen": ok = long.TryParse(val, NumberStyles.Integer, C, out s.LastSeenUnix); break; case "rng": ok = ulong.TryParse(val, NumberStyles.Integer, C, out s.Rng); break;
                        case "done": for (int i = 0; i < 5 && i < val.Length; i++) s.GoalsDone[i] = val[i] == '1'; break; case "progress": { var p = val.Split(','); for (int i = 0; i < 5 && i < p.Length; i++) if (Num(p[i], out double d)) s.GoalProgress[i] = (float)d; break; }
                        case "owned": ReadDict(val, s.Owned); break; case "flags": ReadDict(val, s.Flags); break; case "leaders": foreach (var l in val.Split(',')) if (l.Length > 0 && !s.Leaders.Contains(l)) s.Leaders.Add(l); break; case "echo": ok = ReadEcho(val, s); break; default: ok = false; break;
                    }
                    if (ok) good++;
                }
                if (!flock && s.FlockEver >= 1 && good >= 5) { flock = true; s.Flock = s.Migrations > 0 ? Math.Min(s.FlockEver, 600) : s.FlockEver; }   // the count itself was smudged: the best ever is the next best witness
                if (!flock || good < 5) return null; s.Version = Current; Mend(s); return s;
            }
            catch (Exception) { return null; }
        }
        static bool Num(string t, out double v) { if (double.TryParse(t, NumberStyles.Float, C, out v) && !double.IsNaN(v) && !double.IsInfinity(v)) return true; v = 0; return false; }
        static bool Int(string t, out int v) => int.TryParse(t, NumberStyles.Integer, C, out v);
        static void ReadDict(string t, Dictionary<string, int> d) { foreach (var p in t.Split(',')) { int c = p.LastIndexOf(':'); if (c > 0 && int.TryParse(p.Substring(c + 1), NumberStyles.Integer, C, out int v) && d.Count < 600) d[p.Substring(0, c)] = v; } }
        static bool ReadEcho(string t, GameState s)
        {
            var p = t.Split(';'); if (p.Length < 6 || !Int(p[0], out int a) || a < 0 || a > 4) return false; var e = new Echo { Act = (ActId)a }; if (!Num(p[1], out e.Seed) || !Num(p[2], out e.Murmur) || !Num(p[3], out e.Birds) || !Num(p[4], out double sec)) return false; e.Seconds = (float)sec;
            byte[] raw; try { raw = Convert.FromBase64String(p[5]); } catch (Exception) { raw = Array.Empty<byte>(); } for (int i = 0; i + 3 < raw.Length && e.Path.Count < 4800; i += 4) { e.Path.Add((short)(raw[i] | raw[i + 1] << 8)); e.Path.Add((short)(raw[i + 2] | raw[i + 3] << 8)); } foreach (var o in s.Echoes) if (o.Act == e.Act) return false; s.Echoes.Add(e); return true;
        }

        /// Everything back inside its limits, whatever was in the file.
        public static void Mend(GameState s)
        {
            double L(double v, double a, double b) => double.IsNaN(v) ? a : v < a ? a : v > b ? b : v; s.Flock = Math.Floor(L(s.Flock, 1, 10000)); s.FlockEver = Math.Floor(L(s.FlockEver, s.Flock, 10000)); s.Seed = L(s.Seed, 0, 1e12); s.Murmur = L(s.Murmur, 0, 1e12); s.North = Math.Floor(L(s.North, 0, 1000)); s.SeedEver = L(s.SeedEver, s.Seed, 1e13); s.MurmurEver = L(s.MurmurEver, s.Murmur, 1e13); s.PlaySeconds = L(s.PlaySeconds, 0, 1e9);
            s.ActsOpen = Math.Max(1, Math.Min(5, s.ActsOpen)); for (int i = 0; i < 4; i++) if (s.GoalsDone[i]) s.ActsOpen = Math.Max(s.ActsOpen, i + 2); if ((int)s.Act >= s.ActsOpen) s.Act = (ActId)(s.ActsOpen - 1); s.Migrations = Math.Max(0, Math.Min(3, s.Migrations)); const int Many = 1000000000; s.Evenings = Math.Max(0, Math.Min(1000000, s.Evenings)); s.FalconDances = Math.Max(0, Math.Min(Many, s.FalconDances)); s.Threads = Math.Max(0, Math.Min(Many, s.Threads)); s.LampsOut = Math.Max(0, Math.Min(Many, s.LampsOut)); if (s.Rng == 0) s.Rng = 88172645463325252UL; if (s.LastSeenUnix < 0) s.LastSeenUnix = 0;
            for (int i = 0; i < 5; i++) s.GoalProgress[i] = float.IsNaN(s.GoalProgress[i]) ? 0 : Math.Max(0, Math.Min(1, s.GoalProgress[i])); if (Content.FindLeader(s.HomeLeader) == null) s.HomeLeader = ""; if (s.EndingSeen) s.GoalsDone[4] = true; if (s.GoalsDone[4]) { s.ActsOpen = 5; s.Flock = s.FlockEver = 10000; }   // the far shore is ten thousand, or it did not happen
            foreach (var k in new List<string>(s.Flags.Keys)) { int v = s.Flags[k], hi = k == "x.ship" ? 5 : k == "x.stars" ? 0x7FFF : k.StartsWith("kept.", StringComparison.Ordinal) ? Content.Find(k.Substring(5))?.Max ?? 0 : Many; s.Flags[k] = k == "x.stars" ? v & hi : Math.Max(0, Math.Min(hi, v)); }
            var bad = new List<string>(); foreach (var kv in s.Owned) { var u = Content.Find(kv.Key); if (u == null || kv.Value < 1) bad.Add(kv.Key); } foreach (var k in bad) s.Owned.Remove(k); foreach (var u in Content.Upgrades) if (s.Owned.TryGetValue(u.Id, out int n) && n > u.Max) s.Owned[u.Id] = u.Max; s.Leaders.RemoveAll(id => { var u = Content.Find(id); return u == null || !u.Leader || !s.Owned.ContainsKey(id); });
            foreach (var e in s.Echoes) { e.Seed = L(e.Seed, 0, 1e9); e.Murmur = L(e.Murmur, 0, 1e8); e.Birds = L(e.Birds, 0, 10000); e.Seconds = (float)L(e.Seconds, 1, 3600); }
        }
    }

    public sealed partial class Game
    {
        public string Save() => SaveText.Write(S);
        /// The save as text to copy out. Load accepts it.
        public string Export() => SaveText.ToExport(Save());
        /// True when the last Load found damage and mended it.
        public bool LoadMended { get; private set; }
        /// Never throws. Returns false and leaves a fresh game when the text is damaged beyond repair.
        public bool Load(string text)
        {
            var s = SaveText.Read(text, out bool intact); LoadMended = s != null && !intact; Fresh(s ?? new GameState { Rng = Mix(seed) }); return s != null;
        }
        /// Start again from one bird.
        public void Restart() => Fresh(new GameState { Rng = Mix(seed + (ulong)(clock * 1000)) });
        void Fresh(GameState s)
        {
            S = s; ClearThings(); Events.Clear(); fal = null; train = storm = null; qCount = 0; quiet = 0; SetPiece = false; Tension = 0; Dawn01 = 0; EveningSeed = EveningMurmur = EveningBirds = 0; EveningT = 0; EveningLength = 50; Drifting = false; owed = 0; idleT = 0; dashT = boostT = 0; Array.Clear(echoT, 0, 5); Recalc();
            Flock.Settle = 0; Flock.SettleSeconds = 9; Flock.Draw = false; Flock.SetBounds(-1000, 0.6f, 2000, 200); Phase = Phase.Title; phaseT = 0; Dusk01 = duskFrom[(int)s.Act]; Flock.Reset(Shown, StartX, StartY + ViewFor(Shown) * 0.1f); if (s.Flock <= 1) Flock.Reset(1, StartX, StartY); UpdateView(true); RefreshGoal();
        }
    }
}
