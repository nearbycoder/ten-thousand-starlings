using System.Collections.Generic;
namespace Starlings.Core
{
    public enum When { EveningStart, Dusk, Join, Feed, FalconSeen, FalconWindup, FalconMiss, FalconPerfect, FalconClumsy, Thread, Thermal, Shape, Lamp, Gust, Storm, Rival, Bell, Star, Ship, Glimmer, Echo, Bought, BoughtBird, Home, Idle,
        GoalStep, GoalDone, ActOpened, District, MigrationOffer, MigrationSouth, MigrationHome, Ending, EndingLanded, Leg, After }

    public sealed class LineDef { public When When; public int Act; public int Arg; public bool Maud; public string Text, Key; }

    /// All the writing that appears in the sky. Each line is shown once. Event Line: Text, A = 1 when it is Maud's notebook, 0 when it is said to you.
    public static partial class Content
    {
        public static readonly LineDef[] Lines = MakeLines();
        /// Captions of Content.Milestones, same order.
        public static readonly string[] MilestoneText =
        {
            "Five. You could call it a flock, if you were being kind.",
            "10. Wrote it down twice, because I liked it.",
            "25. The reeds have started to lean in.",
            "50. More than last winter. More than the winter before.",
            "100. Started a new page.",
            "250. They make a sound now, like a page being turned.",
            "500. A man asked what I was looking at. I pointed. He stayed.",
            "1,000. Used the comma. I have not needed the comma since 1998.",
            "2,500. When they turn, the street goes dark, then light.",
            "5,000, give or take. I do not like give or take. Counted again. 5,000.",
            "7,500. They have weather of their own.",
            "10,000.",
        };

