using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // The score. Five stems per act that start on the same sample, and single pieces for the title, the tree, the ending and the credits.
    // Every file is L seconds and a ringing tail: the next pass starts on a second source exactly L after the last, so the tail rings over it.
    public sealed partial class AudioView
    {
        static readonly string[] Stems = { "bed", "harmony", "melody", "pulse", "shimmer" };
        static readonly string[] Acts = { "marsh", "town", "coast", "city", "crossing" };
        struct Chord { public float Beat; public int[] Notes; }
        sealed class Cue { public float L, Bpm = 72, Bar = 4, Gain = 1; }
        readonly Dictionary<string, Cue> _cues = new Dictionary<string, Cue>(); readonly Dictionary<string, List<Chord>> _chords = new Dictionary<string, List<Chord>>();

        sealed class Track
        {
            public string Name = ""; public string[] Files = Array.Empty<string>(); public float L, Bpm = 72, Gain = 1, Bar = 4; public float[] StemGain = { 1, 1, 1, 1, 1 }; public List<Chord> Chords; public bool Once;
            public readonly ResourceRequest[] Req = new ResourceRequest[5]; public readonly AudioClip[] Clip = new AudioClip[5]; public readonly AudioSource[,] S = new AudioSource[5, 2];
            public bool Loading, Asked, Ready, Started, Next, Leaving; public double T0; public int Side; public float Fade, In = 3, Out = 3; public readonly float[] Level = new float[5];
            public bool Free => Name == "";
        }
        readonly Track[] _tracks = { new Track(), new Track(), new Track() }; Track _song; readonly float[] _want = new float[5];
        const double Lead = 0.12, Ahead = 4.0;

        void LoadScore()
        {
            foreach (var l in Lines("Audio/music/music"))
            {
                if (l.Length == 0 || l[0] == '#') continue; var p = l.Split(White, StringSplitOptions.RemoveEmptyEntries); if (p.Length < 2) continue;
                if (p[0] == "chord")
                {
                    if (p.Length < 4) continue; var n = p[3].Split(','); var c = new Chord { Beat = F(p[2]), Notes = new int[n.Length] }; for (int i = 0; i < n.Length; i++) c.Notes[i] = (int)F(n[i], 62);
                    if (!_chords.TryGetValue(p[1], out var list)) _chords[p[1]] = list = new List<Chord>(); list.Add(c);
                }
                else { var q = new Cue { L = F(p[1]) }; if (p.Length > 2) q.Bpm = Mathf.Max(20, F(p[2], 72)); if (p.Length > 3) q.Bar = Mathf.Max(1, F(p[3], 4)); if (p.Length > 5) q.Gain = Db(F(p[5])); _cues[p[0]] = q; }
            }
            foreach (var c in _chords.Values) c.Sort((a, b) => a.Beat.CompareTo(b.Beat));
        }

        /// Cross over to another piece. Nothing happens when it is already playing.
        void Song(string name, float fadeIn = 3f, float fadeOut = 3.5f, bool again = false)
        {
            if (_song != null && _song.Name == name && !again) return;
            if (_song != null) { _song.Leaving = true; _song.Out = fadeOut; _song = null; } if (name == "") return;
            Track t = null; for (int i = 0; i < _tracks.Length; i++) if (!again && _tracks[i].Name == name && _tracks[i].Leaving) { t = _tracks[i]; t.Leaving = false; t.In = fadeIn; _song = t; return; }   // it had not quite gone: let it come back
            for (int i = 0; i < _tracks.Length; i++) if (_tracks[i].Free) { t = _tracks[i]; break; }
            if (t == null) { for (int i = 0; i < _tracks.Length; i++) if (t == null || _tracks[i].Fade < t.Fade) t = _tracks[i]; Drop(t, false); }
            bool act = Array.IndexOf(Acts, name) >= 0; t.Name = name; t.Once = name == "ending"; t.Files = act ? Stems : One; _cues.TryGetValue(name, out var cue); t.L = 0; t.Gain = 1; t.Bpm = 72; t.Bar = 4;
            for (int k = 0; k < 5; k++)
            {
                t.StemGain[k] = 1; t.Level[k] = k < 2 ? _want[k] : _want[k] * 0.5f; t.Clip[k] = null; t.Req[k] = null; if (k >= t.Files.Length) continue; string file = act ? name + "_" + Stems[k] : name;
                if (act && _cues.TryGetValue(file, out var own)) { t.StemGain[k] = own.Gain; if (cue == null) cue = own; }
            }
            if (cue != null) { t.L = cue.L; t.Bpm = cue.Bpm; t.Bar = cue.Bar; if (_cues.TryGetValue(name, out var whole)) t.Gain = whole.Gain; }
            _chords.TryGetValue(name, out t.Chords); t.Loading = true; t.Asked = false; t.Ready = t.Started = t.Next = t.Leaving = false; t.Fade = 0; t.In = fadeIn; t.Side = 0; _song = t;
        }
        static readonly string[] One = { "" };

        void Drop(Track t, bool keep)
        {
            for (int k = 0; k < 5; k++)
            {
                for (int s = 0; s < 2; s++) if (t.S[k, s] != null) { t.S[k, s].Stop(); t.S[k, s].volume = 0; if (!keep) t.S[k, s].clip = null; }
                if (keep) continue; var c = t.Clip[k]; t.Clip[k] = null; t.Req[k] = null; if (c == null) continue; bool other = false; for (int i = 0; i < _tracks.Length; i++) if (_tracks[i] != t) for (int j = 0; j < 5; j++) if (_tracks[i].Clip[j] == c) other = true; if (!other) Resources.UnloadAsset(c);
            }
            t.Started = false; t.Next = false; if (!keep) { t.Name = ""; t.Loading = t.Ready = false; }
        }

        void Load(Track t)
        {
            if (!t.Asked)
            {
                int a = Array.IndexOf(Acts, t.Name); if (a >= 0 && !Art.Ready((ActId)a) && !Art.Failed((ActId)a)) return;      // its pack is on the way
                t.Asked = true; for (int k = 0; k < t.Files.Length; k++) t.Req[k] = Art.Song(a >= 0 ? t.Name + "_" + Stems[k] : t.Name);
            }
            bool all = true, any = false; float shortest = 1e9f;
            for (int k = 0; k < t.Files.Length; k++)
            {
                if (t.Req[k] != null) { if (!t.Req[k].isDone) { all = false; continue; } t.Clip[k] = t.Req[k].asset as AudioClip; t.Req[k] = null; if (t.Clip[k] != null && t.Clip[k].loadState == AudioDataLoadState.Unloaded) t.Clip[k].LoadAudioData(); }
                var c = t.Clip[k]; if (c == null) continue; if (c.loadState == AudioDataLoadState.Loading) { all = false; continue; } if (c.loadState == AudioDataLoadState.Failed) { t.Clip[k] = null; continue; }
                any = true; shortest = Mathf.Min(shortest, c.length);
            }
            if (!all) return; t.Loading = false; t.Ready = any; if (!any) return; if (t.L <= 0.5f || t.L > shortest) t.L = t.Once ? shortest : Mathf.Max(1, shortest - 3f);
            for (int k = 0; k < t.Files.Length; k++) if (t.Clip[k] != null) for (int s = 0; s < 2; s++) { if (t.S[k, s] == null) t.S[k, s] = Source("music", 0); t.S[k, s].clip = t.Clip[k]; t.S[k, s].pitch = 1; t.S[k, s].loop = false; }
        }

        void Begin(Track t, double at) { for (int k = 0; k < t.Files.Length; k++) if (t.Clip[k] != null) { var s = t.S[k, t.Side]; s.Stop(); s.PlayScheduled(at); } }

        void TickMusic(float dt, float bus)
        {
            double now = AudioSettings.dspTime;
            for (int i = 0; i < _tracks.Length; i++)
            {
                var t = _tracks[i]; if (t.Free) continue; if (t.Loading) { Load(t); if (t.Loading) { if (t.Leaving) t.Fade -= dt; continue; } }
                if (!t.Ready) { if (t.Leaving) Drop(t, false); continue; }
                if (t.Leaving) { t.Fade -= dt / Mathf.Max(0.05f, t.Out); if (t.Fade <= 0) { Drop(t, false); continue; } }
                if (_live)
                {
                    if (!t.Started) { if (t.Leaving) { Drop(t, false); continue; } t.T0 = now + Lead; t.Side = 0; Begin(t, t.T0); t.Started = true; t.Next = false; }
                    else if (!t.Once)
                    {
                        double end = t.T0 + t.L;
                        if (t.Next && now >= end) { t.T0 = end; t.Next = false; }
                        else if (!t.Next && now > end - Ahead) { t.Side = 1 - t.Side; if (now > end - 0.03) { t.T0 = now + Lead; Begin(t, t.T0); } else { Begin(t, end); t.Next = true; } }   // a long stall: pick the piece up from its first bar
                    }
                    if (!t.Leaving && t.Fade < 1) t.Fade = Mathf.Min(1, t.Fade + dt / Mathf.Max(0.05f, t.In));
                }
                float f = Mathf.Sin(Mathf.Clamp01(t.Fade) * Mathf.PI * 0.5f);
                for (int k = 0; k < t.Files.Length; k++)
                {
                    if (t.Clip[k] == null) continue; float w = t.Files.Length == 1 ? 1 : _want[k]; if (!t.Leaving) t.Level[k] = Mathf.Lerp(t.Level[k], w, 1 - Mathf.Exp(-dt / (w > t.Level[k] ? Rise[k] : Fall[k])));
                    float v = Mathf.Clamp01(f * t.Level[k] * t.Gain * t.StemGain[k] * bus * _duck * _menu); t.S[k, 0].volume = v; t.S[k, 1].volume = v;
                }
            }
        }
        static readonly float[] Rise = { 1.5f, 3.5f, 3.0f, 1.4f, 3.0f }, Fall = { 3f, 5f, 4.5f, 3.2f, 4.5f };

        /// How loud each stem should be, from what the evening is doing.
        void Score()
        {
            var s = G.S; int a = (int)s.Act; float n = Mathf.Log10(Mathf.Max(1, (float)s.Flock)), lo = Mathf.Log10(Opens[a]), hi = Mathf.Log10(Content.Capacity[a]); float fill = Mathf.Clamp01((n - lo) / (hi - lo));
            float hour = Mathf.Clamp01(G.EveningT / Mathf.Max(20, G.EveningLength)), move = _speed, tense = G.Tension, beauty = Mathf.Clamp01(_glow);
            bool fly = G.Phase == Phase.Evening;
            float grown = Mathf.Clamp01(fill * 0.75f + hour * 0.45f); if (s.GoalsDone[a]) grown = Mathf.Max(grown, 0.6f);
            _want[0] = 1;
            _want[1] = fly ? Mathf.Lerp(0.22f, 1f, S01(0.04f, 0.42f, grown)) : 0.7f;
            _want[2] = fly ? S01(0.16f, 0.5f, grown) * (1 - 0.45f * tense) * (0.72f + 0.28f * beauty) : 0.35f;
            _want[3] = fly ? Mathf.Clamp01(0.10f * S01(0.1f, 0.5f, grown) + 0.40f * S01(0.25f, 0.8f, grown) * (0.35f + 0.65f * move) + 0.95f * S01(0.25f, 0.8f, tense) + (G.Goal01 > 0.5f && !s.GoalsDone[a] ? 0.12f : 0)) : 0;
            _want[4] = Mathf.Clamp01((fly ? 0.25f * S01(0.3f, 0.9f, G.Dusk01) + 0.75f * beauty * (0.5f + 0.5f * grown) + 0.25f * S01(0.55f, 1, grown) : 0.4f) * (1 - 0.3f * tense));
        }
        static readonly float[] Opens = { 1, 120, 600, 2200, 6000 };
        static float S01(float a, float b, float v) { float t = Mathf.Clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); }

        // ---------------------------------------------------------------- the harmony of this moment, for everything that is tuned
        static readonly int[] Plain = { 62, 65, 69, 72, 76 }; int[] _notes = Plain; double _songAt; float _beatLen = 60f / 72f;
        /// Notes of the chord that will sound at dsp time `at`.
        int[] ChordAt(double at)
        {
            var t = _song; if (t == null || !t.Started || t.Chords == null || t.Chords.Count == 0) return Plain;
            double b = (at - t.T0) * t.Bpm / 60.0, len = t.L * t.Bpm / 60.0; if (len > 0) { b %= len; if (b < 0) b += len; } var c = t.Chords; int k = c.Count - 1; for (int i = 0; i < c.Count; i++) if (c[i].Beat <= b + 0.02) k = i; else break;
            if (c[0].Beat > b) k = c.Count - 1; return c[k].Notes.Length > 0 ? c[k].Notes : Plain;
        }
        /// The next line of a grid of `div` steps to the beat, not sooner than `soon` seconds from now. Without music: just then.
        double Grid(float div, double soon)
        {
            double now = AudioSettings.dspTime + soon; var t = _song; if (t == null || !t.Started) return now; double step = 60.0 / t.Bpm / div; return t.T0 + Math.Ceiling((now - t.T0) / step - 1e-4) * step;
        }
        float Beat => _song != null && _song.Started ? 60f / _song.Bpm : 0.8f;
        readonly int[] _tones = new int[40]; int _toneN;
        /// Every note of the chord between two pitches, low to high, into _tones.
        void Tones(int[] chord, int lo, int hi)
        {
            _toneN = 0; for (int m = lo; m <= hi && _toneN < _tones.Length; m++) for (int i = 0; i < chord.Length; i++) if ((m - chord[i]) % 12 == 0) { _tones[_toneN++] = m; break; }
            if (_toneN == 0) _tones[_toneN++] = lo;
        }
        /// Play a sound recorded at several notes (name_<midi>_<variant> or name_<midi>), at this note exactly.
        bool Note(string family, int midi, float vol, float pan, double at = 0)
        {
            if (!_scales.TryGetValue(family, out var sc) || sc.Count == 0) return false; int best = -1, d = 999; for (int i = 0; i < sc.Count; i++) { int e = Math.Abs(sc[i].Key - midi); if (e < d) { d = e; best = i; } }
            return Play(sc[best].Value, vol, pan, Mathf.Pow(2f, (midi - sc[best].Key) / 12f), at);
        }
        readonly Dictionary<string, List<KeyValuePair<int, Bank>>> _scales = new Dictionary<string, List<KeyValuePair<int, Bank>>>();
        void LoadScales()
        {
            foreach (var kv in _banks)
            {
                string n = kv.Key; int u = n.LastIndexOf('_'); if (u <= 0) continue; string f = n.Substring(0, u); if (!int.TryParse(n.Substring(u + 1), out int midi) || midi < 30) continue;
                if (!_scales.TryGetValue(f, out var l)) _scales[f] = l = new List<KeyValuePair<int, Bank>>(); l.Add(new KeyValuePair<int, Bank>(midi, kv.Value));
            }
        }
    }
}
