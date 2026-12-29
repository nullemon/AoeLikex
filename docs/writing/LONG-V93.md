# The third hour, and broken on purpose (points 10 and 11 of part 9)

28 December 2026, on a shared computer with 4 cores that had 8 to 20 jobs at once: times on the wall are two to four times too long. Compare them only with each other.

## The third hour, without a screen

`node --expose-gc tools/tests/third_hour.mjs`: land by the Ganges, last age, 32 buildings of all kinds a side at the start (about 100 later), soldiers of 31 kinds, about 120 to 150 people a side (the limit of 200 counts an elephant and a rider for more than one), two computers against each other. The war is kept alive: stores are filled again, fallen men replaced.

Before (the code as it was):

| minute | memory MB | a step, ms | 99 of 100 under | worst | saved, thousand letters | saving ms | opening ms | soldiers | things on the land | fallen | held up |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 18 | 5.34 | 22.5 | 196 | 776 | 66 | 3258 | 134 : 123 | 3742 | 78:67 | nobody |
| 40 | 19 | 6.88 | 18.4 | 107 | 823 | 49 | 3132 | 132 : 112 | 3733 | 179:159 | nobody |
| 60 | 20 | 7.84 | 21.0 | 123 | 843 | 33 | 2229 | 120 : 125 | 3653 | 256:231 | nobody |
| 80 | 20 | 9.17 | 23.3 | 147 | 868 | 41 | 3230 | 117 : 119 | 3583 | 2122:1825 | nobody |
| 100 | 20 | 9.44 | 23.6 | 104 | 901 | 44 | 2830 | 120 : 125 | 3527 | 4066:3412 | nobody |
| 120 | 20 | 9.98 | 25.9 | 106 | 903 | 75 | 4334 | 132 : 115 | 3451 | 5846:5110 | nobody |
| 140 | 20 | 8.94 | 22.6 | 118 | 886 | 44 | 4036 | 135 : 117 | 3377 | 7704:6787 | nobody |
| 160 | 20 | 7.74 | 18.1 | 95 | 894 | 30 | 2346 | 128 : 135 | 3303 | 9636:8414 | nobody |
| 180 | 20 | 9.84 | 25.3 | 122 | 881 | 87 | 3078 | 132 : 120 | 3211 | 11541:10030 | nobody |

After the first round of mending (faults 1 to 6). In brackets the time of the processor alone, which the load of the computer disturbs less:

| minute | memory MB | a step, ms | 99 of 100 under | worst | saved, thousand letters | saving ms | opening ms | soldiers | things on the land | fallen | held up |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 19 | 4.93 (2.26) | 23.6 | 339 | 771 | 75 | 2804 | 138 : 120 | 3743 | 81:63 | nobody |
| 40 | 19 | 5.14 (2.80) | 14.2 | 101 | 795 | 40 | 2212 | 139 : 123 | 3745 | 168:152 | nobody |
| 60 | 19 | 6.16 (3.58) | 17.6 | 100 | 831 | 30 | 2707 | 112 : 114 | 3627 | 237:239 | nobody |
| 80 | 20 | 8.02 (4.31) | 20.1 | 380 | 912 | 40 | 3261 | 133 : 123 | 3629 | 2178:1845 | nobody |
| 100 | 20 | 7.43 (4.38) | 18.5 | 121 | 899 | 23 | 1735 | 139 : 126 | 3581 | 4065:3459 | one javelin thrower |
| 120 | 20 | 7.82 (4.44) | 18.8 | 87 | 905 | 70 | 2566 | 132 : 112 | 3502 | 6149:4936 | one javelin thrower |
| 140 | 20 | 8.42 (4.23) | 21.0 | 147 | 893 | 63 | 3076 | 124 : 121 | 3418 | 8090:6534 | one javelin thrower |
| 160 | 20 | 7.24 (4.14) | 17.8 | 83 | 880 | 40 | 2581 | 115 : 119 | 3336 | 9892:8253 | nobody |
| 180 | 20 | 6.51 (3.84) | 15.3 | 65 | 908 | 73 | 2720 | 119 : 130 | 3273 | 11891:9809 | nobody |

The two runs differ by the load of the computer more than by the changes: nothing was done to make a step faster, and nothing made it dearer.

- **Memory** 18 to 20 MB from the first half hour to the end. **Lists**: nothing grows without end. The land has fewer things at the end than at the start (3781, then about 3300: trees are felled).
- **Saving** 23 to 87 ms, **opening** 1.7 to 4.3 s on the busy computer (1.3 s of the processor). Nearly all of the opening is the laying out of the land, the same as for a new match; the curtain is down meanwhile. A save grows from 630 to about 900 thousand letters (more soldiers on the way, and the trodden grass: up to 200 thousand) and stays there.
- **A step** gets dearer when the armies stay in battle (from minute 60), and no more after that: 4.4 ms of the processor at minutes 80 to 120, 3.8 at the end.
- **Stuck** people: none in the first run. In the second one javelin thrower stood in a wood for at least 16 minutes: fault 7, mended. **Idle villagers**: none at any of the looks; between them six at once at the most, for a moment.
- **A computer that stops**: no. For an hour each attacks about every two minutes; from then on both stay in one last attack that is fed with new men and does not end (by design in `js/ai.js`). See "Seen, not touched".

## The third hour in the browser

A saved game of minute 60 opened in the page, 45 minutes more of the war at the greatest speed with 170 men a side, the view going round, sound on (`HOUR=<file> node tools/tests/broken_play.cjs hour`).

