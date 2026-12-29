Shader "Starlings/World/Mist"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-20" "RenderType" = "Transparent" }
        Pass
        {
            Name "Mist" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Assets/Shaders/Painted.hlsl"
            float4 _MistPar;    // strength, height
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; };
            V vert(float3 p : POSITION, float2 uv : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p); o.uv = uv; o.pos = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float t = _PaintTime; float2 p = float2(i.ws.x + i.ws.z * 7, i.ws.y); float k = 1 / (1 + i.ws.z * 0.012);
                float2 w = PNoise(p * float2(0.011, 0.03) * k + float2(-t * 0.004, t * 0.0015)).rg - 0.5; float n = PNoise(p * float2(0.0065, 0.021) * k + w * 0.09 + float2(t * 0.0052, 0)).r, n2 = PNoise(p * float2(0.021, 0.055) * k - w * 0.12 + float2(t * 0.009, 0.3)).g;
                float4 db = PDabs(p * float2(0.030, 0.10) * k + float2(t * 0.003, 0)); float body = smoothstep(0.40, 0.78, n * 0.72 + n2 * 0.28 + (db.a - 0.5) * 0.09);
                float hgt = smoothstep(0.0, 0.10, i.uv.y) * pow(saturate(1 - i.uv.y - (n - 0.5) * 0.25), 1.7); float a = body * hgt * _MistPar.x * LAB_FOG * (0.85 + 0.3 * db.b);
                a *= smoothstep(0, 0.05, i.uv.x) * smoothstep(1, 0.95, i.uv.x); float d = FlockDensity(i.ws.xy); a *= 1 - 0.4 * d * exp(-abs(i.ws.z) * 0.1);
                float3 c = FogColour(i.ws) * 1.10 + _LampCol.rgb * _LampCol.a * 0.010; c += LampNear(i.ws, float3(0, 0, -1)) * 0.10; return float4(c * a, a * 0.92);
            }
            ENDHLSL
        }
    }
}
