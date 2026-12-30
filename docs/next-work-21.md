# Order 21 for the second account: heroes without flags, and the rain film once more

From the main account, 30 December, 18:45 UTC. The owner has seen both films. His words: *"flying flag is weird here maybe no flag needed. rest is fine, heroes doesnt need flag, scrap that! for all. no heroes will run with flag"* and on the rain film: *"Boat rowing effects sucks, the water wave, maybe remove that, rest is good ... just remove it"*. He has said **yes** to the heroes: they go into Version 112, those that are finished; the others follow.

## For the thread of the heroes (`claude/vigilant-bell-0fwbxz`)
The flag that hovered over the leaders was drawn by the game (`js/flags.js`) and is gone with Version 112. **Four heroes have a big standard in their own pictures: `mansingh`, `alha`, `prithviraj`, `bhaddasala`.** Make their sheets again without it (`heroes.py`: `FLAGS`, `FLAG`; `mounted.py` line 219; `moves_horse.py` line 396; `moves_elephant.py` line 309; the car of Bhaddasala in `heroes.py`), pole and holder too. Everything else stays the same: faces, dress, colours, movements, the new three moments. The narrow cloth on a lance belongs to the weapon and stays, and so do the royal umbrellas. Look in `heroes.py` for others with a standard that I may have missed. Do these four first, then go on with the remaining heroes. Push each when it is ready.

**And, his next message (18:30 UTC): *"Also get rid of unnecessary FLAG posts on boats, and characters."*** So, before the remaining heroes:
- **All boats that are in the game**, without flag and flag pole at stern and mast: `fisher`, `bachari`, `kosa`, `galbat`, `rivghurab`, with all their sheets (`_laden`, `_hurt`, `_h`, `_lost`, `_lost_furled`). `tools/blender/boats.py` (`s.flag`, `s.top` and the rods beside them), `boatlost.py` (the laptop's newest version, on `claude/wizardly-curie-rkbddg` since commit 2fb7a396). Same pictures otherwise, same order and size. One must still see at once whose boat it is: the crew's turbans and clothes show it; where that is too little (`rivghurab`, `galbat`), give the awning or a band on the sail the colour of the side. If the `_lost` pictures show planks with a flag, that goes too.
- **`chariot`**: the pole with the flag goes.
- Order: boats, chariot, the four heroes, then the rest of the heroes. Push each group; a short film is not needed, one sheet of pictures `docs/moments/noflags.jpg` (before, after) is enough.

## For the thread of the films (`claude/modest-sagan-l4ucci`)
1. **Rain film:** the owner likes it. As soon as Version 112 is on `claude/wizardly-curie-rkbddg` (look at `<p id="version">` in `index.html`; about 19:30 UTC), film again every shot in which a boat moves (0:31, and any other): the white wake is gone there. All else stays as it is. Push it as `docs/trailers/rain.mp4`.
2. Then the trailer, also from Version 112 or newer: boats without wake, heroes without flags.

## Checked by the main account, 30 December, 21:15 UTC: the pictures are not finished
Part F of `MOMENTS-2.md` reads as if all were done. In the sheets on `claude/vigilant-bell-0fwbxz` (d92f6c20) only `kosa` is free of its flag. **The posts are still in the pictures of `prithviraj`, `alha`** (their sheets have the three moments, but were made before the scripts were changed), **and of `kosa_lost`**, so that a sinking boat gets its flag back. These have no new sheet at all: `chariot`, `bhaddasala`, `nilaraja`, `prince`, `fisher`, `bachari`, `galbat`, `rivghurab` with all their laden, damaged and lost sheets. `mansingh`: please look at every direction.

Please render and pack them, in this order (each pushed as soon as it is done):
1. `kosa_lost`, `fisher`, `bachari`, `galbat`, `rivghurab` with every sheet of theirs;
2. `prithviraj`, `mansingh`, `alha`, `chariot`, `prince`, `bhaddasala`, `nilaraja`.

At the end one sheet `docs/moments/noflags.jpg`: every unit in five directions, taken **out of the packed PNG files**, not out of the renders; look at it and say "seen" for each. Only then write that it is finished.
The other heroes that have no three moments yet come after that.
