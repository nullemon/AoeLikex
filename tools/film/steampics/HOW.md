# Pictures for the Steam page

`shoot.cjs` starts the game from this folder, lays out a scene and photographs it. It uses `kit.js` of `../gameplay2/`; `more.js` adds what these scenes share. No file of the game is changed: only the copy the browser gets leaves out blood and the light round heroes.

```bash
npm install --no-save playwright     # once
node shoot.cjs elephants --at 1.1 --png --out /tmp/p     # one picture at second 1.5
bash run.sh "wall 1.9,2.1 --png" "town 0.4 --png"           # up to three scenes beside one another, OUT=folder
node match.mjs narmada 11 24 /tmp/m/narmada.json         # a true match, for the picture with the panel
node honest.cjs /tmp/h play=/tmp/m/narmada_24.json=8.3,-2,4.5,1.2,1.25,5 map story=ahmednagar=1 maker=godavari=77=0.95,9,1
bash pack.sh /tmp/p /tmp/h                               # the twelve JPEG files in docs/steam/screenshots-new
python3 pieces.py picture.png out                        # six enlarged pieces, to look for faults
OUT=/tmp/p bash film5.sh [m_charge ...]                   # the moving pictures: films them, joins them, writes docs/steam/moving (KEEP=1: only joins again)
node numbers.mjs                                         # the numbers of the page, counted in the game
```
Seconds used: elephants 1.1, town 0.4, wall 1.9,2.1 (the second one counts), monsoon 0.4, riverwar 0.1, riders 0, village 0.2, hillfort 1.1. `survey.cjs` shows whole lands from above, to find a place.
The log names figures that stand too close (`crowded`).
