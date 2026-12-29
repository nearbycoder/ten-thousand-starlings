using Starlings.Core;
using UnityEngine;

namespace Starlings
{
    /// A line-up of every bird for captures: birds=sheet, birds=flap (one kind through a wingbeat, kind=0..12). echoes=3 shows made-up echo flocks.
    public sealed partial class FlockView
    {
        void TickSheet()
        {
            var a = D.Args; if (a == null) return; DebugEchoes = a.Int("echoes", 0);
            string how = a.Get("birds", ""); if (how == "" || D.Rig == null) return;
            FlockVisible = false; float vh = D.Rig.ViewHeight, w = vh * 16f / 9f; Vector2 c = D.Rig.Focus;
            if (how == "flap")
            {
                int kind = Mathf.Clamp(a.Int("kind", 0), 0, KindCount - 1);
                for (int r = 0; r < 4; r++) for (int i = 0; i < 8; i++)
                    {
                        var p = new Vector3(c.x + (i - 3.5f) * w / 8.4f, c.y + (1.5f - r) * vh / 4.3f, 0); float s = vh / 5.2f / KindShape[kind].x;
                        Vector3 v = r == 0 ? new Vector3(12, 0, 0) : r == 1 ? new Vector3(-9, 5, 0) : r == 2 ? new Vector3(3, 10, 0) : new Vector3(12, -2, 0);
                        Put(i, p, s, new Vector4(v.x, v.y, v.z, i / 8f), r == 3 ? -1.1f + i * 0.31f : 0, r == 3 ? 1 : 0, 0, (BirdKind)kind, r == 2 ? 1 : 0);
                    }
                return;
            }
            for (int k = 0; k < KindCount; k++)
            {
                float x = c.x + (k - 6) * w / 13.6f, cell = vh / 4.6f, s = Mathf.Min(cell, w / 14.5f) * 0.92f / Mathf.Pow(KindShape[k].x, 0.75f);
                Put(k, new Vector3(x, c.y + cell * 1.55f, 0), s, new Vector4(10, 4, 0, 0.12f), 0, 0.85f, 0, (BirdKind)k, 0);
                Put(k, new Vector3(x, c.y + cell * 0.62f, 0), s, new Vector4(-10, 1, 0, 0.30f), 0, 0, 0, (BirdKind)k, 1);
                Put(k, new Vector3(x, c.y - cell * 0.28f, 0), s, new Vector4(10, 1, 0, 0.72f), 0.8f, 0, 0, (BirdKind)k, 2);
                float yaw = (k % 2 == 0 ? 1 : -1) * 0.95f;
                Put(k, new Vector3(x, c.y - cell * 1.75f, 0), s * 0.62f, new Vector4(Mathf.Sin(yaw), 0, -Mathf.Cos(yaw), time + k), 0, 2, 0, (BirdKind)k, 3);
            }
        }
    }
}
