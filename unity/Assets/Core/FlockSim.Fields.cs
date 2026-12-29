using System;
namespace Starlings.Core
{
    // The density picture, the push and pull of neighbours, and what the flock measures about itself.
    public sealed partial class FlockSim
    {
        const int GN = FieldCols * FieldRows;
        readonly float[] cnt = new float[GN];       // birds per cell, sharp: used for counting
        readonly float[] dens = new float[GN], fvx = new float[GN], fvy = new float[GN], tmp = new float[GN], presX = new float[GN], presY = new float[GN];
        readonly float[] nbX = new float[300], nbY = new float[300], nbZ = new float[300];
        float MeanVX, MeanVY, sigX = 1, sigY = 1, inertia = 1, dRef = 1;

        void BuildFields()
        {
            int n = Count; float[] X = this.X, Y = this.Y, VX = this.VX, VY = this.VY;
            // frame the flock: its own size, never chasing one lost bird
            float mx = 0, my = 0, sxx = 0, syy = 0, sxy = 0, mvx = 0, mvy = 0; 
            for (int i = 0; i < n; i++) { mx += X[i]; my += Y[i]; mvx += VX[i]; mvy += VY[i]; }
            if (n > 0) { float k = 1f / n; mx *= k; my *= k; mvx *= k; mvy *= k; } else { mx = ax; my = ay; }
            float L = 0; for (int i = 0; i < n; i++) { float dx = X[i] - mx, dy = Y[i] - my; sxx += dx * dx; syy += dy * dy; sxy += dx * dy; L += dx * (VY[i] - mvy) - dy * (VX[i] - mvx); }
            if (n > 0) { float k = 1f / n; sxx *= k; syy *= k; sxy *= k; L *= k; }
            mCx = mx; mCy = my; MeanVX = mvx; MeanVY = mvy; mXX = sxx; mYY = syy; mXY = sxy; mL = L; sigX = Sqrt(sxx); sigY = Sqrt(syy); inertia = sxx + syy;
            float hw = Math.Max(3.2f, 3.1f * sigX + 1.6f), hh = Math.Max(1.6f, 3.1f * sigY + 1.6f);
            FieldX0 = mx - hw; FieldY0 = my - hh; FieldW = 2 * hw; FieldH = 2 * hh;
            Array.Clear(cnt, 0, GN); Array.Clear(fvx, 0, GN); Array.Clear(fvy, 0, GN);
            float kx = FieldCols / FieldW, ky = FieldRows / FieldH, x0 = FieldX0, y0 = FieldY0; float[] cnt_ = cnt, fvx_ = fvx, fvy_ = fvy;
            for (int i = 0; i < n; i++)
            {
                float u = (X[i] - x0) * kx - 0.5f, v = (Y[i] - y0) * ky - 0.5f; if (!(u > 0 && v > 0 && u < FieldCols - 1 && v < FieldRows - 1)) continue;
                int c = (int)u, r = (int)v; float fu = u - c, fv = v - r; int q = r * FieldCols + c; float a = (1 - fu) * (1 - fv), b = fu * (1 - fv), d = (1 - fu) * fv, e = fu * fv; float px1 = VX[i], py1 = VY[i];
                cnt_[q] += a; cnt_[q + 1] += b; cnt_[q + FieldCols] += d; cnt_[q + FieldCols + 1] += e;
                q = (fv > 0.5f ? q + FieldCols : q) + (fu > 0.5f ? 1 : 0); fvx_[q] += px1; fvy_[q] += py1; near[q] += 1;
            }
            Array.Copy(cnt, dens, GN); Blur(dens); Blur(dens); Blur(fvx); Blur(fvy); Blur(near); Blur(fvx); Blur(fvy); Blur(near);
            for (int q = 0; q < GN; q++) { float w = near[q]; near[q] = 0; if (w > 1e-3f) { w = 1 / w; fvx[q] *= w; fvy[q] *= w; } }
            // pressure: only where the flock is packed well past comfortable, so bands stay dark but never go solid
            float cell = 1 / (kx * ky), rest = Math.Max(n, 1) / (3.14159f * Math.Max(1.2f, 2.2f * R * R * 0.5f)) * cell; dRef += (rest - dRef) * 0.2f; float rn = 1 / Math.Max(1e-4f, rest);
            float gain = (1.6f + 0.11f * R) * Clamp(1f - 0.55f * wBall, 0.2f, 1), full = 1 / Math.Max(0.12f, rest * 2.6f), gdx = gain * kx * (FieldW / 60f) , gdy = gain * ky * (FieldH / 30f);
            for (int r = 1; r < FieldRows - 1; r++)
                for (int c = 1, q = r * FieldCols + 1; c < FieldCols - 1; c++, q++)
                {
                    float d = dens[q] * rn, over = d > 1.3f ? d - 1.3f : 0; if (over > 4) over = 4; float sx1 = (dens[q + 1] - dens[q - 1]) * rn, sy1 = (dens[q + FieldCols] - dens[q - FieldCols]) * rn;
                    presX[q] = Clamp(sx1 * over * gdx, -45, 45); presY[q] = Clamp(sy1 * over * gdy, -45, 45);
                }
            for (int q = 0; q < GN; q++) { float d = dens[q] * full; Field[q] = d / (0.45f + d) * 1.25f; }
            if (n <= 260) Neighbours(n);
        }
        readonly float[] near = new float[GN];

