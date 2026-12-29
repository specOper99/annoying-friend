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

## Mouse

`scripts/mouse.gd` finds what is under the pointer and `scripts/sim/errand.gd`
carries a click out: walk there, by any stairs, then use it. An errand only
gives the input a keyboard could give, plus `spot` and `item` to say what is
meant, so the highlights and the rules need nothing extra. A right click does
the same on tiptoe. Panels of the HUD that can be clicked are in
`Hud.button_at`. `tests/mouse.gd` plays with mouse events alone and tries every
spot of every level.

## Highlights

`scripts/highlights.gd` keeps the input of the day and a few snapshots, and
plays the best chain back by running the simulation again. That only works
while the simulation has no randomness of its own.

## Characters

Lifelike materials and habits, cartoon shapes and timing. Figures that are
lifelike in shape and face as well turn out creepy, so:

- `art/people.py` sculpts in lifelike measures, then `SHAPES` shortens the legs
  and enlarges hands and feet. The game enlarges the head (`HEADS` in
  `scripts/view/character_view.gd`).
- Eyes are `goggles()`: white balls, a black pupil, one lid. No iris, no bags.
  Mouths are `gob()`. The rig hinges both, with the jaw and each brow.
- `FACES` in `character_view.gd` lists the expressions. A pose picks one, and
  may say where the eyes go (`aim`); otherwise they wander.
- Big reactions (`TAKES`) start with a freeze, then a jump. After a prank
  Baz stays red, steams and stamps about for as long as he is fuming.

- Clothes are made like clothes: `cut()` them off, add a `strip()` for cuffs and
  hems, `creases()` where they bunch up, and pick a `fabric()`.
- `finish()` paints first, then changes the proportions, then bakes the shade,
  so the shade fits the final figure. `<name>_relief.webp` holds the weave (red,
  green) and how dull each stuff is (blue) for `shaders/people.gdshader`.
- Limbs arrive with a swing (`_swing`). Hair, bobbles, bellies and robes trail
  behind (`SOFT`): give a figure the bones `bob`, `belly` or `hem`.

After changing a figure run `python art/people.py <name>`, then look at it with
`tests/poses.gd`, whose `faces` option draws close-ups.

## Movement

- `scripts/view/footwork.gd` keeps feet on the floor. A foot that carries weight
  stays where it was put while the body passes over it, so nobody skates, on the
  flat or on the stairs. Knees and ankles follow from the feet and the hips.
- Everybody walks in their own way: see `WALKS` in `character_view.gd`. A step
  is heard when the foot lands.
- Sitting and lying down (`SEATS`) happens in stages: a crouch, a hop, a plop.
- `tools/strip.gd` draws movements as film strips and measures how far planted
  feet slide:
  `godot --path . --script res://tools/strip.gd -- out.png baz:walk*2@1.7,sit*1.5`

## Light, air and loose things

The rooms are pictures: `art/bake.py` traces their light once, in Blender, and
stores it in their textures. A browser cannot do that live, so the game adds
only what has to move:

- `shaders/room.gdshader` shows a room and lets people cast shadows into it. It
  also darkens rooms you are not in and lights up flickering lamps.
- `data/moods.json` holds, for each place, the colours of the light on people,
  lamp beams (`pendants`), haloes (`glows`), flickering lamps (`live`) and the
  weather. It is separate from the level files, because changing those makes
  saved days in progress unusable. `layers` places trees, rooftops and grass
  between the sky and the set, and says how much they sway; `smoke` lists
  chimneys.
- `art/vista.py` models what is in those layers leaf by leaf and tile by tile,
  lights it like the set and keeps it as a picture. Each place lists its own in
  `VISTAS`, next to its `backdrop` (`art/skies.py` has the clouds, stars,
  mountains and water). The windows show the same pictures, so run
  `python art/vista.py <place>` before `python art/bake.py <place>`.
- Each storey has its own sun and render layer, so shadows stay on their floor.
- The prop you are about to use gets an outline: `outline_mask.gdshader` marks
  it in the stencil buffer and `outline.gdshader` draws round it.
- `scripts/view/debris.gd` throws real rigid bodies about. The rules never look
  at them, so a replay stays exact.

Pictures for the screen: `python art/icons.py` renders the items, and
`godot --path . --script res://tools/faces.gd` photographs Baz's moods. With
`-- cards` it takes the postcards of the levels instead. A new item needs a
model in `art/icons.py`.

## Menus

The menus are made of things: a clipboard, a scrapbook, postcards on a string.
`python art/menus.py all 1 64` models them, lights them like the levels and
keeps the pictures in `assets/menus`. Two options of `tools/faces.gd` take the
pictures of Baz in them: `-- snaps` how he looks at the end of a day in each
place, `-- sleeper` the one asleep on the logo.

`scripts/view/menus.gd` lays the screens out, and `Hud` adds what is on the
screen during play. `art/menus.py` makes those
things too: `AlarmClock` is the day, `Meter` the thermometer, and a `Slip` is
paper that fits what is written on it. `Stationery` has the fonts, ink and paper; `Plate` is a
button and `Postcard` a place on the title screen. `Sure?` on a plate asks for a
second click before a day is thrown away. Titles are in Titan One, everything
handwritten in Caveat Brush (both under the Open Font License, in `fonts`).

