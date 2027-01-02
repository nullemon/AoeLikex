# Riders 1 to 11: true trot and gallop (branch `claude/loi-riders-1`)

State 2 January 2027: **azizkoka is finished, with walk, trot and gallop.** The user wrote "Draw the other ten" after seeing his trot and gallop: the ten are being drawn. The walk has not been seen by the owner yet.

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

## The true walk (`amble`)
Four beats, each hoof by itself, two or three always on the ground, the head nods, the rider sits quiet; 16 pictures. Below 1.5 tiles a second (`pace.slow`), with 0.1 slack on each side: beside elephants (1.36) and cannon (1.1) they walk, beside men on foot (1.84) they trot.
In the game: four lines of `stride()` in `js/render.js`, one in `js/sprites.js`. Who has no `amble` behaves as before. **For Threads 3 and 4:** take these two files, `gaits_mounted.py`, `gait_film.js`, `gait_riders.sh` and `gait_riders.py` from here. `gaits_mounted.py` now draws all three movements by itself; `tools/film/gaitfolk.js` does not know the walk and gives wrong numbers for it, so `gait_riders.sh land` uses `tools/blender/gait_film.js`.
The 70 finished riders have no walk and trot at every slow speed.

## Open
- The ten: trot and gallop, then the walk, then joining and tests.
- The owner has not seen the walk.
