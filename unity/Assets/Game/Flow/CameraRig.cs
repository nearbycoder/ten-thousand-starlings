using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// Perspective camera looking along +z at the flock plane z = 0. Owned by the flow agent.
    /// The lens is shifted, never tilted: cards stay upright, what you see at z = 0 is exactly ViewHeight tall around Focus,
    /// and the horizon sits in the lower third (HorizonY) instead of cutting the picture in half.
    public sealed class CameraRig : Module
    {
        public float ViewHeight = 11f;               // units of height visible at z = 0. About 9 for one bird, about 58 for ten thousand
        public Vector2 Focus;                        // point on the flock plane at the middle of the screen
        public float ViewWidth => ViewHeight * Aspect;
        public float Aspect { get; private set; } = 16f / 9f;
        public float EyeY { get; private set; }      // height of the camera, which is also where the horizon is drawn
        public float Distance => ViewHeight * Dist;
        public float Left => Focus.x - ViewWidth * 0.5f; public float Right => Focus.x + ViewWidth * 0.5f;
        public float Bottom => Focus.y - ViewHeight * 0.5f; public float Top => Focus.y + ViewHeight * 0.5f;

        /// Where the home tree stands and how tall it is: the Roost framing is built from these.
        public Vector2 TreeFoot = new Vector2(-14f, 0f); public float TreeHeight = 16f;
        /// Where across the screen the tree trunk sits in the Roost, 0 left .. 1 right (landscape only). The HUD may move it if a panel needs the room.
        public float RoostTreeAt = 0.44f;

        const float Dist = 1.8660254f;               // 0.5 / tan(15 degrees)
        Vector2 _fv, _look, _lookV; float _zv, _trauma, _eyeV, _t, _eye, _phaseT, _handover; bool _snap;
        bool _held; Vector2 _heldFocus; float _heldView, _heldTime = 1.2f;

        public override void Init(Director d) { base.Init(d); Aspect = PixelAspect(); Snap(); Apply(0); }

        /// 0..1, added, clamped, scaled by Options.Shake
        public void Shake(float trauma) { if (D.O.ReducedMotion) trauma *= 0.25f; _trauma = Mathf.Min(0.85f, _trauma + Mathf.Max(0, trauma)); }
        public Vector2 ScreenToPlane(Vector2 pixel)
        {
            float w = Mathf.Max(1, D.Cam.pixelWidth), h = Mathf.Max(1, D.Cam.pixelHeight);
            return new Vector2(Focus.x + (pixel.x / w - 0.5f) * ViewWidth, Focus.y + (pixel.y / h - 0.5f) * ViewHeight);
        }
        public Vector2 PlaneToScreen(Vector2 world)
        {
            float w = Mathf.Max(1, D.Cam.pixelWidth), h = Mathf.Max(1, D.Cam.pixelHeight);
            return new Vector2(((world.x - Focus.x) / ViewWidth + 0.5f) * w, ((world.y - Focus.y) / ViewHeight + 0.5f) * h);
        }
        /// Point the camera at something by hand (the ending, a closer look at a branch). Release gives it back.
        public void Hold(Vector2 focus, float viewHeight, float seconds = 1.2f) { _held = true; _heldFocus = focus; _heldView = viewHeight; _heldTime = Mathf.Max(0.05f, seconds); }
        public void Release() { if (_held) { _held = false; _handover = 1.5f; } }
        /// No easing on the next frame (a new act behind the curtain).
        public void Snap() { _snap = true; }

        public override void OnPhase(Phase from, Phase to) { _phaseT = 0; _handover = from == to ? 0 : 2.2f; _held = false; }
        public override void OnActChanged(ActId act) { _held = false; Snap(); }

        float PixelAspect() => Mathf.Clamp((float)Mathf.Max(1, D.Cam.pixelWidth) / Mathf.Max(1, D.Cam.pixelHeight), 0.3f, 5f);

        public override void Tick(float dt)
        {
            float asp = PixelAspect(); if (Mathf.Abs(asp - Aspect) > 0.2f) _snap = true; Aspect = asp; _t += dt; _phaseT += dt;
            float ease; Frame(out var focus, out float view, out ease);
            if (_held) { focus = _heldFocus; view = _heldView; ease = _heldTime * 0.45f; }
            else if (_handover > 0) { _handover -= dt; ease = Mathf.Lerp(ease, 0.85f, Mathf.Clamp01(_handover)); }
            focus = Bound(focus, view);
            if (_snap) { _snap = false; Focus = focus; ViewHeight = view; _fv = Vector2.zero; _zv = 0; _look = Vector2.zero; _eye = 0; Apply(0); return; }
            if (dt > 0)
            {
                Focus.x = Mathf.SmoothDamp(Focus.x, focus.x, ref _fv.x, ease, Mathf.Infinity, dt);
                Focus.y = Mathf.SmoothDamp(Focus.y, focus.y, ref _fv.y, ease * 1.25f, Mathf.Infinity, dt);
                ViewHeight = Mathf.SmoothDamp(ViewHeight, view, ref _zv, _held ? ease : Mathf.Max(ease * 1.6f, 0.9f), Mathf.Infinity, dt);
                _trauma = Mathf.Max(0, _trauma - dt * 1.35f);
            }
            Apply(dt);
        }

        /// What the picture should be, for this phase.
        void Frame(out Vector2 focus, out float view, out float ease)
        {
            var g = G; var f = g.Flock; bool tall = Aspect < 1f; ease = 0.42f;
            switch (g.Phase)
            {
                case Phase.Title:
                {
                    // The tree on the left, a lot of sky to the right for the title and the one bird.
                    view = tall ? Mathf.Max(24f, TreeHeight * 1.05f / Mathf.Max(0.45f, Aspect)) : 20f; view = Mathf.Min(view, 38f);
                    float x = tall ? TreeFoot.x + view * Aspect * 0.12f : TreeFoot.x + (0.5f - 0.24f) * view * Aspect;
                    focus = new Vector2(x, view * 0.36f); ease = 1.1f; return;
                }
                case Phase.Roost:
                {
                    view = TreeHeight * 1.3f; float need = TreeHeight * 1.12f / Aspect; if (need > view) view = need; view = Mathf.Min(view, 44f);
                    float x = tall ? TreeFoot.x : TreeFoot.x + (0.5f - RoostTreeAt) * view * Aspect;
                    focus = new Vector2(x, tall ? TreeFoot.y + TreeHeight * 0.5f + view * 0.03f : view * 0.41f); ease = 0.85f; return;
                }
            }
            // Following the flock.
            int n = Mathf.Max(1, Mathf.Max(f.Count, (int)System.Math.Min(10000, g.S.Flock)));
            float size = Mathf.Log10(n) * 0.25f; view = 9f + 49f * Mathf.Pow(Mathf.Clamp01(size), 1.55f);
            float sx = Mathf.Clamp(f.SpreadX, 0.1f, 80f), sy = Mathf.Clamp(f.SpreadY, 0.1f, 50f);
            float fit = Mathf.Max(sy * 3.6f, sx * 3.4f / Mathf.Max(Aspect, 0.8f)); view = Mathf.Lerp(view, Mathf.Clamp(fit, view * 0.8f, view * 1.35f), 0.55f);
            if (tall) view *= Mathf.Lerp(1.5f, 1f, Mathf.Clamp01((Aspect - 0.45f) / 0.55f)); else if (Aspect > 2.1f) view *= 0.93f;
            // Rise a little to keep the water in the picture before letting it go.
            float cx = f.CenterX, cy = f.CenterY; if (float.IsNaN(cx) || float.IsNaN(cy)) { cx = 0; cy = 5; }
            float whole = (Mathf.Max(cy, 0) + sy) / 0.82f; view = Mathf.Max(view, Mathf.Min(whole, view * 1.42f)); view = Mathf.Clamp(view, 9f, tall ? 78f : 62f);

            G.Narrow = Mathf.Clamp01(view * Aspect / Mathf.Max(1f, G.ViewHint * 16f / 9f)); float width = view * Aspect; float speed = Mathf.Clamp01(f.MeanSpeed / Mathf.Max(4f, f.Tuning.MaxSpeed));
            Vector2 want = new Vector2(f.HeadingX * width * 0.15f, f.HeadingY * view * 0.05f) * speed;
            if (D.Lead.Active) want += Vector2.ClampMagnitude(new Vector2(D.Lead.X - cx, D.Lead.Y - cy), view * 0.6f) * 0.16f;
            float dt = Time.deltaTime; _look = _snap ? Vector2.zero : Vector2.SmoothDamp(_look, want, ref _lookV, 0.75f, Mathf.Infinity, Mathf.Max(dt, 1e-4f));
            // The flock rides a little above the middle; the water line lies on the lower fifth while it can.
            float low = view * 0.33f, y = Mathf.Max(low, cy + _look.y - view * 0.08f);
            float keep = view * 0.455f; if (y > keep) { float over = y - keep; y = keep + over * Mathf.Clamp01(over / (view * 0.22f)); }   // hold the water line in frame, then follow
            y = Mathf.Max(y, cy + sy * 1.4f - view * 0.5f + view * 0.06f);
            focus = new Vector2(cx + _look.x, y);
            if (g.Phase == Phase.Settling)
            {
                // The flock pours home: drift from the birds to the tree as they come in.
                float k = Mathf.SmoothStep(0, 1, Mathf.Clamp01(_phaseT / 5f)); float tv = Mathf.Max(TreeHeight * 1.45f, TreeHeight * 1.12f / Aspect); tv = Mathf.Min(tv, 46f); var tf = new Vector2(tall ? TreeFoot.x : TreeFoot.x + (0.5f - RoostTreeAt) * tv * Aspect * 0.6f, tv * 0.4f);
                float near = Mathf.Clamp01(1f - (Mathf.Abs(cx - TreeFoot.x) - 10f) / 50f); k = Mathf.Max(k * 0.55f, k * near); focus = Vector2.Lerp(focus, tf, k); view = Mathf.Lerp(view, Mathf.Max(tv, view * 0.72f), k); ease = 0.8f;
            }
            else if (g.Phase == Phase.Migration) { view = Mathf.Max(view, 34f); focus.y = Mathf.Max(focus.y, view * 0.36f); ease = 0.9f; }
            else if (g.Phase == Phase.Ending || g.Phase == Phase.Credits) { float w = Mathf.SmoothStep(0, 1, Mathf.Clamp01(_phaseT / 14f)); view = Mathf.Lerp(view, tall ? 74f : 60f, w * 0.8f); focus.y = Mathf.Lerp(focus.y, view * 0.36f, w); ease = 1.4f; }
        }

        Vector2 Bound(Vector2 c, float view)
        {
            float half = view * Aspect * 0.5f, a = TreeFoot.x - 16f, b = Mathf.Max(a + 20f, G.Act.Width + 10f);
            if (G.Phase == Phase.Title || G.Phase == Phase.Roost) a = Mathf.Min(a, TreeFoot.x - half); if (_held) return c;
            c.x = b - a <= half * 2 ? (a + b) * 0.5f : Mathf.Clamp(c.x, a + half, b - half);
            c.y = Mathf.Clamp(c.y, view * 0.30f, Mathf.Max(view * 0.46f, Mathf.Max(G.Act.Height, 30f) + 10f - view * 0.35f)); return c;
        }

        void Apply(float dt)
        {
            var cam = D.Cam; float calm = D.O.ReducedMotion ? 0.25f : 1f;
            Vector2 drift = new Vector2(Mathf.PerlinNoise(_t * 0.07f, 3.1f) - 0.5f, Mathf.PerlinNoise(7.7f, _t * 0.09f) - 0.5f) * (ViewHeight * 0.022f * calm);
            float s = _trauma * _trauma * Mathf.Clamp(D.O.Shake, 0, 1.5f); Vector2 jolt = Vector2.zero; float roll = 0;
            if (s > 1e-4f) { float k = _t * 17f; jolt = new Vector2(Mathf.PerlinNoise(k, 0.3f) - 0.5f, Mathf.PerlinNoise(0.7f, k) - 0.5f) * (ViewHeight * 0.045f * s); roll = (Mathf.PerlinNoise(k, 9.2f) - 0.5f) * 1.6f * s; }
            // The horizon: lower third while the water is in frame, sinking as we climb, never out of the picture.
            float line = 0.5f - Focus.y / ViewHeight;                                   // screen height of the water line at z = 0, 0 bottom .. 1 top
            float hz = Mathf.Clamp(line + 0.21f, 0.15f, 0.42f); float eye = Mathf.Max(ViewHeight * 0.1f, Bottom + hz * ViewHeight);
            _eye = _eye == 0 || dt <= 0 ? eye : Mathf.SmoothDamp(_eye, eye, ref _eyeV, 0.3f, Mathf.Infinity, dt); EyeY = _eye;
            float d = Distance; var c = Focus + jolt; float half = ViewHeight * 0.5f;
            var p = new Vector3(c.x + drift.x, EyeY + drift.y + jolt.y, -d); cam.transform.SetPositionAndRotation(p, Quaternion.Euler(0, 0, roll));
            float n = Mathf.Max(0.3f, d * 0.06f), far = Mathf.Max(900f, d + 700f); cam.nearClipPlane = n; cam.farClipPlane = far; cam.fieldOfView = 30f;
            float q = n / d; float l = (-half * Aspect + c.x - p.x) * q, r = (half * Aspect + c.x - p.x) * q, bt = (c.y - half - p.y) * q, tp = (c.y + half - p.y) * q;
            cam.projectionMatrix = Matrix4x4.Frustum(l, r, bt, tp, n, far);
        }
    }
}
