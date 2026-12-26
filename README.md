# Age of India

A real-time strategy game set in Indian history, starting with the rival kingdoms of c. 600 BCE. There is an open match against the computer, on one of eight real pieces of India picked by chance (docs/places/regions.md), and three campaign battles: Porus against Alexander at the Hydaspes, 326 BCE, Ashoka's conquest of Kalinga, about 261 BCE, and Prithviraj Chauhan against the Ghurids at First Tarain, 1191 CE. An open match can start in Age 1, 2 or 3, and is won by destroying the enemy or by building a wonder (from Age 2) and holding the ground around it for 8 minutes. A kingdom advances at its Royal Hall from Age 1 to Age 2 (Great Empires) and Age 3 (Regional Powers); its buildings are then shown in brick and tile, then in granite and sandstone, and new units open up. Walls and gates can be built in every age. Games are kept in the browser: every minute, when the page is left, and with Save in the menu.

## Play

The game is plain HTML and JavaScript with no build step. The quick way: on Windows double-click `play.bat`, on a Mac or Linux `play.command`; a small window opens and the game starts in the browser (close that window to stop). Opening `index.html` by double-click does not work: a browser will not load the game's files that way.

By hand, serve the folder and open it:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000 in a browser. It works with mouse and keyboard or touch.

## Layout

- `index.html`, `css/game.css`: page and interface
- `js/data.js`: every unit, building and cost
- `js/game.js`: simulation (orders, combat, economy, fog of war)
- `js/map.js`: map generation and pathfinding
- `js/ai.js`: computer opponent: what to save for, which soldiers answer what it has seen, waves, retreats and raids
- `js/campaigns.js`: the list of legends and their chapters, and the progress kept on the device; `js/chapters.js`: choosing them on the start screen
- `js/missions/`: the battles, a file for each legend, with armies, landings, goals, opening and true story; `kit.js` has what they are built from
- `js/save.js`: saving and loading
- `js/bits.js`, `js/fx.js`: small things such as arrows, chips and loads; fire and smoke
- `js/render.js`, `js/sprites.js`: drawing; `js/sheets.js`: sprite sheets kept small in memory; `js/fresh.js`: never an outdated file after an update
- `js/input.js`, `js/ui.js`: controls, panels
- `js/audio.js`, `js/takes.js`, `js/around.js`, `js/music.js`: sounds, the list of recorded takes, what is heard around the view, music (HANDOFF.md, "Sounds")
- `assets/sprites/`: rendered sprite sheets and `manifest.json`
- `assets/ui/`: the carved stone interface, one set for each age. The great carvings (procession, lintel, arches, frames, pillars) are cut by `tools/blender/frieze.py` and `trims.py` on the bench of `carve.py`, as `x.webp` for fine screens and `x_1x.webp` for ordinary ones (`trims.py <renders> pack assets/ui` packs them); `hall.py` makes the walls, buttons and goods, `ui_kit.py` (title gate, small pieces), `panel.py` (icons), `field.py` (marks on the battlefield) and `letters.py` (carved words)
- `assets/fonts/`: our own letters, drawn in `tools/blender/glyphs_text.py` and `glyphs_title.py`
- `tools/blender/`: the 3D models and the scripts that turn them into pixel sprites
- `docs/characters.md`: planned factions, heroes and units for all five ages
- `docs/eras.md`: the building set of each age and the list of battles, with sources

## Re-rendering the art

Sprites are rendered from 3D models with Blender. Parts painted magenta become the player's colour in the game.

```bash
pip install bpy pillow numpy
```

The models are `people.py`, `horse.py` and `elephant.py`, with riders, chariot and mounted animation in `mounted.py`. `core.py` holds the shared scene, light and pixel steps; its `DENS` sets how fine the pixels are (sprite pixels per map pixel, 2 now). If you change it, redo all sprites and the ground so they match.

`pixel_art.py` renders the units. This rebuilds the named units (the seven of an open match if none are named; `phalangite`, `companion` and `alexander` are the Macedonians) and updates `manifest.json`; allow about 45 minutes for all:

```bash
tools/blender/render_all.sh /tmp/render swordsman elephant
```

To check a change quickly, render a few frames of one direction, then put them side by side in `look.png`:

```bash
FR=0,3,12 python tools/blender/pixel_art.py /tmp/look swordsman:1
```

```bash
python tools/blender/look.py /tmp/look swordsman:1
```

Buildings and scenery are in `bld_hall.py`, `bld_military.py`, `bld_animals.py`, `houses.py` and `scenery.py` (Age 1) `age2.py` (names ending in `_a2`), `age3.py` (`_a3`), `walls.py`, `wonders.py` and `landmarks.py`, using the shared `kit.py`. Render one, look at its `_view.png`, then install everything in the folder:

```bash
python tools/blender/bld_military.py /tmp/buildings barracks
```

```bash
python tools/blender/kit.py /tmp/buildings install
```

`python tools/pixel_demo.py` refreshes the previews in `art/pixel`. Each unit's sheet ends with `die` (the fall) and `rot` (blood pool, decay, skeleton); the timing is at the top of `js/sprites.js`. How large each unit stands beside the houses is `SIZE` in `pixel_art.py`. The collapse of a building and the remains it leaves are made by `ruin.py`; the flames by `flames.py`. A second or third look for a building is a sprite with 2 or 3 after its name, such as `house2`. 

The ground is painted by `js/ground.js` from the seamless textures in `assets/ground`, made by `ground_tex.py` (grass, dry grass, earth, forest floor, sand, riverbed). The moving river (`js/water.js`), the stones in the fords and the loose tufts, leaves and pebbles along the edges come from `river.py`; its first lines say how to run it. The small plants and stones on it come from `decor.py` and are installed like the buildings:

```bash
python tools/blender/ground_tex.py assets/ground grass
```

`render_sprites.py`, `art_units.py` and `tools/import_art.py` made the older art. Do not run them: they would overwrite the new sprites.
