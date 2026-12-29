// A far flock flying a path you once flew. The whole murmuration is worked out here from a few numbers. See FlockView.Echoes.cs.
Shader "Starlings/BirdEcho"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+18" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode" = "UniversalForward" }
            Cull Off ZWrite On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Assets/Shaders/BirdCommon.hlsl"
            float4 _EchoTrail[6];      // where the flock was: xyz now, then 0.55 s earlier each
            float4 _EchoSize;          // half width, half height, half depth, turn (radians)
            float4 _EchoLook;          // time, span, birds 0..1 shown, tight 0..1
            struct A { float3 p : POSITION; float3 n : NORMAL; float2 s : TEXCOORD1; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float d : TEXCOORD2; };

            float3 Place(float4 h, float t)
            {
                float lag = h.w * h.w * 4.6; int k = (int)lag; float f = lag - k; f = f * f * (3 - 2 * f);
                float3 c = lerp(_EchoTrail[k].xyz, _EchoTrail[min(k + 1, 5)].xyz, f);
                float r = pow(h.x, 0.6), a = h.y * 6.2831853 + t * (0.55 + 0.5 * (1 - r));
                float2 q = float2(cos(a), sin(a)) * r;
                q.y += 0.42 * sin(q.x * 2.3 + t * 0.83 + h.w * 2) + 0.12 * sin(t * 2.1 + h.z * 40); q.x += 0.25 * sin(q.y * 2.7 - t * 0.61) + 0.05 * sin(t * 2.6 + h.w * 50);
                q *= _EchoSize.xy * (0.62 + 0.38 * sin(t * 0.47 + h.w * 1.5)); float cs = cos(_EchoSize.w), sn = sin(_EchoSize.w);
                return c + float3(q.x * cs - q.y * sn, q.x * sn + q.y * cs, (h.z - 0.5) * 2 * _EchoSize.z);
            }
            V Vert(A i)
            {
                V o = (V)0; o.cs = float4(0, 0, -10, 1); float s = i.s.x; if (s > _BirdCount - 0.5) return o;
                float4 h = float4(PHash1(s + 0.7), PHash1(s * 1.37 + 5.1), PHash1(s * 2.11 + 9.3), PHash1(s * 3.03 + 2.2));
                float t = _EchoLook.x; float3 a = Place(h, t), b = Place(h, t + 0.06);
                Bird q; q.pos = a; q.span = _EchoLook.y * (0.9 + 0.2 * h.x); q.vel = (b - a) / 0.06; q.wing = frac(t * (4.6 + h.y) + h.z * 7); q.bank = 0.5 * sin(t * 1.3 + a.x * 0.12); q.glide = step(0.72, frac(h.y * 5 + t * 0.23)) * 0.9; q.shade = 0; q.seed = h.x; q.kind = 0;
                q.shade = smoothstep(0.75, 1, sin(t * 0.9 - (a.x - _EchoTrail[0].x) * 2.2 / _EchoSize.x));
                float px = q.span * PixelsPerUnitAt(a); q.span *= max(1, _BirdMinPx * 0.55 / max(px, 0.01));
                float3 R, U, F, p = i.p, n = i.n; if (i.s.y != 1) p.xy *= 1.5; else p.z *= 1.2;
                BirdFrame(q, q.shade, R, U, F); Flap(q, _KindShape[0], _KindShape2[0], i.s.y, p, n);
                o.ws = a + (R * p.x + U * p.y + F * p.z) * q.span * saturate(_EchoLook.z * 3 - h.z * 2); o.n = R * n.x + U * n.y + F * n.z; o.d = q.shade; o.cs = TransformWorldToHClip(o.ws); return o;
            }
            float4 Frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); if (dot(n, v) < 0) n = -n;
                float behind = BehindLuma(i.ws), lift = smoothstep(0.038, 0.022, behind);
                float3 c = lerp(_AmbBot.rgb, _AmbTop.rgb, n.y * 0.5 + 0.5) * 0.05 + (_SkyHor.rgb * 0.35 + _AmbTop.rgb * 0.2) * lift * 0.35;
                c += (_SunCol.rgb * 0.18 + _SkyHor.rgb * 0.2) * pow(1 - saturate(dot(n, v)), 3) * LAB_RIM; c *= 1 - 0.6 * i.d;
                float3 fog = FogColour(i.ws); float f = min(FogAmount(i.ws), 0.62);             // never quite lost in the haze
                return float4(PaintFinish(lerp(c, fog, f), i.cs.xy), 1);
            }
            ENDHLSL
        }
    }
}
