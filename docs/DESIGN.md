# Ten Thousand Starlings: the rules on one page

**The number is the flock** (`S.Flock`, whole birds, 1 to 10,000). It never falls, except when you choose to go south.

**The verb is to lead.** What the flock does with it depends on its shape:

| Shape | How | What it is for |
| --- | --- | --- |
| Ball | hold Gather | turns the falcon aside, pays most for a near miss |
| Ribbon | a long quick flight | threads gaps: the share of the flock that fits pays Murmur, and you come out faster |
| Sheet | sweep across your own line | sweeps food wide, turns the storm |
| Spiral | circle | charges warm air, which lifts the flock to high seed and stragglers |
| Bloom | a circle that opens | scatters lamps: they go out much faster |

**Two currencies.** Seed is food. Murmur is beauty: falcon dances, gaps, shapes, lamps. **North** is what a migration leaves you with, and it buys the roots of the tree, for good.

**The show** (`G.Show`, 0 to 1) is how good the last minute has been to look at. Every bit of Murmur adds to it and it fades over about 40 seconds. The better the show, the faster stragglers and other flocks turn up to see it: from about half the usual rate for a flock that only drifts, to nearly half as much again for one that dances. This is what makes flying well matter to the number. The first two evenings are always generous.

**Letting go.** If the hand stops (12 s still, or 4 s with no pointer at all) the flock leads itself (`G.Drifting`): slower, resting often, with no great plans, but it does get round to everything in the end. Any movement takes it back at once. So a player who only presses the buttons at the tree still reaches the ending, in roughly twice the time.

**An evening** lasts 40 s the first time, 90 s the second and 125 to 210 s after that. Then the flock pours home, and you stand at the tree: buy roosts, choose who leads (1 slot, up to 5), choose where. Refunds are free and full, and never make money: what the owl minded over a winter (`home.owl`) can be let go and taken back for nothing. Going home early is always allowed and costs nothing, but after an evening of less than 45 s nobody new is waiting at the tree.

**The falcon** (`FalconState`): Away, Circling, Windup (1.6 s, he hangs still and points), Stoop (a straight line at the flock), Pass, Climb. He always misses. Move across his line late, or ball up, and the closeness of the miss becomes a black wave and Murmur. Closer than 0.8 is *perfect*. If you do nothing the flock scatters for a second, and that is all.

**The acts.** Each one changes a rule.

| Act | Opens with about | New rule | Wonder |
| --- | --- | --- | --- |
| Marsh | 1 | stragglers, midges, warm air, the falcon | 120 birds, then one perfect black wave |
| Town | 120 | gaps to thread, lamps to out-shine | 600 birds. Dim the high street at closing time, then follow the last train through the viaduct as one ribbon |
| Coast | 600 | wind carries and pushes; the storm | 2,200 birds. Meet the front as a sheet and hold it until it turns |
| City | 2,200 | lamps stay out: a district once dark is dark for good; other flocks | Five districts, one after another, until there are stars |
| Crossing | 6,000 | no way home but on: headwind until the stars are lit, ships to rest on | 900 units. The last of them come home at landfall and the count is exactly 10,000 |

Each act holds only so many birds (`Content.Capacity`), so stragglers thin out when it is time to move on. Nothing is ever locked behind waiting.

**Migration** is offered after the wonders of Town, Coast and City, and no longer once the far shore is reached. The flock goes south. You keep North, the roots, wonders, open acts and echoes, and you choose one of three to lead them home. Each leader changes a rule for good (`Content.HomeLeaders`).

**Echoes.** The best evening in each act is kept, path and all, and flies itself. It pays a share of what you earned, always, and all the time while you are away, up to 12 hours. A night away never counts as part of an evening, or the next echo would repeat the whole night.

**Ending.** The last evening: 60 seconds, ten thousand birds, no prompts, nothing to collect. The flock draws what you draw. Then they land. Maud closes the notebook.

## Balance, and how it is checked

`tests/bot/run.sh` plays three whole games with the real rules (careful, sloppy, and idle: hands off in the evening, buttons at the tree) and then attacks the rules and the saves (`Attack.cs`). `-v` prints every evening, `play` leaves out the attacks, `quick` runs only them, `only=text` one group, `scale` compares an evening with 40 to 1,200 birds drawn (`scale full`: up to 10,000), `many` adds six more players. It fails when the first bird takes over 5 s, the first roost is out of reach after 60 s, the first act turn comes after 15 minutes, 4 minutes pass with nothing new, or a game ends outside its hours.

## Things other agents can rely on

