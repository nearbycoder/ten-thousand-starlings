using System;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // The sound of the game: wings. One bird is a flutter in time with its own wings; dozens are a patter; thousands are a silk sea overhead.
    // Each size has a soft layer (gliding, slow) and a hard one (working, turning), crossed over by effort, because browsers have no filters.
    public sealed partial class AudioView
    {
        readonly float[] _wing = new float[6]; float _speed, _effort, _turn, _glow, _rush, _hush, _heard, _flapNext, _callNext = 4, _vx, _vy, _landed; int _joinStep, _joinDir = 1; double _joinFree; float _joinLast = -99, _strokeNext, _feedLast; int _feedStep;

        void Flock(float dt)
        {
            var g = G; var f = g.Flock; float n = Mathf.Max(1, (float)g.S.Flock), lg = Mathf.Log10(n); int shown = Mathf.Max(1, f.Count); bool still = D.Paused || dt <= 0;
            // what the flock is doing
            float vmax = f.Tuning.MaxSpeed * (1f + 0.055f * Mathf.Max(0, f.RadiusFor(shown) - 1.2f)); float vx = f.HeadingX * f.MeanSpeed, vy = f.HeadingY * f.MeanSpeed;
            if (!still)
            {
                float a = Mathf.Sqrt((vx - _vx) * (vx - _vx) + (vy - _vy) * (vy - _vy)) / Mathf.Max(dt, 1e-3f); _vx = vx; _vy = vy; a = Mathf.Clamp01(a / (vmax * 1.6f));
                _speed = To(_speed, Mathf.Clamp01(f.MeanSpeed / Mathf.Max(1, vmax) * 1.15f), dt, 0.18f, 0.5f); _turn = To(_turn, Mathf.Clamp01(a * 1.15f + 0.35f * f.SpiralWeight * _speed + 0.25f * f.SheetWeight + 0.55f * f.BloomWeight), dt, 0.10f, 0.55f);
                _rush = Mathf.Max(0, _rush - dt * 0.75f); _hush = Mathf.Max(0, _hush - dt * 2.2f); _glow = Mathf.Max(0, _glow - dt * 0.16f);
                _effort = To(_effort, Mathf.Clamp01(0.62f * _speed + 0.5f * _turn + 0.6f * _rush + (g.Dashing ? 0.4f : 0)), dt, 0.12f, 0.45f);
                _landed = To(_landed, f.Settle > 0.5f ? Mathf.Clamp01(f.Landed / (float)shown) : 0, dt, 0.4f, 0.25f);
            }
            bool air = g.Phase == Phase.Evening || g.Phase == Phase.Settling || g.Phase == Phase.Ending || g.Phase == Phase.Migration || g.Phase == Phase.Title; _heard = To(_heard, air ? 1 : 0.75f, dt, 0.8f, 1.2f);
            float menu = D.Paused ? 0.25f : 1, e = _effort, flying = 1 - _landed; flying *= flying;
            float level = _heard * menu * flying * (1 - 0.75f * _hush) * _flockDuck, hard = S01(0.12f, 0.85f, e), soft = Mathf.Sqrt(1 - 0.85f * hard * hard);
            float few = S01(0.45f, 1.05f, lg) * (1 - 0.8f * S01(1.7f, 2.6f, lg)), many = S01(1.45f, 2.3f, lg) * (1 - 0.45f * S01(3.0f, 3.8f, lg)), sea = S01(2.35f, 3.7f, lg);
            float k1 = lg > 0.3f && lg < 3.2f ? 1e-6f : 0, k2 = lg > 1.1f ? 1e-6f : 0, k3 = lg > 2.1f ? 1e-6f : 0;   // the next size up is fetched before it is needed
            float width = Mathf.Lerp(0.7f, 0.22f, S01(1, 3.4f, lg)), pan = PanAt(f.CenterX) * width, ball = f.BallWeight; float pitch = 0.94f + 0.13f * e - 0.05f * ball + 0.02f * Mathf.Sin(_now * 0.37f), push = 0.30f + 0.70f * Mathf.Clamp01(0.25f + e);
            Hum("flock_few_soft", k1 + level * few * soft * push, pan, pitch); Hum("flock_few_hard", k1 + level * few * hard * push, pan, pitch);
            Hum("flock_many_soft", k2 + level * many * soft * push, pan, pitch); Hum("flock_many_hard", k2 + level * many * hard * push, pan, pitch);
            Hum("flock_sea_soft", k3 + level * sea * (0.55f + 0.45f * soft) * (0.45f + 0.55f * push), pan * 0.6f, 0.96f + 0.08f * e); Hum("flock_sea_hard", k3 + level * sea * hard * push * (1 - 0.3f * ball), pan * 0.8f, pitch);
            Hum("flock_turn", k2 + level * S01(1.3f, 3.2f, lg) * Mathf.Clamp01(0.9f * _turn * _turn + 0.8f * _rush), pan, 0.92f + 0.2f * Mathf.Clamp01(_turn + _rush * 0.5f));
            Hum("flock_air", k1 + level * (1 - 0.7f * S01(0.8f, 2.4f, lg)) * _speed * _speed * (0.55f + 0.45f * _turn), pan * 0.5f, 0.85f + 0.35f * _speed);

            // the first few birds, each on its own wings
            float one = (1 - S01(0.75f, 1.35f, lg)) * level;
            if (one > 0.02f && !still) for (int i = 0; i < 6; i++)
            {
                if (i >= f.Count) { _wing[i] = 0; continue; } float w = f.Wing[i], was = _wing[i]; _wing[i] = w; if (w >= was || was - w < 0.4f || f.Glide[i] > 0.6f || _now < _flapNext) continue;
                _flapNext = _now + 0.028f; float v = Mathf.Sqrt(f.VX[i] * f.VX[i] + f.VY[i] * f.VY[i]) / Mathf.Max(4, vmax), k = (1 - f.Glide[i]) * (0.45f + 0.55f * Mathf.Clamp01(e * 0.8f + v * 0.5f)) / (1 + 0.28f * i);
                Play(e > 0.55f && Has("flap_hard") ? "flap_hard" : "flap", one * k, PanAt(f.X[i]) * 0.75f, 0.93f + 0.16f * e);
            }

            // voices: a roost talks. In the air only a word now and then.
            float talk = _landed * (g.Phase == Phase.Roost || g.Phase == Phase.Settling || g.Phase == Phase.Credits ? 1 : 0.3f); if (g.Phase == Phase.Roost) talk = Mathf.Max(talk, 0.6f); if (g.Phase == Phase.Ending) talk = _landed * 0.8f; talk *= D.Paused ? 0.4f : 1;
            float rp = PanAt(-11) * 0.4f; Hum("chatter_few", talk * S01(0.3f, 1.0f, lg) * (1 - 0.6f * S01(1.8f, 2.8f, lg)), rp); Hum("chatter_many", talk * S01(1.3f, 2.4f, lg) * (1 - 0.3f * S01(3.2f, 4f, lg)), rp); Hum("chatter_host", talk * S01(2.4f, 3.8f, lg), rp * 0.6f);
            if (!still && (_callNext -= dt) <= 0)
            {
                bool home = talk > 0.3f; float r = UnityEngine.Random.value; _callNext = home ? UnityEngine.Random.Range(0.9f, 4.2f) / (0.6f + 0.35f * lg) : g.Phase == Phase.Title ? UnityEngine.Random.Range(5f, 11f) : UnityEngine.Random.Range(6f, 15f);
                float vol = home ? UnityEngine.Random.Range(0.35f, 1f) * talk : (1 - 0.6f * S01(1, 3, lg)) * UnityEngine.Random.Range(0.3f, 0.6f), p = home ? Mathf.Clamp(rp + UnityEngine.Random.Range(-0.6f, 0.6f), -0.9f, 0.9f) : pan;
                if (home || (g.Phase == Phase.Evening && g.Tension < 0.35f) || g.Phase == Phase.Title) Play(home && r < 0.26f ? "mimic" : r < 0.55f ? "whistle" : r < 0.8f ? "click" : "chirrup", vol, p);
            }
        }
        static float To(float v, float to, float dt, float up, float down) => Mathf.Lerp(v, to, 1 - Mathf.Exp(-dt / (to > v ? up : down)));
        /// Where on the screen this x is: -1 left edge .. 1 right edge.
        float PanAt(float x) { var r = D.Rig; float h = r.ViewWidth * 0.5f; return h > 0.1f ? Mathf.Clamp((x - r.Focus.x) / h, -1.2f, 1.2f) : 0; }

        /// Birds that join sing: a step along the notes of the chord that is sounding, on the beat's own grid. One after another they climb and turn, so a good sweep through stragglers is a phrase.
        void Joined(float x, double birds, int kind)
        {
            float gap = _now - _joinLast; _joinLast = _now; double at = Grid(8, 0.012); Tones(ChordAt(at + 0.05), 79, 103); int top = _toneN - 1;
            if (gap > 5f) { _joinStep = Mathf.Min(top, UnityEngine.Random.Range(0, 2)); _joinDir = 1; }
            int notes = birds < 2 ? 1 : birds < 5 ? 2 : birds < 20 ? 3 : birds < 120 ? 4 : birds < 700 ? 5 : 6; float pan = PanAt(x) * 0.8f, vol = 1f / Mathf.Pow(notes, 0.35f), step = Beat / 4; if (_joinFree > at + 0.6) notes = 1;
            if (_joinFree > at) at = _joinFree;
            for (int i = 0; i < notes; i++)
            {
                if (_joinStep > top) { _joinStep = Mathf.Max(0, top - 1); _joinDir = -1; } if (_joinStep < 0) { _joinStep = Mathf.Min(1, top); _joinDir = 1; }
                Tones(ChordAt(at + 0.05), 79, 103); top = _toneN - 1; int m = _tones[Mathf.Clamp(_joinStep, 0, top)]; Note("join", m, vol * (i == 0 ? 1 : 0.82f), Mathf.Clamp(pan + (i - notes * 0.5f) * 0.08f, -0.9f, 0.9f), at);
                // up mostly, sometimes a skip, sometimes a turn
                float r = UnityEngine.Random.value; _joinStep += _joinDir * (r < 0.72f ? 1 : 2); if (r > 0.93f) _joinDir = -_joinDir; at += step;
            }
            _joinFree = at - 0.01; float lg = Mathf.Log10(Mathf.Max(1, (float)birds)); if (birds >= 4) Play("flurry", Mathf.Clamp01(0.35f + 0.22f * lg), pan); _glow = Mathf.Min(1, _glow + 0.10f + 0.06f * lg);
            if (G.S.Flock < 75 && _now > _strokeNext) { _strokeNext = _now + 0.25f; Play((int)G.S.Flock % 5 == 0 ? "stroke_across" : "stroke", 0.8f); }
        }
        void Ate(float x, double seed, int what)
        {
            if (_now - _feedLast < 0.07f) return; if (_now - _feedLast > 2.5f) _feedStep = 0; _feedLast = _now; double at = Grid(8, 0.005); Tones(ChordAt(at), 69, 93); int k = _feedStep++; k = (k % 8) < 4 ? k % 4 : 7 - k % 8;
            Note("feed", _tones[Mathf.Clamp(k + 1, 0, _toneN - 1)], what == (int)ThingKind.Berries ? 0.95f : 0.7f, PanAt(x) * 0.7f, at);
        }
    }
}
