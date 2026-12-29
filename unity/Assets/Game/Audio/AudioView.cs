using System;
using Starlings.Core;
using UnityEngine;
#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif
namespace Starlings
{
    /// Score and effects. Owned by the audio agent.
    /// AudioView.cs: volumes, waiting for the browser's permission, ducking, and which event makes which sound. .Voices: families of sounds, voices, textures.
    /// .Music: stems, crossfades, the chord of the moment. .Flock: wings and voices. .Places: ambience, weather, far-off things.
    /// Sounds are made by audio/*.py. A missing file is silence, never an error.
    public sealed partial class AudioView : Module
    {
        float _now, _music, _sfx, _amb, _duck = 1, _duckTo = 1, _duckHold, _duckBack = 1, _flockDuck = 1, _menu = 1, _bigAt = -9; bool _live, _ok, _wasHidden, _mute, _hud; double _dspWas; float _dspStill, _refund = -1;
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")] static extern int TtsAudioRuns();
#endif
        /// For other parts: play one of Resources/Audio/fx by name. x is a world x on the flock plane.
        public void Say(string name, float volume = 1, float x = float.NaN) => Play(name, volume, float.IsNaN(x) ? 0 : PanAt(x));
        public bool Live => _live; public string Playing => _song != null ? _song.Name : "";

        public override void Init(Director d)
        {
            base.Init(d); _mute = D.Args.Flag("mute") || D.Args.Has("shot"); if (_mute) return;
            var o = new GameObject("Ear"); o.transform.SetParent(D.Cam.transform, false); _ear = o.transform; MakePool(); Volumes(); LoadBanks(); LoadScales(); LoadLoops(); LoadScore(); OpenPlace(G.S.Act); D.O.Changed += Volumes; _ok = true;
        }
        void OnDestroy() { if (D != null && D.O != null) D.O.Changed -= Volumes; if (D != null && D.World != null) D.World.Lightning -= Bolt; if (D != null && D.Hud != null) D.Hud.Clicked -= Click; }
        /// Sliders are felt in steps of loudness, not of voltage.
        void Volumes() { var o = D.O; float m = Curve(o.Master); _music = m * Curve(o.Music); _sfx = m * Curve(o.Sfx); _amb = m * Curve(o.Ambience); }
        static float Curve(float v) => Mathf.Pow(Mathf.Clamp01(v), 1.3f);

        /// Nothing is started before the device really runs: a browser would save it all up and let it off at once.
        void Listen(float real)
        {
            double t = AudioSettings.dspTime; bool moves = t > _dspWas + 1e-6; _dspStill = moves ? 0 : _dspStill + real; _dspWas = t; bool can = _dspStill < 0.5f && t > 0;
#if UNITY_WEBGL && !UNITY_EDITOR
            can = TtsAudioRuns() == 1;
#endif
            if (D.Hidden) can = false;
            if (can == _live) return;
            if (!can)
            {
                _live = false;
#if UNITY_WEBGL && !UNITY_EDITOR
                Silence();
#endif
                return;
            }
            _live = true; if (_song != null) _song.Fade = 0;
        }
        /// The browser's clock and ours part ways while a tab is hidden: stop everything, and begin the piece again on the way back.
        void Silence() { for (int i = 0; i < Voices; i++) { _pool[i].S.Stop(); _pool[i].Until = 0; } StopLoops(); for (int i = 0; i < _tracks.Length; i++) if (_tracks[i].Ready) { if (_tracks[i].Leaving) Drop(_tracks[i], false); else Drop(_tracks[i], true); } _joinFree = 0; }

        /// Make room: the music steps back to `to` for `hold` seconds and returns over `back`.
        void Duck(float to, float hold, float back) { if (to <= _duckTo || _duckHold <= 0) { _duckTo = to; _duckHold = hold; _duckBack = back; } }

        public override void Tick(float dt)
        {
            if (!_ok) return; float real = Mathf.Min(Time.unscaledDeltaTime, 0.1f); _now += real; if (!_hud) Hook(); Listen(real);
            if (_duckHold > 0) { _duckHold -= real; _duck = Mathf.Lerp(_duck, _duckTo, 1 - Mathf.Exp(-real / 0.05f)); } else _duck = Mathf.MoveTowards(_duck, 1, real / Mathf.Max(0.1f, _duckBack));
            _menu = Mathf.MoveTowards(_menu, D.Paused || (D.Hud != null && D.Hud.MenuOpen && G.Phase == Phase.Evening) ? 0.55f : 1, real * 1.6f);
            Flock(D.Paused ? 0 : dt); Places(dt > 0 ? dt : real); Falcon(); Refunds(); Score(); TickMusic(real, _music); TickLoops(real, _amb);
        }
        void Hook() { _hud = true; if (D.Hud != null) D.Hud.Clicked += Click; if (D.World != null) D.World.Lightning += Bolt; }

