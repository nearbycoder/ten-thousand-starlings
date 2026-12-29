# Ten Thousand Starlings: how it is built, and who owns what

Read this whole page first. The shared brief is `~/idle8/kit-ten-thousand-starlings/BRIEF.md` (entry 4 of `GAMES.md` is this game).
**v1.0.0 must be live at 11:50 machine time.** Run `date` often. Working beats perfect, then polish. Never ask anyone a question: decide, and write big decisions in `docs/DECISIONS.md` (append one line).

**The kit has landed (10:15).** `unity/Assets/Kit/Editor` (from the shared kit) already makes the four URP pipelines (Low, Medium, High, Ultra, plus a plain MirrorRenderer at renderer index 1), quality levels, player settings, icons, always-included shaders (everything in `Assets/Shaders`), and all five builds; `unity/kit.json` holds name and id; `tools/build.sh dev` builds a Linux test player. The flow agent must build on it, not beside it: a static method with `[Kit.EditorTools.SetupStep]` in `Editor/Setup.cs` makes `Assets/Main.unity` and any extra settings, and `Kit.EditorTools.Setup.Run` runs everything. The web page template is `Assets/WebGLTemplates/Kit`.

## The game

You are one starling at dusk. By the end, there are ten thousand of you. The pointer is a thought the flock follows. Slow pools, a flick whips, a circle blooms, holding gathers it into a ball. The number is the flock.

**The human thread.** Maud Petrie has counted the birds off this pier since 1971. The counts have been falling. Tonight she writes *1*. The number on screen is Maud's count, in her notebook, in her hand. She turns up in every act: pier end (Marsh), a bench outside the chip shop (Town), the sea wall in a yellow coat (Coast), a hotel roof in the city, the deck of the night ferry (Crossing). In the ending she closes the notebook and just looks. Voice: second person or Maud's notebook, short, dry, warm, specific. The falcon always misses. "He is mostly here for the exercise." Nobody is ever lost. No filler lore, no em dashes in any player-facing text.

**Loop.** Evening (2 to 4 minutes: lead the flock, gather stragglers, sweep midges and seeds, ride thermals, thread arches, dance with the falcon) -> the flock pours home to the tree -> Roost: buy branches with Seed and Murmur, choose who leads tonight, choose where -> next evening. The best flight in each act becomes an Echo: a distant flock that flies your own path and earns while you are elsewhere. Migration is the prestige. Five acts, each with one wonder to complete. Then the ending.

## Look: an oil painting that is alive

Impasto dusk. Levitan and Whistler nocturnes, Turner skies. Everything looks laid down with a loaded brush, and the ridges of paint catch the low sun (that is technique 02). **The scene is backlit**: the sun or the moon hangs low behind the picture, so edges glow, reeds and wings are lit through, and long soft shadows fall towards us. Dark, readable silhouettes in front, luminous haze behind. The flock is near-black ink against a bright sky, with bronze and violet on the wings when they bank, and it stays the most readable thing on screen.

| Act | Palette | Water |
| --- | --- | --- |
| Marsh | apricot and rose horizon, pewter blue, straw reeds, olive mud | still pools, mist |
| Town | amber lamps, violet slate, brick, wet black street | canal and wet quay |
| Coast | a sulphur-yellow break under an indigo storm, teal sea, chalk cliffs | swell and foam |
| City | ultramarine night, sodium and white windows, one magenta sign | wide black river full of lights |
| Crossing | midnight blue, silver moon road, then a pink and gold dawn at the very end | open sea |

## Space

1 unit is about a metre of painted space. **y = 0 is the water line in every act.** Flock plane z = 0. Camera is a perspective camera, vertical field of view 30 degrees, looking along +z, visible height `Rig.ViewHeight` at z = 0 from 9 (one bird) to 58 (ten thousand); distance = ViewHeight * 1.866. Cards stand upright facing the camera at z from -8 (foreground) to 400 (far hills). Acts are `ActDef.Width` wide starting at x = 0, home end at x = 0. Because acts are seen between about ViewHeight 9 and 58, compose for both: a rich near scene within y 0..12, and big shapes to y 40.

Rough depth plan for each act: foreground z -7..-2 (dark, big, sparse, out of focus feel), stage z 1..12 (the things you fly past: pier, arches, lamps), middle z 14..60, back z 70..180, far z 200..400 (silhouettes in haze, usually `repeat`).

## Cards (every environment picture comes from bloodshot)

A card is a path-traced bloodshot model turned into a relightable painted sprite. Source `models/<act>/<name>.blood`. Final files, in `unity/Assets/Resources/Cards/<act>/`:

