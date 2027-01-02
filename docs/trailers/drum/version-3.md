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
| 51.3 to 52.8 | the quiet drum | light | one soft stroke |
| 53.0 to 65.0 | eight names, one on each stroke | the sand of the drum leaps, the dark takes it, the name stays | strokes that slowly grow |
| 65.0 to 66.5 | the flag on the wall | cut on the stroke | the whole band |
| 66.5 to 73.5 | the army and the land, whole length | the flag stays in its place | the tune of the drum, at its largest |
| 73.5 to 74.5 | black | slow fade | silence |
| 74.5 to 81.5 | the name of the game | the last stroke | long echo |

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
The last line of the title is fully there for 3.6 seconds (76.8 to 80.4).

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
| 51.8 | From the mountains of the north... |
| 54.3 | To the shores of the south... |
| 56.8 | Generations fought to shape the destiny of a civilization. |
| 61.7 | Their battles became history. |
| 65.3 | Their history became legend. |
| 68.8 | Now... |
| 70.3 | History is yours to command. |
| 76.2 | Legends of India. |

The voice is calculated by Kokoro-82M (Apache 2.0) with `tools/voice/tell.py`. It is a new mixture of three of its voices. It is no recording and no copy of a person. In the battle the voice is silent.

## What was left out, and why

- No new pictures. The many periods are told with names and years, not with new scenes.
- Slow motion at the third blow: tried with calculated pictures between the real ones. The edges of the stones broke into small blocks. So the blow plays at its real speed.
- 4K: the source is Full HD. 2.39:1: only a page of stills (see below).
- Of 05w, 12 pictures are not used; of 06, 36 (the long smoke); of 01, the studio sign.

## How it was made

`tools/film/drum/v3/`: `plan.py` (all times), `picture.py` (cuts and changes), `letters.py` (gold letters, title), `voice.py`, `band.py` and `score.py` (music and sound), `gold.py`, `clean13.py`; for the extras `short.py`, `short_score.py` and `extras.py`.
The music is calculated, note by note: war drums, hand drum, horns, conch, low strings, harp, flute. The other sounds are the game's own (`assets/sound`; see `docs/sound-sources.md`). The sound elephant_trumpet is not used.

## The extras (folder `version-3-extras`)

| file | what it is |
|---|---|
| `version-3-clean.mp4` | the film without any letters. Where the names stand, you see the sand drum and then black. The end stays black. Voice and music are in it. |
| `version-3-subtitled.mp4`, `version-3-subtitles.srt` | the spoken words at the foot of the picture. "Empires fell." comes half a second late, because gold letters stand there before. |
| `version-3-30s.mp4` | its own cut and its own music, 30 seconds |
| `version-3-15s.mp4` | its own cut and its own music, 15 seconds |
| `version-3-vertical-30s.mp4` | 1080x1920 for phones. The crop was chosen for each shot; the letters were set anew. The lowest 20 % and the outer 12 % have no letters. |
| `version-3-music.m4a`, `-effects.m4a`, `-voice.m4a` | the three sound tracks of the film. Together they are the whole sound. |
| `version-3-wide-test.jpg` | a test page: how the film would look in 2.39:1 |

Voice, 30 seconds (also upright): For two thousand years... / Kingdoms rose. / Empires fell. / Armies marched for conquest. / Their battles became history. / History is yours to command. / Legends of India.
Letters, 30 seconds: TWO THOUSAND YEARS OF HISTORY. KINGDOMS ROSE. EMPIRES WERE FORGED. 16 LEGENDS 69 BATTLES. NOW, HISTORY IS YOURS TO COMMAND. Then the title card.
Voice, 15 seconds: For two thousand years... / History is yours to command. / Legends of India.
Letters, 15 seconds: TWO THOUSAND YEARS OF HISTORY. NOW, HISTORY IS YOURS TO COMMAND. Then the title card.

Weak places of the extras: the upright film is enlarged 1.8 times from Full HD, so it is softer. In its first gun shot the fire at the muzzle is outside the picture. In 2.39:1 heads and letters come near the edge; the film should stay 16:9.

## Measured

- Loudness -15.0 LUFS, highest peak -1.4 dB. Size 85 MB.
- The voice stands 8 to 18 dB above what plays under it (measured from 120 to 6000 Hz).
- The strokes at the night drum, the lightning, the charge, the third blow and the title begin within 5 thousandths of a second of their picture. At the first volley, the drum in the sun and the second blow the band is already loud, so there the measurement is less clear.
- Near silence: 33.6 to 34.4 s (about -41 dB), 50.0 to 51.2 s (about -36 dB), and before the title.

## Not checked, and weak places

- Nobody has heard the film yet. Sound was only measured. Please listen to: the voice (is every word clear, is the accent natural?), the gate, the chains, the bells of the elephant, and the balance in the battle.
- A speech recogniser (Whisper base.en) understood all 13 lines of the voice alone, word for word. In the finished film it also understood them when it heard whole sentences. Cut into very short pieces it sometimes wrote "No" for "Now", "Do" for "To", "Army's" for "Armies", and "Kingdoms rolls" for "Kingdoms rose". A recogniser is not an ear.
- The sand leaps only in two different ways in the finished material. So each way is seen four times under the eight names.
- The festive elephant is only 4 seconds long; there is no more material.
- The elephant in the battle walks; it does not charge. Therefore its pieces are short.
