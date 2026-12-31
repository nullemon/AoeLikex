# The great moments, part 13 of the second account

Branch `claude/vigilant-bell-0fwbxz`. The order: `docs/next-work-13.md`. Nothing is online.

## The owner's word while the work went on (30 December)
*"We dont need SMOKE under leg i think when soldiers or animals walk, this is one thing i dont want."* So nobody raises dust by walking any more: men, horses, elephants, camels, wheels. Splashes in shallow water, footprints and the clods behind a running horse stay. This took a change in `tread()` of `js/bits.js`. The dust when an elephant strikes stays: that is a blow, not a step. Not touched: the cloud on the horizon that shows a marching army in some battles (`js/fx.js`; the battle of Bayana tells the player to watch for it).

## A. The war elephant (`elephant`, `warelephant`)
**The three moments.** *Before:* on the last three tiles before the enemy head and trunk go up, the ears stand out, the mahout leans back (`lift`, `rush`). *Blow:* the old blows are kept; their lowest picture is lower, with all the weight on the forelegs; out of the charge they start without the quiet first picture. *After:* it shakes its head, ears and trunk swing after it, the ears fall, the mahout, thrown forward, sits up (`wind`, 0.80 s; the archers' elephant, which shoots, 0.42 s).

**The three places.** *Men:* those within 1.9 tiles sway back up to 0.3 tile and return in half a second; only the picture; own men less, horses half; never a village animal, a gun or its oxen. *Light:* a cloud that rolls out and hangs about two seconds, lit from the side of the sun; thinner on grass, none on wet ground; no glow. *Ground:* round prints, two deep hollows with thrown earth under a blow, all for 60 seconds, the last 18 fading; tall grass pressed flat within 1.15 tiles, lying 40 s, up again after 85 s.

The jolt that shook men when an elephant or a machine struck a building (`stamp` in `js/bits.js`) is gone.

**Files.** New: `js/charge.js`, `assets/sprites/charge.png` and `.json`, `tools/blender/charge_marks.py`, `moment_pics.py`, `moments/elephant.js`, `moments/film.py`, `tools/tests/crowdfight.cjs`. Changed: `js/tallgrass.js`, `js/bits.js` (one import, one line in the constructor, `stamp`, and `tread` for the owner's word), `tools/blender/moves_elephant.py`, the two sheets and their entries in `manifest.json`. **In a file that is not mine: `js/sprites.js`, one import and one line in `unitFrame()`.**

**Numbers.**
| | before | after |
|---|---|---|
| 200 in one fight, a third of them elephants: ms per picture, middle / 95 of 100 / longest | 34 / 43–45 / 57–82 | 35 / 44–46 / 55–60 |
| `elephant` sheet | | ×1.29, no side over 4080 |
| `warelephant` sheet | | ×1.25, no side over 4040 |
| `balance.mjs standard ordinary`, seeds 1 and 2 | | the same to the last figure |

Measured with `tools/tests/crowdfight.cjs` in Chromium without a graphics card, so only the difference counts; before the walking dust was taken out. At most 299 marks and 28 clouds at one time. `tallgrass.mjs` and `saves.mjs`: all well.

**Not tested:** a real phone or a computer with a graphics card; a whole match played by hand; the charge in all eight directions in the running game (the pictures of three were looked at).

**Weak:** `naiki` has the marks but not the new pictures: she is a hero, and they wait for the owner's yes. An elephant that is already beside its enemy strikes without the raised trunk. With 200 in a fight the oldest marks go before their minute is over. In a close line of men the sway is hard to see.

**For whoever puts it online:** `tools/stamp.py` was not run, because it writes `index.html`.

## B. The horse charge (`horseman`, `companion`, `ghuridlancer`, `savar`, `rajput`)
Film: `docs/moments/horse.mp4` (today, new, new slowly, through a river today and new).

**The three moments.** *Before:* on the last five and a half tiles, after a run of at least a tile and a half, the horse gathers for half a stride while the lance comes down (`lift`, 4 pictures). *Charge:* flat out, neck and lance level, sabre raised where he has one (`rush`, 8). *After:* after the blow of the charge, and only that one, the horse throws up its head and the rider lifts his arm (`wind`, 4). Later blows of the same fight look as before.

**The three places.** *Men:* those close by sway back, three quarters as far as from an elephant. *Ground:* hoof prints on every walk; in the charge a torn track, tall grass laid down, lumps of earth and sods with their grass thrown up behind and, at the clash, forward. All of it stays up to a minute. *Water:* in the shallows no prints, but spray behind each horse and a larger one at the clash. *Light:* nothing of its own; there is no dust, by the owner's word.

**Files.** Changed: `js/charge.js` (`rider`, `horse`, `hurl`, `splash`, `burst`), `js/bits.js` (`charge` only), `tools/blender/moves_horse.py`, `moment_pics.py` (sheets with extra ways of falling), `charge_marks.py` (clods), the five sheets, `manifest.json`, `charge.png`, `charge.json`. New: `savar_3.png`, `tools/blender/moments/horse.js`. `charge.png` also holds craters and wheel ruts for part C, not used yet.

**Numbers.**
| | before | after |
|---|---|---|
| 200 in one fight, mostly riders: ms per picture, middle / 95 of 100, two runs each, in turns | 40 / 57, 44 / 57 | 54 / 67, 41 / 58 |
| the same, measured before the clods were enlarged | 50 / 63, 50 / 65 | 45 / 61, 49 / 65 |
| sheets | | `horseman` x1.22, `companion` x1.26, `ghuridlancer` x1.24, `savar` x1.15, `rajput` x1.17, no side over 4083 |
| pictures that were there before and are changed | | 0 |
| `balance.mjs standard ordinary`, seeds 1 and 2 | | the same |

The runs differ by up to a third from each other, so these numbers show no clear change either way. At most 260 marks at one time, 110 of them hoof prints. `tallgrass.mjs`, `saves.mjs`, `greatsheets.cjs`: all well.

**Not tested:** a phone or a computer with a graphics card; a whole match by hand; the charge in the running game in directions other than to the right (of the new pictures I looked at three directions of the horseman and two of the companion, Ghurid lancer and Rajput).

**Weak:** heroes and named riders (Alexander, Prithviraj and others) and horse archers leave the marks but have no new pictures. A rider who must turn round a comrade in his last steps shows it: the lance comes up and down again. With very many horses only part of them throw up earth, because the number of flying bits is limited to 200 for the whole game.

## C. The great machines (`thrower` with the pictures of `stonethrower`, `mahashila`, `ram`, `rathamusala`)
Film: `docs/moments/machine.mp4` (today, new, new slowly: the two throwers, the wall breaker, the club chariot).

**The three moments.** *Before:* the throwing arm bends back as it is let go, the frame dips towards the men; the beam of the wall breaker is drawn all the way back; the clubs turn back a little. *Throw or blow:* the arm whips over after the stone has left; the beam runs further out than before; the frame pitches forward on its axles while the wheels stay where they are. *After:* arm, beam and clubs swing out and come to rest, the frame rocks twice, the crew shade their eyes, point after the stone and raise their arms before they go back to the winches (first picture of `wind`). The wall breaker and the club chariot had nothing after the blow; they have a `wind` of 4 pictures now (0.9 s and 0.75 s).

**The three places.** *Ground:* where a stone comes down in the open there is a dent with thrown-out earth, the grass is flat round it, sods and lumps fly up; a stone on the same spot again makes the same dent fresh. Two broken ruts behind every great machine, the siege gun too, no dust. The clubs tear the ground, the wall breaker's wheels bite as it strikes. *Men:* those close to the stone or the clubs sway away; nobody trembles, the old shaking of the ground at such a stone is off. *Light:* the dust of the impact stands in the sun for about two seconds; none in the wet. In water: spray, no dent.

A stone that meets a building is as before: that is the main account's.

**Files.** Changed: `js/charge.js` (`machine`, `impact`, `wide`; it wraps `bits.land`, whose own code is untouched), one line in `js/bits.js` `tread` (no second rut under the new one), `tools/blender/moment_pics.py`, `charge_marks.py` (ruts made again: pressed and broken, not cut), the four sheets, `manifest.json`, `charge.png`, `charge.json`. New in this branch: `tools/blender/siege*.py` (the models of these machines, taken from `claude/laptop-reports`; changed: `siege.py`, `siege_ram.py`, `siege_rathamusala.py`, `siege_mahashila.py`, `siege_stonethrower.py`), `tools/blender/moments/machine.js`.

**Numbers.**
| | before | after |
|---|---|---|
| 200 in one fight with machines: ms per picture, middle / 95 of 100, two runs each, in turns | 35.1 / 50.9, 34.8 / 50.5 | 34.5 / 50.8, 36.8 / 58.2 |
| sheets | | `ram` x1.15, `rathamusala` x1.16 (one file more), `mahashila` x0.84 (one file fewer: `mahashila_4.png` is gone), `stonethrower` x0.91; no side over 4052 |
| old pictures that were made again | | the blow or throw of all four, and the first picture of `wind` of the two throwers; all others are as they were |
| `balance.mjs standard ordinary`, seeds 1 and 2 | | the same |

One of the two runs after is slower in its slowest pictures (58 against 51), the other is not. The marks share the number of parts A and B: 260 at a time, for a moment up to 299 while the oldest fade. `bigsiege.mjs`, `greatsheets.cjs`, `saves.mjs`, `tallgrass.mjs`: all well.

**Not tested:** a phone or a computer with a graphics card; a whole siege by hand; a stone that falls into water; the machines in the running game in directions other than to the right (of the new pictures I looked at one to three directions of each).

**Weak:** the ruts are faint on dry grass. The dent lies partly under the men who stand on it. The siege gun leaves ruts but has no new pictures. The wall breaker's earth flies up mostly behind its own wheels and is easily missed.

# Part 14 (`docs/next-work-14.md`)

## D. Sword, spear and bow (`swordsman`, `spearman`, `archer`; also `guardsman`, `cholaguard`, `phalangite`, `mavala`, `khandait`, `longbowman`)
**The three moments.** *Before:* the weight sinks onto the back foot, the sword goes far back over the shoulder, the spear is pulled in, the bow bends with the elbow high. *Blow:* the whole body steps into it, the back leg straight; the arrow leaves and the string hand springs open. *After* (new row `wind`): the weapon swings out low, he catches himself behind his shield and comes back to his guard; the archer lowers the bow and looks after his arrow. The blow still lands 0.32 s after it begins. Only the 16 pictures of the two blows in each direction are changed and `wind` is added; standing, walking, guard, falling are the same to the pixel.

**The three places.** *Men:* he who is struck by hand or arrow gives way by 0.085 tile for 0.3 s and shows his `hurt` pictures if he is not busy; only the picture moves, on foot only, at most 60 at a time; no animal. *Light:* one blow in eleven (sword, one-handed spear) has a glint of 0.14 s on the blade, none on wet ground. *Ground:* after four blows in the same place (0.7 tile) the grass there is trodden, and goes deeper while they fight on; at most 48 places. No dust, no new blood. Arrows stay in the ground as before.

**Files.** New: `tools/blender/moves_line.py`, `tools/blender/moments/foot.js`. Changed: `js/charge.js`, `tools/blender/charge_marks.py`, `moment_pics.py`, `assets/sprites/charge.png` and `.json` (old marks the same), the nine sheets and their entries in `manifest.json`, `tools/tests/crowdfight.cjs` (new kind `foot`). Film: `docs/moments/foot.mp4`.

**Numbers.**
| | before | after |
|---|---|---|
| 200 on foot in one fight, six runs each in turns, ms per picture: middle | 30.2–34.5 (32) | 28.9–42.9 (33) |
| the same: 95 of 100 | 43.7–54.3 (45) | 40.8–62.6 (48) |
| sheets | | ×1.05 (`guardsman`, `khandait`) to ×1.19 (`archer`) |
| `balance.mjs standard ordinary`, seeds 1 and 2 | | the same to the last figure |

The new marks and movements themselves take about 0.4 ms per picture. The slowest pictures of our own code were longer in nearly every run (95 of 100: about 25 before, 30 ms after); why was not found. `saves`, `tallgrass`, `bigsiege`, `holes_saved`, `greatsheets`: all well.

**Not tested:** a real phone or a computer with a graphics card; a match played by hand; all eight directions in the running game (the film shows two, the pictures of `swordsman` and `spearman` were looked at in five).

**Weak:** `pattabaz` is unchanged: his shirt was coloured by hand after rendering, and the new pictures would not have matched. Javelin throwers, axemen, robbers and heroes on foot are unchanged. The trodden ground and the giving way are small and hard to see at ordinary size. The glint has one place per man, so with the second kind of blow it can lie beside the blade. In a dense line the men still cover one another.

## E. The heroes (all heroes and named riders on horse or elephant, 109 sheets)
*State of 31 December, 10:05 UTC: all are finished; the list is in `docs/moments/noflags.md`.*

**The three moments.** *Before (`lift`):* the horse gathers itself on its hind legs, the lance comes down or the sword is raised; the elephant lifts its trunk. *The charge (`rush`):* stretched gallop, lance level; the elephant strides out. *After (`wind`):* the horse stops with its head up, the rider raises the lance again and comes back to his seat; the elephant lowers its trunk. Riders with a bow (Samrat Prithviraj Chauhan; `babur`, `bangash`, `dilerkhan`, `muhammadshah`) do not charge: they have only `wind`, rise in the stirrups and look after the arrow.

**What stays.** Faces, dress, colours, glow (the big flags on poles go, by the owner's order 21: see part F); every old picture is the same to the pixel (compared for each hero with commit `9e783a92`). Chetak is not shown dying. The three places (subject, light, ground) are those of parts A and B; nothing new was added to `js/charge.js` for the heroes. No dust.

**Files.** The sheets and their entries in `manifest.json`; `tools/blender/moment_pics.py`, `moves_horse.py`, `moves_elephant.py`; scene `tools/blender/moments/heroes.js`; how to make the pictures: `docs/continue/tools/heroes/README.md`. Film: `docs/moments/heroes.mp4` (Maharana Pratap and Chhatrapati Shivaji Maharaj; Rani Naiki Devi and Rani Durgavati; Samrat Ashoka, Samrat Prithviraj Chauhan and Alexander; today, new, new slowly).

**Numbers.** Sheets ×0.99 to ×1.37. The limit of one third is passed by a little in 11: `hambirrao` ×1.35, `akbar` ×1.34, `bhamashah` ×1.35, `kelhana` ×1.36, `mangalesha` ×1.34, `shivsingh` ×1.36, `ugrasena` ×1.34, `sangascars` ×1.35, `ajja` ×1.35, `ibrahimlodi` ×1.37, `husainmirza` ×1.35. `balance.mjs standard ordinary`, seeds 1 and 2: the same matches in every figure of the game. `saves`, `tallgrass`, `bigsiege`, `holes_saved`: all well.

**Tested in Version 120:** a fight of 200 riders, all of them heroes of twenty kinds, takes as long as in Version 119 (one picture 80 against 82 ms in the middle, three rounds in turns, a machine without graphics card); `greatsheets` says the same as in Version 119, with its two old faults.

**Not tested yet:** a real phone; a match played by hand. In the running game seven heroes were looked at, in one direction; Alexander also in pictures in two directions.

**Weak.** So that the sheets do not grow more, heroes with a sword and heroes on elephants show some old pictures of walking and guard in place of new in-between ones: their beginning and end are less rich than those of the lancers. The elephants' heroes throw and shoot from a distance: the charge is short and ends before they reach the enemy. Heroes on foot, `tiredrider` and `scout` are unchanged. The models of eleven riders are only in the branch `claude/figures-1`; their pictures cannot be made again from this branch alone.

## F. No flag posts (order 21)

**State, 31 December, 04:25 UTC: finished.** All 26 sheets are in the game's folder without flag and post: 19 of boats, 7 of the chariot and the leaders. `docs/moments/noflags.jpg` shows each before and after in five directions, cut out of the packed files; each row was looked at (list in `docs/moments/noflags.md`). All 227 units of the game were looked through once more, in one direction: no other one carries a post.

The owner: "heroes doesnt need flag, scrap that! for all", "Also get rid of unnecessary FLAG posts on boats, and characters." Flag, pole and the flag's shadow are taken out of the Blender scripts, and the pictures are being made anew; count, order and size of the pictures stay, and so do the colours of the old sheets.

- Boats: `fisher`, `bachari`, `kosa`, `galbat`, `rivghurab` with their laden, damaged and lost sheets. The crew's turbans and clothes show whose boat it is; on `rivghurab` they show too little, so its awning, red before, now has the colour of the side.
- In the firing pictures of `kosa`, `bachari` and `galbat` the matchlock man now moves as the game's matchlock men do since Version 111; the boats had been drawn before that. The water that hides sunken parts (`boats.py`) is wider: a sail that sank past its edge had shown again.
- Chariot and leaders: `chariot`, `mansingh`, `alha`, `prithviraj`, `bhaddasala`, and `nilaraja` and `prince`, whose cars carried the same post. Narrow cloths on lances and royal umbrellas stay.
- `ghurab`, `cholaship`, `englishship` and `dutchship` are not units of the game. Their scripts have no flags any more; their lost sheets in `docs/handover/boats` still show them.
- `alha`: at the moment of the blow his elephant leans a little further, as the war elephant's movement does now.
- Put right on the way: `moment_pics.py` took .72 instead of the unit's own size for every unit that is not in `heroes.py` (found on the chariot before it was pushed). It had reached the game in two sheets only: the blow of `guardsman` and `cholaguard` was three hundredths too small. Both are packed again; riders, elephants and the heroes were measured and are right. With `WHOLE=1` it now also calms a grey or dark horse that lies in the sun, as `pixel_art.py` does; `prithviraj` was packed again for that.
- No longer used and taken away: `alha_5.png`, `chariot_3.png`, `prince_3.png`, `bhaddasala_3.png`, `nilaraja_3.png`. `index.html` still names them in its table of marks until `stamp.py` runs.
- To pack: boats with `KEEP=1 COARSE=2` (colours of the sheet in the game); the others with `WHOLE=1 python3 tools/blender/moment_pics.py <folder> pack <unit>`, which stops if an old picture would be left. `moment_pics.py whole <unit>` names the pictures to render.
