# The sound of the gameplay trailer, measured

Written by `tools/film/gameplay2/sound_check.py`; nobody has heard the track yet. Measured by ffmpeg (EBU R 128): **-14.0 LUFS** over all, loudness range 8.2 LU, **true peak -2.0 dB**. Samples at or above full scale: 0.

The last version: -15.2 LUFS, range 8.1 LU, true peak -0.8 dB.

## Every blow: picture, sound, spectrum

`off`: sound against picture in thousandths of a second (one picture of the game is 17, the limit 33). `phone`: how far the blow rises above what was heard just before when everything under 150 Hz is taken away. `share`: how much of its energy lies above 150 Hz. `music`: how far the music lies under the blow.

| film | blow | what is seen | off | under 60 | 60-150 | 150-500 | 500-2k | over 2k | share >150 | phone | music |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.50 | lamp catches | lamp catches | +24 | 0 | 45 | 17 | 35 | 3 | 55 % | +23.8 dB | 88.7 dB |
| 2.58 | elephant foot 1 | close, the painted foot comes down | +3 | 29 | 36 | 31 | 3 | 1 | 35 % | +2.1 dB | 10.6 dB |
| 8.82 | the name falls | the leather panel is caught by its cords | +26 | 9 | 31 | 51 | 8 | 0 | 60 % | +10.5 dB | 10.0 dB |
| 11.80 | **THE CLOTH TEARS** | first picture with a hole in the cloth (354) | -1 | 5 | 35 | 48 | 10 | 2 | 60 % | +54.4 dB | 26.3 dB |
| 13.18 | he trumpets | the hole in the cloth is open, he stands there | +2 | 31 | 28 | 20 | 17 | 5 | 41 % | +5.7 dB | 12.7 dB |
| 17.00 | card 1 | the panel is caught by its cords | +2 | 13 | 27 | 52 | 8 | 0 | 60 % | +5.9 dB | 16.1 dB |
| 18.65 | the new age | the light runs outward from the hall | -1 | 16 | 30 | 13 | 37 | 3 | 54 % | +2.6 dB | 10.1 dB |
| 23.70 | the ram strikes | the head meets the gate | +4 | 7 | 65 | 24 | 4 | 0 | 28 % | +6.9 dB | 11.1 dB |
| 23.93 | the gate cracks | the tower beside the gate breaks | +16 | 2 | 47 | 40 | 10 | 1 | 51 % | +3.9 dB | 15.6 dB |
| 24.55 | the gate falls | the gate bursts | +7 | 9 | 44 | 38 | 7 | 2 | 46 % | +8.2 dB | 18.4 dB |
| 26.50 | card 2 | the panel is caught by its cords | +4 | 9 | 28 | 51 | 11 | 1 | 63 % | +9.5 dB | 18.8 dB |
| 29.05 | horse against man 1 | a man is thrown down | +1 | 3 | 71 | 17 | 7 | 1 | 26 % | +4.8 dB | 10.1 dB |
| 29.48 | horse against man 2 | a man is thrown down | +1 | 3 | 67 | 20 | 8 | 1 | 30 % | +3.3 dB | 10.2 dB |
| 29.55 | horse against man 3 | a man is thrown down | -41 | 2 | 72 | 18 | 6 | 1 | 26 % | +0.7 dB | 10.5 dB |
| 29.62 | horse against man 4 | a man is thrown down | -20 | 3 | 74 | 16 | 6 | 1 | 23 % | -1.3 dB | 10.2 dB |
| 29.75 | horse against man 5 | a man is thrown down | +1 | 5 | 74 | 14 | 6 | 1 | 21 % | +0.3 dB | 10.5 dB |
| 30.12 | horse against man 6 | a man is thrown down | -27 | 8 | 65 | 20 | 5 | 1 | 26 % | +1.8 dB | 11.4 dB |
| 30.25 | horse against man 7 | a man is thrown down | +7 | 4 | 71 | 18 | 5 | 1 | 24 % | +0.5 dB | 13.1 dB |
| 30.28 | horse against man 8 | a man is thrown down | -26 | 6 | 73 | 15 | 5 | 1 | 21 % | -0.2 dB | 12.3 dB |
| 33.08 | ship rams ship | the bow goes into the side | +1 | 12 | 51 | 29 | 7 | 1 | 37 % | +6.4 dB | 15.3 dB |
| 33.83 | she breaks in two | the hull parts | +7 | 10 | 46 | 40 | 3 | 1 | 44 % | +3.4 dB | 10.0 dB |
| 34.30 | boat gun 2.5 | smoke at the bow | +0 | 9 | 46 | 35 | 9 | 2 | 46 % | +1.4 dB | 10.0 dB |
| 36.00 | card 3 | the panel is caught by its cords | +0 | 10 | 30 | 50 | 9 | 0 | 60 % | +7.3 dB | 12.5 dB |
| 38.83 | Bajiprabhu strikes | the spearman falls | +4 | 5 | 71 | 15 | 5 | 4 | 24 % | +1.7 dB | 10.1 dB |
| 43.50 | a tent pole breaks | the tent sags | +4 | 12 | 31 | 54 | 3 | 1 | 57 % | +8.8 dB | 10.4 dB |
| 44.20 | the tent falls | the canvas comes down | +3 | 2 | 56 | 28 | 13 | 0 | 42 % | +3.7 dB | 12.1 dB |
| 46.00 | card 4 | the panel is caught by its cords | +4 | 14 | 36 | 39 | 10 | 1 | 50 % | +6.1 dB | 10.7 dB |
| 48.78 | gun 1 | smoke at the first muzzle | +8 | 11 | 51 | 28 | 8 | 1 | 37 % | +3.8 dB | 12.2 dB |
| 48.98 | gun 2 | smoke at the second muzzle | -9 | 9 | 53 | 31 | 6 | 1 | 38 % | +3.6 dB | 22.5 dB |
| 49.95 | **THE WALL FALLS** | the wall bursts open | +0 | 10 | 54 | 29 | 6 | 1 | 36 % | +30.5 dB | 33.9 dB |
| 52.90 | the hall falls, storey 1 | a storey breaks | +13 | 10 | 55 | 27 | 6 | 1 | 34 % | +4.0 dB | 10.2 dB |
| 53.22 | the hall falls, storey 2 | a storey breaks | +23 | 14 | 47 | 29 | 9 | 1 | 39 % | +2.0 dB | 11.0 dB |
| 53.56 | the hall falls, storey 3 | a storey breaks | +0 | 12 | 43 | 36 | 9 | 1 | 46 % | +1.7 dB | 11.7 dB |
| 55.02 | **THE NAME** | the leather panel is caught by its cords, end picture 7 | +1 | 14 | 36 | 40 | 9 | 1 | 50 % | +40.6 dB | 10.0 dB |
| 61.05 | last stroke, the lamp goes | the light sinks (from 61.1) | +26 | 25 | 48 | 19 | 7 | 0 | 27 % | +0.9 dB | 10.1 dB |

