using System;
using System.Collections.Generic;
namespace Starlings.Core
{
    /// The tree. 58 roosts, 13 kinds of bird. Ids, names and places are final; costs are tuned by tests/bot.
    /// "Leader" roosts only do their trick while they lead tonight (slots are limited, swapping is free). Everything else always works.
    public static partial class Content
    {
        public static readonly List<UpgradeDef> Upgrades = new List<UpgradeDef>(64);
        static readonly Dictionary<string, UpgradeDef> byId = new Dictionary<string, UpgradeDef>(64);
        public static UpgradeDef Find(string id) => id != null && byId.TryGetValue(id, out var u) ? u : null;

        const Currency Seed = Currency.Seed, Murmur = Currency.Murmur, North = Currency.North;
        static UpgradeDef U(string id, string name, BirdKind bird, ActId act, Currency pay, double cost, float x, float y, string needs, string effect, string blurb,
            int max = 1, double growth = 1, bool verb = false, bool leader = false, string either = null)
        {
            var u = new UpgradeDef
            {
                Id = id, Name = name, Bird = bird, Act = act, Pay = pay, Cost = act == ActId.Marsh || pay == Currency.North || cost < 200 ? cost : Math.Round(cost * 1.6 / 10) * 10, TreeX = x, TreeY = y, Effect = effect, Blurb = blurb, Max = max, CostGrowth = growth,
                ChangesVerb = verb, Leader = leader, Either = either, Needs = string.IsNullOrEmpty(needs) ? Array.Empty<string>() : needs.Split(',')
            };
            Upgrades.Add(u); byId[id] = u; return u;
        }

