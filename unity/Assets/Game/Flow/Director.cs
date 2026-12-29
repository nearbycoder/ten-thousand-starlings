using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// Boot, clock, input, camera, save, phases, autopilot, captures. STUB: owned by the flow agent. Keep the public members.
    public sealed partial class Director : MonoBehaviour
    {
        public static Director I { get; private set; }
        public Game G { get; private set; }
        public Options O { get; private set; } = new Options();
        public Quality Q { get; private set; } = Quality.High;
        public Camera Cam { get; private set; }
        public CameraRig Rig { get; private set; }
        public LeadInput Lead;                       // this frame's input in world units
        public bool Paused;                          // a menu is open; the world still breathes, rules stop
        public WorldView World { get; private set; }
        public FlockView Birds { get; private set; }
        public ThingsView Stuff { get; private set; }
        public TreeView Tree { get; private set; }
        public HudView Hud { get; private set; }
        public AudioView Sound { get; private set; }
        public readonly List<Module> Modules = new List<Module>();
        public bool Capturing;                       // screenshot or trailer mode: no HUD unless asked
    }
}
