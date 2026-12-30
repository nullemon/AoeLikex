# Order 19: axemen, javelin throwers, robbers, pattabaz

31 December 2026, second laptop thread. Everything was made silent and hidden. **Nothing is in the game: it waits for the owner's yes.**

Film: `docs/moments/rest.mp4` (53 seconds, no sound; axemen against robbers, javelin throwers, pattabaz against swordsmen; each today, new, new three times slower), recorded in the running game, Version 110. Sheets, `manifest-entries.json` (only these four units) and `charge.patch`: `docs/handover/rest/`.

## The three moments
| | Before | Blow | After (`wind`) |
|---|---|---|---|
| `axeman` | the axe far back over his head, weight on the back foot | straight down with the whole body | the axe stays low, then he pulls it up again |
| `robber` | the club behind his head, or drawn far back to the side | he is carried on by his own swing | he ducks behind his little shield |
| `javelin` | leans back until the front foot leaves the ground | throws himself after it, the back leg in the air | looks after it, empty-handed, then takes the next one from his back |
| `pattabaz` | coils up, or both blades high over his head | one turn through, or both blades down | comes to rest behind crossed steel |

The poses are those of the second account (`97d151e9`). I changed one thing: the javelin throw now takes 0.85 s, before 1.0 s. With 1.0 s the hand opened at 0.375 s, but the javelin flies at 0.32 s. Now both happen together.

## Checked
| | old pictures | of them changed | new pictures | sheet |
|---|---|---|---|---|
| `axeman` | 976 | 0 | 128 | 2048 x 1534, x1.38 |
| `robber` | 408 | 128, the two blows | 32 | 2048 x 1540, x1.11 |
| `javelin` | 408 | 128, the two blows | 40 | 2048 x 2013, x0.99 |
| `pattabaz` | 408 | 128, the two blows | 32 | 2048 x 2432, x1.07 |

- Standing, walking, guard, being struck, falling and lying are the same to the pixel, compared in the finished sheets.
- The axeman had no fighting movement of his own: he struck men as he fells trees. He keeps that stroke for trees and gets `fight`, `wind` and `guard` for enemies.
- **The colours of the pattabaz are now made by the script.** 24 old pictures in all eight directions were rendered again: the outline is the same in every one, and 2 to 13 of about 2,600 points differ, scattered over neighbouring shades. The robber and the axeman, who were never coloured by hand, differ by as much, so this comes from the renderer and not from the colours. It is not a match to the last point. If that is asked for, leave out `pattabaz.png` and his entry; the others do not need them. His old pictures in the sheet are today's own, not rendered again.
- All eight directions were looked at as stills, four of them (1, 3, 5, 7) in the running game. No page error in nine recordings.
- `javelin.mjs`, `saves.mjs`, `tallgrass.mjs` with the patch: all well.
- No dust, no new blood, no word on screen (the words in the film are only in the film).

`charge.patch` changes two lines in `js/charge.js`: the glint of steel lies on the axe head, before it was where a sword would be. Without it everything works too.

## Weak
- Between two blows the axeman now stands ready with his axe; before, he stood at ease. That is new, and it is his only change outside the blow.
- Seen from the front or the back, the man before covers much of the other, as with the swordsmen.
- From behind (direction 5) the axe goes out of sight behind his body at the blow.
- The javelin thrower's empty hand is hard to see at ordinary size; the leaning back and the leg in the air are what one notices.
- In the second blow of the robber his shield goes up over his head; from some sides it hides his face for a moment.

## Not tested
- The speed with 200 in a fight: another thread used the whole processor, so the numbers would have been worth nothing. Unpacked, the four sheets together take about 6 MB more than before.
- `balance.mjs`: not run. No rule of the game is touched.
- A phone, a match played by hand, night and rain, other owners' colours than red and blue, directions 0, 2, 4 and 6 in motion.

## To put it in after the owner's yes
Copy the four sheets over those in `assets/sprites/`; put each entry of `units` in `manifest-entries.json` in its place in `manifest.json`; `git apply docs/handover/rest/charge.patch`; then `tools/stamp.py`.

Scripts: `moves_line.py`, `moment_pics.py`, `soldiers.py`, `newfolk.py`, `footheroes.py`, `robber.py` in `tools/blender/` (the robber's model came from `claude/figures-1`); scene of the film: `tools/blender/moments/rest.js`. They were run on the tools of `claude/wizardly-curie-rkbddg` (`35d65dd5`).
