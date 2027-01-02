# Trailer version 4: "The Wall"

File: `version-4.mp4`. 53.5 seconds, 1284 pictures, 1920x1080, 24 pictures a second, H.264, AAC 256k.

## Who had the idea
The owner sent no directions for version 4. The idea comes from the lead of this work. It is not an order of the owner.
One wall is the thread of the film. It is hit at the start. We leave it. The drum calls. The wall falls.
Version 4 is short and fast. It says what you do in the game: build a city, raise an army, lead it.

## What happens

| seconds | picture | sound |
|---|---|---|
| 0.0 - 1.75 | the wall, men wait, first blow at 0.83 | wind, one low tone, blow |
| 1.75 - 3.25 | second blow = hard cut to black | the blow ends, 0.4 s full silence, then the voice |
| 3.25 - 7.6 | the night drummer, the great fort behind him (newest `01.mp4`), strokes at 5.25 and 7.2 / 7.3 | the voice ends just before his stroke; the heartbeat begins |
| 7.6 - 14.0 | sand (T1), the great gate, the city | gate, flute, harp, bells |
| 14.0 - 17.5 | petals, the festive elephant, the day goes | bells, deep rumble |
| 17.5 - 22.0 | the conch at night, the fort lights up | far conch in the dark at 16.75, near conch at 18.2 |
| 22.0 - 25.2 | riders in the storm, lightning at 23.75 on the beat | rain, hooves, thunder |
| 25.2 - 28.25 | sunrise, the army | flute, march, growing roll |
| 28.25 - 30.25 | war elephant | all drums, trumpets, low strings |
| 30.25 - 31.75 | gallop | hooves |
| 31.75 - 32.75 | guns from the side, they fire at 32.25 | volley |
| 32.75 - 33.75 | guns from behind, they fire at 33.25 | volley |
| 33.75 - 34.25 | gallop | the music holds its breath |
| 34.25 - 35.25 | the enemy comes out of the smoke | heart, voice |
| 35.25 - 36.25 | drum in the sun, the sticks rise and fall | voice, roll |
| 36.25 - 39.5 | the wall again, exactly at the second blow; third blow at 37.2; the elephant walks out | his stroke is the blow; the loudest part of the film |
| 39.5 - 40.25 | black | full silence |
| 40.25 - 41.75 | hard cut: the flag on the wall (`12.mp4`, whole) | strong hit on the cut, flute and harp |
| 41.75 - 43.25 | hard cut: the last stroke of the drum (`11m.mp4`, whole) | strong hit on the cut, then a soft roll grows, the flute goes on |
| 43.25 - 50.25 | hard cut: the land, the numbers, the name | strong hit on the cut, a hit with the first letters at 43.75, full stroke at 46.25 |
| 50.25 - 53.5 | the land goes dark, the name comes to the middle, KANG WAY GAMES; the last half second goes to black | one last stroke, it rings out to the end |

The beat is 12 pictures. It starts at picture 42, the second blow. The cuts stand on this beat. One cut stands on a half beat: the black at 39.5 s. So the raised trunk is seen to the end.

## The flags: what was wrong, what is new
In the first cut the flag on the wall stood directly before the flag over the land. The same red flag jumped. The owner saw it.
Now the order is: the wall breaks, black and silence, flag on the wall, last stroke of the drum, the land. Two flags never follow each other. There are only plain cuts there, no effect. T12, T13 and T14 are not used.
Proof: `version-4-order.jpg`, every 4th picture from the third blow to the first letters.

## The hits, measured in the finished film
`python3 tools/film/drum/v4/hits.py version-4.mp4`. 0 means: the sound starts at the first instant of its picture. One picture lasts 42 ms.

| hit | picture | second | noise of the stick | whole sound |
|---|---|---|---|---|
| first blow on the wall | 20 | 0.833 | 0 ms | -4 ms |
| second blow, cut to black | 42 | 1.750 | 0 ms | 0 ms |
| first stroke of the night drummer | 126 | 5.250 | 0 ms | 0 ms |
| war elephant | 678 | 28.250 | 0 ms | -2 ms |
| his stroke is the blow | 870 | 36.250 | 0 ms | 0 ms |
| third blow | 892 | 37.167 | +17 ms | +18 ms |
| **flag on the wall** | 966 | 40.250 | -5 ms | -6 ms |
| **last stroke of the drum** | 1002 | 41.750 | -1 ms | -3 ms |
| **the land** | 1038 | 43.250 | -1 ms | +1 ms |
| **first letters** | 1050 | 43.750 | 0 ms | -1 ms |
| the name | 1110 | 46.250 | 0 ms | -6 ms |

