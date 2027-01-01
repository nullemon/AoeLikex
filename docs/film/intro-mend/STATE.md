# Opening film: the new intro is in the game

**The owner, 1 January 2027, after the whole film was sent: "Put new intro in game".** Done on this branch: `assets/film/intro.mp4` (35 MB), `intro.webm` (27 MB), `intro_small.mp4` (13 MB), and the film's mark in `index.html`.
- **Leaner than `intro-new.mp4`** (46 MB, the finest copy, kept here): at most about 8 megabits a second, as the old film had at its end, so that it does not stall. Same pictures, same length; the sound of each version and everything from 26.7 s on are the old ones bit for bit.
- **Tried in the real game** (Chromium here): big window, phone window, and the webm with the mp4 blocked. Each played to its end, then came the start screen, no errors.
- **Only the mark of the film was written by hand.** `tools/stamp.py --check` still says that `index.html` has to be stamped: faces and walking figures of other threads. Please run it at the release.
- **Whoever has already seen the old film does not see the new one by itself**, only with the button Intro. To show it once to everybody: make `aoi-intro-2` into `aoi-intro-3` in `js/intro.js` and `index.html`. Not done; the owner is asked.
- **The old film** is in the history: commit 05dc6be.

## The owner's words, 1 January 2027
- "Gate is good and everything is better, and no we dont need peopke in the intro gate."
- "The new gate scene is good yes but yeah clouds could be improved a bit." Then on the stills of the new clouds: "yes they good."
- On putting the film into the game: "new is good but this one still need wor as we are changing some more areas too, ask main thread". The main thread says: nothing else is changing now.

## What is new
| seconds | scene | source |
|---|---|---|
| 0 to 8.5 | the gate: street, trees, fire, far hills, better clouds, no people | `gate-whole-clouds.mp4` |
| 7.25 to 11.25 | the festive elephant before a sunny courtyard (melts out of the palace till 8.5) | `docs/film/intro-better/parts/mac_gate_*` |
| 15.0 to 17.25 | the storm rider's flag in a steady side wind | joined into the old pictures |
| 17.25 to 21.25 | the gallop over grass | `docs/film/intro-better/parts/mac_horses_*` |
| 21.25 to 25.25 | the war elephant in the grass | `docs/film/intro-better/war-elephant-whole.mp4` |

As before: storm and fort (11.25 to 15.0 s, and all but the flag till 17.25), the great flag, the conch, the night of lamps, titles, the whole sound.

## Checked
- 937 pictures as before; the sound is bit for bit the old one; 400 pictures are bit for bit the old ones (11.25 to 14.08 s and 25.25 s to the end).
- Every picture goes to its old place: the new elephant scenes were laid over the old outlines. No step in light at the melt, and none at the seams between the parts.
- `join/odd.py` (light that flashes in one picture): it finds the old flash at picture 63; here it names only legs, trunk, cloth, lightning, fire at the edge and cuts. I looked at the places it named.
- `check_film.py`: loudness -15.5 LUFS, no silence, no jump of sound. The sheets of all changed seconds were looked at.

## Honestly
- I looked at pictures and measurements, never at the running film. Please watch it once with sound.
- From 5.5 s the town lies rather dark under its brown roofs.
- The old film is 26 MB. This one is larger because grass, stone and clouds have much more fine detail; it can be made smaller if the game needs it.
- Not touched, as in the old film: black from 28.7 to 30.4 s.

## For the trailer and for looking
`trailer-13.25s-72.mp4` (72 pictures, new flag). `trailer-17.25s-72.mp4` and `clip-flags-16.3-21.2.mp4` are made anew with the new gallop. Old beside new: `gate-2.45s.jpg`, `gate-4.5s.jpg`, `gate-7.0s.jpg`, `flag-20.3s-full.jpg`, `flag-20.3s-near.jpg` (the flag of the first mend).

## Scripts
`tools/film/citygate/` (gate; sky and joining in `join/`), `tools/film/introflag/` (flags). `python build.py film.mp4` in `join/` builds the whole film from its scenes.
