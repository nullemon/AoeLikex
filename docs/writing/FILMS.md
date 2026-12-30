# The four films (order 20)

All four are filmed from the game itself, picture by picture, with the game's own clock: nothing shakes and no picture is missing. 1920x1080, 60 pictures a second, H.264, AAC 48 kHz. They stand in `docs/trailers/`. Nothing of this is on the Steam page or anywhere else: that waits for the owner's yes.

## 1. Rain (`docs/trailers/rain.mp4`)

Recorded from **Version 110**; the two shots in which a boat moves (0:31 and the buffalo by the river) again from **Version 112**, without white water behind the boat. 2 minutes 27 seconds. One village on the Kaveri, one evening: dry, then rain, then dry again. Only the game's own sounds; no music, no voice, no word until the name in the last four seconds.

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
- The fishing boat still carries its small flag: in Version 112 the boats have it yet. When boats without flags are in the game, these two shots can be filmed again in a few minutes.
- The other shots are from Version 110. What Version 111 brought (soldiers, heroes, the great siege gun) is not seen in this film.


## 2. Features and 3. Gameplay
The laptop makes these two (owner, 30 December). What I had already prepared is here for it to use or to leave:
- `tools/film/films20/features.py`, `scene.js`, `record.sh`, `pages.cjs`: shots and cut of a features film of 81.6 seconds. The shots were recorded for a test; the film itself was not finished.
- `tools/film/films20/play.cjs`, `hand.cjs`, `gameplay.py`: a hand that plays the real page with real clicks and a drawn pointer, from moments of one match in `saves/` (unpack with `gunzip`; Version 110). Looked at as single pictures and good: begin, work, siege, storm, fall, guns. Not good yet: `form` (the army draws up hidden behind its own houses; march it first to the open meadow at 198,168). `raid` was changed and not looked at again.

## 4. The trailer (`docs/trailers/trailer.mp4`)

Recorded from **Version 112**, directed after `docs/film-direction.md`. 1 minute 8 seconds. What the player shall feel: **"I want to lead that charge."**

| from | shot | why it stands there | what is heard |
|---|---|---|---|
| 0:00 | very near: one war elephant walks to the left; the camera draws back until the whole army is seen, uncut | the question: who comes there? Scale, and elephants in the first second | the elephant, wind, far thunder |
| 0:06 | the horn blower in the night (opening film) | somebody has seen them | the call of "the horns" |
| 0:08 | a quiet village grows through the four ages, uncut. "Raise a kingdom" | what is at stake; the player's own work | birds, the game's piece "ages" |
| 0:19 | our line stands before the enemy. "Lead the charge", then nothing moves. Then all ride, and the camera draws back, uncut | the silence before the charge is the strongest moment | wind, a snort, silence; the trumpet of the elephant; "battle" begins with the first step |
| 0:27 | near: trunks raised, the elephants strike | weight | blows |
| 0:29 | near: the lances come down | speed, to the right as before | hooves |
| 0:31 | near: the matchlockmen fire, the enemy comes on through the smoke | light and danger | the volley |
| 0:34 | the great siege gun fires | the before | the shot |
| 0:36 | the wall is hit, breaks, burns, uncut | the blow and what is left | falling stone |
| 0:40 | the horsemen are chosen and sent through the gap; the sky closes, the first drops | the hand of a player who thinks | hooves; the music ends |
| 0:46 | seen from inside the town: rain, the burning gap, and out of the smoke steps a war elephant | **the surprise of the film** | the elephant first, then rain alone, near thunder |
| 0:52 | lanterns in the rain. "69 battles, 16 legends" | one breathes again | rain, a frog |
| 0:56 | Rani Durgavati, in ink and saffron | the true stories | rain |
| 0:58 | Maharana Pratap | | "the horns" once more |
| 1:00 | Chhatrapati Shivaji Maharaj | | the call |
| 1:03 | the fort at night (opening film); the name on the last great note, then quiet | the last picture | everybody |

Two pieces of the opening film, the rest is the game. Music, horns and sounds are the game's own files, only laid and made louder or softer.

Taken out against the first version: the market, the elephant in the gate, the ride of the three leaders, the second volley, the burning houses. Without them it was better.

How it is made: `tools/film/films20/record4.sh` (shots, `scene.js`, `../teaser2/home.js`; the lanterns with `../rain.cjs` and `../quiet_scene.js`), `trailer.py` (cut, words, sound), `check.py` (measures).

**What is weak:**
- I measured the sound, but I cannot hear. Please listen above all to 0:09 (the horn passes into the village music), 0:23 (silence, trumpet, battle) and 0:46 (the music goes, only rain stays).
- The enemy comes over open land, not over a hill: the game's camera looks from above, a hill hardly shows.
- The battles are set up by me. All fight and ride by the game's own rules, but the men were made tougher so that the lines hold for the camera, and the wall was made to fall at a chosen second.
- In the shot of the gap one sees the rings of the chosen riders and the mark of the order, but not the pointer or the panel of the game.
- The ground before the walls is brown and stony, less pretty than the green field.
- The meadow of the army, of the charge and of the volley is the same meadow.
- The horn blower stands in the night, between two shots by day.
- The wall of the breaking shot (0:36) and the wall of the gap (0:40) are two walls: the first has open ends, the second runs on.
- Measured: 1920x1080, 60 pictures a second, 84.7 MB, -16.0 LUFS, no peak over -1.6 dB, no standing or empty picture. Version 112 was checked in the films only, not played.
