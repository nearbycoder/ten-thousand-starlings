#ifndef STARLINGS_SKYPAINT_INCLUDED
#define STARLINGS_SKYPAINT_INCLUDED
#include "Assets/Shaders/Painted.hlsl"
// The idea of the sky, before any brush touches it. q = direction / direction.z : x right, y up. The visible part is about |x| < 0.5, y 0..0.4
float4 _SkyMid, _SkyGlow, _CloudLit, _CloudDark;
float4 _SkyPar;      // cloud cover, stars, aurora, storm darkness 0..1
float4 _SkySun;      // sun in q space x,y, disc size, moon 0..1
float4 _SkyShape;    // act cloud character: stretch, scale, billow, seed
float CloudBody(float2 q) {
    float t = _PaintTime * 0.0011;
    float per = 1 / (0.16 + max(q.y, 0) * 1.5);                    // clouds shrink towards the horizon
    float2 p = float2(q.x * per * 0.42 + _SkyShape.w, per * 0.62) * _SkyShape.y;
    p.x = p.x / _SkyShape.x + t;
    float2 w = PNoiseLod(p * 0.37 + 0.31 + t * 0.4, 0).rg - 0.5;
    float a = PNoiseLod(p * 0.55 + w * 0.20 * _SkyShape.z, 0).r, b = PNoiseLod(p * 1.55 + w * 0.34 * _SkyShape.z + 0.5, 0).g;
    return a * 0.68 + b * 0.32;
}
float Aurora(float2 q) {                                             // hung curtains of wet green and rose
    float t = _PaintTime; float cx = q.x * 1.25 + (PNoiseLod(float2(q.x * 0.30 + t * 0.0016, 0.7), 0).r - 0.5) * 0.9 + q.y * 0.25; float fold = PNoiseLod(float2(cx * 0.62 + t * 0.0012, 0.2 + q.y * 0.08), 0).r, fine = PNoiseLod(float2(cx * 1.9 - t * 0.002, 0.6), 0).g;
    return smoothstep(0.42, 0.72, fold) * smoothstep(0.15, 0.62, fine + 0.06) * smoothstep(0.06, 0.12, q.y) * exp(-max(q.y - 0.12, 0) * 4.2);
}
float2 SkyFlow(float2 q) {
    float2 d = q - _SkySun.xy; float r = length(d) + 1e-4;
    float n = PNoiseLod(float2(q.x * 0.55 + _SkyShape.w, q.y * 1.1) + _PaintTime * 0.0006, 0).r - 0.5;
    float a = n * 2.1 * saturate(0.25 + q.y * 3.2) + 0.10;
    float2 f = float2(cos(a), sin(a));
    float2 s = float2(-d.y, d.x) / r; if (s.x < 0) s = -s;         // strokes wheel round the sun
    f = normalize(lerp(f, s, 0.75 * exp(-r * r * 26)));
    if (_SkyPar.z > 0.01) { float v = _SkyPar.z * saturate(Aurora(q) * 2.2); f = normalize(lerp(f, float2(0.12 * sin(q.x * 9), 1), v)); }
    return f;
}
float3 SkyPaint(float2 q, out float cover, out float detail) {
    float y = max(q.y, 0); float2 d = q - _SkySun.xy; d.y *= 1.25; float r = length(d);
    float3 c = lerp(_SkyHor.rgb, _SkyMid.rgb, smoothstep(0.0, 0.17, y + (PNoiseLod(float2(q.x * 0.6, 0.1), 0).r - 0.5) * 0.05)); c = lerp(c, _SkyZen.rgb, smoothstep(0.12, 0.50, y));
    float glow = exp(-r * 9.0) * 0.85 + exp(-r * 3.4) * 0.34 + exp(-abs(q.y - _SkySun.y * 0.4) * 20) * exp(-abs(d.x) * 2.4) * 0.35;
    c += _SkyGlow.rgb * glow * lerp(1, 0.62, _SkySun.w);
    float n = CloudBody(q); float th = 1 - _SkyPar.x;
    cover = smoothstep(th - 0.05, th + 0.20, n) * smoothstep(-0.02, 0.05, q.y);
    // lit from the low sun: compare thickness here with thickness a little nearer the sun
    float2 to = normalize(_SkySun.xy - q + float2(1e-4, -0.02)); float n2 = CloudBody(q + to * lerp(0.012, 0.035, saturate(y * 3)));
    float lit = saturate(0.5 + (n - n2) * 5.5); lit = lerp(lit, 1, saturate(exp(-r * 6) * 0.5));
    float edge = 1 - saturate((n - th) * 4.2);                       // thin edges glow
    float3 litc = lerp(_CloudLit.rgb, _SkyMid.rgb * 1.25 + _CloudLit.rgb * 0.12, smoothstep(0.09, 0.36, y) * 0.85 * (1 - exp(-r * 5)));   // only the low clouds hold the fire
    float3 cl = lerp(_CloudDark.rgb, litc, saturate(lit * 0.75 + edge * 0.38 - 0.12) * lerp(1, 0.55, saturate((y - 0.18) * 2.2)));
    cl += _SkyGlow.rgb * (exp(-r * 6.5) * edge * 0.9);
    c = lerp(c, cl, cover * 0.94);
    c = lerp(c, c * float3(0.34, 0.38, 0.52), _SkyPar.w * smoothstep(0.03, 0.22, y));
    if (_SkyPar.z > 0.01) { float au = _SkyPar.z * Aurora(q) * (1 - cover * 0.5); c = c * (1 - 0.72 * saturate(au * 1.6)) + au * lerp(float3(0.015, 0.62, 0.33), float3(0.42, 0.06, 0.62), smoothstep(0.12, 0.34, y + (n - 0.5) * 0.10)); }
    c += _Flash.x * float3(0.35, 0.42, 0.62) * (0.25 + cover);
    detail = saturate(cover * (1 - cover) * 4 + exp(-r * 12)); return c;
}
#endif
