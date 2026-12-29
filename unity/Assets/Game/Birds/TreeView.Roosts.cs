using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
using UnityEngine.InputSystem;
namespace Starlings
{
    /// The roosts: which twig belongs to which upgrade, the birds that live there, and choosing one.
    public sealed partial class TreeView
    {
        // Feet to crown in units, by BirdKind. A little larger than life: they have to be read from across the marsh.
        static readonly float[] tallOf = { 0.60f, 0.66f, 0.50f, 0.52f, 0.50f, 0.92f, 0.58f, 0.92f, 1.10f, 1.55f, 1.18f, 0.62f, 0.66f };
        const int MaxFlock = 5;                 // birds at one roost
        const float FarX = 34f;

        List<UpgradeDef> ups; readonly Dictionary<string, int> ix = new Dictionary<string, int>();
        Vector3[] home, cur; Vector3[][] seats; Vector3[][] leadSeats; float[] show, ready, leadK; bool[] shown; int[] kindOf;
        struct Sitter { public bool On, Air, Away; public Vector3 Seat, From, To, P, V; public float T, Dur, Delay, Face, FaceTo, NextLook, HopT, HopX, HopTo; public bool Lands; }
        Sitter[] sit;                           // ups.Count * MaxFlock
        bool snapNext = true; float refresh, focusLight, pressT; Vector2 focusAt; bool keysFocus; Vector2 lastPointer; bool pointerKnown; Vector2 pointerWorld; bool pointerNear; System.Random rnd = new System.Random(1971);

        int IndexOf(UpgradeDef u) => u != null && u.Id != null && ix.TryGetValue(u.Id, out int i) ? i : -1;
        bool Shown(int i) => i >= 0 && shown[i];
        float R01() => (float)rnd.NextDouble();

        void InitRoosts()
        {
            ups = Content.Upgrades; int n = ups.Count; for (int i = 0; i < n; i++) ix[ups[i].Id] = i;
            home = new Vector3[n]; cur = new Vector3[n]; seats = new Vector3[n][]; show = new float[n]; ready = new float[n]; leadK = new float[n]; shown = new bool[n]; sit = new Sitter[n * MaxFlock];
            // Where each roost would like to be. The list was laid out for an upright tree; ours has leaned for sixty years.
            var want = new Vector2[n]; var low = new List<int>(); var high = new List<int>();
            for (int i = 0; i < n; i++)
            {
                float ty = ups[i].TreeY, tx = ups[i].TreeX, y = ty * 16f, c = Mathf.Lerp(0.6f, 5.0f, Mathf.Clamp01((y - 1.5f) / 13.5f)), hw = y < 4 ? 5.6f : y < 10 ? 7.0f : Mathf.Lerp(7.0f, 3.6f, (y - 10) / 5f);
                want[i] = new Vector2(c + (tx - 0.5f) * 2f * hw, y); (ty < 0.18f && data.fx != null && data.fx.Length > 0 ? low : high).Add(i);
            }
            Assign(low, want, data.fx, data.fy, null, 1.05f); Assign(high, want, data.ax, data.ay, data.az, CardZ);
            for (int i = 0; i < n; i++) { cur[i] = home[i]; }
            BuildSeats();
        }
        /// Every roost to its own place, near where it asked to be: first come, then trade while trading helps.
        void Assign(List<int> who, Vector2[] want, float[] x, float[] y, float[] z, float z0)
        {
            int m = x.Length, n = who.Count; if (n == 0) return; var at = new int[n]; var used = new int[m]; for (int j = 0; j < m; j++) used[j] = -1;
            for (int a = 0; a < n; a++)
            {
                int best = -1; float bd = 1e9f; for (int j = 0; j < m; j++) { if (used[j] >= 0) continue; float d = Cost(want[who[a]], x[j], y[j]); if (d < bd) { bd = d; best = j; } }
                at[a] = best; if (best >= 0) used[best] = a;
            }
            for (int round = 0; round < 40; round++)
            {
                bool better = false;
                for (int a = 0; a < n; a++)
                {
                    if (at[a] < 0) continue; float ca = Cost(want[who[a]], x[at[a]], y[at[a]]);
                    for (int j = 0; j < m; j++)
                    {
                        if (j == at[a]) continue; int b = used[j]; float now = ca + (b >= 0 ? Cost(want[who[b]], x[j], y[j]) : 0), then = Cost(want[who[a]], x[j], y[j]) + (b >= 0 ? Cost(want[who[b]], x[at[a]], y[at[a]]) : 0);
                        if (then < now - 1e-3f) { int o = at[a]; at[a] = j; used[j] = a; used[o] = b; if (b >= 0) at[b] = o; ca = Cost(want[who[a]], x[j], y[j]); better = true; }
                    }
                }
                if (!better) break;
            }
            for (int a = 0; a < n; a++)
            {
                int i = who[a], j = at[a]; if (j < 0) { home[i] = new Vector3(Foot.x + want[i].x, Foot.y + want[i].y, CardZ - 0.08f); continue; }
                home[i] = new Vector3(Foot.x + x[j], Foot.y + y[j], z != null && z.Length > j ? CardZ + z[j] : z0);
            }
        }
        static float Cost(Vector2 w, float x, float y) { float dx = w.x - x, dy = w.y - y; return dx * dx + dy * dy * 1.25f; }

