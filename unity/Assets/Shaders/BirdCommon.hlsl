#ifndef STARLINGS_BIRD_INCLUDED
#define STARLINGS_BIRD_INCLUDED
// Everything the bird shaders share: reading a bird from the texture, beating its wings, turning it, and its plumage.
#include "Assets/Shaders/Painted.hlsl"

TEXTURE2D_FLOAT(_BirdTex);
TEXTURE2D(_BirdCol); SAMPLER(sampler_BirdCol);
TEXTURE2D(_BirdNrm); SAMPLER(sampler_BirdNrm);
TEXTURE2D(_BirdOrm); SAMPLER(sampler_BirdOrm);
TEXTURE2D(_BirdExt); float _BirdHasExt;
float _BirdBase, _BirdCount, _BirdLod, _BirdMorph, _BirdHasTex, _BirdHasNrm, _BirdHasOrm;
float _BirdMinPx;
float4 _BirdHead;             // perched birds: where the neck turns (z), where the head begins and ends (y)
float4 _BirdView;             // view height, span of a starling, zoom 0..1, high contrast
float4 _KindShape[13], _KindShape2[13];

#define K_STARLING 0
#define K_WAXWING 1
#define K_SWIFT 2
#define K_SWALLOW 3
#define K_GOLDFINCH 4
#define K_LAPWING 5
#define K_DUNLIN 6
#define K_JACKDAW 7
#define K_GULL 8
#define K_GOOSE 9
#define K_OWL 10
#define K_ROSE 11
#define K_WHITE 12

struct Bird { float3 pos; float span; float3 vel; float wing; float bank, glide, shade, seed; int kind; };

Bird ReadBird(float slot)
{
    int i = (int)(_BirdBase + slot + 0.5); int2 p = int2((i % 256) * 3, i / 256);
    float4 a = LOAD_TEXTURE2D_LOD(_BirdTex, p, 0), b = LOAD_TEXTURE2D_LOD(_BirdTex, p + int2(1, 0), 0), c = LOAD_TEXTURE2D_LOD(_BirdTex, p + int2(2, 0), 0);
    Bird o; o.pos = a.xyz; o.span = a.w; o.vel = b.xyz; o.wing = b.w; o.bank = c.x; o.glide = c.y; o.shade = saturate(c.z);
    float s = floor(c.w / 16 + 0.001); o.kind = (int)(c.w - s * 16 + 0.5); o.seed = s / 63.0; return o;
}

float PixelsPerUnitAt(float3 p)
{
    float w = max(0.5, dot(p - _WorldSpaceCameraPos, -UNITY_MATRIX_V[2].xyz));
    return abs(UNITY_MATRIX_P._m11) * _ScreenParams.y * 0.5 / w;
}

/// Which way the bird faces and where its back points. Seen from the side a flying bird is a thin line, so ours lean: we see backs, and a turn flashes them.
/// broad 0..1 turns the whole wing towards us (the black wave).
void BirdFrame(Bird b, float broad, out float3 R, out float3 U, out float3 F)
{
    float sp = length(b.vel);
    F = sp > 0.05 ? b.vel / sp : float3(1, 0, 0);
    F = normalize(float3(F.x, F.y * 0.86 + 0.14 * saturate(1 - sp / 7), F.z * 0.5));     // slow birds hang on their tails
    float wob = (b.seed - 0.5) * 0.5;
    float lean = 0.92 + wob - b.bank * 0.85;                                               // 0 wings edge on, 1.57 flat towards us
    if (b.kind == K_DUNLIN) lean = 0.9 + wob * 0.4 - b.bank * 1.9;                         // dunlin roll right over and flash white
    lean = lerp(lean, 1.45, broad);
    float3 toUs = float3(0, 0, -1), up = float3(0, 1, 0);
    float3 side = up - F * F.y;                                                             // the part of straight up that is square to the flight
    float sl = length(side); side = sl > 1e-3 ? side / sl : float3(-F.y, F.x, 0);
    side *= smoothstep(0.0, 0.35, sl);                                                     // going straight up there is no such side: show the back
    float3 face = normalize(toUs - F * dot(toUs, F));
    U = side * cos(lean) + face * sin(lean); U = normalize(U + face * 1e-3);
    R = normalize(cross(U, F));
}