- `<name>_col.png` RGBA sRGB: base colour with soft even sky light and ambient occlusion baked in, **no directional light and no cast sun shadow**, painted finish. Alpha is the cut-out, colour bled under transparent pixels.
- `<name>_nrm.png` RGBA **linear**: R,G = view-space normal x (right), y (up) 0.5 centred, including brush-relief; B = roughness; A = ambient occlusion.
- `<name>_ext.png` RGB **linear**, half size: R = light emitted (windows, lamps), G = translucency for light through leaves, reeds, curtains, sails; B = height, 1 nearest the viewer.

Texel budget: hero cards up to 2048 on the long side, most 1024, small ones 512. Whole game about 60 cards. Trim to the alpha bounds, multiples of 4. `tools/cards.py` makes these from bloodshot output (beauty PNG plus albedo, normal, depth, roughness, id EXRs) and also does the painterly pass and a preview. The art-lead agent owns it, plus the shared Blood helpers and template in `models/lib/`; it lands about eight minutes after the start. Other art agents: start modelling at once, adopt it when it lands.

Camera for cards: far away with a very long lens (as close to orthographic as you can), facing the model square on, transparent background (no backdrop geometry: alpha comes from depth or id misses). Render at about 1.5 to 2 times the final size, 48 to 128 spp.

Composition file `unity/Assets/Resources/Acts/<act>.json` (act is marsh, town, coast, city, crossing), written by that act's art agent, read by WorldView:

```json
{ "act": "marsh",
  "layers": [ { "card": "marsh/windmill", "x": 60, "y": -0.2, "z": 34, "w": 16, "flip": false, "sway": 0, "shadow": true, "glow": 1, "tint": "#ffffff", "repeat": 0, "gap": 0, "jitter": 0, "tag": "" } ],
  "grounds": [ { "tex": "marsh/mud", "x0": -20, "x1": 190, "z0": -9, "z1": -1.5, "y": 0.12, "tile": 5, "edge": 1.2, "wet": 0.6 } ],
  "arches": [ { "x": 40, "y": 3, "hw": 2.2, "hh": 3, "tag": "pier" } ],
  "lamps":  [ { "x": 52, "y": 6, "z": 4, "r": 5, "warm": 1, "tag": "" } ] }
```
`x` is the card's centre, `y` its bottom edge, `w` its width in units (height follows the picture). `repeat` > 0 places that many copies stepping by `w + gap`, alternating flips, with `jitter`. `sway` 0..1 bends the top in the wind. `tag` is free text for special behaviour ("smoke", "sails" turns slowly, "boat" bobs, "maud"). Ground textures are tiling squares `Cards/<act>/<tex>_col|_nrm|_ext.png`. `arches` and `lamps` must match what the rules agent uses: the rules read the same numbers from `Content.Stage.cs` (rules agent copies them from these files when both exist).

## Birds and small things

GLB exported by bloodshot to `unity/Assets/Resources/Birds/`. Axes for every flying bird: nose +Z, wings spread flat along X, up +Y, wingspan exactly 1 unit, origin at the shoulder line. The shader flaps by |x| (body half width about 0.06). `<kind>_l0.glb` hero (3 to 6 thousand triangles, 1024 textures base/normal/orm), `<kind>_l1.glb` (about 300 triangles), `<kind>_l2.glb` (24 to 60 triangles), and `<kind>_perch.glb` (folded, standing on y = 0, facing +X, height 1, about 400 triangles). Kinds are the names of `BirdKind` in lower case, plus `falcon`.

**Update 10:25: how bird models reach the game.** The glTF package is gone from the project. bloodshot GLBs go to `models/birds/out/<name>.glb`; `~/idle8/tts-work/py/.venv/bin/python tools/birdmesh.py models/birds/out unity/Assets/Resources/Birds [name ...]` turns them into `Resources/Birds/<name>.bytes` plus `_col`, `_nrm`, `_orm` PNGs; no .glb stays in Assets. Every view loads them with `BirdAsset.Load("starling_l0")` (`Game/Birds/BirdAsset.cs`), never as a GameObject. After conversion every bird faces +Z, perched ones too.

## Code

Plain C# rules in `unity/Assets/Core` (no UnityEngine). View in `unity/Assets/Game`. The contracts are already in the files and compile: `Core/Types.cs`, `Core/FlockSim.cs`, `Core/Game.cs`, `Game/Flow/*.cs`. **Keep every public signature.** You may add members. If you need a change in someone else's file, add it in the smallest way and leave a comment, or put a partial class file next to it.

