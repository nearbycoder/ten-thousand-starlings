using System;
namespace Starlings.Core
{
    // Him. Away, Circling, Windup (he hangs still and points), Stoop (a straight line), Pass, Climb. He always misses.
    public sealed partial class Game
    {
        Thing fal; float falT, falTension, falLen, minD, minX, minY, lockCX, lockCY, dodge, gatherT, falSpeed; int falLeft, falVisits; bool counted, ballAt, dashAt;
        const float WindupSeconds = 1.6f;
        bool FalconBusy => fal != null && (fal.State == (int)FalconState.Windup || fal.State == (int)FalconState.Stoop);
        /// Whichever falcon is in the sky, or null.
        public Thing Falcon => fal;

        void ResetFalcon()
        {
            fal = null; falTension = 0; gatherT = 0; falVisits = 0; falT = S.Evenings == 0 ? 32 : S.Evenings == 1 ? 20 : fx.FalconHome ? 6 : Rnd(16, 26);
        }
        void MakeFalcon()
        {
            float side = Flock.HeadingX > 0 ? 1 : -1; fal = Spawn(ThingKind.Falcon, Flock.CenterX + side * HalfW * 1.15f, Math.Min(Act.Height + 4, Flock.CenterY + ViewHint * 0.42f), 0.9f + ViewHint * 0.02f); fal.State = (int)FalconState.Circling; fal.T0 = S.Evenings <= 1 ? 6f : 4f; fal.T1 = side > 0 ? 0.4f : 2.7f; falVisits++;
            falLeft = S.Evenings <= 1 ? 0 : (S.Evenings == 2 ? 2 : 2 + (falVisits > 1 ? 1 : 0)) + fx.StoopPlus; Emit(EventKind.FalconAppears, fal.X, fal.Y); Say(When.FalconSeen);
        }

        void FalconTick(float dt, in LeadInput l)
        {
            gatherT = l.Active && l.Gather ? gatherT + dt : 0; float cx = Flock.CenterX, cy = Flock.CenterY;
            if (fal == null)
            {
                falTension = 0; if (companion) return; falT -= dt; if (falT > 0 || EveningLength - EveningT < 14 && !SetPiece || S.Flock < 2 || EveningT < 4) return; MakeFalcon(); return;
            }
            var f = fal; if (!f.Alive) { fal = null; return; } float r = FR * 1.15f + 0.6f, px = f.X, py = f.Y; f.T0 -= dt;
            switch ((FalconState)f.State)
            {
                case FalconState.Circling:
                {
                    falTension = 0.3f; f.T1 += dt * 0.9f; float tx = cx + Cos(f.T1) * HalfW * 0.6f, ty = Math.Min(Act.Height + 2, Math.Max(cy + ViewHint * 0.24f + Sin(f.T1 * 1.7f) * ViewHint * 0.05f, ViewHint * 0.5f)); Glide(f, tx, ty, dt, 1.7f);
                    if (f.T0 > 0) break; if (falLeft <= 0) { Leave(f); break; } f.State = (int)FalconState.Windup; f.T0 = falLen = WindupSeconds + fx.WindupPlus; f.Charge = 0; Emit(EventKind.FalconWindup, f.X, f.Y); Say(When.FalconWindup); break;
                }
                case FalconState.Windup:
                {
                    f.Charge = Clamp01(1 - f.T0 / falLen); falTension = 0.45f + 0.5f * f.Charge; float side = f.X > cx ? 1 : -1; Glide(f, cx + side * HalfW * 0.5f, Math.Min(Act.Height + 2, cy + ViewHint * 0.3f), dt, f.T0 > 0.5f ? 1.1f : 0.2f);
                    if (f.T0 > 0.28f) { float ax = cx + Flock.HeadingX * Flock.MeanSpeed * 0.18f - f.X, ay = cy + Flock.HeadingY * Flock.MeanSpeed * 0.18f - f.Y, al = Sqrt(ax * ax + ay * ay) + 0.01f; f.VX = ax / al; f.VY = ay / al; }
                    if (f.T0 > 0) break; f.State = (int)FalconState.Stoop; lockCX = cx; lockCY = cy; dodge = 0; counted = false; minD = 1e9f; ballAt = dashAt = false; falSpeed = 15f + ViewHint * 0.85f; f.T0 = 2.2f; falTension = 1; Emit(EventKind.FalconStoop, f.X, f.Y, 0, 0); break;
                }
                case FalconState.Stoop:
                {
                    falTension = 1; float s = falSpeed * dt; f.X += f.VX * s; f.Y += f.VY * s; if (f.Y < 1.2f) { f.Y = 1.2f; f.VY = Math.Abs(f.VY) * 0.5f; }
                    // how far he passes from the middle, and how far the middle has moved off his line since he committed
                    float qx = cx - px, qy = cy - py, along = Clamp(qx * f.VX + qy * f.VY, 0, s), hx = px + f.VX * along, hy = py + f.VY * along, d = Dist(hx, hy, cx, cy); if (d < minD) { minD = d; minX = hx; minY = hy; }
                    float mx = cx - lockCX, my = cy - lockCY; dodge = Math.Max(dodge, Math.Abs(mx * f.VY - my * f.VX)); if (gatherT > 0 || Flock.Shape == FlockShape.Ball) ballAt = true; if (dashT > 0) dashAt = true;
                    bool past = (cx - f.X) * f.VX + (cy - f.Y) * f.VY < 0; if (!counted && (past || f.T0 <= 0.3f)) Miss(f, cx, cy, r); if (ballAt && !counted) { f.X += -f.VY * dt * 3; f.Y += f.VX * dt * 3; }
                    if (counted) { f.State = (int)FalconState.Pass; f.T0 = 0.55f; } break;
                }
                case FalconState.Pass:
                    falTension = 0.7f; f.X += f.VX * falSpeed * dt; f.Y += f.VY * falSpeed * dt; f.VY += dt * 2.6f; if (f.Y < 1.2f) { f.Y = 1.2f; f.VY = Math.Max(f.VY, 0.15f); } if (f.T0 <= 0) { f.State = (int)FalconState.Climb; f.T0 = 1.5f; } break;
                case FalconState.Climb:
                    falTension = 0.4f; f.Charge = 0; Glide(f, f.X + f.VX * 6, Math.Min(Act.Height + 2, cy + ViewHint * 0.34f), dt, 1.6f); if (f.T0 <= 0) { falLeft--; if (falLeft <= 0) Leave(f); else { f.State = (int)FalconState.Circling; f.T0 = Rnd(2.2f, 3.6f); f.T1 = f.X > cx ? 0.3f : 2.8f; } } break;
                case FalconState.Leaving:
                    falTension = 0; f.X += f.VX * dt * (10 + ViewHint * 0.3f); f.Y += dt * (3 + ViewHint * 0.12f); if (f.T0 <= 0) { f.Alive = false; fal = null; falT = Rnd(22, 34) / fx.FalconRate; } break;
            }
        }
        void Leave(Thing f) { f.State = (int)FalconState.Leaving; f.T0 = 5; f.VX = f.X > Flock.CenterX ? 1 : -1; f.VY = 0.3f; Emit(EventKind.FalconLeaves, f.X, f.Y); }
        static void Glide(Thing f, float x, float y, float dt, float k) { k = Math.Min(1, dt * k); f.X += (x - f.X) * k; f.Y += (y - f.Y) * k; }

