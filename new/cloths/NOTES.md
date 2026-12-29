# Cloths in the colours of the sides

- `<building>.png`: the cloth, one for each picture of a building. `entries.json` gives the same w, h, ax, ay and pixel as the building, so the layer goes at the same place, over the finished picture. The buildings themselves are not changed. No torn or wet ones: the game does that itself.
- Magenta is the colour of the side, as everywhere. The half transparent dark pixels are the shadow which the cloth throws on the building. In the first age: plain cloth with an undyed border, no gold.
- The four views of the dock (`dock`, `_l`, `_u`, `_r`) and both gates, open and shut, have their own layers.
- Overview of all in four colours: `all.jpg`. The first five without and with cloths: `look.jpg`.
- Hall and Royal Hall: fewer cloths, windows and lattices free, as wished.
- Colour share: most buildings 7 to 13 %. Less: the third age's gate_x 5.8 %, the stone gates of the fourth age 4 to 5.5 % (there is little roof), the Sarai 3.4 %.
- **Sarai**: first it was to have no colour, because it belongs to nobody; the newest answer names it. The layer is there; leave it away if the Sarai has no owner.
- The model of the Siege Yard was not kept anywhere I could find. Its cloths lie on a simple roof measured from the picture and keep clear of the great beam.
- The fifth look of the gates (`gate_*_a5`) has banners on its towers (about 5 %); before it had no colour at all. Not there: the small flags for the Great Stupa.
- Tried in the game with `js/cloths.js` of the branch `claude/vigilant-bell-0fwbxz`: fourteen kinds of building, all four ages whole, the third also hurt: `in_game.jpg` (the ground is black only because time stands still in the trial). Not tried: the docks, the open gates, the fifth gate, Smithy, Arogya and Sarai.
- Script: `tools/blender/cloths.py` (helper), `cloths_plan.py` (what hangs where), `cloths_pack.py` (pictures).
