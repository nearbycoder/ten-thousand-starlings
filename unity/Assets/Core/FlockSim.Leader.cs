using System;
namespace Starlings.Core
{
    // The leader: an invisible weight on a spring behind the pointer, the trail it leaves, and what its path means (ribbon, sheet, spiral, ball, bloom).
    public sealed partial class FlockSim
    {
        const int HN = 1024; const float HT = 1f / 60f;
        readonly float[] hx = new float[HN], hy = new float[HN], hvx = new float[HN], hvy = new float[HN], hcx = new float[HN], hcy = new float[HN];
        int hHead; float hAcc;
        float R = 1.25f;                    // resting radius for this many birds
        float ax, ay, avx, avy;             // the leader
        float qx, qy, qvx, qvy, px, py;     // the pointer, smoothed just enough to read its intent
        float idleX, idleY, idleT; bool wasActive;
        float axC2 = 1, axS2;               // body axis as a doubled angle (a line has no front)
        float axC = 1, axS;                 // body axis
        float hvX, hvY;                     // eased heading, length 0..1 with speed
        float mS, mX, mY, qS, qX, qY, turn, flow; // running means
        float wRibbon, wSheet, wSpiral, wBall, wBloom, still = 1f;
        float spiralCharge, ballCharge, bloomT = 99, bloomPower; bool bloomKick; int bloomPetals = 5;
        float orbX, orbY, orbR = 1, spinPhase, spinRate, spinSign = 1;
        float ph0, ph1, ph2, ph3, circ;     // slow phases of the veil
        float vMax = 16, aMax = 34;

        /// The weight of each shape right now, 0..1: ribbon, sheet, spiral, ball, bloom. For sound and light.
        public float RibbonWeight => wRibbon; public float SheetWeight => wSheet; public float SpiralWeight => wSpiral; public float BallWeight => wBall; public float BloomWeight => wBloom;
        /// The leader itself (a little behind the pointer, ahead of the flock).
        public float LeadX => ax; public float LeadY => ay;

        void ResetLeader(float x, float y)
        {
            ax = qx = px = idleX = orbX = x; ay = qy = py = idleY = orbY = y; avx = avy = qvx = qvy = 0; idleT = 0; wasActive = false;
            axC2 = 1; axS2 = 0; axC = 1; axS = 0; hvX = hvY = 0; mS = mX = mY = qS = qX = qY = turn = 0;
            wRibbon = wSheet = wSpiral = wBall = wBloom = 0; spiralCharge = ballCharge = 0; bloomT = 99; still = 1; Shape = FlockShape.Loose; ShapeQuality = 0;
            bloomKick = false; orbR = 1; spinRate = 0; for (int i = 0; i < HN; i++) { hx[i] = x; hy[i] = y; hvx[i] = hvy[i] = 0; hcx[i] = 1; hcy[i] = 0; }
        }

        void LeaderStep(float dt, in LeadInput lead)
        {
            float size = Sat((R - 1f) / 21f);
            float sp = 1f + 0.055f * Math.Max(0, R - 1.2f); vMax = Math.Max(2f, Tuning.MaxSpeed) * sp; aMax = Math.Max(4f, Tuning.Accel) * sp;
            float gx0, gy0;
            bool ok = lead.Active && !float.IsNaN(lead.X) && !float.IsNaN(lead.Y);
            if (ok) { gx0 = Clamp(lead.X, bx0 - 2, bx1 + 2); gy0 = Clamp(lead.Y, by0, by1 + 2); wasActive = true; }
            else
            {
                if (wasActive) { wasActive = false; idleX = ax + avx * 0.4f; idleY = ay + avy * 0.4f; idleT = 0; }
                idleT += dt; float e = Smooth(0, 3, idleT), w = 1.2f + R * 0.28f;
                gx0 = idleX + e * w * (Sin(idleT * 0.43f) + 0.5f * Sin(idleT * 0.19f + 1f) - 0.42f); gy0 = idleY + e * w * 0.45f * (Sin(idleT * 0.61f + 2f) - 0.9f);
                gy0 = Math.Max(gy0, by0 + 1.5f + R * 0.3f);
            }
            float p0x = px, p0y = py; hAcc += dt; int steps = (int)(hAcc / HT); if (steps > 16) { hAcc = 16 * HT; steps = 16; } hAcc -= steps * HT;
            for (int s = 1; s <= steps; s++)
            {
                float f = (float)s / steps; LeaderTick(Lerp(p0x, gx0, f), Lerp(p0y, gy0, f), lead.Gather && ok, ok, size);
            }
            if (steps > 0) { px = gx0; py = gy0; }
            // slow phases: the veil turns over faster when it is moving
            float mv = Sat(MeanSpeed / vMax), run = 1f + 1.1f * mv;
            ph0 += dt * (0.40f + 0.55f * wBall) * run; ph1 += dt * 0.55f * run; ph2 += dt * 0.31f * run; ph3 += dt * 0.67f * run;
            circ += dt * (Lerp(2.3f, 7.0f, size) / Math.Max(R, 1f)) * (1f - 0.55f * wRibbon) * (1f + 0.8f * wBall);
        }

