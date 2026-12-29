namespace Starlings.Core
{
    public readonly struct ArchSpot { public readonly float X, Y, Hw, Hh; public readonly string Tag; public ArchSpot(float x, float y, float hw, float hh, string tag) { X = x; Y = y; Hw = hw; Hh = hh; Tag = tag; } }
    public readonly struct LampSpot { public readonly float X, Y, Z, R; public readonly int District; public readonly string Tag; public LampSpot(float x, float y, float z, float r, int district, string tag) { X = x; Y = y; Z = z; R = r; District = district; Tag = tag; } }
    public readonly struct ShipSpot { public readonly float X, Y, R; public readonly string Name; public ShipSpot(float x, float y, float r, string name) { X = x; Y = y; R = r; Name = name; } }

    /// Where the fixed things stand. Same numbers as Resources/Acts/<act>.json (arches, lamps).
    public static partial class Content
    {
        public static readonly ArchSpot[][] Arches =
        {
            new[] { new ArchSpot(25, 5.6f, 3f, 2.2f, "pier"), new ArchSpot(78, 6.2f, 3.4f, 3.2f, "mill"), new ArchSpot(102, 2.3f, 2.9f, 1.9f, "bridge"), new ArchSpot(139.5f, 2.4f, 2f, 1.8f, "hide"), new ArchSpot(161.4f, 4.6f, 2.4f, 3.4f, "trees") },
            new[] { new ArchSpot(38, 3.4f, 4f, 3f, "canal"), new ArchSpot(116, 7f, 4.2f, 5.6f, "viaduct"), new ArchSpot(127, 7f, 4.2f, 5.6f, "viaduct"), new ArchSpot(138, 7f, 4.2f, 5.6f, "viaduct"), new ArchSpot(149, 7f, 4.2f, 5.6f, "viaduct") },
            new[] { new ArchSpot(30, 5f, 4f, 4f, "pier"), new ArchSpot(96, 8f, 6f, 7f, "seaarch"), new ArchSpot(150, 6f, 4f, 5f, "wreck") },
            new[] { new ArchSpot(44, 8f, 9f, 7f, "bridge"), new ArchSpot(112, 13f, 6f, 8f, "gantry"), new ArchSpot(172, 9f, 9f, 8f, "bridge") },
            new[] { new ArchSpot(236, 7f, 7f, 7f, "rig"), new ArchSpot(575, 9f, 8f, 9f, "berg") },
        };
        public static readonly LampSpot[][] Lamps =
        {
            new LampSpot[0],
            new[] { L(48, 6, 4, 5, 0), L(57, 6, 4, 5, 0), L(66, 6, 4, 5, 0), L(75, 6, 4, 5, 0), L(84, 6, 4, 5, 0), L(93, 6, 4, 5, 0) },
            new LampSpot[0],
            new[]
            {
                L(24, 7, 8, 7, 0), L(33, 11, 10, 7, 0), L(42, 6, 6, 7, 0), L(51, 13, 12, 7, 0),
                L(66, 8, 8, 7, 1), L(75, 14, 12, 7, 1), L(84, 7, 6, 7, 1), L(93, 12, 10, 7, 1),
                L(108, 20, 14, 8, 2), L(116, 12, 10, 8, 2), L(124, 26, 16, 8, 2), L(132, 16, 10, 8, 2),
                L(147, 9, 8, 8, 3), L(156, 17, 12, 8, 3), L(165, 10, 8, 8, 3), L(174, 20, 14, 8, 3),
                L(190, 14, 10, 8, 4), L(200, 26, 12, 10, 4), L(210, 15, 10, 8, 4),
            },
            new LampSpot[0],
        };
        static LampSpot L(float x, float y, float z, float r, int d) => new LampSpot(x, y, z, r, d, "");
        public static readonly ShipSpot[] Ships = { new ShipSpot(150, 4, 13, "Margaret Ann"), new ShipSpot(320, 7, 17, "container ship"), new ShipSpot(490, 7, 17, "night ferry"), new ShipSpot(660, 5, 13, "lightship"), new ShipSpot(800, 4, 12, "pilot boat") };
        /// Three stars to a leg, five legs.
        public static readonly float[] StarX = { 62, 98, 130, 206, 250, 292, 372, 414, 458, 540, 584, 628, 700, 734, 770 };
        public static readonly float[] StarY = { 24, 33, 27, 31, 23, 35, 26, 36, 29, 34, 25, 31, 28, 36, 32 };
        public const float Landfall = 872;
        /// Rowan and hawthorn stand at these places in every act (share of the act's width).
        public static readonly float[] BerrySpots = { 0.12f, 0.27f, 0.44f, 0.61f, 0.79f, 0.92f };
    }
}
