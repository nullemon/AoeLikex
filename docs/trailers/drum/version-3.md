# The Drum, version 3: Director's Cut

Legends of India, a real-time strategy game. Made by Kang Way Games.
Film: `version-3.mp4`. 81.5 seconds, 1920x1080, 24 pictures a second, H.264, AAC 256k.

The idea: not "look, war", but the weight of history. Mystery, riches, threat, war, silence, memory, your turn. The drum leads through all of it.

## Time table

| seconds | picture | change into it | sound |
|---|---|---|---|
| 0 to 3.3 | black, the first words | | one drum far away, wind |
| 3.3 to 8.6 | the drummer at night | out of the black | two strokes, exactly on his sticks |
| 8.6 to 17.0 | the great gate, the street, the city | the sand flies from the drum and ends on the round elephant shield | gate, chains, market, birds, the tune of the drum |
| 17.0 to 20.7 | the festive elephant | flowers | heavy steps, bells, deep rumble |
| 20.5 to 25.5 | the conch at night, the fort lights up | the day goes out; the conch is heard first | conch, fire |
| 25.5 to 30.2 | riders in the storm | a torch passes the lens | rain, hooves; thunder exactly with the lightning (28.5) |
| 30.2 to 34.5 | commander and army at sunrise, whole length | the sun rises | everything leaves; 33.5 to 34.5 near silence |
| 34.5 to 39.0 | gallop, elephant, gallop, elephant | hard cuts; the pieces get shorter: 1.5, 1.25, 1.0, 0.75 s | one huge stroke, then the whole band |
| 39.0 to 44.5 | the guns, from the side and from behind | smoke | two volleys (40.0 and 42.0) |
| 44.5 to 46.3 | the drum in the sun | cut | stroke at 45.5, on the sticks |
| 46.3 to 51.3 | the wall breaks, the elephant | cut | blows at 47.2, 48.1 and 49.0; then near silence and one single step |
| 51.3 to 52.8 | the flag on the wall | white light from the broken wall (T12 of the kit) | one strong stroke ends the silence, exactly on the first picture of the flag |
| 52.8 to 64.8 | eight names, one on each stroke | hard cut; the sand of the drum leaps, the dark takes it, the name stays | eight strokes that slowly grow |
| 64.8 to 66.3 | the last stroke of the drum | hard cut, the stick has just hit | one strong stroke, then a soft roll that grows |
| 66.3 to 73.3 | the army and the land, whole length | hard cut on the stroke | the tune of the drum, at its largest; one more strong stroke at 68.3, where the words begin |
| 73.3 to 74.3 | black | slow fade | silence |
| 74.3 to 81.5 | the name of the game | the last stroke | long echo |

### The two flags

The owner found a fault: the flag on the wall stood directly before the land, and the same red flag seemed to jump.
Now the order is: wall breaks, flag on the wall, eight names, last stroke of the drum, land. Between the two flags are 13.5 seconds. After the flag there are only hard cuts.
`version-3-order.jpg` shows every 4th picture from the third blow to the words in the sky.

## Letters on the screen

- TWO THOUSAND YEARS OF HISTORY
- KINGDOMS ROSE
- EMPIRES WERE FORGED
- POWER WAS CHALLENGED
- Eight names. A small line above, the name large, the year below:
  KING / PORUS / 326 BCE. SAMRAT / ASHOKA / ABOUT 261 BCE. SAMRAT / SAMUDRAGUPTA / ABOUT 350 CE. RANI / NAIKI DEVI / 1178 CE. EMPEROR / KRISHNADEVARAYA / 1520 CE. MAHARANA / PRATAP / 1576 CE. SHIVAJI MAHARAJ / 1659 CE. PESHWA / BAJIRAO / 1737 CE.
- NOW, HISTORY IS YOURS TO COMMAND
- LEGENDS OF INDIA. TWO MILLENNIA. YOUR COMMAND. A STRATEGY GAME BY KANG WAY GAMES

Shivaji was crowned in 1674. So the card for 1659 does not say "Chhatrapati".
The last line of the title is fully there for 3.6 seconds (76.6 to 80.2).

