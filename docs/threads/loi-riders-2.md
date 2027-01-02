# Thread 3: true trot and gallop for riders 12 to 22

Branch `claude/loi-riders-2`. The owner approved Sidhoji on 2 January ("Sidhoji is approved, draw the other ten"). Each gets a true walk, trot and gallop, 16 pictures each in 8 directions; the walk is Thread 2's (a2aefae), taken word for word.

## The models
- The models came back from `claude/figures-1` (`standins.py`, `vellore.py`, byte by byte). `heroes.py`, `people.py`, `gaits_mounted.py`, `gait_film.js`, `gait_riders.*`, `js/render.js` and `js/sprites.js` are those of Thread 2 (`claude/loi-riders-1`, a2aefae), word for word, so the two branches should join without a clash there. One old picture of each of the eleven was drawn again with them: the same point for point as before. My only own tool is `tools/blender/gait_show.py` (old and new side by side).
- **Check against today's pictures** (two directions; standing, old walk, blow; 6 pictures each, 66 in all, laid point on point): the figures cover each other to 99.3 to 99.7 percent, and the mean difference in colour is 2.6 to 4.2 of 255. I also looked at all of them by eye: same face, dress, colours, weapon, shield, horse. Nothing had to be mended.
- Only difference seen: in the old standing picture of the lancers a few light points lie in the shadow under the horse, left from taking off the pennon. The new steps have none; the old pictures are not touched.

| rider | old pictures: covered by the model | slip in the real game: walk / trot / gallop | four tests | state |
|---|---|---|---|---|
| 12 makhan | 99.4 to 99.6 % | 0.6 / 1.1 / 3.2 (5.2*) % | all 0 | **done** |
| 13 maruf | 99.3 to 99.6 % | 0.6 / 1.1 / 3.2 (5.2*) % | all 0 | **done** |
| 14 murad | 99.3 to 99.6 % | 0.6 / 1.1 / 3.2 (5.2*) % | all 0 | **done** |
| 15 qaimkhan | 99.3 to 99.6 % | 1.0 / 1.1 / 1.5 % | all 0 | **done** |
| 16 rahim | 99.3 to 99.6 % | 1.0 / 1.1 / 2.6 % | all 0 | **done** |
| 17 ramya | 99.6 to 99.7 % | 1.0 / 1.1 / 0.6 % | all 0 | **done** |
| 18 ranmastkhan | 99.5 to 99.7 % | 0.8 / 0.2 / 1.6 % | all 0 | **done** |
| 19 shadikhan | 99.5 to 99.7 % | 1.3 / 1.2 / 2.3 (6.6*) % | all 0 | **done** |
| 20 shahbazkhan | 99.6 % | 0.8 / 0.5 / 2.4 % | all 0 | **done** |
| 21 sidhoji | 99.6 to 99.7 % | 0.8 / 1.1 / 2.2 % | all 0 | **done** |
| 22 tiredrider | 99.3 to 99.7 % | 1.0 / 1.2 / 2.1 (6.3*) % | all 0 | **done** |

\* The number in brackets is what the meter says at the rider's one own speed (for the tired rider: at 3.00). It is over 5 %, but it is the meter and not the horse: a round of steps then lasts almost a whole number of film pictures (shadikhan at 2.80: 37.96), so every step is caught at the same rounded moment, and a calculated horse that does not slide at all reads as much (shadikhan: up to 7.6 %). So these riders were filmed again in the real game at eight speeds from 2.47 to 3.26; the number before the bracket is the worst of those.

Every rider marked **done**: "old pictures all the same", nothing cut off, `bigsiege.mjs`, `ages.mjs`, `herds.mjs`, `memory.cjs` 0, and looked at by eye in all 8 directions and in the real game: face, clothes, colours, weapon, shield, horse and size as before, no flag, no dust. Old and new side by side: `loi-riders-2/<name>.png`.