        void LeaderTick(float gx0, float gy0, bool gather, bool active, float size)
        {
            const float h = HT;
            // what the hand is doing
            { float w = 15f; float bx = w * w * (gx0 - qx) - 2 * w * qvx, by = w * w * (gy0 - qy) - 2 * w * qvy; qvx += bx * h; qvy += by * h;
              float qs = Sqrt(qvx * qvx + qvy * qvy), lim = vMax * 3f; if (qs > lim) { qvx *= lim / qs; qvy *= lim / qs; qs = lim; }
              qx += qvx * h; qy += qvy * h;
              float s0 = 0.10f * vMax, d = (qvx * by - qvy * bx) / (qs * qs + s0 * s0) * h; d = Clamp(d, -0.35f, 0.35f);
              turn += d - turn * h / 1.7f; float cq = Math.Min(qs, vMax * 1.3f), cr = qs > 1e-4f ? cq / qs : 0; float k = h / 1.15f;
              qS += (cq - qS) * k; qX += (qvx * cr - qX) * k; qY += (qvy * cr - qY) * k; }
            // the leader: arrives with weight, a touch of overshoot
            { float w = Draw ? 11f : Lerp(8.5f, 3.6f, Sqrt(size)), z = 0.78f; float dx = gx0 - ax, dy = gy0 - ay; float k = w / (2 * z), wx = dx * k, wy = dy * k, wl = Sqrt(wx * wx + wy * wy), vm = Draw ? vMax * 2 : vMax;
              if (wl > vm) { wx *= vm / wl; wy *= vm / wl; }
              float fx = (wx - avx) * 2 * z * w, fy = (wy - avy) * 2 * z * w, fl = Sqrt(fx * fx + fy * fy), fm = Draw ? aMax * 6 : aMax * 1.5f; if (fl > fm) { fx *= fm / fl; fy *= fm / fl; }
              avx += fx * h; avy += fy * h; ax += avx * h; ay += avy * h; if (ay < by0) { ay = by0; if (avy < 0) avy = 0; } }
            float av = Sqrt(avx * avx + avy * avy), an = av / vMax;
            { float k = h / 0.8f; mS += (av - mS) * k; mX += (avx - mX) * k; mY += (avy - mY) * k; }
            // heading, eased through zero so a reversal folds the flock over instead of flipping it
            { float t = h / Lerp(0.16f, 0.42f, size), hs = Math.Min(1f, an * 1.7f), inv = av > 1e-4f ? hs / av : 0; hvX += (avx * inv - hvX) * t; hvY += (avy * inv - hvY) * t; }
            // body axis follows the line of flight, and lies down level when slow
            { float c2 = 1, s2 = 0, g = an * an; if (av > 1e-3f) { float ux = avx / av, uy = avy / av; float a = Math.Min(1f, g * 9f); c2 = Lerp(0.55f, ux * ux - uy * uy, a); s2 = Lerp(0, 2 * ux * uy, a); }
              float t = h * Lerp(3.4f, 1.7f, size); axC2 += (c2 - axC2) * t; axS2 += (s2 - axS2) * t; float th = 0.5f * (float)Math.Atan2(axS2, axC2 + 1e-5f); axC = (float)Math.Cos(th); axS = (float)Math.Sin(th);
              float pc = hcx[hHead], ps = hcy[hHead]; if (axC * pc + axS * ps < 0) { axC = -axC; axS = -axS; } }
            // what it means
            float straightA = Sqrt(mX * mX + mY * mY) / (mS + 0.02f * vMax), straightQ = Sqrt(qX * qX + qY * qY) / (qS + 0.02f * vMax);
            float easier = 0.65f + Tuning.Swirl;       // 1 at the default
            float tSpiral = active && !Draw ? Smooth(2.7f, 4.7f, Math.Abs(turn) * easier) * Smooth(0.05f, 0.16f, qS / vMax) : 0;
            float tRibbon = Smooth(0.72f, 0.95f, straightA) * Smooth(0.26f, 0.58f, mS / vMax) * (1 - tSpiral);
            float tSheet = active ? Smooth(0.17f, 0.42f, qS / vMax) * (1 - Smooth(0.42f, 0.78f, straightQ)) * (1 - Smooth(2.2f, 3.6f, Math.Abs(turn))) * (1 - wSpiral) : 0;
            float tBall = gather ? 1 : 0; float hold = 1 - 0.85f * wBall;
            if (Draw) { tRibbon = tSheet = tBall = 0; }
            Ease(ref wBall, tBall, h, 0.30f, 0.55f); Ease(ref wSpiral, tSpiral * hold, h, 0.45f, 0.75f); Ease(ref wRibbon, tRibbon * hold, h, 0.28f, 0.6f); Ease(ref wSheet, tSheet * hold, h, 0.5f, 0.9f);
            Ease(ref still, 1 - Smooth(0.05f, 0.3f, an), h, 0.8f, 0.2f);
            // winding up, letting go
            if (wSpiral > 0.55f) spiralCharge = Math.Min(1f, spiralCharge + h / 1.4f); else if (tSpiral < 0.25f && spiralCharge > 0.5f) { Fire(spiralCharge, 5); spiralCharge = 0; } else spiralCharge = Math.Max(0, spiralCharge - h / 1.2f);
            if (gather) ballCharge = Math.Min(1f, ballCharge + h / 1.5f); else { if (ballCharge > 0.5f) Fire(ballCharge * 0.85f, 4); ballCharge = 0; }
            bloomT += h; { float up = Smooth(0, 0.55f, bloomT), dn = (float)Math.Exp(-Math.Max(0, bloomT - 0.75f) / 1.25f); wBloom = bloomT < 9 ? bloomPower * up * dn * (1 - wBall) * (1 - 0.7f * wSpiral) : 0; }
            // the wheel
            { float t = h / 0.9f, s = Math.Sign(turn); if (Math.Abs(turn) > 1.5f) spinSign = s; orbX += (qx - orbX) * t; orbY += (qy - orbY) * t; float ox = ax - orbX, oy = ay - orbY; orbR += (Sqrt(ox * ox + oy * oy) - orbR) * t;
              float want = Math.Min(Math.Abs(turn) / 1.7f, vMax * 1.05f / Math.Max(R * 1.05f, 1.2f)) * spinSign; spinRate += (want - spinRate) * h / 0.5f; spinPhase += spinRate * h; }
            hHead = (hHead + 1) & (HN - 1); hx[hHead] = ax; hy[hHead] = ay; hvx[hHead] = avx; hvy[hHead] = avy; hcx[hHead] = axC; hcy[hHead] = axS;
            if (Draw) StrokeTick(active, h);
        }

