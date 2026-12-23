# Age of India

A real-time strategy game set in Indian history, starting with the rival kingdoms of c. 600 BCE. This first version is one skirmish map: Magadha (you) against Kosala (computer).

## Play

The game is plain HTML and JavaScript with no build step. Serve the folder and open it:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000 in a browser. It works with mouse and keyboard or touch.

## Layout

- `index.html`, `css/game.css`: page and interface
- `js/data.js`: every unit, building and cost
- `js/game.js`: simulation (orders, combat, economy, fog of war)
- `js/map.js`: map generation and pathfinding
- `js/ai.js`: computer opponent
- `js/render.js`, `js/sprites.js`: drawing
- `js/input.js`, `js/ui.js`, `js/audio.js`: controls, panels, sound
- `assets/sprites/`: rendered sprite sheets and `manifest.json`
- `tools/blender/pixel_art.py`: pixel-style models and sprites (the current art direction)
- `docs/characters.md`: planned factions, heroes and units for all five ages

## Re-rendering the art

Sprites are rendered from 3D models with Blender. Parts painted magenta become the player's colour in the game.

```bash
pip install bpy pillow numpy
```

Units come from `tools/blender/pixel_art.py`. This rebuilds the named units (all seven if none are named) and updates `manifest.json`; allow about 45 minutes for all:

```bash
tools/blender/render_all.sh /tmp/render swordsman elephant
```

Buildings and scenery are in `bld_hall.py`, `bld_military.py`, `bld_animals.py`, `houses.py` and `scenery.py`, using the shared `kit.py`. Render one, look at its `_view.png`, then install everything in the folder:

```bash
python tools/blender/bld_military.py /tmp/buildings barracks
```

```bash
python tools/blender/kit.py /tmp/buildings install
```

`python tools/pixel_demo.py` refreshes the previews in `art/pixel`. Each unit's sheet ends with `die` (the fall) and `rot` (blood pool, decay, skeleton); the timing is at the top of `js/sprites.js`. A second or third look for a building is a sprite with 2 or 3 after its name, such as `house2`. 

The ground is painted by `js/ground.js` from the seamless textures in `assets/ground`, made by `ground_tex.py` (grass, dry grass, earth, forest floor, sand, riverbed, water). The small plants and stones on it come from `decor.py` and are installed like the buildings:

```bash
python tools/blender/ground_tex.py assets/ground grass
```

`render_sprites.py`, `art_units.py` and `tools/import_art.py` made the older art. Do not run them: they would overwrite the new sprites.
