using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    // An evening from the first minute to the last bird home, and the last evening of all.
    public sealed partial class Game
    {
        static readonly float[] duskFrom = { 0.06f, 0.18f, 0.12f, 0.62f, 0.86f }, duskTo = { 0.82f, 0.95f, 0.72f, 1f, 1f };
        static readonly string[] actKeys = { "act.0", "act.1", "act.2", "act.3", "act.4" };
        readonly List<short> path = new List<short>(2400); float pathT, holdUntil; bool warned, dusked, goalThisEvening; Pilot drift;
        double evStartFlock;

        /// The wonder's set piece is on: the evening waits for it.
        public bool SetPiece { get; private set; }
        /// Nobody is leading, so the flock leads itself for a while.
        public bool Drifting { get; private set; }

        public void StartEvening(ActId act)
        {
            int a = (int)act; if (a < 0 || a > 4 || a >= S.ActsOpen) return; if (Phase == Phase.Evening || Phase == Phase.Settling || Phase == Phase.Ending || Phase == Phase.Migration) return; if (Phase == Phase.Credits && !S.Endless) return;
            bool fromTitle = Phase == Phase.Title && S.Evenings == 0; S.Act = act; BeginEvening(fromTitle);
        }
        void BeginEvening(bool stay)
        {
            int a = (int)S.Act; ClearThings(); path.Clear(); pathT = 0; EveningT = 0; EveningSeed = EveningMurmur = EveningBirds = 0; warned = dusked = goalThisEvening = false; SetPiece = false; holdUntil = 0; Tension = 0; Dawn01 = 0; evStartFlock = S.Flock;
            EveningLength = (S.Evenings == 0 ? 50f : S.Evenings == 1 ? 90f : Act.EveningSeconds) + fx.Evening; Dusk01 = duskFrom[a]; Flock.Settle = 0; Flock.Draw = false; dashT = boostT = 0;
            float x = a == 4 ? CrossingStart() : StartX; if (!stay) Flock.Reset(Shown, x, StartY + ViewHint * 0.12f); UpdateView(true); Step(0.01f, default);
            Flock.SetBounds(a == 4 ? Math.Max(3, x - 40) : 3, 0.6f, Act.Width - 3, Act.Height); ResetSpawner(); PlaceStage(); ResetFalcon(); ResetWonder();
            int been = Flag(actKeys[a]); S.Flags[actKeys[a]] = been + 1; S.Evenings++; SetPhase(Phase.Evening); Emit(EventKind.EveningStarted, x, 0, 0, a);
            if (a == 4 && been == 0) Say(When.Leg, 0); Say(When.EveningStart, been); if (S.Endless) { int k = Flag("after"); S.Flags["after"] = k + 1; Say(When.After, k); }
            RefreshGoal();
        }

        public void EndEveningEarly() { if (Phase == Phase.Evening) EndEvening(); }

        void EveningTick(float dt, ref LeadInput l)
        {
            EveningT += dt; int a = (int)S.Act; float w = Act.Width; if (l.Active) { l.X = Clamp(l.X, 2, w - 2); l.Y = Clamp(l.Y, 0.6f, Act.Height); }
            LimitLead(ref l); Dusk01 = Lerp(duskFrom[a], duskTo[a], Clamp01(EveningT / EveningLength)); if (a == 4) { Dawn01 = S.GoalsDone[4] && !goalThisEvening ? 0 : Smooth(Content.Ships[4].X + 10, Content.Landfall, Flock.CenterX) * (ShipsRested >= 5 ? 1 : 0); }
            if (!dusked && EveningT > EveningLength * 0.5f) { dusked = true; Emit(EventKind.EveningDusk); Say(When.Dusk, Flag(actKeys[a]) - 1); }
            // Let go for long enough and they carry on without you: slower, and with no great plans. Any movement of the hand takes them back.
            bool go = idleT > (l.Active ? 12f : 4f); if (go != Drifting) { Drifting = go; if (go) { drift ??= new Pilot(PilotSkill.Drift, seed); drift.Take(Flock.CenterX, Flock.CenterY); if (S.Evenings > 1) Say(When.Idle, 1); } } if (go) { l = drift.Fly(this, dt); LimitLead(ref l); }

            Step(dt, l); ThingsTick(dt, l); FalconTick(dt, l); WonderTick(dt); ShapeTick(dt, l); SpawnTick(dt);

            pathT += dt; while (pathT >= 0.5f) { pathT -= 0.5f; if (path.Count < 2400) { path.Add((short)Clamp(Flock.CenterX * 10, -32000, 32000)); path.Add((short)Clamp(Flock.CenterY * 10, -32000, 32000)); } }
            float calm = SetPiece ? 0.55f : 0; Tension += (Math.Max(calm, falTension) - Tension) * Math.Min(1, dt * 2.5f);
            float left = EveningLength - EveningT; if (!warned && left < 14 && !SetPiece) { warned = true; Emit(EventKind.EveningEnding, 0, 0, left); }
            if (left <= 0 && !(SetPiece && EveningT < holdUntil) && !FalconBusy) EndEvening();
        }

        void EndEvening()
        {
            if (Phase != Phase.Evening) return; Emit(EventKind.EveningEnded, Flock.CenterX, Flock.CenterY, EveningBirds, (int)S.Act, null); RecordEcho(); LeaveWonder();
            for (int i = 0; i < Things.Count; i++) if (Things[i].Kind == ThingKind.Falcon) Things[i].State = (int)FalconState.Leaving; SetPiece = false; Tension = 0;
            Drifting = false; if (EveningT < 45) S.Flags["short"] = 1; else S.Flags.Remove("short"); SetPhase(Phase.Settling); Flock.Landed = 0;
        }

        void RecordEcho()
        {
            if (EveningT < 20 || path.Count < 8) return; double sc = (EveningSeed + 12 * EveningMurmur) / Math.Max(45, EveningT); Echo e = null; foreach (var o in S.Echoes) if (o.Act == S.Act) e = o;
            if (e != null && (e.Seed + 12 * e.Murmur) / Math.Max(45, e.Seconds) >= sc) return; if (e == null) { e = new Echo { Act = S.Act }; S.Echoes.Add(e); }
            e.Seed = Math.Round(EveningSeed); e.Murmur = Math.Round(EveningMurmur * 10) / 10; e.Birds = EveningBirds; e.Seconds = EveningT; e.Path.Clear(); e.Path.AddRange(path); echoT[(int)S.Act] = 0;
        }

        // home
        void SettlingTick(float dt)
        {
            Flock.SetBounds(-20, 0.6f, Act.Width + 20, 60); Flock.Settle = Clamp01(phaseT / 0.8f); var l = new LeadInput { Active = true, X = 4, Y = 9 }; Step(dt, l); FadeThings(dt);
            bool down = Flock.Landed >= Flock.Count * 0.97f && phaseT > 2.2f; if (down || phaseT > Flock.SettleSeconds + 2.5f) FinishSettling();
        }
        public void FinishSettling()
        {
            if (Phase == Phase.Migration) { ComeHome(); return; } if (Phase == Phase.Ending) { if (Flock.Settle > 0) ToCredits(); return; } if (Phase != Phase.Settling) return;
            Flock.Settle = 1; ClearThings(); for (int i = 0; i < 4; i++) if (S.GoalsDone[i] && goalThisEvening && (int)S.Act == i) { S.Act = (ActId)Math.Min(i + 1, S.ActsOpen - 1); break; }
            goalThisEvening = false; Dawn01 = CanEnd ? Dawn01 : 0; SetPhase(Phase.Roost); Say(When.Home, S.Evenings); if (CanMigrate) Say(When.MigrationOffer); RefreshGoal();
        }
        /// From the title with a saved game: straight to the tree.
        public void OpenRoost()
        {
            if (Phase != Phase.Title || S.Evenings == 0) return; if (S.EndingSeen) S.Endless = true; if (!S.Endless) for (int i = (int)S.Act; i < 4 && S.GoalsDone[i] && i + 1 < S.ActsOpen; i++) S.Act = (ActId)(i + 1);   // closed the game in the middle of a triumph
            ClearThings(); Flock.Reset(Shown, 4, 9); Flock.Settle = 1; UpdateView(true); SetPhase(Phase.Roost); RefreshGoal();
        }

        // ---- shapes ------------------------------------------------------------------------------------------
        readonly float[] shapeCool = new float[6]; float shapeT, chainT, turnCool, lastHX = 1, lastHY, turnAcc; FlockShape held; int chain; bool paid;
        void ShapeTick(float dt, in LeadInput l)
        {
            for (int i = 0; i < 6; i++) shapeCool[i] -= dt; chainT -= dt; if (chainT < 0) chain = 0; turnCool -= dt; float x = Flock.CenterX, y = Flock.CenterY; var sh = Flock.Shape;
            if (sh != held) { held = sh; shapeT = 0; paid = false; }
            if (sh != FlockShape.Loose && Flock.ShapeQuality > 0.4f)
            {
                shapeT += dt; float need = sh == FlockShape.Bloom ? 0.25f : 0.8f;
                if (!paid && shapeT >= need && S.Flock >= 5)
                {
                    paid = true; int i = (int)sh; Emit(EventKind.ShapeMade, x, y, Flock.ShapeQuality, i); Say(When.Shape, i);
                    if (shapeCool[i] <= 0)
                    {
                        shapeCool[i] = 9; chain = fx.Quick && chainT > 0 ? Math.Min(chain + 1, 3) : 0; chainT = 5.5f; double m = Beauty * 0.35 * (0.5 + 0.5 * Flock.ShapeQuality) * (1 + chain); GainMurmur(m * Slow, x, y, i);
                        if (fx.Charm) for (int k = 0; k < 3; k++) { var t = Spawn(ThingKind.Seeds, x + Rnd(-1, 1) * FR * 2.2f, Clamp(y + Rnd(-0.6f, 1) * FR * 1.6f, 1.5f, Act.Height - 4), 0.9f + FR * 0.28f); t.Variant = 2; t.Amount = t.Max = FoodValue * 0.55f * fx.SeedPay; t.VX = Rnd(-1, 1); t.VY = -0.25f; t.Life = 14; }
                        if (fx.ShapeBirds) Join(Math.Max(1, GroupSize * 0.25), x + FR, y + FR * 0.6f, BirdKind.Rose, true, "shape");
                        if (sh == FlockShape.Bloom && fx.BloomCall) { bloomCallT = 3f; }
                    }
                }
            }
            // dunlin: a sharp turn sends a small wave through
            if (fx.TurnWave && S.Flock > 60)
            {
                float hx = Flock.HeadingX, hy = Flock.HeadingY, d = hx * lastHX + hy * lastHY; turnAcc = turnAcc * (1 - Math.Min(1, dt * 1.6f)) + (speed01 > 0.3f ? (1 - Clamp(d, -1, 1)) : 0); lastHX = hx; lastHY = hy;
                if (turnCool <= 0 && turnAcc > 0.8f) { turnCool = 4.5f; turnAcc = 0; Flock.Startle(x - hx * FR, y - hy * FR, 0.45f); Emit(EventKind.BlackWave, x, y, 0.45); GainMurmur(Beauty * 0.3 * fx.WavePay * (Flock.Shape == FlockShape.Sheet ? 2 : 1) * Slow, x, y, (int)FlockShape.Sheet); }
            }
            // lapwings: circle anywhere and warm air rises
            circleCool -= dt; bool circling = Flock.SpiralWeight > 0.5f; circleT = circling ? circleT + dt : 0;
            if (fx.Circle && circleT > 0.9f && circleCool <= 0 && Near(ThingKind.Thermal, x, y, HalfW * 0.5f) == null) { circleCool = 11; var t = MakeThermal(x); t.Charge = 0.35f; }
            // the tumble: dive low, pull up, and midges burst out of the ground
            lowT = y < 3.2f + FR * 0.55f && Flock.MeanSpeed > vmax * 0.35f ? 0.9f : lowT - dt; tumbleCool -= dt;
            if (fx.Tumble && lowT > 0 && tumbleCool <= 0 && l.Active && handDY > 0.55f && handV > vmax * 0.5f) { tumbleCool = 5; lowT = 0; for (int k = -1; k <= 1; k++) { var t = MakeFood(ThingKind.Midges, x + k * (2 + FR * 1.1f) + Flock.HeadingX * FR, 1.6f + FR * 0.4f); t.VY = 2.2f; t.Variant = 3; } }
        }
        float circleT, circleCool, lowT, tumbleCool, bloomCallT;

        /// What one good moment of beauty is worth, in Murmur.
        double Beauty => (1.0 + 0.12 * Math.Pow(Math.Min(S.Flock, 10000), 0.6)) * beautyAct[(int)S.Act] * fx.Beauty;
        static readonly double[] beautyAct = { 1, 1.35, 1.7, 2.1, 2.5 };

        // ---- the last evening --------------------------------------------------------------------------------
        bool CanEnd => S.GoalsDone[4] && S.Flock >= 10000;
        public bool CanStartEnding => CanEnd && Phase == Phase.Roost && !S.EndingSeen;
        bool endLine;
        public void StartEnding()
        {
            if (!(CanEnd && (Phase == Phase.Roost || Phase == Phase.Credits))) return; ClearThings(); S.Flock = S.FlockEver = 10000; Flock.Settle = 0; Flock.Draw = true; Dusk01 = 0.55f; Dawn01 = 0; Tension = 0; SetPiece = false; qCount = 0; quiet = 0; endLine = false;
            Flock.SetBounds(-60, 0.6f, 260, 60); SetPhase(Phase.Ending); Emit(EventKind.EndingStarted); Say(When.Ending); Flock.SettleSeconds = 13;
        }
        void EndingTick(float dt, in LeadInput l)
        {
            if (phaseT < EndingSeconds) { Dusk01 = Lerp(0.3f, 0.86f, phaseT / EndingSeconds); Step(dt, l); return; }
            Flock.Draw = false; Flock.Settle = Clamp01((phaseT - EndingSeconds) / 1.5f); var home = new LeadInput { Active = true, X = 4, Y = 10 }; Step(dt, home);
            bool down = Flock.Landed >= Flock.Count * 0.985f && phaseT > EndingSeconds + 6; if (!endLine && (down || phaseT > EndingSeconds + 18)) { endLine = true; endT = phaseT; Emit(EventKind.EndingLanded); Say(When.EndingLanded); }
            if (endLine && phaseT > endT + 9) ToCredits();
        }
        float endT;
        void ToCredits() { if (Phase != Phase.Ending) return; if (!endLine) { endLine = true; Emit(EventKind.EndingLanded); Say(When.EndingLanded); } S.EndingSeen = true; Flock.Draw = false; Flock.Settle = 1; Flock.SettleSeconds = 9; SetPhase(Phase.Credits); Emit(EventKind.CreditsStarted); }
        /// After the credits: fly anywhere, for as long as you like. Everything is open, nothing is asked.
        public void StartEndless() { if (!S.EndingSeen || Phase != Phase.Credits && Phase != Phase.Roost && Phase != Phase.Title) return; S.Endless = true; Dawn01 = 0; Flock.Settle = 1; if (Phase == Phase.Title) Flock.Reset(Shown, 4, 9); SetPhase(Phase.Roost); RefreshGoal(); }
    }
}