        // ---------------------------------------------------------------- phases
        public override void OnActChanged(ActId act) { if (!_ok) return; if (G.Phase == Phase.Evening) Song(Acts[(int)act]); }
        public override void OnPhase(Phase from, Phase to)
        {
            if (!_ok) return;
            switch (to)
            {
                case Phase.Title: Song("title", 1.5f); break;
                case Phase.Evening: Song(Acts[(int)G.S.Act], from == Phase.Title ? 1.2f : 2.2f, 3f); if (from != to) { Play("takeoff", Mathf.Clamp01(0.4f + 0.2f * Mathf.Log10(Mathf.Max(1, (float)G.S.Flock)))); _joinStep = 0; } break;
                case Phase.Settling: break;                                      // the evening's own music thins out by itself
                case Phase.Roost: Song("roost", 3f, 4f); break;
                case Phase.Migration: Song("title", 2.5f, 3f); Play("migrate"); break;
                case Phase.Ending: Song("ending", 0.6f, 2f); break;
                case Phase.Credits: Song("credits", 3f, 6f); break;
            }
        }

        // ---------------------------------------------------------------- the interface: paper and pencil
        void Click(int k) { if (!_ok) return; Play(k == 1 ? "tap" : k == 2 ? "no" : k == 3 ? "nudge" : k == 4 ? "page_open" : k == 5 ? "page_close" : "hover", 1); }
        void Refunds()
        {
            if (G.Phase != Phase.Roost) { _refund = -1; return; } int n = 0; foreach (var kv in G.S.Owned) n += kv.Value; if (_refund >= 0 && n < _refund) Play("refund"); _refund = n;
        }

        // ---------------------------------------------------------------- him
        int _falState; float _falNext;
        void Falcon()
        {
            var f = G.Falcon; int s = f != null && f.Alive ? f.State : 0; if (s == _falState && !(s == (int)FalconState.Circling && _now > _falNext)) return; float pan = f != null ? PanAt(f.X) * 0.8f : 0;
            if (s == (int)FalconState.Circling && s == _falState && f.Variant == 0) { _falNext = _now + UnityEngine.Random.Range(3.5f, 7f); if (G.Phase == Phase.Evening) Play("falcon_far", 0.6f, pan); }
            else if (s == (int)FalconState.Circling) _falNext = _now + 3.5f; _falState = s;
        }