        /// Seats round each roost for its other birds: real twigs near by, a bird's width apart.
        void BuildSeats()
        {
            int n = ups.Count; for (int i = 0; i < n; i++) seats[i] = Near(home[i], tallOf[(int)ups[i].Bird], i);
            int k = data.lx != null ? data.lx.Length : 0; leadSeats = new Vector3[Mathf.Max(1, k)][];
            for (int s = 0; s < leadSeats.Length; s++) leadSeats[s] = Near(k > 0 ? new Vector3(Foot.x + data.lx[s], Foot.y + data.ly[s], CardZ - 0.1f) : new Vector3(Foot.x + 5, Foot.y + 14, CardZ - 0.1f), 0.62f, -1);
        }
        Vector3[] Near(Vector3 c, float tall, int self)
        {
            var r = new Vector3[MaxFlock]; r[0] = c; int got = 1; float gap = Mathf.Max(0.34f, tall * 0.62f);
            if (data.px != null) while (got < MaxFlock)
            {
                float best = 1e9f; Vector3 bp = c;
                for (int j = 0; j < data.px.Length; j++)
                {
                    float x = Foot.x + data.px[j], y = Foot.y + data.py[j], dx = x - c.x, dy = y - c.y; if (dx * dx + dy * dy > 6.5f || y < 2.2f) continue; bool ok = true;
                    for (int g = 0; g < got && ok; g++) { float ex = x - r[g].x, ey = (y - r[g].y) * 0.8f; if (ex * ex + ey * ey < gap * gap) ok = false; }
                    if (!ok) continue; float s = Mathf.Abs(dx) + Mathf.Abs(dy) * 1.8f; if (s < best) { best = s; bp = new Vector3(x, y, CardZ - 0.09f); }
                }
                if (best > 1e8f) break; r[got++] = bp;
            }
            while (got < MaxFlock) { r[got] = c + new Vector3((got % 2 == 0 ? 1 : -1) * gap * ((got + 1) / 2), 0, -0.01f * got); got++; }
            return r;
        }

        // ---------------------------------------------------------------- who is where
        int Want(int i, out bool leading, out int slot)
        {
            var u = ups[i]; int lv = G.Level(u.Id); slot = u.Leader ? G.S.Leaders.IndexOf(u.Id) : -1; leading = lv > 0 && slot >= 0; if (lv <= 0) return 0;
            if (u.Bird == BirdKind.White) return 1; if (u.Bird == BirdKind.Owl) return Mathf.Min(2, lv);
            int c = u.Max > 1 ? 1 + lv : 2; if (leading) c++; if (u.Bird == BirdKind.Goose || u.Bird == BirdKind.Gull) c = Mathf.Min(c, 2); return Mathf.Min(MaxFlock, c);
        }
        static bool AtHome(Phase p) => p == Phase.Roost || p == Phase.Title || p == Phase.Settling || p == Phase.Credits;

