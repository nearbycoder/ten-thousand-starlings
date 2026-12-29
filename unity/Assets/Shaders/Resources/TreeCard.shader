// The home tree and what stands round its foot. Like the world's cards, but the picture itself bends: every twig moves with the wind,
// a bough dips when a bird lands on it, and the bark near the chosen roost warms. TreeView.Bend() is the same sum on the C# side, so birds stay on their twigs.
Shader "Starlings/TreeCard"
{
    Properties { _Col("Colour", 2D) = "white" {} _Nrm("Normal", 2D) = "bump" {} _Ext("Extra", 2D) = "black" {} _Rect("Rect", Vector) = (0,0,1,1) _Card("Card", Vector) = (0,0,1,1) }
    HLSLINCLUDE
    #pragma target 3.0
    #include "Assets/Shaders/Painted.hlsl"
    TEXTURE2D(_Col); SAMPLER(sampler_Col); TEXTURE2D(_Nrm); SAMPLER(sampler_Nrm); TEXTURE2D(_Ext); SAMPLER(sampler_Ext);
    CBUFFER_START(UnityPerMaterial)      // must be here and in Properties: otherwise the SRP batcher skips them and every card gets the size of the last thing drawn
    float4 _Rect;        // world x0, y0, width, height of the picture (bending cards). Others: size only, placed by the matrix
    float4 _Card;        // bends 0/1, light in the window, fade, dim
    CBUFFER_END
    float4 _TreeWind;    // time, strength, foot x, foot y
    float4 _TreeDip[8];  // x, y, radius, drop
    float4 _TreeFocus;   // x, y, radius, strength
    float4 _TreeLamp;    // x, y, radius, strength
    struct A { float3 p : POSITION; float2 uv : TEXCOORD0; };
    struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; float2 rot : TEXCOORD2; };

    float2 Bend(float2 w)
    {
        float t = _TreeWind.x, k = _TreeWind.y; float2 p = w - _TreeWind.zw; float h = saturate(p.y / 16);
        float reach = saturate((abs(p.x - p.y * 0.30) - 0.8) / 7 + h * 0.45); reach *= sqrt(reach);
        float g = sin(t * 0.83 + p.y * 0.05) * 0.6 + sin(t * 1.61 + 1.7) * 0.3 + 0.35;
        float2 d; d.x = k * (h * h * 0.24 * g + reach * 0.055 * sin(t * 1.9 + p.x * 0.8 + p.y * 0.55));
        d.y = k * reach * 0.075 * sin(t * 1.37 + p.x * 0.52 - p.y * 0.21 + 1.3);
        [unroll] for (int i = 0; i < 8; i++) { float2 q = w - _TreeDip[i].xy; float r = _TreeDip[i].z; d.y -= _TreeDip[i].w * exp(-dot(q, q) / max(r * r, 0.01)); }
        return d;
    }
    V vert(A v)
    {
        V o; o.rot = float2(0, 1);
        if (_Card.x > 0.5) { float2 m = 0.6 / _Rect.zw; o.uv = lerp(-m, 1 + m, v.uv); o.ws = float3(_Rect.xy + o.uv * _Rect.zw, TransformObjectToWorld(float3(0, 0, 0)).z); }
        else { o.uv = v.uv; o.ws = TransformObjectToWorld(float3((v.uv.x - 0.5) * _Rect.z, v.uv.y * _Rect.w, 0)); float3 x = TransformObjectToWorldDir(float3(1, 0, 0)); o.rot = float2(x.y, x.x); }
        o.pos = TransformWorldToHClip(o.ws); return o;
    }
    float2 Where(V i, out float inside)
    {
        float2 uv = i.uv;
        if (_Card.x > 0.5) uv -= Bend(i.ws.xy) / _Rect.zw;
        float2 e = step(0, uv) * step(uv, 1); inside = e.x * e.y; return uv;
    }
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-60" "RenderType" = "Transparent" }
        Pass
        {
            Name "Card" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            float4 frag(V i) : SV_Target
            {
                float inside; float2 uv = Where(i, inside); float2 dx = ddx(i.uv), dy = ddy(i.uv);
                float4 c = SAMPLE_TEXTURE2D_GRAD(_Col, sampler_Col, uv, dx * 0.8, dy * 0.8);
                float al = saturate((c.a - 0.06) * 1.45) * inside * _Card.z; clip(al - 0.004);      // twigs one pixel wide must not vanish
                float4 m = SAMPLE_TEXTURE2D_GRAD(_Nrm, sampler_Nrm, uv, dx, dy); float3 e = SAMPLE_TEXTURE2D_GRAD(_Ext, sampler_Ext, uv, dx, dy).rgb;
                float3 n; n.xy = m.rg * 2 - 1; n.z = sqrt(saturate(1 - dot(n.xy, n.xy))) + 0.05; n.xy = float2(n.x * i.rot.y - n.y * i.rot.x, n.x * i.rot.x + n.y * i.rot.y);
                float4 db = PDabs(i.ws.xy * 0.13 + 0.37); n.xy += (db.rg - 0.5) * 0.22 * LAB_NOISE;
                float3 nw = normalize(float3(n.xy * LAB_NORMAL, -max(n.z, 0.05)));
                float3 alb = c.rgb * lerp(1, 0.88 + 0.24 * db.a, LAB_NOISE) * _Card.w; float rough = saturate(m.b + (db.b - 0.5) * 0.2 * LAB_NOISE), ao = m.a;
                PaintedSurface s; s.albedo = alb; s.normalWS = nw; s.roughness = rough; s.ao = ao; s.trans = e.g; s.posWS = i.ws + float3(0, 0, (0.5 - e.b) * 1.2); s.shadow = SunShadow(i.ws + float3(0, 0, -0.08)); s.spec = 1;
                float3 lamp = LampNear(s.posWS, nw);
                // Maud's lantern at the foot, and the warmth on the chosen bough
                float2 q = _TreeLamp.xy - i.ws.xy; float r2 = dot(q, q) / (_TreeLamp.z * _TreeLamp.z); float3 lv = normalize(float3(q, -1.1));
                lamp += float3(1.0, 0.56, 0.22) * (_TreeLamp.w * exp(-r2 * 1.6) / (1 + r2 * 5) * (0.25 + 0.95 * saturate(dot(nw, lv))));
                q = _TreeFocus.xy - i.ws.xy; r2 = dot(q, q) / (_TreeFocus.z * _TreeFocus.z);
                lamp += float3(1.0, 0.66, 0.34) * (_TreeFocus.w * exp(-r2 * 3.0) * (0.35 + 0.65 * saturate(dot(nw, normalize(float3(q, -0.6))))));
                float3 col = PaintedLightEx(s, lamp) + alb * Caustics(i.ws, nw) * lerp(1, ao, 0.6 * LAB_AO);
                // Thin twigs against a low sun burn at the edges
                float3 view = normalize(i.ws - _WorldSpaceCameraPos); float back = saturate(dot(view, normalize(_SunDir.xyz))); back *= back; back *= back;
                col += _SunCol.rgb * (alb * 0.9 + 0.015) * back * back * (1 - smoothstep(0.35, 0.98, c.a)) * 1.4 * LAB_RIM;
                if (e.r > 0.01) col += e.r * _Card.y * float3(1.0, 0.50, 0.16) * (3.2 * e.r + 0.6);
                col = ApplyFog(col, i.ws);
                return float4(PaintFinish(col, i.pos.xy), al);
            }
            ENDHLSL
        }
        Pass
        {
            Name "Shadow" Tags { "LightMode" = "ShadowCaster" } Cull Off ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            V vs(A v) { V o = vert(v); o.pos = ApplyShadowClamping(TransformWorldToHClip(o.ws - _SunDir.xyz * 0.05)); return o; }
            float4 fs(V i) : SV_Target { float k; float2 uv = Where(i, k); clip(SAMPLE_TEXTURE2D_LOD(_Col, sampler_Col, uv, 1).a * k - 0.4); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "Depth" Tags { "LightMode" = "DepthOnly" } Cull Off ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment fd
            float4 fd(V i) : SV_Target { float k; float2 uv = Where(i, k); clip(SAMPLE_TEXTURE2D(_Col, sampler_Col, uv).a * k - 0.5); return i.pos.z; }
            ENDHLSL
        }
    }
}
