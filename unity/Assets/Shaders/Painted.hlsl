#ifndef STARLINGS_PAINTED_INCLUDED
#define STARLINGS_PAINTED_INCLUDED
// The shared paint box. Include this (it brings URP Core and Shadows with it):   #include "Assets/Shaders/Painted.hlsl"
// For soft shadows add to the forward pass:
//   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
//   #pragma multi_compile_fragment _ _SHADOWS_SOFT
// Usual fragment:  float3 c = PaintedLight(albedo, nWS, rough, ao, translucency, posWS);  c = ApplyFog(c, posWS);  return float4(PaintFinish(c, i.positionCS.xy), a);
// All colours are linear HDR. Exposure and ACES happen in post, so never multiply by _Exposure yourself.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

// ---- Globals, set every frame by WorldView ----
float4 _SunDir;       // xyz towards the sun or moon (it stands BEHIND the picture, +z), w = disc size
float4 _SunCol;       // rgb light colour times strength, a = 0 sun .. 1 moon
float4 _AmbTop, _AmbBot, _SkyHor, _SkyZen, _FogCol, _WaterTint;
float4 _LampCol;      // rgb lamp light, a = how many lamps are lit 0..1
float4 _FogParams;    // density, height falloff, start z, max
float _Exposure, _Dusk, _PaintTime;
float4 _Lab0, _Lab1, _Lab2;
float4 _FlockRect;    // x0, y0, width, height of the density field
float4 _FlockWave;    // the black wave: x, y, radius now, strength
float4 _Flash;        // lightning: x strength 0..1, y world x of the bolt
float4 _Wind;         // x strength, y gust phase, z flock wind strength
#define LAB_NOISE  _Lab0.x
#define LAB_NORMAL _Lab0.y
#define LAB_ROUGH  _Lab0.z
#define LAB_AO     _Lab0.w
#define LAB_SHADOW _Lab1.x
#define LAB_SSS    _Lab1.y
#define LAB_REFL   _Lab1.z
#define LAB_CAUST  _Lab1.w
#define LAB_RIM    _Lab2.x
#define LAB_FOG    _Lab2.y
#define LAB_BLOOM  _Lab2.z
#define LAB_ACES   _Lab2.w

#define MAX_LAMPS 48
float4 _LampPos[MAX_LAMPS];   // xyz, radius. The act's lamps in fixed order (cards know which ones are near them)
float4 _LampRgb[MAX_LAMPS];   // rgb, already dimmed and flickering
float _LampCount;
float4 _NearPos[4];           // the four lamps nearest the flock: what birds and small things should use
float4 _NearRgb[4];
float4 _LightDir;             // towards the light that casts shadows: like _SunDir but never too low

TEXTURE2D(_PaintNoise); SAMPLER(sampler_PaintNoise);   // tiling. R soft clouds, G finer clouds, B grain, A caustic net
TEXTURE2D(_PaintDabs);  SAMPLER(sampler_PaintDabs);    // tiling horizontal brush dabs. RG tilt -1..1 (0.5 centred), B ridge height, A random per dab
TEXTURE2D(_FlockTex);   SAMPLER(sampler_FlockTex);     // flock density

