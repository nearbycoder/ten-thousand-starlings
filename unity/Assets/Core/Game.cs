using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    /// The whole game's rules. No Unity. The view calls Tick every frame and drains Events. STUB: owned by the rules agent. Keep these signatures.
    public sealed partial class Game
    {
        public GameState S { get; private set; } = new GameState();
        public FlockSim Flock { get; private set; }
        public List<Thing> Things { get; } = new List<Thing>();
        public List<GameEvent> Events { get; } = new List<GameEvent>();     // the Director drains and clears this after every Tick
        public Phase Phase { get; private set; } = Phase.Title;

        /// Birds drawn and simulated never exceed this (quality tier: 10000, 6000, 3000, 1200). The number itself is not affected.
        public int VisibleCap = 10000;

        // The evening
        public float EveningT { get; private set; }          // seconds since this evening began
        public float Dusk01 { get; private set; }            // 0 golden hour .. 1 full night: drives all the light
        public float Goal01 { get; private set; }            // progress of the act's wonder
        public double EveningSeed { get; private set; }      // gained this evening
        public double EveningMurmur { get; private set; }
        public double EveningBirds { get; private set; }
        public float Tension { get; private set; }           // 0 calm .. 1 falcon stooping or storm: music and light follow it
        public ActDef Act => Content.Acts[(int)S.Act];

        public Game(ulong seed = 1) { Flock = new FlockSim(seed); }
        public void Tick(float dt, in LeadInput lead) { }

        // Flow. Each is safe to call at any time and does nothing when it does not apply.
        public void StartEvening(ActId act) { }
        public void EndEveningEarly() { }                    // the player may always go home
        public void FinishSettling() { }                     // skip the landing
        public bool CanMigrate => false;
        public string[] MigrationLeaders => Array.Empty<string>();   // upgrade ids or leader ids offered
        public double NorthsIfMigrate => 0;
        public void Migrate(string leaderId) { }
        public bool CanStartEnding => false;
        public void StartEnding() { }
        public void StartEndless() { }

        // The tree
        public int Level(string id) => S.Owned.TryGetValue(id, out var n) ? n : 0;
        public bool Visible(UpgradeDef u) => false;          // shown on the tree (maybe not affordable)
        public bool Unlocked(UpgradeDef u) => false;         // its Needs are met
        public double CostOf(UpgradeDef u) => u.Cost;
        public bool CanBuy(UpgradeDef u) => false;
        public bool Buy(string id) => false;
        public void Refund(string id) { }                    // free, full
        public int LeaderSlots => 1;
        public bool IsLeading(string id) => S.Leaders.Contains(id);
        public bool SetLeading(string id, bool on) => false;
        public double RatePerMinute(Currency c) => 0;        // what the echoes bring in

        // Saving
        public string Save() => "";
        /// Never throws. Returns false and leaves a fresh game when the text is damaged beyond repair.
        public bool Load(string text) => false;
        /// Time away, credited in full up to the cap. Adds an AwayReturn event.
        public void CreditAway(double seconds) { }

        // For tests, captures and the trailer
        public void DebugSet(ActId act, double flock, float dusk01, Phase phase) { }
    }

    public static partial class Content
    {
        public static readonly ActDef[] Acts =
        {
            new ActDef { Id = ActId.Marsh, Name = "The Marsh", Subtitle = "Low water, late October", Width = 170 },
            new ActDef { Id = ActId.Town, Name = "Closing Time", Subtitle = "The town, as the shops shut", Width = 190 },
            new ActDef { Id = ActId.Coast, Name = "The Front", Subtitle = "The coast, and what is coming in", Width = 210 },
            new ActDef { Id = ActId.City, Name = "Ten Thousand Windows", Subtitle = "The city never looks up", Width = 230 },
            new ActDef { Id = ActId.Crossing, Name = "The Crossing", Subtitle = "All night, over open sea", Width = 900 },
        };
    }
}
