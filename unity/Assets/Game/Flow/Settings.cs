using System;
using UnityEngine;
namespace Starlings
{
    public enum Quality { Low, Medium, High, Ultra }
    /// The twelve techniques, each with a switch (Graphics lab). Shaders read the vector _Lab0.._Lab2 (x,y,z,w in this order), 1 on, 0 off.
    public enum Tech { Noise, NormalMap, Roughness, AO, SoftShadows, Subsurface, PlanarReflection, Caustics, FresnelRim, VolumetricFog, Bloom, ACES }

    [Serializable] public sealed class Options
    {
        public float Master = 0.9f, Music = 0.8f, Sfx = 0.9f, Ambience = 0.8f;
        public int QualityChoice = -1;        // -1 automatic
        public float TextScale = 1f;          // 0.85 .. 1.5
        public bool ReducedMotion, NoFlashes, HighContrastCues; public float Shake = 1f;
        public bool ShowNumbers = true;
        public bool[] Lab = { true, true, true, true, true, true, true, true, true, true, true, true };
        public event Action Changed;
        public void Touch() { Changed?.Invoke(); }
        public bool On(Tech t) => Lab[(int)t];
    }
}