// ---- Noise ----
float PHash(float2 p) { float3 q = frac(p.xyx * float3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
float PHash1(float n) { return frac(sin(n * 12.9898) * 43758.547); }
float4 PNoise(float2 p) { return SAMPLE_TEXTURE2D(_PaintNoise, sampler_PaintNoise, p); }                 // p in tiles
float4 PNoiseLod(float2 p, float lod) { return SAMPLE_TEXTURE2D_LOD(_PaintNoise, sampler_PaintNoise, p, lod); }
float4 PDabs(float2 p) { return SAMPLE_TEXTURE2D(_PaintDabs, sampler_PaintDabs, p); }

// ---- Flock ----
float FlockDensity(float2 p) {
    float2 uv = (p - _FlockRect.xy) / max(_FlockRect.zw, 1e-3);
    float2 e = saturate(min(uv, 1 - uv) * 8);
    return SAMPLE_TEXTURE2D_LOD(_FlockTex, sampler_FlockTex, saturate(uv), 0).r * e.x * e.y;
}
/// 1 = open light, about 0.35 = under the thick of the flock. Works on water, ground and cards.
float FlockShadow(float3 p) {
    float2 q;
    if (p.z < 0) q = p.xy + _SunDir.xy * (-p.z / max(_SunDir.z, 0.2));
    else q = p.xy + float2(-_SunDir.x * 0.35, 0.22) * p.z;
    float s = 1.2 + abs(p.z) * 0.12 + _FlockRect.w * 0.03;
    float d = FlockDensity(q) * 0.4 + (FlockDensity(q + float2(s, s * 0.4)) + FlockDensity(q + float2(-s, s * 0.3)) + FlockDensity(q + float2(s * 0.2, s * 1.4))) * 0.2;
    float up = FlockDensity(float2(p.x, max(p.y, 0) + _FlockRect.w * 0.35 + _FlockRect.y * 0.5)) * exp(-p.y * 0.15);   // the sky they hide overhead
    d = saturate(max(d, up * 0.6) * 1.35);
    return lerp(1, 1 - 0.62 * d * exp(-max(p.z, 0) * 0.02), LAB_SHADOW);
}

// ---- Sun shadow (URP main light) ----
float SunShadow(float3 posWS) {
#if defined(_MAIN_LIGHT_SHADOWS) || defined(_MAIN_LIGHT_SHADOWS_CASCADE)
    float4 sc = TransformWorldToShadowCoord(posWS, false);
    float s = SampleMainLightRealtimeShadow(sc, false);
    s = lerp(s, 1, GetMainLightShadowFade(posWS));
    return lerp(1, s, LAB_SHADOW);
#else
    return 1;
#endif
}

// ---- Caustics: rippling light thrown up from the water ----
float CausticNet(float2 p) {
    float t = _PaintTime;
    float2 w = PNoise(p * 0.21 + t * 0.008).rg - 0.5;
    float a = PNoise(p * 0.17 + w * 0.10 + float2(t * 0.016, t * 0.011)).a;
    float b = PNoise(p * 0.13 - w * 0.12 + float2(-t * 0.013, t * 0.017) + 0.37).a;
    return pow(saturate(min(a, b) * 1.9), 2.2) * 2.6;
}
/// Light to ADD (multiply by albedo). Strong on undersides and faces near the water line.
float3 Caustics(float3 posWS, float3 nWS) {
    float h = max(posWS.y, 0);
    float m = exp(-h * 0.85) * saturate(0.75 - nWS.y * 0.9) * LAB_CAUST;
    if (m < 0.004) return 0;
    float2 p = float2(posWS.x + posWS.z * 0.6, posWS.y * 1.25 + posWS.z * 0.35);
    return CausticNet(p) * m * (_SunCol.rgb * 0.22 + _SkyHor.rgb * 0.36 + _LampCol.rgb * _LampCol.a * 0.03);
}

// ---- Lamps ----
float3 LampOne(float4 lamp, float3 rgb, float3 posWS, float3 nWS) {
    float3 d = lamp.xyz - posWS; float r2 = dot(d, d); float R = max(lamp.w, 0.01);
    float f = saturate(1 - r2 / (R * R * 4)); f = f * f / (1 + r2 * 6 / (R * R));
    return rgb * (f * saturate(dot(nWS, d * rsqrt(r2 + 1e-4)) * 0.6 + 0.4));
}
float3 LampAt(int i, float3 posWS, float3 nWS) { return LampOne(_LampPos[i], _LampRgb[i].rgb, posWS, nWS); }
/// Light from the four lamps nearest the flock.
float3 LampNear(float3 posWS, float3 nWS) {
    return LampOne(_NearPos[0], _NearRgb[0].rgb, posWS, nWS) + LampOne(_NearPos[1], _NearRgb[1].rgb, posWS, nWS) + LampOne(_NearPos[2], _NearRgb[2].rgb, posWS, nWS) + LampOne(_NearPos[3], _NearRgb[3].rgb, posWS, nWS);
}
float3 LampLight(float3 posWS, float3 nWS, int from, int count) { return LampNear(posWS, nWS); }   // older name, same thing

// ---- The light on paint ----
struct PaintedSurface { float3 albedo; float3 normalWS; float roughness; float ao; float trans; float3 posWS; float shadow; float spec; };
float3 PaintedLightEx(PaintedSurface s, float3 lamps) {
    float3 V = normalize(_WorldSpaceCameraPos - s.posWS);
    float3 L = _SunDir.xyz, N = s.normalWS;
    float ao = lerp(1, s.ao * (0.5 + 0.5 * s.ao), LAB_AO), rough = lerp(0.7, s.roughness, LAB_ROUGH);
    float fl = FlockShadow(s.posWS), sh = s.shadow * fl;
    float3 sky = lerp(_AmbBot.rgb, _AmbTop.rgb, N.y * 0.5 + 0.5) * ao * lerp(1, fl, 0.6);
    float nl = dot(N, L);
    float dif = saturate(nl * 0.78 + 0.22); dif *= dif;
    // The glow round the low sun wraps forward and rakes the ridges of paint
    float3 G = normalize(float3(L.x * 1.6 + 0.0001, L.y * 0.6 + 0.55, -0.45));
    float rake = saturate(dot(N, G)); rake *= rake;
    float3 c = s.albedo * (sky + _SunCol.rgb * (dif * sh * ao + rake * 0.27 * lerp(1, fl, 0.7) * lerp(0.45, 1, s.shadow) * ao) + lamps * lerp(1, ao, 0.5));
    // Light through reeds, leaves, cloth
    float back = saturate(dot(-V, L) * 0.5 + 0.5); back *= back;
    // (dark against the light: only the thin, open parts let it through, and never as bright as the sky behind)
    float thin = ao * ao * lerp(0.35, 1, saturate(1 - abs(N.z)));
    float3 thru = (s.albedo * 0.55 + s.albedo * s.albedo * 0.5) * _SunCol.rgb * (s.trans * (0.09 + 1.05 * back * back) * thin * sh * LAB_SSS);
    float lid = max(dot(_SkyHor.rgb, float3(0.3, 0.6, 0.1)) * 0.55, 0.02); thru *= lid / (lid + dot(thru, float3(0.3, 0.6, 0.1))); c += thru;
    // Gloss
    float3 H = normalize(L + V); float a = max(rough * rough, 0.02), nh = saturate(dot(N, H));
    float dn = nh * nh * (a * a - 1) + 1; float D = a * a / (dn * dn * 3.14159);
    float fre = pow(1 - saturate(dot(N, V)), 4);
    float3 shine = _SunCol.rgb * min(D, 12) * (0.04 + 0.5 * fre) * saturate(nl) * sh * s.spec * ao;
    float wet = (1 - rough) * (1 - rough) * ao * s.spec;
    shine += (lerp(_SkyHor.rgb, _AmbTop.rgb, saturate(N.y) * 0.6) * (0.10 + 0.75 * fre) + lamps * 0.45) * wet;     // slates, wet stone and mud hold the sky and the lamps; dry things do not
    // Rim: the bright edge a backlit thing has
    float rim = pow(1 - saturate(dot(N, V)), 3) * saturate(0.45 + nl * 0.8) * LAB_RIM;
    shine += (_SunCol.rgb * 0.80 * sh + _SkyHor.rgb * 0.42) * rim * (0.26 + s.albedo) * lerp(0.15, 1, ao) * lerp(1, 0.35, saturate(s.trans));
    // the two together stay a brush line of light, not a white outline. Flat ground and wet stone (N up) may still blaze
    float top = max(dot(_SkyHor.rgb, float3(0.3, 0.6, 0.1)) * 0.75, 0.05), sl = dot(shine, float3(0.3, 0.6, 0.1)); c += shine * lerp(top / (top + sl), 1, smoothstep(0.6, 0.95, N.y));
    c += _Flash.x * (s.albedo * 1.6 + 0.12) * float3(0.75, 0.82, 1.0) * saturate(0.4 + N.y * 0.4 + rim);
    return c;
}
float3 PaintedLight(PaintedSurface s) { return PaintedLightEx(s, LampNear(s.posWS, s.normalWS)); }
/// The short way. shadow comes from SunShadow when the keywords are there.
float3 PaintedLight(float3 albedo, float3 nWS, float roughness, float ao, float trans, float3 posWS) {
    PaintedSurface s; s.albedo = albedo; s.normalWS = nWS; s.roughness = roughness; s.ao = ao; s.trans = trans; s.posWS = posWS; s.shadow = SunShadow(posWS); s.spec = 1;
    return PaintedLight(s);
}

// ---- Fog. It thickens with distance BEHIND the flock plane, so the flock itself stays clear at any zoom ----
float FogAmount(float3 posWS) {
    float d = max(0, posWS.z - _FogParams.z);
    float h = exp(-max(posWS.y, 0) * _FogParams.y);
    float drift = 1;
    if (LAB_NOISE > 0.5) drift = 0.72 + 0.56 * PNoiseLod(float2(posWS.x * 0.006 + _PaintTime * 0.0035 + posWS.z * 0.013, posWS.y * 0.016 + posWS.z * 0.003), 0).r;
    float f = 1 - exp(-d * _FogParams.x * (0.32 + 0.95 * h) * drift);
    return min(f, _FogParams.w) * LAB_FOG;
}
float3 FogColour(float3 posWS) {
    float3 v = normalize(posWS - _WorldSpaceCameraPos);
    float s = saturate(dot(v, _SunDir.xyz)); s *= s; s *= s; float s2 = s * s; s2 *= s2;
    return _FogCol.rgb + _SunCol.rgb * (0.05 * s + 0.16 * s2 * s2) + _Flash.x * float3(0.20, 0.24, 0.34);
}
float3 ApplyFog(float3 col, float3 posWS) { return lerp(col, FogColour(posWS), FogAmount(posWS)); }

// ---- Canvas: weave and pigment grain, in screen space, laid over everything painted. pixel = SV_POSITION.xy ----
float3 PaintFinish(float3 col, float2 pixel) {
    float2 p = pixel * (1080.0 / max(_ScreenParams.y, 1));
    float weave = (sin(p.x * 1.9) * sin(p.y * 1.9 + sin(p.x * 0.05) * 2)) * 0.012;
    float g = (PNoiseLod(p / 256.0, 0).b - 0.5) * 0.05;
    return max(col * (1 + (weave + g) * LAB_NOISE), 0);
}
#endif