        void Reconcile(bool snap)
        {
            bool homeTime = AtHome(G.Phase), gone = G.Phase == Phase.Migration || G.Phase == Phase.Ending;
            for (int i = 0; i < ups.Count; i++)
            {
                shown[i] = G.Phase == Phase.Roost && G.Visible(ups[i]); int c = Want(i, out bool leading, out int slot); bool top = leading && slot >= 0; bool away = gone || (leading && !homeTime);
                for (int k = 0; k < MaxFlock; k++)
                {
                    ref var s = ref sit[i * MaxFlock + k]; bool on = k < c;
                    if (!on) { if (s.On) { if (snap || s.Away) s.On = false; else if (!s.Air || s.Lands) Fly(ref s, OffStage(i, k), k * 0.12f, false); } continue; }
                    Vector3 seat = top ? leadSeats[slot % leadSeats.Length][k] : seats[i][k];
                    if (!s.On)
                    {
                        s = new Sitter { On = true, Seat = seat, P = seat, Face = R01() < 0.5f ? -1 : 1, NextLook = R01() * 3 }; s.FaceTo = s.Face;
                        if (away) { s.Away = true; continue; }
                        if (!snap) { s.P = OffStage(i, k); s.Away = false; Fly(ref s, seat, k * 0.28f, true); }
                    }
                    else if (away) { if (!s.Away && !(s.Air && !s.Lands)) { if (snap) s.Away = true; else Fly(ref s, OffStage(i, k), R01() * 0.9f, false); } }
                    else if (s.Away) { s.Away = false; if (snap) { s.P = seat; s.Seat = seat; s.Air = false; } else { s.P = OffStage(i, k); Fly(ref s, seat, R01() * 1.5f, true); } }
                    else if ((s.Seat - seat).sqrMagnitude > 0.01f || (s.Air && !s.Lands)) { if (snap) { s.Seat = seat; s.P = seat; s.Air = false; } else Fly(ref s, seat, k * 0.10f, true); }
                }
            }
        }
        Vector3 OffStage(int i, int k) { float h = D.Rig.ViewHeight; return new Vector3(Mathf.Max(D.Rig.Right + 3, Foot.x + 14) + k * 1.3f, Mathf.Clamp(D.Rig.Focus.y + h * (0.12f + 0.25f * R01()), 5, 40), CardZ - 1.2f); }
        static void Fly(ref Sitter s, Vector3 to, float delay, bool lands)
        {
            s.From = s.P; s.To = to; if (lands) s.Seat = to; s.T = 0; s.Delay = delay; float d = Vector2.Distance(s.P, to); s.Dur = Mathf.Clamp(0.45f + d / 13f, 0.6f, 3.0f); s.Air = true; s.Lands = lands; s.HopX = 0; s.HopTo = 0;
        }

        public override void OnPhase(Phase from, Phase to) { snapNext = from == to || to == Phase.Title || from == Phase.Title && to == Phase.Roost; refresh = 0; PerchPhase(to); if (to != Phase.Roost) FocusOn(null); keysFocus = false; }
        public override void OnActChanged(ActId act) { snapNext = true; refresh = 0; PerchAct(act); }
        public override void OnEvent(in GameEvent e)
        {
            switch (e.Kind)
            {
                case EventKind.UpgradeBought:
                    refresh = 0; if (e.Text != null && ix.TryGetValue(e.Text, out int i)) { Dip(home[i], 1.5f, 0.16f); Leaves(home[i], 4); Burst(home[i]); }
                    break;
                case EventKind.LeadersChanged: refresh = 0; break;
            }
        }