- Costs come from `G.CostOf(u)`. Show a roost when `Visible(u)`, bright when `CanBuy(u)`. A `Leader` roost works only while it leads tonight (`IsLeading`), everything else always works. Buying a leader puts it in a free slot by itself.
- `G.GoalLine` is the current step of the wonder as one short sentence; `Goal01` is its progress.
- `G.Show` (0 to 1) and `G.Drifting` are there for light, sound and the crowd on the pier; nothing has to use them.
- `G.ViewHint` is the view height the rules assume (things appear just outside it).
- Arch things: `Charge` = share of the flock inside right now. Lamp: `Amount` 1 to 0. Falcon: `Charge` = wind-up 0 to 1, `VX, VY` = his line while he hangs. Thermal: `State` 0 cold, 1 charged. Storm: `X` is the front, `Charge` how far it has turned. Star: `State` 1 lit. Ship: `State` 1 rested. Rival: `Variant` is the `FlockShape` they are flying.
- Falcon with `Variant` 1 is flying with you, not at you.

<!-- upgrades: made by tests/bot/design_table.py -->

58 upgrades, 27 change the verb.

| Id | Name | Bird | Act | Pay | Cost | Max | Place (x, y) | Needs | Kind |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `starling.1` | Room for One More | Starling | Marsh | Seed | 30 | 3 | 0.500, 0.300 |  |  |
| `starling.2` | Beaks Open | Starling | Marsh | Seed | 60 | 3 | 0.455, 0.385 | starling.1 |  |
| `starling.3` | Word Gets Round | Starling | Marsh | Seed | 240 | 3 | 0.545, 0.430 | starling.1 |  |
| `starling.4` | A Second Perch | Starling | Marsh | Murmur | 60 | 1 | 0.500, 0.510 | starling.2 |  |
| `starling.5` | Long Light | Starling | Town | Seed | 5200 | 2 | 0.455, 0.590 | starling.4 |  |
| `starling.6` | Shoulder to Shoulder | Starling | Town | Murmur | 1900 | 1 | 0.545, 0.640 | starling.4 | verb |
| `starling.7` | A Third Perch | Starling | Coast | Murmur | 3600 | 1 | 0.500, 0.715 | starling.6 |  |
| `starling.8` | Mimics | Starling | Coast | Murmur | 5200 | 1 | 0.455, 0.790 | starling.7 |  |
| `starling.9` | The Crown | Starling | City | Murmur | 22000 | 1 | 0.500, 0.860 | starling.7 |  |
| `starling.10` | Room on Every Branch | Starling | Crossing | Seed | 9000000 | 8 | 0.500, 0.945 | starling.9 |  |
| `swallow.1` | Swallows | Swallow | Marsh | Seed | 300 | 1 | 0.370, 0.335 | starling.1 | LEADER, verb |
| `swallow.2` | Through the Boathouse | Swallow | Marsh | Seed | 950 | 1 | 0.275, 0.365 | swallow.1 |  |
| `swallow.3` | One After Another | Swallow | Town | Seed | 9500 | 1 | 0.175, 0.345 | swallow.2 | verb, either swallow |
| `swallow.4` | Under the Eaves | Swallow | Town | Seed | 9500 | 1 | 0.165, 0.420 | swallow.2 | verb, either swallow |
| `lapwing.1` | Lapwings | Lapwing | Marsh | Seed | 520 | 1 | 0.630, 0.340 | starling.2 | LEADER, verb |
| `lapwing.2` | Peewit | Lapwing | Marsh | Seed | 1500 | 1 | 0.725, 0.365 | lapwing.1 |  |
| `lapwing.3` | The Tumble | Lapwing | Town | Seed | 8000 | 1 | 0.825, 0.345 | lapwing.2 | verb |
| `lapwing.4` | Plough Weather | Lapwing | Coast | Seed | 420000 | 1 | 0.905, 0.385 | lapwing.3 |  |
| `goldfinch.1` | Goldfinches | Goldfinch | Marsh | Murmur | 110 | 1 | 0.620, 0.470 | starling.4 | LEADER, verb |
| `goldfinch.2` | Thistle Money | Goldfinch | Town | Seed | 5600 | 1 | 0.715, 0.490 | goldfinch.1 |  |
| `goldfinch.3` | Quick Change | Goldfinch | Town | Murmur | 2600 | 1 | 0.810, 0.470 | goldfinch.1 | verb |
| `goldfinch.4` | Teasel Combs | Goldfinch | Coast | Seed | 250000 | 1 | 0.900, 0.500 | goldfinch.2 |  |
| `waxwing.1` | Waxwings | Waxwing | Town | Seed | 6000 | 1 | 0.380, 0.465 | starling.3 | LEADER, verb |
| `waxwing.2` | Rowan Street | Waxwing | Town | Seed | 15000 | 1 | 0.285, 0.490 | waxwing.1 |  |
| `waxwing.3` | Pass It Along | Waxwing | Coast | Seed | 210000 | 1 | 0.185, 0.495 | waxwing.2 | verb, either waxwing |
| `waxwing.4` | Slightly Drunk | Waxwing | Coast | Seed | 210000 | 1 | 0.095, 0.450 | waxwing.2 | verb, either waxwing |
| `swift.1` | Swifts | Swift | Town | Seed | 8600 | 1 | 0.385, 0.590 | starling.3 | LEADER, verb |
| `swift.2` | Asleep on the Wing | Swift | Town | Seed | 21000 | 1 | 0.290, 0.615 | swift.1 |  |
| `swift.3` | Screaming Party | Swift | Coast | Murmur | 2600 | 1 | 0.190, 0.600 | swift.2 | verb, either swift |
| `swift.4` | Gone Already | Swift | Coast | Murmur | 2600 | 1 | 0.100, 0.560 | swift.2 | verb, either swift |
| `jackdaw.1` | Jackdaws | Jackdaw | Town | Seed | 12500 | 1 | 0.615, 0.590 | starling.5 | LEADER, verb |
| `jackdaw.2` | A Dark Sill | Jackdaw | Town | Murmur | 3400 | 1 | 0.710, 0.610 | jackdaw.1 | verb |
| `jackdaw.3` | Chimney Pots | Jackdaw | Coast | Seed | 360000 | 1 | 0.805, 0.590 | jackdaw.1 |  |
| `jackdaw.4` | A Ring, a Key, a Bottle Top | Jackdaw | City | Seed | 9000000 | 1 | 0.895, 0.615 | jackdaw.2 |  |
| `owl.1` | The Owl | Owl | Town | Murmur | 1500 | 1 | 0.415, 0.245 | starling.4 | LEADER, verb |
| `owl.2` | The Look | Owl | Town | Murmur | 3000 | 1 | 0.320, 0.225 | owl.1 |  |
| `owl.3` | Night Shift | Owl | Coast | Murmur | 3800 | 1 | 0.225, 0.250 | owl.1 |  |
| `owl.4` | Head Right Round | Owl | City | Murmur | 17000 | 1 | 0.130, 0.255 | owl.3 | verb |
| `dunlin.1` | Dunlin | Dunlin | Coast | Seed | 85000 | 1 | 0.395, 0.705 | starling.6 | LEADER, verb |
| `dunlin.2` | All Turn at Once | Dunlin | Coast | Murmur | 4200 | 1 | 0.305, 0.735 | dunlin.1 | verb |
| `dunlin.3` | Tide Table | Dunlin | Coast | Seed | 600000 | 1 | 0.210, 0.720 | dunlin.1 |  |
| `dunlin.4` | Wall of Birds | Dunlin | Coast | Murmur | 5800 | 1 | 0.120, 0.680 | dunlin.2 |  |
| `gull.1` | Gulls | Gull | Coast | Seed | 115000 | 1 | 0.605, 0.705 | starling.5 | LEADER, verb |
| `gull.2` | Chips | Gull | Coast | Seed | 480000 | 2 | 0.700, 0.730 | gull.1 |  |
| `gull.3` | Hang There | Gull | City | Murmur | 12000 | 1 | 0.800, 0.715 | gull.1 | verb, either gull |
| `gull.4` | Go With It | Gull | City | Murmur | 12000 | 1 | 0.890, 0.735 | gull.1 | verb, either gull |
| `goose.1` | Geese | Goose | City | Seed | 2400000 | 1 | 0.405, 0.830 | starling.7 | LEADER, verb |
| `goose.2` | Taking Turns | Goose | City | Seed | 8500000 | 1 | 0.310, 0.860 | goose.1 |  |
| `goose.3` | Knows a Ship | Goose | Crossing | Seed | 52000000 | 1 | 0.215, 0.840 | goose.2 |  |
| `rose.1` | The Rose Starling | Rose | City | Seed | 3400000 | 1 | 0.600, 0.825 | starling.7 | LEADER, verb |
| `rose.2` | Lost, Actually | Rose | City | Seed | 12000000 | 1 | 0.695, 0.850 | rose.1 |  |
| `white.1` | The White One | White | City | Murmur | 30000 | 1 | 0.595, 0.920 | starling.9 | LEADER, verb |
| `white.2` | Someone to Follow | White | Crossing | Murmur | 130000 | 1 | 0.700, 0.940 | white.1 | verb |
| `north.1` | A Ring on One Leg | Goose | Marsh | North | 1 | 3 | 0.500, 0.130 |  |  |
| `north.2` | The Good Field | Lapwing | Marsh | North | 1 | 3 | 0.590, 0.150 |  |  |
| `north.3` | The Usual Perch | Swallow | Marsh | North | 2 | 1 | 0.410, 0.150 | north.1 |  |
| `north.4` | Old Songs | Owl | Marsh | North | 2 | 2 | 0.685, 0.125 | north.2 |  |
| `north.5` | They Remember the Way | Starling | Marsh | North | 2 | 1 | 0.315, 0.125 | north.1 |  |
