using System;
namespace Starlings.Core
{
    // Each bird: where it wants to be on the veil, and how its body gets there.
    public sealed partial class FlockSim
    {
        const int MaxPulse = 12;
        readonly float[] wvX = new float[MaxPulse], wvY = new float[MaxPulse], wvR = new float[MaxPulse], wvS = new float[MaxPulse]; int waveN;
        readonly float[] rpX = new float[16], rpY = new float[16], rpR = new float[16], rpS = new float[16]; int repN;
        readonly float[] puX = new float[16], puY = new float[16], puRX = new float[16], puRY = new float[16], puAX = new float[16], puAY = new float[16]; int pushN;
        float settleT, freeT;

        /// A black wave starts at x,y (falcon near miss). strength 0..1
        public void Startle(float x, float y, float strength)
        {
            if (!(strength > 0)) return; int k = waveN < MaxPulse ? waveN++ : 0; wvX[k] = x; wvY[k] = y; wvR[k] = 0; wvS[k] = Math.Min(1f, strength);
        }
        /// Push birds away from a point this step (the falcon, a mast).
        public void Repel(float x, float y, float radius, float strength) { if (repN < 16 && radius > 0) { rpX[repN] = x; rpY[repN] = y; rpR[repN] = radius; rpS[repN++] = strength; } }
        /// Wind or lift this step inside a soft ellipse.
        public void Push(float x, float y, float rx, float ry, float ax, float ay) { if (pushN < 16 && rx > 0 && ry > 0) { puX[pushN] = x; puY[pushN] = y; puRX[pushN] = rx; puRY[pushN] = ry; puAX[pushN] = ax; puAY[pushN++] = ay; } }

