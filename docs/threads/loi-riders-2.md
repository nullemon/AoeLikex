# Thread 3: true trot and gallop for riders 12 to 22

Branch `claude/loi-riders-2`. First figure: **sidhoji**. The other ten wait for the owner's yes; no new step of theirs is drawn.

## The models
- `standins.py` and `vellore.py` are word for word those of `claude/figures-1` (compared byte by byte). `heroes.py` got additions only: one block that names these eleven, and a few lines for dress, weapon and horse. `gaits_mounted.py` is unchanged: makhan, maruf, murad, qaimkhan and rahim were only thought to be without a model because it did not find their names in that file.
- **Check against today's pictures** (two directions; standing, old walk, blow; 6 pictures each, 66 in all, laid point on point): the figures cover each other to 99.3 to 99.7 percent, and the mean difference in colour is 2.6 to 4.2 of 255. I also looked at all of them by eye: same face, dress, colours, weapon, shield, horse. Nothing had to be mended.
- Only difference seen: in the old standing picture of the lancers a few light points lie in the shadow under the horse, left from taking off the pennon. The new steps have none; the old pictures are not touched.

| rider | old pictures: covered | slip on the model, trot / gallop | state |
|---|---|---|---|
| 12 makhan | 99.4 to 99.6 % | 0.1 / 0.2 % | model ready, waits |
| 13 maruf | 99.3 to 99.6 % | 0.1 / 0.2 % | model ready, waits |
| 14 murad | 99.3 to 99.6 % | 0.1 / 0.2 % | model ready, waits |
| 15 qaimkhan | 99.3 to 99.6 % | 0.1 / 0.2 % | model ready, waits |
| 16 rahim | 99.3 to 99.6 % | 0.1 / 0.2 % | model ready, waits |
| 17 ramya | 99.6 to 99.7 % | 0.1 / 0.2 % | model ready, waits |
| 18 ranmastkhan | 99.5 to 99.7 % | 0.1 / 0.2 % | model ready, waits |
| 19 shadikhan | 99.5 to 99.7 % | 0.1 / 0.2 % | model ready, waits |
| 20 shahbazkhan | 99.6 % | 0.1 / 0.2 % | model ready, waits |
| 21 sidhoji | 99.6 to 99.7 % | 0.1 / 0.2 % | **in the game, waits for the yes** |
| 22 tiredrider | 99.3 to 99.7 % | 0.1 / 0.2 % | model ready, waits; his horse hangs its head in the new steps too (neck 11 to 15 degrees down, measured on the model, not drawn) |

## Is there a true walk? No, it is missing
The 70 finished horsemen have two gaits only: the trot below 2.2 tiles a second and the gallop above. There is no walk of four beats for any horse. When a horse goes slowly the game plays the trot more slowly: no hoof slides, but it looks like a trot in slow motion.
- With foot soldiers a horse goes about 1.84 tiles a second (1.5 rounds of the trot a second): a trot is right there.
- With elephants about 1.4 (1.1 rounds a second), with cannons 1.1 (0.9), with the stone thrower 0.8 (0.6): there a true walk is needed.
- `tiredrider` goes 1.76 on his own: he always trots and gallops only if something makes him quicker. A walk would suit him best of all.
- A walk would mean 16 more pictures in 8 directions for each of the horsemen and a small change in `js/render.js` and `js/sprites.js` (a third gait below about 1.5 tiles a second). Not begun: the lead or the owner decides.

## Sidhoji (21)
- `assets/sprites/sidhoji_gait.png`, 1.1 MB, 16 pictures trot and 16 gallop in 8 directions. `loi-riders-2/sidhoji.png` and `sidhoji.gif` show old and new beside each other (made by `tools/blender/gait_show.py`, red put in for the owner's colour).
- "old pictures all the same"; nothing cut off; in the manifest only he has changed.
- Slip in the real game, 16 of him at once: at most **0.9 % in the gallop** (3.12 tiles a second) and **1.2 % in the trot** (1.56).
- `bigsiege.mjs` 0, `ages.mjs` 0, `herds.mjs` 0, `memory.cjs` 0.
- Looked at by eye: legs, clothes, sword, shield and horse as before; no flag, no dust. The old "walk" was a gallop of 8 pictures already, so the new gallop looks much like it, only smoother and without sliding; the trot is the new thing to see.
- Not tested: the whole battle of the last ride played through by hand; an old saved game loaded (the rules and saves are not touched, only pictures were added).
