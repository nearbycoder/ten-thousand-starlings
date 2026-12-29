using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// Every part of the view is a Module. The Director creates them in order, calls Init once, then Tick every frame after the rules ran, and OnEvent for every rules event.
    public abstract class Module : MonoBehaviour
    {
        protected Director D; protected Game G => D.G;
        public virtual void Init(Director d) { D = d; }
        public virtual void Tick(float dt) { }
        public virtual void OnEvent(in GameEvent e) { }
        public virtual void OnPhase(Phase from, Phase to) { }
        public virtual void OnActChanged(ActId act) { }
        public virtual void OnQuality(Quality q) { }
    }
}
