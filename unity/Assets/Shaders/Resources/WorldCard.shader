Shader "Starlings/World/Card"
{
    Properties { _Col("Colour", 2D) = "white" {} _Nrm("Normal", 2D) = "bump" {} _Ext("Extra", 2D) = "black" {} [Enum(UnityEngine.Rendering.BlendMode)] _Src("Src", Float) = 1 [Enum(UnityEngine.Rendering.BlendMode)] _Dst("Dst", Float) = 0 _A2C("Alpha to coverage", Float) = 1 }
    HLSLINCLUDE
    #pragma target 3.0
    #include "Assets/Shaders/Painted.hlsl"
    TEXTURE2D(_Col); SAMPLER(sampler_Col); TEXTURE2D(_Nrm); SAMPLER(sampler_Nrm); TEXTURE2D(_Ext); SAMPLER(sampler_Ext);
    CBUFFER_START(UnityPerMaterial)
        float4 _Col_TexelSize; float4 _Tint; float4 _Size;      // w, h, flip sign, seed
        float4 _Anim;      // sway, spin speed, bob, near softness
        float4 _Opt;       // glow, has maps, procedural kind (0 card, 1 hill, 2 reeds), depth bend
        float4 _LampIx;    // the four lamps that matter to this card
        float4 _Shift;     // moving cards: x,y offset, z roll, w fade
        float _Src, _Dst, _A2C;
    CBUFFER_END
    float4 _Dims[8];     // windows going dark: x, y, radius, how dark
    float _DimCount;
    struct A { float3 p : POSITION; float2 uv : TEXCOORD0; };
    struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; float2 rot : TEXCOORD2; };
    float3 Place(A v, out float2 rot)
    {
        // object space: x -0.5..0.5, y 0..1
        float2 l = float2(v.p.x * _Size.x, v.p.y * _Size.y); rot = float2(0, 1);
        if (abs(_Anim.y) > 0.0001) { float a = _PaintTime * _Anim.y; float2 c = float2(0, _Size.y * 0.5); l -= c; float s = sin(a), k = cos(a); l = float2(l.x * k - l.y * s, l.x * s + l.y * k) + c; rot = float2(s, k); }
        float3 w = TransformObjectToWorld(float3(0, 0, 0)); float sd = _Size.w;
        if (_Anim.z > 0) { float t = _PaintTime * 0.8 + sd * 6; w.y += sin(t) * 0.10 * _Anim.z; float r = sin(t * 0.77 + 1) * 0.018 * _Anim.z + _Shift.z; float s = sin(r), k = cos(r); l = float2(l.x * k - l.y * s, l.x * s + l.y * k); }
        w.xy += l + _Shift.xy;
        if (_Anim.x > 0)
        {
            float up = v.p.y; up *= up; float ph = w.x * 0.33 + w.z * 0.2;
            float g = sin(_PaintTime * 1.15 + ph) * 0.55 + sin(_PaintTime * 2.3 + ph * 2.3 + sd * 9) * 0.25 + (PNoiseLod(float2(w.x * 0.010 - _PaintTime * 0.05, 0.4), 0).r - 0.35) * 1.8;
            float near = FlockDensity(float2(w.x, w.y + 1)) * exp(-abs(w.z) * 0.08) * _Wind.z;   // the flock's own wind
            w.x += up * _Anim.x * _Size.y * (g * 0.045 * _Wind.x + near * 0.16 * sin(_PaintTime * 7 + ph * 3)); w.y -= up * _Anim.x * _Size.y * near * 0.05;
        }
        return w;
    }
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" }
        Pass
        {
            Name "Card" Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite On Blend [_Src] [_Dst] AlphaToMask [_A2C]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            V vert(A v) { V o; o.ws = Place(v, o.rot); o.uv = v.uv; if (_Size.z < 0) o.uv.x = 1 - o.uv.x; o.pos = TransformWorldToHClip(o.ws); return o; }
            // Stand-ins, painted in the shader, for pictures that have not arrived
            float4 StandIn(float2 uv, inout float3 n, out float tr)
            {
                float2 m = uv * _Size.xy; float s = _Size.w * 31; tr = 0;
                if (_Opt.z < 1.5)
                {
                    // low wooded rises: one long slow line, the round heads of trees along it, both ends let down to nothing
                    float x = m.x + s * 40, H = min(_Size.y, _Size.x * 0.10), end = smoothstep(0, 0.22, uv.x) * smoothstep(1, 0.78, uv.x);
                    float slow = PNoiseLod(float2(x * 0.0011, s), 3).r, wood = PNoiseLod(float2(x * 0.0022, s + 0.3), 3).g;
                    float k = 0.5 + 0.004 * _Size.x, u = x / k, f = frac(u + 1.7 * wood) - 0.5, tuft = PNoiseLod(float2(x * 0.035 / k, s + 0.6), 1).g; float crown = (0.22 * sqrt(saturate(1 - f * f * 3.4)) + 1.35 * tuft) * smoothstep(0.30, 0.52, wood);
                    float top = (H * (0.08 + 0.34 * slow) + crown * k * 0.42) * end;
                    float a = saturate((top - m.y) * 3 / max(k * 0.25, 0.3)) * step(0.02, end); float4 d = PDabs(float2(m.x, m.y * 1.6) * 0.035); n.xy = (d.rg - 0.5) * 0.7 + float2(f * 0.5 * crown, 0.25 * exp(-(top - m.y)));
                    return float4(lerp(float3(0.075, 0.095, 0.090), float3(0.15, 0.145, 0.105), d.a) * (0.85 + 0.35 * saturate(m.y / max(top, 0.1))), a);
                }
                float a2 = 0, sh = 0;
                [unroll] for (int k = 0; k < 3; k++)
                {
                    float w = 0.16 + k * 0.07; float x = m.x / w + s + k * 17.3; float id = floor(x), h = PHash(float2(id, k + s)); float lean = (h - 0.5) * 1.1; float fx = frac(x + lean * uv.y * uv.y * 2) - 0.5; float H = 0.45 + 0.55 * h; float t = uv.y / H;
                    float th = 0.20 * (1 - t * 0.75) + 0.30 * smoothstep(0.80, 0.86, t) * smoothstep(1.0, 0.93, t); float c = step(abs(fx), th) * step(t, 1); if (c > a2) { a2 = c; sh = h; }
                }
                tr = 0.5 * smoothstep(0.35, 0.95, uv.y); n.xy = float2((sh - 0.5) * 1.2, 0.2); return float4(lerp(float3(0.075, 0.055, 0.032), float3(0.17, 0.12, 0.062), sh) * (0.35 + 0.8 * uv.y), a2);
            }
            float4 frag(V i) : SV_Target
            {
                float3 n = float3(0, 0, 1); float rough = 0.8, ao = 1, tr = 0, em = 0, hgt = 0.5; float4 c;
                if (_Opt.z > 0.5) { c = StandIn(i.uv, n, tr); n.z = 1; }
                else
                {
                    float lod = _Anim.w; c = SAMPLE_TEXTURE2D_BIAS(_Col, sampler_Col, i.uv, lod);
                    if (_Opt.y > 0.5)
                    {
                        float4 m = SAMPLE_TEXTURE2D_BIAS(_Nrm, sampler_Nrm, i.uv, lod); float3 e = SAMPLE_TEXTURE2D_BIAS(_Ext, sampler_Ext, i.uv, lod).rgb;
                        n.xy = (m.rg * 2 - 1); if (_Size.z < 0) n.x = -n.x; n.z = sqrt(saturate(1 - dot(n.xy, n.xy))) + 0.05; rough = m.b; ao = m.a; em = e.r * step(_Anim.x, 0.15); tr = e.g; hgt = e.b;
                        // reeds and leaves: dark warm stems, light only towards the tips. A bleached picture is brought back to straw
                        float leaf = step(0.3, _Anim.x) * smoothstep(0.25, 0.6, tr), low = min(c.r, min(c.g, c.b)); float up = smoothstep(0.15, 0.95, i.uv.y);
                        c.rgb = lerp(c.rgb, float3(0.200, 0.135, 0.070) * (0.35 + 0.95 * hgt) * lerp(0.6, 1.25, frac(low * 7.3)), leaf * smoothstep(0.30, 0.62, low)); c.rgb *= lerp(1, 0.40 + 0.60 * up, leaf); tr *= lerp(1, 0.15 + 0.85 * up * up, leaf); tr *= 1 + 1.6 * step(_Anim.x, 0.01);   // clouds, sails and waves are thin all over
                    }
                }
                #if defined(SHADER_API_GLES3) || 1
                float px = max(fwidth(c.a), 1e-3); float al = _A2C > 0.5 ? saturate((c.a - 0.42) / px + 0.5) : c.a;
                #endif
                clip(al - (_A2C > 0.5 ? 0.35 : 0.01));
                n.xy = float2(n.x * i.rot.y - n.y * i.rot.x, n.x * i.rot.x + n.y * i.rot.y);
                // brushwork that runs across every card in world size, so one thickness of paint covers the whole picture
                float zoom = 1 + i.ws.z * 0.012; float4 db = PDabs(i.ws.xy * float2(0.115, 0.115) / zoom + _Size.w); n.xy += (db.rg - 0.5) * 0.30 * LAB_NOISE;
                float3 nw = normalize(float3(n.xy * LAB_NORMAL, -max(n.z, 0.05)));
                float3 alb = c.rgb * _Tint.rgb * lerp(1, 0.86 + 0.28 * db.a, LAB_NOISE); rough = saturate(rough + (db.b - 0.5) * 0.22 * LAB_NOISE);
                // the foot of everything darkens where it meets water or ground; wet stone shines
                float foot = exp(-max(i.ws.y, 0) * 1.5); ao *= lerp(1, 1 - 0.68 * foot, LAB_AO); float wet = exp(-max(i.ws.y + (PNoise(i.ws.xy * 0.08).g - 0.5) * 0.6, 0) * 2.4); alb *= 1 - 0.35 * wet; rough = lerp(rough, 0.22, wet * 0.7);
                PaintedSurface s; s.albedo = alb; s.normalWS = nw; s.roughness = rough; s.ao = ao; s.trans = tr; s.posWS = i.ws + float3(0, 0, (0.5 - hgt) * _Opt.w); s.shadow = SunShadow(i.ws + _LightDir.xyz * 0.45); s.spec = 1;
                float3 lamp = 0; [unroll] for (int k = 0; k < 4; k++) { int ix = (int)_LampIx[k]; UNITY_BRANCH if (ix >= 0) lamp += LampAt(ix, s.posWS, nw); }
                float3 col = PaintedLightEx(s, lamp) + alb * Caustics(i.ws, nw) * lerp(1, ao, 0.6 * LAB_AO) * lerp(1, 0.30, saturate(tr * 2.5));
                if (em > 0.01)
                {   // windows: each its own person, home at its own hour
                    float2 w = floor(i.ws.xy / float2(1.15, 1.35) + i.ws.z * 3.7); float h = PHash(w + _Size.w * 13), h2 = PHash(w * 1.7 + 41); float on = smoothstep(h * 0.80, h * 0.80 + 0.05, _LampCol.a);
                    float fl = 1 - 0.10 * step(0.86, h2) * (0.5 + 0.5 * sin(_PaintTime * (3 + h * 9) + h * 40)); if (h2 > 0.965) fl *= 0.62 + 0.38 * step(0.45, PNoiseLod(float2(_PaintTime * 0.35 + h * 9, h), 0).g);
                    float dim = 1; [loop] for (int k2 = 0; k2 < (int)_DimCount; k2++) { float2 dd = (i.ws.xy - _Dims[k2].xy) / _Dims[k2].z; dim *= 1 - _Dims[k2].w * smoothstep(1.15, 0.55, length(dd) + (h - 0.5) * 0.35); }
                    float3 tint = lerp(float3(1.0, 0.60, 0.25), h2 > 0.72 ? float3(0.75, 0.88, 1.12) : float3(1.10, 0.76, 0.42), h2); float3 base = max(alb, 0.12); base /= max(max(base.r, base.g), base.b);
                    col += em * on * fl * dim * _Opt.x * tint * lerp(1, base, 0.75) * (2.5 + 1.6 * h);
                }
                col = ApplyFog(col, i.ws);
                return float4(PaintFinish(col, i.pos.xy), (_A2C > 0.5 ? al : saturate(al)) * _Tint.a * (1 - _Shift.w));
            }
            ENDHLSL
        }
        Pass
        {
            Name "Shadow" Tags { "LightMode" = "ShadowCaster" } Cull Off ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            V vert(A v) { V o; o.ws = Place(v, o.rot); o.uv = v.uv; if (_Size.z < 0) o.uv.x = 1 - o.uv.x; o.pos = ApplyShadowClamping(TransformWorldToHClip(o.ws - _SunDir.xyz * 0.05)); return o; }
            float4 frag(V i) : SV_Target { if (_Opt.z < 0.5) clip(SAMPLE_TEXTURE2D(_Col, sampler_Col, i.uv).a - 0.5); else if (_Opt.z < 1.5) clip(0.3 - i.uv.y); else clip(0.35 - abs(frac(i.uv.x * _Size.x * 2.7) - 0.5)); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "Depth" Tags { "LightMode" = "DepthOnly" } Cull Off ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            V vert(A v) { V o; o.ws = Place(v, o.rot); o.uv = v.uv; if (_Size.z < 0) o.uv.x = 1 - o.uv.x; o.pos = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target { if (_Opt.z < 0.5) clip(SAMPLE_TEXTURE2D(_Col, sampler_Col, i.uv).a - 0.5); return i.pos.z; }
            ENDHLSL
        }
    }
}