        // ---------------------------------------------------------------- what happens, and what it sounds like
        static readonly string[] Bells = { "bell_marsh", "bell_town", "bell_coast", "bell_city", "bell_ship" };
        void Tuned(string family, int lo, int hi, float vol, float pan, int count, float div, bool down = false)
        {
            double at = Grid(8, 0.01); Tones(ChordAt(at + 0.03), lo, hi); double step = Beat / div; int n = Mathf.Min(count, _toneN); for (int i = 0; i < n; i++) { int k = _toneN <= count ? i : i * (_toneN - 1) / Mathf.Max(1, count - 1); Note(family, _tones[down ? _toneN - 1 - k : k], vol, Mathf.Clamp(pan + (i - n * 0.5f) * 0.1f, -0.9f, 0.9f), at + i * step); }
        }
        public override void OnEvent(in GameEvent e)
        {
            if (!_ok) return; float v = (float)e.Value, pan = PanAt(e.X) * 0.75f;
            switch (e.Kind)
            {
                case EventKind.BirdsJoined: Joined(e.X, e.Value, e.A); break;
                case EventKind.Fed: Ate(e.X, e.Value, e.A); break;
                case EventKind.Murmur: _glow = Mathf.Min(1, _glow + 0.16f); if (_now - _bigAt > 0.7f) Play("murmur", 0.7f, pan); break;
                case EventKind.BlackWave:
                    { float k = Mathf.Clamp01(v), size = 0.45f + 0.55f * S01(0.5f, 3.2f, Mathf.Log10(Mathf.Max(1, (float)G.S.Flock))); _bigAt = _now; _rush = Mathf.Max(_rush, 0.35f + 0.65f * k); _hush = Mathf.Max(_hush, 0.8f * k); _glow = Mathf.Min(1, _glow + 0.5f * k); Play(e.X < G.Flock.CenterX ? "wave_r" : "wave_l", (0.35f + 0.65f * k) * size); if (k > 0.5f) Duck(Mathf.Lerp(0.8f, 0.42f, k), 0.35f + 0.5f * k, 1.8f); break; }
                case EventKind.FalconAppears: Play("falcon", 0.8f, pan); _falNext = _now + 5; break;
                case EventKind.FalconWindup: Play("breath", 1, pan); Play("falcon", 1, pan); break;
                case EventKind.FalconStoop: Play("stoop", 1, pan); Duck(0.75f, 0.5f, 1f); break;
                case EventKind.FalconMiss: _bigAt = _now; if (e.A == 3) { Tuned("glass", 74, 98, 0.8f, pan, 5, 2); break; } Play("miss", 0.45f + 0.55f * Mathf.Clamp01(v), pan); if (e.A == 1) { Play("perfect", 0.9f); Tuned("glass", 69, 96, 0.85f, pan, 5, 4); _glow = 1; } break;
                case EventKind.FalconLeaves: Play("falcon_far", 0.8f, pan); break;
                case EventKind.Threaded: _bigAt = _now; _rush = Mathf.Max(_rush, 0.5f); _glow = Mathf.Min(1, _glow + 0.4f * v); Play("thread", 0.35f + 0.65f * v, pan); Tuned("arch", 50, 74, 0.35f + 0.6f * v, pan, 3, 8); break;
                case EventKind.ThermalCharged: _bigAt = _now; Play("lift", 1, pan); Tuned("glass", 62, 93, 0.6f, pan, 5, 4); _glow = Mathf.Min(1, _glow + 0.5f); break;
                case EventKind.ThermalRide: _rush = Mathf.Max(_rush, 0.4f); break;
                case EventKind.LampOut: _bigAt = _now; Play("lamp", 1, pan); break;
                case EventKind.BellRung: _bigAt = _now; { string b = Bells[Mathf.Clamp((int)G.S.Act, 0, 4)]; Play(Has(b) ? b : "bell_town", 0.5f + 0.5f * Mathf.Clamp01(v), pan); } break;
                case EventKind.ShapeMade: _bigAt = _now; _glow = Mathf.Min(1, _glow + 0.35f); Play("shape", 0.5f + 0.5f * v, pan); Tuned("glass", 69, 91, 0.34f, pan, 2, 4, e.A == (int)FlockShape.Ball); break;
                case EventKind.GustRide: Play("gust", 0.9f, pan); _rush = Mathf.Max(_rush, 0.35f); break;
                case EventKind.StormTurned: Play("thunder_near", 1, pan); Play("wave_r", 1); Duck(0.4f, 1.2f, 3f); _rush = 1; break;
                case EventKind.RivalJoined: Play("flurry", 1, pan); break;
                case EventKind.ShipRest: Play("horn_ship", 0.9f, pan); Duck(0.7f, 1.5f, 2f); break;
                case EventKind.StarLit: _bigAt = _now; Tuned("glass", 74, 98, 0.8f, pan, 4, 2); _glow = 1; break;
                case EventKind.GlimmerFound: _bigAt = _now; Tuned("glass", 81, 98, 0.6f, pan, 5, 6); Play("whistle", 0.7f, pan); _glow = 1; break;
                case EventKind.GoalDone: _bigAt = _now; Play("wonder", 1); Tuned("glass", 62, 98, 0.8f, 0, 6, 2); Duck(0.6f, 1.4f, 3f); _glow = 1; break;
                case EventKind.ActOpened: Play("page_turn", 0.8f); break;
                case EventKind.EveningEnding: Play("homeward", 0.7f); break;
                case EventKind.UpgradeBought: Play("perch", 1); Tuned("join", 74, 91, 0.5f, 0, 2, 4); break;
                case EventKind.LeadersChanged: Play("pencil", 0.7f); break;
                case EventKind.Milestone: _bigAt = _now; Play("milestone", 1); Tuned("glass", 62, 93, 0.75f, 0, 5, 4); Duck(0.75f, 0.6f, 2f); _glow = 1; break;
                case EventKind.Line: if (e.A == 1) Play("pencil", 0.55f); break;
                case EventKind.EchoLanded: if (G.Phase == Phase.Roost) Play("flurry", 0.25f, UnityEngine.Random.Range(-0.7f, 0.7f)); break;
                case EventKind.MigrationDone: Play("takeoff", 0.7f); break;
                case EventKind.EndingLanded: break;
            }
        }
    }
}
