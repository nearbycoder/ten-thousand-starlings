using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;
namespace Starlings
{
    // The last train: the town's own card, moving, with its breath and its light laid on by hand.
    public sealed partial class ThingsView
    {
        GameObject trainGo; Material trainMat; float trainW = 31, trainH = 3.4f; bool trainArt; Mesh trainQuad;
        void MakeTrain()
        {
            var col = Art.Load<Texture2D>("Cards/town/train_col"); var sh = Resources.Load<Shader>("WorldCard"); trainArt = col && sh; trainGo = new GameObject("Train"); trainGo.transform.SetParent(transform, false); if (!trainArt) return;
            trainQuad = new Mesh { hideFlags = HideFlags.DontSave }; trainQuad.vertices = new[] { new Vector3(-.5f, 0, 0), new Vector3(-.5f, 1, 0), new Vector3(.5f, 1, 0), new Vector3(.5f, 0, 0) }; trainQuad.uv = new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }; trainQuad.triangles = new[] { 0, 1, 2, 0, 2, 3 }; trainQuad.bounds = new Bounds(Vector3.zero, Vector3.one * 60);
            var m = trainMat = new Material(sh) { hideFlags = HideFlags.DontSave, renderQueue = 2450 }; m.SetTexture("_Col", col); var n = Art.Load<Texture2D>("Cards/town/train_nrm"); var e = Art.Load<Texture2D>("Cards/town/train_ext"); if (n) m.SetTexture("_Nrm", n); if (e) m.SetTexture("_Ext", e); trainH = trainW * Art.Aspect("town/train", col);
            m.SetFloat("_Src", 1); m.SetFloat("_Dst", 0); m.SetFloat("_A2C", 1); m.SetVector("_Size", new Vector4(trainW, trainH, 1, .3f)); m.SetVector("_Anim", Vector4.zero); m.SetVector("_Opt", new Vector4(1.3f, n && e ? 1 : 0, 0, 1)); m.SetVector("_Shift", Vector4.zero); m.SetColor("_Tint", Color.white); m.SetVector("_LampIx", new Vector4(-1, -1, -1, -1));
            trainGo.AddComponent<MeshFilter>().sharedMesh = trainQuad; var r = trainGo.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        void DrawTrain(Seen s, float dt)
        {
            if (!trainGo) MakeTrain(); trainSeen = mark; var t = s.t; float a = s.fade, nose = t.X + 2, L = trainW, mid = nose - L * .5f, on = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(96, 118, mid)) * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(150, 172, mid))), z = Mathf.Lerp(18, 5.6f, on), y = t.Y + 1.8f + Mathf.Sin(T * 23) * .012f, v = Mathf.Max(1, t.VX); trainGo.transform.position = new Vector3(nose - L * .5f, y, z);
            paint.Lit = 1; paint.Add = 0;
            if (!trainArt) for (int c = 0; c < 3; c++)
            {   // three coaches in a few wide pulls, windows lit
                float x = nose - 5 - c * 10.2f; for (int k = 0; k < 4; k++) paint.Mark(x, y + .7f + k * .62f, z, 4.9f, 0, .42f, FxCanvas.Fat + ((c * 3 + k) & 7), Fx.Lin(.16f, .10f, .12f).FxA(a)); paint.Mark(x, y + 3.2f, z - .02f, 5f, 0, .25f, c, Ink.FxA(a));
            }
            paint.Lit = 0; if (!trainArt) for (int i = 0; i < 21; i++) { float x = nose - 1.4f - i * 1.42f; paint.Add = .35f; paint.Pic(x, y + 1.9f, z - .1f, .42f, 0, FxCanvas.Dab + i % 6, Amber.FxK(1.8f).FxA(a)); }
            paint.Add = .85f; paint.Mark(nose - L * .5f, y + trainH * .55f, z - .3f, L * .56f, 0, trainH * .9f, FxCanvas.Mist, Amber.FxA(a * .30f));
            paint.Pic(nose + .1f, y + 1.1f, z - .4f, 1.5f, 0, FxCanvas.Pool, Gold.FxK(1.5f).FxA(a * .8f)); paint.Pic(nose + .1f, y + 1.1f, z - .5f, .75f, .3f, FxCanvas.Star8, Cream.FxK(2.4f).FxA(a)); paint.Mark(nose + 5, y + .9f, z - .3f, 5, -.35f, 1.3f, FxCanvas.Mist, Gold.FxA(a * .30f));
            // the light its windows throw, running along the viaduct, and the air it pulls behind it
            for (int i = 0; i < 10; i++) { float h = Fx.H(i, 31), u = Mathf.Repeat(T * (.5f + .3f * h) + h, 1), x = nose - u * L * 1.35f; paint.Add = .3f; paint.Mark(x, y + trainH * (.15f + 1.05f * h) + u * .5f, z - .6f, (1 + 1.6f * u) * v * .12f, .02f, .07f + .1f * u, i & 7, Cream.FxA(a * Fx.Hump(u) * .5f)); }
            paint.Add = .12f; paint.Lit = .8f; for (int i = 0; i < 12; i++) { float h = Fx.H(i, 32), u = Mathf.Repeat(T * .22f + i / 12f, 1); paint.Mark(nose - 3 - u * 15, y + trainH + .4f + u * 2.6f + h * .4f, z + .4f, 1.1f + 1.8f * u, .25f * u, .45f + 1.1f * u, FxCanvas.Fat + (i & 7), Cream.FxK(.8f).FxA(a * .5f * (1 - u)), u * .75f); }
            paint.Add = 0; paint.Lit = 1;
        }
        int trainSeen = -1; void TrainTick() { if (trainGo && trainGo.activeSelf != (trainSeen == mark)) trainGo.SetActive(trainSeen == mark); }
    }
}
