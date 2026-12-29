using System;
namespace Starlings.Core
{
    // The fixed things of each act (gaps, lamps, stars, ships) and the one great thing to do there.
    public sealed partial class Game
    {
        static readonly string[] districtKeys = { "city.0", "city.1", "city.2", "city.3", "city.4" };
        int lampsOut, lampsAll, trainArches; float setT, trainT, stormT; Thing train, storm; bool companion, gift; readonly int[] dOut = new int[5], dAll = new int[5]; readonly bool[] archSeen = new bool[16];
        public int ShipsRested => Math.Max(0, Math.Min(5, Flag("x.ship")));
        int StarMask => Flag("x.stars");
        public int StarsLit { get { int n = 0, m = StarMask; for (int i = 0; i < 15; i++) if ((m >> i & 1) != 0) n++; return n; } }
        public bool DistrictDark(int i) => i >= 0 && i < 5 && Flag(districtKeys[i]) > 0;
        public int DistrictsDark { get { int n = 0; for (int i = 0; i < 5; i++) if (Flag(districtKeys[i]) > 0) n++; return n; } }
        /// The storm in the Coast, or null. Storm.X is the front.
        public Thing Storm => storm;
        public Thing Train => train;
        bool Done(ActId a) => S.GoalsDone[(int)a];

        // Where the wonder has got to, in one short line.
        public string GoalLine { get; private set; } = "";
        void RefreshGoal()
        {
            int a = (int)S.Act; string g; float p; double f = S.Flock; int need = Content.GoalFlock[a];
            if (S.GoalsDone[a]) { g = "Done. Fly for the joy of it."; p = 1; }
            else switch (a)
            {
                case 0: g = f < need ? "Gather 120 birds" : "One perfect black wave with the falcon"; p = f < need ? 0.8f * (float)(f / need) : 0.85f; break;
                case 1: if (Flag("town.lamps") == 0) { bool ready = f >= Content.TownLampFlock; g = ready ? "Out-shine the high street: all six lamps in one evening" : "Gather 350 birds"; p = ready ? 0.25f + 0.25f * lampsOut / Math.Max(1, lampsAll) : 0.25f * (float)(f / Content.TownLampFlock); } else if (f < need) { g = "Gather 600 birds for the last train"; p = 0.5f + 0.25f * (float)(f / need); } else { g = train != null ? "Follow the train: thread the viaduct" : "The last train is coming. Wait by the viaduct"; p = 0.75f + 0.08f * trainArches; } break;
                case 2: { bool on = storm != null && storm.State == 1; g = f < Content.StormFlock ? "Gather 900 birds, then face the storm" : on ? "Meet the storm as a sheet, and hold" : f < need ? "It gave a little. With 2,200 of you it would turn" : "The front is coming in"; p = f < Content.StormFlock ? 0.2f * (float)(f / Content.StormFlock) : 0.2f + 0.8f * (storm != null ? storm.Charge : S.GoalProgress[2]); break; }
                case 3: { int d = DistrictsDark; int nd = 0; while (nd < 4 && Flag(districtKeys[nd]) > 0) nd++; g = f < Content.DistrictFlock[nd] * 0.85 ? cityWait[nd] : cityGo[nd]; p = d * 0.2f; int all = Math.Max(1, dAll[nd]); if (d < 5) p += 0.19f * dOut[nd] / all; break; }
                default: { int sh = ShipsRested, st = StarsLit; int leg = Math.Min(4, sh); int lit = LegLit(leg); g = sh >= 5 ? (f < Content.LandfallFlock ? "Land is close. Gather 9,000 first" : "Keep going") : lit < 3 ? f < Content.StarFlock(NextStar(leg)) * 0.97 ? "This star needs more of you" : "Light the three stars ahead" : "Rest on the next ship"; p = Math.Min(0.97f, st * 0.045f + sh * 0.06f); break; }
            }
            GoalLine = g; Goal01 = p; if (p > S.GoalProgress[a] + 0.004f && a != 2) { S.GoalProgress[a] = p; if (Phase == Phase.Evening) Emit(EventKind.GoalProgress, Flock.CenterX, Flock.CenterY, p, a); }
        }
        static readonly string[] cityWait = { "The Wharf needs 1,000 of you", "The Market needs 2,000 of you", "The Offices need 3,200 of you", "The Theatre needs 4,600 of you", "The Sign needs 6,000 of you" };
        static readonly string[] cityGo = { "Put out the Wharf", "Put out the Market", "Put out the Offices", "Put out the Theatre", "Put out the Sign" };
        int NextStar(int leg) { int m = StarMask; for (int i = leg * 3; i < leg * 3 + 3; i++) if ((m >> i & 1) == 0) return i; return leg * 3 + 2; }
        int LegLit(int leg) { int m = StarMask, n = 0; for (int i = leg * 3; i < leg * 3 + 3; i++) if ((m >> i & 1) != 0) n++; return n; }

