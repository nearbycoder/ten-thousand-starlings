<p align="center"><a href="https://nearbycoder.github.io/ten-thousand-starlings/"><img src="docs/cover.jpg" alt="Ten Thousand Starlings: a great flock of starlings folding over a marsh at sunset, painted in thick oils" width="100%"></a></p>

# Ten Thousand Starlings

You are one starling at dusk. By the end, there are ten thousand of you.

**[Play it in your browser](https://nearbycoder.github.io/ten-thousand-starlings/play/)** &nbsp;·&nbsp; [The website](https://nearbycoder.github.io/ten-thousand-starlings/) &nbsp;·&nbsp; [Downloads](https://github.com/nearbycoder/ten-thousand-starlings/releases/latest)

Maud Petrie has counted the birds off the end of the pier since 1971. Every year it is a smaller number. Tonight she writes *1*, and that is you.

Your hand is a thought, and the flock follows it a moment later. Go slowly and they pool. Flick and they whip into a ribbon. Draw a circle and they bloom. Hold, and they close up into a ball. An evening lasts a few minutes, then everybody pours home to a bare winter tree, where each branch you fill brings a different kind of bird with its own way of flying. Five places, fifty-seven branches, one falcon who always misses, and an ending.

![The game: three hundred starlings swing low over still water at sunset, and the notebook in the corner says 301](press/shot-1.jpg)

Nobody is ever lost. There are no timers to fail, no adverts, no accounts and nothing to buy.

## Download

| | File on the release page | Notes |
| --- | --- | --- |
| Windows | [zip](https://github.com/nearbycoder/ten-thousand-starlings/releases/latest) | Windows 10 or 11, 64-bit. Unzip everything, then start `TenThousandStarlings.exe` |
| Mac | [zip](https://github.com/nearbycoder/ten-thousand-starlings/releases/latest) | Apple silicon |
| Linux | [zip](https://github.com/nearbycoder/ten-thousand-starlings/releases/latest) | x86-64. Start `TenThousandStarlings.x86_64` |
| Android | [apk](https://github.com/nearbycoder/ten-thousand-starlings/releases/latest) | ARM64 |

The apps are not signed with paid certificates, so every system asks once whether you are sure.

- **Windows:** in the blue box choose *More info*, then *Run anyway*.
- **Mac:** open it once, then go to *System Settings, Privacy & Security* and choose *Open Anyway*.
- **Linux:** if nothing happens, `chmod +x TenThousandStarlings.x86_64`.
- **Android:** allow your browser or file app to install apps when it asks.

Sizes and SHA-256 are printed next to each download on [the website](https://nearbycoder.github.io/ten-thousand-starlings/#download), and `SHA256SUMS.txt` is in the release.

## Controls

| | Lead | Gather into a ball |
| --- | --- | --- |
| Mouse | move | hold a button, or Space |
| Touch | drag a finger | keep the finger still, or add a second one |
| Keyboard | WASD or arrows | Space |
| Gamepad | left stick | A or right trigger |

To go home early, press H, or Y on a gamepad. There is no fast clicking anywhere. Settings has text size, reduced motion, camera shake, flashes, volumes and graphics quality, and you can copy your save out as text.

## Build it

You need Unity 7000.0.0b2 with the Web, Windows, Mac, Linux and Android modules you want.

```sh
tools/check.sh                 # compile everything in a couple of seconds, without Unity
tools/build.sh linux           # or windows, mac, android, web, all
tools/release.sh 1.0.1         # pack what was built into dist/
tools/site.sh                  # put the website together in build/site, with real sizes and checksums
```

The scene is one empty file. Everything in it is made in code from `unity/Assets`: the rules in `Core` (plain C#, no Unity types, tested by a bot that plays the whole game), the picture in `Game` and `Shaders`. `docs/ARCHITECTURE.md` explains who does what, and `docs/DESIGN.md` is the rules on one page. In the game, Settings has a page that switches each of the twelve graphics techniques off and on.

## How it was made

- **Most of what you see was a solid model first.** The piers, roofs, ships and birds are `.blood` files in `models/`, path traced with [bloodshot](https://github.com/anomalyco/bloodshot). Clouds, cliffs, waves and swells are sculpted and painted by Python instead. Each one is turned into a painted card that also knows its own bumps, shine, shadow, lamps and thickness, so the game can light it again, live, with whatever sun is left.
- **The flock does not look at its neighbours.** Ten thousand birds asking each other the way would melt a laptop. They read a coarse grid of how crowded it is and which way everyone is going, like people leaving a football ground.
- **The website does the same trick.** The sky behind it is a few thousand brush strokes laid down once. Each remembers where its brush was dipped, so the evening can change colour under it. No libraries, about 160 KB before pictures.

The code, models and sound were made with Claude and bloodshot. See [CREDITS.md](CREDITS.md). The licence is [MIT](LICENSE).

One of [eight games](https://nearbycoder.github.io/numbers-go-up/) made on the same morning.
