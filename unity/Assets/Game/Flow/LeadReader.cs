using Starlings.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;
namespace Starlings
{
    public enum LeadDevice { Mouse, Touch, Keys, Pad }

    /// Mouse, touch, keys and stick, turned into one thing: a thought on the flock plane, and whether it is held close.
    public sealed class LeadReader
    {
        readonly Director D;
        public LeadDevice Device { get; private set; } = Application.isMobilePlatform ? LeadDevice.Touch : LeadDevice.Mouse;
        public event System.Action<LeadDevice> DeviceChanged;
        public bool AnyPress { get; private set; }           // a button, key or finger went down this frame

        Vector2 _steer, _steerV, _plane; bool _seen; float _still, _lift; Vector2 _anchor; bool _touching, _holdGather; int _lead = -1; Vector2 _mouse; bool _mouseKnown;
        public LeadReader(Director d) { D = d; }
        public void Forget() { _touching = false; _lead = -1; _holdGather = false; _still = 0; _steer = Vector2.zero; _steerV = Vector2.zero; }
        void Use(LeadDevice d) { if (Device == d) return; Device = d; _steer = Vector2.zero; DeviceChanged?.Invoke(d); }

        public LeadInput Read(float dt)
        {
            AnyPress = false; var r = new LeadInput { X = _plane.x, Y = _plane.y };
            var kb = Keyboard.current; var pad = Gamepad.current; var ms = Mouse.current; var ts = Touchscreen.current;

            // What moved last leads.
            Vector2 keys = Vector2.zero; bool space = false;
            if (kb != null)
            {
                if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) keys.x -= 1; if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) keys.x += 1;
                if (kb.sKey.isPressed || kb.downArrowKey.isPressed) keys.y -= 1; if (kb.wKey.isPressed || kb.upArrowKey.isPressed) keys.y += 1;
                space = kb.spaceKey.isPressed; if (keys != Vector2.zero || space && !_seen) Use(LeadDevice.Keys); if (kb.anyKey.wasPressedThisFrame) AnyPress = true;
            }
            Vector2 stick = Vector2.zero; bool grip = false;
            if (pad != null)
            {
                stick = pad.leftStick.ReadValue(); if (stick.sqrMagnitude < 0.02f) stick = pad.dpad.ReadValue(); grip = pad.rightTrigger.ReadValue() > 0.35f || pad.buttonSouth.isPressed;
                if (stick.sqrMagnitude > 0.05f || grip) Use(LeadDevice.Pad); if (pad.buttonSouth.wasPressedThisFrame || pad.startButton.wasPressedThisFrame) AnyPress = true;
            }
            int fingers = 0; TouchControl lead = null;
            if (ts != null)
            {
                foreach (var t in ts.touches) { if (!t.press.isPressed) continue; fingers++; if (t.touchId.ReadValue() == _lead) lead = t; else if (lead == null && _lead < 0) lead = t; }
                if (fingers > 0) { if (lead == null) foreach (var t in ts.touches) if (t.press.isPressed) { lead = t; break; } Use(LeadDevice.Touch); }
            }
            bool click = false;
            if (ms != null && fingers == 0)
            {
                var m = ms.position.ReadValue(); bool down = ms.leftButton.isPressed || ms.rightButton.isPressed;
                if (!_mouseKnown) { _mouseKnown = true; _mouse = m; } else if ((m - _mouse).sqrMagnitude > 2f || down) { if (_lift <= 0 || Device != LeadDevice.Touch) { Use(LeadDevice.Mouse); _seen = true; } _mouse = m; }
                click = down && !D.PointerOverUi; if (ms.leftButton.wasPressedThisFrame) AnyPress = true;
            }

            var G = D.G; float view = D.Rig.ViewHeight; var c = new Vector2(G.Flock.CenterX, G.Flock.CenterY);
            switch (Device)
            {
                case LeadDevice.Mouse:
                    if (!_seen) return r;
                    var size = new Vector2(D.Cam.pixelWidth, D.Cam.pixelHeight); var mp = new Vector2(Mathf.Clamp(_mouse.x, 0, size.x), Mathf.Clamp(_mouse.y, 0, size.y));
                    _plane = D.Rig.ScreenToPlane(mp); r.Active = true; r.Gather = click || space; break;
                case LeadDevice.Touch:
                    if (lead != null)
                    {
                        int id = lead.touchId.ReadValue(); var p = lead.position.ReadValue(); float h = D.Cam.pixelHeight, dpi = Mathf.Max(120f, Screen.dpi);
                        if (!_touching || id != _lead) { if (!_touching) AnyPress = true; _touching = true; _lead = id; _anchor = p; _still = 0; _holdGather = false; }
                        if (D.PointerOverUi) { _still = 0; r.Active = _seen; break; }
                        _seen = true;
                        if ((p - _anchor).magnitude > dpi * 0.11f) { _anchor = p; _still = 0; _holdGather = false; } else { _still += dt; if (_still > 0.6f) _holdGather = true; }
                        // The flock flies above the finger, not under it. Near the top the gap closes so the whole sky can be reached.
                        float gap = Mathf.Min(h * 0.13f, dpi * 0.62f), room = Mathf.Clamp01((h - p.y) / (gap * 3f)); p.y += gap * room;
                        _plane = D.Rig.ScreenToPlane(p); r.Active = true; r.Gather = fingers > 1 || _holdGather; _lift = 1.6f;
                    }
                    else { _touching = false; _lead = -1; _holdGather = false; _lift -= dt; r.Active = _seen && _lift > 0; }
                    break;
                default:
                    var want = Device == LeadDevice.Keys ? Vector2.ClampMagnitude(keys, 1) : Vector2.ClampMagnitude(stick, 1);
                    _steer = Vector2.SmoothDamp(_steer, want, ref _steerV, want == Vector2.zero ? 0.16f : 0.09f, Mathf.Infinity, Mathf.Max(dt, 1e-4f)); _seen = true;
                    float reach = Mathf.Max(5f, view * 0.46f); _plane = c + _steer * reach; _plane.y = Mathf.Max(0.6f, _plane.y); r.Active = true; r.Gather = Device == LeadDevice.Keys ? space : grip; break;
            }
            r.X = _plane.x; r.Y = Mathf.Max(0.3f, _plane.y); return r;
        }
    }
}
