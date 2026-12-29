using System;
namespace Starlings.Core
{
    /// How the flock behaves. Upgrades change these numbers and the change must be visible at once.
    public sealed class FlockTuning
    {
        public float MaxSpeed = 16f, Accel = 34f, Cohesion = 1f, Alignment = 1f, Separation = 1f;
        public float Lag = 0.35f;          // seconds the outer birds are behind the leader: the whip
        public float WaveSpeed = 26f;      // units per second a black wave travels
        public float Depth = 5f;           // half thickness of the flock in z
        public float SpacingAtOne = 1.1f;  // units between birds
        public float Swirl = 0.35f;        // how readily it turns a circle into a spiral
        public float Ribbon = 1f, Ball = 1f, Sheet = 1f, Bloom = 1f;   // multipliers on how strongly each shape forms
        public float JoinRadius = 2.2f;
    }

    /// Ten thousand birds, plain arrays, no Unity, deterministic for a seed. STUB: owned by the flock agent.
    public sealed partial class FlockSim
    {
        public const int Max = 10000;
        public int Count { get; private set; }
        public readonly float[] X = new float[Max], Y = new float[Max], Z = new float[Max];
        public readonly float[] VX = new float[Max], VY = new float[Max], VZ = new float[Max];
        public readonly float[] Wing = new float[Max];     // wing phase in turns, advances with effort
        public readonly float[] Glide = new float[Max];    // 0 flapping .. 1 gliding
        public readonly float[] Bank = new float[Max];     // radians
        public readonly float[] Shade = new float[Max];    // 0..1 the black wave passing through this bird
        public readonly byte[] Kind = new byte[Max];       // BirdKind
        public readonly FlockTuning Tuning = new FlockTuning();

        // Read after Step
        public float CenterX, CenterY, SpreadX = 1, SpreadY = 1, Angle, Elongation = 1, MeanSpeed, HeadingX = 1, HeadingY, Spin, Tightness;
        public FlockShape Shape; public float ShapeQuality;
        // A coarse density picture for soft shadows, reflections and rules: W x H cells over [FieldX0, FieldX0+FieldW] x [FieldY0, FieldY0+FieldH], 0..about 1
        public const int FieldCols = 96, FieldRows = 48; public readonly float[] Field = new float[FieldCols * FieldRows]; public float FieldX0, FieldY0, FieldW = 1, FieldH = 1;

        public FlockSim(ulong seed) { }
        /// Put n birds in the air (adds near the centre, or removes the outermost). Never pops: new birds ease in.
        public void SetCount(int n, float nearX, float nearY) { Count = Math.Max(0, Math.Min(Max, n)); }
        public void Add(float x, float y, float vx, float vy, BirdKind kind) { }
        /// Everyone to a place at once (new evening, tests).
        public void Reset(int n, float x, float y) { Count = n; }
        public void Step(float dt, in LeadInput lead) { }
        /// A black wave starts at x,y (falcon near miss). strength 0..1
        public void Startle(float x, float y, float strength) { }
        /// Push birds away from a point this step (the falcon, a mast).
        public void Repel(float x, float y, float radius, float strength) { }
        /// Wind or lift this step inside a soft ellipse.
        public void Push(float x, float y, float rx, float ry, float ax, float ay) { }
        /// Birds inside a circle right now.
        public int CountInside(float x, float y, float r) => 0;
        /// Share of the flock 0..1 inside a box.
        public float ShareInBox(float x0, float y0, float x1, float y1) => 0;
        public float Density(float x, float y) => 0;
        /// 0 = fly free; 1 = everyone heads for perch targets given by PerchX/PerchY (landing on the tree, the last landing). Birds that have landed have Glide = 2.
        public float Settle; public float[] PerchX, PerchY, PerchZ; public int Landed;
    }
}