        // Cheap separable 1-2-1 blur.
        void Blur(float[] f)
        {
            float[] t = tmp; const int W = FieldCols, H = FieldRows;
            for (int r = 0; r < H; r++) { int q = r * W; float a = f[q], b = a; for (int c = 0; c < W - 1; c++, q++) { float d = f[q + 1]; t[q] = 0.25f * (a + d) + 0.5f * b; a = b; b = d; } t[q] = 0.25f * a + 0.75f * b; }
            for (int q = 0; q < W; q++) { f[q] = 0.75f * t[q] + 0.25f * t[q + W]; int z = (H - 1) * W + q; f[z] = 0.75f * t[z] + 0.25f * t[z - W]; }
            for (int q = W, e = (H - 1) * W; q < e; q++) f[q] = 0.25f * (t[q - W] + t[q + W]) + 0.5f * t[q];
        }

        // Small flocks see each other directly: everyone keeps an arm's length.
        void Neighbours(int n)
        {
            for (int i = 0; i < n; i++) nbX[i] = nbY[i] = nbZ[i] = 0; if (n < 2) return;
            float want = Math.Min(1.15f, 1.5f * R / Sqrt(n)) * Tuning.SpacingAtOne / 1.1f * (1 - 0.45f * wBall), w2 = want * want;
            for (int i = 0; i < n; i++)
            {
                float x = X[i], y = Y[i], z = Z[i];
                for (int j = i + 1; j < n; j++)
                {
                    float dx = x - X[j], dy = y - Y[j], dz = (z - Z[j]) * 0.5f, d2 = dx * dx + dy * dy + dz * dz; if (d2 >= w2) continue;
                    float d = Sqrt(d2) + 0.02f, f = (1 - d / want) * 34f / d; dx *= f; dy *= f; dz *= f; if (d2 < 1e-5f) { dx = h0[i] - h0[j]; dy = h1[i] - h1[j]; }
                    nbX[i] += dx; nbY[i] += dy; nbZ[i] += dz; nbX[j] -= dx; nbY[j] -= dy; nbZ[j] -= dz;
                }
            }
        }

        float mCx, mCy, mXX, mYY, mXY, mL; float shapeHold;
        void Metrics(float dt, bool snap)
        {
            int n = Count; CenterX = mCx; CenterY = mCy; SpreadX = Math.Max(0.4f, 2 * sigX); SpreadY = Math.Max(0.4f, 2 * sigY);
            float d = 0.5f * (mXX - mYY), m = 0.5f * (mXX + mYY), q = Sqrt(d * d + mXY * mXY), e1 = m + q, e2 = Math.Max(0.0f, m - q);
            Angle = 0.5f * (float)Math.Atan2(2 * mXY, mXX - mYY); Elongation = Sqrt((e1 + 0.05f) / (e2 + 0.05f));
            float ms = 0; for (int i = 0; i < n; i++) ms += Math.Abs(VX[i]) + Math.Abs(VY[i]); // cheap, close enough: about 1.27 times the true mean
            MeanSpeed = n > 0 ? ms / n * 0.785f : 0; float ml = Sqrt(MeanVX * MeanVX + MeanVY * MeanVY); if (ml > 0.6f) { HeadingX = MeanVX / ml; HeadingY = MeanVY / ml; }
            float spinNow = n > 2 ? mL / (inertia + 0.3f) : turn / 1.7f; Spin += (spinNow - Spin) * Math.Min(1, dt * 4);
            Tightness = Sat(1.25f - Sqrt(inertia) / Math.Max(0.5f, R * 0.95f) );
            // which shape is it? The hand's intent times what the birds have actually managed.
            bool tiny = n < 6; float el = Elongation;
            float qBall = wBall * (tiny ? 1 : 0.35f + 0.65f * Smooth(0.95f, 0.55f, Sqrt(inertia) / R));
            float qRibbon = Math.Min(1, wRibbon * (0.7f + 0.3f * Tuning.Ribbon)) * (tiny ? 1 : 0.4f + 0.6f * Smooth(1.5f, 2.8f, el));
            float qSheet = Math.Min(1, wSheet * (0.7f + 0.3f * Tuning.Sheet)) * (tiny ? 1 : 0.5f + 0.5f * Smooth(0.75f, 1.15f, Sqrt(inertia) / R));
            float qSpiral = wSpiral; float qBloom = Math.Min(1, wBloom * 1.25f);
            FlockShape best = FlockShape.Loose; float bq = 0.42f;
            if (qBall > bq) { best = FlockShape.Ball; bq = qBall; } if (qBloom > bq) { best = FlockShape.Bloom; bq = qBloom; } if (qSpiral > bq) { best = FlockShape.Spiral; bq = qSpiral; } if (qRibbon > bq) { best = FlockShape.Ribbon; bq = qRibbon; } if (qSheet > bq) { best = FlockShape.Sheet; bq = qSheet; }
            float cur = Shape == FlockShape.Ball ? qBall : Shape == FlockShape.Bloom ? qBloom : Shape == FlockShape.Spiral ? qSpiral : Shape == FlockShape.Ribbon ? qRibbon : Shape == FlockShape.Sheet ? qSheet : 0.3f;
            shapeHold += dt;
            if (best != Shape && (snap || (shapeHold > 0.25f && (cur < 0.28f || (best != FlockShape.Loose && bq > cur + 0.14f))))) { Shape = best; shapeHold = 0; cur = best == FlockShape.Loose ? 0 : bq; }
            ShapeQuality = Shape == FlockShape.Loose ? 0 : Sat(cur);
        }

