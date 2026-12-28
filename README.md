# annoying-friend

## Saved progress

`scripts/progress.gd` keeps best results, pranks found and the day in progress.
In a browser it is stored by `web/shell.html` in localStorage and, on claude.ai,
in the player's private document as well. Elsewhere it is `user://progress.json`.
Changing a level file or the simulation's variables drops a day in progress, but
never the records.

## Tutorial

`data/levels/lesson.json` is the first house with other contents, and
`scripts/sim/lesson.gd` reads the state of the day to say what to do next. It is
never saved as a day and adds nothing to the prank book.

## Highlights

`scripts/highlights.gd` keeps the input of the day and a few snapshots, and
plays the best chain back by running the simulation again. That only works
while the simulation has no randomness of its own.

## Levels

A level is a file in `data/levels` plus a set of baked rooms in
`assets/<place>`. To add one:

1. Write the level file. `place` names the art folder and `front` the part that
   is outside every room; `cast`, `lines`, `leave` and `results` are optional.
   Prank spots need ids no other level uses, since the prank book is shared.
   A spot with `lantern` can be blown out to make the room it names dark for a
   while, `wet` marks water to fall into (`soft` makes it foam balls), and
   `night` turns on the moonlight. A spot with `dial` turns the machine it names
   up to full power for a while: that needs a prank with the item `power` on the
   machine, drowns out footsteps in the room, and makes any other prank waiting
   in the machine worth more.
2. Model the rooms in `art/`, add the place to `SETS` in `art/common.py`, then
   run `python art/bake.py <place> 2048 24`. `key` and `fill` in `SETS` replace
   the evening light, as in the camp site's moonlight.
   Copy the `[params]` import settings from the seaside's `.import` files, or
   Godot stores the textures three times as large.
3. Add the file to `LEVELS` in `scripts/main.gd`.
4. List its art in `exclude_filter` in `export_presets.cfg`. Only the first level
   comes with the game; `tools/export_web.sh` packs each of the others into
   `<level id>.pck`, which the browser fetches when the level is picked.