| | before: minute 60 | minute 106 | after: minute 60 | minute 106 |
|---|---|---|---|---|
| memory of the page | 26 MB | 29 MB | 25 MB | 29 MB |
| pictures (sheets / houses / men) | 381 / 19 / 27 MB | 210 / 14 / 45 MB | 381 / 19 / 28 MB | 221 / 14 / 55 MB |
| sound held (at most 116) | 60 MB | 76 MB | 62 MB | 86 MB |
| parts of the page, listeners | 2841, 688 | 3640, 691 | 2892, 688 | 4003, 695 |
| one picture, middle value | 252 ms | 128 ms | 167 ms | 48 ms |
| errors | 5 (fault 3) | | none | |

The computer has no graphics card and was overloaded: the time for a picture says only that it does not get longer. A real computer was not measured.

## Broken on purpose

| What was done | Test | Result |
|---|---|---|
| 900 keys quickly, with Shift, Ctrl, Alt | `broken_play.cjs keys` | goes on |
| 700 clicks, drags, wheel turns everywhere, at the corners of the land, off the window | `clicks` | goes on |
| Window from 1 by 1 to 3000 wide, 49 changes, in pause and in play | `sizes` | goes on, picture fills the window |
| Any button of the first screen and of the menu, 380 presses | `menus` | goes on |
| "Start again" six times at once; a battle begun twice while keys are pressed; keys on the last page | `hasty` | goes on |
| Twenty battles and matches one after another on the same page | `twenty` | page memory 33 to 38 MB, 1 timer, 662 listeners: nothing stays behind. Nine more with sound: 2 to 5 loops, 40 to 50 MB, no more at the end |
| Orders without sense, three a second: 8 minutes in each of 8 open matches, 1 to 9 minutes in about 48 battles; saved and opened every 50 seconds | `wild.mjs` (`BATTLE=<name>`) | faults 1, 2 and 6, see below |
| Saved and opened in every moment | `broken.mjs` | goes on (extended by `pocket` and `stopped`) |
| Old saved games: 5 older versions of the game (26 to 28 December), open matches and four battles from each | by hand, and `older.mjs` | all open matches open. Battles whose field has been laid out anew since are refused politely, as meant (all four of 26 and of the morning of 27 December); later ones open |
| Cut short, empty, of an unknown kind, of a later version; each newer part of a save left out in turn | `older.mjs` | refused, or opened, as it should be |

## Faults mended

1. **Running soldiers in formation sent into a small clearing** with fewer places than men: the order stopped with an error and only some of them went. The rest now press up to the place (`js/orders.js`; test `broken.mjs pocket`). Two more spots in the same file that could fail for the same reason are safe too.
2. **A villager told to stop where a wall or house has just been marked out stayed inside the stone.** Soldiers stepped out, villagers did not. Now both do (`js/game.js`; test `broken.mjs stopped`).
3. **Rain on a wall or broken house whose picture is not there yet** stopped the drawing of the whole picture with an error, in every frame until it came (`js/weather.js`; the same guard in `js/render.js`, `js/behind.js`, `js/glow.js`. A wall, a broken house or a ruin: whatever has no film of rain of its own; test `broken_play.cjs late`).
4. **What is remembered of who cried out grew with everybody who fell**: 2787 entries after 45 minutes of war, now 111 after 15. The dead are forgotten (`js/cries.js`; test `voices.mjs`).
5. **A late cry of the match before could be heard in the next one**; marks on the small map, dust and fires of the old match were taken along too (`js/cries.js`, `js/render.js` fit; test `voices.mjs` for the cries).
6. Puri: a man of the enemy without a post would have stopped the battle with an error. Only the test could put one there; made safe like the lines beside it (`js/missions/pulakeshin_puri.js`).
7. **A man could slip between two trees or houses that touch only with their corners**, pushed by the crowd or by his own step, and then stood in a spot with no way out. He stays outside now (`js/game.js` separate; test `broken.mjs corner`). Whoever stands in such a spot in an older saved game stays there.

The battles run as before: 69 battles for 75 seconds each and three open matches of two computers for five minutes each end with exactly the same people, places and health as with the old code.

## Seen, not touched

- `js/ai.js`: after an hour two equal computers stay in one endless last attack that meets in the middle. By minute 160 about 9600 and 8400 men had fallen, and neither side had fewer buildings than at minute 60. The test keeps both sides supplied, which helps to keep it even; a real match was not measured this long. For the balance session.
- The slowest single steps take 95 to 200 ms on the busy computer, 99 of 100 stay under 26 ms.
- Sheets of figures hold up to 380 MB in a great war of 31 kinds of soldiers and go back by themselves (45 seconds after nobody of the kind was seen). Not a leak, but much for a weak computer.

## Tests

`broken` (with the new parts `pocket`, `stopped`, `corner`), `voices`, `older`, `saves`, `texts`, `orders`, `campaign`, `people`, `healing`, `builder`, `stuck`, `fence`, `walls`, `rally`, `yards`, `tallgrass`: all well. After the last change also 100 minutes of the war (nobody held up), 55 minutes of orders without sense in two open matches, and `keys menus late twenty` (6 rounds) on the page: all well. Puri played to its end by the practice player goes exactly as with the old code (before fault 7 was mended).

## Not done

- No match of three hours in real time by hand, and no measurement on a computer with a graphics card.