        void GoalDone()
        {
            int a = (int)S.Act; if (S.GoalsDone[a]) return; S.GoalsDone[a] = true; S.GoalProgress[a] = 1; Goal01 = 1; goalThisEvening = true; SetPiece = false; Emit(EventKind.GoalProgress, Flock.CenterX, Flock.CenterY, 1, a); Emit(EventKind.GoalDone, Flock.CenterX, Flock.CenterY, 1, a); Say(When.GoalDone);
            if (a < 4 && S.ActsOpen < a + 2) { S.ActsOpen = a + 2; Emit(EventKind.ActOpened, 0, 0, 0, a + 1); Say(When.ActOpened, 0, a + 1); }
            EveningLength = Math.Max(EveningT + 12, Math.Min(EveningLength, EveningT + 22)); GainMurmur(Beauty * 6, Flock.CenterX, Flock.CenterY, 104); GainSeed(FoodValue * 15 * fx.Food); RefreshGoal();
        }

        void PlaceStage()
        {
            int a = (int)S.Act; var ar = Content.Arches[a]; for (int i = 0; i < ar.Length; i++) { var t = Spawn(ThingKind.Arch, ar[i].X, ar[i].Y, ar[i].Hw); t.R2 = ar[i].Hh; t.Variant = i; t.Amount = 0; }
            var ls = Content.Lamps[a]; lampsAll = ls.Length; lampsOut = 0; for (int i = 0; i < 5; i++) dOut[i] = dAll[i] = 0;
            for (int i = 0; i < ls.Length; i++) { var t = Spawn(ThingKind.Lamp, ls[i].X, ls[i].Y, ls[i].R); t.Z = ls[i].Z; t.Variant = i; int d = ls[i].District; dAll[d]++; if (a == 3 && Flag(districtKeys[d]) > 0 && !S.Endless) { t.State = 2; t.Amount = 0; dOut[d]++; lampsOut++; } }
            var bells = bellX[a]; for (int i = 0; i < bells.Length; i += 2) { var t = Spawn(ThingKind.Bell, bells[i], bells[i + 1], 2.4f); t.Variant = a; }
            if (a == 4)
            {
                int m = StarMask; for (int i = 0; i < 15; i++) { var t = Spawn(ThingKind.Star, Content.StarX[i], Content.StarY[i], 4.5f); t.Variant = i; if ((m >> i & 1) != 0) { t.State = 1; t.Charge = 1; } }
                for (int i = 0; i < 5; i++) { var t = Spawn(ThingKind.Ship, Content.Ships[i].X, Content.Ships[i].Y, Content.Ships[i].R); t.R2 = 7; t.Variant = i; if (i < ShipsRested) { t.State = 1; t.Charge = 1; } }
            }
        }
        static readonly float[][] bellX = { new[] { 150f, 9f }, new[] { 168f, 17f }, new[] { 62f, 3f }, new[] { 142f, 30f }, new[] { 402f, 3f } };

