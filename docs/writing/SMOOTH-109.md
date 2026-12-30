# Order 15: is Version 109 as smooth as Version 108 with a real graphics card?

**Yes: 109 is as smooth as 108. The middle time per picture is between 5% shorter and 1% longer in all six pairs, for elephants and for horses.**

Measured on the laptop, 30 December 2026. Hidden and muted, nothing in the game changed.

## The machine

- Card used by the browser: **Intel(R) Arc(TM) Graphics** (built into the Intel Core Ultra 9 185H), driver 32.0.101.8860. The laptop also has an NVIDIA GeForce RTX 4060 Laptop GPU, but with the launch line of the order Chromium picks the Intel card. The NVIDIA card was not measured.
- `chrome://gpu`: **Canvas: Hardware accelerated**. Compositing, rasterization and WebGL too.
- Chromium 161.0.8219.4, new headless mode, Playwright 1.66.1, 1920 x 1080.
- Plugged in, battery 100%, Windows power plan "Balanced".
- **Not quite "nothing else running":** the owner's own Chrome and Firefox were open and were left alone. Processor load was about 4 to 5% in a short sample.

## Every result

Milliseconds per picture: middle / 95 of 100 / longest. Order of running: 108, 109, 108, 109, 108, 109, first elephant, then horse, one at a time.

| Fight | Round | Version | Picture | Of it in our own code | Marks | Puffs |
|---|---|---|---|---|---|---|
| elephant | 1 | 108 | 52.5 / 66.4 / 86.2 | 23.3 / 32.4 / 44.8 | 0 | 71 |
| elephant | 1 | 109 | 53.2 / 76.8 / 90.3 | 22.7 / 35.6 / 47.6 | 297 | 44 |
| elephant | 2 | 108 | 50.7 / 62.8 / 77.1 | 22.4 / 32.3 / 47.5 | 0 | 70 |
| elephant | 2 | 109 | 49.8 / 62.5 / 73.8 | 21.2 / 29.8 / 40.5 | 297 | 39 |
| elephant | 3 | 108 | 50.4 / 63.3 / 80.2 | 22.1 / 31.1 / 47.5 | 0 | 74 |
| elephant | 3 | 109 | 48.9 / 62 / 70.4 | 20.5 / 30.2 / 43.8 | 297 | 44 |
| horse | 1 | 108 | 47.8 / 61.3 / 75.1 | 21.2 / 30.2 / 44.8 | 0 | 8 |
| horse | 1 | 109 | 45.6 / 59 / 74.3 | 19.1 / 29.4 / 47.3 | 263 | 0 |
| horse | 2 | 108 | 45.9 / 58 / 79.7 | 20.8 / 29.5 / 50.6 | 0 | 10 |
| horse | 2 | 109 | 45.7 / 57.7 / 67.3 | 19.2 / 30.2 / 39.7 | 261 | 0 |
| horse | 3 | 108 | 46.1 / 56.8 / 74.5 | 20.3 / 28.2 / 43.8 | 0 | 9 |
| horse | 3 | 109 | 44.1 / 56 / 84 | 18.6 / 28.2 / 46.7 | 256 | 0 |

## 109 against 108, same round

| Fight | Round | Middle | 95 of 100 | Longest |
|---|---|---|---|---|
| elephant | 1 | +1.3% | +15.7% | +4.8% |
| elephant | 2 | -1.8% | -0.5% | -4.3% |
| elephant | 3 | -3.0% | -2.1% | -12.2% |
| horse | 1 | -4.6% | -3.8% | -1.1% |
| horse | 2 | -0.4% | -0.5% | -15.6% |
| horse | 3 | -4.3% | -1.4% | +12.8% |

## What to know when reading this

- The one weak spot: in the first elephant round the slow pictures (95 of 100) of 109 took 15.7% longer. Rounds 2 and 3 did not repeat it. The longest single picture jumps about in both versions.
- 109 had 256 to 297 marks on the ground, 108 had none, so the marks were really in the measurement.
- About 45 to 53 ms per picture is not the frame rate a player sees: the test reads a pixel back after each picture, which makes it wait for the card. Reading back that often may also make Chromium move the canvas to the processor by itself. That was not checked; `chrome://gpu` only shows that acceleration is on.
- 109 is not slower by a tenth in two of three rounds, so step 5 (recording with the performance tool) was not needed and not done.

## Raw lines

```
elephant round 1 v108: elephant {"people":200,"picture":[52.5,66.4,86.2],"of it in our own code":[23.3,32.4,44.8],"marks":0,"puffs":71} [42 s]
elephant round 1 v109: elephant {"people":200,"picture":[53.2,76.8,90.3],"of it in our own code":[22.7,35.6,47.6],"marks":297,"puffs":44} [42 s]
elephant round 2 v108: elephant {"people":200,"picture":[50.7,62.8,77.1],"of it in our own code":[22.4,32.3,47.5],"marks":0,"puffs":70} [41 s]
elephant round 2 v109: elephant {"people":200,"picture":[49.8,62.5,73.8],"of it in our own code":[21.2,29.8,40.5],"marks":297,"puffs":39} [39 s]
elephant round 3 v108: elephant {"people":200,"picture":[50.4,63.3,80.2],"of it in our own code":[22.1,31.1,47.5],"marks":0,"puffs":74} [41 s]
elephant round 3 v109: elephant {"people":200,"picture":[48.9,62,70.4],"of it in our own code":[20.5,30.2,43.8],"marks":297,"puffs":44} [38 s]
horse round 1 v108: horse {"people":200,"picture":[47.8,61.3,75.1],"of it in our own code":[21.2,30.2,44.8],"marks":0,"puffs":8} [39 s]
horse round 1 v109: horse {"people":200,"picture":[45.6,59,74.3],"of it in our own code":[19.1,29.4,47.3],"marks":263,"puffs":0} [37 s]
horse round 2 v108: horse {"people":200,"picture":[45.9,58,79.7],"of it in our own code":[20.8,29.5,50.6],"marks":0,"puffs":10} [38 s]
horse round 2 v109: horse {"people":200,"picture":[45.7,57.7,67.3],"of it in our own code":[19.2,30.2,39.7],"marks":261,"puffs":0} [37 s]
horse round 3 v108: horse {"people":200,"picture":[46.1,56.8,74.5],"of it in our own code":[20.3,28.2,43.8],"marks":0,"puffs":9} [38 s]
horse round 3 v109: horse {"people":200,"picture":[44.1,56,84],"of it in our own code":[18.6,28.2,46.7],"marks":256,"puffs":0} [36 s]
```
