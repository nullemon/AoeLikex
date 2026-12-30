# The four films (order 20)

All four are filmed from the game itself, picture by picture, with the game's own clock: nothing shakes and no picture is missing. 1920x1080, 60 pictures a second, H.264, AAC 48 kHz. They stand in `docs/trailers/`. Nothing of this is on the Steam page or anywhere else: that waits for the owner's yes.

## 1. Rain (`docs/trailers/rain.mp4`)

Recorded from **Version 110**. 2 minutes 27 seconds. One village on the Kaveri, one evening: dry, then rain, then dry again. Only the game's own sounds; no music, no voice, no word until the name in the last four seconds.

| from | shot | what is heard |
|---|---|---|
| 0:00 | the village in the evening light | wind in the leaves, koel, dove |
| 0:12 | wind goes through the tall grass, a cart on the road | wind, a creaking wheel |
| 0:21 | the well; a woman draws water | the windlass, water poured, the smith far off |
| 0:31 | a boat on the river | water along the bank |
| 0:42 | the first drops | single drops, one far thunder |
| 0:52 | a puddle grows, with rings | drops, the first frogs |
| 1:02 | the street; lanterns are lit | rain on roofs, thunder far away |
| 1:13 | buffaloes and ducks by the water | rain, frogs, river |
| 1:22 | wet roofs | rain on roofs |
| 1:32 | the rain at its strongest, one far lightning | rain, the deep thunder |
| 1:43 | under the shelter | rain, frogs |
| 1:53 | the rain grows thin | drops, frogs, crickets |
| 2:02 | everything shines and dries | koel, bulbul, dove |
| 2:15 | the village by the river; the name | birds, water |

How it is made: `tools/film/rain.cjs` with `tools/film/quiet_scene.js` films the shots, `tools/film/quiet_cut.py` joins them. Every shot was played from its own beginning, so the same takes of village and rain lay under each of them at the same place; heard one after the other that would be a loop. What repeats is taken out of the shots and laid once, unbroken, under the whole film.

**What is weak:**
- I measured the sound and looked at the pictures, but I cannot hear. Please listen to it once with headphones, above all at 1:32 (the strongest rain and the thunder).
- The people of the village walk the same paths in several shots; whoever looks for it sees it.
- Everything is one village. The land is the Kaveri country all the way through; no second landscape.
- The town in it is a rich one of the last age, not a poor village.
- Recorded from Version 110. What Version 111 brought (soldiers, heroes, the great siege gun) is not seen in this film.


## 2. Features and 3. Gameplay
The laptop makes these two (owner, 30 December). What I had already prepared is here for it to use or to leave:
- `tools/film/films20/features.py`, `scene.js`, `record.sh`, `pages.cjs`: shots and cut of a features film of 81.6 seconds. The shots were recorded for a test; the film itself was not finished.
- `tools/film/films20/play.cjs`, `hand.cjs`, `gameplay.py`: a hand that plays the real page with real clicks and a drawn pointer, from moments of one match in `saves/` (unpack with `gunzip`; Version 110). Looked at as single pictures and good: begin, work, siege, storm, fall, guns. Not good yet: `form` (the army draws up hidden behind its own houses; march it first to the open meadow at 198,168). `raid` was changed and not looked at again.
