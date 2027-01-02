# Trailer version 5: version 1, mended

File: `version-5.mp4`. 79 seconds, 1896 pictures, 1920x1080, 24 pictures a second, H.264, AAC 256k.

## Who had the idea
The owner looked at versions 1 to 4 and wrote what they liked. This film does exactly that list:

| the owner wrote | in this film |
|---|---|
| "remove all that and just keep the plains in night with the castle" | 5.0 - 9.0 s: the night drummer stands before an empty plain. No people, no torches, no purple ground, no old fort. |
| "use the castle from 0:34 and make a night version" | the castle of the last scene stands on its rock behind the drummer, in moonlight |
| "make sure you fix this sequence properly" (the stroke with the flying sand) | hand, arm and both sticks were traced by eye in the pictures of the stroke and before and after it; no holes, no torn stick, no torch left |
| "a narrator would be good" | a deep voice, eight short lines |
| the text between the scenes, from version 2 | OVER 2,000 YEARS OF HISTORY / DEFEND THE KINGDOM / OUTTHINK EVERY KING, each on one drum stroke |
| the kings' names with the drum, from version 3 | six names, each on a stroke that lets the sand leap |
| the drum and the elephant, from version 4 | drum in the sun, the wall breaks exactly on the stroke, the elephant walks out |
| "coming soon wishlist on steam" | the last card |

## What happens

| seconds | picture |
|---|---|
| 0.0 - 5.0 | sand leaps on the drum, KANG WAY GAMES |
| 5.0 - 9.0 | the drummer at night, castle in the distance; strokes at 7.0 and 9.0 |
| 9.0 - 10.5 | card OVER 2,000 YEARS OF HISTORY |
| 10.5 - 26.5 | the great gate, the city, the festive elephant, the conch in the night |
| 26.5 - 28.0 | card DEFEND THE KINGDOM |
| 28.0 - 37.0 | riders in the storm, lightning at 31.0; sunrise, the army |
| 37.0 - 38.5 | card OUTTHINK EVERY KING |
| 38.5 - 48.5 | the charge, the war elephant, the guns |
| 48.5 - 53.5 | the drum in the sun; the wall breaks at 50.4; the elephant walks out; dark and quiet |
| 53.5 - 64.0 | the six names |
| 64.0 - 74.0 | the flag, the army on the plain; the name of the game at 69.0 |
| 74.0 - 79.0 | COMING SOON / WISHLIST NOW ON STEAM |

## The exact words of the voice
1. "They have heard this drum for two thousand years." (5.6 s)
2. "Build a city worth defending." (14.6 s)
3. "For they will come." (24.1 s)
4. "Raise your army." (32.9 s)
5. "Lead them yourself." (35.0 s)
6. "Their legends are written." (64.1 s)
7. "Now, write yours." (66.5 s)
8. "Legends of India." (69.9 s)

The voice is a computer voice (Kokoro, free for trade). It is not the voice of the owner. If the owner records these eight lines, `v5/score.py` puts them in the same places.

## The names
King Porus 326 BCE, Samrat Ashoka 261 BCE, Rani Naiki Devi 1178 CE, Maharana Pratap 1576 CE, Shivaji Maharaj 1659 CE, Peshwa Bajirao 1737 CE. The years are years of battles in the game (`js/campaigns.js`). Ashoka's year is the usual one; historians say "about".
Shivaji was crowned in 1674, so he is not called Chhatrapati in 1659.

## How it is made
`tools/film/drum/v5/`: `night.py` with `outline.py` and `outline2.py` (the drummer), `letters.py` (the new bronze letters), `film.py` (the pictures), `voice.py`, `score.py` (the sound). No old film and no file of the kit was changed. The kit (`docs/trailers/drum/kit`) and the scripts of versions 2 and 3 lie on the branches of the trailer, not on this one.
The picture material of version 1 and 3 is used as it was. Music: calculated, our own. Noises: the free recordings listed in `docs/sound-sources.md`. `elephant_trumpet` is not used.

## How it was checked
- `tools/film/check_film.py`: 1896 pictures, no picture stands still, loudness -15.0 LUFS, highest peak -1.4 dBFS. Nearly silent only at 52.5 - 53.5 s (after the wall, on purpose), just before the name (68.75 s) and just before the last card (73.5 s).
- The voice stands 8.5 to 16 dB above the music in every line.
- The whole film was looked at, three pictures a second. The night pictures were looked at much closer, the ten pictures of the stroke one by one beside the original. At 7.1 s the rising stick is a soft streak: it moves that fast there.
- All words on the screen were read letter by letter.

## Open
- Nobody has listened to it yet. The sound was only measured.
- "Wishlist Now on Steam" is only true when the Steam page is open. Publish it after that.
