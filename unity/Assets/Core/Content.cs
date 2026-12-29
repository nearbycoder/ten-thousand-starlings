using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    public sealed class HomeLeaderDef { public string Id, Name, Effect, Blurb; public BirdKind Bird; public bool Falcon; }

    public static partial class Content
    {
        public static readonly ActDef[] Acts =
        {
            new ActDef { Id = ActId.Marsh, Name = "The Marsh", Subtitle = "Low water, late October", Width = 170, Height = 46, EveningSeconds = 125,
                Goal = "One perfect black wave", GoalHint = "Gather 120 birds. Then, when he drops, move across his line at the last moment, or ball up.", Opening = "One starling, low water, nothing on." },
            new ActDef { Id = ActId.Town, Name = "Closing Time", Subtitle = "The town, as the shops shut", Width = 190, Height = 46, EveningSeconds = 140,
                Goal = "Out-shine the high street, then follow the last train", GoalHint = "350 birds can out-shine a street lamp. Put out all six in one evening. Then, with 600, thread the viaduct behind the 17:52.", Opening = "Lights, chips, chimneys, and gaps to fly through." },
            new ActDef { Id = ActId.Coast, Name = "The Front", Subtitle = "The coast, and what is coming in", Width = 210, Height = 46, EveningSeconds = 150,
                Goal = "Turn the storm", GoalHint = "Meet the front wide and flat, and hold. It gives a little every evening. With 2,200 of you, it turns.", Opening = "Wind now. It can carry you. It would rather you asked." },
            new ActDef { Id = ActId.City, Name = "Ten Thousand Windows", Subtitle = "The city never looks up", Width = 230, Height = 46, EveningSeconds = 160,
                Goal = "Put out the city, one district at a time", GoalHint = "Bloom and circle over the lights. A district that goes dark stays dark.", Opening = "Four hundred thousand people, all indoors." },
            new ActDef { Id = ActId.Crossing, Name = "The Crossing", Subtitle = "All night, over open sea", Width = 900, Height = 46, EveningSeconds = 175,
                Goal = "The far shore", GoalHint = "Light the stars and the wind drops. Rest on the ships. Keep going.", Opening = "There is no tree out here. There is only on." },
        };

        /// How many birds each place can find for you. Past this, stragglers thin out: time to move on.
        public static readonly float[] Capacity = { 190, 900, 3200, 8200, 10800 };
        /// Flock the wonder asks for before its set piece begins (City and Crossing use District and Star tables instead).
        public static readonly int[] GoalFlock = { 120, 600, 2200, 1000, 2000 };
        public static readonly int[] DistrictFlock = { 1000, 2000, 3200, 4600, 6000 };
        public static readonly string[] DistrictNames = { "The Wharf", "The Market", "The Offices", "The Theatre", "The Sign" };
        public static int StarFlock(int i) => 2000 + i * 500;
        public const int LandfallFlock = 9000, TownLampFlock = 350, StormFlock = 900;

        public static readonly HomeLeaderDef[] HomeLeaders =
        {
            new HomeLeaderDef { Id = "goose", Bird = BirdKind.Goose, Name = "The Old Goose", Effect = "Every evening, a skein of stragglers is already waiting for you at the tree.", Blurb = "She has done this forty times. She has notes." },
            new HomeLeaderDef { Id = "owl", Bird = BirdKind.Owl, Name = "The Owl, Who Stayed", Effect = "He never left. Every Marsh roost paid for in seed is still yours.", Blurb = "Somebody had to mind the tree. He would rather you did not thank him." },
            new HomeLeaderDef { Id = "swallow", Bird = BirdKind.Swallow, Name = "The Last Swallow", Effect = "Threading a gap brings birds as well as Murmur.", Blurb = "Late, as ever. She came by way of every barn in France." },
            new HomeLeaderDef { Id = "gull", Bird = BirdKind.Gull, Name = "A Gull, Uninvited", Effect = "Evenings last half a minute longer.", Blurb = "He was going this way anyway. He does not believe in bedtimes." },
            new HomeLeaderDef { Id = "rose", Bird = BirdKind.Rose, Name = "The Rose Starling", Effect = "Every shape you make brings a few birds in to look.", Blurb = "Still lost. Lost with great confidence. You all followed her." },
            new HomeLeaderDef { Id = "jackdaw", Bird = BirdKind.Jackdaw, Name = "A Jackdaw With a Plan", Effect = "Whatever pays Murmur pays seed as well.", Blurb = "The plan is a biscuit factory outside Dieppe." },
            new HomeLeaderDef { Id = "white", Bird = BirdKind.White, Name = "The White One", Effect = "Lamps go out and stars light twice as quickly.", Blurb = "You could see her the whole way. That was the whole trick." },
            new HomeLeaderDef { Id = "swift", Bird = BirdKind.Swift, Name = "A Swift, Asleep", Effect = "The whole flock is a quarter faster, and wind cannot hold it.", Blurb = "Led all four thousand miles with his eyes shut." },
            new HomeLeaderDef { Id = "falcon", Bird = BirdKind.Starling, Falcon = true, Name = "The Falcon. Yes, Him", Effect = "He is there from the first minute, and even a clumsy miss counts as a close one.", Blurb = "He says he was chasing you. Four thousand miles is a long way to miss." },
        };
        public static readonly string[][] LeaderOffers = { new[] { "goose", "owl", "swallow" }, new[] { "gull", "rose", "jackdaw" }, new[] { "white", "swift", "falcon" } };
        public static HomeLeaderDef FindLeader(string id) { foreach (var l in HomeLeaders) if (l.Id == id) return l; return null; }

        public static readonly int[] Milestones = { 5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 7500, 10000 };
    }
}
