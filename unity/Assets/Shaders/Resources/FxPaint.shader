// Brush marks: every effect in the air. One mesh, one draw. Premultiplied, so paint and light share it.
Shader "Fx/Paint"
{
    Properties { _Brush ("Brush atlas", 2D) = "black" {} }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+20" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Pass
        {
            Name "Fx" Tags { "LightMode"="UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off ZTest LEqual Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Assets/Shaders/Painted.hlsl"
            TEXTURE2D(_Brush); SAMPLER(sampler_Brush);
            struct A { float3 p : POSITION; float4 c : COLOR; float4 t : TEXCOORD0; float4 u : TEXCOORD1; };
            struct V { float4 pos : SV_POSITION; float4 c : COLOR; float4 t : TEXCOORD0; float4 u : TEXCOORD1; float3 w : TEXCOORD2; float3 lamp : TEXCOORD3; };
            V vert(A i)
            {
                V o; o.w = i.p; o.pos = TransformWorldToHClip(i.p); o.c = i.c; o.t = i.t; o.u = i.u;
                o.lamp = i.u.z > 0.01 ? LampLight(i.p, float3(0, 0, -1), 0, 4) : 0;
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                float4 b = SAMPLE_TEXTURE2D(_Brush, sampler_Brush, i.t.xy);
                // Paint lets go bristle by bristle, it does not fade like a blur
                float g = i.t.z; float keep = g <= 0.001 ? 1 : smoothstep(g * 1.16 - 0.16, g * 1.16 + 0.02, b.a);
                float a = b.r * keep * i.c.a;
                clip(a - 0.003);
                float2 n2 = (b.gb * 2 - 1) * LAB_NORMAL; float2 ax = i.u.xy;
                float3 n = normalize(float3(ax.x * n2.x - ax.y * n2.y, ax.y * n2.x + ax.x * n2.y, -0.55));
                float3 col = i.c.rgb;
                // Lit paint: sky, low sun raking the ridges, and the sun coming through thin things
                float3 sky = lerp(_AmbBot.rgb, _AmbTop.rgb, n.y * 0.5 + 0.5);
                float3 G = normalize(float3(_SunDir.x * 1.6 + 0.0001, _SunDir.y * 0.6 + 0.55, -0.45));
                float rake = saturate(dot(n, G)); rake *= rake;
                float3 view = normalize(i.w - _WorldSpaceCameraPos); float back = saturate(dot(view, _SunDir.xyz)); back *= back; back *= back;
                float3 light = sky + _SunCol.rgb * (rake * 0.42 + (0.16 + 0.55 * back) * LAB_SSS) + i.lamp + _Flash.x * 0.8;
                float ridge = 1 + 0.42 * dot(n2, normalize(float2(_SunDir.x * 1.6 + 0.0001, _SunDir.y + 0.4)));   // even light has ridges
                col *= lerp(float3(1, 1, 1) * ridge, light, saturate(i.u.z));
                col = ApplyFog(col, i.w);
                float add = saturate(i.t.w);
                col = lerp(PaintFinish(col, i.pos.xy), col, add);
                return float4(col * a, a * (1 - add));
            }
            ENDHLSL
        }
    }
    Fallback Off
}
