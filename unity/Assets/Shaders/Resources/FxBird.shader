// Lone birds and the falcon: instanced, flapped, folded and lit through the wings. Nose +Z, wings along X, up +Y.
Shader "Fx/Bird"
{
    Properties
    {
        _BaseMap ("Base", 2D) = "white" {}
        _NrmMap ("Normal", 2D) = "bump" {}
        _HasTex ("Has textures", Float) = 0
        _Perch ("Standing, wings shut", Float) = 0
    }
    HLSLINCLUDE
    #include "Assets/Shaders/Painted.hlsl"
    #pragma multi_compile_instancing
    TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_NrmMap); SAMPLER(sampler_NrmMap);
    CBUFFER_START(UnityPerMaterial)
    float4 _BaseMap_ST; float _HasTex, _Perch;
    CBUFFER_END
    UNITY_INSTANCING_BUFFER_START(P)
        UNITY_DEFINE_INSTANCED_PROP(float4, _FxA)   // wing phase in turns, glide 0..1, fold 0..1, fade 0..1
        UNITY_DEFINE_INSTANCED_PROP(float4, _FxB)   // tint rgb, call glow 0..1
    UNITY_INSTANCING_BUFFER_END(P)
    struct A { float3 p : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 uv : TEXCOORD0; float4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
    float2 Rot(float2 p, float a) { float s = sin(a), c = cos(a); return float2(p.x * c - p.y * s, p.x * s + p.y * c); }
    void Fly(inout float3 p, inout float3 n, float4 fx, out float wing)
    {
        float ax = abs(p.x), sg = p.x < 0 ? -1 : 1; wing = saturate((ax - 0.05) / 0.08);
        if (_Perch > 0.5 || wing <= 0) { wing *= 1 - _Perch; return; }
        float3 q = float3(ax, p.y, p.z), m = float3(n.x * sg, n.y, n.z); const float s0 = 0.055, w0 = 0.235;
        float ph = fx.x * 6.28318, amp = (1 - fx.y) * (1 - fx.z);
        float up = sin(ph) * 0.80 * amp + 0.10 * amp + fx.y * (0.10 + 0.035 * sin(ph * 0.31));
        float tip = (sin(ph - 1.15) * 0.62 - 0.12) * amp - fx.y * 0.05;
        float draw = saturate(-cos(ph)) * amp;                                  // the hand folds a little on the way up
        // hand first, then the whole arm
        if (q.x > w0) { float k = saturate((q.x - w0) / 0.10); float2 r = Rot(float2(q.x - w0, q.y), tip * k); q.x = w0 + r.x; q.y = r.y; m.xy = Rot(m.xy, tip * k);
            float sw = -(draw * 0.45 + fx.z * 1.30) * k; float2 z = Rot(float2(q.x - w0, q.z), sw); q.x = w0 + z.x; q.z = z.y; m.xz = Rot(m.xz, sw); }
        float arm = -fx.z * 0.55; float2 a2 = Rot(float2(q.x - s0, q.z), arm * wing); q.x = s0 + a2.x; q.z = a2.y; m.xz = Rot(m.xz, arm * wing);
        float2 u2 = Rot(float2(q.x - s0, q.y), up * wing); q.x = s0 + u2.x; q.y = u2.y; m.xy = Rot(m.xy, up * wing);
        p = float3(q.x * sg, q.y, q.z); n = float3(m.x * sg, m.y, m.z);
    }
    ENDHLSL
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+30" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Fx" Tags { "LightMode"="UniversalForward" }
            Cull Off ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            struct V { float4 pos : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; float4 t : TEXCOORD2; float2 uv : TEXCOORD3; float4 c : COLOR; float4 k : TEXCOORD4; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o);
                float4 fx = UNITY_ACCESS_INSTANCED_PROP(P, _FxA); float3 p = i.p, n = i.n; float wing; Fly(p, n, fx, wing);
                o.w = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(n); o.t = float4(TransformObjectToWorldDir(i.t.xyz), i.t.w); o.uv = i.uv;
                o.c = i.c; o.k = float4(wing, fx.w, p.x, p.z); return o;
            }
            float4 frag(V i, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); float4 tint = UNITY_ACCESS_INSTANCED_PROP(P, _FxB);
                float fade = i.k.y; if (fade < 0.99) clip(fade - PHash(floor(i.pos.xy)) - 0.001);
                float3 n = normalize(i.n); if (!IS_FRONT_VFACE(face, true, false)) n = -n;
                float3 alb = lerp(i.c.rgb, SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb, _HasTex);
                if (_HasTex > 0.5 && LAB_NORMAL > 0.5) { float3 m = SAMPLE_TEXTURE2D(_NrmMap, sampler_NrmMap, i.uv).xyz * 2 - 1; float3 T = normalize(i.t.xyz), B = cross(n, T) * i.t.w; n = normalize(T * m.x + B * m.y + n * max(m.z, 0.2)); }
                alb *= tint.rgb;
                PaintedSurface s; s.albedo = alb; s.normalWS = n; s.roughness = 0.46; s.ao = 1; s.trans = i.k.x * 0.85; s.posWS = i.w; s.shadow = 1; s.spec = 0.8;
                float3 c = PaintedLight(s);
                // the call: a warm edge so a lone bird is found at a glance
                float rim = pow(1 - saturate(abs(dot(n, normalize(_WorldSpaceCameraPos - i.w)))), 2.0);
                c += tint.a * (rim * 1.1 + 0.05) * (_SunCol.rgb * 0.25 + float3(0.9, 0.62, 0.34));
                c = ApplyFog(c, i.w);
                return float4(PaintFinish(c, i.pos.xy), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            Cull Off ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma target 3.0
            struct V { float4 pos : SV_POSITION; };
            V vs(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); float3 p = i.p, n = i.n; float w; Fly(p, n, UNITY_ACCESS_INSTANCED_PROP(P, _FxA), w); o.pos = TransformWorldToHClip(TransformObjectToWorld(p)); return o; }
            half4 fs(V i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            Cull Off ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma target 3.0
            struct V { float4 pos : SV_POSITION; };
            V vs(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); float3 p = i.p, n = i.n; float w; Fly(p, n, UNITY_ACCESS_INSTANCED_PROP(P, _FxA), w); o.pos = TransformWorldToHClip(TransformObjectToWorld(p)); return o; }
            half4 fs(V i) : SV_Target { return 0; }
            ENDHLSL
        }
    }
    Fallback Off
}
