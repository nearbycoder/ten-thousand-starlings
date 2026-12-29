Shader "Starlings/World/Glow"
{
    // The soft round air about a lamp. One mesh holds them all; the lamp number rides in z.
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-5" "RenderType" = "Transparent" }
        Pass
        {
            Name "Glow" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One One
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Assets/Shaders/Painted.hlsl"
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 c : TEXCOORD1; float3 ws : TEXCOORD2; };
            V vert(float3 p : POSITION) { V o; int i = (int)(p.z + 0.5); float4 l = _LampPos[i]; float on = i < (int)_LampCount ? 1 : 0; o.uv = p.xy; o.ws = l.xyz + float3(p.xy * l.w * 0.85 * on, -0.35); o.c = _LampRgb[i].rgb * on; o.pos = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float r = length(i.uv); float a = atan2(i.uv.y, i.uv.x); float n = PNoise(float2(a * 0.32, r * 0.5)).g - 0.5, w = PDabs(i.ws.xy * 0.10).a - 0.5; float e = saturate(1 - r + n * 0.10); 
                float g = e * e * e * 0.16 + exp(-r * r * 130) * 1.6; g *= 1 + w * 0.35; return float4(i.c * g * (1 - FogAmount(i.ws) * 0.6) * lerp(0.45, 1, LAB_FOG), 0);
            }
            ENDHLSL
        }
    }
}
