# The wide country round the battles

The owner's wish of 26 December: the field of each battle stays as it is, but the map is really big, with room for villages, a growing population and an army.
The owner, 27 December: still too small. A battle is now `huge`, 52,896 tiles (152 steps to each side, 174 up and down), or `vast`, 60,912 (162, 188; Chittor). The three smaller sizes are those of open matches: small 25,864 tiles (106, 122), medium 35,216 (124, 142) and large 47,808 (144, 166). The fields alone have 8,400 or 14,040. In Age of Empires II the maps go from 14,400 tiles (two players) to 57,600.

A battle is **medium** unless its recipe says otherwise. **Small** are sieges, night raids, last stands, passes and single forts, where the player raises no village outside. **Large** are the great field battles with several camps or long marches: Panipat 1556, Khanwa, both battles of Tarain, Kalinga, the Hydaspes, Raichur and Palkhed.

## How it is made
1. `python3 tools/geo/land.py <name>` cuts the field from its recipe `tools/geo/places/<name>.json`, as before. It writes the land file anew and so drops the wide country.
2. `python3 tools/geo/bigland.py <name>` reads the finished field, cuts the country round it from the same measured heights at the same scale, and writes `far` and `base` into `js/lands/<name>.js`, a picture into the cache of heights, and the last part of `docs/places/<name>.md`.
3. js/bigland.js sets both together when a battle begins.

## Numbers
- `O` in js/missions/kit.js: where the corner of the 72-tile square of a battle lies in the map. It is 120 for every size and nobody should write the number: all wide lands lie in one grid of 350 by 350.
- `land.base = [x, y]`: the middle of 25 by 25 open tiles in the coordinates of the battle. A third number is the half width where only a smaller square was free: `[x, y, 8]` is 17 by 17. It is never more than 90 steps from where the player begins and never nearer to the enemy; where there is no such place, or the battle is a last stand, there is no `base`. Two are set by hand against these rules: kumbhalgarh (`[75, 41, 6]`, inside the walls of the fort, on the field itself) and lasthunt (`[47, -14]`, 93 steps away, half of it on the field, nearer to the enemy). dewair has none: rock of the field itself closes the end of the pass where the player stands. On the map: `map.base`, or `O + x`, `O + y`. `land.base2`: the same for the second battle on a land whose player begins elsewhere.
- `land.foe = [x, y]` (`map.foe`): the middle of 25 by 25 open level tiles outside the field for the enemy's camp, on his side, 60 to 110 steps on foot from the player's hall. `land.foe2`: for the second battle of a land.
- `map.core[k]`: 1 on the field of the battle.
- Trees and rocks of the country are `far` and have ids from 1,000,000 on.

## The enemy keeps to the field
Plans of battles were written for a land that ended at the edge of the field. So a troop of the enemy that is sent beyond the edge goes to the edge (`held` in js/bigland.js), unless somebody or something of the player's is out there, or it flees. Whoever has followed somebody out and has had nothing to do for three seconds goes for the nearest of the player's men or back to the field (`stray`). His villagers take no tree of the country. A battle that wants its men out there sets `u.roam = 1`, or gives them a `post` out there, or puts them there from the start. `put` and `raise` of js/missions/kit.js keep whoever is placed on the field, or within two tiles of it, on the field.

## Changing one land
In the recipe, all optional: `"far": { "size": "small", "base": place, "base2": place, "woods": 0.16, "villages": 6, "sea": true, "ends": ["river:start"], "steep": 18, "open": [shapes], "shut": [shapes], "nofords": true, "apart": true, "note": "..." }`.
`half`: a smaller square for a base set by hand. `shore`: the straight sides of a sea or lake drawn for the field become a shore. `bend`: a river leaves the field in a soft bend, and what the recipe drew of it beyond the edge is left out. `course`: `{ "river:start": [places] }`, the way of a river out there drawn by hand.
`apart`: two places of the battle that no way may join (a fort and the foot of its ropes); the country then belongs to the side where the player begins.