        static Content()
        {
            const ActId M = ActId.Marsh, T = ActId.Town, C = ActId.Coast, Y = ActId.City, X = ActId.Crossing;
            const BirdKind St = BirdKind.Starling;

            // ---- Starlings: up the trunk ------------------------------------------------------------------------
            U("starling.1", "Room for One More", St, M, Seed, 30, 0.500f, 0.300f, "", "Stragglers join from much further away.", "You shuffle along. It is not a big branch. It turns out it does not need to be.", 3, 6);
            U("starling.2", "Beaks Open", St, M, Seed, 60, 0.455f, 0.385f, "starling.1", "Food goes down half as fast again, and there is more in every mouthful.", "The trick is to fly through dinner.", 3, 6);
            U("starling.3", "Word Gets Round", St, M, Seed, 240, 0.545f, 0.430f, "starling.1", "Stragglers come in bigger groups: seven where there were five.", "Nobody announces it. By Thursday everybody knows.", 3, 9);
            U("starling.4", "A Second Perch", St, M, Murmur, 60, 0.500f, 0.510f, "starling.2", "One more roost can lead each evening.", "There is always one who thinks he is in charge. Now there are two.");
            U("starling.5", "Long Light", St, T, Seed, 5200, 0.455f, 0.590f, "starling.4", "Evenings last 15 seconds longer.", "The sun is in no hurry. It has seen the sea and it is not looking forward to it.", 2, 6);
            U("starling.6", "Shoulder to Shoulder", St, T, Murmur, 1900, 0.545f, 0.640f, "starling.4", "The flock flies closer. Black waves run twice as fast and pay half as much again.", "Seven neighbours. That is all any of you is watching.", 1, 1, true);
            U("starling.7", "A Third Perch", St, C, Murmur, 3600, 0.500f, 0.715f, "starling.6", "One more roost can lead each evening.", "A committee. God help us.");
            U("starling.8", "Mimics", St, C, Murmur, 5200, 0.455f, 0.790f, "starling.7", "You do an impression of the falcon. He comes back twice as soon.", "You can do a car alarm, a curlew, and next door's kettle. He is flattered.");
            U("starling.9", "The Crown", St, Y, Murmur, 22000, 0.500f, 0.860f, "starling.7", "One more roost can lead each evening.", "From up here you can see the whole bay, and everyone you know.");

            U("starling.10", "Room on Every Branch", St, X, Seed, 9000000, 0.500f, 0.945f, "starling.9", "Each evening, 30 more birds are already waiting for you at the tree.", "Shuffle along. No, further. There you are.", 8, 1.6);

            // ---- Swallows: low left -----------------------------------------------------------------------------
            U("swallow.1", "Swallows", BirdKind.Swallow, M, Seed, 300, 0.370f, 0.335f, "starling.1", "Lead: a long flight pulls the flock into a ribbon, and the ribbon holds.", "They should have left in September. They heard there was something on.", 1, 1, true, true);
            U("swallow.2", "Through the Boathouse", BirdKind.Swallow, M, Seed, 950, 0.275f, 0.365f, "swallow.1", "Threading a gap pays double, and the rush out the other side lasts longer.", "In one window, out the other, forty times a day, for a mouthful of mud.");
            U("swallow.3", "One After Another", BirdKind.Swallow, T, Seed, 9500, 0.175f, 0.345f, "swallow.2", "Either: thread a second gap soon after the first and it pays half as much again. Then again.", "Do not stop to admire it.", 1, 1, true, false, "swallow");
            U("swallow.4", "Under the Eaves", BirdKind.Swallow, T, Seed, 9500, 0.165f, 0.420f, "swallow.2", "Or: every gap you thread shakes out birds who were asleep in it.", "They were going to get up anyway.", 1, 1, true, false, "swallow");

            // ---- Lapwings: low right ----------------------------------------------------------------------------
            U("lapwing.1", "Lapwings", BirdKind.Lapwing, M, Seed, 520, 0.630f, 0.340f, "starling.2", "Lead: circle anywhere, tightly, and warm air rises under you.", "They fall over in mid-air on purpose. It is called display. It is mostly falling over.", 1, 1, true, true);
            U("lapwing.2", "Peewit", BirdKind.Lapwing, M, Seed, 1500, 0.725f, 0.365f, "lapwing.1", "Warm air lifts for longer, and carries twice the food.", "It is the only thing they say. They say it with great feeling.");
            U("lapwing.3", "The Tumble", BirdKind.Lapwing, T, Seed, 8000, 0.825f, 0.345f, "lapwing.2", "Dive low and pull up: midges burst out of whatever you nearly hit.", "Aim at the ground. Change your mind.", 1, 1, true);
            U("lapwing.4", "Plough Weather", BirdKind.Lapwing, C, Seed, 420000, 0.905f, 0.385f, "lapwing.3", "Warm air lifts you among three groups of stragglers, not one.", "They follow the plough. You follow them. The plough has no idea.");

            // ---- Goldfinches: middle right ----------------------------------------------------------------------
            U("goldfinch.1", "Goldfinches", BirdKind.Goldfinch, M, Murmur, 110, 0.620f, 0.470f, "starling.4", "Lead: every shape you make shakes loose a glitter of seed.", "The collective noun is a charm. They know.", 1, 1, true, true);
            U("goldfinch.2", "Thistle Money", BirdKind.Goldfinch, T, Seed, 5600, 0.715f, 0.490f, "goldfinch.1", "Thistledown, and anything that glitters, pays two and a half times as much.", "It grows on trees. Well. Near trees.");
            U("goldfinch.3", "Quick Change", BirdKind.Goldfinch, T, Murmur, 2600, 0.810f, 0.470f, "goldfinch.1", "Make a different shape within five seconds and it pays double. Then triple. Keep going.", "Ball, ribbon, ball. Somebody on the pier has put down his chips.", 1, 1, true);
            U("goldfinch.4", "Teasel Combs", BirdKind.Goldfinch, C, Seed, 250000, 0.900f, 0.500f, "goldfinch.2", "There is always more food in the air, and most of it is thistledown.", "Good hair, all of them.");

            // ---- Waxwings: middle left --------------------------------------------------------------------------
            U("waxwing.1", "Waxwings", BirdKind.Waxwing, T, Seed, 6000, 0.380f, 0.465f, "starling.3", "Lead: you leave a trail of berries, and stragglers follow it.", "In from Norway for the car park rowans. They have reviewed several car parks.", 1, 1, true, true);
            U("waxwing.2", "Rowan Street", BirdKind.Waxwing, T, Seed, 15000, 0.285f, 0.490f, "waxwing.1", "Every berry bush is out, every evening, and berries pay double.", "Planted by the council in 1986. Its one good year.");
            U("waxwing.3", "Pass It Along", BirdKind.Waxwing, C, Seed, 210000, 0.185f, 0.495f, "waxwing.2", "Either: fly back over your own trail and eat it.", "One berry goes down the whole row and comes back. Then somebody eats it.", 1, 1, true, false, "waxwing");
            U("waxwing.4", "Slightly Drunk", BirdKind.Waxwing, C, Seed, 210000, 0.095f, 0.450f, "waxwing.2", "Or: the trail smells wonderful. Whole flocks follow it home.", "The haws have been fermenting since Sunday. Nobody is flying straight. Everybody is friends.", 1, 1, true, false, "waxwing");

            // ---- Swifts: upper left -----------------------------------------------------------------------------
            U("swift.1", "Swifts", BirdKind.Swift, T, Seed, 8600, 0.385f, 0.590f, "starling.3", "Lead: a flick is a dash. The whole flock cracks like a whip.", "One of these has not landed since a year last May.", 1, 1, true, true);
            U("swift.2", "Asleep on the Wing", BirdKind.Swift, T, Seed, 21000, 0.290f, 0.615f, "swift.1", "Flying fast no longer spills your dinner. Food taken at speed pays double.", "Half the brain at a time. You have met people like that.");
            U("swift.3", "Screaming Party", BirdKind.Swift, C, Murmur, 2600, 0.190f, 0.600f, "swift.2", "Either: a dash drags every straggler it passes along behind it.", "Round the church, round the church, round the church.", 1, 1, true, false, "swift");
            U("swift.4", "Gone Already", BirdKind.Swift, C, Murmur, 2600, 0.100f, 0.560f, "swift.2", "Or: dash as he drops, and it is always a perfect miss.", "He arrives exactly where you were. He has excellent manners about it.", 1, 1, true, false, "swift");

            // ---- Jackdaws: upper right --------------------------------------------------------------------------
            U("jackdaw.1", "Jackdaws", BirdKind.Jackdaw, T, Seed, 12500, 0.615f, 0.590f, "starling.5", "Lead: you steal light. Lamps go down twice as fast, and what you take is seed.", "It was just lying there. In a lamp.", 1, 1, true, true);
            U("jackdaw.2", "A Dark Sill", BirdKind.Jackdaw, T, Murmur, 3400, 0.710f, 0.610f, "jackdaw.1", "Every light you put out wakes the birds behind it.", "They have been trying to sleep in that sign since it was a shoe shop.", 1, 1, true);
            U("jackdaw.3", "Chimney Pots", BirdKind.Jackdaw, C, Seed, 360000, 0.805f, 0.590f, "jackdaw.1", "Warm air rises twice as often, everywhere.", "Somebody down there is burning a chair.");
            U("jackdaw.4", "A Ring, a Key, a Bottle Top", BirdKind.Jackdaw, Y, Seed, 9000000, 0.895f, 0.615f, "jackdaw.2", "Rare things come by three times as often.", "They would like it known that the ring was found.");

            // ---- The owl: the hollow in the trunk ---------------------------------------------------------------
            U("owl.1", "The Owl", BirdKind.Owl, T, Murmur, 1500, 0.415f, 0.245f, "starling.4", "Lead: he does not join in. Whatever you do slowly counts twice.", "He was here first. He has made that clear.", 1, 1, true, true);
            U("owl.2", "The Look", BirdKind.Owl, T, Murmur, 3000, 0.320f, 0.225f, "owl.1", "The falcon hangs a little longer before he drops, and stays for two more.", "The owl looked at him. That was all. He has slowed right down.");
            U("owl.3", "Night Shift", BirdKind.Owl, C, Murmur, 3800, 0.225f, 0.250f, "owl.1", "Your echoes bring home twice as much.", "Somebody has to be awake. He has never said it was a burden. He has implied it.");
            U("owl.4", "Head Right Round", BirdKind.Owl, Y, Murmur, 17000, 0.130f, 0.255f, "owl.3", "Every echo that lands brings stragglers with it.", "He saw them coming. They were behind him at the time.", 1, 1, true);

            // ---- Dunlin: high left ------------------------------------------------------------------------------
            U("dunlin.1", "Dunlin", BirdKind.Dunlin, C, Seed, 85000, 0.395f, 0.705f, "starling.6", "Lead: a sheet sweeps twice as wide, and flashes white when it turns.", "Brown, brown, brown, brown, white. Nobody gives the order.", 1, 1, true, true);
            U("dunlin.2", "All Turn at Once", BirdKind.Dunlin, C, Murmur, 4200, 0.305f, 0.735f, "dunlin.1", "Turn sharply and a small black wave goes through the flock. No falcon needed.", "It takes a seventieth of a second to reach the back. The back is not impressed.", 1, 1, true);
            U("dunlin.3", "Tide Table", BirdKind.Dunlin, C, Seed, 600000, 0.210f, 0.720f, "dunlin.1", "Food taken low down pays three times as much.", "Low water 18:42. They do not need the booklet.");
            U("dunlin.4", "Wall of Birds", BirdKind.Dunlin, C, Murmur, 5800, 0.120f, 0.680f, "dunlin.2", "The storm gives way half as quickly again, and the wind at sea loses some of its nerve.", "The forecast has been in touch. It would like to apologise.");

            // ---- Gulls: high right ------------------------------------------------------------------------------
            U("gull.1", "Gulls", BirdKind.Gull, C, Seed, 115000, 0.605f, 0.705f, "starling.5", "Lead: you ride the wind. Gusts carry the flock, and every ride pays.", "Nobody invited them. They have brought a chip.", 1, 1, true, true);
            U("gull.2", "Chips", BirdKind.Gull, C, Seed, 480000, 0.700f, 0.730f, "gull.1", "All food pays half as much again.", "Salt, vinegar, some paper.", 2, 5);
            U("gull.3", "Hang There", BirdKind.Gull, Y, Murmur, 12000, 0.800f, 0.715f, "gull.1", "Either: hold still in a gust, and the wind brings birds to you.", "All that weather, and he has not moved a feather. He is looking at your chips.", 1, 1, true, false, "gull");
            U("gull.4", "Go With It", BirdKind.Gull, Y, Murmur, 12000, 0.890f, 0.735f, "gull.1", "Or: a gust feeds you all the way along.", "It is only bad weather if you had plans.", 1, 1, true, false, "gull");

            // ---- Geese: top left --------------------------------------------------------------------------------
            U("goose.1", "Geese", BirdKind.Goose, Y, Seed, 2400000, 0.405f, 0.830f, "starling.7", "Lead: the geese take the front. No wind slows you, and other flocks fall in behind.", "They discuss the route the entire way.", 1, 1, true, true);
            U("goose.2", "Taking Turns", BirdKind.Goose, Y, Seed, 8500000, 0.310f, 0.860f, "goose.1", "Other flocks turn up twice as often.", "Whoever is at the front is tired. Whoever is at the back has opinions.");
            U("goose.3", "Knows a Ship", BirdKind.Goose, X, Seed, 52000000, 0.215f, 0.840f, "goose.2", "Rests on ships are quicker, and everyone aboard joins you. Again, every night you pass.", "The cook on the night ferry leaves a tray out. He has never said why.");

            // ---- The rose starling and the white one: top right --------------------------------------------------
            U("rose.1", "The Rose Starling", BirdKind.Rose, Y, Seed, 3400000, 0.600f, 0.825f, "starling.7", "Lead: a bloom calls in every straggler you can see.", "Blown in from the steppe, two thousand miles off course. Dressed for it.", 1, 1, true, true);
            U("rose.2", "Lost, Actually", BirdKind.Rose, Y, Seed, 12000000, 0.695f, 0.850f, "rose.1", "Other flocks join whatever shape you are in.", "Asked for directions. Stayed for the winter.");
            U("white.1", "The White One", BirdKind.White, Y, Murmur, 30000, 0.595f, 0.920f, "starling.9", "Lead: a perfect wave reaches the lights. Lamps near it go down, and stars near it come up.", "One in ten thousand. Somebody has to be.", 1, 1, true, true);
            U("white.2", "Someone to Follow", BirdKind.White, X, Murmur, 130000, 0.700f, 0.940f, "white.1", "A perfect wave can be seen for miles. Birds come to find out what it was.", "You only have to be easy to see.", 1, 1, true);

            // ---- North: the roots. Kept for good ----------------------------------------------------------------
            U("north.1", "A Ring on One Leg", BirdKind.Goose, M, North, 1, 0.500f, 0.130f, "", "For good: 30 more birds come home with you, now and every spring, and a third more stragglers find you.", "Small, metal, one of ours. Somebody down south wrote the number in a book.", 3, 2);
            U("north.2", "The Good Field", BirdKind.Lapwing, M, North, 1, 0.590f, 0.150f, "", "For good: all food is worth double.", "Third left after the Pyrenees. You could find it asleep. You have.", 3, 2);
            U("north.3", "The Usual Perch", BirdKind.Swallow, M, North, 2, 0.410f, 0.150f, "north.1", "For good: one more roost can lead, from the first evening.", "Four thousand miles, and it is the same nail in the same beam.");
            U("north.4", "Old Songs", BirdKind.Owl, M, North, 2, 0.685f, 0.125f, "north.2", "For good: everything that pays Murmur pays double.", "He was hatched in June and he knows one from 1974.", 2, 2);
            U("north.5", "They Remember the Way", St, M, North, 2, 0.315f, 0.125f, "north.1", "For good: echoes bring home twice as much.", "The young ones fly it at night, without you, first time. Nobody can explain it. Maud has stopped trying.");
        }
    }
}
