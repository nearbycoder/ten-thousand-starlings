// Owned by the flow agent. The last picture as wet paint, brushed away in broad slanting strokes (Game/Flow/Curtain.cs).
Shader "Starlings/Curtain"
{
    Properties { _Pic ("Picture", 2D) = "black" {} _Prog ("Progress", Float) = 0 _Plain ("Plain", Float) = 0 _Seed ("Seed", Float) = 0 _Asp ("Aspect", Float) = 1.78 _Calm ("Calm", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Overlay+500" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Curtain" Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Pic); SAMPLER(sampler_Pic);
            CBUFFER_START(UnityPerMaterial) float4 _Pic_ST; float _Prog, _Plain, _Seed, _Asp, _Calm; CBUFFER_END
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; };
            struct B { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            B V(A i) { B o; o.p = float4(i.p.xy, UNITY_NEAR_CLIP_VALUE, 1); o.uv = i.uv; if (_ProjectionParams.x < 0) o.p.y = -o.p.y; return o; }
            float H(float2 p) { p = frac(p * float2(123.34, 345.45)); p += dot(p, p + 34.345); return frac(p.x * p.y); }
            float N(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(H(i), H(i + float2(1, 0)), f.x), lerp(H(i + float2(0, 1)), H(i + 1), f.x), f.y); }
            // One layer of strokes: each lane is pulled across at its own time, with ragged bristles at the front and the sides.
            float Lay(float2 q, float lanes, float seed, float prog, out float ridge)
            {
                q.y += (N(float2(q.x * 1.7, seed)) - 0.5) * 0.10;                       // the hand is not a ruler
                float y = q.y * lanes, lane = floor(y), f = frac(y); float r = H(float2(lane, seed)), r2 = H(float2(lane + 9, seed));
                float bristle = N(float2(q.x * 3.0 + r * 30, y * 26.0)) * 0.6 + N(float2(q.x * 9.0, y * 61.0 + seed)) * 0.4;
                float dir = r2 > 0.42 ? 1 : -1, x = dir > 0 ? q.x / 1.15 + 0.08 : 1.08 - q.x / 1.15;   // left or right handed
                float start = r * 0.52, head = saturate((prog - start) / 0.48); head = 1 - (1 - head) * (1 - head);
                float edge = head * 1.45 - 0.16 - (bristle - 0.5) * 0.30 - pow(abs(f * 2 - 1), 3) * 0.10; float d = edge - x;
                ridge = smoothstep(-0.05, 0.0, d) * (1 - smoothstep(0.0, 0.05, d)); return smoothstep(-0.006, 0.012, d);
            }
            half4 F(B i) : SV_Target
            {
                float2 uv = i.uv; float2 q = float2(uv.x * _Asp, uv.y); float s, c; sincos(-0.33, s, c); float2 t = float2(q.x * c - q.y * s, q.x * s + q.y * c); t.x = (t.x + 0.05) / (_Asp * c + 0.33 + 0.1); t.y += 0.4;
                float r1, r2; float a = Lay(t, 4.5, _Seed, _Prog, r1), b = Lay(t + float2(0.02, 0.137), 7.0, _Seed + 17, _Prog * 1.04 - 0.04, r2);
                float gone = max(a, b); gone = lerp(gone, smoothstep(0, 1, _Prog), _Calm); gone = max(gone, smoothstep(0.9, 1.0, _Prog)); float ridge = max(r1 * (1 - b), r2 * (1 - a)) * (1 - _Calm) * (1 - smoothstep(0.85, 1, _Prog));
                float pull = ridge * 0.012; float3 pic = SAMPLE_TEXTURE2D(_Pic, sampler_Pic, uv + float2(pull, pull * 0.4)).rgb;
                float weave = N(q * 420) * 0.5 + N(float2(q.x * 70, q.y * 9)) * 0.5; float3 canvas = lerp(float3(0.085, 0.066, 0.070), float3(0.150, 0.108, 0.098), N(t * float2(3, 14) + 3)) * (0.86 + 0.28 * weave);
                float3 col = lerp(pic, canvas, _Plain); col *= 1 + (ridge - 0.25) * ridge * 0.9;      // the bead of paint the brush pushes
                return half4(col, 1 - gone);
            }
            ENDHLSL
        }
    }
}
