# Real ground for a battle
Measured heights become the land of a mission: hills nobody can climb, slopes, valleys, passes, rivers, all where they are.

## In five steps
1. **Look at the place** (the second pair of numbers is the width and height in km):
   `S/short.sh python3 -B tools/geo/look.py 24.905 73.70 12 14 S/geo/look/<name>.png`
   Hills in relief, blue lines where the ground gathers water, a grid of km, lat and lon. Read your places off the grid. A trailing number turns the map.
2. **Write the recipe** `tools/geo/places/<name>.json` (below).
3. **Cut the land:** `S/short.sh python3 -B tools/geo/land.py <name>` writes `js/lands/<name>.js` and the picture `S/geo/land-<name>.png`: on the left the measured ground, on the right the land of the game with the numbers of the tiles. It says where every mark lies and whether some ground cannot be reached. Repeat 2 and 3 until it is right. Never edit `js/lands/<name>.js` by hand: the next cut would overwrite it.
4. **Use it in the mission:**
   ```js
   import country from '../lands/haldighati.js';
   const LAND = country.with({ starts: [country.marks.Pass, [9, 9]], soil: [1.12, 1.12, 0.52], woods: 'hills' });
   export const haldighati = { land: LAND, ... }
   ```
   or only `land: 'haldighati'`. Places are tiles on the 72-tile square, without `O`, as before.
5. **Test it:** `S/short.sh node tools/tests/land.mjs <name>`, then the tests of the chapter. `node tools/tests/land_ai.mjs <name> 600 <lat,lon> <lat,lon>` lets two computer players fight on it.

## The recipe
```json
{
  "title": "Haldighati and the plain of Khamnor, June 1576",
  "centre": [24.9035, 73.7030],
  "km": [6.0, 7.0],
  "north": 0,
  "steep": 12, "slope": 6, "above": 30,
  "marks": { "Pass": [24.8922, 73.6978] },
  "road":  [{ "name": "the pass", "line": [[24.8725, 73.685], "Pass", [24.934, 73.7075]], "follow": "easy", "clear": 5 }],
  "river": [{ "name": "Banas", "line": [[24.9205, 73.6733], [24.93, 73.7195]], "follow": "valley", "width": 3, "ford": [[24.912, 73.7055]] }]
}
```
**A place** is `[lat, lon]`, or the name of a mark, or tiles as text `"36, 20"`, or a way from a mark in tiles as seen on the screen: `["Pass", 4 to the right, -6 down]`.

| Word | Meaning |
|---|---|
| `centre`, `km` | the middle of the box; its width and height. A battle is 85 tiles wide and 99 high: keep the proportion 6 to 7, or one direction is squeezed |
| `size` | `[60, 70]` unless told otherwise (half the width and height in steps of the grid; `[78, 90]` is a land of 110 by 127 tiles) |
| `north` | where north points, in degrees clockwise from the top of the screen. 0: up. 45: north is the grid's own north (smaller y), so that `fort()` with sides n, e, s, w stands square to the compass |
| `across`, `down` | squeezing: `[[from km, to km, room]]`, counted from the centre to the right, or down. `[[-3, -1, 0.4]]` gives that strip 0.4 of its share, `[[0.5, 1.2, 2]]` twice its share. The rest fills the land. Recorded in the land file (`across`, `down`: km, steps, metres to a tile) |
| `stretch` | `[east-west, north-south]`, before the turn: `[1.8, 1]` makes everything 1.8 times wider from east to west, for a narrow plateau with `north: 45`. `km`, `across` and `down` then count stretched km. Slopes are still judged by the true ground. Recorded in the land file |
| `steep`, `slope` | from how many degrees on nobody can walk (15), from how many on it is a slope with scrub (8). The measured ground is smooth: 12 is often right |
| `above` | ground more than so many metres above the valley it drains to is closed too: makes high, rough country a hill and keeps the valleys open |
| `valley` | the catchment in square km from which a hollow counts as a valley for `above` (0.25). Smaller: more side valleys stay open |
| `narrow`, `pocket` | gullies narrower than 3 tiles are closed; ground smaller than 250 tiles that cannot be reached is closed |
| `open`, `shut` | ground that is open or closed whatever the heights say. Shapes: `{"line": [...], "width": 6}`, `{"area": [three or more places]}`, `{"at": place, "r": 5}` |
| `level` | `{"area": [...], "to": 580, "cut": true}`: the height of ground that has changed since (modern lake, dam, quarry); `cut` only lowers |
| `river` | `line` in the direction it flows; `width` in tiles: as narrow as the fighting allows, 2 to 3 for a small river, or its bends disappear; `ford` places, `fordwide` (7); `bed`: `"dry"` for a stream without water; `bank` (1.2) |
| `upper` | `{"of": "nesari", "at": -2, "band": 3}`: above that step down the screen (0 is the middle) lies another place, cut from its own recipe of the same `size` and `km`; a closed strip lies between them. `at()` and `where()` count for the lower place only |
| `lake` | shapes of standing water, such as a tank |
| `road` | `line`; `clear`: so many tiles are always open along it |
| `follow` | for rivers and roads, between the places given: `"valley"` keeps to the lowest ground, `"easy"` to the easiest walking. Without it: straight lines, for a course known from an old map |
| `forest`, `field`, `town` | shapes: dense wood, ploughed plots, bare ground without trees for your buildings |
| `woods` | which trees grow there: `"hills"` (neem, sal, palash, banyan: Rajasthan), `"coast"` (palms, mango, bamboo: Odisha), `"plains"` (neem, peepal, wild date: Punjab) |
| `trees` | share of tiles with a tree: `{"edge": 0.1, "hill": 0.07, "slope": 0.4, "plain": 0.02, "forest": 0.62}`. `soil`: `[r, g, b]`, the colour of the earth |

Rivers move: compare the blue lines with an old map before you trust them, and write in `docs/places/` what is measured, squeezed, guessed.
The game's water is made for rivers that run more or less from left to right on the screen; one that runs down the screen or splits round an island needs a word with the agent who draws the land.

## What the land gives the mission
`at(lat, lon)` to tiles, `where(x, y)` back, `marks`, `road(name)`, `river(name)` (rows of points), `kind(x, y)`, `height(x, y)`, `open(x, y)` (below 0 where one can walk: use it with `know(g, (x, y) => land.open(x, y))`), `north`, `metres`.
`with({...})` changes: `starts`, `soil`, `woods`, `sights`, `roads`, `keep` (added to the crags), `grow`, `earth`, `trees: { edge, hill, slope, plain, forest, crags }` (share of tiles).
Wells, carts, hay and animals are strewn as before; steps at the river, stone tanks and hero stones stand only where the mission sets them in `sights`: `['ghat', x, y]`, `['pond', x, y]`, `['herostone', x, y]`.
On the map, for the rules and painters: `map.steep, high, relief, shade, wash, bank, flow, rivers, north`. The water is painted along the smooth course (`wash`), not along the tiles. Steep ground is closed for everybody, also after its trees are felled; nothing can be built there, so walls may end at a crag.
A game saved on another version of the ground is refused politely.
