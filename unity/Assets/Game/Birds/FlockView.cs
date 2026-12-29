using System;
using Starlings.Core;
using UnityEngine;
using UnityEngine.Rendering;

namespace Starlings
{
    /// Draws every bird in the game: the flock (up to 10,000), far echo flocks, birds roosting on the tree and any bird another view asks for.
    ///
    /// How: birds are packed into a float texture (3 texels each: place and span, velocity and wing phase, bank glide shade kind) and
    /// drawn with merged chunk meshes that read that texture in the vertex shader. No instancing buffers, no compute, no garbage.
    ///
    /// For other views, call every frame you want them seen (any time before LateUpdate ends):
    ///   DrawPerched(slot, feet, facing, kind, height, lookPhase)   a folded bird standing on its feet
    ///   DrawFlying(pos, vel, kind, span, wing, glide, bank, shade) one bird in the air (stragglers, rivals, migrants)
    public sealed partial class FlockView : Module
    {
        public const int PerRow = 256, Texels = 3;
        public const int KindCount = 13;
        const int Lods = 4;                       // 0 hero, 1 near, 2 far, 3 perched
        const int MaxExtra = 6144;

        /// Wingspan in units of an ordinary starling in the flock at the current zoom. Other views use it so their birds match.
        public float Span { get; private set; } = 1.1f;
        /// Main thread cost of the last frame in milliseconds, for the performance report.
        public float LastCpuMs { get; private set; }
        /// How many birds were drawn at each level of detail last frame.
        public readonly int[] DrawnAtLod = new int[Lods];
        /// Hide the flock itself (title card, ending). Extras and echoes still draw.
        public bool HideFlock;
        bool FlockVisible = true;

        Batch flock, extra;
        Material matBird, matSmear;
        int extraCount; int[] extraKey; Vector4[] extraRaw;
        float[] grow, phase, lastWing;
        int lastCount;
        float time;
        readonly int[] bucketCount = new int[KindCount * Lods], bucketStart = new int[KindCount * Lods];
        byte[] keyOf;
        int heroCap = 40, nearCap = 1600; bool castShadows = true, smears = true;
        readonly System.Diagnostics.Stopwatch watch = new System.Diagnostics.Stopwatch();

        static readonly int IdTex = Shader.PropertyToID("_BirdTex"), IdBase = Shader.PropertyToID("_BirdBase"), IdCount = Shader.PropertyToID("_BirdCount"),
            IdLod = Shader.PropertyToID("_BirdLod"), IdMorph = Shader.PropertyToID("_BirdMorph"), IdMin = Shader.PropertyToID("_BirdMinPx"),
            IdShape = Shader.PropertyToID("_KindShape"), IdShape2 = Shader.PropertyToID("_KindShape2"), IdLift = Shader.PropertyToID("_BirdLift"), IdView = Shader.PropertyToID("_BirdView"), IdHead = Shader.PropertyToID("_BirdHead");

        // ----------------------------------------------------------------------------------------------- set up

        public override void Init(Director d)
        {
            base.Init(d);
            matBird = Mat("Bird"); matSmear = Mat("BirdSmear");
            flock = new Batch(FlockSim.Max); extra = new Batch(MaxExtra);
            extraKey = new int[MaxExtra]; extraRaw = new Vector4[MaxExtra * Texels];
            keyOf = new byte[FlockSim.Max];
            grow = new float[FlockSim.Max]; phase = new float[FlockSim.Max]; lastWing = new float[FlockSim.Max];
            BuildMeshes();
            Shader.SetGlobalVectorArray(IdShape, KindShape); Shader.SetGlobalVectorArray(IdShape2, KindShape2);
            InitEchoes();
            OnQuality(d.Q);
        }

        static Material Mat(string name)
        {
            var sh = Resources.Load<Shader>(name) ?? Shader.Find("Starlings/" + name);
            if (sh == null) { Debug.LogWarning("FlockView: shader missing: " + name); return null; }
            return new Material(sh) { hideFlags = HideFlags.DontSave, name = name };
        }

        public override void OnQuality(Quality q)
        {
            heroCap = q == Quality.Low ? 12 : q == Quality.Medium ? 24 : q == Quality.High ? 40 : 64;
            nearCap = q == Quality.Low ? 300 : q == Quality.Medium ? 800 : q == Quality.High ? 1600 : 3000;
            castShadows = q >= Quality.High; smears = q >= Quality.Medium;
        }