The years are those of battles in the game (`js/campaigns.js`): the Hydaspes, Kalinga, Kanchi, Kasahrada, Raichur, Haldighati, Pratapgad, Delhi and Bhopal.
The owner changed the first number of the plan to two thousand, because the game runs from 326 BCE to 1737 CE.

## The exact words of the voice

| second | words |
|---|---|
| 1.2 | For two thousand years... |
| 13.9 | Kingdoms rose. |
| 19.1 | Empires fell. |
| 23.6 | Kings fought for glory. |
| 30.5 | Armies marched for conquest. |
| 51.5 | From the mountains of the north... |
| 54.4 | To the shores of the south... |
| 57.5 | Generations fought to shape the destiny of a civilization. |
| 62.1 | Their battles became history. |
| 65.1 | Their history became legend. |
| 68.8 | Now... |
| 70.3 | History is yours to command. |
| 76.1 | Legends of India. |

The voice is calculated by Kokoro-82M (Apache 2.0) with `tools/voice/tell.py`. It is a new mixture of three of its voices. It is no recording and no copy of a person. In the battle the voice is silent.

## What was left out, and why

- No new pictures. The many periods are told with names and years, not with new scenes.
- Slow motion at the third blow: tried with calculated pictures between the real ones. The edges of the stones broke into small blocks. So the blow plays at its real speed.
- 4K: the source is Full HD. 2.39:1: only a page of stills (see below).
- Of 05w, 12 pictures are not used; of 06, 36 (the long smoke); of 01, the studio sign.

## How it was made

`tools/film/drum/v3/`: `plan.py` (all times), `picture.py` (cuts and changes), `letters.py` (gold letters, title), `voice.py`, `band.py` and `score.py` (music and sound), `gold.py`, `clean13.py` (no longer needed, the kit has `13-without-letters.mp4`); for the extras `short.py`, `short_score.py` and `extras.py`; `hits.py` measures the strokes.
The music is calculated, note by note: war drums, hand drum, horns, conch, low strings, harp, flute. The other sounds are the game's own (`assets/sound`; see `docs/sound-sources.md`). The sound elephant_trumpet is not used.

## The extras (folder `version-3-extras`)

| file | what it is |
|---|---|
| `version-3-clean.mp4` | the film without any letters. Where the names stand, you see the sand drum and then black. The end stays black. Voice and music are in it. |
| `version-3-subtitled.mp4`, `version-3-subtitles.srt` | the spoken words at the foot of the picture. "Empires fell." comes half a second late, because gold letters stand there before. |
| `version-3-30s.mp4` | its own cut and its own music, 30 seconds |
| `version-3-15s.mp4` | its own cut and its own music, 15 seconds |
| `version-3-vertical-30s.mp4` | 1080x1920 for phones. The crop was chosen for each shot; the letters were set anew: the first words stand in the dark over the drum skin, and the words at the elephant stand above its canopy. The lowest 20 % and the outer 12 % have no letters. |
| `version-3-music.m4a`, `-effects.m4a`, `-voice.m4a` | the three sound tracks of the film. Together they are the whole sound. |
| `version-3-wide-test.jpg` | a test page: how the film would look in 2.39:1 |

Voice, 30 seconds (also upright): For two thousand years... / Kingdoms rose. / Empires fell. / Armies marched for conquest. / Their battles became history. / History is yours to command. / Legends of India.
Letters, 30 seconds: TWO THOUSAND YEARS OF HISTORY. KINGDOMS ROSE. EMPIRES WERE FORGED. 16 LEGENDS 69 BATTLES. NOW, HISTORY IS YOURS TO COMMAND. Then the title card.
Voice, 15 seconds: For two thousand years... / History is yours to command. / Legends of India.
Letters, 15 seconds: TWO THOUSAND YEARS OF HISTORY. NOW, HISTORY IS YOURS TO COMMAND. Then the title card.

In the 30 seconds the order at the end is: wall, flag on the wall, 16 LEGENDS 69 BATTLES, last stroke of the drum (24 pictures), land. The 15 seconds have only the flag in the land.

Weak places of the extras: the highest peak of the 15 seconds is -0.6 dB, a little higher than in the others. In the upright film the drumstick still passes above the first words. the upright film is enlarged 1.8 times from Full HD, so it is softer. In its first gun shot the fire at the muzzle is outside the picture. In 2.39:1 heads and letters come near the edge; the film should stay 16:9.