## The walk, and the tired rider
- A horse now walks below 1.5 tiles a second (beside elephants, cannons, stone throwers), trots up to 2.2 (beside foot soldiers) and gallops above.
- **tiredrider** goes 1.76 by himself and keeps the trot there: a walk at that speed would be 1.8 rounds of steps a second against 1.5 in the trot, so he would look hurried, not tired. His horse hangs its head in all three movements.
- His gallop is never seen at his own speed, so it was measured by order (see * above).

## Sidhoji (21), the first look

This was the state the owner approved, before the walk was added; today's numbers are in the table.

- `assets/sprites/sidhoji_gait.png`, 1.1 MB, 16 pictures trot and 16 gallop in 8 directions. `loi-riders-2/sidhoji.png` and `sidhoji.gif` show old and new beside each other (made by `tools/blender/gait_show.py`, red put in for the owner's colour).
- "old pictures all the same"; nothing cut off; in the manifest only he has changed.
- Slip in the real game, 16 of him at once: at most **0.9 % in the gallop** (3.12 tiles a second) and **1.2 % in the trot** (1.56).
- `bigsiege.mjs` 0, `ages.mjs` 0, `herds.mjs` 0, `memory.cjs` 0.
- Looked at by eye: legs, clothes, sword, shield and horse as before; no flag, no dust. The old "walk" was a gallop of 8 pictures already, so the new gallop looks much like it, only smoother and without sliding; the trot is the new thing to see.
- **Old saved game: good.** In the browser the battle "The Last Ride" was begun as at the start commit e624999 (its manifest, no new sheet; the program files are the same in both), Sidhoji was sent off and the game saved itself. The same page was then loaded with this branch and "Continue" pressed: the save opens, same time, same 162 people, same health, his order kept. He goes on and gallops at full speed, trots when slow, never missing from the screen, no error, and half a minute more of the battle runs on.
- The old-save test was made again at the end with all eleven riders and the walk in: all well.

## Open or not tested
- **Nobody was skipped:** all eleven are done.
- No whole battle was played through by hand; the riders were filmed in the real game, and the four tests play by themselves.
- The old-save test was made with The Last Ride (Sidhoji) only.
- The few light points in the old standing shadow of the lancers (see above) are still there.

## Hunter and trader, drawn for Thread 4
The models are Thread 4's (`tools/blender/wayfolk.py`); `claude/loi-wheels` (e4a43e4) is merged into this branch: in the manifest each figure from its own branch, `js/render.js` in Thread 4's form. Drawn with the commands in `loi-wheels.md`.

| figure | new movements | slip on the model | slip in the real game | four tests | state |
|---|---|---|---|---|---|
| hunter | walk 16, run 16 pictures | 0.0 / 0.0 % | walk 1.6 %, run 0.7 % | all 0, `alive.cjs` 0 too | **done** |
| trader | walk 24, trot 20 pictures | 0.0 / 0.0 % | walk 0.5 %, trot 0.8 % | all 0, `alive.cjs` 0 too | **done** |

- Both: old pictures all the same, nothing cut off, looked at in 8 directions and in the real game: face, clothes, load and size as today, no flag, no dust.
- The hunter's own speed is 1.68 tiles a second, so he runs when he goes by himself and walks below 1.25.
- His model is made after the old picture, not the lost old one: outline differs 9 to 13 % (Thread 4's measure). Side by side the coil of cord at his hip is a little rounder and the blue band on the quiver a little lower. By eye he is the same man.
- **Trader, mended after the first drawing:** (1) with `QUICK=1` (half the light samples) the top of the cloth on the load was speckled, today's is smooth; he is drawn with full light. The pack ox has the same cloth. (2) In the trot one looked into the open end of his trouser leg at the bent knee; `wayfolk.py` now has round cloth there, and his standing picture stays as near to today's as before (outline 4.5 to 6.7 %). (3) At his own speed (1.36) some walked and some trotted; with the change at 1.1 (`gaits_carts.py` of Thread 4, 294cab3) all trot alike.
- Old save with both on the map (The Last Ride, made with the start manifest): opens with the new pictures, they go on, run or trot at their own speed, walk when slow, never missing.
- `village_life.mjs` (the events in which both come, 10 battles, rules only): no fault.
- Open: nobody played a village battle by hand to meet them.
