using System;
using System.Collections.Generic;

namespace Starlings.Core
{
    // ---------------------------------------------------------------------------------------------
    // THE SHARED CONTRACT. Units: 1 unit is roughly a metre of painted space. y = 0 is the water line in every act,
    // y up, x right. The flock lives on the z = 0 plane with a shallow depth of its own (z in about -6..6).
    // ---------------------------------------------------------------------------------------------

    public enum ActId { Marsh = 0, Town = 1, Coast = 2, City = 3, Crossing = 4 }

    /// Roost: standing at the home tree, choosing. Evening: leading. Settling: the flock pours home. Ending: the last minute. Credits. Endless is Evening with Game.Endless set.
    public enum Phase { Title, Evening, Settling, Roost, Migration, Ending, Credits }

    public enum BirdKind : byte { Starling, Waxwing, Swift, Swallow, Goldfinch, Lapwing, Dunlin, Jackdaw, Gull, Goose, Owl, Rose, White }   // Rose = rose-coloured starling, White = the one white starling

    public enum FlockShape { Loose, Ball, Ribbon, Sheet, Spiral, Bloom }

    public enum ThingKind
    {
        Straggler,     // lone birds or small groups (Amount = birds). Pass near: they join.
        Midges,        // a cloud of midges (food). The flock sweeps it up.
        Seeds,         // drifting thistledown or a seed head (food)
        Berries,       // rowan and hawthorn berries (food, rich). Variant 0 a bush, 1 the waxwings' trail (one berry sprig hanging in the air)
        Thermal,       // column of warm air: circle in it (Spiral) to charge it, then the flock is lifted
        Falcon,        // the dance partner. State = FalconState, Charge = wind-up 0..1, VX,VY = the line he will take. Variant 1 = flying with you
        Arch,          // a gap to thread as a Ribbon (viaduct arch, pier leg, bridge span, gantry)
        Lamp,          // a lit window block or street lamp the flock can out-shine (Amount = light left 0..1)
        Gust,          // a band of wind that can be ridden
        Storm,         // the storm front (Act 3), turned by a Sheet
        Rival,         // another flock that joins if you match its shape. Variant = the FlockShape they fly, Charge 0..1 = how nearly they have joined
        Bell,          // church bell, ship's bell, foghorn: rings when the flock passes through it
        Ship,          // Act 5: ships whose lights are rest stops
        Star,          // Act 5 and ending: guiding stars
        Glimmer,       // rare one-off. Variant 0 the white starling, 1 a rose starling, 2 a kite, 3 a lost balloon
        Train          // Act 2: the last train, crossing the viaduct from left to right. X,Y = the engine, R = half length
    }

    public sealed class Thing
    {
        public int Id;
        public ThingKind Kind;
        public int Variant;          // which picture or which arch; meaning depends on Kind
        public float X, Y, Z;
        public float VX, VY;
        public float R = 1f;         // radius of interest in units (half width for Arch and Gust)
        public float R2 = 1f;        // second radius (half height)
        public float Amount;         // what is left in it
        public float Max = 1f;
        public float Charge;         // 0..1 progress (thermal charge, arch passage, lamp dimming, falcon stoop wind-up)
        public float Age;            // seconds since it appeared
        public float Life = -1f;     // seconds left, or negative for no limit
        public int State;            // Falcon: see FalconState. Others: 0 idle, 1 active, 2 spent
        public BirdKind Bird;        // Straggler, Rival: which bird
        public bool Alive = true;
        public float T0, T1;         // private to the rules
    }

    public enum FalconState { Away = 0, Circling = 1, Windup = 2, Stoop = 3, Pass = 4, Climb = 5, Leaving = 6 }

