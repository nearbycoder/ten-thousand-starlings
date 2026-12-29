using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// Plays the real build from a new game to the credits: autoplay=1 (speed=8 unless given). It uses the same input as a person and the same calls as the HUD.
    /// Log lines start with AUTOPILOT. On desktop the game closes with 0 when the credits were reached without an exception, 1 when not. In the browser: window.__starlings.done and .ok.
    public sealed class AutoPlayer : MonoBehaviour
    {
        public bool Done { get; private set; } public bool Ok { get; private set; } public string Line { get; private set; } = "";
        Director D; Game G => D.G; float _t, _phaseT, _think, _say, _buy, _limit, _stay; double _lastFlock; Phase _phase; Vector2 _aim, _hand; bool _gather, _circle; float _ang, _rad, _sweep; Thing _goal; int _dir = 1; int _bestAct; float _real, _held; int _begun; int _joined, _perfect, _bought;
        static string N(double v) => v.ToString("0.#", CultureInfo.InvariantCulture);

        void Start()
        {
            D = Director.I; if (!D.Args.Has("speed")) D.Speed = 8f; if (D.Speed > 4f) { D.Governor.Test = 2500; G.VisibleCap = D.Governor.Cap(D.Q); } _limit = D.Args.Float("limit", 5 * 3600f); _phase = G.Phase; _hand = new Vector2(G.Flock.CenterX, G.Flock.CenterY); _real = Time.realtimeSinceStartup; Say("starts at speed " + N(D.Speed));
        }
        void Say(string s) { Line = s; Debug.Log("AUTOPILOT " + Clock(_t) + " real " + N(Time.realtimeSinceStartup - _real) + "s | " + G.S.Act + " " + G.Phase + " flock " + N(G.S.Flock) + " seed " + N(G.S.Seed) + " murmur " + N(G.S.Murmur) + " north " + N(G.S.North) + " errors " + D.Errors + " | " + s); }
        static string Clock(float t) => ((int)(t / 60)).ToString("00") + ":" + ((int)t % 60).ToString("00");

        public void Saw(in GameEvent e)
        {
            switch (e.Kind)
            {
                case EventKind.Milestone: case EventKind.GoalDone: case EventKind.ActOpened: case EventKind.MigrationDone: case EventKind.EndingStarted: case EventKind.EndingLanded: case EventKind.CreditsStarted: case EventKind.StormTurned: Say(e.Kind + " " + N(e.Value) + " " + e.Text); break;
                case EventKind.EveningEnded: Say("evening " + G.S.Evenings + " over: birds +" + N(G.EveningBirds) + " seed +" + N(G.EveningSeed) + " murmur +" + N(G.EveningMurmur) + " goal " + G.Goal01.ToString("0.00", CultureInfo.InvariantCulture) + " (" + G.GoalLine + ")"); break;
                case EventKind.FalconMiss: if (e.A == 1) _perfect++; break;
                case EventKind.BirdsJoined: _joined++; break;
                case EventKind.UpgradeBought: _bought++; break;
            }
        }

        public LeadInput Think(float dt)
        {
            if (D == null || Done) return default; if (D.Paused) { _held += Time.unscaledDeltaTime; if (_held > 4f) { _held = 0; Say("a menu was open: closed"); D.Paused = false; } } else _held = 0;
            _t += dt * (D.Speed > 1 ? 1 : D.Speed); if (_phase != G.Phase) { _phase = G.Phase; _phaseT = 0; _goal = null; Say("phase " + _phase); } _phaseT += dt; _say += dt; if (_say > 60) { _say = 0; Say(G.GoalLine); }
            if (_t > _limit) { Finish(false, "ran out of time"); return default; }
            switch (G.Phase)
            {
                case Phase.Title: if (_phaseT > 1.5f) { _phaseT = -8f; if (_begun++ > 20) Finish(false, "the title does not let go"); else D.Begin(); } return Idle();
                case Phase.Evening: return Evening(dt);
                case Phase.Roost: Roost(dt); return default;
                case Phase.Ending: return Draw(dt);
                case Phase.Credits: if (_phaseT > 6) Finish(D.Errors == 0, "credits"); return default;
                default: if (_phaseT > 90) { Say("stuck in " + G.Phase); G.FinishSettling(); _phaseT = 0; } return default;
            }
        }
        LeadInput Idle() => new LeadInput { X = G.Flock.CenterX + 3, Y = G.Flock.CenterY + 1, Active = true };
        LeadInput Draw(float dt) { _ang += dt * 1.1f; float w = 60; return new LeadInput { X = 70 + Mathf.Sin(_ang * 0.37f) * w, Y = 20 + Mathf.Sin(_ang) * 12, Active = true, Gather = Mathf.Repeat(_phaseT, 17) < 2 }; }

        // ---------------------------------------------------------------- an evening
        LeadInput Evening(float dt)
        {
            var f = G.Flock; var c = new Vector2(f.CenterX, f.CenterY); _think -= dt; _gather = false; float fast = 1f;
            if (_think <= 0) { _think = 0.3f; Choose(c); }
            Vector2 want = _aim;
            var fal = G.Falcon; if (fal != null && fal.Variant == 0 && G.S.Flock >= 2 && !G.SetPiece)
            {
                // Wait for him, then close up in the last moment.
                if (fal.State == (int)FalconState.Stoop) { _gather = true; want = c + new Vector2(-fal.VY, fal.VX) * 3f; }
                else if (fal.State == (int)FalconState.Windup) want = c + new Vector2(f.HeadingX, f.HeadingY * 0.2f) * 4f;
            }
            else if (_circle) { float r = _rad; _ang += dt * Mathf.Clamp(9f / Mathf.Max(2f, r), 0.8f, 3.2f); want = _aim + new Vector2(Mathf.Cos(_ang), Mathf.Sin(_ang) * 0.8f) * r; }
            else if (_sweep > 0) { _ang += dt * 2.2f; want = _aim + new Vector2(Mathf.Sin(_ang * 0.5f) * _sweep * 0.25f, Mathf.Sin(_ang) * _sweep); }
            want.y = Mathf.Clamp(want.y, 1.2f, G.Act.Height - 3); float v = (24f + G.ViewHint * 0.9f) * fast; _hand = Vector2.MoveTowards(_hand, want, v * dt); if ((_hand - c).magnitude > G.ViewHint * 0.9f) _hand = c + (_hand - c).normalized * G.ViewHint * 0.9f;
            // Nothing more to be had here: go home when the act is full.
            _stay += dt; if (G.S.Flock > _lastFlock) { _lastFlock = G.S.Flock; _stay = 0; }
            return new LeadInput { X = _hand.x, Y = _hand.y, Active = true, Gather = _gather };
        }

        void Choose(Vector2 c)
        {
            _circle = false; _sweep = 0; _goal = null; var S = G.S; float fr = G.Flock.RadiusFor(Mathf.Max(1, G.Flock.Count)); bool open = !S.GoalsDone[(int)S.Act];
            if (open && Wonder(c, fr)) return;
            // Otherwise whatever is worth most for the way there.
            Thing best = null; float bv = 0;
            for (int i = 0; i < G.Things.Count; i++)
            {
                var t = G.Things[i]; if (!t.Alive || t.State == 2) continue; float w;
                switch (t.Kind)
                {
                    case ThingKind.Straggler: w = 10; break; case ThingKind.Rival: w = 14; break; case ThingKind.Glimmer: w = 12; break; case ThingKind.Berries: w = t.Variant == 1 ? 1 : 5; break; case ThingKind.Midges: case ThingKind.Seeds: w = 4; break; case ThingKind.Thermal: w = t.State == 0 ? 7 : 0; break;
                    default: continue;
                }
                float d = Mathf.Abs(t.X - c.x) + Mathf.Abs(t.Y - c.y) * 0.8f; float v = w / (d + G.ViewHint * 0.3f); if (t == _goal) v *= 1.5f; if (v > bv) { bv = v; best = t; }
            }
            if (best == null) { if (c.x > G.Act.Width - 25) _dir = -1; else if (c.x < 25) _dir = 1; _aim = c + new Vector2(_dir * G.ViewHint * 0.7f, 0); _aim.y = G.ViewHint * 0.4f; return; }
            _goal = best; _aim = new Vector2(best.X, best.Y);
            if (best.Kind == ThingKind.Thermal) { _circle = true; _rad = Mathf.Max(2.2f, best.R * 0.6f); _aim.y = Mathf.Min(best.Y, G.ViewHint * 0.4f); }
            else if (best.Kind == ThingKind.Rival) { if (best.Variant == (int)FlockShape.Spiral) { _circle = true; _rad = Mathf.Max(3, fr); } else if (best.Variant == (int)FlockShape.Ball) _gather = true; else if (best.Variant == (int)FlockShape.Sheet) _sweep = fr * 1.6f; }
            else _aim += (_aim - c).normalized * 1.2f;       // through it, not to it
        }

        /// The one great thing of each act. False: not ready for it yet, gather instead.
        bool Wonder(Vector2 c, float fr)
        {
            var S = G.S;
            switch (S.Act)
            {
                case ActId.Town:
                    if (S.Flock < 600) return false;
                    if (G.Train != null && G.Train.VX < 10 && S.Flags.ContainsKey("town.lamps"))
                    {
                        float tx = G.Train.X; if (tx < 100) { _aim = new Vector2(Mathf.Min(tx + 4, 104), 7); return true; }
                        _aim = new Vector2(c.x < 112 ? 122 : Mathf.Min(c.x + 16, 172), 7f); if (c.x > 158) _aim = new Vector2(170, 9); return true;
                    }
                    return !S.Flags.ContainsKey("town.lamps") && Lamp(c, fr);
                case ActId.Coast:
                    if (S.Flock < 2200 || G.Storm == null || G.Storm.State != 1) return false; _aim = new Vector2(G.Storm.X - 10 - fr, 15); _sweep = fr * 1.8f + 3; return true;
                case ActId.City: { int d = G.DistrictsDark; return d < 5 && S.Flock >= Content.DistrictFlock[d] * 0.9 && Lamp(c, fr); }
                case ActId.Crossing:
                {
                    int leg = G.ShipsRested; if (leg >= 5) { if (S.Flock < Content.LandfallFlock) return false; _aim = new Vector2(c.x + 30, 14); return true; }
                    Thing star = null; float bd = 1e9f; foreach (var t in G.Things) if (t.Kind == ThingKind.Star && t.State == 0 && t.Variant / 3 == leg && S.Flock >= Content.StarFlock(t.Variant)) { float d = Mathf.Abs(t.X - c.x); if (d < bd) { bd = d; star = t; } }
                    if (star != null) { _aim = new Vector2(star.X, star.Y); _circle = Vector2.Distance(_aim, c) < 26 + fr; _rad = Mathf.Max(3f, fr * 0.8f); return true; }
                    bool lit = true; foreach (var t in G.Things) if (t.Kind == ThingKind.Star && t.State == 0 && t.Variant / 3 == leg) lit = false; if (!lit) return false;
                    foreach (var t in G.Things) if (t.Kind == ThingKind.Ship && t.Variant == leg) { _aim = new Vector2(t.X, t.Y + 3); _gather = Mathf.Abs(c.x - t.X) < t.R; return true; }
                    return false;
                }
                default: return false;
            }
        }
        bool Lamp(Vector2 c, float fr)
        {
            Thing l = null; float bd = 1e9f; int want = G.S.Act == ActId.City ? G.DistrictsDark : 0;
            foreach (var t in G.Things) if (t.Kind == ThingKind.Lamp && t.State != 2) { if (G.S.Act == ActId.City && Content.Lamps[3][t.Variant].District != want) continue; float d = Mathf.Abs(t.X - c.x) + (t == _goal ? -10 : 0); if (d < bd) { bd = d; l = t; } }
            if (l == null) return false; _goal = l; _aim = new Vector2(l.X, l.Y); _circle = Vector2.Distance(_aim, c) < 14 + fr * 1.5f; _rad = Mathf.Max(2.4f, l.R * 0.35f + fr * 0.35f) * (1f + 0.35f * Mathf.Sin(_ang * 0.4f)); return true;
        }

        // ---------------------------------------------------------------- the tree
        void Roost(float dt)
        {
            if (_phaseT < 0.8f) return; _buy -= dt; if (_buy > 0) return; _buy = 0.15f;
            UpgradeDef best = null; double bc = double.MaxValue;
            foreach (var u in Content.Upgrades) if (G.CanBuy(u)) { double k = G.CostOf(u) * (u.Pay == Currency.Seed ? 1 : u.Pay == Currency.Murmur ? 12 : 1) * (u.ChangesVerb ? 0.7 : 1); if (k < bc) { bc = k; best = u; } }
            if (best != null && G.Buy(best.Id)) return;
            if (_phaseT < 1.6f) return;
            if (G.CanMigrate) { var l = G.MigrationLeaders; Say("migrates, led by " + (l.Length > 0 ? l[0] : "nobody")); G.Migrate(l.Length > 0 ? l[G.S.Migrations % l.Length] : ""); return; }
            if (G.CanStartEnding) { Say("the last evening"); G.StartEnding(); return; }
            int act = 0; for (int i = 0; i < G.S.ActsOpen && i < 5; i++) { act = i; if (!G.S.GoalsDone[i]) break; }
            // Not enough birds here yet? The act before may still have some; after a migration the numbers are small again.
            if (act > 0 && G.S.Flock < Content.Capacity[act - 1] * 0.55 && act < 5) act--; if (act > 0 && G.S.Flock < Content.Capacity[act - 1] * 0.55) act--;
            D.Fly((ActId)act);
        }

        void Finish(bool ok, string why)
        {
            if (Done) return; Done = true; Ok = ok; Say((ok ? "PASS " : "FAIL ") + why + ": " + G.S.Evenings + " evenings, " + G.S.Migrations + " migrations, " + _perfect + " perfect waves, " + _bought + " roosts, errors " + D.Errors + (D.LastError != "" ? " last: " + D.LastError : "")); WebPage.Status(D);
#if !UNITY_WEBGL && !UNITY_EDITOR
            StartCoroutine(Leave(ok ? 0 : 1));
#endif
        }
        IEnumerator Leave(int code) { yield return new WaitForSecondsRealtime(1f); Application.Quit(code); }
    }
}