        void Fire(float power, int petals) { bloomPower = Sat(power) * Math.Min(1.6f, Tuning.Bloom); bloomPetals = petals; bloomT = 0; bloomKick = true; }
        static void Ease(ref float v, float to, float h, float up, float down) { v += (to - v) * Math.Min(1f, h / (to > v ? up : down)); }
        static float Sin(float a) => sinT[(int)(a * SK + 4096000f) & (SN - 1)];

        // ---- the ending: writing with birds ----
        const int PN = 2048; const float PD = 0.25f;
        readonly float[] pX = new float[PN], pY = new float[PN], pT = new float[PN], pNX = new float[PN], pNY = new float[PN]; int strokeN; float penX, penY; bool penDown;
        void StrokeTick(bool active, float h)
        {
            if (!active) { penDown = false; return; }
            if (!penDown || Math.Abs(qx - penX) + Math.Abs(qy - penY) > 30f) { penDown = true; penX = qx; penY = qy; return; }
            for (int guard = 0; guard < 64; guard++)
            {
                float dx = qx - penX, dy = qy - penY, d = Sqrt(dx * dx + dy * dy); if (d < PD) break;
                dx /= d; dy /= d; penX += dx * PD; penY += dy * PD; int k = strokeN++ & (PN - 1); pX[k] = penX; pY[k] = penY; pT[k] = time; pNX[k] = -dy; pNY[k] = dx;
            }
        }
    }
}