    public enum EventKind
    {
        None,
        BirdsJoined,        // Value = birds, X,Y where, A = BirdKind
        Fed,                // Value = seed gained, X,Y, A = ThingKind that fed us
        Murmur,             // Value = murmurs gained, X,Y, A = FlockShape or source
        BlackWave,          // a wave of shadow through the flock. Value = strength 0..1, X,Y origin
        FalconAppears, FalconWindup, FalconStoop, FalconMiss, FalconLeaves,   // FalconMiss: Value = closeness 0..1
        Threaded,           // Value = share of the flock that made it through 0..1, A = Thing id
        ThermalCharged, ThermalRide,
        LampOut,            // A = Thing id
        BellRung,           // A = Thing id, Value = pitch 0..1
        ShapeMade,          // A = FlockShape, Value = quality 0..1
        GustRide, StormTurned, RivalJoined, ShipRest, StarLit, GlimmerFound,
        GoalProgress,       // Value 0..1
        GoalDone,           // the act's wonder is complete: A = ActId
        ActOpened,          // A = ActId
        EveningStarted, EveningDusk, EveningEnding, EveningEnded,
        PhaseChanged,       // A = (int)Phase
        UpgradeBought,      // Text = upgrade id, A = level
        LeadersChanged,     // which roosts lead tonight changed
        Milestone,          // Value = flock count crossed (10, 25, 50, 100 ...), Text = caption
        Line,               // Text = a line of the writing to show softly on screen
        EchoLanded,         // an automated flock came home. Value = seed
        MigrationDone, EndingStarted, EndingLanded, CreditsStarted,
        AwayReturn          // Value = seconds away, Text = summary
    }

    public struct GameEvent
    {
        public EventKind Kind; public float X, Y; public double Value; public int A; public string Text;
        public GameEvent(EventKind k, float x = 0, float y = 0, double v = 0, int a = 0, string t = null) { Kind = k; X = x; Y = y; Value = v; A = a; Text = t; }
        public override string ToString() => $"{Kind} ({X:0.0},{Y:0.0}) v={Value:0.###} a={A} {Text}";
    }

    /// What the player is doing this frame. The view fills it from mouse, touch, keys or stick. X,Y are world units on the flock plane.
    public struct LeadInput
    {
        public float X, Y;       // where the thought is
        public bool Active;      // false: nobody is leading (no pointer yet). The flock idles and loiters.
        public bool Gather;      // held: button, second finger, space, trigger. The flock tightens to a ball.
    }

    public enum Currency { Seed, Murmur, North }   // Seed: food. Murmur: beauty (falcon dances, shapes). North: what a migration leaves you with.

    public sealed class UpgradeDef
    {
        public string Id, Name, Blurb;      // Blurb: one dry warm line. Effect: what it does, plainly.
        public string Effect;
        public BirdKind Bird;               // who roosts there (UI and tree view show this bird)
        public ActId Act;                   // act it becomes visible in
        public Currency Pay = Currency.Seed;
        public double Cost; public double CostGrowth = 1.0; public int Max = 1;
        public float TreeX, TreeY;          // place on the tree picture, 0..1 from bottom left
        public string[] Needs = Array.Empty<string>();
        public string Either;               // upgrades sharing this key are an either/or choice (free to swap)
        public bool ChangesVerb;            // one of the (at least 12) that change how you play
        public bool Leader;                 // can be set to "lead tonight" (limited slots, free to change)
    }

    public sealed class ActDef
    {
        public ActId Id; public string Name, Subtitle, Goal, GoalHint, Opening; public float Width = 160, Height = 46; public float EveningSeconds = 180;
    }

    /// Everything saved. Plain fields only: System.Text.Json is not available everywhere, so Save.cs writes and reads this by hand.
    public sealed class GameState
    {
        public int Version = 1;
        public double Flock = 1;             // the number. Whole birds. 1..10000
        public double FlockEver = 1;         // best ever
        public double Seed, Murmur, North;
        public double SeedEver, MurmurEver;
        public ActId Act = ActId.Marsh;      // where we fly next or now
        public int ActsOpen = 1;             // number of acts open
        public bool[] GoalsDone = new bool[5];
        public float[] GoalProgress = new float[5];
        public Dictionary<string, int> Owned = new Dictionary<string, int>();
        public List<string> Leaders = new List<string>();     // upgrade ids that lead tonight
        public int Migrations; public string HomeLeader = "";  // who led home last migration
        public int Evenings; public double PlaySeconds; public int FalconDances, Threads, LampsOut;
        public List<Echo> Echoes = new List<Echo>();
        public bool EndingSeen, Endless;
        public long LastSeenUnix;            // set by the view when saving
        public ulong Rng = 88172645463325252UL;
        public Dictionary<string, int> Flags = new Dictionary<string, int>();   // lines seen, tutorials done
    }

    /// A flight you flew, that now flies itself. Path: x,y pairs sampled every 0.5 s, quantised to 0.1.
    public sealed class Echo { public ActId Act; public double Seed, Murmur, Birds; public float Seconds; public List<short> Path = new List<short>(); }
}