        void ResetWonder()
        {
            trainArches = 0; train = null; storm = null; trainT = 16; stormT = 0; companion = false; gift = false; Array.Clear(archSeen, 0, archSeen.Length); archChainN = 0; archChainT = -99;
            if (S.Act == ActId.Coast) { storm = Spawn(ThingKind.Storm, Act.Width * 0.93f, 16, 40); storm.R2 = 22; storm.Charge = S.GoalsDone[2] ? 0 : S.GoalProgress[2]; storm.Amount = 1; }
        }
        void LeaveWonder() { if (storm != null && !S.GoalsDone[2]) S.GoalProgress[2] = storm.T1 > 0 ? storm.Charge : storm.Charge * 0.85f; companion = false; train = null; storm = null; }

        void WonderTick(float dt)
        {
            int a = (int)S.Act; switch (a) { case 1: TownTick(dt); break; case 2: CoastTick(dt); break; case 4: CrossingTick(dt); break; }
            if (a == 0 && S.Flock >= 120 && !S.GoalsDone[0]) Say(When.GoalStep, 0); goalT -= dt; if (goalT <= 0) { goalT = 0.5f; RefreshGoal(); }
        }
        float goalT;
        void WonderWave() { if (S.Act == ActId.Marsh && !S.GoalsDone[0] && S.Flock >= 120) GoalDone(); }

        // ---- lamps: the Town and the City -----------------------------------------------------------------------
        void LampTick(Thing t, float dt, int n)
        {
            if (t.State == 2) { if (t.Life < 0 && S.Endless) { t.T0 += dt; if (t.T0 > 60) { t.State = 0; t.Amount = 0.05f; t.T0 = 0; } } return; }
            int a = (int)S.Act; var spot = Content.Lamps[a][t.Variant]; float reach = t.R + FR * 0.35f; bool close = Dist(t.X, t.Y, Flock.CenterX, Flock.CenterY) < reach + FR * 3.2f; float share = close ? Flock.CountInside(t.X, t.Y, reach) / (float)n : 0; double here = share * S.Flock;
            double want = a == 3 ? Content.DistrictFlock[spot.District] * 0.95 : a == 1 ? 210 : 3000; want *= fx.LampNeed; float form = Flock.Shape == FlockShape.Bloom ? 2.6f : Flock.Shape == FlockShape.Spiral ? 1.7f : 1f; double rate = here * form * fx.LampPow / want - 0.07;
            bool enough = a != 3 || S.Flock >= Content.DistrictFlock[spot.District] * 0.85 * fx.LampNeed; float before = t.Amount;
            if (rate > 0) t.Amount = Math.Max(enough ? 0 : 0.35f, t.Amount - (float)Math.Min(rate, 1.6) * dt); else t.Amount = Math.Min(1, t.Amount + dt * 0.05f); t.Charge = 1 - t.Amount; t.State = rate > 0 ? 1 : 0; if (t.State == 1 && t.Amount < 0.9f) Say(When.Lamp, S.LampsOut);
            if (fx.Steal && t.Amount < before) GainSeed((before - t.Amount) * FoodValue * 3 * fx.Food); if (t.Amount > 0.001f) return;
            t.Amount = 0; t.State = 2; t.Charge = 1; S.LampsOut++; lampsOut++; Emit(EventKind.LampOut, t.X, t.Y, 1, t.Id); GainMurmur(Beauty * 0.4 * Slow, t.X, t.Y, (int)FlockShape.Bloom);
            if (fx.Wake || a == 3) { var s = MakeStraggler(t.X, t.Y, GroupSize * (fx.Wake ? 0.8 : 0.35)); s.T0 = 1; }
            if (a == 1) { HighStreet(); RefreshGoal(); return; }
            if (a != 3) return; int d = spot.District; dOut[d]++; if (dOut[d] >= dAll[d] && Flag(districtKeys[d]) == 0) { S.Flags[districtKeys[d]] = 1; Emit(EventKind.GoalProgress, t.X, t.Y, DistrictsDark * 0.2, 3); Say(When.District, d); Join(Math.Max(20, GroupSize * 4), t.X, t.Y + 4, BirdKind.Starling); GainMurmur(Beauty * 3, t.X, t.Y, 104); if (DistrictsDark >= 5) GoalDone(); }
            RefreshGoal();
        }

