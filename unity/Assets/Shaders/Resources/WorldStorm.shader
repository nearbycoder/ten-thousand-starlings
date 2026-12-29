Shader "Starlings/World/Storm"
{
    // The front: a wall of wet indigo paint that rolls in from the right, with lightning inside it
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest+15" "RenderType" = "Transparent" }
        Pass
        {
            Name "Storm" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Assets/Shaders/Painted.hlsl"
            float4 _StormPar;   // front x (world, at this depth), broken 0..1, strength, seed
            float4 _CloudDark, _CloudLit;
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; };
            V vert(float3 p : POSITION, float2 uv : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p); o.uv = uv; o.pos = TransformWorldToHClip(o.ws); return o; }
            float Body(float2 p) { float t = _PaintTime; float2 w = PNoise(p * 0.0042 + float2(t * 0.0016, -t * 0.0011)).rg - 0.5; return PNoise(p * float2(0.0065, 0.0085) + w * 0.34 + float2(t * 0.0022, 0)).r * 0.6 + PNoise(p * float2(0.017, 0.021) + w * 0.6 + float2(t * 0.004, 0)).g * 0.4; }
            float4 frag(V i) : SV_Target
            {
                float2 p = i.ws.xy; float t = _PaintTime; float y = i.uv.y; float lean = y * 34 - y * y * 58;    // the shelf leans out over us
                float2 bend = PNoise(p * 0.012).rg - 0.5; float4 db = PDabs(p * float2(0.013, 0.026) + bend * 0.22 + float2(t * 0.0014, 0)), db2 = PDabs(p * float2(0.030, 0.055) - bend * 0.3 + float2(t * 0.002, 0.3));
                float n = Body(p + (db.rg - 0.5) * 7), nx = Body(p + float2(-9, -5) + (db.rg - 0.5) * 7); float x = i.ws.x - _StormPar.x + lean + (n - 0.5) * 62; float a = smoothstep(-7, 12, x + (db.a - 0.5) * 9);
                float under = smoothstep(0.20, 0.34, y + (n - 0.5) * 0.12);        // rain hangs below the cloud base
                float rain = (0.34 + 0.5 * PNoise(float2(p.x * 0.012 + p.y * 0.007 + t * 0.006, p.y * 0.0009)).g + 0.22 * db2.a) * smoothstep(-4, 30, x); a *= lerp(saturate(rain), 1, under); a *= smoothstep(1.0, 0.90, y) * (1 - 0.85 * _StormPar.y * smoothstep(0.35, 0.62, 1 - n + _StormPar.y * 0.25)) * _StormPar.z;
                float lit = saturate(0.5 + (n - nx) * 4.5); float rimx = exp(-max(x, 0) * 0.055); float3 c = lerp(_CloudDark.rgb * float3(0.55, 0.60, 0.80), _CloudLit.rgb * float3(0.60, 0.62, 0.72), lit * lit * (0.22 + 0.65 * rimx)) * (0.72 + 0.5 * db.a) * (0.85 + 0.3 * db2.b);
                c += _SunCol.rgb * rimx * lit * 0.10; c = lerp(c * 0.8 + _FogCol.rgb * 0.18, c, under);
                // lightning: a cut of white paint, and the cloud lit from inside
                float2 lp = float2(p.x - _Flash.y, p.y); float zz = (PNoise(float2(0.13, lp.y * 0.018 + _Flash.z)).g - 0.5) * 22 + (PNoise(float2(0.7, lp.y * 0.07 + _Flash.z)).g - 0.5) * 6; float bd = abs(lp.x - zz * smoothstep(70, 20, p.y)); float bolt = exp(-bd * 2.6) * 7 + exp(-bd * 0.28) * 0.5; float br = abs(lp.x - zz * 0.4 - (46 - p.y) * 0.55 - 3); bolt += exp(-br * 3.5) * 3 * step(p.y, 46) * step(24, p.y);
                float in01 = smoothstep(2, 16, x); c += _Flash.x * (float3(0.52, 0.58, 0.95) * exp(-abs(lp.x) * 0.030) * (0.25 + 0.9 * lit) + float3(1.2, 1.2, 1.5) * bolt * step(p.y, 74) * _Flash.w) * in01;
                a = saturate(a); return float4(PaintFinish(c, i.pos.xy) * a, a);
            }
            ENDHLSL
        }
    }
}
