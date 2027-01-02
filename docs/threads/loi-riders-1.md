# Riders 1 to 11: true trot and gallop (branch `claude/loi-riders-1`)

State 2 January 2027: **all eleven riders are finished, with walk, trot and gallop.** None was skipped. The lead has looked at azizkoka and passed him; the other ten have been looked at only in this thread. The owner has not seen the walk yet.

## The models
`standins.py` and `vellore.py` are word for word as on `claude/figures-1`. `heroes.py` has their lines again (additions; one line lets a common rider keep his falling pictures), `people.py` three small places that had been lost (grey hair of a given tone, a cloak of a fixed colour). No figure that was here before uses these. `gaits_mounted.py` has the new walk (`amble`).
The lines in `heroes.py` also hold sidhoji, ranmastkhan, tiredrider, shahbazkhan, ramya and shadikhan: Thread 3 can take `heroes.py` and `people.py` from here. Those six are not tested here.

## Do the models give today's pictures?
Three old pictures (standing, two of the old walk) in two directions each, azizkoka in four, drawn anew and compared point by point with the sheet in the game. Nothing had to be mended. Not compared: the other directions and movements.

| Rider | Outline the same | Colour exactly the same |
|---|---|---|
| azizkoka | 99.8 to 100 % | 99.0 to 99.7 % |
| bahirji, husainmirza, ikhtiyar, jalaluddin | 100 % | 100 % |
| abdulaziz | 99.9 to 100 % | 96.7 to 99.6 % |
| dewaircommander | 99.8 to 100 % | 96.4 to 99.6 % |
| farmuli | 99.9 to 100 % | 97.3 to 99.5 % |
| humayun | 99.9 to 100 % | 97.3 to 99.5 % |
| husain | 99.9 to 100 % | 97.3 to 99.5 % |
| mahdi | 99.9 to 100 % | 97.7 to 99.5 % |

Only the riders with a lance differ at all, by single points in a slightly other shade. Probable reason, not proven: their sheets were drawn with the pennon, and it was taken out afterwards.

## azizkoka
- Pictures: `loi-riders-1/azizkoka.png`, `loi-riders-1/azizkoka.gif` (old, walk, trot, gallop). Sheet: `assets/sprites/azizkoka_gait.png` (1.8 MB; 2048 x 6852 points, a third larger than without the walk).
- Slip in the real game, at most: walk 0.7 % (1.1 tiles a second), trot 1.6 % (1.84), gallop 2.0 % (2.72). On the model 0.0, 0.1, 0.2 %.
- All old pictures, and his trot and gallop of the first round, are the same point for point; nothing CLIPPED. bigsiege, ages, herds, memory and saves: all 0.
- A game saved with the program of before (without trot or walk) opens with the new one; he stands where he was and then walks, trots and gallops at 1.1, 1.84 and 2.72.
- From trot to walk and back, looked at in the real game: the change comes with a footfall, each of the four riders changed once each way.
- pratap, one of the 70 without a walk, trots at 1.1 as before.
- Worth knowing: the old "walk" was already a gallop, of 8 pictures. The new gallop is the same movement with 16, so it is smoother.
- Untested: his battle played by hand; the other test programs.

## The other ten
Pictures of each: `loi-riders-1/<name>.png` and `.gif` (old, walk, trot, gallop). Sheets: `assets/sprites/<name>_gait.png`, 1.5 to 1.7 MB each.

Slip in the real game, the largest of all horses measured (walk at 1.1 tiles a second, trot at 1.84, gallop at full speed):

| Rider | Walk | Trot | Gallop | Old saved game |
|---|---|---|---|---|
| abdulaziz | 0.8 % | 1.1 % | 1.9 % | well |
| bahirji | 0.0 % | 1.3 % | 2.2 % | well |
| dewaircommander | 0.6 % | 1.1 % | 1.5 % | well |
| farmuli | 1.0 % | 0.9 % | 5.2 % (see below) | well |
| humayun | 0.6 % | 1.1 % | 1.5 % | well |
| husain | 1.0 % | 0.9 % | 5.2 % (see below) | well |
| husainmirza | 0.6 % | 1.1 % | 0.6 % | well |
| ikhtiyar | 0.8 % | 0.2 % | 3.1 % | well |
| jalaluddin | 0.6 % | 1.7 % | not measured | well |
| mahdi | 1.0 % | 0.9 % | 2.0 % | well |

