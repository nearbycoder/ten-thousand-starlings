using Starlings.Core;
using UnityEngine;
namespace Starlings
{
    /// One moment of light. Colours are written as sRGB hex and used as linear HDR.
    public struct Light0
    {
        public float T;
        public Vector3 Hor, Mid, Zen, Glow, Sun, CloudLit, CloudDark, AmbTop, AmbBot, Fog, Water, Lamp;
        public float SunEl, SunAz, SunSize, Moon;      // degrees, degrees, disc size, 0 sun 1 moon
        public float FogDens, FogFall, FogStart, FogMax;
        public float Cover, Stars, Aurora, Lamps, Exposure, Swell, Foam, Rain, Shaft, Wind, Mist, Sat;
        public static Vector3 C(string hex, float k = 1f)
        {
            int v = System.Convert.ToInt32(hex, 16); var c = new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f).linear; return new Vector3(c.r, c.g, c.b) * k;
        }
        public static Light0 Mix(in Light0 a, in Light0 b, float t)
        {
            Light0 o; o.T = Mathf.Lerp(a.T, b.T, t);
            o.Hor = V(a.Hor, b.Hor, t); o.Mid = V(a.Mid, b.Mid, t); o.Zen = V(a.Zen, b.Zen, t); o.Glow = V(a.Glow, b.Glow, t); o.Sun = V(a.Sun, b.Sun, t); o.CloudLit = V(a.CloudLit, b.CloudLit, t); o.CloudDark = V(a.CloudDark, b.CloudDark, t);
            o.AmbTop = V(a.AmbTop, b.AmbTop, t); o.AmbBot = V(a.AmbBot, b.AmbBot, t); o.Fog = V(a.Fog, b.Fog, t); o.Water = V(a.Water, b.Water, t); o.Lamp = V(a.Lamp, b.Lamp, t);
            o.SunEl = F(a.SunEl, b.SunEl, t); o.SunAz = F(a.SunAz, b.SunAz, t); o.SunSize = F(a.SunSize, b.SunSize, t); o.Moon = F(a.Moon, b.Moon, t); o.FogDens = F(a.FogDens, b.FogDens, t); o.FogFall = F(a.FogFall, b.FogFall, t); o.FogStart = F(a.FogStart, b.FogStart, t); o.FogMax = F(a.FogMax, b.FogMax, t);
            o.Cover = F(a.Cover, b.Cover, t); o.Stars = F(a.Stars, b.Stars, t); o.Aurora = F(a.Aurora, b.Aurora, t); o.Lamps = F(a.Lamps, b.Lamps, t); o.Exposure = F(a.Exposure, b.Exposure, t); o.Swell = F(a.Swell, b.Swell, t); o.Foam = F(a.Foam, b.Foam, t); o.Rain = F(a.Rain, b.Rain, t); o.Shaft = F(a.Shaft, b.Shaft, t); o.Wind = F(a.Wind, b.Wind, t); o.Mist = F(a.Mist, b.Mist, t); o.Sat = F(a.Sat, b.Sat, t);
            return o;
        }
        static float F(float a, float b, float t) => a + (b - a) * t; static Vector3 V(Vector3 a, Vector3 b, float t) => a + (b - a) * t;
    }

    /// The colour script: what every hour of every act looks like. Dusk 0 is golden hour, 1 is full night.
    public static class ColorScript
    {
        static Vector3 C(string h, float k = 1f) => Light0.C(h, k);
        static readonly Light0[][] Acts = { Marsh(), Town(), Coast(), City(), Crossing() };
        public static readonly Light0[] Ending = EndingKeys();

        public static Light0 At(ActId act, float dusk) => Sample(Acts[(int)act], dusk);
        public static Light0 Sample(Light0[] k, float t)
        {
            t = Mathf.Clamp01(t); int i = 0; while (i < k.Length - 2 && t > k[i + 1].T) i++;
            float u = Mathf.Clamp01((t - k[i].T) / Mathf.Max(1e-4f, k[i + 1].T - k[i].T)); ref var a = ref k[i]; ref var b = ref k[i + 1]; var o = Light0.Mix(a, b, u * u * (3 - 2 * u));
            if (a.Moon != b.Moon)
            {   // one sets, the other rises: they never slide across the sky or turn into each other
                bool first = u < 0.42f; o.Moon = first ? a.Moon : b.Moon; o.SunAz = first ? a.SunAz : b.SunAz; o.SunSize = first ? a.SunSize : b.SunSize; const float Under = -2.6f; float r = first ? u / 0.42f : (u - 0.42f) / 0.58f;
                o.SunEl = first ? Mathf.Lerp(a.SunEl, Mathf.Min(a.SunEl, Under), r) : Mathf.Lerp(Under, b.SunEl, r * (2 - r));
            }
            return o;
        }

        // Low water, late October. Apricot and rose over pewter.
        static Light0[] Marsh()
        {
            var a = new Light0 { T = 0, Hor = C("ffc07a", 1.5f), Mid = C("dc9a94", 0.86f), Zen = C("5f86b4", 0.62f), Glow = C("ffb45e", 1.7f), Sun = C("ffb868", 3.1f), CloudLit = C("ffc894", 1.55f), CloudDark = C("8a7f98", 0.62f),
                AmbTop = C("8ea8d0", 0.64f), AmbBot = C("a0765c", 0.38f), Fog = C("cf9f9c", 0.68f), Water = C("2a4658", 0.55f), Lamp = C("ffab52", 2.4f), SunEl = 6.6f, SunAz = 9.5f, SunSize = 0.030f, Moon = 0,
                FogDens = 0.0085f, FogFall = 0.075f, FogStart = 6, FogMax = 0.93f, Cover = 0.46f, Stars = 0, Aurora = 0, Lamps = 0.10f, Exposure = 1.0f, Swell = 0.02f, Foam = 0.12f, Rain = 0, Shaft = 1.0f, Wind = 0.35f, Mist = 0.55f, Sat = 1.06f };
            var b = a; b.T = 0.36f; b.Hor = C("ff9a56", 1.55f); b.Mid = C("d9788a", 0.80f); b.Zen = C("4e6692", 0.46f); b.Glow = C("ff7e3c", 1.9f); b.Sun = C("ff8f45", 3.2f); b.CloudLit = C("ff9a6a", 1.6f); b.CloudDark = C("635a80", 0.50f);
            b.AmbTop = C("8290b8", 0.50f); b.AmbBot = C("9c5f4c", 0.33f); b.Fog = C("b9788a", 0.52f); b.Water = C("23384a", 0.45f); b.SunEl = 3.4f; b.SunAz = 11; b.SunSize = 0.034f; b.Lamps = 0.45f; b.Mist = 0.75f; b.Shaft = 1.15f; b.Exposure = 1.05f;
            var c = b; c.T = 0.68f; c.Hor = C("e0707a", 0.86f); c.Mid = C("7f5f96", 0.44f); c.Zen = C("26386a", 0.30f); c.Glow = C("ff5a48", 0.95f); c.Sun = C("ff7a5c", 1.35f); c.CloudLit = C("f07a80", 0.85f); c.CloudDark = C("37365e", 0.34f);
            c.AmbTop = C("6a7ab0", 0.40f); c.AmbBot = C("5a4a6a", 0.26f); c.Fog = C("8f6d92", 0.34f); c.Water = C("16263c", 0.34f); c.SunEl = -1.6f; c.SunAz = 12; c.Stars = 0.35f; c.Lamps = 1f; c.Mist = 0.95f; c.Shaft = 0.6f; c.Exposure = 1.22f;
            var d = c; d.T = 1f; d.Hor = C("5d6fa6", 0.44f); d.Mid = C("2f4480", 0.27f); d.Zen = C("101c42", 0.20f); d.Glow = C("a9bde8", 0.55f); d.Sun = C("c4d4ff", 1.25f); d.CloudLit = C("8fa2d8", 0.48f); d.CloudDark = C("1c2748", 0.22f);
            d.AmbTop = C("5b74b4", 0.36f); d.AmbBot = C("2b3a5e", 0.22f); d.Fog = C("4c5f94", 0.22f); d.Water = C("0d1a30", 0.30f); d.SunEl = 8.5f; d.SunAz = -9; d.SunSize = 0.026f; d.Moon = 1; d.Stars = 1f; d.Lamps = 1f; d.Mist = 0.9f; d.Shaft = 0.5f; d.Exposure = 1.42f;
            return new[] { a, b, c, d };
        }
        // Closing time. Amber lamps against violet slate, the street wet.
        static Light0[] Town()
        {
            var a = new Light0 { T = 0, Hor = C("ffb070", 1.25f), Mid = C("c98aa0", 0.74f), Zen = C("5a6796", 0.46f), Glow = C("ff9c50", 1.4f), Sun = C("ffa35c", 2.6f), CloudLit = C("ffb890", 1.25f), CloudDark = C("7a6f9c", 0.62f),
                AmbTop = C("8a92bc", 0.70f), AmbBot = C("9a6656", 0.52f), Fog = C("c08a94", 0.50f), Water = C("20283c", 0.42f), Lamp = C("ffa040", 3.0f), SunEl = 5.0f, SunAz = -10, SunSize = 0.030f,
                FogDens = 0.0080f, FogFall = 0.050f, FogStart = 8, FogMax = 0.90f, Cover = 0.55f, Lamps = 0.32f, Exposure = 1.08f, Swell = 0.0f, Foam = 0.04f, Rain = 0, Shaft = 0.9f, Wind = 0.25f, Mist = 0.40f, Sat = 1.06f };
            var b = a; b.T = 0.34f; b.Hor = C("f58060", 1.05f); b.Mid = C("93639a", 0.52f); b.Zen = C("3a4478", 0.33f); b.Glow = C("ff6c40", 1.3f); b.Sun = C("ff8450", 2.2f); b.CloudLit = C("f98a78", 1.05f); b.CloudDark = C("5a4f8a", 0.52f);
            b.AmbTop = C("7480b8", 0.70f); b.AmbBot = C("8a5a5c", 0.54f); b.Fog = C("90678c", 0.36f); b.SunEl = 2.4f; b.SunAz = -12; b.Lamps = 0.8f; b.Exposure = 1.18f; b.Mist = 0.5f;
            var c = b; c.T = 0.66f; c.Hor = C("9a5c8c", 0.60f); c.Mid = C("4c4384", 0.33f); c.Zen = C("1e2656", 0.24f); c.Glow = C("d0608a", 0.55f); c.Sun = C("d887a8", 0.8f); c.CloudLit = C("a8709c", 0.55f); c.CloudDark = C("38386e", 0.36f);
            c.AmbTop = C("606cb0", 0.60f); c.AmbBot = C("5a4866", 0.44f); c.Fog = C("544a7c", 0.26f); c.Water = C("10162a", 0.32f); c.SunEl = -1.6f; c.Stars = 0.25f; c.Lamps = 1f; c.Rain = 0.35f; c.Exposure = 1.32f; c.Shaft = 0.35f;
            var d = c; d.T = 1f; d.Hor = C("5a5590", 0.42f); d.Mid = C("2e3270", 0.25f); d.Zen = C("121a40", 0.19f); d.Glow = C("8c86c8", 0.35f); d.Sun = C("aab4ee", 0.85f); d.CloudLit = C("7c78b4", 0.36f); d.CloudDark = C("191c3c", 0.20f);
            d.AmbTop = C("5866b0", 0.54f); d.AmbBot = C("443a5e", 0.38f); d.Fog = C("3c3b6c", 0.21f); d.Water = C("0b1022", 0.28f); d.SunEl = 10; d.SunAz = 12; d.SunSize = 0.022f; d.Moon = 1; d.Stars = 0.6f; d.Rain = 0.15f; d.Exposure = 1.42f;
            return new[] { a, b, c, d };
        }
        // The Front. A pale gold break under a blue storm, teal sea, white chalk.
        static Light0[] Coast()
        {
            var a = new Light0 { T = 0, Hor = C("ffe6ac", 1.55f), Mid = C("7fb2c8", 0.80f), Zen = C("3f6ca0", 0.52f), Glow = C("ffdc70", 1.6f), Sun = C("ffe9bc", 3.1f), CloudLit = C("fff0d4", 1.45f), CloudDark = C("52789c", 0.66f),
                AmbTop = C("9cc2da", 0.76f), AmbBot = C("5f9298", 0.44f), Fog = C("a4c6d0", 0.62f), Water = C("0f5c66", 0.58f), Lamp = C("ffba66", 2.6f), SunEl = 5.6f, SunAz = -8, SunSize = 0.026f,
                FogDens = 0.0060f, FogFall = 0.050f, FogStart = 10, FogMax = 0.90f, Cover = 0.70f, Lamps = 0.2f, Exposure = 1.12f, Swell = 0.55f, Foam = 0.75f, Rain = 0.0f, Shaft = 1.3f, Wind = 0.85f, Mist = 0.30f, Sat = 1.12f };
            var b = a; b.T = 0.36f; b.Hor = C("ffd092", 1.45f); b.Mid = C("5e92b2", 0.60f); b.Zen = C("2b5280", 0.38f); b.Glow = C("ffc27a", 1.6f); b.Sun = C("ffd6a0", 2.8f); b.CloudLit = C("fadcc0", 1.18f); b.CloudDark = C("3a5a88", 0.56f);
            b.AmbTop = C("84aace", 0.66f); b.AmbBot = C("4c7a86", 0.40f); b.Fog = C("7fa4b6", 0.48f); b.Water = C("0d4e5c", 0.50f); b.SunEl = 3.2f; b.Lamps = 0.6f; b.Rain = 0.35f; b.Swell = 0.75f; b.Wind = 1f; b.Exposure = 1.24f; b.Cover = 0.78f;
            var c = b; c.T = 0.68f; c.Hor = C("d0a49a", 0.80f); c.Mid = C("436c96", 0.42f); c.Zen = C("1a345c", 0.28f); c.Glow = C("e09a58", 0.7f); c.Sun = C("f2ba9e", 1.4f); c.CloudLit = C("c4b6c0", 0.72f); c.CloudDark = C("2a4676", 0.44f);
            c.AmbTop = C("6a92c4", 0.52f); c.AmbBot = C("355a6e", 0.34f); c.Fog = C("5a7c98", 0.33f); c.Water = C("0a3648", 0.40f); c.SunEl = -1.6f; c.Lamps = 1f; c.Rain = 0.55f; c.Stars = 0.1f; c.Exposure = 1.36f; c.Shaft = 0.6f;
            var d = c; d.T = 1f; d.Hor = C("6c84a4", 0.46f); d.Mid = C("33487a", 0.28f); d.Zen = C("101c40", 0.20f); d.Glow = C("a4c0e0", 0.5f); d.Sun = C("c0d6fa", 1.2f); d.CloudLit = C("8ca4c8", 0.46f); d.CloudDark = C("18233f", 0.20f);
            d.AmbTop = C("5674ac", 0.38f); d.AmbBot = C("26405a", 0.25f); d.Fog = C("3f5674", 0.22f); d.Water = C("08202e", 0.32f); d.SunEl = 9; d.SunAz = 8; d.SunSize = 0.026f; d.Moon = 1; d.Rain = 0.1f; d.Stars = 0.75f; d.Cover = 0.5f; d.Swell = 0.45f; d.Wind = 0.6f; d.Exposure = 1.40f;
            return new[] { a, b, c, d };
        }
        // Ten thousand windows. Ultramarine, sodium, white.
        static Light0[] City()
        {
            var a = new Light0 { T = 0, Hor = C("ff9c74", 1.05f), Mid = C("8f6cae", 0.56f), Zen = C("34489a", 0.38f), Glow = C("ff7c58", 1.2f), Sun = C("ff9468", 2.1f), CloudLit = C("ff9e90", 1.05f), CloudDark = C("453f7c", 0.40f),
                AmbTop = C("6f80c8", 0.46f), AmbBot = C("6a4a70", 0.32f), Fog = C("9a6c98", 0.38f), Water = C("121a3c", 0.40f), Lamp = C("ffa850", 3.0f), SunEl = 4.0f, SunAz = 10, SunSize = 0.030f,
                FogDens = 0.0062f, FogFall = 0.030f, FogStart = 10, FogMax = 0.88f, Cover = 0.48f, Stars = 0, Lamps = 0.50f, Exposure = 1.12f, Swell = 0.05f, Foam = 0.05f, Shaft = 0.8f, Wind = 0.3f, Mist = 0.35f, Sat = 1.08f };
            var b = a; b.T = 0.34f; b.Hor = C("c8688c", 0.70f); b.Mid = C("5248a0", 0.38f); b.Zen = C("1e2f7c", 0.28f); b.Glow = C("ff6070", 0.75f); b.Sun = C("f07c88", 1.2f); b.CloudLit = C("c8789c", 0.66f); b.CloudDark = C("2a2c64", 0.30f);
            b.AmbTop = C("5a70c4", 0.40f); b.AmbBot = C("46386a", 0.28f); b.Fog = C("5c4c8c", 0.28f); b.SunEl = 1.8f; b.Lamps = 0.85f; b.Stars = 0.2f; b.Exposure = 1.25f; b.Shaft = 0.5f;
            var c = b; c.T = 0.68f; c.Hor = C("6858a8", 0.50f); c.Mid = C("2c3890", 0.29f); c.Zen = C("121f5c", 0.22f); c.Glow = C("a874c8", 0.4f); c.Sun = C("98a4f0", 0.75f); c.CloudLit = C("8070b8", 0.42f); c.CloudDark = C("1a2050", 0.24f);
            c.AmbTop = C("4c66c0", 0.36f); c.AmbBot = C("33305e", 0.26f); c.Fog = C("40428a", 0.24f); c.Water = C("0a1030", 0.30f); c.SunEl = -1.8f; c.SunAz = 9; c.Lamps = 1f; c.Stars = 0.45f; c.Exposure = 1.34f; c.Shaft = 0.35f;
            var d = c; d.T = 1f; d.Hor = C("4c58a8", 0.42f); d.Mid = C("243484", 0.25f); d.Zen = C("0c1748", 0.19f); d.Glow = C("90a0e8", 0.4f); d.Sun = C("b4c6ff", 0.95f); d.CloudLit = C("6a72b8", 0.36f); d.CloudDark = C("131a44", 0.20f);
            d.AmbTop = C("4864c0", 0.34f); d.AmbBot = C("28305e", 0.24f); d.Fog = C("32408a", 0.21f); d.Water = C("070c26", 0.28f); d.SunEl = 11; d.SunAz = -11; d.SunSize = 0.024f; d.Moon = 1; d.Stars = 0.8f; d.Exposure = 1.42f;
            return new[] { a, b, c, d };
        }
        // All night over open water, and then the morning.
        static Light0[] Crossing()
        {
            var a = new Light0 { T = 0, Hor = C("d88a94", 0.80f), Mid = C("5e63a8", 0.46f), Zen = C("22357e", 0.32f), Glow = C("ff8468", 0.95f), Sun = C("ff9a78", 1.6f), CloudLit = C("e892a0", 0.8f), CloudDark = C("333a70", 0.34f),
                AmbTop = C("6a80c4", 0.44f), AmbBot = C("4a4a74", 0.30f), Fog = C("7f6c9c", 0.32f), Water = C("0c2140", 0.40f), Lamp = C("ffc070", 2.6f), SunEl = 2.8f, SunAz = -9, SunSize = 0.030f,
                FogDens = 0.0048f, FogFall = 0.055f, FogStart = 14, FogMax = 0.90f, Cover = 0.42f, Stars = 0.15f, Lamps = 0.8f, Exposure = 1.18f, Swell = 0.60f, Foam = 0.42f, Shaft = 0.7f, Wind = 0.6f, Mist = 0.25f, Sat = 1.05f };
            var b = a; b.T = 0.22f; b.Hor = C("5a72b4", 0.42f); b.Mid = C("263f86", 0.26f); b.Zen = C("0c1a48", 0.19f); b.Glow = C("b4c8f4", 0.55f); b.Sun = C("cfdcff", 1.5f); b.CloudLit = C("93a8dc", 0.46f); b.CloudDark = C("16224c", 0.20f);
            b.AmbTop = C("5470bc", 0.36f); b.AmbBot = C("26386a", 0.24f); b.Fog = C("3a5490", 0.21f); b.Water = C("07162e", 0.32f); b.SunEl = 7.5f; b.SunAz = 6; b.SunSize = 0.032f; b.Moon = 1; b.Stars = 0.9f; b.Lamps = 1; b.Exposure = 1.40f;
            var c = b; c.T = 0.55f; c.Aurora = 1f; c.SunEl = 10f; c.SunAz = 2; c.Hor = C("4a7aa8", 0.38f); c.Mid = C("1e3f80", 0.24f); c.Stars = 1f; c.Cover = 0.34f; c.Swell = 0.8f;
            var d = b; d.T = 0.80f; d.Aurora = 0.25f; d.Hor = C("7a7ab4", 0.46f); d.Mid = C("34448c", 0.28f); d.Zen = C("101d50", 0.20f); d.Glow = C("e6a0b4", 0.45f); d.Sun = C("d8c8e8", 1.0f); d.SunEl = -2f; d.SunAz = -2; d.Stars = 0.6f; d.Exposure = 1.34f; d.Swell = 0.5f;
            var e = a; e.T = 1f; e.Hor = C("ffc48a", 1.45f); e.Mid = C("f2a0ae", 0.88f); e.Zen = C("6a8ac8", 0.58f); e.Glow = C("ffb070", 1.7f); e.Sun = C("ffbe84", 2.9f); e.CloudLit = C("ffc0a8", 1.45f); e.CloudDark = C("8a7cae", 0.60f);
            e.AmbTop = C("a4b2dc", 0.58f); e.AmbBot = C("b08078", 0.38f); e.Fog = C("f0ac9c", 0.62f); e.Water = C("28507a", 0.50f); e.SunEl = 4.4f; e.SunAz = -7; e.SunSize = 0.034f; e.Moon = 0; e.Stars = 0.05f; e.Lamps = 0.15f; e.Exposure = 1.0f; e.Swell = 0.35f; e.Foam = 0.25f; e.Shaft = 1.2f; e.Mist = 0.4f; e.Cover = 0.46f;
            return new[] { a, b, c, d, e };
        }
        // The last minute. She puts the pencil down.
        static Light0[] EndingKeys()
        {
            var a = Crossing()[4]; a.T = 0; a.Cover = 0.50f;
            var b = a; b.T = 1f; b.Hor = C("ffd49a", 1.65f); b.Mid = C("f6b4a8", 1.0f); b.Zen = C("7fa0d4", 0.68f); b.Glow = C("ffc47c", 1.9f); b.Sun = C("ffcc90", 3.3f); b.SunEl = 7f; b.SunAz = -6; b.CloudLit = C("ffd2b0", 1.7f); b.Exposure = 0.98f; b.Mist = 0.5f;
            return new[] { a, b };
        }
    }
}
