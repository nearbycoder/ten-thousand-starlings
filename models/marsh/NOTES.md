# How to build and render a marsh card

The marsh is modelled in Python and traced by one small bloodshot film, so a change to a model never needs a compile.

    kit.py       the workbench: smooth meshes, a colour on every vertex, tiling wood, bark, brick, thatch, tide marks
    parts.py     bigger pieces: piles, decking, shingles, boarded walls, windows, nets, casks, rope, carve() for soft forms
    made.py      the built things (pier, Maud, boats, mill, boathouse, church ...), one function per card
    a_pier.inc, b_land.inc, c_wild.inc, z_index.inc   older models in Blood, read by blood2py.py; used for a card made.py does not have
    bake.tsv     number, name, frame (x0,y0,x1,y1), longest side in pixels, options for tools/cards.py
    look.py      a rough look in a second or two, no bloodshot
    bake.py      the real thing: sheet, bloodshot (3 frames), tools/cards.py
    cardsheet.blood   the film. Frame 0 true colour and shape, frame 1 soft sky (diffuse), frame 2 mask (red light, green see-through)

Once per machine, in a bloodshot checkout (about a minute):

    cp models/marsh/cardsheet.blood $BS/src/examples/flagship/ && cd $BS && ./scripts/bloodshot build cardsheet

Then, with `BS` pointing at that checkout (default `~/idle8/tts-work/bs-marsh`, already built on the render machine):

    PY=~/idle8/tts-work/py/.venv/bin/python
    $PY models/marsh/look.py -w 900 -o /tmp/look.png windmill                            # 2 s, backlit and plain, tells you if the frame cuts anything
    ~/idle8/tts-work/heavy.sh $PY models/marsh/bake.py windmill sails                    # 10 to 30 s a card, writes Resources/Cards/marsh
    ~/idle8/tts-work/heavy.sh $PY models/marsh/bake.py -s .5 windmill                    # half size, for a quick check
    $PY models/preview/gamelook.py out.png Marsh 0.5 900 2 marsh/windmill                # lit as in the game
    $PY models/marsh/compose.py && $PY tools/cards.py scene marsh --vh 10,22 --x 25,80   # place the cards, look at the act

`BS` may be any checkout with that film; give each person their own to keep `target/bk/<card>` apart (or bake different cards).

## Own meshes

`kit.Kit(x0, y0, x1, y1)` then `k.add(slot, points, normals, uv, triangles, tone)` with numpy arrays (or `k.lattice`, `k.path`, `k.blade`, `k.ln` ...),
`k.shade(v(r, g, b), play)` sets the linear colour, slots are WOOD PAINT BRICK STONE SLATE THATCH MUD METAL PLAIN GLOW LEAF REED CLOTH GLASS BARK EARTH
(GLOW gives light, LEAF REED CLOTH let light through). `k.save(path, spp)` writes the sheet, `bake.trace(sheet, folder, "1536x1024")` returns the two folders
`tools/cards.py card marsh/<name> --paint A --mask M --size N --bounds=x0,y0,x1,y1` wants. Up to a few hundred thousand triangles is fine.
`k.view(yaw, pitch)` turns the finished model towards the painter: near things use pitch 7 so the tops of decks show.
