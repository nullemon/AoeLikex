# The siege weapons, drawn anew (29 December 2026)

`new/<name>/look.jpg`: at the true pixels of the sheets, a swordsman, a war elephant and the old machine first, then the new one in several moments. Scripts: `tools/blender/siege.py` (parts common to all, and the men) and `siege_<name>.py`. The men are as large as all soldiers; only the machines are larger, in the model. No animal skins, no sacred signs, no toy flags.

**stonethrower**: 296 high and 355 wide standing, 517 high with the arm up. Five men: two at the winch, one with the stone, one at the release rope, the officer. Movements ready to draw: idle 1, walk 8, attack 10, wind 12.

**rathamusala**: 318 long and 232 high standing (381 long from the side). Lower than your 260: higher would make it look like a hut and less like a crouching beast, but it is one number (`G` in the script) if you want it. Scales of dark wood and bronze, a glint of eyes in the slits, six spiked clubs. Nobody is seen outside. Movements: idle 1, walk 8, attack 8.

**mahashila**: 362 wide and 296 high standing, 326 with the arm up (you wrote 380; the arm strikes against the cross trunk, so it stands no higher). Bow of bundled bamboo and horn-coloured wood, bent when loaded and open after the throw, five stones at once; three men at the lever wheel and the bowl. No flame-shaped tips on the posts, they looked like those of temple roofs. Movements: idle 1, walk 8, attack 8, wind 12.

**siegegun** (new): 307 wide and 238 high standing with its men (356 from the side), the barrel alone about 270 long; with flame and smoke up to about 550. Bronze barrel with bands of ornament and an open lion's mouth of our own design; low carriage, four solid wheels with iron tyres, squared timber. Six men: one with the long linstock, one with the rammer, one with the balls, two at the levers behind, one at the head. Walking they haul it with ropes and levers, no oxen. At the shot they turn away and cover their ears, the gun rolls back and is pushed forward again. Great cast guns with a lion's mouth are known from the Deccan (the Malik-e-Maidan at Bijapur, 16th century); the form of the head, the carriage and the crew are ours. Movements: idle 1, walk 8, attack 12, wind 12.

**ram**: built anew from the same parts as the others, so the earlier picture and the "tenth smaller" no longer count. 267 wide and 231 high standing (about 330 long from the side), the trunk swings well out in front. Roof of thick planks under even rows of clayed bamboo mats, no skins; iron rims, flat brass bosses, the cloth across the middle. The trunk ends in an elephant's brow of iron and bronze. Four men: two haul the trunk from behind, two at the cross beam. Movements: idle 1, walk 8, attack 10.

All: the shot or blow falls at 0.32 seconds, where the game counts it (`js/game.js`, `u.swing`). The stones and the ball in flight are not in the finished sheets, because the game draws them itself; in the first picture of the mahashila they are shown only so that the throw can be judged.

## Finished sheets

`new/<name>/` holds the sheets, `<name>.json` (`entry` for manifest.json under `units`; `pace` and `crop` for PACE and CROPS in js/sprites.js), `button.png` and `table.jpg` (all to look at). The pace follows from how far the wheels roll. The entries name several sheets in `files`, as the game already reads them.

- **stonethrower**: 27 x 8 pictures (idle 1, walk 8, attack 10, wind 8), pace 4.5, beams squared as asked. Packed again after your answer: five sheets instead of seven, about 155 MB unpacked instead of 190. The long shadow of the raised arm ends where the shadow of the machine at rest ends (`tools/blender/siege_cut.py`).
- **mahashila**: 25 x 8 pictures (idle 1, walk 8, attack 8, wind 8), pace 4.5, four sheets, about 115 MB unpacked. Three men push it when it moves; from the first direction the machine hides two of them.
- **siegegun**: 25 x 8 pictures (idle 1, walk 8, attack 8, wind 8), pace 8.0, three sheets, about 85 MB unpacked. No smoke in the sheet, only the flame in the third and fourth attack picture. For the smoke of the game (`GUNS` in js/bits.js): the lion's mouth lies about 1.6 tiles ahead of the middle of the gun and about 36 map pixels above the ground; by calculation from the model, not tried in a match.
- **ram**: 17 x 8 pictures (idle 1, walk 8, attack 8), pace 7.4, two sheets, about 46 MB unpacked. The blow falls in the third attack picture.
- **rathamusala**: 17 x 8 pictures (idle 1, walk 8, attack 8), pace 6.8, two sheets, about 60 MB unpacked.
