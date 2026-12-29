// Birds: the flock, roosting birds, stragglers. Positions come from a float texture, see FlockView.cs.
Shader "Starlings/Bird"
{
    Properties
    {
        _BirdCol("Colour", 2D) = "white" {}
        _BirdNrm("Normal", 2D) = "bump" {}
        _BirdOrm("AO roughness", 2D) = "white" {}
        _BirdExt("Light through", 2D) = "black" {}
        _BirdHasExt("Has light through", Float) = 0
        _BirdHasTex("Has colour", Float) = 0
        _BirdHasNrm("Has normal", Float) = 0
        _BirdHasOrm("Has orm", Float) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _BirdCull("Cull", Float) = 0
    }
    HLSLINCLUDE
    #pragma target 3.5
    #include "Assets/Shaders/BirdCommon.hlsl"

    struct A { float3 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; float2 s : TEXCOORD1; float4 col : COLOR; };
    struct V
    {
        float4 cs : SV_POSITION;
        float4 obj : TEXCOORD0;        // place on the bird, part
        float3 n : TEXCOORD1;
        float4 ws : TEXCOORD2;         // world place, wingspan in pixels
        nointerpolation float4 id : TEXCOORD3;         // kind, seed, shade, perched
        float4 lit : TEXCOORD4;        // ink 0..1, density 0..1, lift, smooth place along the wing
        float2 uv : TEXCOORD5;
        float3 col : TEXCOORD6;
    };

    V Build(A i)
    {
        V o = (V)0;
        if (i.s.x > _BirdCount - 0.5) { o.cs = float4(0, 0, -10, 1); return o; }
        Bird b = ReadBird(i.s.x);
        float4 k1 = _KindShape[b.kind], k2 = _KindShape2[b.kind];
        float ppu = PixelsPerUnitAt(b.pos), perched = b.glide > 1.5 ? 1 : 0;
        float span = b.span * (perched > 0.5 ? 1 : k1.x), px = span * ppu;
        float3 p = i.p, n = i.n, R, U, F; float part = i.s.y;
        o.obj = float4(p, part);
        if (perched > 0.5)
        {
            Perch(b, part, p, n);
            F = normalize(float3(b.vel.x, 0, b.vel.z) + float3(0, 0, -1e-3)); U = float3(0, 1, 0); R = cross(U, F);
        }
        else
        {
            float grow = max(1, _BirdMinPx / max(px, 0.01)); span *= min(grow, 3); px = max(px, min(_BirdMinPx, px * 3));
            float far = saturate((22 - px) / 14);                      // far birds are drawn a little fatter so they never thin to dust
            if (part < 0.5 || (part > 2.5 && part < 3.5)) p.xy *= 1 + far * 0.55;
            else if (part < 1.5) p.z = p.z * (1 + far * 0.20) - far * 0.004;
            // a wing is one soft curved surface to the light, not a row of facets
            if (part > 0.5 && part < 2.5) { float sd = n.y < 0 ? -1 : 1; n = normalize(lerp(n, float3(i.p.x * 0.5, sd, (i.p.z + 0.02) * 2.4), lerp(0.80, 0.55, smoothstep(60, 260, px)))); }
            BirdFrame(b, smoothstep(0.05, 0.75, b.shade), R, U, F);
            Flap(b, k1, k2, part, p, n);
            span *= 1 + 0.10 * b.shade;
        }
        float3 w = b.pos + (R * p.x + U * p.y + F * p.z) * span;
        o.n = R * n.x + U * n.y + F * n.z;
        o.ws = float4(w, perched > 0.5 ? px * 2.3 : px);
        o.id = float4(b.kind, b.seed, perched > 0.5 ? 0 : b.shade, perched);
        float behind = BehindLuma(b.pos), dens = perched > 0.5 ? 0 : FlockDensity(b.pos.xy);
        o.lit = float4(saturate(behind * 2.6), saturate(dens), max(smoothstep(0.038, 0.022, behind * (0.82 + 0.36 * b.seed)), smoothstep(0.17, 0.07, behind) * saturate(max(_SunCol.a, _LampCol.a * 0.9))), abs(i.p.x) * 2);
        o.uv = i.uv; o.col = i.col.rgb; o.cs = TransformWorldToHClip(w);
        return o;
    }
    ENDHLSL

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+20" "RenderPipeline" = "UniversalPipeline" }
        Cull [_BirdCull] ZWrite On

        Pass
        {
            Name "Forward" Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Build
            #pragma fragment Frag
            float3 Bump(float3 n, float3 ws, float2 uv)
            {   // normal map without tangents
                float3 dx = ddx(ws), dy = ddy(ws); float2 du = ddx(uv), dv = ddy(uv); float3 t = normalize(cross(dy, n) * du.x + cross(n, dx) * dv.x + 1e-6), b = normalize(cross(dy, n) * du.y + cross(n, dx) * dv.y + 1e-6);
                float3 m = SAMPLE_TEXTURE2D(_BirdNrm, sampler_BirdNrm, uv).xyz * 2 - 1; return normalize(n * max(m.z, 0.2) + t * m.x + b * m.y);
            }
            float4 Frag(V i) : SV_Target
            {
                int kind = (int)(i.id.x + 0.5); float seed = i.id.y, shade = i.id.z, perched = i.id.w, px = i.ws.w, part = i.obj.w;
                float3 ws = i.ws.xyz, Vw = normalize(_WorldSpaceCameraPos - ws), N = normalize(i.n);
                if (_BirdHasNrm > 0.5 && LAB_NORMAL > 0.5) { float3 bn = Bump(N, ws, i.uv); N = normalize(lerp(N, bn, lerp(0.15, 0.8, smoothstep(50, 240, px)))); }
                float facing = dot(N, Vw);
                bool sheet = part > 0.5 && part < 2.5; float top = perched > 0.5 ? smoothstep(-0.12, 0.10, i.obj.y * 0.5 - i.obj.z - 0.32) : sheet ? (facing > 0 ? 1 : 0) : smoothstep(-0.014, 0.012, i.obj.y);
                if (facing < 0) { N = -N; facing = -facing; }
                // the barbs catch light one by one
                if (LAB_NORMAL > 0.5 && _BirdHasNrm < 0.5 && px > 40)
                {
                    float2 q = perched > 0.5 ? float2(i.obj.x + i.obj.z, i.obj.y) * 15 : sheet ? float2(i.obj.x * 34, i.obj.z * 12) : i.obj.xz * float2(60, 44);
                    float4 w = PNoiseLod(q * 0.21 + seed * 7, 0); N = normalize(N + (UNITY_MATRIX_V[0].xyz * (w.g - 0.5) + UNITY_MATRIX_V[1].xyz * (w.r - 0.5)) * smoothstep(40, 110, px) * 0.42);
                }
                float nv = saturate(dot(N, Vw));
                Plumage m = Feathers(kind, seed, i.obj.xyz, part, top, nv, px, perched);
                float ao = 1, rough = lerp(0.55, 0.42, m.gloss);
                if (_BirdHasTex > 0.5 && part < 5.5) { float3 c = SAMPLE_TEXTURE2D(_BirdCol, sampler_BirdCol, i.uv).rgb; m.albedo = _BirdHasTex > 1.5 ? i.col : c; }
                if (_BirdHasOrm > 0.5) { float3 r = SAMPLE_TEXTURE2D(_BirdOrm, sampler_BirdOrm, i.uv).rgb; ao *= r.r; rough = r.g; }
                if (_BirdHasExt > 0.5) m.trans = SAMPLE_TEXTURE2D(_BirdExt, sampler_BirdCol, i.uv).g;
                if (!sheet && perched < 0.5) ao *= lerp(0.62, 1, saturate(abs(i.obj.x) * 26));       // armpits
                if (part > 5.5) { m.albedo = 0.004; m.sheen = 0; m.trans = 0; rough = 0.12; }
                ao = lerp(1, ao, LAB_AO); rough = lerp(0.6, rough, LAB_ROUGH);

                float ink = i.lit.x, dens = i.lit.y, lift = i.lit.z, big = smoothstep(16, 80, px), night = saturate(_SunCol.a);
                float3 L = _SunDir.xyz; float nl = dot(N, L), back = saturate(dot(-Vw, L)); float b2 = back * back; b2 *= b2;
                float shut = 1 - 0.85 * smoothstep(0.1, 0.9, shade);                                  // the black wave takes the light away
                float inside = lerp(1, 0.40, smoothstep(0.35, 0.95, dens) * (1 - big) * (1 - 0.75 * lift));                // deep in the flock it is dark

                // sky all round, then the low light, then lamps
                float3 sky = lerp(_AmbBot.rgb, _AmbTop.rgb, N.y * 0.5 + 0.5);
                float3 lamps = LampLight(ws, N, 0, 6);
                float3 G = normalize(float3(L.x * 1.6 + 0.0001, L.y * 0.6 + 0.55, -0.45)); float rake = saturate(dot(N, G)); rake *= rake;
                float3 c = m.albedo * ao * (sky * 0.85 + _SunCol.rgb * (saturate(nl * 0.7 + 0.3) * 0.45 + rake * 0.16) + lamps);

                // sheen: the sky seen in oil. It lives where the bird leans away from us
                float3 refl = reflect(-Vw, N); float3 env = lerp(_AmbBot.rgb, lerp(_SkyHor.rgb, _SkyZen.rgb, saturate(refl.y)), saturate(refl.y * 1.5 + 0.6));
                env *= lerp(0.36, 1.0, smoothstep(-0.7, 0.6, refl.z));                                  // the light is behind them: what faces us mirrors the dim side of the sky
                float3 H = normalize(G + Vw); float hl = pow(saturate(dot(N, H)), lerp(26, 9, rough));
                float graze = 0.16 + 0.84 * pow(1 - nv, 1.6);
                c += m.sheen * (env * graze * 0.40 + (_SunCol.rgb * 0.30 + env * 0.25 + lamps * 0.6) * hl) * ao * (0.35 + 0.65 * big) * (0.55 + 0.45 * (1 - rough));

                // bronze and violet: a wing or a back that rolls into the low sun shows its oil for a moment
                if (kind == K_STARLING || kind == K_JACKDAW || kind == K_ROSE)
                {
                    float turn = saturate(dot(N, G)); float flash = smoothstep(0.42, 0.95, turn); float3 oil = lerp(float3(0.92, 0.46, 0.13), float3(0.52, 0.16, 0.72), smoothstep(0.30, 0.80, frac(seed * 3.7) * 0.45 + (1 - nv) * 0.75 + (part < 0.5 ? 0.15 : 0)));
                    float show = perched > 0.5 ? 0.35 : 1; c += oil * (_SunCol.rgb * (0.004 + 0.030 * flash) + sky * 0.018) * ao * show * lerp(0.35, 1, smoothstep(12, 60, px));
                }

                // light through the feathers, strongest where the sun stands behind the wing
                float thin = m.trans * lerp(0.55, 1, saturate(i.lit.w)) * LAB_SSS;
                if (part < 1.5 && _BirdHasExt < 0.5)
                {   // coverts lie three deep and stay dark, the flight feathers behind them glow
                    float ax = abs(i.obj.x), le = 0.12 - saturate((ax - 0.2) / 0.3) * 0.20, ch = (le - i.obj.z) / max(0.235 - saturate((ax - 0.2) / 0.3) * 0.17, 0.03); thin *= 0.12 + 0.88 * smoothstep(0.38, 0.72, ch);
                }
                bool dark = kind == K_STARLING || kind == K_JACKDAW || kind == K_SWIFT || kind == K_ROSE;
                float3 through = dark ? (_BirdHasExt > 0.5 ? float3(0.028, 0.0135, 0.0085) : float3(0.044, 0.020, 0.0115)) : m.albedo * 0.30 + float3(0.02, 0.009, 0.004);
                c += through * _SunCol.rgb * thin * (0.04 + 1.1 * b2 * back * back) * lerp(0.30, 1, big) * lerp(1, 0.4, ink * (1 - big));

                // the bright line round a backlit bird
                float rim = pow(1 - nv, 3.2) * saturate(0.55 + nl * 0.7) * LAB_RIM * ao;
                c += (_SunCol.rgb * (0.50 + 1.1 * b2) + _SkyHor.rgb * 0.36 + lamps * 0.8) * rim * lerp(0.25, 1, big + lift) * (perched > 0.5 ? 0.6 : 1);
                if (perched > 0.5) c += (_AmbTop.rgb * 0.6 + _SkyHor.rgb * 0.4) * (0.030 + 0.055 * saturate(N.y * 0.6 + 0.4)) * ao;   // somebody at home, told from the twigs by the last of the sky on them

                // small and far: keep them reading. Ink on a bright sky, silvered edges on a dark one
                float small = 1 - big;
                c *= lerp(1, 0.42, ink * small * 0.9);
                float edge = 1 - smoothstep(0.05, 0.55, dens);
                float3 glow = (_SkyHor.rgb * 0.55 + _AmbTop.rgb * 0.5 + _SunCol.rgb * 0.05 + _LampCol.rgb * 0.008 + night * float3(0.15, 0.17, 0.22)
                    + lerp(dot(_LampCol.rgb, float3(0.3, 0.6, 0.1)).xxx, _LampCol.rgb, 0.45) * _LampCol.a * (1 - 0.6 * night) * (0.012 + 0.050 * exp(-max(ws.y, 0) * 0.09)) * lerp(1, 0.45, big));   // street lamps light them from below      // after sunset the moon finds them: silver on dark, never lost
                c += glow * lift * (0.22 + 0.34 * saturate(N.y * 0.7 + 0.3) + 0.40 * pow(1 - nv, 2)) * lerp(2.3, 0.55, big) * lerp(1, 0.62, saturate(dens));
                c += _SkyHor.rgb * ink * small * edge * 0.045;                                          // the thin edge of the flock lets a little sky in
                c *= inside * shut;
                if (kind == K_WHITE) c += _SkyHor.rgb * 0.10 * small + _SunCol.rgb * 0.03;
                c += _Flash.x * (m.albedo * 1.4 + 0.05 + 0.3 * rim) * float3(0.75, 0.82, 1.0);
                c = ApplyFog(c, ws);
                return float4(PaintFinish(max(c, 0), i.cs.xy), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex Sh
            #pragma fragment Fr
            float3 _LightDirection;
            V Sh(A i)
            {
                V o = Build(i); if (i.s.x > _BirdCount - 0.5) return o;
                float4 c = TransformWorldToHClip(ApplyShadowBias(o.ws.xyz, normalize(o.n + 1e-5), _LightDirection));
                #if UNITY_REVERSED_Z
                c.z = min(c.z, UNITY_NEAR_CLIP_VALUE);
                #else
                c.z = max(c.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                o.cs = c; return o;
            }
            float4 Fr(V i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode" = "DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex Build
            #pragma fragment Fr
            float4 Fr(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode" = "DepthNormals" }
            HLSLPROGRAM
            #pragma vertex Build
            #pragma fragment Fr
            float4 Fr(V i) : SV_Target { float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws.xyz); return float4(dot(n, v) < 0 ? -n : n, 0); }
            ENDHLSL
        }
    }
}
