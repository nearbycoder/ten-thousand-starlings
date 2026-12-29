using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.UIElements;

namespace Kit.Test
{
    /// <summary>Pictures without a window: what a camera sees, or every camera with the UI on top.</summary>
    public static class Capture
    {
        public static int Width = 1920, Height = 1080;
        public static Texture2D Opaque(Texture2D t) { var p = t.GetPixels32(); for (int i = 0; i < p.Length; i++) p[i].a = 255; var o = new Texture2D(t.width, t.height, TextureFormat.RGBA32, false); o.SetPixels32(p); o.Apply(); if (Application.isPlaying) Object.Destroy(t); else Object.DestroyImmediate(t); return o; }
        static RenderTexture Target(int w, int h, int aa = 1) { var r = new RenderTexture(w, h, 32, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = aa }; r.Create(); return r; }
        public static void Render(Camera c, RenderTexture rt)
        {
            float a = c.aspect; c.aspect = (float)rt.width / rt.height; var rq = new RenderPipeline.StandardRequest { destination = rt }; if (RenderPipeline.SupportsRenderRequest(c, rq)) RenderPipeline.SubmitRenderRequest(c, rq); else { var o = c.targetTexture; c.targetTexture = rt; c.Render(); c.targetTexture = o; } c.aspect = a; c.ResetAspect();
        }
        public static Texture2D Read(RenderTexture rt) { var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); t.Apply(); RenderTexture.active = o; return t; }
        /// <summary>One camera, no UI.</summary>
        public static Texture2D One(Camera c, int w, int h) { var rt = Target(w, h); Render(c, rt); var t = Opaque(Read(rt)); rt.Release(); return t; }
        /// <summary>
        /// The main camera (with its URP stack), then every UI Toolkit panel over it. For batch mode, where there is no screen to photograph.
        /// UI drawn from OnGUI or a Screen Space Overlay canvas is not in it.
        /// </summary>
        public static Texture2D Everything(int w, int h)
        {
            var cam = Camera.main ? Camera.main : Camera.allCameras.OrderBy(c => c.depth).FirstOrDefault(); var pic = cam ? One(cam, w, h) : Opaque(new Texture2D(w, h)); var panels = new HashSet<PanelSettings>(); foreach (var d in Object.FindObjectsByType<UIDocument>()) if (d.isActiveAndEnabled && d.panelSettings && !d.panelSettings.targetTexture) panels.Add(d.panelSettings);
            foreach (var p in panels.OrderBy(x => x.sortingOrder))
            {
                var rt = Target(w, h); bool cc = p.clearColor; var col = p.colorClearValue; p.targetTexture = rt; p.clearColor = true; p.colorClearValue = Color.clear;
                foreach (var d in Object.FindObjectsByType<UIDocument>()) if (d.panelSettings == p && d.rootVisualElement?.panel != null) { Panels.Draw(d.rootVisualElement.panel); break; }
                var ui = Read(rt); var a = pic.GetPixels32(); var b = ui.GetPixels32(); for (int i = 0; i < a.Length; i++) { int k = 255 - b[i].a; if (k == 255) continue; a[i].r = (byte)Mathf.Min(255, b[i].r + a[i].r * k / 255); a[i].g = (byte)Mathf.Min(255, b[i].g + a[i].g * k / 255); a[i].b = (byte)Mathf.Min(255, b[i].b + a[i].b * k / 255); } pic.SetPixels32(a); pic.Apply();
                p.targetTexture = null; p.clearColor = cc; p.colorClearValue = col; rt.Release(); if (Application.isPlaying) Object.Destroy(ui); else Object.DestroyImmediate(ui);
            }
            return pic;
        }
    }
    static class Panels
    {
        const System.Reflection.BindingFlags F = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic;
        /// <summary>UI Toolkit draws its panels once a frame by itself; a capture in between has to ask, and only internal methods can.</summary>
        public static void Draw(IPanel p) { foreach (var n in new[] { "ValidateLayout", "UpdateForRepaint", "Repaint", "Render" }) for (var t = p.GetType(); t != null; t = t.BaseType) { var m = t.GetMethods(F | System.Reflection.BindingFlags.DeclaredOnly).FirstOrDefault(x => x.Name == n && !x.IsAbstract && x.GetParameters().Length <= 1); if (m == null) continue; var ps = m.GetParameters(); if (ps.Length == 1 && ps[0].ParameterType != typeof(Event)) continue; try { m.Invoke(p, ps.Length == 0 ? null : new object[] { new Event { type = EventType.Repaint } }); } catch (System.Exception e) { Debug.LogWarning($"UI capture: {n} {e.InnerException?.Message ?? e.Message}"); } break; } }
    }
}
