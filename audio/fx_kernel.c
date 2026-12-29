// The one loop that is too slow for numpy: drop many short grains on a stereo canvas, each at its own moment, pitch, loudness and side.
#include <math.h>
#include <stdint.h>
void scatter(float *L, float *R, int64_t n, const float *bank, int64_t glen, int64_t m, const double *at, const int32_t *which, const float *gl, const float *gr, const float *rate)
{
    for (int64_t i = 0; i < m; i++) {
        const float *g = bank + (int64_t)which[i] * glen; double t = at[i]; int64_t s = (int64_t)floor(t); float fr = (float)(t - s), r = rate[i], a = gl[i], b = gr[i];
        int64_t k = (int64_t)((glen - 2) / r); if (s < 0 || s + k >= n) { if (s + k < 0 || s >= n) continue; }
        float *pl = L + s, *pr = R + s; float p = (1.f - fr) * r;
        for (int64_t j = 0; j < k; j++, p += r) { int64_t q = s + j; if (q < 0) continue; if (q >= n) break; int64_t ip = (int64_t)p; float f = p - ip, v = g[ip] + (g[ip + 1] - g[ip]) * f; pl[j] += v * a; pr[j] += v * b; }
    }
}