        // all six out, by enough of you to mean it: whichever comes last, the sixth lamp or the 350th bird
        void HighStreet() { if (lampsAll == 0 || lampsOut < lampsAll || Flag("town.lamps") != 0 || S.Flock < Content.TownLampFlock) return; S.Flags["town.lamps"] = 1; Emit(EventKind.GoalProgress, Flock.CenterX, Flock.CenterY, 0.75, 1); trainT = Math.Min(trainT, 5); EveningLength = Math.Max(EveningLength, EveningT + 45); }
        // ---- the last train --------------------------------------------------------------------------------------
        void TownTick(float dt)
        {
            HighStreet(); if (!S.GoalsDone[1] && S.Flock >= Content.TownLampFlock) Say(When.GoalStep, 0); bool live = !S.GoalsDone[1] && Flag("town.lamps") > 0 && S.Flock >= 600;
            if (train == null) { trainT -= dt; if (trainT > 0 || (!live && EveningLength - EveningT < 25)) return; train = Spawn(ThingKind.Train, 62, 14.2f, 11); train.R2 = 1.5f; train.VX = live ? 6.2f : 11; trainArches = 0; Array.Clear(archSeen, 0, archSeen.Length); if (live) { Say(When.GoalStep, 1); SetPiece = true; setT = 34; holdUntil = EveningT + 40; EveningLength = Math.Max(EveningLength, EveningT + 34); } trainT = live ? 14 : 70; return; }
            train.X += train.VX * dt; if (SetPiece) { setT -= dt; if (setT <= 0) SetPiece = false; } if (train.X > Act.Width + 25 && !SetPiece) { train.Alive = false; train = null; trainArches = 0; }
        }
        void ArchThreaded(Thing t, float share)
        {
            if (S.Act != ActId.Town || train == null || !SetPiece || S.GoalsDone[1] || Content.Arches[1][t.Variant].Tag != "viaduct" || share < 0.45f || archSeen[t.Variant] || train.X < t.X - 6) return;
            archSeen[t.Variant] = true; trainArches++; RefreshGoal(); if (trainArches >= 3) GoalDone();
        }

