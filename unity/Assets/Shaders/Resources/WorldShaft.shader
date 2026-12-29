Shader "Starlings/World/Shaft"
{
    // Light shafts: from every point on screen look towards the sun, and count how much bright sky is left uncovered on the way
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+400" "RenderType" = "Transparent" }
        Pass
        {
            Name "Shaft" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off ZTest Always Blend One One
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Assets/Shaders/Painted.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            float4 _ShaftPar;    // strength, sun u, sun v, taps
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float3 p : POSITION) { V o; o.ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float2 uv = GetNormalizedScreenSpaceUV(i.pos); float4 sc = TransformWorldToHClip(_WorldSpaceCameraPos + _SunDir.xyz * 500); float2 sun = ComputeNormalizedDeviceCoordinates(_WorldSpaceCameraPos + _SunDir.xyz * 500, GetWorldToHClipMatrix());
                float2 d = sun - uv; float asp = _ScreenParams.x / _ScreenParams.y; float len = length(d * float2(asp, 1)); float fall = exp(-len * 1.9); if (fall < 0.02) return 0;
                float2 st = d * min(1, 0.55 / max(len, 0.01)) / 10; float j = PNoiseLod(i.pos.xy / 256, 0).b; float2 p = uv + st * j; float s = 0, w = 1; float ref = max(dot(_SkyHor.rgb, 0.333), 0.05);
                [unroll] for (int k = 0; k < 10; k++) { float3 c = SampleSceneColor(saturate(p)); float l = dot(c, float3(0.4, 0.4, 0.2)); s += smoothstep(ref * 0.55, ref * 1.9, l) * w; w *= 0.93; p += st; }
                s /= 7.2; float ang = atan2(d.y, d.x * asp); float streak = 0.62 + 0.76 * PNoiseLod(float2(ang * 0.55, _PaintTime * 0.006), 0).g;
                return float4(_SunCol.rgb * s * s * streak * fall * _ShaftPar.x * LAB_FOG * 0.13, 0);
            }
            ENDHLSL
        }
    }
}
