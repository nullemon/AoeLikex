# Part 8: how the rules wait for the pictures

For the first account and the laptop. The rules are in the game, but **nobody online sees a new thing before its own pictures are in `assets/sprites/manifest.json`**: not the player, not the computer. Then it appears by itself (`js/standins.js`). A whole match and every battle of the campaigns play exactly as before until then.

**To try it now** on your own computer: `python3 tools/serve.py`, then open the game with `?standins` in the address. Each new thing borrows the pictures of a like one. This works only on `localhost`.

| Thing | Name in the files | Size | Borrows now | What to know when drawing |
|---|---|---|---|---|
| Weapon Smithy | `smithy_a2`, `_a3`, `_a4` | 3x3 | siege yard | a first draft with its script lies in `new/smithy` |
| House of Healing | `arogya_a3`, `_a4` | 3x3 | Vidyapitha | |
| Rest house | `sarai` | 3x3 | market | belongs to nobody: no flag and no cloth in a colour |
| Bamboo fence | `fence` (16 joints as `wall`), `fence_end` | 1x1 | wooden palisade | one look for all ages; lower than the palisade |
| its small gate | `fence_gate_x`, `fence_gate_y`, and `_open` | 3x1, 1x3 | gate of the first age | the middle tile is the way through |
| Javelin thrower | `javelin` | man on foot | spearman | throws: the same sheet of movements as the archer |
| Vaidya | `vaidya` | man on foot | villager | `guard` is what is shown while he heals: bent over the wounded, with his bag |
| Battering Ram | `ram` | engine | Rathamusala | pushed by men, no animal; `attack` is the beam going forward |
| Caravan | `caravan` | cart | grain cart | only `idle` and `walk` are needed; the running pair of oxen comes from `ox` in js/life.js |

**Button pictures** (`assets/ui/i_<name>.png`) of the later steps of the smithy: `temper`, `watered`, `heads`, `narrow`, `helmets`, `footmail`, `horsecloth`, `horsemail`, `armguards`, `scales`, `plates`. When one is there, take its `pic: '...'` out of `js/improve.js` and add the name to `SIGNS` in `js/fresh.js`. As long as `pic` stands there, that step is not offered online.