        // ---- the front --------------------------------------------------------------------------------------------
        void CoastTick(float dt)
        {
            var s = storm; if (s == null) return; s.Age += 0; bool live = !S.GoalsDone[2] && S.Flock >= Content.StormFlock; float most = (float)Math.Min(1, S.Flock / Content.GoalFlock[2]); float rest = Act.Width * 0.93f; float cx = Flock.CenterX;
            if (s.State == 2) { s.X += dt * 7; return; } if (!live) { s.X = rest - 14 * Clamp01(EveningT / EveningLength) + 2 * Sin(EveningT * 0.3f); return; }
            if (s.State == 0 && s.T1 == 0 && EveningT > (most >= 1 ? 14 : EveningLength * 0.4f) && (most >= 1 || s.Charge < most - 0.03f)) { s.State = 1; SetPiece = true; holdUntil = EveningT + (most >= 1 ? 150 : 45); EveningLength = Math.Max(EveningLength, EveningT + (most >= 1 ? 80 : 45)); Say(When.Storm, 0); } if (s.State != 1) { s.X += (rest - s.X) * Math.Min(1, dt * 0.2f); return; }
            float gap = s.X - cx, near = 14 + FR * 1.6f; bool meet = gap < near + 12 && gap > -20; float q = Flock.Shape == FlockShape.Sheet ? 0.45f + 0.55f * Flock.ShapeQuality : Math.Max(0, Flock.SheetWeight - 0.25f) * 0.5f;
            if (meet && q > 0.05f) { s.Charge = Math.Min(1, s.Charge + dt * q * fx.StormPow * (float)Math.Min(1.4, Math.Sqrt(S.Flock / 2200)) / 30f); s.X += dt * 1.1f; s.T0 += dt; if (s.T0 > 5) { s.T0 = 0; GainMurmur(Beauty * 0.6, cx, Flock.CenterY, (int)FlockShape.Sheet); } if (s.Charge > 0.3f) Say(When.Storm, 1); if (s.Charge > 0.7f) Say(When.Storm, 2); }
            else { s.X -= dt * 1.5f; s.Charge = Math.Max(0, s.Charge - dt * 0.004f); } s.X = Clamp(s.X, 78, rest); if (gap < near && !fx.Vee && !fx.Unblown) Flock.Push(cx, Flock.CenterY, FR * 4, FR * 4, fx.Ride ? -2 : -5, 0); setT += dt; if (setT > 2) { setT = 0; S.GoalProgress[2] = s.Charge * 0.85f; Emit(EventKind.GoalProgress, s.X, 16, 0.2 + 0.8 * s.Charge, 2); }
            if (most < 1 && s.Charge >= most) { s.Charge = most; s.State = 0; s.T1 = 1; SetPiece = false; Say(When.Storm, 3); GainMurmur(Beauty * 3, cx, Flock.CenterY, (int)FlockShape.Sheet); Emit(EventKind.GoalProgress, s.X, 16, 0.2 + 0.8 * most, 2); Flock.Startle(cx, Flock.CenterY, 0.6f); RefreshGoal(); return; }
            if (s.Charge >= 1) { s.State = 2; Emit(EventKind.StormTurned, s.X, 16, 1); Flock.Startle(cx, Flock.CenterY, 1); GoalDone(); }
        }

        // ---- the crossing ------------------------------------------------------------------------------------------
        float CrossingStart() { int k = S.GoalsDone[4] ? 0 : ShipsRested; if (k >= 5 && S.Flock < Content.LandfallFlock) k = S.Evenings % 4; return k == 0 ? StartX : Content.Ships[k - 1].X + 6; }
        float LegEnd(int leg) => leg >= 5 ? S.Flock < Content.LandfallFlock ? Content.Ships[4].X + 20 : Act.Width - 4 : Content.Ships[leg].X + 26;
        void LimitLead(ref LeadInput l) { if (S.Act == ActId.Crossing && l.Active && !S.GoalsDone[4]) l.X = Math.Min(l.X, LegEnd(ShipsRested)); }
        void CrossingTick(float dt)
        {
            if (S.GoalsDone[4]) return; int leg = ShipsRested; float cx = Flock.CenterX, cy = Flock.CenterY; int lit = leg < 5 ? LegLit(leg) : 3; float wind = leg >= 5 ? 0 : 1 - lit / 3f; if (fx.Vee || fx.Unblown) wind = 0; else if (fx.StormPow > 1) wind *= 0.6f; if (wind > 0) Flock.Push(cx, cy, FR * 5, FR * 5, -wind * (4 + vmax * 0.22f), 0); HeadWind = wind;
            if (leg < 5) return; if (S.Flock < Content.LandfallFlock) { if (cx > Content.Ships[4].X - 30) Say(When.Leg, 8); return; } if (!companion) { companion = true; Say(When.Leg, 5); if (fal != null) fal.Alive = false; fal = Spawn(ThingKind.Falcon, cx - HalfW * 1.1f, cy + ViewHint * 0.2f, 1.8f); fal.Variant = 1; fal.State = (int)FalconState.Circling; fal.T0 = 1e6f; falLeft = 0; companionT = 0; Emit(EventKind.FalconAppears, fal.X, fal.Y, 0, 1); EveningLength = Math.Max(EveningLength, EveningT + 90); }
            companionT += dt; if (fal != null) { fal.T0 = 1e6f; fal.State = (int)FalconState.Circling; }
            if (Dawn01 > 0.12f) Say(When.Leg, 6); if (!gift && Dawn01 > 0.3f && companionT > 6) { gift = true; Say(When.Leg, 7); Emit(EventKind.FalconMiss, cx, cy, 1, 3); Emit(EventKind.BlackWave, cx, cy, 1); Flock.Startle(cx, cy, 1); GainMurmur(Beauty * 5, cx, cy, 103); }
            if (cx < Content.Landfall - FR) return;
            double last = 10000 - S.Flock; if (last > 0) Join(last, Content.Landfall + 14, 5, BirdKind.Starling, false); S.Flock = S.FlockEver = 10000; GoalDone();
        }
        public float HeadWind { get; private set; } float companionT;

