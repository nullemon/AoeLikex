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
