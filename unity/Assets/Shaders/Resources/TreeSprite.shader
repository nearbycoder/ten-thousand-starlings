// Small marks on the tree: the glow at a branch you could fill, the ring round the chosen one, falling leaves, wires. Premultiplied, one mesh, one draw.
Shader "Starlings/TreeSprite"
{
    Properties { _Atlas("Atlas", 2D) = "black" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-20" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Sprite" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Assets/Shaders/Painted.hlsl"
            TEXTURE2D(_Atlas); SAMPLER(sampler_Atlas);
            struct A { float3 p : POSITION; float4 c : COLOR; float3 t : TEXCOORD0; };     // t: uv, how much it is light rather than paint
            struct V { float4 pos : SV_POSITION; float4 c : COLOR; float3 t : TEXCOORD0; float3 w : TEXCOORD1; };
            V vert(A i) { V o; o.w = i.p; o.pos = TransformWorldToHClip(i.p); o.c = i.c; o.t = i.t; return o; }
            float4 frag(V i) : SV_Target
            {
                float a = SAMPLE_TEXTURE2D(_Atlas, sampler_Atlas, i.t.xy).r * i.c.a; clip(a - 0.003); float add = saturate(i.t.z);
                float3 view = normalize(i.w - _WorldSpaceCameraPos); float back = saturate(dot(view, _SunDir.xyz)); back *= back;
                float3 lit = i.c.rgb * (_AmbTop.rgb * 0.7 + _AmbBot.rgb * 0.4 + _SunCol.rgb * (0.12 + 0.6 * back * back * LAB_SSS));
                float3 col = lerp(PaintFinish(ApplyFog(lit, i.w), i.pos.xy), i.c.rgb, add);
                return float4(col * a, a * (1 - add));
            }
            ENDHLSL
        }
    }
}
