# Riders 1 to 11: true trot and gallop (branch `claude/loi-riders-1`)

State 2 January 2027: **azizkoka is finished and waits for the owner's yes. The other ten are not drawn**; their models are checked.

## The models
`standins.py` and `vellore.py` are word for word as on `claude/figures-1`. `heroes.py` has their lines again (additions; one line lets a common rider keep his falling pictures), `people.py` three small places that had been lost (grey hair of a given tone, a cloak of a fixed colour). No figure that was here before uses these. `gaits_mounted.py` is unchanged.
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
- Pictures: `loi-riders-1/azizkoka.png`, `loi-riders-1/azizkoka.gif`. Sheet: `assets/sprites/azizkoka_gait.png` (1.2 MB).
- On the model: slip 0.1 % (trot), 0.2 % (gallop). In the real game: at most 1.4 % (gallop, 2.72 tiles a second), 1.2 % (trot, 1.36).
- "Old pictures all the same"; nothing CLIPPED; bigsiege, ages, herds and memory all 0. (The steps of `gait_riders.sh land` were run one by one, film and tests side by side, to save time.)
- Looked at: face, clothes, lance, shield, horse as before; no flag, no dust.
- Worth knowing: the old "walk" was already a gallop, of 8 pictures. The new gallop has the same movement with 16, so it is smoother and holds to the ground; the trot is really new.
- Untested: a saved game with him in it, his battle played by hand, the other test programs.

## Is there a true walk? No.
The 70 finished riders have a trot (below 2.2 tiles a second) and a gallop, no walk; `js/render.js` knows only these two. However slowly a rider goes, he trots, and the trot only plays more slowly:

| Riding | Tiles a second | Trot rounds a second |
|---|---|---|
| with men on foot | 1.84 | 1.5, natural |
| with elephants | 1.36 | 1.1, slow |
| with the cannon | 1.1 | 0.9, where a real horse would walk |

Alone on open ground ten of the eleven gallop (2.56 to 3.36). **jalaluddin goes only 2.08**, so he trots and, but for a charge, never gallops. A true walk needs a third movement for all riders and a small change in `js/render.js` and `js/sprites.js`. Nothing of that is begun; the lead and the owner decide.

## Open
- The owner's yes to azizkoka; then the other ten (about 8 minutes of drawing each, and about 5 for joining and tests).
