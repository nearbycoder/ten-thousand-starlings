using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    public sealed partial class Autopilot : MonoBehaviour
    {
        public bool Done, Ok; public string Line = "";
        public LeadInput Think(float dt) { var g = Director.I.G; return new LeadInput { X = g.Flock.CenterX + 6, Y = 6 + Mathf.Sin(g.EveningT) * 3, Active = true }; }
        public void Saw(in GameEvent e) { }
    }
}