## Sound

`art/sounds.py` cuts and mixes every sound from free recordings, and its first
lines say which (`CREDITS.md` too). Run `python art/sounds.py <name ...>` after a
change; with `SOUND_OUT` set it writes somewhere else first. There is no music,
only sound effects.

- `scripts/view/foley.gd` decides what is heard when: it gets the same events as
  the rest of the game, and watches feet, poses and the clock.
- `scripts/view/sfx.gd` plays it: `play` once, `hum` for as long as you keep
  asking every frame, `air` for the place itself. `MIX` holds how loud each is.
- A sound with a place on the stage has a side and a distance.
- What belongs to one place lies with its pictures (`assets/camp/howl.ogg`) and
  is downloaded with that level.

`tests/sounds.gd` checks that nothing in any level is left without a sound.

## Levels

A level is a file in `data/levels` plus a set of baked rooms in
`assets/<place>`. To add one:

1. Write the level file. `place` names the art folder and `front` the part that
   is outside every room; `cast`, `lines`, `leave` and `results` are optional.
   Prank spots need ids no other level uses, since the prank book is shared.
   A spot with `lantern` can be blown out to make the room it names dark for a
   while, `wet` marks water to fall into (`soft` makes it foam balls), and
   `night` lights the fireflies and sparks. A spot with `dial` turns the machine it names
   up to full power for a while: that needs a prank with the item `power` on the
   machine, drowns out footsteps in the room, and makes any other prank waiting
   in the machine worth more.
   A spot with `brake` stops the train: whatever Baz is doing goes wrong if there
   is a prank with the item `brake` for it, and otherwise he slides, straight
   into a trap if one lies ahead of him. `tunnels` lists the seconds at which it
   gets dark and loud for a while; anyone on the roof has to lie flat until
   daylight. A link of the kind `lift` with `closed` hides whoever is in it.
   `scripts/view/scenery.gd` moves the country past a level with tunnels.
   A spot with `trunk` is a bucket that a bystander outside reaches into when you
   call her. She needs a stop in her route whose `window` names the bucket, and
   there must be a prank with the item `trunk` on it for when nothing else is in
   it; pranks there have `trigger` set to `trunk`. A bystander with `outdoors`
   stays behind the building, meets nobody, and has `bounds` of its own.
2. Model the rooms in `art/`, add the place to `SETS` in `art/common.py`, then
   run `python art/bake.py <place> 2048 24`. `SETS` also holds the light: `view`
   (what the windows show), `key`, `fill`, `pane` (light through the windows)
   and `pendants`, the power of the lamp in each room. Look at it first with
   `art/preview.py`. Then give the place a mood in `data/moods.json`.
   Copy the `[params]` import settings from the seaside's `.import` files, or
   Godot stores the textures three times as large.
3. Add the file to `LEVELS` in `scripts/main.gd`.
4. List its art in `exclude_filter` in `export_presets.cfg`. Only the first level
   comes with the game; the others are fetched when somebody picks them.

### How hard a level is

Under `nerves` a level says how alert Baz is: how fast he walks and runs, how
long he gasps before he comes after you, how far away he hears you, how long he
looks for you, and how long he stays furious. What it leaves out is in `NERVES`
in `scripts/sim/game_sim.gd`. `lives`, `medals` and what an accident costs
(`penalty`) do the rest. No level may be milder than the one
before it, except that Baz runs a little slower and gasps a little longer on the
safari than on the train. With the same numbers only one beginner in six got
through, since nearly everyone he saw there he also caught.

`tools/balance.gd` measures the outcome. It lets a crowd of beginners, regulars
and experts play a level without a plan (`tests/person.gd`), each noticing
things late and misjudging in their own way, and says how they did:

    godot --headless --path . --script res://tools/balance.gd -- train 60 regular chase=3.6 gold=580

This is how many of 60 to 150 finished with a medal when it was last tuned:

| | House | Seaside | Camp | Gym | Train | Safari |
|---|---|---|---|---|---|---|
| Beginners | 84% | 70% | 45% | 44% | 34% | 32% |
| Regulars | 99% | 92% | 94% | 74% | 78% | 68% |
| Experts | 100% | 99% | 95% | 77% | 92% | 92% |

Changing a level file ends the days people have in progress there. If only
numbers changed, add the old fingerprint (`rules` in `Snapshot.take`) to the
level's `was`, and a day in `tests/old_days.json`, and they can finish them.

## Keeping it small

`tools/export_web.sh` builds what the browser loads: `engine.bin` and `index.pck`
for the title screen and the first level, `sounds.pck` while the title is up, and
one `<level id>.pck` for each other level. It prints how large each one is.

- `tools/pack.gd` sorts the files. Pictures go in as `art/` made them, because
  the imported ones are half as large again; `scripts/view/picture_loader.gd` does
  the rest of the import on arrival, and `tests/pictures.gd` checks that both look
  the same. Models are rounded to an eighth of a millimetre.
- `xz` then squeezes each part, and `web/shell.html` unpacks it with `web/xz.js`.
