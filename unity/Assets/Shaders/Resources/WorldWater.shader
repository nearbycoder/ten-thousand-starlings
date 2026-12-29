Shader "Starlings/World/Water"
{
    HLSLINCLUDE
    #pragma target 3.0
    #include "Assets/Shaders/Painted.hlsl"
    TEXTURE2D(_ReflTex); SAMPLER(sampler_ReflTex); TEXTURE2D(_ShoreTex); SAMPLER(sampler_ShoreTex);
    float4x4 _ReflVP; float4 _ReflPar;    // x = live, y roughness, z texel, w lod bias
    float4 _WaterPar;    // swell, foam, dab scale, near z
    float4 _ShoreRect;   // x0, z0, 1/w, 1/h     Shore: R = something stands here, G = ground nearby
    float4 _SkySun; float4 _SkyMid;
    #define RINGS 10
    float4 _Rings[RINGS]; float _RingCount;  // x, z, radius, strength
    float SwellH(float2 p, out float2 g)
    {
        float t = _PaintTime; float a = _WaterPar.x; float2 k1 = float2(0.16, -0.24), k2 = float2(-0.09, -0.41), k3 = float2(0.38, -0.62);
        float p1 = dot(p, k1) + t * 0.9, p2 = dot(p, k2) + t * 1.25 + 1.7, p3 = dot(p, k3) + t * 1.8 + 4; float s1 = sin(p1), s2 = sin(p2), s3 = sin(p3);
        g = a * (0.36 * cos(p1) * k1 + 0.22 * cos(p2) * k2 + 0.08 * cos(p3) * k3); return a * (0.36 * s1 + 0.22 * s2 + 0.08 * s3);
    }
    /// What the water shows at world point p. roughness widens the dabs
    float3 Mirror(float3 p, float2 tilt)
    {
        float4 h = mul(_ReflVP, float4(p.x, 0, p.z, 1)); float2 uv = h.xy / h.w * 0.5 + 0.5; uv += float2(tilt.x * 0.55, tilt.y) ; uv = float2(1 - abs(1 - abs(uv.x)), clamp(uv.y, 0.004, 0.996));
        return SAMPLE_TEXTURE2D_LOD(_ReflTex, sampler_ReflTex, uv, 0).rgb;
    }
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest+20" "RenderType" = "Opaque" }
        Pass
        {
            Name "Water" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float3 p : POSITION) { V o; o.ws = TransformObjectToWorld(p); float2 g; o.ws.y += SwellH(o.ws.xz, g) * exp(-max(o.ws.z, 0) * 0.02); o.pos = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 p = i.ws; float3 toEye = _WorldSpaceCameraPos - p; float dist = length(toEye); float3 V0 = toEye / dist;
                float t = _PaintTime; float2 g; SwellH(p.xz, g);
                // three weights of brush: the dabs are the ripples
                float sc = _WaterPar.z; float2 q = p.xz * float2(0.030, 0.085) * sc;
                float4 d1 = PDabs(q + float2(t * 0.0060, -t * 0.0105)), d2 = PDabs(q * 0.37 + float2(-t * 0.0036, -t * 0.0050) + 0.41), d3 = PDabs(q * 2.3 + float2(t * 0.013, -t * 0.020) + 0.17);
                float2 rip = ((d1.rg - 0.5) * 0.55 + (d2.rg - 0.5) * 0.65 + (d3.rg - 0.5) * 0.28) * 2; float calm = PNoise(p.xz * float2(0.006, 0.017) + float2(t * 0.0012, 0)).r; float br = _ReflPar.y * lerp(0.35, 1.35, smoothstep(0.35, 0.65, calm)) * lerp(1, 0.7, 1 - LAB_ROUGH);
                float ringF = 0;
                [loop] for (int k = 0; k < (int)_RingCount; k++) { float2 rd = (p.xz - _Rings[k].xy) * float2(1, 0.8); float rr = length(rd); float w = rr - _Rings[k].z; float e = exp(-w * w * 5) * _Rings[k].w; rip += rd / (rr + 0.05) * e * sin(w * 9) * 2.4; ringF += e * step(0.62, d1.a) * 0.7; }
                float2 tilt = rip * br * LAB_NORMAL + g * 1.1;
                float3 n = normalize(float3(-tilt.x * 0.30, 1, -tilt.y * 0.30)); float ndv = saturate(dot(n, V0));
                float fre = 0.06 + 0.94 * pow(1 - ndv, 3.2); fre = lerp(0.40, 1, fre);
                float persp = saturate(24 / dist); 
                float3 refl = Mirror(p, tilt * float2(0.030, 0.072) * lerp(0.55, 1.15, persp));
                refl = lerp(lerp(_SkyMid.rgb, _SkyHor.rgb, saturate(1 - V0.y * 1.6)) * 0.8, refl, LAB_REFL * _ReflPar.x);
                // depth: what the water is when it is not a mirror
                float2 sh = SAMPLE_TEXTURE2D(_ShoreTex, sampler_ShoreTex, (p.xz - _ShoreRect.xy) * _ShoreRect.zw).rg;
                float3 deep = _WaterTint.rgb * (0.55 + 0.75 * d2.a) * (0.7 + 0.6 * d1.b); deep = lerp(deep, deep * 1.5 + float3(0.030, 0.026, 0.014), sh.g * 0.7);
                deep += _WaterTint.rgb * _SunCol.rgb * 0.10 * saturate(g.y * 3.2 + 0.2) * _WaterPar.x * LAB_SSS;      // light through the back of a wave
                float cau = CausticNet(p.xz * float2(0.55, 0.9)) * LAB_CAUST; deep += deep * cau * (0.35 + 1.6 * sh.g) * (_SunCol.rgb * 0.5 + _SkyHor.rgb * 0.5);
                float3 c = lerp(deep, refl, fre);
                // the road of light
                float fl = FlockShadow(p); float shd = lerp(1, SunShadow(p + float3(tilt.x * 1.6, 0, tilt.y * 2.4)), 0.75) * fl;   // the ripples break the edge of a shadow
                float2 rn = tilt * float2(0.55, 0.30) * LAB_NORMAL; float3 R = reflect(-V0, normalize(float3(-rn.x * 0.42, 1, -rn.y * 0.42))); float3 L = normalize(float3(_SunDir.x, max(_SunDir.y, 0.045), _SunDir.z));
                float2 off = float2((R.x / max(R.z, 0.2) - L.x / L.z), (R.y / max(R.z, 0.2) - L.y / L.z)); float road = exp(-dot(off * float2(8.5, 3.4), off * float2(8.5, 3.4)));
                float glint = smoothstep(0.55, 0.95, d3.a * 0.5 + d1.a * 0.5 + road * 0.35); c += _SunCol.rgb * road * (0.06 + 0.95 * glint) * shd * (0.5 + 0.5 * persp + 0.3);
                c *= lerp(1, shd, 0.42);
                // things standing in water darken it at the foot
                c *= lerp(1, 1 - 0.48 * sh.r, LAB_AO);
                // foam: broken white dabs on crests, at the feet of things and along the shore
                float crest = smoothstep(0.16, 0.42, g.y * 1.4 + (d2.b - 0.5) * 0.35) * saturate(_WaterPar.x * 1.6); float lap = saturate(sh.r * 1.25 + sh.g * 0.9 * (0.6 + 0.4 * sin(t * 0.8 + p.x * 0.35 + d2.a * 3)));
                float fm = saturate(crest * 0.8 + lap * 0.75) * _WaterPar.y; float foam = smoothstep(0.60, 0.72, fm * 0.75 + d1.a * 0.32 + (d1.b - 0.5) * 0.25) + saturate(ringF) * 0.6;
                float skim = FlockDensity(float2(p.x, 0.9)) * exp(-p.z * p.z * 0.03); foam += smoothstep(0.62, 0.8, d3.a * 0.7 + skim * 0.55) * skim;
                float3 fc = (_AmbTop.rgb * 0.95 + _SunCol.rgb * 0.16 * shd + _SkyHor.rgb * 0.22) * (0.75 + 0.45 * d1.b); c = lerp(c, fc, saturate(foam) * 0.85);
                // ridge light on the dabs themselves
                c *= 1 + (d1.b - 0.5) * 0.20 * LAB_NOISE; c += _Flash.x * float3(0.10, 0.13, 0.2) * (0.4 + d1.a);
                // let the far water melt into the haze
                float3 fp = p; fp.y = 1.5; float f = FogAmount(fp); c = lerp(c, FogColour(p), f * 0.80);
                return float4(PaintFinish(c, i.pos.xy), 1);
            }
            ENDHLSL
        }
    }
}