/// Beat the wings. p and n are in the bird's own space, span 1. Returns how lit through the wing is (hand opening), rotates n with the wing.
void Flap(Bird b, float4 k1, float4 k2, float part, inout float3 p, inout float3 n)
{
    float gl = saturate(b.glide), ph = b.wing * 6.2831853;
    float fly = 1 - gl;
    float s0 = sin(ph), up = smoothstep(-0.25, 0.9, cos(ph));                              // up: the recovery stroke
    // another kind's shape on the starling's mesh
    if (_BirdMorph > 0.5 && b.kind != K_STARLING)
    {
        float ax0 = abs(p.x);
        if (part > 0.5 && part < 1.5) { p.z = (p.z + 0.01) * k1.y - 0.01 - k1.z * saturate((ax0 - 0.12) / 0.38) * saturate((ax0 - 0.12) / 0.38) * 1.2; }
        else if (part > 1.5 && part < 2.5) { float t = saturate((-0.15 - p.z) / 0.15); p.z = -0.15 - (t * 0.15) * (k1.w * (1 + k2.x * (saturate(ax0 / 0.05) * 1.1 - 0.35))); p.x *= 1 + k2.x * 0.35 * t; }
        else p.xy *= k2.w;
    }
    float ax = abs(p.x), s = p.x < 0 ? -1 : 1;
    float root = 0.045, r = max(0, ax - root), g = saturate(r / 0.42);
    if (part > 0.5 && part < 1.5)
    {
        float amp = k2.y * fly;
        float th1 = 0.10 + 0.05 * gl + amp * s0;                                           // arm
        float th2 = th1 + amp * 0.75 * (sin(ph - 1.05) - s0 * 0.35) - 0.10 * gl;          // hand follows late
        float fold = up * fly * 0.62 * k2.z + gl * 0.10;
        float hand = smoothstep(0.18, 1.0, g);
        r *= 1 - fold * 0.34 * hand;
        p.z -= fold * hand * 0.17;
        float e = smoothstep(0.05, 0.95, g), th = th1 + (th2 - th1) * e * 0.72, tl = th1 + (th2 - th1) * e;
        // twist: the wing bites on the way down
        float tw = -cos(ph) * fly * 0.35 * hand, zz = p.z - 0.02; p.y += zz * tw;
        float c = cos(th), sn = sin(th);
        float y = p.y; p.x = s * (min(ax, root) + r * c - y * sn); p.y = r * sn + y * c;
        float cl = cos(tl), sl = sin(tl); float3 q = n; q.x *= s; n = float3(s * (q.x * cl - q.y * sl), q.x * sl + q.y * cl, q.z);
        n = normalize(n - float3(0, 0, 1) * tw * n.y);
    }
    else if (part > 1.5 && part < 2.5)
    {   // the tail fans to brake and turn
        float t = saturate((-0.15 - p.z) / 0.15), fan = saturate(abs(b.bank) * 0.9 + (1 - saturate(length(b.vel) / 6)) * 0.8);
        p.x *= 1 + fan * t * 1.1; p.y += t * (0.02 * sin(ph - 1.6) * fly - fan * 0.02);
    }
    p.y -= s0 * 0.030 * fly * k2.y;                                                        // the body sinks as the wings rise
}

/// A roosting bird: breathes, looks about, now and then ruffles.
void Perch(Bird b, float part, inout float3 p, inout float3 n)
{
    float t = b.wing * 0.7 + b.seed * 40, breath = 1 + 0.014 * sin(t * 4.1);
    float head = smoothstep(_BirdHead.y, _BirdHead.z, p.y);
    float k = floor(t * 0.55), f = smoothstep(0, 0.12, frac(t * 0.55));                    // quick turns of the head, then still
    float a = lerp(PHash1(k - 1 + b.seed * 91), PHash1(k + b.seed * 91), f) * 2 - 1; a *= 0.95 * head;
    float c = cos(a), s = sin(a); float2 h = p.xz - float2(0, _BirdHead.x); h = float2(h.x * c + h.y * s, -h.x * s + h.y * c); p.xz = h + float2(0, _BirdHead.x);
    n.xz = float2(n.x * c + n.z * s, -n.x * s + n.z * c);
    float ruffle = pow(saturate(sin(t * 0.31 + b.seed * 20)), 24) * 0.10;
    if (part < 0.5 || part > 4.5) p.x *= breath + ruffle * (1 - head);
}