        void Miss(Thing f, float cx, float cy, float r)
        {
            counted = true; S.FalconDances++; float d = minD / r, close; bool dodged = dodge > 0.3f * r + 0.35f;
            if (ballAt) close = gatherT > 0 && gatherT < 1.25f ? 1f : gatherT < 2.6f ? 0.78f : 0.62f; else if (dodged) close = Clamp01(1.12f - 0.42f * d); else close = fx.FalconHome ? 0.6f : 0;
            if (fx.DashPerfect && dashAt) close = 1; bool clumsy = close <= 0; float shown = clumsy ? 0.25f : Math.Max(0.15f, close); bool perfect = close >= 0.8f && !clumsy;
            Flock.Repel(minX, minY, r * (ballAt ? 1.3f : 0.8f), clumsy ? 1.6f : 0.9f); Flock.Startle(minX, minY, clumsy ? 0.3f : 0.45f + 0.55f * close); Emit(EventKind.FalconMiss, minX, minY, shown, perfect ? 1 : clumsy ? 2 : 0); Emit(EventKind.BlackWave, minX, minY, clumsy ? 0.25 : 0.4 + 0.6 * close);
            double pay = Beauty * (clumsy ? 0.25 : 0.7 + 2.3 * close * close) * (ballAt ? 1.25 : 1) * (perfect ? 1.4 : 1) * fx.WavePay; GainMurmur(pay * (clumsy ? 1 : Slow), minX, minY, 103);
            if (clumsy) Say(When.FalconClumsy); else { Say(When.FalconMiss, S.FalconDances); if (perfect) PerfectWave(cx, cy); }
        }

        void PerfectWave(float cx, float cy)
        {
            S.Flags["waves"] = Flag("waves") + 1; Say(When.FalconPerfect); WonderWave(); if (fx.WaveBirds) for (int i = 0; i < 2; i++) { var s = MakeStraggler(cx + (i == 0 ? -1 : 1) * HalfW * 0.8f, cy + Rnd(-1, 1) * FR, GroupSize * 1.6); s.T0 = 1; }
            if (!fx.White) return; for (int i = 0; i < Things.Count; i++) { var t = Things[i]; if (t.State != 2 && t.Kind == ThingKind.Lamp && Dist(t.X, t.Y, cx, cy) < HalfW * 0.8f) t.Amount = Math.Max(0.02f, t.Amount - 0.75f); else if (t.Kind == ThingKind.Star && t.State == 0 && Math.Abs(t.X - cx) < HalfW * 0.9f) t.Charge = Math.Min(0.98f, t.Charge + 0.6f); }
        }
    }
}
