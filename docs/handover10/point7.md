# Point 7: cloths in the player's colour, a layer over the building

## Done

- `js/cloths.js` lays the layer over the picture of a building: in every age, dry and wet, whole, battered and broken, while the look of a hurt building fades into the next one, and on gates, which are drawn in strips. It is dyed like the buildings (magenta becomes the player's colour) and darkened by the rain like them.
- On building sites and ruins nothing hangs.
- On a hurt building each cloth is looked at by itself: when the wall behind it has fallen, the cloth is gone too. The laptop can also give three pictures of its own: whole, battered, broken.
- The layers stand in the group `cloths` of `assets/sprites/manifest.json`. They are fetched with the houses before a match. If one cannot be had, the match begins all the same.
- `docs/cloths.md` tells the laptop how the files must look and where they go.
- No layer has been put into the game. The branch of the laptop has none yet.

## Tests

`node tools/tests/cloths.cjs` makes its own small layers while it runs.

- Without layers 65 pictures are the same, point for point, as in the untouched copy of the beginning: barracks, house and gate in four ages, whole, battered and broken, dry and wet, building sites and ruins. For this the ground is painted plain and the clock stands still, because the game paints the ground bit by bit as time allows. Nothing was changed in the painting of the ground.
- With a layer for another name nothing changes either.
- With layers the cloth is there in all states, and not on sites and ruins.
- I looked at the pictures myself: the cloth stays in its place, is dark when wet, and the fire burns in front of it.

## Not done

- The pictures on the buttons, the book of buildings and the see-through house while one chooses a place show no cloth.
- The cloth hangs still and does not move in the wind.

## Not sure

- How it looks with real cloths. Whether a cloth on a broken wall should stay is a matter of taste; the limit is `HOLDS` in `js/cloths.js`.

**Tried with the laptop's real cloths** (`new/cloths`, 102 layers, 29 December 2026; not put into the game here, they come with Version 95). Every entry has the same foot point as its building and the size of its file. Seen in a real match of the fourth age: both gates, one open and one shut, the dock, Siege Yard, Elephant Yard, Barracks and Royal Hall, in red and in blue. All of them sit right: `cloths-real.jpg`. Not seen: the fifth gate, the other three views of the dock, Smithy, Arogya and Sarai.
The entries lie in `new/cloths/entries.json` and name the files without `cloth_` in front. They go into the group `"cloths"` of the manifest, and each `"file"` must become `cloth_<name>.png`.