// ---- Plumage ------------------------------------------------------------------------------------------------------------
struct Plumage { float3 albedo, sheen; float gloss, trans; };

float3 Sheen(float h)
{   // oil on dark water: violet, blue, green, bronze and round again
    float3 v = float3(0.42, 0.12, 0.80), t = float3(0.05, 0.48, 0.55), g = float3(0.12, 0.62, 0.26), b = float3(0.80, 0.44, 0.12);
    h = frac(h) * 4; return h < 1 ? lerp(v, t, h) : h < 2 ? lerp(t, g, h - 1) : h < 3 ? lerp(g, b, h - 2) : lerp(b, v, h - 3);
}

/// o: place on the bird, span 1 (flying) or height 1 (perched). top: 1 back or upper wing, 0 belly or under wing. px: wingspan in pixels
Plumage Feathers(int kind, float seed, float3 o, float part, float top, float nv, float px, float perched)
{
    Plumage m; float ax = abs(o.x);
    float wing = part > 0.5 && part < 1.5 ? 1 : 0; float tail = part > 1.5 && part < 2.5 ? 1 : 0, bill = part > 2.5 && part < 3.5 ? 1 : 0, leg = part > 3.5 && part < 4.5 ? 1 : 0, folded = part > 4.5 && part < 5.5 ? 1 : 0;
    float along = perched > 0.5 ? lerp(-0.30, 0.26, saturate(o.y * 0.75 + o.z * 0.35 + 0.12)) : o.z;  // -0.3 tail .. 0.26 bill
    float head = smoothstep(0.115, 0.16, along) * (1 - wing) * (1 - tail) * (1 - folded);
    float quill = saturate((ax - 0.2) / 0.3) * wing;                                       // 0 arm .. 1 tip
    float belly = (1 - top) * (1 - wing) * (1 - tail) * (1 - head * 0.6);
    if (folded > 0.5) wing = 1;

    m.albedo = float3(0.020, 0.017, 0.021); m.gloss = 0.7; m.trans = wing * 0.55 + tail * 0.45;
    float region = head * 0.74 + wing * 0.46 + tail * 0.52 + (1 - head) * (1 - wing) * (1 - tail) * 0.10;
    m.sheen = Sheen(region + nv * 0.30 + seed * 0.08 + along * 0.25) * (1 - 0.68 * wing) * (1 - 0.5 * tail);
    float3 billCol = float3(0.62, 0.47, 0.06), legCol = float3(0.30, 0.12, 0.07);

    if (kind == K_WAXWING)
    {
        float3 fawn = float3(0.36, 0.235, 0.165); m.albedo = lerp(fawn, float3(0.075, 0.07, 0.075), wing); m.albedo = lerp(m.albedo, float3(0.42, 0.24, 0.15), head * 0.7);
        float edge = wing * smoothstep(0.75, 0.9, ax / 0.5 + (o.z < -0.08 ? 0.12 : 0)); m.albedo = lerp(m.albedo, float3(0.85, 0.62, 0.08), edge * 0.7);
        m.albedo = lerp(m.albedo, float3(0.10, 0.09, 0.09), tail); m.albedo = lerp(m.albedo, float3(0.92, 0.70, 0.06), tail * smoothstep(-0.265, -0.275, o.z));
        m.sheen *= 0.12; billCol = 0.03;
    }
    else if (kind == K_SWIFT) { m.albedo = float3(0.042, 0.032, 0.026); m.albedo = lerp(m.albedo, float3(0.35, 0.30, 0.25), head * (1 - top) * 0.6); m.sheen *= 0.18; billCol = 0.02; }
    else if (kind == K_SWALLOW)
    {
        m.albedo = float3(0.018, 0.026, 0.070); m.albedo = lerp(m.albedo, float3(0.66, 0.55, 0.42), belly); m.albedo = lerp(m.albedo, float3(0.42, 0.10, 0.04), head * (1 - top));
        m.albedo = lerp(m.albedo, float3(0.30, 0.26, 0.22), wing * (1 - top) * (1 - quill) * 0.8); m.sheen = float3(0.05, 0.11, 0.42) * top * (1 - 0.6 * wing); billCol = 0.02;
    }
    else if (kind == K_GOLDFINCH)
    {
        m.albedo = lerp(float3(0.34, 0.20, 0.10), float3(0.62, 0.52, 0.40), belly); m.albedo = lerp(m.albedo, float3(0.022, 0.018, 0.018), max(wing, tail));
        float bar = wing * smoothstep(0.020, -0.005, o.z) * smoothstep(-0.075, -0.05, o.z) * smoothstep(0.06, 0.09, ax) * smoothstep(0.46, 0.40, ax); m.albedo = lerp(m.albedo, float3(1.0, 0.66, 0.03), bar);
        m.albedo = lerp(m.albedo, float3(0.62, 0.04, 0.03), head * smoothstep(0.18, 0.20, along)); m.albedo = lerp(m.albedo, 0.75, (1 - wing) * (1 - tail) * top * smoothstep(-0.10, -0.13, o.z)); m.sheen *= 0.10; billCol = float3(0.6, 0.45, 0.35);
    }
    else if (kind == K_LAPWING)
    {
        m.albedo = lerp(float3(0.022, 0.050, 0.036), float3(0.80, 0.78, 0.74), belly); m.albedo = lerp(m.albedo, float3(0.78, 0.76, 0.72), wing * (1 - top) * (1 - smoothstep(0.24, 0.29, ax)));
        m.albedo = lerp(m.albedo, 0.75, wing * smoothstep(0.455, 0.475, ax)); m.albedo = lerp(m.albedo, float3(0.02, 0.02, 0.02), head); m.albedo = lerp(m.albedo, 0.8, tail * smoothstep(-0.25, -0.22, o.z));
        m.sheen = lerp(m.sheen, float3(0.07, 0.36, 0.20), 0.7) * top * (1 - 0.65 * wing); billCol = 0.02;
    }
    else if (kind == K_DUNLIN)
    {
        m.albedo = lerp(float3(0.165, 0.135, 0.115), float3(0.88, 0.86, 0.82), max(belly, wing * (1 - top) * 0.9)); float bar = wing * top * smoothstep(0.018, 0.0, abs(o.z + 0.045)); m.albedo = lerp(m.albedo, 0.8, bar); m.sheen *= 0.08; billCol = 0.02;
    }
    else if (kind == K_JACKDAW) { m.albedo = float3(0.020, 0.020, 0.025); m.albedo = lerp(m.albedo, float3(0.16, 0.16, 0.18), head * smoothstep(0.185, 0.15, along)); m.sheen = float3(0.16, 0.18, 0.50) * 0.7; billCol = 0.02; }
    else if (kind == K_GULL)
    {
        m.albedo = float3(0.78, 0.78, 0.77); m.albedo = lerp(m.albedo, float3(0.30, 0.33, 0.37), wing * top); float tip = wing * smoothstep(0.385, 0.42, ax); m.albedo = lerp(m.albedo, 0.025, tip); m.albedo = lerp(m.albedo, 0.8, wing * smoothstep(0.485, 0.495, ax));
        m.sheen = 0.03; billCol = float3(0.75, 0.42, 0.05); legCol = float3(0.6, 0.35, 0.25);
    }
    else if (kind == K_GOOSE)
    {
        m.albedo = lerp(float3(0.155, 0.120, 0.095), float3(0.42, 0.37, 0.31), belly); m.albedo = lerp(m.albedo, float3(0.085, 0.07, 0.06), wing * smoothstep(-0.02, -0.06, o.z)); m.albedo = lerp(m.albedo, float3(0.045, 0.036, 0.03), head);
        m.albedo = lerp(m.albedo, 0.72, (1 - wing) * smoothstep(-0.12, -0.145, o.z) * (1 - tail)); m.sheen = 0.02; billCol = float3(0.45, 0.20, 0.10);
    }
    else if (kind == K_OWL) { m.albedo = lerp(float3(0.52, 0.35, 0.17), float3(0.86, 0.82, 0.76), max(belly, (1 - top) * wing)); m.albedo = lerp(m.albedo, float3(0.85, 0.80, 0.72), head); m.sheen = 0.0; m.trans = wing * 1.1; billCol = float3(0.5, 0.42, 0.35); }
    else if (kind == K_ROSE) { m.albedo = lerp(float3(0.78, 0.36, 0.33), float3(0.022, 0.017, 0.022), saturate(head + wing + tail)); m.sheen *= saturate(head + wing + tail); billCol = float3(0.75, 0.42, 0.32); }
    else if (kind == K_WHITE) { m.albedo = lerp(float3(0.90, 0.87, 0.82), float3(0.80, 0.74, 0.68), quill); m.sheen = Sheen(nv * 0.5 + seed) * 0.12; m.trans = wing * 1.3 + tail; billCol = float3(0.80, 0.55, 0.20); }

    if (bill > 0.5) { m.albedo = billCol; m.sheen = 0; m.trans = 0.1; m.gloss = 0.5; }
    if (leg > 0.5) { m.albedo = legCol; m.sheen = 0; m.trans = 0; m.gloss = 0.3; }

    // Close up: barbs, quills and October's pale spots
    float near = smoothstep(34, 90, px) * LAB_NOISE;
    if (near > 0.01 && _BirdHasTex < 0.5)
    {
        float q = 0;
        if (folded > 0.5) { q = frac((o.y * 0.6 - o.z) * 17); q = smoothstep(0.80, 1.0, q); }
        else if (wing > 0.5)
        {
            float2 w = float2(ax - 0.16, o.z - 0.07); float fanq = atan2(-w.y, max(w.x, 0.001)) * 8.5, arm = ax * 46; q = frac(lerp(arm, fanq, smoothstep(0.19, 0.23, ax)));
            float rows = smoothstep(-0.055, -0.045, o.z + (ax > 0.2 ? (ax - 0.2) * 0.5 : 0)); q = smoothstep(0.78, 0.98, q) * (1 - rows * 0.6);
        }
        else if (tail > 0.5) { q = smoothstep(0.80, 0.98, frac(ax * 60 + 0.4)); }
        float3 edge = kind == K_STARLING ? float3(0.30, 0.19, 0.095) : m.albedo * 1.8 + 0.02;                // buff feather edges
        m.albedo = lerp(m.albedo, edge, q * near * 0.65); m.sheen *= 1 - q * 0.6 * near;
        if (kind == K_STARLING && wing < 0.5 && tail < 0.5 && bill < 0.5 && leg < 0.5)
        {
            float2 sp = perched > 0.5 ? float2(o.x + o.z * 0.4, o.y) * 17 : float2(o.x, o.z * 0.72) * 78; sp.x += floor(sp.y) * 0.5;
            float2 c = floor(sp), f = frac(sp) - 0.5; float rnd = PHash(c + 17); f -= (float2(rnd, frac(rnd * 7.3)) - 0.5) * 0.45;
            float d = length(f * float2(1.5, 1.0)) - 0.13 - 0.10 * frac(rnd * 13.7); float spot = smoothstep(0.10, -0.02, d) * step(0.22, rnd);
            m.albedo = lerp(m.albedo, lerp(float3(0.62, 0.50, 0.34), float3(0.80, 0.77, 0.70), head), spot * near * (0.55 + 0.3 * belly)); m.sheen *= 1 - spot * near;
        }
        float2 eye = perched > 0.5 ? float2(o.z - 0.195, o.y - 0.905) * 0.30 : float2(o.z - 0.200, o.y - 0.012);
        if (wing + tail + bill + leg < 0.5 && (perched > 0.5 || ax > 0.012)) { float de = length(eye); m.albedo = lerp(m.albedo, 0.004, smoothstep(0.0085, 0.006, de)); m.sheen = lerp(m.sheen, float3(1.6, 1.5, 1.3), smoothstep(0.0026, 0.0012, length(eye - float2(0.002, 0.003)))); }
    }
    return m;
}

float4 _SkyMid, _SkyGlow, _SkySun;      // from the sky painter: see SkyPaint.hlsl
/// How bright the picture is behind a bird: tells ink from silver. The same recipe as the sky, without its brushwork.
float BehindLuma(float3 p)
{
    float3 d = p - _WorldSpaceCameraPos; float2 q = d.xy / max(d.z, 1); float y = abs(q.y);
    float3 c = lerp(_SkyHor.rgb, _SkyMid.rgb, smoothstep(0.0, 0.17, y)); c = lerp(c, _SkyZen.rgb, smoothstep(0.12, 0.50, y));
    float2 e = q - _SkySun.xy; e.y *= 1.25; float r = length(e); c += _SkyGlow.rgb * (exp(-r * 9.0) * 0.85 + exp(-r * 3.4) * 0.34);
    return dot(c, float3(0.25, 0.6, 0.15)) * lerp(0.5, 1, smoothstep(-0.03, 0.02, q.y));      // water is darker than the sky it mirrors
}
#endif
