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

    /// Ten thousand birds, plain arrays, no Unity, single threaded, deterministic for a seed.
    ///
    /// How it works. The pointer pulls one invisible leader through the air (FlockSim.Leader.cs), which leaves a trail.
    /// The flock is a thin, twisting veil in three dimensions; every bird owns a slowly circulating place on it and
    /// follows the leader's trail a little late, the outer birds latest (FlockSim.Birds.cs). Where the veil turns edge-on
    /// the birds stack up into the dark bands of a real murmuration. Each bird is still a body with weight, on a soft spring,
    /// pushed by its neighbours through a density grid (FlockSim.Fields.cs), so it overshoots, ripples and whips.
    public sealed partial class FlockSim
    {
        public const int Max = 10000;
        public int Count { get; private set; }
        public readonly float[] X = new float[Max], Y = new float[Max], Z = new float[Max];
        public readonly float[] VX = new float[Max], VY = new float[Max], VZ = new float[Max];
        public readonly float[] Wing = new float[Max];     // wing phase in turns, advances with effort
        public readonly float[] Glide = new float[Max];    // 0 flapping .. 1 gliding, 2 = folded on a perch
        public readonly float[] Bank = new float[Max];     // radians
        public readonly float[] Shade = new float[Max];    // 0..1 the black wave passing through this bird
        public readonly float[] Fade = new float[Max];     // 0..1 a new bird easing in: the view may use it as size or alpha
        public readonly byte[] Kind = new byte[Max];       // BirdKind
        public readonly FlockTuning Tuning = new FlockTuning();
        /// Share of the flock per BirdKind, 0..1. Starling fills whatever is left. Birds change over a second or two, never all at once.
        public readonly float[] KindShare = new float[13];

        // Read after Step
        public float CenterX, CenterY, SpreadX = 1, SpreadY = 1, Angle, Elongation = 1, MeanSpeed, HeadingX = 1, HeadingY, Spin, Tightness;
        public FlockShape Shape; public float ShapeQuality;
        // A coarse density picture for soft shadows, reflections and rules: W x H cells over [FieldX0, FieldX0+FieldW] x [FieldY0, FieldY0+FieldH], 0..about 1
        public const int FieldCols = 96, FieldRows = 48; public readonly float[] Field = new float[FieldCols * FieldRows]; public float FieldX0, FieldY0, FieldW = 1, FieldH = 1;

        /// 0 = fly free; 1 = everyone heads for perch targets given by PerchX/PerchY (landing on the tree, the last landing). Birds that have landed have Glide = 2.
        public float Settle; public float[] PerchX, PerchY, PerchZ; public int Landed;
        /// About how long the whole landing takes at full flock. Small flocks are quicker.
        public float SettleSeconds = 9f;
        /// The ending: the pointer's last few seconds become a stroke of birds that hangs, drifts and dissolves. DrawHold is how long it hangs.
        public bool Draw; public float DrawHold = 7f, DrawWidth = 0.42f;

        // Bird-private state
        readonly float[] h0 = new float[Max], h1 = new float[Max], h2 = new float[Max], gx = new float[Max];   // steady random numbers per bird: 0..1, 0..1, 0..1, gaussian
        readonly float[] rx = new float[Max], ang = new float[Max], rhoA = new float[Max]; int rhoN = -1;   // jittered rank, place round the veil, distance out
        readonly float[] tx = new float[Max], ty = new float[Max], tz = new float[Max];   // where each bird last wanted to be
        readonly float[] loose = new float[Max];                                // 0..1 knocked off its place for a moment
        readonly float[] refr = new float[Max];                                 // refractory time of the black wave
        readonly byte[] st = new byte[Max];                                     // 0 free, 1 on the way to a perch, 2 landed
        readonly float[] sT = new float[Max], sx = new float[Max], sy = new float[Max], sz = new float[Max], sD = new float[Max];
        readonly bool[] held = new bool[Max];                                   // joined as its own kind and keeps it
        readonly int[] kindN = new int[13]; int kindCursor;
        ulong rng; float time;
        float bx0 = -1e9f, by0 = 0.6f, bx1 = 1e9f, by1 = 1e9f;

        const int SN = 4096; const float SK = SN / 6.2831853f; static readonly float[] sinT = MakeSin();
        static float[] MakeSin() { var t = new float[SN]; for (int i = 0; i < SN; i++) t[i] = (float)Math.Sin(i * 2.0 * Math.PI / SN); return t; }

        public FlockSim(ulong seed)
        {
            rng = seed * 2654435761UL + 88172645463325252UL; if (rng == 0) rng = 1;
            for (int i = 0; i < Max; i++)
            {
                h0[i] = Rnd(); h1[i] = Rnd(); h2[i] = Rnd();
                gx[i] = (Rnd() + Rnd() + Rnd() + Rnd() - 2f) * 1.1f;
                rx[i] = Math.Max(0.3f, i + 0.5f + (Rnd() - 0.5f) * 1.7f * (float)Math.Sqrt(i)); ang[i] = i * 2.3999632f + (Rnd() - 0.5f) * 1.9f / (float)Math.Sqrt(i + 1.5f);
                Wing[i] = h0[i];
            }
            ResetLeader(0, 6);
        }

        float Rnd() { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (float)((rng >> 40) * (1.0 / 16777216.0)); }

        /// Soft world edges. Birds turn back gently before they reach them, and never go below y = 0.6.
        public void SetBounds(float x0, float y0, float x1, float y1) { bx0 = x0; bx1 = Math.Max(x1, x0 + 4); by0 = Math.Max(0.6f, y0); by1 = Math.Max(y1, by0 + 4); }

        /// Put n birds in the air (adds near the centre, or removes the outermost). Never pops: new birds ease in.
        public void SetCount(int n, float nearX, float nearY)
        {
            n = Math.Max(0, Math.Min(Max, n));
            if (n < Count) { for (int i = n; i < Count; i++) kindN[Kind[i]]--; Count = n; return; }
            float r = 0.4f + 0.35f * RadiusFor(n - Count);
            while (Count < n)
            {
                int i = Count; float a = h1[i] * 6.2831853f, q = (float)Math.Sqrt(h2[i]) * r;
                Spawn(nearX + q * (float)Math.Cos(a), nearY + q * 0.6f * (float)Math.Sin(a), HeadingX * MeanSpeed * 0.6f + (float)Math.Cos(a) * 2f, HeadingY * MeanSpeed * 0.6f + (float)Math.Sin(a) * 2f, BirdKind.Starling);
                held[i] = false; Fade[i] = 0;
            }
        }

        public void Add(float x, float y, float vx, float vy, BirdKind kind)
        {
            if (Count >= Max) return;
            int i = Count; Spawn(x, y, vx, vy, kind); held[i] = kind != BirdKind.Starling; Fade[i] = 1f;   // it was already on screen as a straggler
        }

        void Spawn(float x, float y, float vx, float vy, BirdKind kind)
        {
            int i = Count++;
            X[i] = x; Y[i] = Math.Max(by0, y); Z[i] = (h0[i] - 0.5f) * 2f; VX[i] = vx; VY[i] = vy; VZ[i] = (h2[i] - 0.5f) * 3f;
            tx[i] = float.NaN; Shade[i] = 0; Bank[i] = 0; Glide[i] = 0; loose[i] = 1f; refr[i] = 0; st[i] = 0; sT[i] = 0;
            Kind[i] = (byte)kind; kindN[(int)kind]++;
        }

        /// Everyone to a place at once (new evening, tests).
        public void Reset(int n, float x, float y)
        {
            Count = 0; Array.Clear(kindN, 0, kindN.Length); n = Math.Max(0, Math.Min(Max, n));
            ResetLeader(x, Math.Max(by0, y)); waveN = 0; repN = 0; pushN = 0; Landed = 0; settleT = 0; strokeN = 0; CenterX = x; CenterY = y; MeanSpeed = 0;
            float r = RadiusFor(n);
            while (Count < n)
            {
                int i = Count; float a = i * 2.3999632f, q = (float)Math.Sqrt((i + 0.5f) / Math.Max(n, 1)) * r;
                Spawn(x + q * (float)Math.Cos(a), y + q * 0.5f * (float)Math.Sin(a), 2f, 0, BirdKind.Starling);
                held[i] = false; Fade[i] = 1; loose[i] = 0;
            }
            R = r; AssignKinds(true); BuildFields(); Metrics(0.016f, true);
        }

        /// Radius in units that n birds spread to when nothing is pulling them.
        public float RadiusFor(int n) => 1.25f * (float)Math.Pow(Math.Max(n, 1) / 10.0, 0.425) * (0.35f + 0.65f * Tuning.SpacingAtOne / 1.1f);

        public void Step(float dt, in LeadInput lead)
        {
            if (!(dt > 0)) dt = 0.0001f; if (dt > 0.25f) dt = 0.25f;
            int sub = Math.Max(1, (int)Math.Ceiling(dt / (Count > 3000 ? 0.0501f : 0.0341f))); float h = dt / sub;
            R = RadiusFor(Count); Places();
            for (int s = 0; s < sub; s++) { time += h; LeaderStep(h, lead); BirdsStep(h); }
            repN = 0; pushN = 0;
            AssignKinds(false); BuildFields(); Metrics(dt, false);
        }

        // How far out each bird lives: a dense heart, a thinning fringe, a few strays.
        void Places()
        {
            int n = Count; if (n == rhoN) return; rhoN = n; float inv = 1f / Math.Max(1, n), fr = n < 30 ? 0.3f : 1f;
            for (int i = 0; i < n; i++) { float rr = Math.Min(1f, rx[i] * inv), q = (float)Math.Pow(rr, 0.58); q *= 1 + 0.12f * gx[i] * rr * fr; if (h1[i] > 0.965f) q += 0.30f * h2[i] * fr; rhoA[i] = q; }
        }

        // Kinds: whoever is over its share hands a few birds to whoever is under. Stable, gradual.
        void AssignKinds(bool all)
        {
            int n = Count; if (n == 0) return; int looks = all ? n * 2 : Math.Min(n, 6 + n / 90);
            for (int q = 0; q < looks; q++)
            {
                if (++kindCursor >= n) kindCursor = 0; int i = kindCursor; if (held[i]) continue;
                int k = Kind[i]; if (k != 0 && kindN[k] <= Want(k, n)) continue;
                int best = 0; float need = 0.5f;
                for (int j = 1; j < 13; j++) { float d = Want(j, n) - kindN[j]; if (d > need) { need = d; best = j; } }
                if (best == k || (k == 0 && best == 0)) { if (k == 0) return; }
                if (best != k) { kindN[k]--; kindN[best]++; Kind[i] = (byte)best; }
            }
        }
        float Want(int k, int n) { float s = KindShare[k]; if (!(s > 0)) return 0; return Math.Max(n >= 3 ? 1 : 0, (float)Math.Floor(Math.Min(s, 1f) * n + 0.5f)); }

        static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
        static float Sat(float v) => v < 0 ? 0 : v > 1 ? 1 : v;
        static float Lerp(float a, float b, float t) => a + (b - a) * t;
        static float Smooth(float a, float b, float v) { float t = Sat((v - a) / (b - a)); return t * t * (3 - 2 * t); }
        static float Sqrt(float v) => (float)Math.Sqrt(v);
    }
}
