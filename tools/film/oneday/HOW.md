# The film "One Day"

The light of one day over the living land of the game: a lamp before dawn, the net at sunrise, the well, the harvest, the market at noon, elephants in the silver grass, clouds and a peacock, the first drops, the monsoon, windows at dusk, fireflies and the same lamp again. No battle, no word but the name. 11 shots, 74.8 s; upright 8 shots, 30 s.

**What holds it together:** each hour hands on something round to the next: the pool of lamplight, the net, the well, the parasol of the market, the king's parasol, the peacock's fan, the ring of a drop, the lamp.

| File | What |
|---|---|
| `film.cjs` | the driver: serves the game, holds its clock, 30 pictures a second. `--at 1,3` stills, `--quick` small, `--tall` upright, `--live 3` keeps the scene open (`./live.sh s01 'javascript'` changes it and takes a new still) |
| `day.js` | on top of `../gameplay2/kit.js`: the camera, people and animals on drawn ways, light of the hour, lamps and windows, mist, fireflies, rings on water |
| `s01.js` ... `s13.js`, `bank.js` | the scenes (s05, a wood, was taken out as the weakest; s08 never was) |
| `cut.json`, `cut_tall.json` | order, length, for the upright cut also where each begins |
| `score.py`, `score_tall.py` | the whole sound, made anew for the cut times |
| `cut.py` | joins everything: `python3 cut.py film.mp4 [--tall]` |
| `all.sh [--tall]` | films every shot that is missing in `out/`, two side by side (about 2.5 minutes a shot without a graphics card) |
| `walk_check.js`, `walks.sh`, `walks.py` | looks in every picture whether a person, animal or boat stands in a building, is painted over one that is in front of it, goes through goods, beasts or other people, or has a foot in water: `./walks.sh && python3 walks.py` (one shot: `node film.cjs s12 --walk [--tall]`) |
| `market_ways.py` | plans the ways of the market's walkers round houses, goods and each other, and writes them into `s06.js` |
| `curve.py`, `sheet.sh` | loudness over time; pictures in a row, to look for faults in movement |

**The camera.** The land is drawn at one size (zoom 2 to 3; at 2 a point of a sheet is a point of the picture, at 3 it covers one and a half, which still looks crisp; about 2.1 where a boat, whose sheets are half as fine, is near). The view does not move in it; a window glides over the larger picture. So no brick shimmers and nothing stutters.

**Changed in the copy the film's browser gets** (no file of the game): no strips of the player's colour over the roofs, as many drops to the eye as on a screen although the drawn view is larger, no golden light round heroes, a calmer river (`../gameplay2/river.js`). Laid over by the film, and **not in the game**: mist, the colour of the hour with its long shadows, lamps lit without rain, fireflies, glints, the large rings of the first drops, the near streaks of rain, steam on the roofs, the water the elephant sprays (its stretched trunk is the game's own picture).

**Traps.** Buffaloes are painted half under water: only in rivers. Shoals of fish look like floating leaves in mist. A way between two of the eight directions makes a boat turn to and fro ; the game's own steering turns it as well. `day.js` holds the heading: only the film may turn a bow. No automatic check finds such a thing; look at the boat in a row of pictures (`sheet.sh`).

**Ways go through nothing by themselves.** A walker of the film follows the drawn points straight, without the game's path finding, so a careless way leads through a hall and he is painted over its roof. After every change of a way or a building run `walks.sh`; it must name nothing (two fleeing hens that brush each other in the upright s03 are all that is left).

**Filmed twice is nearly the same.** Chance and ways repeat exactly, but the clock starts with the time the page took to load, so grass, steps and raindrops stand a little differently in each filming.