| Owner | Files |
| --- | --- |
| rules | `Core/Game*.cs`, `Core/Content*.cs`, `Core/Save.cs`, `Core/Types.cs`, `tests/bot/`, `docs/DESIGN.md` |
| flock | `Core/FlockSim*.cs`, `tests/flock/` |
| flow | `Game/Flow/*`, `Editor/Setup.cs`, `Editor/Shot.cs`, `tools/shot.sh`, `Assets/Plugins/*`, scene, URP assets, ProjectSettings |
| world | `Game/World/*`, `Shaders/Painted.hlsl`, `Shaders/World*.shader`, `Game/World/ColorScript.cs`, post-processing |
| birds | `Game/Birds/FlockView*.cs`, `Shaders/Bird*.shader` |
| things | `Game/Birds/ThingsView*.cs`, `Shaders/Fx*.shader` |
| tree | `Game/Birds/TreeView*.cs`, `models/tree/`, `Resources/Cards/tree/` |
| ui | `Game/UI/*`, `Assets/Resources/UI/`, `Assets/Resources/Fonts/` |
| audio | `Game/Audio/*`, `audio/`, `Assets/Resources/Audio/` |
| art-lead | `tools/cards.py`, `models/lib/`, `models/marsh/`, `Resources/Cards/marsh/`, `Resources/Acts/marsh.json` |
| art-<act> | `models/<act>/`, `Resources/Cards/<act>/`, `Resources/Acts/<act>.json` |
| art-birds | `models/birds/`, `Resources/Birds/` |
| site | `site/`, `press/`, `README.md` |

Rules for code: no per-frame allocations in Tick, no reflection, nothing that breaks IL2CPP or WebGL2: **no compute shaders, no StructuredBuffer, no threads, no geometry shaders, no `System.Text.Json`**. Shaders must compile for WebGL2 (GLES 3.0), Vulkan, Metal, D3D11 and work with Linear colour. Everything is made in code from one empty scene (`Assets/Main.unity`, one object with `Director`), so nobody edits scenes or prefabs. Load art with `Resources.Load`, and **always cope with a missing asset** (draw a tasteful fallback) because the art arrives while you work.

Shared shader globals, set every frame by WorldView (`Painted.hlsl` declares them): `_SunDir` (towards the sun), `_SunCol`, `_AmbTop`, `_AmbBot`, `_SkyHor`, `_SkyZen`, `_FogCol`, `_FogParams` (density, height falloff, start, max), `_Exposure`, `_LampCol`, `_Dusk` (0..1), `_WaterTint`, `_PaintTime`, `_Lab0` (noise, normal, roughness, AO), `_Lab1` (shadows, SSS, reflection, caustics), `_Lab2` (rim, fog, bloom, ACES), `_FlockTex` (density field, R8, soft), `_FlockRect` (x0, y0, w, h), `_FlockWave`. Functions other shaders should use: `PaintedLight(...)`, `ApplyFog(...)`, `Caustics(...)`, `FlockShadow(...)`. Reflection is a second camera mirrored under the water, so any shader drawn on the Default layer is reflected; put things that must not be reflected (UI helpers, screen effects) on layer 4 named `NoReflect` (Water).

## Checking your work

- `tools/check.sh` compiles everything in about 2 seconds without Unity. Run it after every edit. Another agent's half-finished file may break it: look at whose file it is, wait a moment, and try again.
- **Never open an editor on `unity/` yourself.** `tools/shot.sh` (flow agent, lands within about ten minutes) borrows one of two private project copies, syncs `Assets`, runs, and gives pictures back in `shots/`. Usage will be in `tools/shot.sh --help`. At most 2 Unity processes for this game at once, so batch what you want to see in one call.
- Look at pictures with the Read tool and be a hostile art director about them.
- bloodshot: make your own copy, `cp -a --reflink=auto ~/idle8/tts-work/bloodshot ~/idle8/tts-work/bs-<you>`, put your film in `src/examples/flagship/`, `./scripts/bloodshot build <film>`, `./target/<film> --still out.png --at f0`. AOVs: `BLOODSHOT_AOV=albedo,normal,depth,id,roughness BLOODSHOT_AOV_DIR=<fresh dir>`. That set runs on the GPU (about 15 s for 1080p at 48 spp); asking for `matte` falls back to a slow CPU trace. Films cannot be read from `/tmp`. Keep `.blood` sources in our `models/`. The GPU is shared with three other games: small previews first.
- Python with numpy, scipy, pillow, opencv, OpenEXR, soundfile: `~/idle8/tts-work/py/.venv/bin/python`.
- Make slow commands short: run independent parts at the same time, keep checks to about a minute, and do not start more heavy jobs than the machine can take.
- Disk is tight: keep your raw renders small and delete your own leftovers.
- Do not commit; the coordinator commits everything. Do not touch other games' folders in `~/Sites`, or `~/idle8/kit*` beyond reading. No sudo, no paid generators, no private data (names, emails, home paths) in any file.
