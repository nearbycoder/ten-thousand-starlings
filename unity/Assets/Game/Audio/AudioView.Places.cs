using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    // Where we are: a bed of air for each act, wind and weather over it, and now and then something a long way off.
    public sealed partial class AudioView
    {
        /// A distant sound that happens by itself: seconds between, level, and the part of the evening it belongs to.
        readonly struct Spot { public readonly string Name; public readonly float Min, Max, Vol, From, To; public Spot(string n, float a, float b, float v, float f = 0, float t = 1) { Name = n; Min = a; Max = b; Vol = v; From = f; To = t; } }
        static readonly Spot[][] Spots =
        {
            new[] { new Spot("curlew", 16, 38, 0.75f, 0, 0.8f), new Spot("bittern", 24, 55, 0.8f, 0.3f), new Spot("duck", 26, 60, 0.4f), new Spot("owl", 30, 70, 0.4f, 0.6f), new Spot("plop", 9, 26, 0.4f) },
            new[] { new Spot("shutter", 22, 50, 0.6f, 0.1f, 0.8f), new Spot("dog", 20, 55, 0.55f), new Spot("train_far", 45, 100, 0.7f), new Spot("steps", 25, 60, 0.35f, 0.2f), new Spot("bell_far", 50, 110, 0.5f) },
            new[] { new Spot("gull", 9, 30, 0.6f, 0, 0.7f), new Spot("breaker", 8, 20, 0.7f), new Spot("curlew", 40, 90, 0.4f), new Spot("buoy", 24, 60, 0.45f) },
            new[] { new Spot("horn_far", 20, 55, 0.45f), new Spot("siren_far", 60, 140, 0.45f), new Spot("train_far", 40, 90, 0.45f), new Spot("bell_far", 70, 140, 0.5f, 0.4f), new Spot("plop", 20, 50, 0.3f) },
            new[] { new Spot("horn_ship", 45, 100, 0.55f), new Spot("breaker", 14, 34, 0.45f), new Spot("buoy", 40, 90, 0.4f), new Spot("creak", 25, 60, 0.35f) },
        };
        readonly float[] _spotT = new float[8]; float _spotQuiet, _ambA, _storm, _thunderAt = -1, _thunderK, _thunderPan; ActId _ambAct; readonly float[] _placeK = new float[5];

        void OpenPlace(ActId a) { _ambAct = a; var s = Spots[(int)a]; for (int i = 0; i < _spotT.Length; i++) _spotT[i] = i < s.Length ? Random.Range(s[i].Min * 0.25f, s[i].Max * 0.8f) : 1e9f; _spotQuiet = 3; Fetch(a); }

        void Places(float dt)
        {
            var g = G; int a = (int)g.S.Act; if (g.S.Act != _ambAct) OpenPlace(g.S.Act); float dusk = g.Dusk01, menu = D.Paused ? 0.6f : 1; bool title = g.Phase == Phase.Title, end = g.Phase == Phase.Ending || g.Phase == Phase.Credits;
            for (int i = 0; i < 5; i++) { _placeK[i] = Mathf.MoveTowards(_placeK[i], i == a ? 1 : 0, dt / 2.6f); if (_placeK[i] > 0) Hum(Acts[i], S01(0, 1, _placeK[i]) * menu * (title ? 0.8f : end ? 0.55f : 1) * (1 - 0.35f * g.Tension)); }
            // wind: more of it higher up, by the sea and at speed
            float high = Mathf.Clamp01((g.Flock.CenterY - 6) / 26f), gust = 0.5f + 0.5f * Mathf.PerlinNoise(_now * 0.11f, 3.7f); Hum("wind", menu * gust * (0.22f + 0.40f * high + (a == 2 || a == 4 ? 0.22f : 0) + 0.35f * g.HeadWind), 0.25f * Mathf.Sin(_now * 0.09f), 0.92f + 0.16f * high);

            // things in the air that hum
            float storm = 0, stormPan = 0, spiral = 0, spiralPan = 0, charge = 0, train = 0, trainPan = 0; var th = g.Things; float half = D.Rig.ViewWidth * 0.5f;
            for (int i = 0; i < th.Count; i++)
            {
                var t = th[i]; if (!t.Alive) continue;
                if (t.Kind == ThingKind.Thermal) { float d = Mathf.Abs(t.X - g.Flock.CenterX) / Mathf.Max(1, half), v = (1 - S01(0.25f, 1.1f, d)) * (t.State == 1 ? 1 : t.Charge > 0.01f ? 0.25f + 0.75f * t.Charge : 0); if (v > spiral) { spiral = v; spiralPan = PanAt(t.X) * 0.6f; charge = t.State == 1 ? 1 : t.Charge; } }
                else if (t.Kind == ThingKind.Storm) { storm = t.State == 2 ? 0.25f : 0.30f + 0.70f * (1 - S01(0.4f, 3.2f, Mathf.Abs(t.X - D.Rig.Focus.x) / Mathf.Max(1, half))); storm *= 1 - 0.55f * t.Charge; stormPan = Mathf.Clamp(PanAt(t.X), -0.7f, 0.7f); }
                else if (t.Kind == ThingKind.Train) { float d = Mathf.Max(0, Mathf.Abs(t.X - D.Rig.Focus.x) - t.R * 0.5f) / Mathf.Max(1, half); train = 1 - S01(0.3f, 2.4f, d); trainPan = PanAt(t.X) * 0.8f; }
            }
            bool fly = g.Phase == Phase.Evening && !D.Paused; if (!fly) { spiral = 0; train *= 0.4f; storm *= 0.7f; }
            _storm = Mathf.Lerp(_storm, storm, 1 - Mathf.Exp(-dt * 0.8f)); Hum("storm", _storm * menu, stormPan * 0.6f); Hum("rain", _storm * _storm * menu, stormPan * 0.4f);
            Hum("spiral", spiral, spiralPan, 0.84f + 0.5f * charge); Hum("train", train, trainPan);

            // far-off things, one at a time
            _spotQuiet -= dt; var s = Spots[a]; bool still = D.Paused || g.Phase == Phase.Ending || dt <= 0;
            for (int i = 0; i < s.Length && !still; i++)
            {
                if ((_spotT[i] -= dt) > 0) continue; if (_spotQuiet > 0 || dusk < s[i].From || dusk > s[i].To || g.Tension > 0.6f) { _spotT[i] = Random.Range(2f, 6f); continue; }
                _spotT[i] = Random.Range(s[i].Min, s[i].Max); _spotQuiet = 4.5f; Play(s[i].Name, s[i].Vol * Random.Range(0.6f, 1f) * _amb / Mathf.Max(0.05f, _sfx), Random.Range(-0.85f, 0.85f), 1);
            }
            if (_thunderAt > 0 && _now >= _thunderAt) { _thunderAt = -1; bool near = _thunderK > 0.8f; Play(near ? "thunder_near" : "thunder_far", (near ? 0.9f : 0.35f + 0.6f * _thunderK) * _amb / Mathf.Max(0.05f, _sfx), _thunderPan); if (near) Duck(0.6f, 0.2f, 1.6f); }
        }
        void Bolt(float k) { if (_thunderAt > 0) return; k = Mathf.Clamp01(k * (D.O.NoFlashes ? 6f : 1)); _thunderK = k; _thunderAt = _now + Mathf.Lerp(3.2f, 0.35f, k * k); _thunderPan = Random.Range(0f, 0.7f); }
    }
}
