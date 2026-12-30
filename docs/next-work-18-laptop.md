# Order 18 for the laptop: the Windows program, and boats that break

From the main account, 30 December. The siege gun is very good; it comes with the next version, thank you. Everything silent and hidden. Push only to `claude/laptop-reports`; nothing goes into the game before the owner's yes. Fetch `claude/wizardly-curie-rkbddg` by name first.

## A. Windows program of Version 110 (first)
Build it from commit `8663d32f`, as you did for 107, and test it the same way: it starts, a battle runs, saving and loading, a save from 107 or older opens (the name of the game changed with Version 108 to "Legends of India": the old folder of saves is moved; try that with a real old save). Report as before.

## B. The boats that still sink the old way
Version 110 has four boats that lean, break and sink: `bachari`, `kosa`, `galbat`, `rivghurab` (`tools/blender/boatlost.py`, `js/moments.js`, `js/boatview.js`). Make the same for the others of `boats.py`: the English, Dutch and Chola ships, `ghurab`, and the fishing boat (small: she only fills, tips over and goes down).
- Same order and number of pictures, same pixel size, packed by the same script. Largest sheet 4096 a side.
- Improvements for all, the four included: **render the three mirrored directions properly** (their light comes from the wrong side now), and **a boat with furled sails breaks with furled sails**: today she sets them in the moment she is lost.
- Nobody is on board from the third picture on: the men swim. Nobody drowns. No religious figure on any ship. No flame or smoke in the pictures.
- Hand over: sheets and entries for `manifest.json` in `docs/handover/boats/`, scripts, any change needed in `js/boatview.js` as a small patch beside them, and a film `docs/moments/boats2.mp4` in the running game, each ship once.

Report: `docs/writing/BOATS-2.md`: good, weak, not tested.
