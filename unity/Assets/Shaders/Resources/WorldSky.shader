Shader "Starlings/World/Sky"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry+480" "RenderType" = "Background" }
        Pass
        {
            Name "Sky" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off ZTest LEqual
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "SkyPaint.hlsl"
            TEXTURE2D(_SkyCanvas); SAMPLER(sampler_SkyCanvas); TEXTURE2D(_SkyRidge); SAMPLER(sampler_SkyRidge);
            float4 _CanvasRect; float4 _SkyCanvas_TexelSize;
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float3 p : POSITION)
            {
                V o; o.ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(o.ws);
                #if UNITY_REVERSED_Z
                o.pos.z = o.pos.w * 1e-6;
                #else
                o.pos.z = o.pos.w * 0.999999;
                #endif
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                float3 d = i.ws - _WorldSpaceCameraPos; float2 q = d.xy / max(d.z, 1e-3);
                float2 u = (q - _CanvasRect.xy) / (_CanvasRect.zw - _CanvasRect.xy); u.x = 1 - abs(1 - abs(u.x)); u.y = clamp(1 - abs(1 - abs(u.y)), 0.002, 0.995);
                float2 e = _SkyCanvas_TexelSize.xy * 1.3;
                float3 c = SAMPLE_TEXTURE2D_LOD(_SkyCanvas, sampler_SkyCanvas, u, 0).rgb;
                float4 r = SAMPLE_TEXTURE2D_LOD(_SkyRidge, sampler_SkyRidge, u, 0);
                float hx = SAMPLE_TEXTURE2D_LOD(_SkyRidge, sampler_SkyRidge, u + float2(e.x, 0), 0).r, hy = SAMPLE_TEXTURE2D_LOD(_SkyRidge, sampler_SkyRidge, u + float2(0, e.y), 0).r;
                float2 g = float2(hx - r.r, hy - r.r) * LAB_NORMAL;
                // fine bristle marks inside each stroke, turned with the stroke's own number so nothing tiles
                float a = (r.b - 0.5) * 1.4; float2 bq = float2(q.x * cos(a) - q.y * sin(a), q.x * sin(a) + q.y * cos(a)) + r.b * 7;
                float bris = PNoise(bq * float2(3.2, 26)).g - 0.5; g.y += bris * 0.045 * LAB_NORMAL * LAB_NOISE; c *= 1 + bris * 0.07 * LAB_NOISE;
                if (LAB_NOISE < 0.5) { c = 0; for (int k = -4; k <= 4; k++) for (int m = -2; m <= 2; m++) c += SAMPLE_TEXTURE2D_LOD(_SkyCanvas, sampler_SkyCanvas, u + float2(k * 0.045, m * 0.018), 0).rgb / 45; g = 0; }     // the lab: the same colours with no hand in them
                float2 to = _SkySun.xy - q; float dist = length(to); to /= dist + 1e-3;
                // ridges of paint catch the low sun
                float rel = dot(g, -to); float near = exp(-dist * 2.6);
                c *= 1 + clamp(rel * 2.2, -0.35, 0.5) * (0.45 + 0.8 * near);
                c += _SkyGlow.rgb * pow(saturate(rel * 5.5), 2) * near * 0.35;
                float clear = 1 - r.g;
                // sun or moon: a thick disc, wheeled on with the brush
                float2 sd = q - _SkySun.xy; float ang = atan2(sd.y, sd.x), sr = length(sd);
                float wob = (PNoise(float2(ang * 0.32 + 0.2, sr * 6)).g - 0.5) * 0.12; float R = max(_SkySun.z, 1e-4);
                float disc = smoothstep(1.06, 0.90, sr / R + wob) * step(0.002, _SkySun.z) * (1 - 0.82 * smoothstep(0.35, 0.95, r.g) * (1 - 0.3 * _SkySun.w));
                float3 sc = _SunCol.rgb * lerp(3.2, 1.05, _SkySun.w) * (0.86 + 0.30 * PNoise(float2(ang * 0.5, sr / R * 0.8)).g);
                if (_SkySun.w > 0.5) { float2 m = sd / R; float mare = smoothstep(0.42, 0.62, PNoise(m * 0.13 + 0.62).r) * 0.38; sc *= 1 - mare; }
                c = lerp(c, sc, disc);
                c += _SkyGlow.rgb * exp(-max(sr - R, 0) * 30) * (1 - disc) * lerp(0.35, 0.5, _SkySun.w) * step(0.002, _SkySun.z);
                // stars: small dabs that come out one by one
                if (_SkyPar.y > 0.01 && q.y > 0.0)
                {
                    float2 sp = q * 64; float2 id = floor(sp), f = frac(sp) - 0.5; float h = PHash(id), h2 = PHash(id + 71.3); float2 off = (float2(PHash(id + 13), PHash(id + 29)) - 0.5) * 0.7; f -= off; f = float2(f.x * 0.8 + f.y * 0.6 * (h2 - 0.5), f.y);
                    float mag = pow(saturate((h - 0.62) / 0.38), 5); float on = step(0.62, h) * smoothstep(h2 * 0.85, h2 * 0.85 + 0.12, _SkyPar.y * 1.1);
                    float tw = 0.75 + 0.25 * sin(_PaintTime * (1.2 + h2 * 2.6) + h * 90); float rad = 0.028 + 0.070 * mag; float s = exp(-dot(f, f) / (rad * rad)) + mag * 0.10 * exp(-abs(f.x) * 30) * exp(-abs(f.y) * 8) + mag * 0.10 * exp(-abs(f.y) * 30) * exp(-abs(f.x) * 8);
                    c += s * on * tw * clear * smoothstep(0.01, 0.12, q.y) * lerp(float3(0.75, 0.85, 1.1), float3(1.15, 0.95, 0.75), h2) * (0.35 + 2.4 * mag);
                }
                // haze pools at the horizon
                float hz = exp(-max(q.y, 0) * 26) * LAB_FOG; c = lerp(c, FogColour(i.ws) * 1.12, hz * 0.55);
                return float4(PaintFinish(c, i.pos.xy), 1);
            }
            ENDHLSL
        }
    }
}