The third blow is late on purpose: the stones move one picture later. The cuts were found again in the finished picture: 948, 966, 1002, 1038.

## The exact words of the voice
1. "They said this wall would stand forever." (2.5 s)
2. "Build your city." (12.3 s)
3. "Raise your army." (26.3 s)
4. "When the drum calls, answer it." (33.7 s)
5. "Legends of India." (46.9 s)

The "And" of the first draft is gone. So the line fits before the stroke of the drum.

## The texts
BUILD YOUR CITY / RAISE YOUR ARMY / LEAD THEM TO WAR / 16 LEGENDS / 69 BATTLES / LEGENDS OF INDIA / A STRATEGY GAME / KANG WAY GAMES

- The first two come together with the spoken words. LEAD THEM TO WAR and the numbers come alone.
- Each one is fully seen for 1.2 seconds or longer.
- The name stands for almost 6 seconds, KANG WAY GAMES for 2.3 seconds.

## Skipped
- No new scene and no changed scene. Nothing was drawn.
- The sand drum with the studio name is not in this film. The maker stands at the end.
- No `elephant_trumpet`. Only `elephant_rumble`.

## Transitions
T1 and T7 are the finished ones of the kit. T2, T3, T4, T5 are the same functions of `trans.py`, with the scenes nearer together. All other changes are hard cuts.

## How it was made
From the top folder:
1. `python3 tools/film/drum/v4/pictures.py trans <work>`
2. `python3 tools/film/drum/v4/pictures.py film <work> film.mp4` (the land comes from `kit/13-without-letters.mp4`)
3. `python3 tools/film/drum/v4/sound.py <Kokoro folder> <stems folder>` makes music, effects, voice and mix.
4. ffmpeg: two passes at 11.6 Mbit, sound AAC 256k.

Music, effects and voice also lie alone in `version-4-sound/`.
The plan of all cuts is `tools/film/drum/v4/cut.py`.

The voice: Kokoro-82M, a mix of am_onyx, bm_lewis and hm_psi, a little slower, with a larger throat and a light Indian accent. It starts from the old narrator "elder" and is deeper: middle pitch about 90 Hz, "elder" about 110 Hz. No recording of a person was used or copied.

## Measured
- Loudness -14.8 LUFS, highest true peak -1.8 dB. File size 80.0 MB.
- The voice stands 12 to 15 dB over music and effects between 200 and 4000 Hz. Over black at the start it is almost alone.
- A speech program (Whisper) listened to the finished mix. It wrote down all five lines word for word.
- All hits stand within 20 ms of their picture, see the table above.
- Lightning (570) and the two volleys (774, 798) are set to the picture. Many shots and the rolling thunder start there, so their exact start cannot be measured well in the mix.
- Full silence at 2.1 to 2.5 s and at 39.6 to 40.2 s. Both are planned. At 5.0 s it is very quiet for a quarter of a second: the breath before his first stroke.
- `check_film.py`: nothing stands still except the planned black at the start and the last card (from 51 s). All 11 sheets were looked at. All texts were read letter by letter.

## Could not be checked
- I cannot hear. I do not know if the voice is beautiful, or if the music moves you.
- I do not know if the blow on the wall is heavy enough on a small phone speaker. Its weight is low.
- Please listen with headphones to: the first 6 seconds, 33 to 40 seconds, and the last 6 seconds.

## Weak points
- The festive elephant is clear for about 1.3 seconds only.
- The film starts with a loud blow after 0.8 seconds.
- The same gallop picture is used two times.

## Licences
- Pictures: our own.
- Music: made by our own program, note by note. No recordings.
- Effects: `assets/sound`, sources in `docs/sound-sources.md`.
- Voice: Kokoro-82M, Apache 2.0. English word list misaki, Apache 2.0.
- Title letters: the font of our game (`bharat-title`).
