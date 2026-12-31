# The four films (order 20)

All four are filmed from the game itself, picture by picture, with the game's own clock: nothing shakes and no picture is missing. 1920x1080, 60 pictures a second, H.264, AAC 48 kHz. They stand in `docs/trailers/`. Nothing of this is on the Steam page or anywhere else: that waits for the owner's yes.

## 1. Rain (order 23): `docs/trailers/rain-long.mp4` and `docs/trailers/rain.mp4`

**Both approved by the owner on 31 December 2026.** That is not yet the yes for the Steam page.

New from nothing, after the owner refused the first one ("It's not ASMR"). Recorded from **Version 113**. 1920x1080, 30 pictures a second. The sound: `docs/trailers/rain-sound.md`.

**rain-long.mp4**: ten minutes, a loop. Eight shots of 75 seconds in which the camera stands still, joined over three seconds; the last goes over into the first in the same way. The file begins and ends six seconds into the first shot, where nothing dissolves, so that a player can go round it. The name stands small below for the first five seconds, then no word. The rain that is seen is the rain that is heard: `rain_film.py` writes down how hard it rains in each second, and `quiet_scene.js` follows it. Nine thunders; the lightning lights the whole land 1.4 seconds before a near one and three before a far one, never more than three flickers in a second.

| from | shot | what is heard |
|---|---|---|
| 0:00 | the town at dusk, the lanterns are lit | lightning and near thunder at 0:07, drops from the eaves, the flute |
| 1:10 | the river, a boat drifts down with the stream | far thunder at 1:25, the first wave of rain, near thunder at 2:09, frogs |
| 2:25 | the well and the great house by the water | the plucked string alone, the second wave grows |
| 3:40 | the houses between the palms | the heaviest rain; the longest thunder began just before, at 3:29; a far one at 4:41 |
| 4:55 | the bazaar with its lamps, puddles before the doors | flute and string; near thunder at 5:45, then the rain grows less |
| 6:10 | a fire below the eaves, the goats | almost only drops, frogs; very far thunder at 6:43 |
| 7:25 | the elephant stable | the third wave, near thunder at 7:51 |
| 8:40 | the last house by the river, the night grows lighter | far thunder at 8:45, the first phrase again, shorter |

**rain.mp4**: 75 seconds for the shop page, six of these places, three thunders with lightning (0:03, 0:31, 1:05), the flute, the name at the end.

**Mended after the owner had seen the first version** ("literally no thunder", "the screen is shaky a bit"). The shaking was an error in our own script: the nearness of the camera wavered in its last digit, and the game then moved the whole picture by a part of a pixel, now and then. It is now one fixed number. The lamps also came on at one stroke and now brighten slowly, and the pictures the encoder stores whole no longer look sharper than their neighbours. Measured picture against picture: outside the lightning no picture differs from the one before by more than 2.5 times the usual (it was up to ten times).

How it is made: `tools/sound/rain_film.py`, then `tools/film/rain.cjs` with `quiet_scene.js` (`SKY=` the file the sound wrote), then `tools/film/rain_long.py`.

**Checked with `tools/film/check_film.py`, every sheet looked at**

| | rain-long.mp4 | rain.mp4 |
|---|---|---|
| length, size | 600.0 s, 93 MB | 75.0 s, 86 MB |
| nearly silent | 39 s in all, 34 of them between 6:03 and 6:50: the wanted minute of almost only drops | nowhere |
| jumps over 14 dB / stands still / black | none / nowhere / nowhere | none / nowhere / nowhere |
| sides, loudness, peak | -5 dB, -23.0 LUFS, -3.6 dBFS | -5 dB, -19.6 LUFS, -4.2 dBFS |
| greatest change from picture to picture outside lightning and dissolves | 1.2, the usual one 0.25 to 0.6 | 1.8 (in a dissolve), the usual one 0.7 |
| last picture against the first | the same moment; the last is a little sharper than the first | does not go round |

The long film's sheets were looked at small (120 of them) and 24 pictures from an encoding before this one, the same shots, at half size; nobody has looked at every second of it at full size.

The short film is 3 dB louder than the order asked (-23 LUFS): three thunders in 75 seconds lift the average, and at -23 the check called the rain between them nearly silent. The rain itself is as loud as in the long film.

The twelve questions: 1 nobody is hit. 2 no battle. 3 no flag on the boat (it was taken out of the boat's pictures for the film; the game's own boat still has it until its new sheet is ready), no ring, pointer or panel, small birds cross the river, none large in front; the houses have theirs. 4 no flames on stone. 5 no battle. 6 some carriers walk in pairs, nobody walks on the spot or through a wall. 7 nothing is cut off; in the short film the last thunder dies away into the end. 8 one piece, single phrases on purpose. 9 name right, no god, no harm to an animal. 10 Version 113. 11 the weakest: the well by the river, where the boat lies still; it is in for its light and its water. 12 the lamps and the river read well when small; it is a film to rest by, not one that asks to play.

**What is weak:** ten minutes in 93 MB is little for a picture of this size: the grass is softer in the long film than in the short one. It is one town all the way through; the river is a strong blue even at dusk, as the game paints it; people go on working in the rain.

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