Feet of the great elephants (43 steps, close in the theatre and in shot 1): sound against picture in the middle +1, nine in ten within 38 thousandths; the music lies 11.2 dB under them in the middle.

Outside the limits (33 thousandths, 6 dB, 20 % above 150 Hz): horse against man 3 (-41, phone +0.7, music 10.5, 26 %).

## The three breaths

- before the tear (11.62 to 11.80 s): 37 dB under the second before it, the blow then stands 49 dB above the silence
- before the wall (49.82 to 49.95 s): 41 dB under the second before it, the blow then stands 43 dB above the silence
- before the name (54.66 to 55.02 s): 40 dB under the second before it, the blow then stands 44 dB above the silence

## Scene by scene (LUFS)

| scene | seconds | now | last version |
|---|---|---|---|
| lamp, riders | 0.4 to 2.4 | -25.2 | -22.8 |
| the foot | 2.4 to 5.0 | -21.2 | -18.2 |
| two armies | 5.0 to 8.4 | -19.7 | -16.3 |
| the name in leather | 8.4 to 10.8 | -18.5 | -15.5 |
| THE TEAR | 11.8 to 13.0 | -11.3 | -8.7 |
| shot 1 | 13.0 to 16.8 | -14.9 | -14.9 |
| card 1 | 16.8 to 18.3 | -15.4 | -16.5 |
| shot 2, town | 18.3 to 22.3 | -15.5 | -19.3 |
| shot 3, gate | 22.3 to 26.3 | -14.8 | -15.4 |
| card 2 | 26.3 to 27.8 | -14.8 | -16.4 |
| shot 4, ford | 27.8 to 31.8 | -14.4 | -16.0 |
| shot 6, ships | 31.8 to 35.8 | -14.0 | -14.7 |
| card 3 | 35.8 to 37.3 | -14.2 | -16.0 |
| shot 5, bridge | 37.3 to 41.3 | -13.5 | -17.5 |
| shot 7, night | 41.3 to 45.8 | -13.7 | -18.6 |
| card 4 | 45.8 to 47.3 | -13.5 | -15.3 |
| shot 8, guns | 47.3 to 49.4 | -13.4 | -11.7 |
| THE WALL | 50.0 to 50.8 | -10.0 | -12.5 |
| shot 8, gap | 50.8 to 54.4 | -12.5 | -13.2 |
| THE NAME | 55.0 to 56.3 | -9.4 | -12.3 |
| the whole line | 56.3 to 61.0 | -11.2 | -20.2 |

## Joins and clicks

Jumps of a single sample away from any blow: 0.42 s (crackle of the fire, a drop), 3.94 s (crackle of the fire, a drop), 4.63 s (crackle of the fire, a drop), 5.55 s (crackle of the fire, a drop), 10.16 s (crackle of the fire, a drop), 18.00 s (music), 41.66 s (crackle of the fire, a drop). At the cuts of the film the largest jump is 11.4 times its surroundings (a click would be above 14), at 5.00 s.

The limiter takes more than 6 dB off during 0.0 % of the film, more than 3 dB during 3.9 %.

![loudness, second by second](sound_curve.jpg)
