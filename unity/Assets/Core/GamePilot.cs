using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    public enum PilotSkill { Careful, Sloppy, Idle, Drift }

    /// Plays the game through the same front door as a person: a LeadInput every tick, and the tree's own buttons. Used by tests/bot and by the in-game autopilot.
    public sealed class Pilot
    {
        public readonly PilotSkill Skill; ulong rng; float t, think, tx, ty, hx, hy, act, wobble, manT; int man; bool have, willDance; int danceId = -1; float roostT; public int Bought, Migrated; public float RoostSeconds = 14;
        int targetId = -1; float targetT;
        public Pilot(PilotSkill s, ulong seed) { Skill = s; rng = seed * 7919 + 88172645463325252UL; }
        float R() { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (float)((rng >> 40) * (1.0 / 16777216.0)); }
        static float Dist(float ax, float ay, float bx, float by) { float x = ax - bx, y = ay - by; return (float)Math.Sqrt(x * x + y * y); }

        /// Take over from wherever the flock is now.
        public void Take(float x, float y) { have = true; hx = tx = x; hy = ty = y; think = 0; man = 0; targetId = -1; danceId = -1; }
        /// What the hand does this tick.
        public LeadInput Fly(Game g, float dt)
        {
            t += dt; if (Skill == PilotSkill.Idle) return default; var f = g.Flock; float cx = f.CenterX, cy = f.CenterY, fr = f.RadiusFor(f.Count), vmax = f.Tuning.MaxSpeed * (1 + 0.055f * Math.Max(0, fr - 1.2f)); if (!have) { have = true; hx = cx; hy = cy; }
            if (g.Phase == Phase.Ending) { float q = t * 1.1f; return new LeadInput { Active = true, X = cx * 0 + 40 + 26 * (float)Math.Sin(q), Y = 24 + 11 * (float)Math.Sin(2 * q) }; }
            bool careful = Skill == PilotSkill.Careful, drift = Skill == PilotSkill.Drift, gather = false; float hand = vmax * (careful ? 1.15f : drift ? 0.5f : 0.9f);
            // the falcon first
            var fal = g.Falcon; if (fal != null && fal.Variant == 0 && (fal.State == (int)FalconState.Windup || fal.State == (int)FalconState.Stoop))
            {
                if (danceId != fal.Id * 100 + g.S.FalconDances) { danceId = fal.Id * 100 + g.S.FalconDances; willDance = R() < (careful ? 0.85f : drift ? 0.2f : 0.45f); act = careful ? 0.8f + 0.12f * R() : 0.45f + 0.6f * R(); }
                if (willDance && (fal.State == (int)FalconState.Stoop || fal.Charge > act)) gather = true;
            }
            think -= dt; targetT += dt; if (think <= 0) { think = careful ? 0.35f : drift ? 1.5f : 1.1f; Choose(g, careful); }
            if (drift && !g.SetPiece && !gather && t % 17f < 6f) { hx += (cx - hx) * Math.Min(1, dt); hy += (cy - hy) * Math.Min(1, dt); return new LeadInput { Active = true, X = hx, Y = hy }; }   // nobody is in a hurry
            float px = tx, py = ty;
            switch (man)
            {
                case 1: { float w = 6.2832f / (careful ? 1.9f : drift ? 2.6f : 2.4f), r = Math.Max(1.4f, Math.Min(vmax / w * 0.85f, 1.2f + fr * 0.9f)); manT += dt; float a = manT * w; px = tx + r * (float)Math.Cos(a); py = ty + r * 0.8f * (float)Math.Sin(a); hand = vmax * (drift ? 1.3f : 2); break; }
                case 2: { manT += dt; float p = 1.7f, a = Math.Max(3f, vmax * p * 0.24f); px = tx + a * (float)Math.Sin(manT * 6.2832f / p); py = ty + a * 0.15f * (float)Math.Sin(manT * 6.2832f / p * 0.5f); hand = vmax * 2; break; }
                case 3: gather = true; break;
            }
            if (!careful) { wobble += dt; px += fr * 1.1f * (float)Math.Sin(wobble * 0.9f); py += fr * 0.9f * (float)Math.Sin(wobble * 1.3f + 1); }
            // a hand has a speed, and never runs far ahead of the flock
            float dx = px - hx, dy = py - hy, d = (float)Math.Sqrt(dx * dx + dy * dy), m = hand * dt; if (d > m) { hx += dx / d * m; hy += dy / d * m; } else { hx = px; hy = py; } float ld = Dist(hx, hy, cx, cy), lim = 5 + fr * 2.2f + vmax * 0.6f; if (ld > lim) { hx = cx + (hx - cx) * lim / ld; hy = cy + (hy - cy) * lim / ld; }
            return new LeadInput { Active = true, X = hx, Y = hy, Gather = gather };
        }

        void Go(float x, float y, int m = 0) { if (m != man) manT = 0; tx = x; ty = y; man = m; }
        void Choose(Game g, bool careful)
        {
            var f = g.Flock; float cx = f.CenterX, cy = f.CenterY, fr = f.RadiusFor(f.Count), w = g.ViewHint; var s = g.S;
            // what this act is about
            if (careful || R() < 0.75f) switch (s.Act)
            {
                case ActId.Town:
                    if (!s.GoalsDone[1] && s.Flock >= (s.Flags.ContainsKey("town.lamps") ? 600 : Content.TownLampFlock))
                    {
                        if (g.SetPiece && g.Train != null) { Thing best = null; float bd = 1e9f; foreach (var a in g.Things) if (a.Kind == ThingKind.Arch && a.Variant >= 1 && a.X < g.Train.X + 3 && a.T0 <= 0) { float d = Math.Abs(a.X - cx); if (d < bd) { bd = d; best = a; } } if (best != null) { float dir = best.X > cx ? 1 : -1; Go(best.X + dir * (14 + fr), best.Y); return; } Go(112, 7); return; }
                        if (s.Flags.ContainsKey("town.lamps")) { if (g.EveningT > 10) { Go(108, 7); return; } } else if (Lamp(g, 0)) return;
                    }
                    break;
                case ActId.Coast: if (!s.GoalsDone[2] && g.Storm != null && g.Storm.State == 1) { Go(Math.Min(g.Storm.X - 8 - fr, 180), 12 + fr * 0.3f, 2); return; } break;
                case ActId.City: if (!s.GoalsDone[3]) { int d = 0; while (d < 4 && g.DistrictDark(d)) d++; if (s.Flock >= Content.DistrictFlock[d] * 0.86 && Lamp(g, d)) return; } break;
                case ActId.Crossing:
                    if (!s.GoalsDone[4])
                    {
                        int leg = g.ShipsRested; if (leg >= 5) { if (s.Flock >= Content.LandfallFlock) { Go(cx + 40, 16); return; } break; }
                        Thing star = null; int lit = 0; foreach (var a in g.Things) if (a.Kind == ThingKind.Star && a.Variant / 3 == leg) { if (a.State == 1) lit++; else if (star == null || a.Variant < star.Variant) star = a; }
                        if (star != null && s.Flock >= Content.StarFlock(star.Variant)) { Go(star.X, star.Y, Math.Abs(star.X - cx) < 8 + fr && Math.Abs(star.Y - cy) < 8 + fr ? 1 : 0); return; }
                        if (lit == 3) { var sh = Content.Ships[leg]; bool there = Math.Abs(sh.X - cx) < 7 + fr * 0.5f; Go(sh.X, sh.Y + 5 + fr * 0.4f, there ? 3 : 0); return; }
                    }
                    break;
            }
            // otherwise whatever is best nearby
            Thing pick = null; float bestV = -1e9f;
            foreach (var a in g.Things)
            {
                if (!a.Alive || a.State == 2) continue; float v; switch (a.Kind)
                {
                    case ThingKind.Straggler: v = 3f; break; case ThingKind.Midges: case ThingKind.Seeds: v = a.Variant == 1 ? 3f : 1.5f; break; case ThingKind.Berries: v = a.Variant == 1 ? -1 : 2.2f; break; case ThingKind.Thermal: v = a.State == 1 ? 0.5f : 2.6f; break; case ThingKind.Rival: v = 4.5f; break; case ThingKind.Glimmer: v = 4f; break; case ThingKind.Arch: v = a.T0 > 0 ? -1 : 1.9f; break; case ThingKind.Bell: v = a.T0 > 0 ? -1 : 1.4f; break; case ThingKind.Gust: v = 1.2f; break; default: v = -1; break;
                }
                if (v < 0) continue; if (!careful) v *= 0.4f + 0.9f * R(); float d = Dist(a.X, a.Y, cx, cy) / w; v = v / (0.35f + d) + (a.Id == targetId ? 1.2f : 0); if (a.Id == targetId && targetT > 7) v -= 6; if (v > bestV) { bestV = v; pick = a; }
            }
            if (pick == null) { Go(cx < g.Act.Width * 0.5f ? cx + 30 : cx - 30, w * 0.35f); return; }
            if (pick.Id != targetId) { targetId = pick.Id; targetT = 0; } bool at = Dist(pick.X, pick.Y, cx, cy) < pick.R + fr + 3;
            switch (pick.Kind)
            {
                case ThingKind.Thermal: if (Math.Abs(pick.X - cx) < pick.R + fr * 0.6f && (careful || R() < 0.6f)) Go(pick.X, Math.Max(4, w * 0.3f), 1); else Go(pick.X, Math.Max(4, w * 0.3f)); break;
                case ThingKind.Arch: { float dir = pick.X > cx ? 1 : -1; Go(pick.X + dir * (10 + fr), pick.Y); break; }
                case ThingKind.Rival: { int sh = pick.Variant; if (at && (careful || R() < 0.3f)) Go(pick.X, pick.Y, sh == (int)FlockShape.Ball ? 3 : sh == (int)FlockShape.Spiral ? 1 : sh == (int)FlockShape.Sheet ? 2 : 0); else Go(pick.X, pick.Y); if (at && sh == (int)FlockShape.Ribbon) Go(pick.X + (pick.VX > 0 ? 25 : -25), pick.Y); break; }
                default: Go(pick.X, pick.Y); break;
            }
        }
        bool Lamp(Game g, int district)
        {
            var f = g.Flock; Thing best = null; float bd = 1e9f; foreach (var a in g.Things) if (a.Kind == ThingKind.Lamp && a.State != 2 && Content.Lamps[(int)g.S.Act][a.Variant].District == district) { float d = Dist(a.X, a.Y, f.CenterX, f.CenterY); if (d < bd) { bd = d; best = a; } }
            if (best == null) return false; Go(best.X, best.Y, bd < 6 + best.R ? 1 : 0); return true;
        }

        // ---- at the tree ---------------------------------------------------------------------------------------
        static readonly string[][] lead = { new[] { "lapwing.1", "goldfinch.1", "swallow.1", "swift.1" }, new[] { "waxwing.1", "jackdaw.1", "swallow.1", "swift.1" }, new[] { "dunlin.1", "gull.1", "waxwing.1", "goldfinch.1" }, new[] { "jackdaw.1", "rose.1", "white.1", "waxwing.1" }, new[] { "goose.1", "white.1", "rose.1", "waxwing.1" } };
        /// One visit to the tree, a little at a time. True when it is time to fly.
        public bool Shop(Game g, float dt)
        {
            roostT += dt; if (roostT < 2) return false;   // the idle player still presses the buttons at the tree, and nothing else
            if (g.CanMigrate) { var o = g.MigrationLeaders; g.Migrate(o[(int)(R() * 0.999f * o.Length)]); Migrated++; roostT = 0; return false; }
            UpgradeDef best = null; double bv = 1e99; foreach (var u in Content.Upgrades) { if (!g.CanBuy(u)) continue; if (u.Either != null) { bool other = false; foreach (var o in Content.Upgrades) if (o != u && o.Either == u.Either && g.Level(o.Id) > 0) other = true; if (other) continue; } double v = g.CostOf(u) * (Skill == PilotSkill.Sloppy ? 0.4 + 1.8 * R() : 1); if (v < bv) { bv = v; best = u; } }
            if (best != null && roostT > 2.5f) { if (g.Buy(best.Id)) Bought++; roostT = Math.Max(1f, roostT - 1.8f); shopN++; if (shopN < 24) return false; }
            if (roostT < RoostSeconds * 0.5f && shopN < 24) return false;
            if (Skill == PilotSkill.Careful || Skill == PilotSkill.Sloppy && R() < 0.4f) { var want = lead[(int)g.S.Act]; int slots = g.LeaderSlots; int n = 0; foreach (var id in want) if (n < slots && g.Level(id) > 0) n++; if (n > 0) { while (g.S.Leaders.Count > slots - n && g.S.Leaders.Count > 0) g.SetLeading(g.S.Leaders[0], false); foreach (var id in want) if (g.S.Leaders.Count < slots) g.SetLeading(id, true); } }
            roostT = 0; shopN = 0; have = false; return true;
        }
        int shopN;
    }
}