        // ---------------------------------------------------------------- every frame
        void TickRoosts(float dt)
        {
            refresh -= dt; if (refresh <= 0) { refresh = 0.25f; Reconcile(snapNext); snapNext = false; }
            bool roost = G.Phase == Phase.Roost; if (roost) Pointer(dt); else { PointerOnRoost = false; pointerNear = false; }
            blockAt = 0; float ease = 1 - Mathf.Exp(-dt * 5f); int fi = IndexOf(Focused);
            float fl = roost && fi >= 0 && shown[fi] ? 1 : 0; focusLight = Mathf.Lerp(focusLight, fl, ease); if (fi >= 0) { var ft = (Vector2)cur[fi] + new Vector2(0, tallOf[(int)ups[fi].Bird] * 0.4f); focusAt = focusLight < 0.05f ? ft : Vector2.Lerp(focusAt, ft, 1 - Mathf.Exp(-dt * 14f)); }
            var birds = D.Birds;
            for (int i = 0; i < ups.Count; i++)
            {
                var u = ups[i]; int kind = (int)u.Bird, lv = G.Level(u.Id); bool leading = lv > 0 && u.Leader && G.IsLeading(u.Id), can = shown[i] && G.CanBuy(u);
                show[i] = Mathf.Lerp(show[i], shown[i] ? 1 : 0, ease); ready[i] = Mathf.Lerp(ready[i], can ? 1 : 0, ease); leadK[i] = Mathf.Lerp(leadK[i], leading ? 1 : 0, ease);
                int slot = leading ? G.S.Leaders.IndexOf(u.Id) : -1; Vector3 place = slot >= 0 && roost ? leadSeats[slot % leadSeats.Length][0] : home[i]; place = (Vector3)((Vector2)place + Bend(place.x, place.y)) + new Vector3(0, 0, place.z); cur[i] = (cur[i] - place).sqrMagnitude > 900 ? place : Vector3.Lerp(cur[i], place, lv > 0 && slot >= 0 ? 1 - Mathf.Exp(-dt * 6f) : 1);
                if (!inView) continue;
                float h = tallOf[kind]; bool foc = i == fi && roost;
                if (roost && show[i] > 0.02f) DrawPlace(i, lv, can, foc, h);
                for (int k = 0; k < MaxFlock; k++)
                {
                    ref var s = ref sit[i * MaxFlock + k]; if (!s.On || s.Away) continue;
                    if (s.Air) { TickFlight(ref s, dt, i, k, birds, u.Bird, h); continue; }
                    // sitting: look about, look at the pointer, shuffle along, and now and then change your mind
                    s.NextLook -= dt; bool curious = pointerNear && Mathf.Abs(pointerWorld.x - s.P.x) < 7f && Mathf.Abs(pointerWorld.y - s.P.y) < 5f;
                    if (curious) s.FaceTo = pointerWorld.x > s.P.x + 0.2f ? 1 : pointerWorld.x < s.P.x - 0.2f ? -1 : s.FaceTo;
                    else if (s.NextLook <= 0) { s.NextLook = 2.5f + 7f * R01(); float r = R01(); if (r < 0.45f) s.FaceTo = -s.FaceTo; else if (r < 0.75f && u.Bird != BirdKind.Owl) { s.HopTo = Mathf.Clamp(s.HopTo + (R01() < 0.5f ? -1 : 1) * h * 0.24f, -h * 0.26f, h * 0.26f); s.HopT = 1; } }
                    s.Face = Mathf.MoveTowards(s.Face, s.FaceTo, dt * 5f); s.HopT = Mathf.Max(0, s.HopT - dt * 4.2f); s.HopX = Mathf.Lerp(s.HopTo, s.HopX, s.HopT > 0 ? 0.86f : 1f);
                    var b = Bend(s.Seat.x, s.Seat.y); float hop = s.HopT > 0 ? Mathf.Sin(s.HopT * Mathf.PI) * h * 0.22f : 0, lift = foc ? 0.05f * h * Mathf.Abs(Mathf.Sin(time * 5f + k)) * focusLight : 0;
                    s.P = new Vector3(s.Seat.x + b.x + s.HopX, s.Seat.y + b.y + hop + lift, s.Seat.z);
                    birds?.DrawPerched(3000 + i * MaxFlock + k, s.P, s.Face, u.Bird, h * (k == 0 ? 1 : 0.90f + 0.07f * ((i * 7 + k * 3) % 3)) * (1 + 0.10f * leadK[i] + (foc && k == 0 ? 0.08f * focusLight : 0)), time * (0.55f + 0.1f * k) + i * 3.7f + k * 11.3f);
                }
            }
        }

