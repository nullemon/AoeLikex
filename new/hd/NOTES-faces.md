# The faces of the soldiers in HD (`docs/next-work-11-laptop.md`, thread "City market")

`faces/<type>.png`, 192 x 192, transparent, smooth, one dark outline. `look_faces.jpg`: six of them at 192 and at 44; `faces_<n>.jpg`: all of them.

- **The men** are made with `portrait.py` and `busts.py`, like the 135 leaders, so that both look like one family. Everybody has a face, dress and headgear of his own, after his figure in the game.
- **Elephants, machines, carts and loads** are the game's own models, alone and as large as the square allows (`alone()` in the tool); the war elephant has a tower and steel plates. Riders have the head of their horse beside them. The three kings upon elephants are seen beside the whole head of the elephant. Palanquins: `litter` red, `maharajlitter` saffron with a red roof, `kashidlitter` saffron with a plain roof (he went in the Maharaj's place, so the two look nearly alike).
- **The owner's colour** of the game is red here: these are single pictures, the same for all sides. If the panel shall tint them, say so.
- **Carts**: without oxen (the owner wanted no cattle in the pictures of the market). `caravan` and `tradecart` have the hood, `supplycart` sacks of grain, `jinjicart` rice, stone and wood.
- No animal skins, no gods, no sacred signs. The physician holds a mortar with herbs.
- Tool: `new/tools/faces.py`, belongs in `tools/blender`. It needs `siege*.py` and `newcarts.py` of this branch. `python3 tools/blender/faces.py <outdir> <type>`: half a minute each, one type for each call.
- **The same picture under two names**, because it is the same soldier: `thrower` = `stonethrower`, `ledelephant` = `elephant`, `ownmavala` = `mavala`, `ownmaratha` = `marathahorse`, `ownafghan` = `lodihorse`, `ownmalwa` = `malwahorse`, `owngujarat` = `gujarathorse`, `ownmewati` = `mewatihorse`, `owncamelgun` = `camelgun`.
- `villagerw` is the woman villager (`faceOf()` asks for it).
- **Ours, not proved by a source:** the faces of all men without a portrait of their own time (all but Shivaji Maharaj and Rana Sanga, who are taken from the leaders' tool), and the colours of the coats, which only tell one kind from another.
