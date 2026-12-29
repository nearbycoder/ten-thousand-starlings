using System;
using System.Globalization;
using System.IO;
using System.Text;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// Saves and options. Two files take turns, a third is a backup from when we last loaded well. Each is written whole to a side file and then moved,
    /// so a power cut or a closed tab can only ever cost the last ten seconds. In the browser the same text also goes to localStorage, which is written at once.
    public sealed class Store
    {
        const string Magic = "TTS1"; readonly string _dir; bool _off; long _seq; string _last = ""; float _backupAt;
        public bool Exists { get; private set; }            // a game was found when we started: the title can say "Continue"
        public string Note { get; private set; } = "";      // something to tell the player ("an older save was used")
        public bool Off { get => _off; set => _off = value; }   // a staged picture must never write over a real game
        public Store(bool off) { _off = off; _dir = Application.persistentDataPath; if (!off) try { Directory.CreateDirectory(_dir); } catch { } }
        string P(int i) => Path.Combine(_dir, i == 0 ? "flock-a.sav" : i == 1 ? "flock-b.sav" : "flock-backup.sav");
        static string Key(int i) => "ten-thousand-starlings." + (i == 0 ? "a" : i == 1 ? "b" : "backup");

        static uint Sum(string s) { uint h = 2166136261; foreach (char c in s) { h = (h ^ (byte)c) * 16777619; h = (h ^ (byte)(c >> 8)) * 16777619; } return h; }
        static string Wrap(long seq, long unix, string body) => Magic + " " + seq.ToString(CultureInfo.InvariantCulture) + " " + unix.ToString(CultureInfo.InvariantCulture) + " " + Sum(body).ToString(CultureInfo.InvariantCulture) + "\n" + body;
        static bool Open(string text, out long seq, out long unix, out string body)
        {
            seq = 0; unix = 0; body = ""; if (string.IsNullOrEmpty(text) || !text.StartsWith(Magic + " ", StringComparison.Ordinal)) return false;
            int n = text.IndexOf('\n'); if (n < 0) return false; var w = text.Substring(0, n).Split(' '); if (w.Length < 4) return false; body = text.Substring(n + 1);
            return long.TryParse(w[1], out seq) && long.TryParse(w[2], out unix) && uint.TryParse(w[3], out var sum) && sum == Sum(body);
        }
        string Read(int i) { try { var p = P(i); return File.Exists(p) ? File.ReadAllText(p, Encoding.UTF8) : ""; } catch { return ""; } }
        void Write(int i, string text)
        {
            try { string p = P(i), t = p + ".new"; File.WriteAllText(t, text, new UTF8Encoding(false)); if (File.Exists(p)) File.Delete(p); File.Move(t, p); } catch (Exception e) { Debug.LogWarning("save: " + e.Message); }
            WebPage.Put(Key(i), text);
        }

        public void SaveGame(Game g)
        {
            if (_off || g == null) return; string body; g.S.LastSeenUnix = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            try { body = g.Save(); } catch (Exception e) { Debug.LogException(e); return; }
            if (string.IsNullOrEmpty(body) || body == _last) return; _last = body; _seq++;
            var text = Wrap(_seq, g.S.LastSeenUnix, body); Write((int)(_seq & 1), text);
            if (Time.realtimeSinceStartup - _backupAt > 600f) { _backupAt = Time.realtimeSinceStartup; Write(2, text); }
            WebPage.Flush();
        }

        /// The newest save that is whole and that the rules accept. Never throws.
        public void LoadGame(Game g)
        {
            if (_off) return; var c = new System.Collections.Generic.List<(long seq, long unix, string body, bool backup)>(); bool any = false, torn = false; var scraps = new System.Collections.Generic.List<string>();
            for (int i = 0; i < 3; i++)
            {
                bool some = false, whole = false;
                foreach (var t in new[] { Read(i), WebPage.Get(Key(i)) })
                { if (string.IsNullOrEmpty(t)) continue; any = some = true; if (Open(t, out var s, out var u, out var b)) { whole = true; c.Add((s, u, b, i == 2)); _seq = Math.Max(_seq, s); } else scraps.Add(t); }
                if (some && !whole && i < 2) torn = true;
            }
            c.Sort((x, y) => x.seq != y.seq ? y.seq.CompareTo(x.seq) : x.backup.CompareTo(y.backup));
            for (int k = 0; k < c.Count; k++)
            {
                bool ok; try { ok = g.Load(c[k].body); } catch (Exception e) { Debug.LogException(e); ok = false; }
                if (!ok) continue; Exists = true; if (k > 0 || torn) Note = "The newest page was damaged. We used the one before it.";
                Write(2, Wrap(c[k].seq, c[k].unix, c[k].body)); _backupAt = Time.realtimeSinceStartup;
                double away = DateTimeOffset.UtcNow.ToUnixTimeSeconds() - c[k].unix; if (away > 60 && away < 3.2e8) try { g.CreditAway(away); } catch (Exception e) { Debug.LogException(e); }
                return;
            }
            // Nothing whole is left. The rules can mend a page with torn lines, so the best scrap is still worth more than an empty notebook.
            string best = null; double most = 0;
            foreach (var t in scraps)
            {
                int at = t.IndexOf("TTS ", StringComparison.Ordinal); if (at < 0) at = Math.Max(0, t.IndexOf('\n') + 1); string body = t.Substring(at);
                try { var s = SaveText.Read(body, out _); if (s != null && s.PlaySeconds + s.Evenings * 60 + s.FlockEver > most) { most = s.PlaySeconds + s.Evenings * 60 + s.FlockEver; best = body; } } catch { }
            }
            if (best != null) try { if (g.Load(best)) { Exists = true; Note = "The notebook was damaged. We mended what we could read."; return; } } catch (Exception e) { Debug.LogException(e); }
            if (any && !Exists) Note = "The notebook could not be read, so this is a fresh page.";
        }
        public void Wipe() { if (_off) return; _last = ""; for (int i = 0; i < 3; i++) { try { if (File.Exists(P(i))) File.Delete(P(i)); } catch { } WebPage.Put(Key(i), ""); } Exists = false; WebPage.Flush(); }

        // Options are not part of the game's save: they survive a reset and are never exported.
        const string OptKey = "ten-thousand-starlings.options"; string _opt = "";
        public void SaveOptions(Options o) { if (_off) return; string j = JsonUtility.ToJson(o); if (j == _opt) return; _opt = j; PlayerPrefs.SetString(OptKey, j); PlayerPrefs.Save(); WebPage.Put(OptKey, j); WebPage.Flush(); }
        public void LoadOptions(Options o)
        {
            if (!_off) { string j = PlayerPrefs.GetString(OptKey, ""); if (j == "") j = WebPage.Get(OptKey); if (!string.IsNullOrEmpty(j)) try { JsonUtility.FromJsonOverwrite(j, o); } catch { } else if (WebPage.Calm) o.ReducedMotion = true; _opt = j; }
            if (o.Lab == null || o.Lab.Length != 12) o.Lab = new[] { true, true, true, true, true, true, true, true, true, true, true, true };
            o.TextScale = Mathf.Clamp(o.TextScale, 0.85f, 1.5f); o.Shake = Mathf.Clamp(o.Shake, 0, 1.5f); o.QualityChoice = Mathf.Clamp(o.QualityChoice, -1, 3);
            o.Master = Mathf.Clamp01(o.Master); o.Music = Mathf.Clamp01(o.Music); o.Sfx = Mathf.Clamp01(o.Sfx); o.Ambience = Mathf.Clamp01(o.Ambience);
        }
        public static int AutoQuality { get => PlayerPrefs.GetInt("ten-thousand-starlings.auto", -1); set { if (AutoQuality == value) return; PlayerPrefs.SetInt("ten-thousand-starlings.auto", value); PlayerPrefs.Save(); } }
    }
}