        void TickFlight(ref Sitter s, float dt, int i, int k, FlockView birds, BirdKind kind, float h)
        {
            if (s.Delay > 0) { s.Delay -= dt; if (s.From.x < D.Rig.Right + 1) birds?.DrawPerched(3000 + i * MaxFlock + k, s.From, s.Face, kind, h, time); return; }
            s.T += dt / s.Dur; if (s.T >= 1)
            {
                s.Air = false; s.P = s.To; if (!s.Lands) { s.Away = true; return; }
                s.Face = s.FaceTo = s.V.x >= 0 ? 1 : -1; s.NextLook = 1 + R01() * 2; Dip(s.To, 0.9f + h, 0.10f + 0.12f * h); if (R01() < 0.6f) Leaves(s.To, 1 + rnd.Next(3)); return;
            }
            float t = s.T, e = s.Lands ? 1 - (1 - t) * (1 - t) * (1 - t * 0.35f) : t * t * (1.6f - 0.6f * t); var to = s.To; if (s.Lands) { var b = Bend(to.x, to.y); to.x += b.x; to.y += b.y; }
            float arc = Vector2.Distance(s.From, to) * 0.16f; var p = Vector3.LerpUnclamped(s.From, to, e); p.y += Mathf.Sin(e * Mathf.PI) * arc + (s.Lands ? -Mathf.Sin(Mathf.Clamp01((t - 0.72f) / 0.28f) * Mathf.PI) * 0.35f : 0); p.z = Mathf.Lerp(p.z, CardZ - 1.0f, Mathf.Sin(t * Mathf.PI));
            var v = dt > 1e-5f ? (p - s.P) / dt : s.V; s.V = Vector3.Lerp(s.V, v, 0.5f); s.P = p; float slow = s.Lands ? Mathf.Clamp01((t - 0.8f) * 5) : 0;
            var show = s.V; if (slow > 0) show = Vector3.Lerp(show, new Vector3(Mathf.Sign(s.V.x) * 1.2f, 3.5f, 0), slow * 0.7f);
            birds?.DrawFlying(p, show, kind, h * 2.1f, time * (6.5f + 0.3f * (i % 5)) + k * 0.37f, s.Lands && t > 0.45f && t < 0.75f ? 0.8f : 0, 0, 0, 3000 + i * MaxFlock + k);
        }

        /// The place itself: a feather for "not yet", an empty nest for "soon", a glow and somebody hovering for "now".
        void DrawPlace(int i, int lv, bool can, bool foc, float h)
        {
            var u = ups[i]; float s = show[i], r = ready[i] * s, sd = i * 1.713f; Vector3 c = cur[i]; bool open = lv > 0 || G.Unlocked(u);
            if (lv == 0)
            {
                float sway = (Mathf.Sin(time * 1.1f + sd) * 7f + Mathf.Sin(time * 2.7f + sd * 3) * 2.5f) * wind;
                if (open) { float nh = Mathf.Clamp(h * 0.62f, 0.38f, 0.8f); DrawSmall(nest, new Vector3(c.x, c.y - nh * 0.16f, c.z + 0.02f), nh, sway * 0.25f, s, Mathf.Lerp(0.72f, 1.25f, Mathf.Max(r, foc ? 1 : 0)), false); if (nest == null) Mark(CellRing, c.x, c.y + 0.1f, 0.5f, 0.3f, sway * 0.02f, new Color(0.30f, 0.20f, 0.11f), 0.9f * s, 0); }
                else { DrawSmall(feather, new Vector3(c.x, c.y + 0.04f, c.z), foc ? 0.95f : 0.66f, sway, s * (foc ? 0.95f : 0.62f), foc ? 1.25f : 0.72f, true); if (feather == null) Mark(CellLeaf, c.x, c.y - 0.4f, 0.12f, 0.5f, sway * 0.02f, new Color(0.2f, 0.18f, 0.18f), 0.8f * s, 0); }
            }
            if (lv == 0 && open && r < 0.98f)
            {   // an empty nest is dark wood on dark wood: a little light finds it, more of it the nearer you are to its price
                float near = Mathf.Clamp01((float)(G.Wallet(u.Pay) / System.Math.Max(1, G.CostOf(u)))), a = (0.16f + 0.20f * near * near) * (1 - r) * s * (0.88f + 0.12f * Mathf.Sin(time * 1.4f + sd));
                Mark(CellGlow, c.x, c.y + 0.08f, 1.5f, 1.3f, 0, u.Pay == Currency.Murmur ? new Color(0.70f, 0.66f, 1.0f) : u.Pay == Currency.North ? new Color(0.62f, 0.95f, 0.88f) : new Color(1.0f, 0.78f, 0.46f), a, 1);
            }
            if (r > 0.02f)
            {
                float pulse = 0.82f + 0.18f * Mathf.Sin(time * 2.1f + sd); var warm = u.Pay == Currency.Murmur ? new Color(0.62f, 0.60f, 1.0f) : u.Pay == Currency.North ? new Color(0.55f, 0.95f, 0.85f) : new Color(1.0f, 0.66f, 0.28f);
                float big = (lv > 0 ? 0.75f : 1f); Mark(CellGlow, c.x, c.y + h * 0.35f, 2.3f * big * pulse, 2.3f * big * pulse, 0, warm, 0.42f * r * pulse * big, 1); Mark(CellGlow, c.x, c.y + h * 0.2f, 0.9f * big, 0.9f * big, 0, warm * 1.4f, 0.34f * r * big, 1);
                if (lv < u.Max && D.Birds != null)
                {   // somebody small, thinking about it
                    float t = time * 1.3f + sd; var p = new Vector3(c.x + Mathf.Sin(t) * 0.34f + Mathf.Sin(t * 2.3f) * 0.08f, c.y + h * 0.9f + 0.35f + Mathf.Sin(t * 1.7f) * 0.13f, c.z - 0.3f); float hs = h * (lv > 0 ? 1.15f : 1.45f) * s * Mathf.SmoothStep(0, 1, r);
                    if (lv == 0) D.Birds.DrawFlying(p, new Vector3(Mathf.Cos(t) * 1.6f, 2.6f, 0), u.Bird, hs, time * 7.5f + sd, 0, 0, 0, 3400 + i);
                }
            }
            if (foc && focusLight > 0.02f)
            {   // two loose strokes round the chosen roost. They turn slowly and never quite meet.
                float q = 1 + 0.05f * Mathf.Sin(time * 3f) - 0.18f * pressT, z = (Mathf.Max(0.62f, h * 0.86f)) * 2f * q; var ink = new Color(1.0f, 0.90f, 0.70f); float y = c.y + (lv == 0 && !open ? -0.42f : h * 0.42f);
                Mark(CellRing, focusAt.x, y, z, z, time * 0.35f, ink, 0.95f * focusLight, 0.85f); Mark(CellGlow, focusAt.x, y, z * 1.5f, z * 1.5f, 0, new Color(1f, 0.75f, 0.42f), 0.26f * focusLight, 1);
            }
            if (leadK[i] > 0.02f && lv > 0) Mark(CellGlow, c.x, c.y + h * 0.5f, 2.6f, 2.0f, 0, new Color(1f, 0.80f, 0.50f), 0.20f * leadK[i] * s, 1);
        }

