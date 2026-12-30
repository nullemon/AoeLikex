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
