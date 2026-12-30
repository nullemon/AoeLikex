# Boats that break, part 2 (order 18, part B)

31 December 2026, laptop. Made on Version 110 (`8663d32f`). **Nothing is in the game; it waits for the owner's yes.** Film: `docs/moments/boats2.mp4` (51 s, no sound): each of the nine boats once, in the running game on the sea off Odisha.

## What there is
| Boat | Sails set | Sails furled | |
|---|---|---|---|
| `fisher` (Fishing Boat) | `fisher_lost` | | new: does not break; she fills, tips over, shows her bottom and is gone, two paddles drift |
| `bachari`, `kosa` | `_lost` | | made again |
| `galbat`, `rivghurab` | `_lost` | `_lost_furled` | made again, furled is new |
| `ghurab`, `cholaship`, `englishship`, `dutchship` | `_lost` | `_lost_furled` | new |

15 sheets, each 8 directions with 6 pictures, pixel 1.0, packed by `boatlost.py` as before. All are 2048 wide, the highest is 3211.

**To put in:** the sheets from `docs/handover/boats/` into `assets/sprites/`; the entries of `manifest-entries.json` under `units`; then `git apply docs/handover/boats/boatview.patch` (it changes `js/boatview.js` and `js/moments.js`), and `tools/stamp.py`. **Sheets and patch belong together:** the old code shows only `_lost`, and for the galbat that is now the one with the sail set.

## What the patch does
- **It repairs a fault of 110:** the boats of the Boat Yard are called `warboat`, `rivergalbat` and `gunghurab`. The game looked for `warboat_lost`, which does not exist. For the War Boat I saw it in unchanged 110: it still sinks the old way. For the other two the reason is the same in the code; I did not watch them in 110. With the patch all three break.
- A boat breaks with her sails as they were last seen: furled at rest and between two shots, set while she sails. The galbat fights with hers furled.
- The breaking pictures are sent for at 70 % health. Before, the code only asked whether they were there.
- The Fishing Boat gets small rings and no column of water; the longest ships get wider rings.

## Good
- All eight directions are made for themselves; the light comes from the right side.
- Nobody is on board in these pictures, the men swim off. No flame, no smoke, no sign of any faith.
- Every sheet looked at and checked by number: 48 pictures each, no side over 4096, no other entry of `manifest.json` changed. `boatview.patch` applies cleanly to 110.
- In the running game without a script error: the nine boats of the film; War Boat, Galbat and Fishing Boat in one more direction each; a Ghurab that fires and is lost between two shots.

## Weak
- **The English, Dutch and Chola ships and the `ghurab` are not in the game at all**: no unit, no pictures afloat. Their sheets are ready but have no use until those ships come. For the film I made a few pictures of them afloat; those are not in the handover.
- Memory: the English and the Dutch ship take about 25 MB for each sheet while they are used; all 15 sheets together would be 215 MB. Only the sheets of boats that are hurt or lost are loaded.
- The ropes vanish in the moment the hull cracks, and the masts in the last two pictures of the larger ships, as in 110.
- When a boat with crew changes to the empty broken one, the men disappear from the deck and swim beside her; no picture shows the jump.
- `bachari` and `kosa`, direction 3: the tip of a thin shadow on the water is cut off by a few pixels.
- A game saved while a boat goes down and opened again no longer knows how her sails were: they are then set (galbat: furled).

## Not tested
A sea battle with many boats, speed, phones, a real match by hand, saving while a boat sinks, every direction in the running game (in the pictures themselves all eight directions of all 15 sheets were looked at), sound, other colours of owners. The game's own test suite was not run.

## Scripts
- `tools/blender/boatlost.py`: all nine boats; new: single pictures, `join:<kind>`, `_furled`. The mirror is gone.
- `tools/blender/packwin.py`: only for Windows, where the lock of `core.manifest` does not exist.
- `tools/blender/moments/boats2.js`: the scene of the film.