        void OnDestroy()
        {
            flock?.Dispose(); extra?.Dispose();
            if (matBird) Destroy(matBird); if (matSmear) Destroy(matSmear);
            DestroyMeshes(); DestroyEchoes();
        }

        // ----------------------------------------------------------------------------------------------- other views' birds

        /// A bird standing on its feet at pos. facing: -1 looks left, 1 right (in between turns towards us). height: units from feet to crown
        /// (about 0.42 of a wingspan). lookPhase: any slowly rising number, the bird turns its head and fidgets with it. slot: a steady number per bird.
        public void DrawPerched(int slot, Vector3 pos, float facing, BirdKind kind, float height, float lookPhase)
        {
            float yaw = Mathf.Clamp(facing, -1f, 1f) * 1.25f;
            Put(slot, pos, height, new Vector4(Mathf.Sin(yaw), 0, -Mathf.Cos(yaw), lookPhase - Mathf.Floor(lookPhase * 0.015625f) * 64f), 0, 2f, 0, kind, 3);
        }

        /// One flying bird that is not in the flock. span in units (use Span to match the flock), wing in turns.
        public void DrawFlying(Vector3 pos, Vector3 vel, BirdKind kind, float span, float wing, float glide = 0, float bank = 0, float shade = 0, int slot = -1)
        {
            float px = PixelsPerUnit(pos.z) * span * KindShape[(int)kind].x;
            Put(slot < 0 ? extraCount : slot, pos, span, new Vector4(vel.x, vel.y, vel.z, wing - Mathf.Floor(wing)), bank, glide, shade, kind, px > 46f ? 0 : px > 15f ? 1 : 2);
        }

        void Put(int slot, Vector3 pos, float size, Vector4 vel, float bank, float glide, float shade, BirdKind kind, int lod)
        {
            if (extraCount >= MaxExtra || extraRaw == null) return;
            int k = Mathf.Clamp((int)kind, 0, KindCount - 1), o = extraCount * Texels;
            extraRaw[o] = new Vector4(pos.x, pos.y, pos.z, size); extraRaw[o + 1] = vel;
            extraRaw[o + 2] = new Vector4(bank, glide, shade, k + 16 * Hash6(slot));
            extraKey[extraCount++] = k * Lods + lod;
        }

        static int Hash6(int i) { unchecked { uint h = (uint)i * 2654435761u; return (int)((h >> 13) & 63); } }

        float camZ = -20, focal = 2000;
        float PixelsPerUnit(float z) => focal / Mathf.Max(1f, z - camZ);

        // ----------------------------------------------------------------------------------------------- the flock, every frame

        public override void Tick(float dt)
        {
            if (matBird == null || D == null || D.G == null) return;
            watch.Restart();
            time += dt;
            var cam = D.Cam; float vh = D.Rig != null ? D.Rig.ViewHeight : 11f;
            int ph = cam ? Mathf.Max(1, cam.pixelHeight) : Screen.height;
            if (cam) { camZ = cam.transform.position.z; focal = ph * 0.5f / Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad); }
            // Small flock, close camera: big birds. Ten thousand: about 10 pixels each at 1080p.
            float zoom = Mathf.Clamp01(Mathf.Log(Mathf.Max(vh, 1f) / 9f) / Mathf.Log(58f / 9f));
            Span = Mathf.Lerp(1.3f, 0.62f, zoom);
            Shader.SetGlobalFloat(IdMin, Mathf.Clamp(ph * 0.0072f, 4.5f, 10f));
            Shader.SetGlobalVector(IdView, new Vector4(vh, Span, zoom, D.O != null && D.O.HighContrastCues ? 1 : 0));

            FlockVisible = !HideFlock; TickSheet();
            var f = D.G.Flock;
            if (FlockVisible && f != null && f.Count > 0) PackFlock(f, dt);
            else lastCount = 0;
            TickEchoes(dt);
            watch.Stop(); LastCpuMs = (float)watch.Elapsed.TotalMilliseconds;
        }

