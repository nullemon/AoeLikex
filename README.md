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
- `tools/blender/render_sprites.py`: older models, being replaced
- `docs/characters.md`: planned factions, heroes and units for all five ages

## Re-rendering the art

Sprites are rendered from 3D models with Blender. Parts painted magenta become the player's colour in the game.

```bash
pip install bpy pillow numpy
```

The pixel-style art (four foot units and the house) comes from `tools/blender/pixel_art.py`. All eight directions are rendered, so shadows always fall the same way. This rebuilds the named units and updates `manifest.json`:

```bash
tools/blender/render_all.sh /tmp/render swordsman spearman archer villager
```

```bash
python tools/blender/pixel_art.py /tmp/render house
```

`python tools/pixel_demo.py` then refreshes the preview in `art/pixel`. Each foot unit's sheet ends with `die` (the fall) and `rot` (blood pool, decay, skeleton); the timing of the decay is at the top of `js/sprites.js`.

Horseman, chariot, elephant, the other buildings and the scenery still use older art from `tools/blender/render_sprites.py` and `tools/import_art.py`. Do not run those for the units and building listed above: they would overwrite the new sprites.
