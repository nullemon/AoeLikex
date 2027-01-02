# Version 6: Final Reveal Trailer (Master Cut)

`version-6.mp4`: 63.0 seconds, 1920 x 1080, 24 pictures a second, H.264, AAC 256k.
One beat is 12 pictures (half a second). Every hard cut stands on the beat grid or on a seen blow.
Nobody has listened to the film yet. The sound was only measured.

## Time table

| Time | Picture | Words on the picture | Spoken |
|---|---|---|---|
| 0:00.0 | The old wall, near. A blow, stone cracks, a second blow, hard cut | | |
| 0:01.8 | Black, silence | | |
| 0:02.3 | The citadel at night: moon, torches, mist. A distant drum | | They said these walls would stand forever. |
| 0:04.5 | The night drummer, the same citadel behind the drum | | |
| 0:09.0 | The great gate opens | | For two thousand years, |
| 0:11.8 | The painted elephant in falling petals (hard cut from the gate) | | Empires rose in gold. |
| 0:14.3 | The conch on the night wall, the fires of the citadel answer | | Then came the invaders. |
| 0:17.5 | Card | DEFEND THE KINGDOM. / REPEL THE INVADERS. | |
| 0:20.0 | Riders in the storm, lightning | | |
| 0:21.8 | The other army comes over a ridge in the rain | | |
| 0:23.3 | Sunrise, a man with his horse before the army and the citadel | | Steel alone will not win the field. |
| 0:26.0 | The campaign map of the game | (names of the map) | |
| 0:30.3 | War elephant, its eye, riders, a gunner takes aim | | Outthink every rival. |
| 0:33.8 | Drum stroke, card | OUTTHINK EVERY KING | |
| 0:35.5 | The volley, smoke | | Command every battlefield. |
| 0:38.0 | Drum stroke, card | COMMAND EVERY BATTLEFIELD | |
| 0:39.8 | The guards brace before the wall, raised sticks | | When the drum calls, Answer it. |
| 0:42.0 | Half a second without music: only grinding stone | | |
| 0:42.5 | The elephant breaks through the wall, slower in the middle | | |
| 0:45.5 | Six strokes on the sand drum (1.2, 1.1, 1.0, 0.9, 0.9, 0.8 s) | KING PORUS 326 BCE / SAMRAT ASHOKA 261 BCE / SAMUDRAGUPTA 350 CE / MAHARANA PRATAP 1576 CE / CHHATRAPATI SHIVAJI MAHARAJ 1674 CE / PESHWA BAJIRAO 1728 CE | |
| 0:51.4 | The banner is planted, the army | | |
| 0:54.1 | Card | 16 LEGENDS. 69 BATTLES. | |
| 0:55.9 | Title, sun emblem | LEGENDS OF INDIA / A HISTORICAL GRAND STRATEGY GAME | Legends of India. |
| 0:59.1 | Card with the Steam icon | COMING SOON / WISHLIST NOW ON STEAM | |
| 1:01.1 | The sand jumps and forms the name of the studio | KANG WAY GAMES | |

The letters are drawn as capitals of two heights. They read as capitals, as in the brief.

## How it was made

- The finished scenes of the trailer kit were used. The scripts are in `tools/film/drum/v6/`.
- New: the night citadel (`nightland.py`, the citadel, rock and trees of the sunrise scene in moonlight, with torches and lit windows). It also stands behind the night drummer (`night6.py`).
- New: the other army on the ridge (`ridge.py`), with our own figures. Its banners are plain and carry no sign.
- New: the map. It is the real campaign map of the game, filmed in the game without the menus (`mapfilm.cjs`), then shown by a moving camera in warmer light.
- New: all cards and names, in bronze with embers (`letters.py`). The music, effects and mix (`sound6.py`), and the voice (`say.py`, the old narrator of version 4).
- Every second picture of the ridge was calculated. The pictures between were made from their neighbours.

## Sources from outside

- Elephant trumpet: a real recording, "Elephant voice - trumpeting.ogg" on Wikimedia Commons, CC0 (public domain), 1 February 2011. It is used a little slower and deeper. It is `tools/film/drum/v6/elephant-cc0.ogg`.
- Steam icon: "Steam icon logo.svg" on Wikimedia Commons, not changed. It is a trade mark of Valve. Check Valve's brand rules before you publish.

## Measured

- 1512 pictures, 63.0 seconds, 89 MB. No black picture except the wanted black at 0:01.8 and the last quarter second.
- Loudness -14.8 LUFS, highest peak -1.4 dB, range 6.6 LU.
- Every spoken line is at least 10 dB over music and effects in the range of speech. No two lines meet.
- The blows were measured against the pictures: 14 of 16 are within 20 thousandths of a second, the others within 40 (one picture).
- The stop at the cracking wall is half a second without music. The black after the cold open is silent for about a sixth of a second, because the blow still rings out.

## Of the brief, not done or done in another way

- **Map:** the brief asks for borders that spread and armies that move. The game does not have this. The film shows the real map: the objects and names of the 16 legends, then the campaign of Bajirao with its way and its battles. Only the way that the map really draws glows.
- **Steel on shields, close:** left out. We have no such picture. You only hear it, low, under the smoke.
- **Burning match, very close:** left out. We have the gunner's face and lock while he aims.
- **Close pictures** of the elephant's eye and the gunner are parts of finished pictures, enlarged. They are a little softer.
- **The guards turn:** they do not turn earlier than in the finished scene. The second wall scene starts where they already turn.
- **Spoken lines:** the voice is calculated, not an actor. "For two thousand years" and "When the drum calls" are spoken with a short pause after them. The long pause of the dots sounded wrong when measured (holes of more than a second).
- **Times:** some lines are up to a second and a half from the brief, so that no line is cut off and none meet.
- **"Grand strategy":** the words are as in the brief. Our own notes call the game "a strategy game".
- **Years:** the game says "about" 261 BCE for Kalinga and "about" 350 CE for Kanchi. The cards leave "about" out, as asked. 1674 is the year Shivaji was crowned. In the game it is also a year of the battle "Umrani" (April 1673 and February 1674).
- No studio logo at the start, no dissolve from the gate to the elephant, no flight through the street, no yellow letters, no BUILD YOUR CITY: left out, as the brief asks.

## Weak places

- All instruments are calculated. A real brass and string recording would sound larger.
- The pictures between two calculated pictures on the ridge can be a little soft.
