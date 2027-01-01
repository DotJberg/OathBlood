# Art, music and sound

Everything here is made from scratch by code: no AI generators, downloaded models, textures, samples or recordings.
Finished unit pictures are in `data/art/` for the game. Everything else lands in `build/`, which is not in git.

| Command | Makes |
|---|---|
| `blender -b -P art/units.py -- footmen` | everything for a unit: two sheets with their masks, and its card portrait |
| `… footmen --only attack,die` or `--only card` | those rows or the portrait again; add `--variant a`, or `--samples 4` for a fast look |
| `python3 art/card.py footmen` | the whole card, with numbers and words read from the rules |
| `python3 art/motion.py [--strips FOLDER] [--films FOLDER] [unit ...]` | looks for faults of movement in finished sheets: frames missing or cut off, loops that do not close, moves in which nothing moves. Wings set off its rules too, so look before you believe it |
| `python3 art/scene.py` | a mock board with terrain and squads in formation; `python3 art/scene.py footmen` makes a GIF of its moves |
| `blender -b -P art/terrain.py -- road house-2x2-1` | ground that repeats and what stands on it; without names all of it. `hill` and `forest` are both: `ground:hill`, `thing:hill`. A land's own are `'orcs/*'` |
| `python3 art/interface.py sheet doors` | the pictures of the menus in `data/art/interface/`: `sheet seals slate vellum backdrop doors`, all of them without names. The marks and icons are in `marks.py`. `sheet` also holds the badges and bars of the squads, for `game/bar.blood` |
| `python3 art/effects.py` | `data/art/effects.png`: the bits of smoke, fire, blood, stone and light, the missiles, and the shapes of the spells |
| `python3 art/logo/make.py` | the logo: `art/logo/*.svg`, `docs/logo-on-*.svg`, the title picture and the icon in `data/art/interface/`, `game/blood.ico` |
| `python3 art/letters.py` | `data/font/Carved.ttf`, the carved capitals of names and titles |
| `art/music/make.sh march-to-the-shrines` | a looping track from its score |
| `python3 art/music/sounds.py` | the sound effects |

Needs `blender inkscape csound abcmidi ffmpeg python3-skimage python3-scipy python3-openimageio python3-fonttools python3-shapely`, and `cargo install oxipng` (or `optipng`).

## Unit pictures, as the game reads them

- `data/art/units/<id>.png`: 8 columns, 5 rows: idle 6, walk 8, attack 8, hit 3, die 6. Unused cells are empty. The dragons have a sixth row, `breath` 8; the height of their sheet is never a multiple of 5, by which the game tells them apart. Idle and walk loop.
- One fighter per frame, facing right. A frame is the sheet's width / 8 by its height / 5. The ground point between the feet is at 50% of the width and 82% of the height. 96 pixels are one unit of length for every unit.
- `<id>.mask.png`: how much of each pixel takes the side's colour. Colour = picture × (1 − mask + mask × side).
- `<id>.b.png` and its mask: another face and other gear. Mix both in a squad. Both have the same frame size.
- `data/art/cards/<id>.png`: 720 × 576, in the faction's colour. After a new portrait write in `data/faces.txt` how far down the faces are: wide places show only a strip around them.

## Terrain pictures, as the game reads them

- A tile is 1.54 units, 148 pixels, wide. `data/art/ground/<name>.png` repeats over 4 by 4 tiles (592 pixels): plain, road, water, marsh, hill, ford, forest.
- `data/art/terrain/<name>.png` is one picture whose tile has its middle at 50% / 82%. Tall things stand behind the middle, so a squad in the tile stays visible.
- `data/art/terrain/` has 192 pixels to a unit, so 295.68 to a tile: twice the ground's.
- `data/art/terrain/<land>/` and `data/art/ground/<land>/` hold a people's own pictures. What a land lacks comes from the common ones.
- `wall-0` to `-15`, `low-wall-…`, `hedge-…` join up: the number adds 1 for a neighbour behind, 2 right, 4 in front, 8 left.
- `house-WxH-F`, `open-WxH-F` and `ruin-WxH` cover W by H whole tiles; a `b` at the end is a second design. The point at 50% / 82% is the middle of the front row, so half a tile to the side of a tile's own middle when W is even. A storey is 1.1 units, 0.563 of a tile (166 pixels), high.
- `open-WxH-F` is floor F as a plan on the ground, with nothing below it and its walls cut low. Draw it before the squads inside; draw `house-` after whoever stands behind it.
- Big things have their size in their names too: `rocks-3x3`, `hill-3x2` (flat, for squads to stand on), `crates-2x1`, `great-tree-2x2` with `-open` to stand under and `-stump` when burnt.
- `<name>-0-2`, `-0-3` are more shapes of a joined piece that stands alone, and `crates-2` to `-6`, `powder-2`, `powder-3` more kinds of the same cover: pick among them by place.
- `bridge` (path from left to right) and `bridge-down` fill their tile along the path, so tiles in a row join.
- `shrine`, `base` and `keep` have a mask for the owner's colour, like units. With no owner the banners stay white.

## How it works

| File | Holds |
|---|---|
| `clay.py` | sculpting: shapes are distances that melt together, then become a mesh. Results are kept in `build/art/cache` |
| `heads.py`, `people.py` | faces, hands, boots, bare bodies; heads with eyes, brows, lashes, beards and hair; helmets and hoods, in centimetres of the head. `face(nose=1.2, age=0.8)` is another person |
| `mane.py`, `headgear.py` | cards only: long hair that grows from the scalp and lies on the clothes, braids; hats, caps, helmets and circlets made of parts. How: [Heads near by](#heads-near-by) |
| `hats.py`, `still.py` | a check that no skull or hair comes through a headpiece; one head of a card, close up |
| `hood.py` | hoods cut from flat cloth that fall by simulation |
| `gear.py`, `outfit.py` | cloth, belts, plate, weapons, shields; whole pieces of dress in one call: `trousers`, `coat`, `sleeves`, `shoulders`, `spark` |
| `beasts.py` | animals on two legs: `animal(…)` is a head as a list of measures, `head(…)` seats it, `folk(…)` is the body with fur or scales |
| `sinew.py`, `dinosaurs.py`, `dragons.py` | the big animals: `sinew` sculpts one from a table of measures (body, legs, skull), gives it skin, teeth, eyes, straps, rugs and heavy movement (`tread`, `breathing`, `struck`, `felled`); the other two are the animals themselves |
| `mounts.py`, `flyers.py`, `drakes.py`, `prowlers.py` | four-legged beasts and riders (`ride`, `hunt`, `soar`), wings and feathers, scaled beasts with a tail and a jaw, fighting animals |
| `engines.py` | timber, wheels, rope, and `serve`: the moves of a machine and its crew |
| `rig.py` | skeletons, limbs that reach for a target, cloth and tails that lag behind, skinning |
| `moves.py` | idle, walk, hit, die and the attacks as functions of time. Written for a human and scaled to any two-legged body |
| `units.py` | footmen, wolfkin, and the list of all units |
| `humans kingdom`, `elves wildwood`, `orcs horde`, `dwarves forge`, `giants titans`, `highlands summits`, `rivers deep`, `ryole academy`, `beastfolk kinfolk`, `rats sewer`, `lizards suns`, `bugs hive`, `tides abyss` | the peoples: first eight units, second eight |
| `check.py` | builds units and tries all their moves without rendering, in seconds |
| `python3 art/black.py [unit ...]` | finds black blobs in finished sheets, where Cycles lost the colours of a hand or a face. No fault if it prints only the count | The renderer does this by itself for every frame: a black frame is drawn once more with the fighter built anew, and what stays black is told in a line `WRONG black UNIT.LOOK: ROW COLUMN` (armour and dark hoods may be meant that way: look).
| `terrain.py` | renders grounds and what stands on them; built in `earth.py`, `plants.py`, `walls.py`, `houses.py`, `homes.py` (houses of several tiles), `big.py` (big things), `clutter.py`. `lands.py` lists what there is, `land_*.py` hold what a people has of its own |
| `sheet.py`, `kit.py` | camera, frames, mask, shadow, blood, packing; materials, basic shapes, hair, lights |

## How it must look

These are living soldiers and creatures in a real place, never tabletop miniatures.

- Natural proportions: a head is a seventh of the height, hands and weapons are as large as real ones. Plate follows the body, no wider than the sleeve under it. Most soldiers wear cloth, hide or mail.
- Weight on the feet and work in the pose. Nobody shows off.
- Used gear: dull iron with old rust, stained and faded cloth, scratched paint. No bright edges, no dark wash in the folds: the light makes both. Gold rims and skulls only where the people's story asks for them.
- Told apart at a glance: no two units of a people share hat, shield and colours, and the weapon reads at the board's size. `python3 art/tell.py UNIT...` shows finished sheets at that size. `gear.held` gives weapons paler wood, brighter metal and thicker shafts there; cards keep the true colours.

## Building and moving

A fighter is built once in a neutral pose. A frame only moves its points, so fur and patterns stay put and frames are cheap.

## Adding a unit

1. In the file of its people, copy the function of the nearest unit, give it the unit's id (`-` becomes `_`) and add it to `UNITS` at the end. `v` is "a" and "b" on the board, and also "c" and "d" on the card: change face, hair or small gear with it.
2. Change what it wears and holds. `f.on(bone, …)` is for stiff things, `f.skin([bones], …)` for things that bend, `f.by(weights, …)` for skirts and plumes. What is not tied to a bone floats. `paint(TEAM)` takes the side's colour.
3. Set `guard` (how it stands) and call the function that gives it all five moves:

| Body (class in `rig.py`) | Moves |
|---|---|
| two legs: `Biped`, through `person(…)` or `folk(…)` | `settle` or `settled` with an attack from `moves.py`: slash, thrust, cleave, pounce, shoot, throw, hurl, sling, blow, cast, dance, aimed |
| rider: `Mounted(joints, steed)` | `ride` with blow cut, thrust or lance; `soar` in the air |
| beast: `Steed`, `Strider` (two great legs), `Winged`, `Bird` | `hunt` (bite, gore, slam), `moves.fly`, `moves.spew` |
| six legs or more: `Crawler`, `Chain` (centipede) | `moves.crawl` (bite, leap, spray, spit, stab, cast, butt); `hive.hover` with wings |
| machine and crew: `Crewed`; someone on a floating deck: `Aboard` | `engines.serve`; `moves.afloat` |

4. Set `<unit>.card`: `card(a, b, c)` changes the pose of the three on the usual portrait; other keys are the camera and who stands where. The camera finds the leader's head by itself: it fills a quarter of the height, in the upper third (`"close"` in the card changes that share, 0 keeps your own `look` and `lens`). Weapons may leave the picture. For archers there are `moves.DRAWN` and `moves.RESTED`.
5. `blender -b -P art/check.py -- <id>` prints how much of the blade is seen in the guard (60% or more is good) and the size of the frame (a LARGE one needs a smaller swing: `moves.cleave(…, across=0.9)`), then render with `--only idle,attack --samples 4`, look, then everything. Look at it with `scene.py` too: on the board a fighter is only 40 to 90 pixels tall.

Use the official Blender 5.0.1: the one from Ubuntu has no denoiser, and its pictures are full of grain. Different units can render at the same time, a few threads each (`blender -t 3`). Cloth over an animal's back is `mounts.caparison` or `mounts.blanket`, which also hide the skin under them.

Axes: hold them with `held(…, EDGE)`: the broad side shows in the guard and a blow lands edge down. The point of a weapon stops at the ground by itself, only a rider's does not. When you build things and use only some of them, choose with `one_of` or `keep`, or the rest stands about in the picture (`LOOSE`). On a card no weapon may cross the leader's face.

Controls that are easy to miss: `draw` = (how far the string is pulled, whether an arrow is on it, 1 while a bow just let go still points along its line); with a string on the bow the right hand follows the string, not `handR`. `shot` = 1 while a crossbow's string is loose (`dwarves.crossbow_in_hand`, `moves.aimed`). `two` = how far along the right hand's weapon the left hand holds it. `moves.die(way=0, 1, 2)`: on the back, turned away, on the face; without it the guard decides. `engines.serve(bolt=True)`: the bolt leaves at once and the next is laid in by hand; `own=True`: the crewman's hands do what the guard says.

Fixing a move: `moves.amend(move, {4: {"handR": …}})` changes only the frames you name. `mounts.clear_of(f.moves["attack"])` makes a rider's cut a sweep past the beast instead of onto its neck. On the march give `elbowR=(-0.55, 1, -0.5)`, or the elbow sticks out. `moves.beside(moves.way_down(guard, thick))` lays the weapon next to the fallen, inside the picture. `f.spill` and `f.blur` below 1: less blood for the small, a shorter streak for fast blades.

Clothes: tie coats, vests and collars with `f.skin(TORSO, …)` and call `sleeves`: `shoulders.Yoke` then sews them together at the armhole. A vest over a coat goes through `over(f, …)`. Under a short cape, `hood(…, low=-15.5)` ends the hood inside its collar. `hood(f, h, mat)` makes mail from `mail()` and a sewn hood from any cloth, and `tuck` presses the skin, ears and side beard under it (long ears stay out). A metal plate that follows the shoulder goes through `kit.of_plate`: the shape without folds. `kingdom.bloodied` is linen with blood soaked in. `loose=True` stands off the brow with soft folds, `loose=2` hides the face.

Hoods of real cloth: `cloth_hood(f, h, mat, …)` (`hood.py`) in place of `hood`. Two flat halves are cut (`outline`), sewn along crown, back and throat, and fall over the head and the clothes by cloth simulation; call it after the clothes and the hair. `deep` stands out over the brow (above 0.5 it shades the eyes, beyond 1 the brim also comes down over the brow, below 0 it frees the face), `point` and `tail` shape the back, `throat` opens it below the chin, `cape` is the length over the shoulders, `stiff` 1.6 is heavy wool, 0.9 thin cloth and 0.35 a rag, `thick` the edge one sees, `rag` wears the edges and adds tears, patches and threads, `bare` lets long ears through, `helm` lays the crown flat for a helmet or cap over it (on the board only with one, or the brow comes through). One fall takes 10 to 60 s and is kept in `art/falls`, which goes into git and to the farm: two computers, and sometimes one computer twice, lay the folds differently. So after a change of the cut or of the clothes under it, build the unit here once (`art/check.py UNIT` for the board, a quick card for the squad: `--only card --samples 4`), look at every face, and commit the new falls before the farm draws the finals. Falls that nothing uses any more can be deleted.
Faces: the measure `fair` (0 to 1) gives a smooth face with a small mouth and a slender neck; `Head.plait` braids real hair along a line. `mouth` opens the lips, `snarl` pulls them back, and `orcs.teeth` fills them. Give every squad its own people: orcs, dwarves and elves draw faces, skin and beards from a number of the squad's own (`kin`). Legs: a negative pitch in `claws` swings a bird's feet forward.

Hair and fur: `clay.surface` always gives normals that point out of the body, so `n.y > 0` is the back and `n.z > 0` the top. On a sculpted skin or head `fur` uses half the `lift` you tell it; on tubes and cloth all of it. A hat carries `o["room"] = (rx, ry, middle y, from, to, top)` in centimetres of the head, and `Head.add` presses the hair under it: put the hat on after the hair.

### Heads near by

Cards (`kit.fine`) have heads of their own; the board keeps the simple ones. Never let a change for one reach the other.

- **Head:** a faction's list `FACES` holds measures for `heads.face`. `heads.someone` turns one into another person of the faction for each place on a card, with one of twelve `KINDS`, so three faces differ. A new script needs a line in `heads.KIN`. `her=1.0` makes a woman: brows, lids, lips, jaw and chin follow from it, so don't make them small by hand as well.
- **What people notice first:** a jaw with an edge, a pointed chin, hollow or puffy cheeks, pressed lips. The lower edge of the jaw is as round as a finger, the chin a broad pad, and the throat runs into the jaw in a curve (the last `melt` of `head_shape`).
- **Mouth:** `heads.warp` puts the mouth a third of the way from nose to chin, on skin, lips and beard alike; beards are still laid out on the face as it was built. `jaw_drop` (0 to 3.2 cm) opens the jaw round its joint: a tall dark oval, neck and upper lip stay. Teeth are yours to place.
- **Hair:** `h.hair(…)` for short hair; `mane(f, h, colour, length, style=…)` for long hair, with the styles `open`, `half`, `front`, `tail`, `braid`, `short`. `under_hood` is a braid that comes out of a hood. Hair goes on before the hat.
- **Headpiece:** 1. Sculpt the crown with its seams, folds and dents, grow it with `over_skull`, hollow it with `crown`. 2. Lay bands, stitches and rivets ON it with `Skin`. 3. Set `o["room"]`, just inside the crown. 4. A helmet gets `o["strap"]`, the colour of the strap under the chin. Add it to `hats.py` and run that.
- **Look:** `art/still.py -- unit:place --samples 8 --hat` draws one head. Judge it twice: enlarged where two things touch (hat and hair, strap and beard, hood and cheek, collar and throat), and at 300 pixels, where one must see at once whether it is a man or a woman.

`engines.serve`: a crewman who stands beside the machine rolls it from there with a bar. `engines.mate(f, other, pose, at, …)` puts a second person on it with moves of their own; `engines.heave(f)`, called after `serve`, makes the crew work with the whole body. `f.thrusts` may be a number, the width of the streak in metres.

Rules of thumb: a beast's hind feet stay behind its hips when it crouches or falls, or the knee comes out through its back; what is thinner than the grid of a sculpt (the end of a tail) is a `tube`; a weapon must not point at the camera or lie along the arm (in the guard, tilt it back and hold it away from the body); a mane or cloak must be one calm colour, or it turns to noise; the side's colour should cover a fifth of the fighter or more; build a rider or crew member standing at the middle, only the pose puts them in the saddle.
