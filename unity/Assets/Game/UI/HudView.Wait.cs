using UnityEngine;
using UnityEngine.UIElements;
namespace Starlings
{
    /// Over the canvas while the pictures of the next act are still on their way (only in the browser, only on a slow line).
    public sealed partial class HudView
    {
        Label _way; float _wayT;
        public void OnTheWay(float progress, float dt)
        {
            bool on = progress < 1; if (!on && _way == null) return; _wayT = on ? _wayT + dt : Mathf.Min(_wayT, 1.4f) - dt * 3; if (!on && _wayT <= .8f) { _way.RemoveFromHierarchy(); _way = null; _wayT = 0; return; } if (_wayT < .8f || _root == null) return;
            if (_way == null) { _way = Ui.Over("", 26, Ui.Cream, Face.Hand, TextAnchor.MiddleCenter); _way.style.position = Position.Absolute; _way.style.left = 0; _way.style.right = 0; _way.style.top = Length.Percent(46); _way.pickingMode = PickingMode.Ignore; }
            if (_way.parent == null) _root.Add(_way); string s = "Still walking there. " + Mathf.RoundToInt(Mathf.Clamp01(progress) * 100) + " in the hundred."; if (on && _way.text != s) _way.text = s; _way.Fade(Mathf.Clamp01((_wayT - .8f) / .5f));
        }
    }
}
