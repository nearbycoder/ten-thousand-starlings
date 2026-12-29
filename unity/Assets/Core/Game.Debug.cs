using System;
namespace Starlings.Core
{
    // Any state on demand, for tests, captures and the trailer.
    public sealed partial class Game
    {
        /// Puts the game in a believable state: that act, that many birds, that light, that phase. Roosts are bought to match.
        public void DebugSet(ActId act, double flock, float dusk01, Phase phase)
        {
            int a = Math.Max(0, Math.Min(4, (int)act)); var s = S; s.Act = (ActId)a; s.ActsOpen = Math.Max(s.ActsOpen, a + 1); for (int i = 0; i < a; i++) s.GoalsDone[i] = true; s.Flock = Math.Max(1, Math.Min(10000, Math.Floor(Good(flock)))); s.FlockEver = Math.Max(s.FlockEver, s.Flock); s.Evenings = Math.Max(s.Evenings, 3 + a * 8);
            double budget = a == 0 ? 300 : a == 1 ? 3000 : a == 2 ? 24000 : a == 3 ? 90000 : 1e9; if (s.Owned.Count == 0 && s.Flock > 20) foreach (var u in Content.Upgrades) if (u.Pay != Currency.North && (int)u.Act <= a && u.Cost * 12 < budget * (u.Pay == Currency.Murmur ? 0.2 : 1) && Other(u) == null) { s.Owned[u.Id] = 1; Recalc(); if (u.Leader && s.Leaders.Count < fx.Slots) s.Leaders.Add(u.Id); }
            if (s.Seed < 1) { s.Seed = budget * 0.1; s.Murmur = budget * 0.012; s.SeedEver = Math.Max(s.SeedEver, s.Seed * 4); s.MurmurEver = Math.Max(s.MurmurEver, s.Murmur * 4); } Recalc(); if (phase == Phase.Ending || phase == Phase.Credits) { for (int i = 0; i < 5; i++) s.GoalsDone[i] = true; s.Flock = s.FlockEver = 10000; s.ActsOpen = 5; }
            qCount = 0; quiet = 0; Phase = Phase.Roost; ClearThings(); fal = null; train = null; storm = null;
            switch (phase)
            {
                case Phase.Title: Phase = Phase.Title; Flock.Settle = 0; Flock.Reset(Shown, StartX, StartY + ViewFor(Shown) * 0.1f); break;
                case Phase.Evening: case Phase.Settling: BeginEvening(false); EveningT = EveningLength * Clamp01(dusk01) * 0.9f; if (phase == Phase.Settling) EndEvening(); break;
                case Phase.Migration: Phase = Phase.Migration; phaseT = 0; southDone = false; Flock.Settle = 0; Flock.Reset(Shown, 6, 10); Emit(EventKind.PhaseChanged, 0, 0, 0, (int)Phase.Migration); break;
                case Phase.Ending: Flock.Reset(Shown, 4, 9); StartEnding(); break;
                case Phase.Credits: S.EndingSeen = true; Flock.Reset(Shown, 4, 9); Flock.Settle = 1; SetPhase(Phase.Credits); Emit(EventKind.CreditsStarted); break;
                default: Flock.Reset(Shown, 4, 9); Flock.Settle = 1; Emit(EventKind.PhaseChanged, 0, 0, 0, (int)Phase.Roost); break;
            }
            Dusk01 = Clamp01(dusk01); UpdateView(true); RefreshGoal();
        }
        /// Skips the clock of an evening, for captures of the light later on.
        public void DebugTime(float t01) { if (Phase == Phase.Evening) EveningT = EveningLength * Clamp01(t01); }
        /// Brings the falcon now and starts his wind-up.
        public void DebugFalcon() { if (Phase != Phase.Evening) return; if (fal == null || fal.State == (int)FalconState.Leaving) { if (fal != null) fal.Alive = false; fal = null; MakeFalcon(); } falLeft = Math.Max(3, falLeft); fal.X = Flock.CenterX + HalfW * 0.5f; fal.Y = Flock.CenterY + ViewHint * 0.3f; fal.T0 = 0; }
        /// Puts one thing beside the flock.
        public Thing DebugSpawn(ThingKind k, float dx, float dy, double amount)
        {
            float x = Flock.CenterX + dx, y = Flock.CenterY + dy; switch (k) { case ThingKind.Straggler: return MakeStraggler(x, y, amount); case ThingKind.Midges: case ThingKind.Seeds: case ThingKind.Berries: return MakeFood(k, x, y); case ThingKind.Thermal: return MakeThermal(x); default: { var t = Spawn(k, x, y, 2 + FR * 0.5f); t.Amount = t.Max = (float)amount; return t; } }
        }
    }
}
