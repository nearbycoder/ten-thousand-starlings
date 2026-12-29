Shader "Starlings/World/Stroke"
{
    // Paints the sky onto a canvas, stroke by stroke. Pass 0 lays pigment, pass 1 lays ridge height and cloud cover.
    HLSLINCLUDE
    #pragma target 3.0
    #include "SkyPaint.hlsl"
    TEXTURE2D(_PaintStrokes); SAMPLER(sampler_PaintStrokes);
    float4 _Batch;     // seed, progress 0..1, size, ground coat 0..1
    float4 _CanvasRect;
    struct A { float3 p : POSITION; };    // x,y corner -1..1, z stroke index
    struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 col : TEXCOORD1; float3 ex : TEXCOORD2; };
    V vert(A v)
    {
        V o; float i = v.p.z; float2 h = float2(PHash(float2(i, _Batch.x)), PHash(float2(_Batch.x * 1.31 + 7, i * 1.7 + 3))); float2 h2 = float2(PHash(float2(i * 2.1 + 11, _Batch.x + 5)), PHash(float2(i * 0.7 + 23, _Batch.x * 0.77)));
        float2 q = float2(lerp(_CanvasRect.x, _CanvasRect.z, h.x), 0);
        float yy = h.y; yy = lerp(yy, yy * yy, 0.45); q.y = lerp(_CanvasRect.y, _CanvasRect.w, yy);
        float cover, detail; float3 c = SkyPaint(q, cover, detail);
        float near = saturate(q.y / 0.34);
        float2 f = SkyFlow(q);
        float len = lerp(0.012, 0.038, near) * lerp(0.7, 1.4, h2.x) * _Batch.z * lerp(1, 0.68, detail), wid = lerp(0.0021, 0.0088, near) * lerp(0.7, 1.35, h2.y) * _Batch.z * lerp(1, 0.78, detail);
        // pigment is never mixed the same way twice
        float3 j = float3(PHash(float2(i, _Batch.x + 91)), PHash(float2(i, _Batch.x + 57)), PHash(float2(i, _Batch.x + 33))) - 0.5;
        c *= 1 + j.x * 0.20; c *= 1 + float3(0.10, -0.03, -0.10) * j.y * 1.6;
        float grow = saturate(_Batch.y * 1.35); float2 k = v.p.xy; float along = (k.x * 0.5 + 0.5); 
        float2 n = float2(-f.y, f.x); float2 p = q + f * (along * grow - 0.5) * 2 * len + n * k.y * wid + n * (along - 0.5) * (along - 0.5) * (h2.y - 0.5) * len * 0.35;
        float2 u = (p - _CanvasRect.xy) / (_CanvasRect.zw - _CanvasRect.xy);
        o.pos = float4(u * 2 - 1, 0.5, 1);
        #if UNITY_UV_STARTS_AT_TOP
        o.pos.y = -o.pos.y;
        #endif
        float row = floor(h2.x * 3.999); o.uv = float2(along, (row + 0.03 + (k.y * 0.5 + 0.5) * 0.94) / 4);
        o.col = c; o.ex = float3(cover, h2.x, lerp(0.10, 0.96, _Batch.w)); return o;
    }
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" } Cull Off ZWrite Off ZTest Always
        Pass { Blend SrcAlpha OneMinusSrcAlpha 
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 frag(V i) : SV_Target { float4 s = SAMPLE_TEXTURE2D(_PaintStrokes, sampler_PaintStrokes, i.uv); return float4(i.col * lerp(0.90, 1.12, s.g), saturate(s.r * i.ex.z)); }
            ENDHLSL }
        Pass { Blend SrcAlpha OneMinusSrcAlpha 
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 frag(V i) : SV_Target { float4 s = SAMPLE_TEXTURE2D(_PaintStrokes, sampler_PaintStrokes, i.uv); return float4(s.g, i.ex.x, i.ex.y, saturate(s.r * i.ex.z)); }
            ENDHLSL }
    }
}
