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
- `tools/blender/render_sprites.py`: builds every model in Blender and renders the sprites
- `docs/characters.md`: planned factions, heroes and units for all five ages

## Re-rendering the art

Sprites are rendered from 3D models with Blender, eight directions per unit (five rendered, three mirrored). Parts painted magenta become the player's colour in the game.

```bash
pip install bpy pillow numpy
```

```bash
python tools/blender/render_sprites.py assets/sprites all
```

Replace `all` with names such as `spearman town tree0` to render only those.