        void StarTick(Thing t, float dt, float cx, float cy, int n)
        {
            if (t.State == 1) return; int i = t.Variant; if (i / 3 > ShipsRested) return; float reach = t.R + FR * 0.9f; if (Dist(t.X, t.Y, cx, cy) > reach + FR * 3) { t.Charge = Math.Max(0, t.Charge - dt * 0.05f); return; }
            float share = Flock.CountInside(t.X, t.Y, reach) / (float)n; if (share < 0.15f) return; bool shape = Flock.Shape == FlockShape.Spiral || Flock.Shape == FlockShape.Bloom; bool enough = S.Flock >= Content.StarFlock(i); t.Charge += dt * share * (shape ? 0.55f : 0.2f) * fx.StarPow; if (!enough) { t.Charge = Math.Min(t.Charge, 0.62f); return; }
            if (t.Charge < 1) return; t.Charge = 1; t.State = 1; S.Flags["x.stars"] = StarMask | 1 << i; Emit(EventKind.StarLit, t.X, t.Y, 1, i); GainMurmur(Beauty * 1.2, t.X, t.Y, 105); Say(When.Star, StarsLit - 1); RefreshGoal();
        }
        void ShipTick(Thing t, float dt, float cx, float cy, int n)
        {
            t.Y = Content.Ships[t.Variant].Y + 0.35f * Sin(t.Age * 0.7f + t.Variant); int i = t.Variant;
            if (t.State == 1) { if (fx.ShipPow > 1 && t.T1 == 0 && Math.Abs(t.X - cx) < t.R + FR) { t.T1 = 1; for (int k = 0; k < 2; k++) { var s = MakeStraggler(t.X + k * 3, t.Y + 5, GroupSize * 1.6); s.T0 = 1; } } return; }   // an old friend, once an evening
            if (i != ShipsRested || LegLit(i) < 3) return; float share = Flock.ShareInBox(t.X - t.R - FR, 0, t.X + t.R + FR, t.Y + t.R2 + FR);
            if (share < 0.25f || speed01 > 0.6f) { t.Charge = Math.Max(0, t.Charge - dt * 0.1f); return; } t.Charge += dt * fx.ShipPow * (Flock.Shape == FlockShape.Ball || speed01 < 0.25f ? 0.4f : 0.16f); if (t.Charge < 1) return;
            t.Charge = 1; t.State = 1; t.T1 = 1; S.Flags["x.ship"] = i + 1; Emit(EventKind.ShipRest, t.X, t.Y, i + 1, i); Say(When.Ship, i); GainMurmur(Beauty * 3, t.X, t.Y, 105); for (int k = 0; k < (fx.ShipPow > 1 ? 3 : 1); k++) { var s = MakeStraggler(t.X + k * 3, t.Y + 5, GroupSize * 1.6); s.T0 = 1; } EveningLength = Math.Max(EveningLength, EveningT + 75); RefreshGoal();
        }
    }
}
