# The sounds of the game: what is heard, how strong, how many takes, what was missing

31 December 2026. Measured, not heard: nobody who made this can hear. The owner judges by ear with `docs/moments/sound-before-after.mp4` (7 minutes: 38 sounds, each before and after through the game's own desk, each pair at the same volume; at the end the same twelve seconds of work and the same twenty seconds of a battle of 150 men).

**The new set is the normal one since the evening of 31 December.** The owner heard the great gun, the falling house, the horses, the victory and the battle of 150 men, old and new: "new is better". The old set is still there: `?sound=old`, or for everybody `USUAL = 'old'` in `js/weight.js`.

## The table
First: heard in the first 25 seconds of a match with people at work. Battle: asked for / really heard in 22 seconds of a battle of 150 (a dash means that the sound did not exist before; its numbers come from a run with the new set). Level: dB in the mix (js/audio.js, js/weight.js). Onset: milliseconds until the blow is at its loudest. Low / body: share under 150 Hz / from 150 to 500 Hz in dB of the whole; a telephone gives only the second. Tail: seconds until it has faded by 30 dB. Differ: how far two takes lie apart in colour, dB.

| Sound | First | Battle | Level old | new | Takes old | new | Onset old | new | Low / body old | new | Tail old | new | Differ old | new | What was missing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tread` | 0 | 350 / 77 | - | -29.5 | 0 | 5 | - | 47 | - / - | -2 / -6 | - | 0.4 | - | 2.5 | NEW: an elephant had no feet |
| `chop` | 46 | 54 / 51 | -29 | -28 | 3 | 6 | 27 | 13 | -6 / -5 | -6 / -3 | 0.3 | 0.2 | 2.3 | 3.0 | the blow came late (27 ms) |
| `arrowhit` | 0 | 154 / 66 | -26 | -26 | 3 | 5 | 30 | 13 | -4 / -3 | -4 / -3 | 0.1 | 0.2 | 2.0 | 2.8 | the blow came late |
| `shoot` | 0 | 158 / 55 | -27 | -27 | 3 | 6 | 14 | 11 | -10 / -5 | -6 / -3 | 0.2 | 0.2 | 4.1 | 3.0 | takes alike; a row of bows was only many single ones |
| `pluck` | 37 | 38 / 34 | -39 | -39 | 3 | 5 | 67 | 28 | -22 / -17 | -19 / -7 | 0.2 | 0.3 | 1.3 | 1.9 |  |
| `cut` | 0 | 69 / 46 | -24 | -24 | 3 | 5 | 84 | 50 | -10 / -7 | -5 / -6 | 0.3 | 0.3 | 2.8 | 3.2 | the blow came late (84 ms) |
| `stab` | 0 | 61 / 46 | -25 | -24 | 3 | 5 | 32 | 7 | -2 / -7 | -4 / -4 | 0.2 | 0.3 | 1.7 | 2.4 | takes alike |
| `pick` | 28 | 26 / 26 | -31 | -31 | 3 | 6 | 5 | 10 | -20 / -12 | -7 / -3 | 0.4 | 0.4 | 3.0 | 3.4 | no body |
| `ballhit` | 0 | 61 / 34 | -26 | -26 | 0 | 5 | - | 14 | - / - | -5 / -3 | - | 0.3 | - | 3.2 | made in code, never recorded |
| `arrowground` | 0 | 56 / 26 | -35 | -35 | 3 | 5 | 6 | 4 | -7 / -7 | -4 / -5 | 0.2 | 0.2 | 2.4 | 2.8 |  |
| `matchlock` | 0 | 35 / 23 | -17 | -17 | 3 | 5 | 21 | 8 | -7 / -5 | -6 / -5 | 1.1 | 0.8 | 1.2 | 1.7 | no push, no echo |
| `tusk` | 0 | 29 / 17 | -20 | -19 | 3 | 4 | 43 | 7 | -3 / -5 | -6 / -2 | 0.3 | 0.4 | 1.9 | 2.3 |  |
| `gallop` | 0 | 24 / 14 | - | -32 | 0 | 5 | - | 693 | - / - | -2 / -5 | - | 1.4 | - | 2.3 | NEW: horses ran in silence |
| `ballearth` | 0 | 17 / 13 | -21 | -21 | 3 | 4 | 7 | 13 | -1 / -7 | -3 / -6 | 0.8 | 1.1 | 1.4 | 1.9 |  |
| `cannon` | 0 | 17 / 12 | -12.5 | -11.5 | 3 | 4 | 36 | 65 | -5 / -4 | -3 / -5 | 2.4 | 2.7 | 1.4 | 2.2 | held 3 dB below its level by the peak of its file; no deep push |
| `charge` | 0 | 21 / 11 | -25 | -25 | 3 | 4 | 395 | 816 | -4 / -5 | -2 / -6 | 1.9 | 1.7 | 1.1 | 1.9 | the only hooves of the game |
| `volley` | 0 | 0 / 12 | - | -20 | 0 | 4 | - | 58 | - / - | -6 / -4 | - | 0.7 | - | 2.5 | NEW: four bows or more in the same breath |
| `march` | 0 | 11 / 10 | - | -40 | 0 | 4 | - | 958 | - / - | -3 / -4 | - | 1.1 | - | 1.9 | NEW: men walked in silence |
| `bringfood` | 2 | 4 / 4 | - | -34 | 0 | 4 | - | 15 | - / - | -5 / -7 | - | 0.4 | - | 2.5 | NEW |
| `bringwood` | 3 | 3 / 3 | - | -33 | 0 | 4 | - | 132 | - / - | -6 / -2 | - | 0.4 | - | 2.3 | NEW: nothing told that something came home |
| `bringstone` | 0 | 3 / 3 | - | -33 | 0 | 4 | - | 123 | - / - | -5 / -4 | - | 0.3 | - | 3.7 | NEW |
| `shield` | 0 | 2 / 2 | -22.5 | -22.5 | 3 | 5 | 6 | 8 | -6 / -4 | -5 / -3 | 0.2 | 0.3 | 2.7 | 2.8 | short |
| `treefall` | 0 | 2 / 2 | -20 | -20 | 3 | 3 | 751 | 1276 | -8 / -4 | -4 / -6 | 2.1 | 1.9 | 2.3 | 2.8 | it did not land |
| `elephantfall` | 0 | 1 / 1 | -16 | -14.5 | 3 | 3 | 390 | 404 | -3 / -4 | -3 / -5 | 1.6 | 1.8 | 3.6 | 4.1 |  |
| `horsefall` | 0 | 4 / 1 | -21 | -21 | 3 | 3 | 505 | 174 | -3 / -4 | -6 / -3 | 0.6 | 1.0 | 2.6 | 3.3 |  |
| `sword` | 0 | 1 / 1 | -20.5 | -20.5 | 3 | 6 | 11 | 7 | -26 / -17 | -13 / -7 | 0.4 | 0.5 | 3.5 | 4.2 | no body under the steel; the takes were near copies |
| `ageup` | 0 | 0 / 0 | - | -18 | 0 | 2 | - | 905 | - / - | -2 / -4 | - | 3.5 | - | 2.1 | NEW: great drums under the tune of the new age |
| `arrowshield` | 0 | 2 / 0 | -26.5 | -26.5 | 3 | 5 | 9 | 14 | -9 / -7 | -7 / -2 | 0.1 | 0.2 | 2.9 | 3.5 | short |
| `arrowwall` | 0 | 0 / 0 | -28 | -28 | 3 | 5 | 9 | 6 | -19 / -17 | -16 / -5 | 0.3 | 0.4 | 2.6 | 3.4 | no body |
| `ballstone` | 0 | 0 / 0 | -17 | -16 | 3 | 4 | 4 | 13 | -4 / -5 | -3 / -6 | 1.2 | 1.5 | 1.5 | 2.0 |  |
| `bringiron` | 0 | 0 / 0 | - | -34 | 0 | 4 | - | 137 | - / - | -7 / -7 | - | 0.3 | - | 4.7 | NEW |
| `built` | 0 | 0 / 0 | -21 | -20 | 3 | 4 | 705 | 392 | -2 / -6 | -4 / -5 | 0.3 | 0.9 | 0.2 | 2.3 | no reward: three takes the same |
| `collapse` | 0 | 0 / 0 | -15 | -13.5 | 3 | 4 | 280 | 313 | -8 / -4 | -3 / -6 | 2.1 | 2.7 | 1.1 | 2.3 | hardly anything under 150 Hz: a house without weight |
| `gunfall` | 0 | 0 / 0 | -18 | -18 | 3 | 3 | 82 | 73 | -4 / -4 | -3 / -5 | 1.1 | 1.3 | 1.5 | 2.3 |  |
| `hammer` | 0 | 0 / 0 | -31 | -31 | 3 | 5 | 5 | 12 | -11 / -5 | -6 / -3 | 0.2 | 0.2 | 1.9 | 2.8 |  |
| `hoe` | 0 | 0 / 0 | -36 | -36 | 3 | 5 | 4 | 4 | -10 / -6 | -5 / -5 | 0.5 | 0.5 | 1.8 | 2.6 |  |
| `pickiron` | 0 | 0 / 0 | -30.5 | -30.5 | 3 | 4 | 5 | 10 | -28 / -16 | -7 / -6 | 0.3 | 0.3 | 3.7 | 5.3 | only a ring |
| `place` | 0 | 0 / 0 | -28 | -25 | 0 | 4 | - | 11 | - / - | -4 / -3 | - | 0.3 | - | 3.0 | was a hammer blow |
| `ram` | 0 | 0 / 0 | -20 | -18.5 | 3 | 4 | 82 | 44 | -3 / -4 | -3 / -4 | 0.4 | 0.7 | 1.8 | 2.4 |  |
| `sabre` | 0 | 0 / 0 | -21.5 | -21.5 | 3 | 5 | 32 | 96 | -34 / -8 | -10 / -8 | 0.3 | 0.4 | 5.7 | 3.0 |  |
| `spear` | 0 | 1 / 0 | -23 | -23 | 3 | 5 | 35 | 5 | -25 / -16 | -7 / -4 | 0.1 | 0.2 | 3.6 | 3.9 | no body |
| `triumph` | 0 | 0 / 0 | - | -17 | 0 | 2 | - | 2317 | - / - | -2 / -5 | - | 2.0 | - | 1.1 | NEW: drums under the tune of victory |
| `wounded` | 0 | 0 / 0 | - | -19 | 0 | 2 | - | 384 | - / - | -2 / -6 | - | 1.7 | - | 1.8 | NEW: a hero fell with the click of a mistake |
| `gate_open` | 0 | 0 / 0 | -29 | -27.5 | 3 | 4 | 534 | 159 | -6 / -5 | -7 / -3 | 0.3 | 1.1 | 3.2 | 3.5 | a creak without a gate; now bolt, hinge and heavy wood |
| `gate_close` | 0 | 0 / 0 | -27 | -25.5 | 3 | 4 | 370 | 712 | -3 / -4 | -3 / -4 | 0.3 | 0.6 | 5.8 | 3.5 | it did not fall shut |
| `ramming` | 0 | 6 / 6 | -26 | -26 | 3 | 4 | 13 | 10 | -2 / -5 | -5 / -3 | 0.3 | 0.3 | 2.9 | 2.6 | takes alike |
| `ramrod` | 0 | 23 / 11 | -32 | -32 | 3 | 4 | 672 | 610 | -25 / -16 | -18 / -11 | 0.1 | 0.2 | 4.6 | 6.9 | no end to the push |
| `ricochet` | 0 | 0 / 0 | -28 | -28 | 3 | 4 | 35 | 3 | -39 / -31 | -20 / -6 | 0.6 | 0.6 | 4.1 | 4.7 | no stone under the whine |
| `coins` | 0 | 0 / 0 | -28 | -28 | 3 | 5 | 298 | 368 | -33 / -22 | -28 / -14 | 0.4 | 0.4 | 4.6 | 3.3 | only a ring in the air; now on wood |
| `trained` | 0 | 0 / 0 | -25 | -25 | 3 | 3 | 639 | 20 | -3 / -4 | -5 / -2 | 0.7 | 0.8 | 4.7 | 2.0 | nearly all under 150 Hz: a phone gave almost nothing of it |
| `creak` | 1 | 1 / 1 | -32 | -32 | 2 | 4 | 1259 | 1667 | -6 / -4 | -8 / -4 | 0.6 | 0.3 | 2.0 | 3.0 | two takes |
| `clothfall` | 0 | 0 / 0 | -18 | -18 | 0 | 3 | - | 312 | - / - | -6 / -5 | - | 1.0 | - | 2.9 | made in code, never recorded |
| `horse_neigh` | 0 | 0 / 0 | -25 | -25 | 1 | 4 | 272 | 416 | -38 / -19 | -33 / -18 | 1.7 | 1.6 | 0.0 | 3.9 | a single take: every horse the same |
| `elephant_trumpet` | 0 | 2 / 2 | -22 | -22 | 3 | 5 | 406 | 526 | -30 / -7 | -25 / -7 | 1.0 | 1.4 | 3.5 | 2.3 | three takes |

Left as they are: `bark`, `buffalo`, `bulbul`, `click`, `cock`, `cow`, `crow`, `deer`, `dove`, `elephant_rumble`, `error`, `frog`, `goat`, `hen`, `horse_snort`, `koel`, `langur`, `parakeet`, `peacock`, `sheep`. Locked by the owner and not touched: storyteller and all voices, the conch (`alarm`), the signature tune, rain, thunder, gurgling.

## What the desk does now (`js/weight.js`)
- **Few near blows and a bed.** At most seven blows at once; a stronger, nearer one takes the place of the weakest. Those that find no room swell a dull murmur of iron, wood and hooves (`battle`).
- **Great things have a way of their own** past the press of the blows, and the blows step back for a quarter of a second while they strike.
- **Far is far:** duller, wider, softer, and a great blow comes a little later.
- **Signals:** conch, hero wounded, new age and victory make everything else step back for one to two and a half seconds.
- **Never the same twice:** the last half of the takes stay out; pitch and loudness differ a little each time.
- **Victory:** drums under the tune, but never after a victory that nobody cheers (`quiet` in the battle, like Kalinga).
- **Feet:** elephants by their steps, horses and marching men by how many are in view, softer the farther the view stands, and nothing of what is out of view. A long ride does not tire the ear: after five seconds hooves and feet begin to sink, to a third after 25 seconds and to about a quarter after 35, and come half as often. A fight or a few seconds of rest bring them back.
- **A battery:** the first great gun in full, those that follow within some seconds a step back each. At most three are heard at once.
- **Music** goes forward with the fight and back when blows are few, steps aside for the greatest blows, and after a battle there are about ten seconds of silence before the calm tune.

## Measured
| | Before | After |
|---|---|---|
| The conch in a battle stands out of all else by | 4 and 7 dB | 8 and 14 dB |
| A great gun in the battle, its strongest moment | -22 dB | -19 dB |
| Ten great guns within 0.3 s: strongest moment / peak | -20.5 / -8 dB | -17 / -4 dB: nothing clips |
| Twenty great guns in 6 s: strongest moment | -21 dB | -17 dB (-15 before the battery gave way) |
| Start of a match until all first sounds are there (here, two runs) | 2.0 s + 3.2 s | 2.1 s + 3.3 s |
| Strongest tenth of the battle (95 of 100) | -22.2 dB | -19.6 dB |
| Highest peak in the battle / with 40 sounds within 0.16 s | -6.6 / -6.3 dB | -2.2 / -2.1 dB: nothing clips |
| Unpacked sound at most, computer (limit 120 MB) | 110 MB | 113 MB |
| Unpacked sound at most, telephone (limit 70 MB) | 72 MB counted, 70 in the browser | 68 MB counted, 71 in the browser |
| Ten minutes of a match with several battles (new set) | | no error, 77 MB at most |

`node tools/tests/sound.cjs` and `sound.cjs old`: all well. With `phone` the memory line is over its limit by 1 to 2 MB with either set on the machine used here. A telephone gets three takes of the short sounds and one of the long ones.

## Open, for the ear
- A single great gun lifts itself 7.5 dB out of the battle, before 10.5: it is louder, but the battle round it is fuller. If it is still too tame, lower `BEDS2.battle` and the feet first.
- Not measured at all: whether it is pleasant. Not yet heard by the owner, and doubtful: `built` (plucked strings), `wounded` (a string that sinks), `tread`, `trained`, the gates.

Made by `tools/sound/forge.py` (files and `js/takes2.js`), measured by `tools/sound/ledger.py`, sheet by `tools/sound/sheet/sheet.py`.
