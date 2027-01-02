# Version 7: the long trailer

`version-7.mp4`: 58.25 seconds, 1920 x 1080, 24 pictures a second. It follows the owner's words on version 5.
The narrator in this file is "Commander". `version-7-voices.mp4` lets you compare four narrators.

## What the owner asked, and what was done

| Asked | Done |
|---|---|
| The flag of version 1 was better | From 0:42.75 to 0:53.75 the film is version 1 without any change: wall, white dust, flag, drum, land, name |
| Every name with the circle on the drum | All six names stand on the same rings of sand, and the rings stay as long as the name. No flying sand behind a name |
| A few voices to choose from | Commander, young fighter, warrior queen, and the owner's own voice |
| Less dramatic, more adrenaline | 13 very short lines, spoken like orders. The film is 21 seconds shorter than version 5. The drums run in sixteenths almost from start to end |

## Time table

| Time | Picture | Words on the picture | Spoken |
|---|---|---|---|
| 0:00.0 | The wall, two blows, black | | |
| 0:02.3 | The drummer at night, plain and castle | | You hear that drum? / That means war! |
| 0:06.3 | The gate, the city, the painted elephant | | Build your city! |
| 0:11.0 | The conch, the lights of the fort, riders, the other army | | They are coming! |
| 0:16.8 | Card | DEFEND THE KINGDOM. / REPEL THE INVADERS. | |
| 0:18.5 | Sunrise, the army | | Raise your army! |
| 0:21.0 | The campaign map of the game | | Sixteen legends! / Sixty-nine battles! |
| 0:24.5 | War elephant, riders, guns | OUTTHINK EVERY KING / COMMAND EVERY BATTLEFIELD | Take aim! / Fire! |
| 0:34.5 | Six strokes, each name on the rings: 1.5, 1.25, 1, 1, 1 and 0.75 s | KING PORUS 326 BCE / SAMRAT ASHOKA 261 BCE / SAMUDRAGUPTA 350 CE / MAHARANA PRATAP 1576 CE / CHHATRAPATI SHIVAJI MAHARAJ 1674 CE / PESHWA BAJIRAO 1728 CE | |
| 0:41.0 | The sticks go up; then the music stops, only stone is heard | | Bring it down! |
| 0:42.8 | The wall breaks, dust, the flag, the drum | | Your turn. |
| 0:48.3 | The land and the name | LEGENDS OF INDIA | Legends of India. |
| 0:53.8 | Card, then the sand forms the name of the studio | COMING SOON / WISHLIST NOW ON STEAM | Wishlist now! |

## The voices

- Commander, young fighter, warrior queen: voices of the model Supertonic 3. They are calculated.
- The owner's own voice: calculated by Pocket TTS (CC-BY 4.0, by Kyutai: name it in the credits if this voice is used) from the recording the owner gave. The recording is not in the repository.
- A speech recogniser wrote down every line of every voice without a mistake, as long as no music plays.

## Measured

- 1398 pictures, 77 MB. Loudness -12.4 LUFS, highest peak -1.2 dBFS. Black only from 1.75 to 2.25 s and at the very end.
- 35 strokes were measured against their pictures: 34 within 3 thousandths of a second. At the first volley the shout "Fire!" comes just before the shot, as planned.
- Every spoken line stands 10 to 14 dB above music and noises.
- In the finished mix the recogniser understood all 13 lines of Commander, fighter and queen. Of the owner's voice it misheard three: "Raise your army", "Take aim" and "Wishlist now". A new recording, spoken loudly, would be better than the calculated one.
- Every tenth picture of the film was looked at.

Nobody has listened to it. Sound can only be measured here.

## Before you publish

- "Wishlist Now on Steam" is true only when the Steam page is open.
- The Steam icon is a trade mark of Valve. Check their brand rules.
- The elephant's trumpet is a real recording from Wikimedia Commons (CC0).
- Steam asks what was made with AI. Calculated voices belong in that statement.

Scripts: `tools/film/drum/v7/` (`cut7.py` the plan, `film.py` pictures, `voices.py` narrators, `sound7.py` music and sounds). They use the tools of version 6, and the night of version 5.
