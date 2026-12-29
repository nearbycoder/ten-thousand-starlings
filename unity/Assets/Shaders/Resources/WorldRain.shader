Shader "Starlings/World/Rain"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+300" "RenderType" = "Transparent" }
        Pass
        {
            Name "Rain" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off ZTest LEqual Blend One One
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Assets/Shaders/Painted.hlsl"
            float4 _RainPar;  // strength, slant
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float3 p : POSITION) { V o; o.ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(o.ws); return o; }
            float Layer(float2 p, float s, float k) { p = float2(p.x + p.y * _RainPar.y, p.y) * s; float c = floor(p.x * 3.2); float h = PHash(float2(c, k)); float y = p.y * 0.16 + _PaintTime * (2.1 + h * 0.9) + h * 17; float id = floor(y); float h2 = PHash(float2(c, id + k)); float f = frac(y); float x = frac(p.x * 3.2) - 0.5 + (h2 - 0.5) * 0.7; return step(1 - _RainPar.x * 0.55, h2) * exp(-abs(x) * 26) * smoothstep(0.02, 0.10, f) * smoothstep(0.42, 0.12, f); }
            float4 frag(V i) : SV_Target
            {
                float d = _WorldSpaceCameraPos.z; float2 p = i.ws.xy * (22 / max(-d, 5)); float s = Layer(p, 1, 3) * 0.9 + Layer(p + 4.3, 1.9, 11) * 0.6; float3 c = (_AmbTop.rgb * 0.34 + _SkyHor.rgb * 0.10 + LampNear(i.ws, float3(0, 0, -1)) * 0.35 + _Flash.x * 0.5) * s; return float4(c, 0);
            }
            ENDHLSL
        }
    }
}