## Measured

- Loudness -15.0 LUFS, highest peak -1.4 dB. Size 85 MB.
- The voice stands 8 to 18 dB above what plays under it (measured from 120 to 6000 Hz).
- Near silence: 33.6 to 34.4 s, 50.0 to 51.3 s, and before the title.

### Do the strokes stand on the cuts?

Measured in the finished, encoded films with `tools/film/drum/v3/hits.py`. Minus means: the sound comes a little before the picture. One picture lasts 42 milliseconds.

- Way A: the strongest sudden rise of the whole sound near the cut. Where the narrator speaks, a syllable can be stronger than the drum. Then way A finds the syllable, and the table says "voice".
- Way B: the stroke is found in the music track alone. Then this piece of music is looked for in the finished film.

| film | stroke | picture | second | way A | way B |
|---|---|---|---|---|---|
| version 3 | third blow | 1176 | 49.000 | -0.1 ms | -1.2 ms |
| | flag on the wall | 1232 | 51.333 | -3.9 ms | -1.0 ms |
| | first name, Porus | 1268 | 52.833 | -3.6 ms | -1.4 ms |
| | Ashoka | 1304 | 54.333 | -6.3 ms | -4.3 ms |
| | Samudragupta | 1340 | 55.833 | voice | -1.3 ms |
| | Naiki Devi | 1376 | 57.333 | -3.8 ms | -0.7 ms |
| | Krishnadevaraya | 1412 | 58.833 | voice | -1.4 ms |
| | Pratap | 1448 | 60.333 | voice | -4.1 ms |
| | Shivaji | 1484 | 61.833 | voice | -0.8 ms |
| | Bajirao | 1520 | 63.333 | -4.8 ms | -1.3 ms |
| | last stroke of the drum | 1556 | 64.833 | -4.2 ms | -1.1 ms |
| | land | 1592 | 66.333 | -1.5 ms | -1.6 ms |
| | words in the sky | 1640 | 68.333 | -0.9 ms | -0.9 ms |
| | name of the game | 1784 | 74.333 | -1.1 ms | -1.1 ms |
| 30 seconds, wide and upright | third blow | 444 | 18.500 | -1.2 ms | -1.2 ms |
| | flag on the wall | 468 | 19.500 | -2.7 ms | -1.4 ms |
| | 16 LEGENDS 69 BATTLES | 492 | 20.500 | voice | -0.9 ms |
| | last stroke of the drum | 540 | 22.500 | -3.6 ms | -1.5 ms |
| | land | 564 | 23.500 | voice | -1.0 ms |
| | words in the sky | 576 | 24.000 | voice | -1.1 ms |
| | name of the game | 624 | 26.000 | -0.6 ms | -0.6 ms |
| 15 seconds | third blow | 168 | 7.000 | -5.0 ms | -0.6 ms |
| | land | 192 | 8.000 | -1.0 ms | -5.1 ms |
| | words in the sky | 216 | 9.000 | voice | -0.8 ms |
| | name of the game | 276 | 11.500 | -4.8 ms | -4.8 ms |

The clean and the subtitled film have the same sound and gave the same values (way B).
The flag comes out of white light. Its stroke stands on its first picture (1232); the cloth is clearly seen about 8 pictures later. The kit asks for it like this.

## Not checked, and weak places

- Nobody has heard the film yet. Sound was only measured. Please listen to: the voice (is every word clear, is the accent natural?), the gate, the chains, the bells of the elephant, and the balance in the battle.
- A speech recogniser (Whisper base.en) understood all 13 lines of the voice alone, word for word. In the finished film it also understood them when it heard whole sentences. Cut into very short pieces it sometimes wrote "No" for "Now", "Do" for "To", "Army's" for "Armies", and "Kingdoms rolls" for "Kingdoms rose". A recogniser is not an ear.
- The sand leaps only in two different ways in the finished material. So each way is seen four times under the eight names.
- The festive elephant is only 4 seconds long; there is no more material.
- The elephant in the battle walks; it does not charge. Therefore its pieces are short.
