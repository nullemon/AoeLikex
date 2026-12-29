# The faces of the soldiers in HD (`docs/next-work-11-laptop.md`, thread "City market")

`faces/<type>.png`, 192 x 192, transparent, smooth, one dark outline. `look_faces.jpg`: six of them at 192 and at 44; `faces_<n>.jpg`: all of them.

- **The men** are made with `portrait.py` and `busts.py`, like the 135 leaders, so that both look like one family. Everybody has a face, dress and headgear of his own, after his figure in the game.
- **Horses, elephants, cannon, siege machines and the cart** are the game's own models, seen from near.
- **The owner's colour** of the game is red here: these are single pictures, the same for all sides. If the panel shall tint them, say so.
- **caravan**: the driver and his hooded cart, no oxen in the picture (the owner wanted no cattle in the pictures of the market).
- No animal skins, no gods, no sacred signs. The physician holds a mortar with herbs.
- Tool: `new/tools/faces.py`, belongs in `tools/blender`. It needs `siege*.py` and `newcarts.py` of this branch. `python3 tools/blender/faces.py <outdir> <type>`: half a minute each, one type for each call.