        // ---------------------------------------------------------------- pointer: hover and press
        void Pointer(float dt)
        {
            bool down = false, have = false; Vector2 p = lastPointer; var ts = Touchscreen.current; var ms = Mouse.current; bool touch = false;
            if (ts != null && (ts.primaryTouch.press.isPressed || ts.primaryTouch.press.wasReleasedThisFrame)) { p = ts.primaryTouch.position.ReadValue(); have = true; touch = true; down = ts.primaryTouch.press.wasPressedThisFrame; }
            else if (ms != null) { p = ms.position.ReadValue(); have = true; down = ms.leftButton.wasPressedThisFrame; }
            if (!have || D.Capturing) { pointerNear = false; PointerOnRoost = false; return; }
            bool moved = !pointerKnown || (p - lastPointer).sqrMagnitude > 4f; pointerKnown = true; lastPointer = p; if (moved || down) keysFocus = false;
            pointerWorld = D.Rig.ScreenToPlane(p); pointerNear = !D.PointerOverUi && !keysFocus; if (D.PointerOverUi) { PointerOnRoost = false; return; }
            if (keysFocus && !down) return;
            float reach = Mathf.Max(touch ? 40f : 26f, D.Cam.pixelHeight * (touch ? 0.050f : 0.034f)); int best = -1; float bd = reach * reach;
            for (int i = 0; i < ups.Count; i++)
            {
                if (!shown[i]) continue; float d = (AnchorScreen(ups[i]) - p).sqrMagnitude; if (G.Level(ups[i].Id) == 0 && !G.Unlocked(ups[i])) d = Mathf.Min(d, (D.Rig.PlaneToScreen(Flat(cur[i] + new Vector3(0, -0.45f, 0))) - p).sqrMagnitude); if (d < bd) { bd = d; best = i; }
            }
            PointerOnRoost = best >= 0; if (best >= 0 && (moved || down)) FocusOn(ups[best]); if (down && best >= 0) Press(ups[best]);
        }
    }
}
