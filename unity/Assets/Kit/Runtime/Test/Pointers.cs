using System;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UIElements;

namespace Kit.Test
{
    /// <summary>A pretend mouse, keyboard, touch screen and gamepad for the autopilot. They go in at the bottom of the Input System, so the game and its UI cannot tell.</summary>
    sealed class Pointers
    {
        Mouse mouse; Keyboard keys; Gamepad pad; Touchscreen touch; MouseState m; KeyboardState k; GamepadState g; int finger; Vector2 began;
        public Pointers() { InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
#if UNITY_EDITOR
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
#endif
        }
        Mouse M { get { if (mouse == null) { mouse = InputSystem.AddDevice<Mouse>("Autopilot Mouse"); mouse.MakeCurrent(); } return mouse; } }
        void SendMouse() => InputSystem.QueueStateEvent(M, m);
        public void Move(Vector2 p) { m.delta = p - m.position; m.position = p; SendMouse(); m.delta = default; }
        public void Scroll(float n) { m.scroll = new Vector2(0, n); SendMouse(); m.scroll = default; SendMouse(); }
        public void Slide(Vector2 p, bool finger) { if (finger) Touch(p, UnityEngine.InputSystem.TouchPhase.Moved); else Move(p); }
        public void Press(Vector2 p, bool on, bool finger, int button)
        {
            if (finger) { Touch(p, on ? UnityEngine.InputSystem.TouchPhase.Began : UnityEngine.InputSystem.TouchPhase.Ended); return; } m.position = p; m = m.WithButton(button == 1 ? UnityEngine.InputSystem.LowLevel.MouseButton.Right : UnityEngine.InputSystem.LowLevel.MouseButton.Left, on); m.clickCount = (ushort)(on ? 1 : 0); SendMouse();
        }
        void Touch(Vector2 p, UnityEngine.InputSystem.TouchPhase phase)
        {
            touch ??= InputSystem.AddDevice<Touchscreen>("Autopilot Touch"); if (phase == UnityEngine.InputSystem.TouchPhase.Began) { finger++; began = p; } InputSystem.QueueStateEvent(touch, new TouchState { touchId = finger, position = p, startPosition = began, phase = phase, pressure = phase == UnityEngine.InputSystem.TouchPhase.Ended ? 0 : 1, isPrimaryTouch = true });
        }
        public void Key(string name, bool on)
        {
            if (keys == null) { keys = InputSystem.AddDevice<Keyboard>("Autopilot Keyboard"); keys.MakeCurrent(); } if (name.StartsWith("Key") && name.Length == 4) name = name.Substring(3); if (!Enum.TryParse(name, true, out UnityEngine.InputSystem.Key key)) throw new Exception("no key called " + name + " (Space, Enter, Escape, A, LeftArrow, Digit1...)");
            k.Set(key, on); InputSystem.QueueStateEvent(keys, k);
        }
        Gamepad G { get { if (pad == null) { pad = InputSystem.AddDevice<Gamepad>("Autopilot Gamepad"); pad.MakeCurrent(); } return pad; } }
        public void Pad(string name, bool on)
        {
            var b = name.ToLowerInvariant() switch { "a" => GamepadButton.South, "b" => GamepadButton.East, "x" => GamepadButton.West, "y" => GamepadButton.North, "up" => GamepadButton.DpadUp, "down" => GamepadButton.DpadDown, "left" => GamepadButton.DpadLeft, "right" => GamepadButton.DpadRight, "lb" => GamepadButton.LeftShoulder, "rb" => GamepadButton.RightShoulder, "start" => GamepadButton.Start, "select" => GamepadButton.Select, "lt" => GamepadButton.LeftTrigger, "rt" => GamepadButton.RightTrigger, _ => throw new Exception("no pad button called " + name) };
            var dev = G; if (b == GamepadButton.LeftTrigger) g.leftTrigger = on ? 1 : 0; else if (b == GamepadButton.RightTrigger) g.rightTrigger = on ? 1 : 0; else g = g.WithButton(b, on); InputSystem.QueueStateEvent(dev, g);
        }
        public void Stick(bool right, Vector2 v) { var dev = G; if (right) g.rightStick = v; else g.leftStick = v; InputSystem.QueueStateEvent(dev, g); }
        public void Release() { foreach (var d in new InputDevice[] { mouse, keys, pad, touch }) if (d != null && d.added) InputSystem.RemoveDevice(d); mouse = null; keys = null; pad = null; touch = null; m = default; k = default; g = default; }
    }

    /// <summary>Finds UI Toolkit elements on screen by #name, .class or the words on them.</summary>
    static class Screens
    {
        public static Vector2? Find(string what)
        {
            foreach (var d in UnityEngine.Object.FindObjectsByType<UIDocument>().OrderByDescending(d => d.panelSettings ? d.panelSettings.sortingOrder : 0).ThenByDescending(d => d.sortingOrder))
            {
                var root = d.rootVisualElement; if (root?.panel == null) continue; VisualElement e = null; if (what.StartsWith("#")) root.Query(what.Substring(1)).ForEach(x => e ??= Seen(x) ? x : null); else if (what.StartsWith(".")) root.Query(className: what.Substring(1)).ForEach(x => e ??= Seen(x) ? x : null); else root.Query<TextElement>().ForEach(x => e ??= Seen(x) && string.Equals(x.text?.Trim(), what, StringComparison.OrdinalIgnoreCase) ? x : null);
                if (e == null) continue; var c = e.worldBound.center; var all = root.panel.visualTree.worldBound; return new Vector2(c.x / all.width * Screen.width, (1 - c.y / all.height) * Screen.height);
            }
            return null;
        }
        static bool Seen(VisualElement e) { if (e.panel == null || float.IsNaN(e.worldBound.width) || e.worldBound.width < 1 || e.worldBound.height < 1) return false; for (var p = e; p != null; p = p.parent) if (p.resolvedStyle.display == DisplayStyle.None || p.resolvedStyle.visibility == Visibility.Hidden || p.resolvedStyle.opacity < .01f) return false; return e.enabledInHierarchy; }
    }
}
