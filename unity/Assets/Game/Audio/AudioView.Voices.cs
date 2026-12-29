using System;
using System.Collections.Generic;
using System.Globalization;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // The machinery: families of short sounds with variants, a fixed set of voices to play them on, and long textures that cross over into themselves.
    public sealed partial class AudioView
    {
        /// A sound and its variants (Resources/Audio/fx/<name>.ogg or <name>_1, _2 ...). Level, pitch spread and shortest gap come from fx/fx.txt.
        sealed class Bank { public string Name; public readonly List<AudioClip> Clips = new List<AudioClip>(); public float Gain = 1, Spread, Gap = 0.03f; public int Last = -1, Rank = 1; public float Next; public int Acts; }
        readonly Dictionary<string, Bank> _banks = new Dictionary<string, Bank>(128);

        sealed class Voice { public AudioSource S; public Transform T; public float Until; public int Rank; }
        const int Voices = 24; readonly Voice[] _pool = new Voice[Voices]; Transform _ear;

        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        static float F(string s, float or = 0) => float.TryParse(s, NumberStyles.Float, Inv, out var v) ? v : or;
        static float Db(float db) => Mathf.Pow(10f, db / 20f);
        static readonly char[] White = { ' ', '\t' };
        static string[] Lines(string path) { var t = Resources.Load<TextAsset>(path); return t == null ? Array.Empty<string>() : t.text.Replace("\r", "").Split('\n'); }

        void LoadBanks()
        {
            foreach (var c in Resources.LoadAll<AudioClip>("Audio/fx"))
            {
                if (c == null) continue; string n = c.name; int u = n.LastIndexOf('_'); if (u > 0 && int.TryParse(n.Substring(u + 1), out int v) && v < 30) n = n.Substring(0, u);   // 30 and up is a note, not a variant
                Get(n, true).Clips.Add(c);
            }
            foreach (var l in Lines("Audio/fx/fx"))
            {
                if (l.Length == 0 || l[0] == '#') continue; var p = l.Split(White, StringSplitOptions.RemoveEmptyEntries); if (p.Length < 2) continue; var b = Get(p[0], false); if (b == null) continue;
                b.Gain = Db(F(p[1])); if (p.Length > 2) b.Spread = F(p[2]); if (p.Length > 3) b.Gap = F(p[3], 0.03f); if (p.Length > 4) b.Rank = (int)F(p[4], 1);
            }
        }
        /// Sounds that belong to one shore are only in memory while we are there. The rest are fetched at the start.
        void Fetch(ActId act)
        {
            for (int a = 0; a < Spots.Length; a++) { foreach (var s in Spots[a]) if (_banks.TryGetValue(s.Name, out var b)) b.Acts |= 1 << a; foreach (var n in Only[a]) if (_banks.TryGetValue(n, out var b)) b.Acts |= 1 << a; }
            foreach (var b in _banks.Values) { bool here = b.Acts == 0 || (b.Acts & 1 << (int)act) != 0; foreach (var c in b.Clips) { if (c.preloadAudioData) continue; if (here) { if (c.loadState == AudioDataLoadState.Unloaded) c.LoadAudioData(); } else if (c.loadState == AudioDataLoadState.Loaded && !Busy(c)) c.UnloadAudioData(); } }
        }
        static readonly string[][] Only = { new[] { "bell_marsh" }, new[] { "bell_town" }, new[] { "bell_coast", "thunder_near", "thunder_far" }, new[] { "bell_city" }, new[] { "bell_ship", "horn_ship" } };
        bool Busy(AudioClip c) { for (int i = 0; i < Voices; i++) if (_pool[i].S.clip == c && _pool[i].Until > _now) return true; return false; }
        Bank Get(string n, bool make) { if (_banks.TryGetValue(n, out var b)) return b; if (!make) return null; b = new Bank { Name = n }; _banks[n] = b; return b; }
        bool Has(string n) => _banks.TryGetValue(n, out var b) && b.Clips.Count > 0;

        AudioSource Source(string name, int priority)
        {
            var o = new GameObject(name); o.transform.SetParent(_ear, false); var s = o.AddComponent<AudioSource>();
            s.playOnAwake = false; s.spatialBlend = 0; s.dopplerLevel = 0; s.rolloffMode = AudioRolloffMode.Linear; s.minDistance = 5000; s.maxDistance = 10000; s.reverbZoneMix = 0; s.bypassEffects = true; s.bypassListenerEffects = true; s.bypassReverbZones = true; s.priority = priority; s.volume = 0;
            return s;
        }
        void MakePool() { for (int i = 0; i < Voices; i++) { var s = Source("voice", 128); _pool[i] = new Voice { S = s, T = s.transform }; } }

        /// Left -1 .. right 1. Browsers have no pan for flat sounds, only places in space, so there the voice stands beside the ear.
        static float Place(AudioSource s, Transform t, float pan)
        {
            pan = Mathf.Clamp(pan, -1, 1);
#if UNITY_WEBGL && !UNITY_EDITOR
            bool mono = s.clip != null && s.clip.channels == 1; if (!mono && Mathf.Abs(pan) < 0.02f) { if (s.spatialBlend != 0) s.spatialBlend = 0; return 1; }
            if (s.spatialBlend != 1) s.spatialBlend = 1; float a = pan * 1.25f; t.localPosition = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); return mono ? 1.35f : 1;
#else
            s.panStereo = pan * 0.85f; return 1;
#endif
        }

        /// Play one. vol 0..1 on top of the table's level. Returns false when it was too soon, missing, or nobody was free.
        bool Play(string name, float vol = 1, float pan = 0, float pitch = 1, double at = 0) => _banks.TryGetValue(name, out var b) && Play(b, vol, pan, pitch, at);
        bool Play(Bank b, float vol, float pan, float pitch, double at)
        {
            if (!_live || b == null || b.Clips.Count == 0 || vol < 0.004f || _now < b.Next || _sfx <= 0.0001f) return false;
            int n = b.Clips.Count, k = n == 1 ? 0 : (b.Last + 1 + UnityEngine.Random.Range(0, n - 1)) % n; if (k == b.Last && n > 1) k = (k + 1) % n; b.Last = k; var c = b.Clips[k]; if (c == null || c.loadState != AudioDataLoadState.Loaded) return false;
            Voice v = null; float old = float.MaxValue;
            for (int i = 0; i < Voices; i++) { var q = _pool[i]; if (q.Until <= _now) { v = q; break; } if (q.Rank < b.Rank || (q.Rank == b.Rank && q.Until < _now + 0.25f)) { float s = q.Until + q.Rank * 100; if (s < old) { old = s; v = q; } } }
            if (v == null) return false; b.Next = _now + b.Gap;
            if (b.Spread > 0) pitch *= Mathf.Pow(2f, UnityEngine.Random.Range(-b.Spread, b.Spread) / 1200f); pitch = Mathf.Clamp(pitch, 0.25f, 3f);
            var a = v.S; a.Stop(); a.clip = c; a.pitch = pitch; a.loop = false; a.priority = 160 - b.Rank * 16; float g = Place(a, v.T, pan); a.volume = Mathf.Clamp01(b.Gain * vol * g * _sfx); float wait = 0;
            if (at > 0) { double dsp = AudioSettings.dspTime; if (at > dsp + 0.004) { a.PlayScheduled(at); wait = (float)(at - dsp); } else a.Play(); } else a.Play();
            v.Rank = b.Rank; v.Until = _now + wait + c.length / pitch + 0.06f; return true;
        }

        /// amb/amb.txt: name L gainDb [fx]   (fx: follows the effects volume, not the ambience volume)
        /// A long texture: the file is L seconds and a tail that fades out while its own beginning fades in. Two sources take turns, so there is never a seam and pitch may move freely.
        sealed class Loop
        {
            public string Name; public float L, Gain = 1; public AudioClip Clip; public readonly AudioSource[] S = new AudioSource[2]; public readonly Transform[] T = new Transform[2];
            public float Level, Pan, Pitch = 1; public ResourceRequest Req; public bool Asked, Missing; public float Quiet; public int At; public bool On, Fx;
        }
        readonly List<Loop> _loops = new List<Loop>(40); readonly Dictionary<string, Loop> _loopBy = new Dictionary<string, Loop>(40);

        void LoadLoops()
        {
            foreach (var l in Lines("Audio/amb/amb"))
            {
                if (l.Length == 0 || l[0] == '#') continue; var p = l.Split(White, StringSplitOptions.RemoveEmptyEntries); if (p.Length < 2 || _loopBy.ContainsKey(p[0])) continue;
                var q = new Loop { Name = p[0], L = Mathf.Max(0.5f, F(p[1], 10)), Gain = Db(p.Length > 2 ? F(p[2]) : 0) }; q.Fx = p[0].StartsWith("flock", StringComparison.Ordinal) || (p.Length > 3 && p[3] == "fx"); _loops.Add(q); _loopBy[p[0]] = q;
            }
        }
        /// Say how loud a texture should be this frame. Anything above 0, however little, fetches it and keeps it at hand; after a while at 0 it is let go.
        void Hum(string name, float level, float pan = 0, float pitch = 1) { if (_loopBy.TryGetValue(name, out var l)) { l.Level = Mathf.Max(l.Level, level); l.Pan = pan; l.Pitch = pitch; } }

        void TickLoops(float dt, float bus)
        {
            for (int i = 0; i < _loops.Count; i++)
            {
                var l = _loops[i]; float want = l.Level; l.Level = 0; float g = Mathf.Clamp01(want * l.Gain * (l.Fx ? _sfx : bus));
                if (g < 0.0008f)
                {
                    if (l.On) { l.S[0].volume = 0; l.S[1].volume = 0; l.Quiet += dt; if (l.Quiet > 6) { l.S[0].Stop(); l.S[1].Stop(); l.On = false; } }
                    else if (l.Clip != null && want <= 0) { l.Quiet += dt; if (l.Quiet > 40) { l.S[0].clip = null; l.S[1].clip = null; Resources.UnloadAsset(l.Clip); l.Clip = null; l.Asked = false; l.Quiet = 0; } }
                    if (want <= 0) continue;
                }
                else l.Quiet = 0;
                if (l.Clip == null)
                {
                    if (l.Missing) continue; if (!l.Asked) { l.Asked = true; l.Req = Resources.LoadAsync<AudioClip>("Audio/amb/" + l.Name); continue; }
                    if (l.Req == null || !l.Req.isDone) continue; l.Clip = l.Req.asset as AudioClip; l.Req = null; if (l.Clip == null) { l.Missing = true; continue; }
                    if (l.Clip.loadState == AudioDataLoadState.Unloaded) l.Clip.LoadAudioData();
                    for (int k = 0; k < 2; k++) { if (l.S[k] == null) { l.S[k] = Source(l.Name, 40); l.T[k] = l.S[k].transform; } l.S[k].clip = l.Clip; }
                }
                if (g < 0.0008f || !_live || l.Clip.loadState != AudioDataLoadState.Loaded) continue;
                var a = l.S[l.At]; float pt = Mathf.Clamp(l.Pitch, 0.5f, 2f), len = Mathf.Min(l.L, l.Clip.length - 0.05f);
                if (!l.On || (!a.isPlaying && !l.S[1 - l.At].isPlaying))
                {   // come in anywhere in the middle, so it never starts the same way twice
                    l.On = true; a = l.S[l.At]; a.Stop(); a.volume = 0; a.pitch = pt; a.Play(); a.time = UnityEngine.Random.Range(0.12f, 0.75f) * len;
                }
                else if (!a.isPlaying || a.time >= len) { l.At = 1 - l.At; a = l.S[l.At]; a.Stop(); a.clip = l.Clip; a.pitch = pt; a.volume = g; a.Play(); }
                for (int k = 0; k < 2; k++) { var s = l.S[k]; float q = Place(s, l.T[k], l.Pan); s.volume = Mathf.Clamp01(g * q); if (Mathf.Abs(s.pitch - pt) > 0.002f) s.pitch = pt; }
            }
        }
        void StopLoops() { for (int i = 0; i < _loops.Count; i++) { var l = _loops[i]; if (l.S[0] != null) { l.S[0].Stop(); l.S[1].Stop(); } l.On = false; } }
    }
}
