using System.Globalization;
using Kit.Test;
using Starlings;
using Starlings.Core;
using UnityEngine;

/// Tells the kit's scripted player (tools/play.sh, tools/kit-webtest.mjs) about this game. Costs nothing while no script runs.
static class StarlingsBridge
{
    static float F(string s, float or) => float.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out var f) ? f : or;
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Register()
    {
        Game G() => Director.I ? Director.I.G : null;
        Autopilot.Watch("ready", () => G() != null);
        Autopilot.Watch("phase", () => G()?.Phase.ToString() ?? ""); Autopilot.Watch("act", () => G()?.S.Act.ToString() ?? ""); Autopilot.Watch("flock", () => (float)(G()?.S.Flock ?? 0));
        Autopilot.Watch("seed", () => (float)(G()?.S.Seed ?? 0)); Autopilot.Watch("murmur", () => (float)(G()?.S.Murmur ?? 0)); Autopilot.Watch("evenings", () => G()?.S.Evenings ?? 0);
        Autopilot.Watch("credits", () => G() != null && G().Phase == Phase.Credits); Autopilot.Watch("roost", () => G() != null && G().Phase == Phase.Roost); Autopilot.Watch("evening", () => G() != null && G().Phase == Phase.Evening);
        Autopilot.Watch("dusk", () => G()?.Dusk01 ?? 0f); Autopilot.Watch("goal", () => G()?.Goal01 ?? 0f); Autopilot.Watch("gameerrors", () => Director.I ? Director.I.Errors : 0); Autopilot.Watch("fps", () => Director.I ? Director.I.Fps : 0f);
        Autopilot.OnSpeed = n => { if (Director.I) Director.I.Speed = n; };
        Autopilot.Step("stage", a => { if (Director.I) Director.I.Restage(new Args(string.Join(" ", a))); });        // stage act=city flock=8000 dusk=0.7
        Autopilot.Step("lead", a =>                                                                                  // lead circle | sweep | figure8 | flick | gather | still | off   [size] [seconds a turn] [x y]
        {
            var d = Director.I; if (!d) return; if (a.Length == 0 || a[0] == "off") { d.Script = null; return; }
            float r = a.Length > 1 ? F(a[1], 6) : 6, p = a.Length > 2 ? F(a[2], 5) : 5, cx = a.Length > 3 ? F(a[3], 0) : d.G.Flock.CenterX, cy = a.Length > 4 ? F(a[4], 9) : Mathf.Max(6, d.G.Flock.CenterY); string k = a[0]; float t = 0;
            d.Script = dt =>
            {
                t += dt; float w = t / p * Mathf.PI * 2; var l = new LeadInput { X = cx, Y = cy, Active = true };
                switch (k)
                {
                    case "circle": l.X += Mathf.Cos(w) * r; l.Y += Mathf.Sin(w) * r * .8f; break;
                    case "figure8": l.X += Mathf.Sin(w) * r * 1.6f; l.Y += Mathf.Sin(w * 2) * r * .5f; break;
                    case "sweep": l.X += Mathf.Sin(w) * r * 2; l.Y += Mathf.Sin(w * 3) * .8f; break;
                    case "flick": { float u = Mathf.Repeat(t / p, 1); l.X += (u < .5f ? -1 : 1) * r * 1.7f; l.Y += (u < .5f ? -.3f : .4f) * r; break; }
                    case "travel": l.X += t * r; l.Y += Mathf.Sin(w) * 3; break;
                    case "gather": l.Gather = true; break;
                }
                l.Y = Mathf.Max(1.5f, l.Y); return l;
            };
        });
    }
}