        void BirdsStep(float dt)
        {
            int n = Count; if (n == 0) { Landed = 0; return; }
            float[] X = this.X, Y = this.Y, Z = this.Z, VX = this.VX, VY = this.VY, VZ = this.VZ, tx = this.tx, ty = this.ty, tz = this.tz, sinT = FlockSim.sinT;
            float size = Sat((R - 1f) / 21f), few = 1 - Smooth(12, 90, n);
            float asp = Lerp(0.86f, 0.47f, Sqrt(size));
            float coh = 1f / (float)Math.Pow(Clamp(Tuning.Cohesion, 0.4f, 3f), 0.35);
            float ribbon = Math.Min(1.2f, wRibbon * Tuning.Ribbon), sheet = Math.Min(1.4f, wSheet * Tuning.Sheet), spiral = Math.Min(1f, wSpiral * (0.8f + 0.2f * Tuning.Swirl / 0.35f)), ball = Math.Min(1f, wBall), bloom = wBloom;
            float breathe = 1f + 0.06f * Sin(ph3 * 1.1f);
            float Ra = R * coh * breathe * (1 - 0.42f * Math.Min(1, ribbon)) * (1 + 0.42f * sheet) * (1 + 0.75f * bloom), Rb = R * asp * coh / breathe * (1 - 0.45f * Math.Min(1, ribbon)) * (1 + 0.5f * sheet) * (1 + 1.1f * bloom);
            float depth = Math.Max(0.5f, Tuning.Depth) * Sat(0.35f + R / 9f);
            float lagT = Tuning.Lag * (0.62f + 0.085f * R) * (1 + 0.95f * ribbon) * (1 - 0.75f * ball) * (1 - 0.5f * spiral);
            float thick = 0.10f + 0.25f * few + 0.05f * sheet;
            // heading in the frame of the body axis
            float ha = hvX * axC + hvY * axS, hb = -hvX * axS + hvY * axC;
            float tear = 0.50f * ha, twist = Lerp(1.25f, 2.1f, size) * (1 - 0.75f * sheet) * (1 - 0.7f * bloom) * (1 - few), tilt0 = 0.75f * Sin(ph0) + 0.35f * Sin(ph0 * 0.37f + 1f), sBend = (0.22f + 0.12f * sheet) * (1 - few);
            tilt0 *= (1 - 0.55f * sheet) * (1 - 0.6f * bloom) * (1 - 0.8f * few);
            float fold1 = (0.17f + 0.05f * sheet) * (1 - few) * (1 - 0.5f * bloom), fold2 = 0.055f * (1 - few), hole = 0.45f * bloom;
            // idle loops for a handful of birds: round and round in depth, seen from the side
            float loop = few * still * (1 - ball * 0.6f), loopR = Lerp(1.25f, 0.8f, Sat(n / 40f)), loopT = time * 2.35f;
            float spacing = R * Sqrt(3.14159f * asp / Math.Max(n, 1)), wob = Math.Min(0.5f, spacing * 0.5f) * (0.6f + 0.6f * few);
            // ball
            float ballR = R * Lerp(0.52f, 0.36f, size) / (float)Math.Pow(Clamp(Tuning.Ball, 0.5f, 3f), 0.3), rollC = Sin(ph0 * 2.3f + 1.5707963f), rollS = Sin(ph0 * 2.3f), roll2C = Sin(ph1 * 1.7f + 1.5707963f), roll2S = Sin(ph1 * 1.7f), ballZ = Math.Min(ballR, depth * 1.3f);
            // wheel
            float whOut = Math.Max(orbR * 1.05f, R * 1.02f), whIn = Math.Min(orbR * 0.35f, R * 0.2f), wind = 5.6f + 1.8f * size, cxw = Lerp(orbX, ax, 0.12f), cyw = Lerp(orbY, ay, 0.12f);
            float bend = Math.Min(1f, Draw ? 0.8f : 1f);
            // body
            float wIn = Lerp(7.2f, 4.6f, Sqrt(size)) * (1 + 0.35f * ball), wOut = wIn * Lerp(0.8f, 0.58f, size), zIn = 0.85f, zOut = 0.5f;
            float vLim = vMax * 1.75f + 4f, aLim = aMax * 3.2f, ff = 0.86f, idt = 1f / dt;
            float ali = Tuning.Alignment * 1.3f * (1 - few), sep = Tuning.Separation;
            float edge = 1.0f + 0.22f * R, floor0 = by0 + 0.05f;
            float gustA = (0.9f + 0.10f * R) * (1 - 0.5f * few), g1 = time * 0.9f, g2 = time * 0.71f + 2f, gk = 5.2f / Math.Max(R, 2.5f);
            // the wave fronts
            float ws = Math.Max(4f, Tuning.WaveSpeed), band = Math.Max(0.9f, Math.Min(3.2f, 0.16f * R + 0.5f));
            for (int k = 0; k < waveN; k++) { wvR[k] += ws * dt; wvX[k] += MeanVX * dt; wvY[k] += MeanVY * dt; if (wvR[k] > R * 5 + 12) { waveN--; wvX[k] = wvX[waveN]; wvY[k] = wvY[waveN]; wvR[k] = wvR[waveN]; wvS[k] = wvS[waveN]; k--; } }
            // landing
            bool settling = Settle > 0.001f; float landScale = Lerp(0.25f, 1f, Sat((float)Math.Log10(Math.Max(1, n)) / 3.4f)), landTime = Math.Max(0.5f, SettleSeconds) * landScale;
            if (settling) { settleT += dt; freeT = 0; } else { settleT = 0; freeT += dt; }
            int perches = PerchX != null && PerchY != null ? Math.Min(PerchX.Length, PerchY.Length) : 0; int landed = 0;
            // drawing
            float inkMax = Math.Max(6f, Math.Min((PN - 8) * PD, Math.Min(n / 34f, 230f))), inkL = strokeN * PD; bool draw = Draw && strokeN > 1;
            bool kick = bloomKick; bloomKick = false; bool direct = n <= 260;
            float fx0 = FieldX0, fy0 = FieldY0, fsx = FieldCols / FieldW, fsy = FieldRows / FieldH;

            for (int i = 0; i < n; i++)
            {
                if (st[i] == 2)
                {
                    if (settling) { landed++; Glide[i] = 2f; Shade[i] = Math.Max(0, Shade[i] - dt * 3); Bank[i] *= 0.8f; int p = perches > 0 ? i % perches : -1; if (p >= 0) { X[i] = PerchX[p]; Y[i] = PerchY[p]; Z[i] = PerchZ != null && p < PerchZ.Length ? PerchZ[p] : 0; } VX[i] = VY[i] = VZ[i] = 0; continue; }
                    if (freeT < h1[i] * 1.3f * landScale) { landed++; continue; }
                    st[i] = 0; loose[i] = 0.9f; tx[i] = float.NaN; VY[i] = 5f + 4f * h2[i]; VX[i] = (h0[i] - 0.5f) * 8f; Glide[i] = 0;
                }
                float x = X[i], y = Y[i], z = Z[i], vx = VX[i], vy = VY[i], vz = VZ[i], r0 = h0[i], r1 = h1[i], r2 = h2[i], g = gx[i];
                float rr = rx[i] / n, rho = rr < 1 ? (float)Math.Sqrt(rr) : 1f;
                float TX, TY, TZ, wn, zt; float lo = loose[i];

                // --- its place on the veil ---
                float th = i * 2.3999632f + circ * (1.3f - 0.55f * rho); int ti = (int)(th * SK) & (SN - 1);
                float ca = rho * sinT[(ti + SN / 4) & (SN - 1)], cb = rho * sinT[ti];
                float s = 0.5f - 0.5f * (ca * ha + cb * hb) + 0.22f * (rr - 0.5f) + 0.05f * g; if (s < 0) s = 0; float D = lagT * s;
                float fi = (D + hAcc) * 60f; int k0 = (int)fi; if (k0 > HN - 3) k0 = HN - 3; float fr = fi - k0; int i0 = (hHead - k0) & (HN - 1), i1 = (i0 - 1) & (HN - 1);
                float bx = hx[i0] + (hx[i1] - hx[i0]) * fr, by = hy[i0] + (hy[i1] - hy[i0]) * fr, cx = hcx[i0], cy = hcy[i0];
                if (bloom > 0.01f) { float k = 1 + hole * (1 - rho) / (rho + 0.25f); ca *= k; cb *= k; if (bloomPetals > 0) { float pt = 1 + 0.42f * bloom * Sin(bloomPetals * (i * 2.3999632f) + ph1); ca *= pt; cb *= pt; } }
                float a = ca + fold1 * Sin(3.3f * ca + 1.7f * cb - ph1 * 1.3f) + fold2 * Sin(8.1f * ca - 3.3f * cb + ph3 * 1.4f);
                float phi = tilt0 + twist * (a + 0.25f * cb) + 0.6f * ph2; int pi = (int)(phi * SK + 409600f) & (SN - 1); float cph = sinT[(pi + SN / 4) & (SN - 1)], sph = sinT[pi];
                float flat = few + (1 - few) * 0.0f; if (flat > 0) { cph = cph + (1 - cph) * flat; sph *= 1 - flat; }
                float b = cb * (1 + tear * a) * cph + thick * g * (1 - 0.6f * rho * rho) + sBend * Sin(2.3f * a - ph1 * 0.9f);
                float la = Ra * a, lb = Rb * b;
                TX = bx + cx * la - cy * lb; TY = by + cy * la + cx * lb; TZ = depth * (cb * sph + 0.22f * (r2 - 0.5f));

                if (loop > 0.01f)
                {   // a few birds: each flies its own lazy circles
                    float lp = loopT * (0.92f + 0.16f * r1) + r0 * 6.28f * Math.Min(1, n - 1); float lc = Sin(lp + 1.5707963f), ls = Sin(lp), lr = loopR * loop * (0.8f + 0.5f * r2);
                    TX += lr * 1.25f * lc; TZ += lr * 1.1f * ls; TY += lr * (0.26f * Sin(lp * 2f + 0.6f) + 0.16f * Sin(lp * 0.5f + r0 * 9f));
                }
                if (wob > 0.005f) { TX += wob * Sin(time * (1.1f + r0) + r1 * 40f); TY += wob * Sin(time * (1.3f + r1) + r2 * 40f); }
                if (spiral > 0.01f)
                {   // two unequal arms, wound tighter towards the middle
                    float q = (i * 0.61803399f + r0 * 0.02f); q -= (int)q; float qs = Sqrt(q); bool second = r1 > 0.6f;
                    float rad = whIn + (whOut * (second ? 0.86f : 1.08f) - whIn) * qs + R * (0.055f + 0.05f * qs) * g; float ang = spinPhase - spinSign * wind * qs * (second ? 0.9f : 1f) + (second ? 3.3f : 0) + 0.16f * (r2 - 0.5f) + 0.6f * circ * spinSign * 0;
                    int ai = (int)(ang * SK + 4096000f) & (SN - 1); float wc = sinT[(ai + SN / 4) & (SN - 1)], wsn = sinT[ai]; float sx1 = cxw + rad * wc, sy1 = cyw + rad * 0.86f * wsn + 0.12f * rad * wc, sz1 = depth * (0.55f * wsn * qs + 0.3f * (r2 - 0.5f));
                    TX += (sx1 - TX) * spiral; TY += (sy1 - TY) * spiral; TZ += (sz1 - TZ) * spiral;
                }
                if (ball > 0.01f)
                {   // a rolling ball: most birds near the skin, streaming round it
                    float q = r1 * r1; q = 1 - q * 0.75f; float zz = Sqrt(Math.Max(0, 1 - rr)) * ((i & 1) == 0 ? 1 : -1); float bx1 = th0c(i, ref zz, rho, rollC, rollS, out float by1);
                    float by2 = by1 * roll2C - zz * roll2S, bz2 = by1 * roll2S + zz * roll2C; float lump = 1 + 0.13f * Sin(3f * bx1 + 2f * by2 + ph3 * 2f) + 0.05f * g;
                    float brx = ballR * q * lump; float sx1 = ax + brx * bx1 - avx * 0.05f, sy1 = ay + brx * 0.9f * by2 - avy * 0.05f, sz1 = ballZ * q * bz2;
                    TX += (sx1 - TX) * ball; TY += (sy1 - TY) * ball; TZ += (sz1 - TZ) * ball;
                }
                wn = wIn + (wOut - wIn) * s; zt = zIn + (zOut - zIn) * s;

                if (draw)
                {   // ink: each bird owns a place along the stroke; when the pen has moved on far enough it flies to the front again
                    float slot = i * 0.61803399f; slot -= (int)slot; slot *= inkMax; float turns = (float)Math.Floor((inkL - slot) / inkMax); float arc = slot + turns * inkMax;
                    if (arc >= 0 && turns >= 0)
                    {
                        int pk = (int)(arc / PD) & (PN - 1); float age = time - pT[pk]; float w = 1 - Smooth(DrawHold * 0.72f, DrawHold * 1.25f, age + 2f * r1);
                        if (w > 0.001f)
                        {
                            float wide = DrawWidth * (1 + 0.10f * age) * g * 0.75f, alo = (r2 - 0.5f) * PD * 3 + 0.22f * Sin(time * 0.9f + r0 * 50f) * (0.4f + 0.2f * age), sag = age * age * 0.012f;
                            float sx1 = pX[pk] + pNX[pk] * wide + pNY[pk] * alo + age * 0.10f, sy1 = pY[pk] + pNY[pk] * wide - pNX[pk] * alo + 0.05f * age * Sin(pX[pk] * 0.35f + time * 0.6f) + sag * 0.3f;
                            TX += (sx1 - TX) * w; TY += (sy1 - TY) * w; TZ += ((r1 - 0.5f) * 1.2f - TZ) * w; wn += (6.5f - wn) * w; zt += (0.95f - zt) * w; lo *= 1 - w;
                        }
                    }
                }

                // --- soft walls and the water ---
                if (TY < floor0 + edge) TY = floor0 + edge * (float)Math.Exp((TY - floor0 - edge) / edge);
                if (TX < bx0 + edge) TX = bx0 + edge * (float)Math.Exp((TX - bx0 - edge) / edge); else if (TX > bx1 - edge) TX = bx1 - edge * (float)Math.Exp((bx1 - edge - TX) / edge);
                if (TY > by1 - edge) TY = by1 - edge * (float)Math.Exp((by1 - edge - TY) / edge);

                // --- going home ---
                if (settling)
                {
                    int grp = (int)(r2 * 14f); float order = 0.10f + 0.62f * (((grp * 5) % 14) / 14f) + 0.28f * r0; if (n < 14) order = (i + 0.5f) / n;
                    if (st[i] == 0 && settleT > order * landTime * 0.82f && order <= Settle + 0.001f) { st[i] = 1; sx[i] = x; sy[i] = y; sz[i] = z; sT[i] = settleT; int p = perches > 0 ? i % perches : 0; float dx = perches > 0 ? PerchX[p] - x : 0, dy = perches > 0 ? PerchY[p] - y : 0; sD[i] = 0.9f + Sqrt(dx * dx + dy * dy) / (vMax * 0.85f) + 0.5f * r1; }
                    if (st[i] == 1 && perches > 0)
                    {
                        int p = i % perches; float hxx = PerchX[p], hyy = PerchY[p], hzz = PerchZ != null && p < PerchZ.Length ? PerchZ[p] : 0; float u = (settleT - sT[i]) / sD[i], e = u >= 1 ? 1 : u * u * (3 - 2 * u) * 0.4f + u * 0.6f;
                        float gl = (grp - 6.5f) / 6.5f, mxx = hxx + (sx[i] - hxx) * 0.42f + 1.2f * gl, myy = Math.Max(hyy, sy[i]) + 1.2f + R * (0.10f + 0.12f * gl) - 0.25f * (sy[i] - hyy) , m = 1 - e;
                        TX = m * m * sx[i] + 2 * m * e * mxx + e * e * hxx; TY = m * m * sy[i] + 2 * m * e * myy + e * e * hyy + 0.5f * (1 - e) * Sin(time * 2 + grp) * Sat(u * 3); TZ = m * m * sz[i] + 2 * m * e * (gl * 2f) + e * e * hzz;
                        wn = 5f + 4f * e; zt = 0.95f; lo = 0; float dx = hxx - x, dy = hyy - y, d2 = dx * dx + dy * dy;
                        if (u > 1.0f && (d2 < 0.10f || u > 1.35f))
                        {
                            if (d2 < 0.012f || u > 2.2f) { st[i] = 2; X[i] = hxx; Y[i] = hyy; Z[i] = hzz; VX[i] = VY[i] = VZ[i] = 0; Glide[i] = 2f; Bank[i] = 0; tx[i] = float.NaN; landed++; continue; }
                            wn = 13f;
                        }
                    }
                }
                else if (st[i] == 1) { st[i] = 0; }

                // --- the spring, with weight ---
                float ox = tx[i], uvx, uvy, uvz;
                if (ox == ox) { uvx = (TX - ox) * idt; uvy = (TY - ty[i]) * idt; uvz = (TZ - tz[i]) * idt; float ul = uvx * uvx + uvy * uvy + uvz * uvz, um = vMax * 1.35f; if (ul > um * um) { ul = um / Sqrt(ul); uvx *= ul; uvy *= ul; uvz *= ul; } }
                else { uvx = vx; uvy = vy; uvz = vz; }
                tx[i] = TX; ty[i] = TY; tz[i] = TZ;
                if (lo > 0.001f) { wn *= 1 - 0.72f * lo; lo -= dt * 0.8f * (0.4f + lo); if (lo < 0) lo = 0; }
                float k2 = wn * wn, c2 = 2 * zt * wn; float fx = k2 * (TX - x) + c2 * ff * uvx, fy = k2 * (TY - y) + c2 * ff * uvy, fz = k2 * (TZ - z) + c2 * ff * uvz;

                // --- neighbours, felt through the grid ---
                float gxx = (x - fx0) * fsx, gyy = (y - fy0) * fsy; float al1 = ali;
                if (gxx > 1 && gyy > 1 && gxx < FieldCols - 2 && gyy < FieldRows - 2 && !direct)
                {
                    int c = (int)gyy * FieldCols + (int)gxx; float d = dens[c]; fx -= sep * presX[c]; fy -= sep * presY[c];
                    if (d > 0.02f && !draw) { fx += (fvx[c] - vx) * al1; fy += (fvy[c] - vy) * al1; c2 += 0; }
                }
                // wind in the feathers: a slow travelling ripple
                fx += gustA * Sin(gk * y + g1 + 0.6f * gk * x); fy += gustA * Sin(gk * x * 1.3f - g2 - 0.4f * gk * y);
                if (direct) { fx += nbX[i] * sep; fy += nbY[i] * sep; fz += nbZ[i] * sep; }

                // --- things that happen to it ---
                for (int k = 0; k < repN; k++)
                {
                    float dx = x - rpX[k], dy = y - rpY[k], d2 = dx * dx + dy * dy, rk = rpR[k]; if (d2 >= rk * rk) continue; float d = Sqrt(d2) + 1e-3f, f = 1 - d / rk; f *= f * (3 - 2 * f); float p = f * rpS[k];
                    if (d < 0.01f) { dx = r0 - 0.5f; dy = r1 - 0.5f; } fx += dx / d * p * 95f; fy += dy / d * p * 95f; fz += (z >= 0 ? 1 : -1) * p * 40f; lo = Math.Max(lo, Math.Min(0.85f, p * 0.9f));
                }
                for (int k = 0; k < pushN; k++)
                {
                    float dx = (x - puX[k]) / puRX[k], dy = (y - puY[k]) / puRY[k], d2 = dx * dx + dy * dy; if (d2 >= 1) continue; float f = 1 - d2; f = f * f * (3 - 2 * f); fx += puAX[k] * f; fy += puAY[k] * f; lo = Math.Max(lo, 0.45f * f);
                }
                float sh = Shade[i];
                if (refr[i] > 0) refr[i] -= dt;
                for (int k = 0; k < waveN; k++)
                {
                    float dx = x - wvX[k], dy = y - wvY[k], d2 = dx * dx + dy * dy, front = wvR[k]; if (d2 > front * front * 1.4f) continue; float d = Sqrt(d2) + 1e-3f, bent = d * (1 + 0.10f * Sin(dx * 3.1f / (d + 0.5f) + dy * 4.3f / (d + 0.5f) + k)) + 0.3f * g * band;
                    if (front < bent || front - bent > band + ws * dt || refr[i] > 0) continue;
                    float p = wvS[k] * (1 - 0.35f * Sat(d / (R * 3 + 6))); refr[i] = 0.75f; hit[i] = p; vx -= dx / d * p * (2.2f + 0.16f * R); vy -= dy / d * p * (2.2f + 0.16f * R); vz += (r1 - 0.5f) * 6 * p;
                }
                if (hit[i] > 0.01f) { sh += (Math.Min(1f, hit[i] * 1.15f) - sh) * Math.Min(1f, dt * 26f); hit[i] -= dt * 6.5f; if (hit[i] < 0) hit[i] = 0; } else sh -= sh * Math.Min(1f, dt * 5.5f);
                Shade[i] = sh;
                if (kick && st[i] == 0)
                {
                    float dx = x - CenterX, dy = y - CenterY, d = Sqrt(dx * dx + dy * dy) + 0.2f, p = bloomPower * (5f + 0.62f * R) * (0.55f + 0.9f * r1); vx += dx / d * p; vy += dy / d * p; lo = Math.Max(lo, 0.55f);
                }
                loose[i] = lo;

                float al = fx * fx + fy * fy + fz * fz, am = aLim + c2 * vMax * 0.6f; if (al > am * am) { al = am / Sqrt(al); fx *= al; fy *= al; fz *= al; }
                float ovx = vx, ovy = vy, inv = 1f / (1 + dt * c2); vx = (vx + fx * dt) * inv; vy = (vy + fy * dt) * inv; vz = (vz + fz * dt) * inv;
                float v2 = vx * vx + vy * vy + vz * vz; if (v2 > vLim * vLim) { float k = vLim / Sqrt(v2); vx *= k; vy *= k; vz *= k; v2 = vLim * vLim; }
                x += vx * dt; y += vy * dt; z += vz * dt; if (y < by0) { y = by0 + 0.02f * r0; if (vy < 0) vy = 0.4f; }
                if (!(x == x && y == y && z == z)) { x = ax; y = ay; z = 0; vx = vy = vz = 0; tx[i] = float.NaN; }
                X[i] = x; Y[i] = y; Z[i] = z; VX[i] = vx; VY[i] = vy; VZ[i] = vz;

                // --- the body: bank into turns, flap for height, glide down hills ---
                float speed = Sqrt(v2), axx = (vx - ovx) * idt, ayy = (vy - ovy) * idt; float lat = (vx * ayy - vy * axx) / (speed + 1.5f), azz = (fz - c2 * vz) * inv, latz = (Math.Abs(vx) * azz - vz * axx * Math.Sign(vx)) / (speed + 1.5f);
                float bk = Clamp(lat * 0.030f + latz * 0.055f, -1.15f, 1.15f) + sh * 1.25f * (r0 > 0.12f ? 1 : -1); Bank[i] += (bk - Bank[i]) * Math.Min(1f, dt * (sh > 0.1f ? 18f : 7f));
                float effort = 0.42f + 0.085f * vy + 0.018f * (axx * vx + ayy * vy) / (speed + 1f) + 0.22f * Sin(time * (0.7f + 0.8f * r1) + r0 * 30f) + (speed < 3f ? 0.25f : 0) + (st[i] == 1 ? 0.3f : 0);
                float gw = 1 - Smooth(0.16f, 0.46f, effort); float gl0 = Math.Min(Glide[i], 1f); Glide[i] = gl0 + (gw - gl0) * Math.Min(1f, dt * 6f);
                float w0 = Wing[i] + dt * (0.8f + 5.4f * (1 - Glide[i]) * (0.75f + 0.5f * Clamp(effort, 0, 1.4f)) * (0.9f + 0.2f * r2)); Wing[i] = w0 - (int)w0;
                if (Fade[i] < 1) { float f = Fade[i] + dt * 1.7f; Fade[i] = f > 1 ? 1 : f; }
            }
            Landed = landed;
        }

        readonly float[] hit = new float[Max];
        // a point on a turning ball: x returned, y out, z in and out
        float th0c(int i, ref float zz, float rho, float c, float s, out float y)
        {
            int ti = (int)((i * 2.3999632f + circ * 1.6f) * SK) & (SN - 1); float a = rho * sinT[(ti + SN / 4) & (SN - 1)]; y = rho * sinT[ti]; float x = a * c + zz * s; zz = -a * s + zz * c; return x;
        }
    }
}
