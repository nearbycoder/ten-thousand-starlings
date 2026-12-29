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
        Director D; Game G => D.G; float _t, _phaseT, _say, _limit; Phase _phase; float _real, _held; int _begun; int _joined, _perfect, _bought;
        static string N(double v) => v.ToString("0.#", CultureInfo.InvariantCulture);

        void Start()
        {
            D = Director.I; if (!D.Args.Has("speed")) D.Speed = 8f; if (D.Speed > 4f) { D.Governor.Test = 2500; G.VisibleCap = D.Governor.Cap(D.Q); } _limit = D.Args.Float("limit", 5 * 3600f); _phase = G.Phase; _real = Time.realtimeSinceStartup; Say("starts at speed " + N(D.Speed));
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
            _t += dt * (D.Speed > 1 ? 1 : D.Speed); if (_phase != G.Phase) { _phase = G.Phase; _phaseT = 0; Say("phase " + _phase); } _phaseT += dt; _say += dt; if (_say > 60) { _say = 0; Say(G.GoalLine); }
            if (_t > _limit) { Finish(false, "ran out of time"); return default; }
            switch (G.Phase)
            {
                case Phase.Title: if (_phaseT > 1.5f) { _phaseT = -8f; if (_begun++ > 20) Finish(false, "the title does not let go"); else D.Begin(); } return Idle();
                case Phase.Evening: return Hands.Fly(G, dt);
                case Phase.Roost: Roost(dt); return default;
                case Phase.Ending: return Hands.Fly(G, dt);
                case Phase.Credits: if (_phaseT > 6) Finish(D.Errors == 0, "credits"); return default;
                default: if (_phaseT > 90) { Say("stuck in " + G.Phase); G.FinishSettling(); _phaseT = 0; } return default;
            }
        }
        LeadInput Idle() => new LeadInput { X = G.Flock.CenterX + 3, Y = G.Flock.CenterY + 1, Active = true };

        // ---------------------------------------------------------------- the hand and the tree: the same careful player that tests/bot proves the balance with
        Pilot _hands;
        Pilot Hands => _hands ??= new Pilot(PilotSkill.Careful, D.Args.ULong("seed", 1)) { RoostSeconds = 8 };
        void Roost(float dt)
        {
            if (_phaseT < 0.8f) return;
            if (G.CanStartEnding) { Say("the last evening"); G.StartEnding(); return; }
            int moves = G.S.Migrations; bool go = Hands.Shop(G, dt); if (G.S.Migrations != moves) Say("migrates, led by " + G.S.HomeLeader);
            if (go && G.Phase == Phase.Roost) D.Fly(G.S.Act);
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