        /// Birds inside a circle right now.
        public int CountInside(float x, float y, float r)
        {
            int n = Count; if (n == 0 || r <= 0) return 0; float r2 = r * r;
            if (n <= 700) { int c = 0; for (int i = 0; i < n; i++) { float dx = X[i] - x, dy = Y[i] - y; if (dx * dx + dy * dy < r2) c++; } return c; }
            float cw = FieldW / FieldCols, ch = FieldH / FieldRows, edge = 0.5f * (cw + ch) * 0.6f; float sum = 0; float ro = r + edge;
            int c0 = Math.Max(0, (int)((x - ro - FieldX0) / cw)), c1 = Math.Min(FieldCols - 1, (int)((x + ro - FieldX0) / cw)), r0 = Math.Max(0, (int)((y - ro - FieldY0) / ch)), r1 = Math.Min(FieldRows - 1, (int)((y + ro - FieldY0) / ch));
            for (int rr = r0; rr <= r1; rr++) for (int cc = c0; cc <= c1; cc++)
                { float w = cnt[rr * FieldCols + cc]; if (w <= 0) continue; float dx = FieldX0 + (cc + 0.5f) * cw - x, dy = FieldY0 + (rr + 0.5f) * ch - y, d = Sqrt(dx * dx + dy * dy); sum += w * Sat((r + edge - d) / (2 * edge)); }
            return Math.Min(n, (int)(sum + 0.5f));
        }

        /// Share of the flock 0..1 inside a box.
        public float ShareInBox(float x0, float y0, float x1, float y1)
        {
            int n = Count; if (n == 0 || x1 <= x0 || y1 <= y0) return 0;
            if (n <= 700) { int c = 0; for (int i = 0; i < n; i++) if (X[i] >= x0 && X[i] <= x1 && Y[i] >= y0 && Y[i] <= y1) c++; return (float)c / n; }
            float cw = FieldW / FieldCols, ch = FieldH / FieldRows; float a = Clamp((x0 - FieldX0) / cw, 0, FieldCols), b = Clamp((x1 - FieldX0) / cw, 0, FieldCols), c0 = Clamp((y0 - FieldY0) / ch, 0, FieldRows), d = Clamp((y1 - FieldY0) / ch, 0, FieldRows); float sum = 0;
            for (int r = (int)c0; r < FieldRows && r < d; r++) { float wy = Math.Min(d, r + 1) - Math.Max(c0, r); for (int c = (int)a; c < FieldCols && c < b; c++) { float v = cnt[r * FieldCols + c]; if (v > 0) sum += v * wy * (Math.Min(b, c + 1) - Math.Max(a, c)); } }
            return Sat(sum / n);
        }

        /// The soft density picture at a point, 0..about 1.
        public float Density(float x, float y)
        {
            float u = (x - FieldX0) / FieldW * FieldCols - 0.5f, v = (y - FieldY0) / FieldH * FieldRows - 0.5f; if (!(u >= 0 && v >= 0 && u < FieldCols - 1 && v < FieldRows - 1)) return 0;
            int c = (int)u, r = (int)v; float fu = u - c, fv = v - r; int q = r * FieldCols + c; return (Field[q] * (1 - fu) + Field[q + 1] * fu) * (1 - fv) + (Field[q + FieldCols] * (1 - fu) + Field[q + FieldCols + 1] * fu) * fv;
        }
    }
}
