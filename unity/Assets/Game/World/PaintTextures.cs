using System;
using UnityEngine;
namespace Starlings
{
    /// Tiling helper pictures mixed at start-up, so nothing in the world is ever a flat colour: soft noise, a caustic net, and a field of brush dabs.
    public static class PaintTextures
    {
        static uint h(uint x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16; return x; }
        static float R(int x, int y, int s) => (h((uint)(x * 73856093) ^ (uint)(y * 19349663) ^ (uint)(s * 83492791)) & 0xffffff) / 16777216f;
        static float VNoise(float x, float y, int period, int seed)
        {
            int xi = Mathf.FloorToInt(x), yi = Mathf.FloorToInt(y); float fx = x - xi, fy = y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
            int x0 = ((xi % period) + period) % period, y0 = ((yi % period) + period) % period, x1 = (x0 + 1) % period, y1 = (y0 + 1) % period;
            float a = R(x0, y0, seed), b = R(x1, y0, seed), c = R(x0, y1, seed), d = R(x1, y1, seed);
            return Mathf.Lerp(Mathf.Lerp(a, b, fx), Mathf.Lerp(c, d, fx), fy);
        }
        static float Fbm(float u, float v, int p, int oct, int seed)
        {
            float s = 0, a = 0.5f, n = 0; for (int i = 0; i < oct; i++) { s += a * VNoise(u * p, v * p, p, seed + i * 17); n += a; a *= 0.52f; p *= 2; }
            return s / n;
        }
        static byte B(float v) => (byte)Mathf.Clamp(Mathf.RoundToInt(v * 255f), 0, 255);

        public static Texture2D Noise()
        {
            const int N = 256; var px = new Color32[N * N];
            const int C = 9; var cx = new float[C * C]; var cy = new float[C * C];
            for (int j = 0; j < C; j++) for (int i = 0; i < C; i++) { cx[j * C + i] = i + 0.15f + 0.7f * R(i, j, 901); cy[j * C + i] = j + 0.15f + 0.7f * R(i, j, 902); }
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
            {
                float u = x / (float)N, v = y / (float)N;
                float a = Mathf.Clamp01((Fbm(u, v, 4, 5, 11) - 0.5f) * 1.7f + 0.5f), b = Mathf.Clamp01((Fbm(u, v, 9, 4, 57) - 0.5f) * 1.8f + 0.5f);
                float wx = u * C + (VNoise(u * 6, v * 6, 6, 77) - 0.5f) * 0.9f, wy = v * C + (VNoise(u * 6, v * 6, 6, 78) - 0.5f) * 0.9f;
                int ix = Mathf.FloorToInt(wx), iy = Mathf.FloorToInt(wy); float f1 = 9, f2 = 9;
                for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++)
                {
                    int qx = ((ix + i) % C + C) % C, qy = ((iy + j) % C + C) % C; float dx = cx[qy * C + qx] - qx + ix + i - wx, dy = cy[qy * C + qx] - qy + iy + j - wy, d = dx * dx + dy * dy;
                    if (d < f1) { f2 = f1; f1 = d; } else if (d < f2) f2 = d;
                }
                float net = 1f - Mathf.Clamp01((Mathf.Sqrt(f2) - Mathf.Sqrt(f1)) * 1.55f); net = net * net * (0.75f + 0.25f * b);
                px[y * N + x] = new Color32(B(a), B(b), B(R(x, y, 5) * 0.7f + R(x / 2, y, 6) * 0.3f), B(net));
            }
            var t = new Texture2D(N, N, TextureFormat.RGBA32, true, true) { name = "PaintNoise", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 2 };
            t.SetPixels32(px); t.Apply(true, true); return t;
        }

