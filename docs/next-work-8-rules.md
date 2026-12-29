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

## Part C and the rest of B (no pictures needed)

| what | where | test |
|---|---|---|
| C1 row of everything in training and study | `js/works.js`, `css/works.css` | `works.mjs` |
| C2 page "Your kingdom" (menu, and the small panel of Enter) | `js/almanac.js`, `css/almanac.css` | `almanac.mjs` |
| C3 speed: slower, normal, faster, very fast; remembered | `js/main.js` | |
| C4 clear colours for red-green blind people | `js/eyes.js`, `css/eyes.css`, `docs/colours.md` | `eyes.mjs` |
| C5 why a button is dark; missing price red; the hint begins with what is missing | `js/ui.js` | `ages.mjs`, `houses.mjs` |
| B3 shortest distance, 3 steps (`near` in `js/data.js`) | `js/game.js` shortest, tooClose | `near.mjs` |
| B4 higher ground | `js/highground.js` | `highground.mjs` |
| B5 an unfinished building gives back what is not built | `js/game.js` cmdGiveUp | `giveup.mjs` |

For whoever paints the land (part D): men can walk on the foot of a hill, but the picture hardly shows that it rises. So B4 counts only beside the large hills. If walkable slopes are painted as slopes, widen `slopes()` in `js/highground.js`.

Medium: once the ram has its picture, the opponent sends slightly smaller armies (`richer` in `js/ai.js`), because every soldier of his is worth more by the smithy, the rams and the caravans.
