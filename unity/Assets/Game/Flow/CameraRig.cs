using UnityEngine;
namespace Starlings
{
    /// Perspective camera looking along +z at the flock plane z = 0. STUB: owned by the flow agent.
    public sealed class CameraRig : Module
    {
        public float ViewHeight = 11f;               // units of height visible at z = 0. About 9 for one bird, about 58 for ten thousand
        public Vector2 Focus;                        // point on the flock plane at the middle of the screen
        public void Shake(float trauma) { }          // 0..1, added, clamped, scaled by Options.Shake
        public Vector2 ScreenToPlane(Vector2 pixel) => Vector2.zero;
        public Vector2 PlaneToScreen(Vector2 world) => Vector2.zero;
    }
}