        void LateUpdate()
        {
            if (extraCount > 0 && matBird != null) DrawExtras();
            extraCount = 0;
        }

        void PackFlock(FlockSim f, float dt)
        {
            int n = f.Count;
            float[] X = f.X, Y = f.Y, Z = f.Z, VX = f.VX, VY = f.VY, VZ = f.VZ, W = f.Wing, Gl = f.Glide, Bk = f.Bank, Sh = f.Shade; byte[] K = f.Kind;
            for (int i = lastCount; i < n; i++) { grow[i] = lastCount == 0 ? 1f : 0f; phase[i] = W[i]; lastWing[i] = W[i]; }
            lastCount = n;

            // 1. level of detail for each bird, and how many go in each bucket
            Array.Clear(bucketCount, 0, bucketCount.Length);
            float heroPx = 44f, nearPx = 15f; int heroes = 0, nears = 0; float fz = focal * Span, cz = camZ;
            float minX = 1e9f, maxX = -1e9f, minY = 1e9f, maxY = -1e9f;
            for (int i = 0; i < n; i++)
            {
                int k = K[i]; if (k >= KindCount) k = 0;
                float dist = Z[i] - cz; float px = fz * KindShape[k].x / (dist < 1f ? 1f : dist);
                int lod = Gl[i] > 1.5f ? 3 : px > heroPx && heroes < heroCap ? 0 : px > nearPx && nears < nearCap ? 1 : 2;
                if (lod == 0) heroes++; else if (lod == 1) nears++;
                int key = k * Lods + lod; keyOf[i] = (byte)key; bucketCount[key]++;
                float x = X[i], y = Y[i]; if (x < minX) minX = x; if (x > maxX) maxX = x; if (y < minY) minY = y; if (y > maxY) maxY = y;
            }
            int at = 0; for (int b = 0; b < bucketCount.Length; b++) { bucketStart[b] = at; at += bucketCount[b]; }

            // 2. write each bird into its bucket's part of the texture
            var buf = flock.Begin(n); float span = Span, gk = dt * 2.2f;
            for (int i = 0; i < n; i++)
            {
                int key = keyOf[i], o = bucketStart[key]++ * Texels, k = key / Lods;
                float g = grow[i]; if (g < 1f) { g += gk; if (g > 1f) g = 1f; grow[i] = g; }
                float w = W[i], ph = w;
                if (k != 0)
                {   // the other birds keep their own time: swifts flicker, gulls row
                    float dw = w - lastWing[i]; dw -= Mathf.Floor(dw); if (dw > 0.5f) dw = 0;
                    ph = phase[i] + dw * KindBeat[k]; ph -= (int)ph; phase[i] = ph; lastWing[i] = w;
                }
                else ph -= (int)ph;
                int seed = Hash6(i);
                ref Vector4 a = ref buf[o]; a.x = X[i]; a.y = Y[i]; a.z = Z[i]; a.w = span * g * (0.93f + seed * 0.0022f) * (key % Lods == 3 ? 0.42f : 1f);   // sitting birds are measured feet to crown (tree agent)
                ref Vector4 b = ref buf[o + 1]; b.x = VX[i]; b.y = VY[i]; b.z = VZ[i]; b.w = ph;
                ref Vector4 c = ref buf[o + 2]; c.x = Bk[i]; c.y = Gl[i]; c.z = Sh[i]; c.w = k + 16 * seed;
            }
            flock.End();
            // bucketStart now holds the end of each bucket
            for (int b = 0; b < bucketStart.Length; b++) bucketStart[b] -= bucketCount[b];
            var bounds = new Bounds(); bounds.SetMinMax(new Vector3(minX - 3, minY - 3, -12), new Vector3(maxX + 3, maxY + 3, 12));
            DrawBuckets(flock, bounds, n < 900 && castShadows, true);
        }

        void DrawExtras()
        {
            int n = extraCount; Array.Clear(bucketCount, 0, bucketCount.Length);
            for (int i = 0; i < n; i++) bucketCount[extraKey[i]]++;
            int at = 0; for (int b = 0; b < bucketCount.Length; b++) { bucketStart[b] = at; at += bucketCount[b]; }
            var buf = extra.Begin(n);
            for (int i = 0; i < n; i++)
            {
                int o = bucketStart[extraKey[i]]++ * Texels, s = i * Texels;
                buf[o] = extraRaw[s]; buf[o + 1] = extraRaw[s + 1]; buf[o + 2] = extraRaw[s + 2];
            }
            extra.End();
            for (int b = 0; b < bucketStart.Length; b++) bucketStart[b] -= bucketCount[b];
            DrawBuckets(extra, Everywhere, castShadows, false);
        }