        static LineDef[] MakeLines()
        {
            var l = new List<LineDef>(128);
            const int M = 0, T = 1, C = 2, Y = 3, X = 4, Any = -1;
            void Q(When w, int act, int arg, string t) => l.Add(new LineDef { When = w, Act = act, Arg = arg, Text = t, Key = "l" + Hash(t) });
            void N(When w, int act, int arg, string t) => l.Add(new LineDef { When = w, Act = act, Arg = arg, Maud = true, Text = t, Key = "l" + Hash(t) });

            // The Marsh
            N(When.EveningStart, M, 0, "17:12. Pier end. One.");
            N(When.EveningStart, M, 1, "17:10. Cold. They came back. I had not expected them to come back.");
            N(When.EveningStart, M, 2, "Same bench, same flask. A second biscuit, in case.");
            N(When.EveningStart, M, 3, "I have counted off this pier since 1971. It used to take two of us.");
            N(When.EveningStart, M, 4, "1974: forty thousand. I was twenty. I thought that was normal.");
            N(When.EveningStart, M, 6, "The other handwriting in here is Len's. He did the tens. I did the book.");
            N(When.EveningStart, M, 8, "They cut the reeds today. They came anyway, and sat on the man's tractor.");
            N(When.EveningStart, M, 10, "Bought a new pencil. It seemed the right thing to do.");
            N(When.EveningStart, M, 13, "Len said the trick was to count the gaps and take them away. It was not a trick. He was just quick.");
            Q(When.Join, Any, 2, "Two. That is already a conversation.");
            Q(When.Feed, Any, 1, "Midges. You do not chase them. You just happen to be there with your mouth open.");
            Q(When.Dusk, M, 0, "The sun goes down behind the gasworks without making a thing of it.");
            Q(When.Dusk, M, 1, "The water has kept a copy of you. It is upside down, but it is trying.");
            Q(When.FalconSeen, Any, 0, "There is a falcon on the mast. He has seen you. He is mostly here for the exercise.");
            Q(When.FalconWindup, Any, 0, "He has stopped moving. That is the bit before.");
            Q(When.FalconMiss, Any, 1, "Missed. He always misses. He would rather you did not dwell on it.");
            Q(When.FalconMiss, Any, 4, "He is at his best about a foot to the left of you.");
            N(When.FalconMiss, Any, 9, "Peregrine again. Nought for nine. I do not think he minds.");
            Q(When.FalconMiss, Any, 16, "He weighs the same as a bag of sugar. He is doing two hundred miles an hour. He has missed.");
            Q(When.FalconMiss, Any, 28, "If he ever caught one of you he would not know where to put it.");
            N(When.FalconMiss, Any, 45, "Four winters I have watched him. He is not hungry. I think he just likes the company.");
            Q(When.FalconMiss, Any, 70, "He went through the middle of you like a question.");
            N(When.FalconMiss, Any, 110, "He has got better at missing. It is closer every time.");
            Q(When.FalconPerfect, Any, 0, "There. The whole sky went dark and then light. That was you.");
            N(When.FalconPerfect, Any, 0, "There is no column in the book for that. I have put a tick.");
            Q(When.FalconClumsy, Any, 0, "Untidy. No harm done. He has seen worse, and said so.");
            Q(When.Thread, M, 0, "Through the gap, all of you. Nobody asked you to. That is why it is good.");
            Q(When.Thermal, Any, 0, "Warm air. Somebody has left the afternoon on.");
            Q(When.Shape, Any, 1, "Hold close. Seven neighbours each. That is all it takes.");
            Q(When.Shape, Any, 2, "From the pier you look like handwriting.");
            Q(When.Shape, Any, 3, "Wide and flat, like a cloth being shaken out.");
            Q(When.Shape, Any, 4, "Round and round. From below it looks like thinking.");
            Q(When.Shape, Any, 5, "That opened like a door.");
            N(When.GoalStep, M, 0, "120. That is enough for him to take seriously.");
            N(When.GoalDone, M, 0, "They did it tonight. The dark thing, all the way through. I forgot to count.");
            Q(When.ActOpened, T, 0, "There are lights over there. Somebody must be having a nicer evening.");

            // Town
            N(When.EveningStart, T, 0, "Bench outside the chip shop. They came over the roofs at ten past five. Only a dog looked up.");
            Q(When.EveningStart, T, 1, "The bakery has one loaf left. It is not optimistic.");
            N(When.EveningStart, T, 2, "Boy from the chip shop asked if it was the same ones every night. I said yes. I have no idea.");
            N(When.EveningStart, T, 4, "Len did the tens until 2009. Then I did the tens and the book.");
            N(When.EveningStart, T, 6, "The boy has started leaving the big light off. He says it is to save money.");
            N(When.EveningStart, T, 8, "The dog from the first night looked up again. This time he nudged somebody.");
            N(When.EveningStart, T, 10, "A man from the council asked if I could ask them to stop. I said I would mention it.");
            N(When.EveningStart, T, 13, "Chips on the house. He would not say why. He was looking up when he said it.");
            Q(When.Dusk, T, 0, "The street lamps come on one at a time, like people being asked to volunteer.");
            Q(When.Lamp, T, 0, "The lamp believes it is winning. Crowd it.");
            Q(When.Lamp, T, 4, "People have stopped on the pavement. One of them has put his shopping down.");
            Q(When.Thread, T, 0, "Under the bridge and out the other side. A man on a narrow boat says one word.");
            Q(When.GoalStep, T, 0, "That is enough of you to be darker than a street lamp is bright. Try the high street.");
            Q(When.GoalStep, T, 1, "The 17:52 is late. It is always late. Get behind it.");
            N(When.GoalDone, T, 0, "The whole high street, out. Then the train, then them, through every arch. I stood up. I do not stand up.");
            Q(When.ActOpened, C, 0, "You can smell the sea from the last arch. It has something on its mind.");

            // Coast
            N(When.EveningStart, C, 0, "Sea wall. Yellow coat. The harbour man says I should go in. I have said I will.");
            Q(When.EveningStart, C, 1, "The shipping forecast says: imminent. It says it quite calmly.");
            N(When.EveningStart, C, 2, "1987 took the roof off the cafe. They went round it like water round a stone.");
            N(When.EveningStart, C, 4, "It is Len's coat, if anybody asks. It has a pocket for a flask, and one for a smaller flask.");
            N(When.EveningStart, C, 6, "The harbour man has brought a chair. He says it is for the harbour.");
            N(When.EveningStart, C, 8, "Force nine. Two other people on the wall. We nodded, as you would in church.");
            N(When.EveningStart, C, 10, "The smaller flask is empty. It was that sort of forecast.");
            N(When.EveningStart, C, 13, "Len was a gull man, if he was honest. He would have come round.");
            Q(When.Dusk, C, 0, "There is one strip of yellow left under the cloud, as if somebody forgot to shut it.");
            Q(When.Gust, Any, 0, "Do not fight it. Lean on it.");
            Q(When.Thread, C, 0, "The sea took nine thousand years to make that hole. You were through it in four seconds.");
            Q(When.Storm, C, 0, "That is not a cloud. That is the front. Stand in its way, all of you, side by side.");
            Q(When.Storm, C, 1, "It has noticed you. It has slowed down to look.");
            Q(When.Storm, C, 2, "It leans. You lean back.");
            Q(When.Storm, C, 3, "It gave a little. It would like you to know that it did not have to.");
            N(When.GoalDone, C, 0, "It turned. I watched it turn. The radio will say it was a change in pressure.");
            Q(When.ActOpened, Y, 0, "Past the headland the sky is the wrong colour. That is four hundred thousand people leaving a light on.");

            // City
            N(When.EveningStart, Y, 0, "Hotel roof. The porter let me up. He asked what for, and then he stayed.");
            Q(When.EveningStart, Y, 1, "Nobody here has looked up since they put a clock on the bank.");
            N(When.EveningStart, Y, 2, "They sell a postcard of this skyline. There is not one bird on it.");
            N(When.EveningStart, Y, 4, "Told a woman in the lift that they were coming. She held the door.");
            N(When.EveningStart, Y, 6, "Forty people on the roof tonight. I have had to say please do not lean on that.");
            N(When.EveningStart, Y, 8, "The porter has started a book of his own. His handwriting is worse than Len's.");
            N(When.EveningStart, Y, 10, "A child asked if I was in charge of them. I said nobody was. She liked that.");
            N(When.EveningStart, Y, 13, "The woman from the lift has the place next to mine now. We do not talk. It is very nice.");
            Q(When.Dusk, Y, 0, "Every window is somebody not looking out of it. So far.");
            Q(When.Thread, Y, 0, "Under the bridge, against the traffic. A bus stops for you. It was not a stop.");
            Q(When.Lamp, Y, 0, "You cannot put out a city. You can be better than what is on.");
            Q(When.District, Y, 0, "The wharf goes first. A night watchman finds the switch, and then a chair.");
            Q(When.District, Y, 1, "The market. They turn it off stall by stall, so the children can see.");
            Q(When.District, Y, 2, "The offices. Nineteen floors, all standing at the glass in the dark, about to go home.");
            Q(When.District, Y, 3, "The theatre comes out for the interval and does not go back in.");
            Q(When.District, Y, 4, "The big sign is last. It takes a man with a ladder and a key. It said SALE.");
            N(When.GoalDone, Y, 0, "Stars, over the city. They were there the whole time. It only had to be asked.");
            Q(When.ActOpened, X, 0, "After the last light there is only water. You have done it before, all of you. Before you were you.");
            Q(When.Rival, Any, 0, "Another flock. Do what they are doing, and they will forget which one they were in.");
            Q(When.Rival, Any, 1, "Nobody joined anybody. There was one flock, and then there was one flock.");

            // Crossing
            N(When.EveningStart, X, 0, "Night ferry, top deck. Notebook, both flasks. The rail is wet and I do not care.");
            N(When.EveningStart, X, 1, "A deckhand asked what I do. I said I count. He asked what, and I could not think how to put it.");
            N(When.EveningStart, X, 3, "Len always said they went somewhere better. I said it was Algeria.");
            N(When.EveningStart, X, 5, "I have run out of columns. I am writing across the lines.");
            N(When.EveningStart, X, 7, "The captain has altered course by two degrees. He says it is the weather.");
            N(When.EveningStart, X, 9, "Counted the passengers instead. Two hundred and six. All of them on deck.");
            N(When.EveningStart, X, 12, "I keep looking round for the pier.");
            Q(When.Dusk, X, 0, "The sea and the sky have stopped pretending to be two things.");
            Q(When.Thread, X, 0, "Through, and out. Behind you it closes over, as if nobody had been.");
            Q(When.Leg, X, 0, "The wind is in your face. Light the stars, and it loses interest.");
            Q(When.Star, X, 0, "That one is Vega. It has been waiting for somebody to use it.");
            Q(When.Star, X, 5, "The one that does not move is Polaris. It is very proud of that.");
            Q(When.Star, X, 11, "You are steering by lights that went out before there were birds. They still work.");
            Q(When.Ship, X, 0, "The Margaret Ann, cod, six crew. They turn the deck radio down.");
            Q(When.Ship, X, 1, "Eleven hundred containers and one man awake. He puts the kettle on and counts you wrong.");
            Q(When.Ship, X, 2, "The night ferry. Somebody in a yellow coat is standing very still.");
            Q(When.Ship, X, 3, "A lightship, nobody aboard. It has kept the light on anyway. So have you.");
            Q(When.Ship, X, 4, "A pilot boat, out to meet somebody. It meets you.");
            Q(When.Leg, X, 5, "He is here, a whole night from his mast. He is not hunting. He is just going the same way.");
            Q(When.Leg, X, 6, "There is a line of pink where there was no line.");
            Q(When.Leg, X, 7, "He goes through the middle of you once more. For old times' sake.");
            Q(When.Leg, X, 8, "Land. But not all of you yet. Go back for the others.");
            N(When.GoalDone, X, 0, "They were waiting on the shingle. All the ones I had missed. They went up like a breath.");

            // Small things
            Q(When.Bell, Any, 0, "The bell rings itself. That is what they will say in the morning.");
            Q(When.Glimmer, Any, 0, "One white starling. Nobody makes a fuss. Everybody flies a little nearer.");
            Q(When.Glimmer, Any, 1, "A pink one. She says she was on her way to Bulgaria.");
            Q(When.Glimmer, Any, 2, "A kite, with nobody on the end. It would like to come too.");
            Q(When.Glimmer, Any, 3, "A birthday balloon. Somewhere, somebody is being very brave about it.");
            Q(When.Echo, Any, 0, "Look, over there: last night's flight, doing itself again. Let it. It brings things home.");
            Q(When.Bought, Any, 0, "One more on the branch. It dips, and holds.");
            Q(When.BoughtBird, Any, (int)BirdKind.Owl, "The owl has moved in. He would like it noted that he was already here.");
            Q(When.BoughtBird, Any, (int)BirdKind.Goose, "The geese have arrived, and are explaining how.");
            Q(When.BoughtBird, Any, (int)BirdKind.White, "She lands at the very top. The branch does not even move.");
            Q(When.Home, Any, 1, "Everyone goes home the same way: all at once, as if the tree had breathed in.");
            Q(When.Home, Any, 4, "There is a lot of talking before anybody sleeps. It is mostly about you.");
            Q(When.Home, Any, 9, "Somebody always lands last. Room is made.");
            N(When.Home, Any, 15, "You can hear the tree from the road now. I stood in the road.");
            Q(When.Home, Any, 26, "Nobody counts you in. You all just know.");
            Q(When.Idle, Any, 0, "You can stop, you know. They will keep themselves busy.");
            Q(When.Idle, Any, 1, "Nobody is leading. It is rather nice.");

            // South and home
            Q(When.MigrationOffer, Any, 0, "The mornings are white now. You know what that means. You have always known.");
            Q(When.MigrationSouth, Any, 0, "South. It takes three weeks, and afterwards nobody can describe it.");
            N(When.MigrationSouth, Any, 1, "0. That is all right. That is what it is meant to say in December.");
            Q(When.MigrationSouth, Any, 2, "South again. The map is in all of you, and not one of you could draw it.");
            N(When.MigrationHome, Any, 0, "March. Heard them before I saw them. I had the wrong glasses on, and I knew anyway.");
            N(When.MigrationHome, Any, 1, "Back again, and early. They know the way now.");
            N(When.MigrationHome, Any, 2, "I have stopped writing 'returned'. I have started writing 'home'.");

            // The last evening
            N(When.Ending, Any, 0, "Tonight I am not going to write anything down.");
            Q(When.EndingLanded, Any, 0, "Maud closes the notebook. Then she just looks.");
            N(When.After, Any, 0, "No notebook tonight. Flask, coat, sky.");
            Q(When.After, Any, 1, "Nobody is counting. You all turned up anyway.");
            N(When.After, Any, 3, "Found the pencil in my pocket. Put it back.");
            return l.ToArray();
        }

        static string Hash(string s) { uint h = 2166136261; foreach (char c in s) { h ^= c; h *= 16777619; } return h.ToString("x8"); }
    }
}
