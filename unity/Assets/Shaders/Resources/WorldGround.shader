Shader "Starlings/World/Ground"
{
    Properties { _Col("Colour", 2D) = "gray" {} _Nrm("Normal", 2D) = "bump" {} _Ext("Extra", 2D) = "black" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest+30" "RenderType" = "Opaque" }
        Pass
        {
            Name "Ground" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite On Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Assets/Shaders/Painted.hlsl"
            TEXTURE2D(_Col); SAMPLER(sampler_Col); TEXTURE2D(_Nrm); SAMPLER(sampler_Nrm); TEXTURE2D(_ReflTex); SAMPLER(sampler_ReflTex);
            float4x4 _ReflVP; float4 _ReflPar;
            CBUFFER_START(UnityPerMaterial)
                float4 _Rect;    // x0, x1, z0, z1
                float4 _Par;     // tile, edge, wet, has maps
                float4 _LampIx;
                float4 _Tint;
            CBUFFER_END
            struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float3 p : POSITION) { V o; o.ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 p = i.ws; float2 uv = p.xz / _Par.x;
                // two turned copies mixed by noise, so the tile never shows
                float2 uv2 = float2(uv.x * 0.80 - uv.y * 0.60, uv.x * 0.60 + uv.y * 0.80) * 0.73 + 0.37; float mixn = smoothstep(0.38, 0.62, PNoise(p.xz * 0.043).r);
                float3 a; float3 nt = 0; float rough = 0.75, ao = 1;
                float4 db = PDabs(p.xz * float2(0.09, 0.16));
                if (_Par.w > 0.5)
                {
                    a = lerp(SAMPLE_TEXTURE2D(_Col, sampler_Col, uv).rgb, SAMPLE_TEXTURE2D(_Col, sampler_Col, uv2).rgb, mixn); float4 m = SAMPLE_TEXTURE2D(_Nrm, sampler_Nrm, uv), m2 = SAMPLE_TEXTURE2D(_Nrm, sampler_Nrm, uv2); m = lerp(m, m2, mixn); nt.xy = m.rg * 2 - 1; rough = m.b; ao = m.a;
                }
                else { a = lerp(float3(0.085, 0.072, 0.052), float3(0.20, 0.165, 0.11), db.a * 0.6 + 0.4 * PNoise(p.xz * 0.09).g); nt.xy = (db.rg - 0.5) * 1.1; }
                a *= _Tint.rgb * lerp(1, 0.78 + 0.44 * PNoise(p.xz * 0.021).g, LAB_NOISE); nt.xy += (db.rg - 0.5) * 0.35 * LAB_NOISE;
                float ex = PNoise(p.xz * float2(0.05, 0.02)).r - 0.5 + (PNoise(p.xz * 0.23).g - 0.5) * 0.35 + (db.b - 0.5) * 0.2;
                float ed = min(min(p.z - _Rect.z, _Rect.w - p.z), min(p.x - _Rect.x, _Rect.y - p.x)); float alpha = _Par.y > 0.01 ? smoothstep(0.0, 0.45, ed / _Par.y + ex * 0.9 - 0.30) : 1; clip(alpha - 0.01);
                float shore = _Par.y > 0.01 ? 1 - smoothstep(0.3, 1.6, ed / _Par.y + ex) : 0;
                // puddles gather in the low places
                float pud = smoothstep(0.60, 0.44, PNoise(p.xz * float2(0.037, 0.075) + 0.2).r + (ao - 0.8) * 0.25) ; float wet = saturate(_Par.z * (0.30 + 1.0 * pud) + shore * 0.8);
                a *= 1 - 0.45 * wet; rough = lerp(rough, 0.10 + 0.25 * rough, wet);
                float2 nn = nt.xy * lerp(1, 0.22, saturate(pud * _Par.z * 1.4)); float3 n = normalize(float3(nn.x * 0.8 * LAB_NORMAL, 1, nn.y * 0.8 * LAB_NORMAL));
                PaintedSurface s; s.albedo = a; s.normalWS = n; s.roughness = rough; s.ao = ao; s.trans = 0; s.posWS = p; s.shadow = SunShadow(p); s.spec = 1;
                float3 lamp = 0; [unroll] for (int k = 0; k < 4; k++) { int ix = (int)_LampIx[k]; UNITY_BRANCH if (ix >= 0) lamp += LampAt(ix, p, n); }
                float3 c = PaintedLightEx(s, lamp);
                float3 V0 = normalize(_WorldSpaceCameraPos - p); float fre = 0.10 + 0.90 * pow(1 - saturate(dot(n, V0)), 3); float4 h = mul(_ReflVP, float4(p.x, 0, p.z, 1)); float2 ruv = h.xy / h.w * 0.5 + 0.5 + nn * float2(0.03, 0.10) * (1.1 - pud); ruv = float2(1 - abs(1 - abs(ruv.x)), clamp(ruv.y, 0.004, 0.996));
                float3 refl = SAMPLE_TEXTURE2D_LOD(_ReflTex, sampler_ReflTex, ruv, 0).rgb; c += refl * wet * wet * fre * (1 - rough) * 1.05 * LAB_REFL * _ReflPar.x;
                c += a * CausticNet(p.xz * 0.8) * shore * LAB_CAUST * (_SunCol.rgb * 0.35 + _SkyHor.rgb * 0.4);
                return float4(PaintFinish(ApplyFog(c, p), i.pos.xy), alpha);
            }
            ENDHLSL
        }
    }
}