        static readonly Bounds Everywhere = new Bounds(new Vector3(400, 20, 50), new Vector3(3000, 400, 900));

        void DrawBuckets(Batch b, Bounds bounds, bool shadows, bool isFlock)
        {
            if (isFlock) Array.Clear(DrawnAtLod, 0, Lods);
            b.BlocksUsed = 0;
            for (int key = 0; key < bucketCount.Length; key++)
            {
                int n = bucketCount[key]; if (n == 0) continue;
                int kind = key / Lods, lod = key % Lods; if (isFlock) DrawnAtLod[lod] += n;
                var cm = MeshFor(kind, lod, out bool morph);
                var rp = new RenderParams(cm.Mat != null ? cm.Mat : matBird) { worldBounds = bounds, layer = 0, receiveShadows = false, shadowCastingMode = shadows && lod != 2 ? ShadowCastingMode.On : ShadowCastingMode.Off };
                for (int done = 0; done < n; done += cm.PerChunk)
                {
                    var mpb = b.Block(); mpb.SetTexture(IdTex, b.Tex); mpb.SetFloat(IdBase, bucketStart[key] + done); mpb.SetFloat(IdCount, Mathf.Min(cm.PerChunk, n - done));
                    mpb.SetFloat(IdLod, lod); mpb.SetFloat(IdMorph, morph ? 1 : 0); if (lod == 3) mpb.SetVector(IdHead, cm.Head);
                    rp.matProps = mpb; Graphics.RenderMesh(rp, cm.Mesh, 0, Matrix4x4.identity);
                }
            }
            if (isFlock && smears && matSmear != null)
            {
                int total = 0; for (int k = 0; k < bucketCount.Length; k++) total += bucketCount[k];
                var rp = new RenderParams(matSmear) { worldBounds = bounds, layer = 0, receiveShadows = false, shadowCastingMode = ShadowCastingMode.Off };
                for (int done = 0; done < total; done += SmearPerChunk)
                {
                    var mpb = b.Block(); mpb.SetTexture(IdTex, b.Tex); mpb.SetFloat(IdBase, done); mpb.SetFloat(IdCount, Mathf.Min(SmearPerChunk, total - done));
                    rp.matProps = mpb; Graphics.RenderMesh(rp, smearMesh, 0, Matrix4x4.identity);
                }
            }
        }

        /// A float texture full of birds and the property blocks that point draws at parts of it.
        sealed class Batch
        {
            public Texture2D Tex; public int BlocksUsed;
            readonly Texture2D[] tiers; readonly Vector4[][] data; int tier;
            readonly System.Collections.Generic.List<MaterialPropertyBlock> blocks = new System.Collections.Generic.List<MaterialPropertyBlock>();
            public Batch(int max)
            {   // small, middle and full size, so a small flock never pays for ten thousand
                int[] caps = { 512, 2560, max }; tiers = new Texture2D[3]; data = new Vector4[3][];
                for (int i = 0; i < 3; i++)
                {
                    int rows = (Mathf.Max(caps[i], 256) + PerRow - 1) / PerRow;
                    tiers[i] = new Texture2D(PerRow * Texels, rows, TextureFormat.RGBAFloat, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.DontSave, name = "Birds " + rows };
                    data[i] = new Vector4[PerRow * Texels * rows];
                }
            }
            public Vector4[] Begin(int n) { tier = n <= 512 ? 0 : n <= 2560 ? 1 : 2; Tex = tiers[tier]; return data[tier]; }
            public void End() { Tex.SetPixelData(data[tier], 0); Tex.Apply(false, false); }
            public MaterialPropertyBlock Block() { if (BlocksUsed == blocks.Count) blocks.Add(new MaterialPropertyBlock()); return blocks[BlocksUsed++]; }
            public void Dispose() { foreach (var t in tiers) if (t) Destroy(t); }
        }
    }
}