- **The 5.2 % of farmuli and husain is the measuring, not a slide.** The film measures with the number of the picture shown (one of 16). At their speed, 2.56, a gallop round is almost exactly 21 looks long, so the same rounding comes back every round. Measured with the exact place in the round (`EXACT=1` in `gait_film.js`) both are at 0.0 % in walk, trot and gallop. What is left on the screen is less than one picture's step, as for every rider with 16 pictures.
- On the model, all ten: trot 0.1 %, gallop 0.2 %, walk 0.0 %.
- jalaluddin is slow (2.08): he trots at full speed and gallops only in a charge. His gallop was seen in the saved-game test at 2.72, but its slip was not measured in the game.
- All old pictures in the game are the same point for point; in the manifest only these ten changed; nothing CLIPPED; no flags. Walk, trot and gallop looked at in two directions of each, and in the real game.
- With all eleven in: bigsiege, ages, herds, memory, saves all 0.
- Old saved game: saved with the program of before, opened with the new one; each stands where he was and then walks, trots and gallops. husainmirza failed this at first: the test looked 0.65 s after the order to slow down, but a horse waits for a footfall, up to 0.8 s. With the longer wait he passes; ikhtiyar was repeated the same way.
- abdulaziz had to be drawn twice: the drawing program did not find his model the first time.
- Untested: their battles played by hand; the other test programs; the change from trot to walk was looked at only for azizkoka.

## The true walk (`amble`)
Four beats, each hoof by itself, two or three always on the ground, the head nods, the rider sits quiet; 16 pictures. Below 1.5 tiles a second (`pace.slow`), with 0.1 slack on each side: beside elephants (1.36) and cannon (1.1) they walk, beside men on foot (1.84) they trot.
In the game: four lines of `stride()` in `js/render.js`, one in `js/sprites.js`. Who has no `amble` behaves as before. **For Threads 3 and 4:** take these two files, `gaits_mounted.py`, `gait_film.js`, `gait_riders.sh` and `gait_riders.py` from here. `gaits_mounted.py` now draws all three movements by itself; `tools/film/gaitfolk.js` does not know the walk and gives wrong numbers for it, so `gait_riders.sh land` uses `tools/blender/gait_film.js`.
The 70 finished riders have no walk and trot at every slow speed.

## Pack ox and stone thrower (drawn for Thread 4)
Drawn with Thread 4's `gaits_carts.py`, **without `QUICK=1`**. Pictures: `loi-riders-1/packload.png`, `.gif`, `loi-riders-1/stonethrower.png`, `.gif`.

| | packload | stonethrower |
|---|---|---|
| New steps | walk (24 pictures), light trot from 1.0 tiles a second (20) | the crew walks, all wheels turn (16) |
| Model against today's picture, 4 pictures in each of 2 directions | the same, point for point | the same, point for point |
| On the model: feet / wheels | 0.2 % / none | 0.0 % / 0.00 % |
| In the real game | walk 0.6 %, trot 1.7 % | one machine alone, seven directions: 0.0 to 0.2 % |
| Roughness in the owner's colour, today / new | 5.1 / walk 5.1, trot 5.0 | 7.8 / 7.8 |
| Roughness of the whole figure, today / new | 19.2 / 19.2, 19.3 | 13.6 / 13.6 |
| Saved by the game of before, opened with the new one | well | well |
| Old pictures, size, load | the same | the same; the new sheet (2.0 MB) is its sixth |

With both in, and with everything merged from `claude/loi-wheels` at b98d71a: bigsiege, ages, herds, memory, saves all 0. Nothing CLIPPED, no flag, no dust.

- **Roughness** is the mean step between neighbouring points, old walk against new steps. The first ox, drawn with `QUICK=1`, had 6.1 against 5.1; it was drawn again. Stone throwers drawn with `QUICK=1` had a speckled front shield and were never put into the game.
- The same measure for six of the riders, all drawn with `QUICK=1` (azizkoka, mahdi, bahirji, humayun, jalaluddin, ikhtiyar): the whole figure within 0.6; the owner's colour within 0.7, but humayun's walk has 18.1 against 16.9. The other five riders were not measured.
- **Stone throwers in a crowd:** sixteen packed together in the film push each other. Those that roll on have 0.0 % (`FINE=1`); two had about 20 %, because the game pushes a standing machine aside without its wheels turning. It did that before as well.
- One machine sent alone to the north-east from one place did not start at all. The game of before does the same there: it is not from the pictures. The cause was not looked for.
- **jalnaload:** the one in the game is Thread 4's. `loi-riders-1/jalnaload.png` and `.gif` show one drawn here that is not used.
- Untested: a siege or a mission with these two played by hand; the loading of the sixth sheet on a slow line.

## Open
- The owner has not seen the walk.
- The change of the 70 finished riders to a walk is not part of this work.
