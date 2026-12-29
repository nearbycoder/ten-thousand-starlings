// One dry brush stroke dragged behind each fast bird. See FlockView.cs.
Shader "Starlings/BirdSmear"
{
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+20" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode" = "UniversalForward" }
            Cull Off ZWrite Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Assets/Shaders/BirdCommon.hlsl"
            struct A { float3 p : POSITION; float2 s : TEXCOORD1; };
            struct V { float4 cs : SV_POSITION; float3 uv : TEXCOORD0; float3 ws : TEXCOORD1; float4 c : TEXCOORD2; };
            V Vert(A i)
            {
                V o = (V)0; o.cs = float4(0, 0, -10, 1);
                if (i.s.x > _BirdCount - 0.5) return o;
                Bird b = ReadBird(i.s.x); float sp = length(b.vel.xy); if (b.glide > 1.5 || sp < 5) return o;
                float ppu = PixelsPerUnitAt(b.pos), span = b.span * _KindShape[b.kind].x, px = span * ppu; if (px < 7) return o;
                float2 d = b.vel.xy / sp, q = float2(-d.y, d.x); float fast = smoothstep(5, 15, sp);
                float len = span * (0.35 + 1.15 * fast), wid = span * lerp(0.20, 0.13, i.p.y) * (0.8 + 0.4 * b.seed);
                float3 w = b.pos; w.xy += -d * (span * 0.12 + len * i.p.y) + q * wid * i.p.x; w.z += 0.02;
                float behind = BehindLuma(b.pos), lift = smoothstep(0.038, 0.022, behind * (0.82 + 0.36 * b.seed));
                float3 col = lerp(float3(0.018, 0.014, 0.018), _SkyHor.rgb * 0.30 + _AmbTop.rgb * 0.25, lift);
                if (b.kind == K_WHITE || b.kind == K_GULL) col = _SkyHor.rgb * 0.8; 
                float dens = saturate(FlockDensity(b.pos.xy));
                o.c = float4(col, fast * lerp(0.13, 0.30, smoothstep(14, 60, px)) * (1 - 0.7 * dens));
                o.uv = float3(i.p.x, i.p.y, b.seed * 17 + floor(b.wing * 0.0)); o.ws = w; o.cs = TransformWorldToHClip(w); return o;
            }
            float4 Frag(V i) : SV_Target
            {
                float t = i.uv.y, x = i.uv.x; float hair = PNoiseLod(float2(x * 0.11 + i.uv.z, t * 0.035 + i.uv.z * 0.3), 0).g;
                float a = saturate(1 - abs(x) * 1.05) * smoothstep(0, 0.10, t) * (1 - t) * (1 - t); a *= lerp(1, smoothstep(0.32, 0.62, hair + (1 - t) * 0.22), LAB_NOISE);
                a *= i.c.a; float3 c = ApplyFog(i.c.rgb, i.ws); return float4(c * a, a);
            }
            ENDHLSL
        }
    }
}
