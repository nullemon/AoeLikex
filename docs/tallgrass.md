# Tall grass

The owner's wish (26 December): tall grass in some places of the land that moves when people or horses go through it, and lies crushed where many have gone. On 28 December: what has fallen stays down, it never stands up again; and one man alone already lays it over.

## What it is
- Stands of **kans** (Saccharum spontaneum, the silver-plumed grass of Indian river banks and sandbanks), green **meadow** grass and dry **straw** grass. Kans keeps to the water; away from it the wet east and south have meadows, the Punjab and the Deccan straw; dry hills and thorn country have a little by the water only, snow none (`COUNTRY` in `js/tallgrass.js`).
- Only for the eye. It changes no way, no speed, nobody's sight and no battle: `tools/tests/tallgrass.mjs` plays the same match with and without it and compares every number. No animal is harmed; cattle, deer and fowl walk through like everyone.
- Never on water, bare earth, sand, rock, a road, a field, a tree, beside a well, a cart, resting cattle or a holy tree, nor on the ground of a town: in real country only on open ground (`.` of the land), in an open match not near the two halls, and nothing is drawn within some tiles of any house the player knows.

## How it works
- `meadow(map)`: cheap, tile by tile, from the land alone (soft hills of chance, nearness of water, the country). `tallGrass(map)`: every clump, sifted finely; the same for the same land every time, also in a saved game.
- How tall: meadow and straw grass reach a man's waist and a horse's belly; the plumes of kans stand above a man's head. Men wade in it, only riders and elephants stand clear.
- `Trodden` (`game.trod`): the game's memory of feet, a grid of four points to a tile. Whoever moves presses only what is under his feet, so a single file leaves a lane half a tile wide; an elephant, a chariot and a gun tread a broader one. A man counts 1, a horse, a chariot and a gun 3, an elephant 5. From 0.42 the grass is half down, from 0.86 flat: one man lays it over, two in the same lane press it flat. Each clump gives way a little sooner or later than its neighbour, so that the rim of a trail is ragged and a broad trampled belt keeps stalks standing in it. Each point also remembers which way the last feet went, and the flat grass lies that way. It stays so for the whole battle and in saved games (`grass`, whole numbers); a game without it opens with its grass standing.
- `TallGrass` (`renderer.tall`): each clump shows one of 20 rendered pictures: 8 of swaying (a slow wave runs over every stand all the time, quicker as the wind of `js/weather.js` rises; in a storm gusts lay the grass over as they pass), 3 bent to the left and 3 to the right while a body is near (it leans away from him, and the way he goes; harder for a horse or an elephant and for whoever hurries; then it swings back), half down to the left or right, and flat in four directions. Clumps are drawn among the people from the back to the front; of a clump somebody is wading through, the near half is drawn once more just after him, over his legs. Shadows lie on the ground under everything. From far off only a part of the clumps is drawn, and no shadows. Under the fog the grass stays as it was last seen.
- Pictures: `tools/blender/tallgrass.py` (three kinds, five clumps each, all states), packed to `assets/sprites/grassland_<kind>.png` and `grassland.json`. Without these files the game runs as before, without tall grass.

## Joined with the game of 27 December: what was changed
- Heart of a stand: about half as many clumps (every spot is still covered several times over); shadows only under one in two of them.
- The sheets are kept ready at the size of the screen while the zoom rests, so that a clump is only copied.
- Where pictures take long (above 26 ms) the grass slowly gets thinner, down to two fifths, and loses its shadows; it comes back when there is time (`rich`), as the rain does.
- Wet: in the rain it gets darker in three steps, like the trees. Before, dry grass glowed in the storm at the Hydaspes.
- Plumes of kans before somebody the player can see are drawn thin, so that no foot soldier, friend or enemy, is lost in them.
- None on the stone, gold and fruit that every match now lays down near the halls, once the player has seen them.
- Cost, measured with 300 people on a computer without a graphics card: the game's own work about 1 ms a picture; the painting, which a graphics card would do, on top: 2 to 8 ms of about 40 to 50 with all the grass in the four greenest battles, 2 to 4 ms when it has thinned itself. Most of the 69 battles have next to no tall grass. Not measured on a real graphics card.
- Build a Map (`js/mapmaker.js`) shows none while the land is painted; it grows when the map is played.
- `tools/tests/grass.cjs` takes the pictures; `tools/tests/single_course.mjs` for 240 s of all 69 battles: the same numbers with and without.

## Sources
- https://en.wikipedia.org/wiki/Saccharum_spontaneum (kans grass: riverine, colonises sandbanks, silvery plumes after the rains)
- https://en.wikipedia.org/wiki/Terai-Duar_savanna_and_grasslands (the tall grasslands along the foot of the Himalaya)

## Not built, only thought of
- Hiding: men lying in tall grass seen only from near (an ambush rule). It would change battles, so it is left to the owner.
- Grass that is burnt or grazed.