        /// Horizontal dabs laid over one another. RG = the tilt of each dab, B = its ridge, A = a random number for each dab.
        public static Texture2D Dabs()
        {
            const int N = 512; var px = new Color32[N * N]; for (int i = 0; i < px.Length; i++) px[i] = new Color32(128, 128, 90, 128);
            var rng = new System.Random(7);
            for (int k = 0; k < 2600; k++)
            {
                float big = 1f - k / 2600f; float L = Mathf.Lerp(22, 58, big * (float)rng.NextDouble() + 0.15f), W = Mathf.Lerp(2.6f, 7.5f, big * (float)rng.NextDouble() + 0.1f), ang = ((float)rng.NextDouble() - 0.5f) * 0.32f, cx = (float)rng.NextDouble() * N, cy = (float)rng.NextDouble() * N;
                float ca = Mathf.Cos(ang), sa = Mathf.Sin(ang), tx = (float)rng.NextDouble() * 2 - 1, ty = (float)rng.NextDouble() * 2 - 1, id = (float)rng.NextDouble(); int bs = rng.Next(1000), ext = Mathf.CeilToInt(L + 2), exy = Mathf.CeilToInt(W + L * 0.2f + 2); float bow = ((float)rng.NextDouble() - 0.5f) * 0.014f;
                for (int j = -exy; j <= exy; j++) for (int i = -ext; i <= ext; i++)
                {
                    float a = i * ca + j * sa, b = -i * sa + j * ca + bow * a * a * 0.6f; float ea = a / L; if (ea < -1 || ea > 1) continue; float w = W * Mathf.Sqrt(1 - Mathf.Abs(ea) * Mathf.Abs(ea) * 0.92f), eb = b / w; if (eb < -1 || eb > 1) continue;
                    float bristle = R(Mathf.FloorToInt(b * 1.4f + 50), 0, bs); if (ea > 0.55f && bristle < (ea - 0.55f) * 1.9f) continue;   // dry brush at the end of the pull
                    int xx = ((int)(cx + i) % N + N) % N, yy = ((int)(cy + j) % N + N) % N; float ridge = 0.35f + 0.45f * Mathf.Abs(eb) * Mathf.Abs(eb) + 0.2f * bristle;
                    px[yy * N + xx] = new Color32(B(0.5f + tx * 0.42f + (bristle - 0.5f) * 0.10f), B(0.5f + ty * 0.42f + eb * 0.12f), B(ridge), B(id));
                }
            }
            var t = new Texture2D(N, N, TextureFormat.RGBA32, true, true) { name = "PaintDabs", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4 };
            t.SetPixels32(px); t.Apply(true, true); return t;
        }

        /// Four loaded brush strokes in a column. R = cover, G = ridge height.
        public static Texture2D Strokes()
        {
            const int W = 256, H = 256, Q = 4, S = H / Q; var px = new Color32[W * H];
            for (int q = 0; q < Q; q++) for (int y = 0; y < S; y++) for (int x = 0; x < W; x++)
            {
                float u = x / (W - 1f), v = (y / (S - 1f) - 0.5f) * 2f; v += (VNoise(u * 3, q * 5, 64, 300 + q) - 0.5f) * 0.28f;
                float br = 0.55f * VNoise(u * 1.5f + 3, v * 11 + 40, 256, 310 + q) + 0.45f * VNoise(u * 5, v * 23 + 60, 256, 320 + q);
                float ends = Mathf.SmoothStep(0, 1, u / 0.10f + (br - 0.5f) * 0.9f) * Mathf.SmoothStep(0, 1, (1 - u) / 0.34f + (br - 0.55f) * 1.5f);
                float tip = u < 0.16f ? Mathf.Sqrt(Mathf.Max(0.02f, 1 - (1 - u / 0.16f) * (1 - u / 0.16f))) : u > 0.70f ? 1 - (u - 0.70f) * 1.1f : 1;   // round where the brush lands, ragged where it lifts
                float side = Mathf.SmoothStep(0, 1, (1 - Mathf.Abs(v) / tip - 0.05f) / 0.22f + (br - 0.5f) * 0.7f);
                float a = ends * side * Mathf.Lerp(0.72f, 1f, Mathf.Clamp01(br * 1.6f)), hgt = Mathf.Clamp01(0.30f + 0.48f * br + 0.30f * Mathf.SmoothStep(0.45f, 0.95f, Mathf.Abs(v)) - 0.12f * u);
                px[(q * S + y) * W + x] = new Color32(B(a), B(hgt), 0, 255);
            }
            var t = new Texture2D(W, H, TextureFormat.RGBA32, true, true) { name = "PaintStrokes", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            t.SetPixels32(px); t.Apply(true, true); return t;
        }
    }
}
