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
                float2 p = i.ws.xy; float t = _PaintTime; float y = i.uv.y; float lean = y * 30 - y * y * 54;    // the shelf leans out over us
                float2 roll = p + float2(t * 0.35, 0); float4 db = PDabs(roll * float2(0.0085, 0.021)), db2 = PDabs(roll * float2(0.019, 0.047) + 0.3);
                float2 o = (db.rg - 0.5) * float2(26, 12) + (db2.rg - 0.5) * float2(8, 4);        // one dab, one colour
                float n = Body(p + o), nx = Body(p + o + float2(-11, -6)); float x = i.ws.x - _StormPar.x + lean + (n - 0.5) * 58; float a = smoothstep(-5, 7, x + (db2.a - 0.5) * 12);
                float under = smoothstep(0.20, 0.33, y + (n - 0.5) * 0.16);        // rain hangs below the cloud base
                float rain = (0.30 + 0.55 * PNoise(float2(p.x * 0.012 + p.y * 0.007 + t * 0.006, p.y * 0.0009)).g + 0.20 * db2.a) * smoothstep(-4, 30, x); a *= lerp(saturate(rain), 1, under); a *= smoothstep(1.0, 0.88, y + (db.a - 0.5) * 0.06) * (1 - 0.85 * _StormPar.y * smoothstep(0.35, 0.62, 1 - n + _StormPar.y * 0.25)) * _StormPar.z;
                float lit = smoothstep(0.30, 0.78, 0.5 + (n - nx) * 3.6 + (db2.a - 0.5) * 0.22); float rimx = exp(-max(x, 0) * 0.060); float3 ink = _CloudDark.rgb;
                float3 c = lerp(ink * float3(0.30, 0.34, 0.60), ink * float3(1.00, 1.05, 1.25), lit * (0.55 + 0.35 * n)); c = lerp(c, _SkyHor.rgb * 0.42 + _CloudLit.rgb * 0.30, rimx * lit * 0.75); c *= (0.84 + 0.32 * db2.a) * (0.92 + 0.22 * (db2.b - 0.5));
                c = lerp(c * 0.85 + _FogCol.rgb * 0.15, c, under);
                // lightning: a cut of white paint, and the cloud lit from inside
                float2 lp = float2(p.x - _Flash.y, p.y); float zz = (PNoise(float2(0.13, lp.y * 0.018 + _Flash.z)).g - 0.5) * 22 + (PNoise(float2(0.7, lp.y * 0.07 + _Flash.z)).g - 0.5) * 6; float bd = abs(lp.x - zz * smoothstep(70, 20, p.y)); float bolt = exp(-bd * 2.6) * 7 + exp(-bd * 0.28) * 0.5; float br = abs(lp.x - zz * 0.4 - (46 - p.y) * 0.55 - 3); bolt += exp(-br * 3.5) * 3 * step(p.y, 46) * step(24, p.y);
                float in01 = smoothstep(2, 16, x); c += _Flash.x * (float3(0.52, 0.58, 0.95) * exp(-abs(lp.x) * 0.030) * (0.25 + 0.9 * lit) + float3(1.2, 1.2, 1.5) * bolt * step(p.y, 74) * _Flash.w) * in01;
                a = saturate(a); return float4(PaintFinish(c, i.pos.xy) * a, a);
            }
            ENDHLSL
        }
    }
}
