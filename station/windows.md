# The Windows program on the owner's laptop (29 December 2026, about 02:40 to 02:55)

Version 92 (c060f46), built with `npm ci --ignore-scripts` and `node build.mjs`; the checksum of Electron 45.8.2 was right. 1056 MB in all: game 732, Electron 325.
Windows 11, screen 2560 x 1600 at 175 %, RTX 4060 Laptop and Intel Arc. Sound was muted by a switch from outside. Keys were real Windows key presses; buttons were pressed by script. No error in any run.

| Step of TEST-ON-WINDOWS.md | Result |
|---|---|
| 1 start | good: full screen; black for about a third of a second after the window appears, then the film; no white flash (brightness of the screen taken every 25 ms) |
| 2 icon | not looked at in the folder or task bar |
| 3 F11, Alt+Enter, remembered window | good |
| 4 Ctrl+R, Ctrl+W, F5, F12, Ctrl +, Ctrl+P, Ctrl+wheel, mouse "back", Alt+Left | good: nothing happens |
| 5 battle, strong card | the picture is drawn by the RTX 4060. Fresh match, 20 s: 139 pictures a second, slowest 1 % 18 ms. Old match of 45 minutes in the rain (225 buildings, 144 people), 10 s each: 51 a second standing over the town (slowest 1 % 42 ms, longest 55), 101 while moving over the land (33 ms, longest 90). One run each. Ten minutes of play: not done |
| 6 Alt+Tab | good: game and sound stop while away (10 s) and go on after it |
| 7 Alt+F4 in a battle | good: asks, *Back* and *Quit* do what they say |
| 8 open again | good: no film, *Continue* brings the battle and the volumes back; battle to be seen about 4.5 s after the press |
| 9 only one copy | good: the second ends after 0.2 s. Whether the first comes to the front was not checked |
| 10 new build keeps the save | good (same version built again). Second screen: none here |
| killed 11 s after a save | good: the save is there |
| internet | no connection to another computer at one look during a battle |

Not tested: how it sounds, ten minutes of play, the icon by eye, a second screen, Steam.

For the first account: `build.mjs` said "version marks are old". Here `stamp.py --check` names css/game.css, css/mapmaker.css and index.html; my copy has Windows line ends (autocrlf), so that may be the only reason. Not looked into. The program still calls itself 0.88.0 in `package.json`.

## Version 94 (8082bc0), 29 December, about 09:30

Built again: 1089 MB (game 764). Repeated, all good and without errors: battle, Alt+F4 with *Back* and *Quit*, *Continue* with the volumes, the save after a kill, Alt+Tab. Version 93 in between: only the start; the new intro ran through to the menu (3 of 867 pictures dropped).
A save of 45 minutes made with an older version (about Version 87) opens in Version 94, with the cloths on its buildings.
Pictures a second, one run each, while other threads used the card for 25 to 35 %: new match 146 (slowest 1 % 13 ms, longest 26); the 45-minute town in the rain 69 standing (31 ms, longest 42) and 93 moving (30 ms, longest 54).
Not repeated: window and browser keys, second copy. Not tried: the great machines in a battle, sound by ear, ten minutes of play.

## Version 95 (ab4cacc), 29 December, 10:43 to 11:00

Built by "Teaser shots recording" (as were all builds above; "City market" need not do it). 1089 MB: game 764, Electron 325. The program now calls itself 0.95.0.
Good, without errors: start without a white flash, F11 and Alt+Enter, remembered window, nine browser keys and mouse gestures do nothing, a second copy ends at once, Quit in the menu, battle, Alt+F4 with *Back* and *Quit*, *Continue* with the volumes, the save after a kill, Alt+Tab, the 45-minute save of about Version 87 opens. No connection to another computer at one look.
At this start it was black for about 0.8 s after the window appeared (Version 92: a third of a second); one start each.

Speed, the 45-minute town in the rain, Versions 95 and 94 in turn, three times each, pictures a second:

| | standing | moving over the land |
|---|---|---|
| Version 95 | 42.7, 44.0, 44.8 | 55.7, 61.6, 58.2 |
| Version 94 | 41.4, 42.3, 42.7 | 58.1, 58.2, 59.9 |

So 95 is not slower than 94. Both are slower than the single run of 94 at 09:30 (69 and 93); other tests were running on the laptop (about 5 processors of node, a browser), which is probably the reason, not proved. New match with 95: 102 a second, one run.
Not tested: the great machines in a battle, sound by ear, ten minutes of play, the icon by eye, a second screen, Steam.

## Version 96 (0e48e7c), 29 December, about 12:55

Built by "Teaser shots recording". 1089 MB. The same automatic tests as for Version 95, all good, no errors (the brightness at the start was measured again but not looked at). `build.mjs` no longer says that the version marks are old. The program still calls itself 0.95.0 (`package.json`).
Pictures a second, one run each, with other tests running on the laptop: new match 111; the 45-minute town in the rain 64 standing (slowest 1 % 33 ms, longest 52), 79 moving (30 ms, longest 59).
Not tested: as for Version 95.

## Version 97 (f8b589b), 29 December, about 15:05

Built by "Teaser shots recording". 1089 MB; the program calls itself 0.97.0. The same automatic tests as for Version 95, all good, no errors, no white flash; black for about 0.6 s after the window appeared.
Pictures a second, one run each, with other tests running on the laptop: new match 116; the 45-minute town in the rain 63 standing (slowest 1 % 37 ms, longest 48), 78 moving (28 ms, longest 59).
Not tested: as for Version 95.

## Version 98 (db2a3f9), 29 December, about 16:40

Built by "Teaser shots recording". 1090 MB; `package.json` still says 0.97.0. The same automatic tests as for Version 95, all good, no errors, no white flash.
Pictures a second, one run each, nobody else on the graphics card: new match 181; the 45-minute town in the rain 92 standing (slowest 1 % 23 ms, longest 39), 127 moving (24 ms, longest 48). The mouse lay at the upper edge of the screen, so the view also scrolled by itself: "standing" and the places seen are not quite those of the runs before.
Not tested: as for Version 95.

## Version 101 (2c32a27), 29 December, about 22:20

Built by "Teaser shots recording". 1091 MB: game 767, Electron 325. It calls itself 0.101.0; that was set only in my copy, `package.json` on the branch still says 0.97.0. `build.mjs` says again that the version marks are old (see Version 92, may be only the Windows line ends).
**The owner has played Version 98: "Game works fine, but some issues which I pointed out in main thread".**
The tests ran on a second copy with a save folder of its own, for the owner's games now lie in `%APPDATA%\Age of India`; that folder was compared before and after and is unchanged. The same automatic tests as for Version 95: all good, no errors, no white flash. A copy of the owner's saved game from an older version opens in 101.

Speed, the 45-minute town in the rain, Versions 98 and 101 in turn, nothing else running, pictures a second:

| | standing | moving over the land |
|---|---|---|
| Version 98 | 42, 50 | 69, 71 |
| Version 101 | 47, 67 (and 37 shortly before) | 64, 91 (56) |

So 101 is not slower than 98. The laptop itself swings a lot, even when it is quiet (98 had 92 and 127 at 16:40); why was not found. New match with 101: 125, one run.
Not tested: as for Version 95.

## Version 102 (848361b), 29 December, about 23:00

Built by "Teaser shots recording". 1093 MB: game 769. It calls itself 0.102.0 (set only in my copy; `package.json` on the branch still says 0.97.0). The same automatic tests as for Version 101, on a copy with its own save folder: all good, no errors, no white flash. A copy of the owner's saved game (Palkhed, 13:00) opens; the owner's folder is unchanged. The new symbols of the top bar are there; not every button was looked at.
Pictures a second, one run each: new match 113; the 45-minute town in the rain 66 standing (slowest 1 % 29 ms, longest 43), 54 moving (47 ms, longest 72). Within the swings of this laptop seen before (Version 101: 37 to 67 and 56 to 91).
The note "version marks are old" of `build.mjs`: with the files exactly as they are on the branch, `stamp.py --check` has nothing to say. It comes only from the Windows line ends in my copy.

## Version 103 (df03a8d), 29 December, about 23:50

Built by "Teaser shots recording". 1095 MB: game 770. It calls itself 0.103.0 (set only in my copy). The same automatic tests as for Version 101, on a copy with its own save folder: all good, no errors, no white flash. A copy of the owner's saved game (Palkhed, 13:00) opens; the owner's folder is unchanged. The new faces are in the rows at the lower left; not every face was looked at.
Pictures a second, one run each, nothing else running: new match 147; the 45-minute town in the rain 70 standing (slowest 1 % 33 ms, longest 49), 94 moving (29 ms, longest 63).
Not tested: as for Version 95.

## Version 104 (c1a9365), 30 December, about 01:25

Built by "Teaser shots recording". 1059 MB: game 734 (the old credits film is gone). It calls itself 0.104.0 (set only in my copy; `package.json` on the branch still says 0.97.0). The same automatic tests as for Version 101, on a copy with its own save folder: all good, no errors, no white flash. A copy of the owner's saved game (Palkhed, 13:00) opens, now without the line "Their next attack in"; the owner's folder is unchanged. "Kang Way Games" stands on the start screen, the credits button is gone.
Pictures a second, one run each, nothing else running: new match 149; the 45-minute town in the rain 82 standing (slowest 1 % 26 ms, longest 68), 118 moving (23 ms, longest 47).
Not tested: the enemy's village, Accessibility, the key `,`; and as for Version 95.

**Built again at 02:00 with the new opening film (85e9faa).** The film runs through to the menu (1 picture dropped of the 880 shown by 36.5 s), no errors, without sound. "A Game by Kang Way" comes in at about 36.5 s, stands clearly from about 37 s and goes with the picture at about 38.5 s: about one and a half to two seconds to read. The other tests were not repeated.

## Version 105 (fd84fa6), 30 December, about 02:10

Built by "Teaser shots recording". 1060 MB: game 735. It calls itself 0.105.0 (set only in my copy). The same automatic tests as for Version 101, on a copy with its own save folder: all good, no errors, no white flash. A copy of the owner's saved game (Palkhed, 13:00) opens; the owner's folder is unchanged.
Pictures a second, one run each, nothing else running: new match 163; the 45-minute town in the rain 72 standing (slowest 1 % 27 ms, longest 54), 117 moving (25 ms, longest 45).
Not tested: whether a war now takes about an hour; and as for Version 104.

## Version 106 (eaa2f07), 30 December, about 02:45

Built by "Teaser shots recording". 1060 MB. It calls itself 0.106.0 (set only in my copy). The same automatic tests as for Version 101, on a copy with its own save folder: all good, no errors, no white flash. A copy of the owner's saved game (Palkhed, 13:00) opens, its grass is fresher; the owner's folder is unchanged.
Pictures a second, one run each, nothing else running: new match 147; the 45-minute town in the rain 76 standing (slowest 1 % 32 ms, longest 42), 116 moving (28 ms, longest 46).
Not looked at: the new water (no river or sea in my pictures); and as for Version 105.

**Built again at 04:20 with the new recipe (e374239).** `SOURCES.txt` lies beside the program; the version 0.106.0 now comes from the branch itself. The same automatic tests: all good, no errors. Pictures a second: new match 144; town in the rain 88 standing, 129 moving. The owner's folder is unchanged.

## Version 107 (efe5c7e), 30 December, about 04:50

Built by "Teaser shots recording". 1060 MB. It calls itself 0.107.0 (set only in my copy; the branch says 0.106.0). The same automatic tests as for Version 101, on a copy with its own save folder: all good, no errors, no white flash. A copy of the owner's saved game (Palkhed, 13:00) opens, the land in view is bright; the owner's folder is unchanged.
Pictures a second, one run each, nothing else running: new match 177; the 45-minute town in the rain 71 standing (slowest 1 % 30 ms, longest 53), 110 moving (27 ms, longest 55).
Not looked at: known land out of sight (the lighter veil), gathering clouds, the new water; and as for Version 105.

## Version 110 (8663d32f), 31 December, about 00:30

Built by the laptop account from exactly this commit. 1079 MB: game 754, Electron 325. It calls itself 0.110.0 (set only in my copy; `package.json` on the branch says 0.108.0). The program is now `LegendsOfIndia.exe`, in `dist\LegendsOfIndia-win`; the old `AgeOfIndia-win` (107) still lies beside it. `build.mjs` says "version marks are old"; not looked into (`stamp.py --check` was not run by hand).

**This time everything ran hidden.** In the test copy only, two lines of `main.js` were changed: the window is fully transparent and never takes the focus, and the test keys go in through the program itself. The program for the owner is not changed. So these are not quite the tests of 107: see "not tested".

**The old saves come along: good.** The owner's whole real folder (saved with 107 or older) was copied to the old name of the test copy. At the first start it was moved to the new name, the old name was gone, there was no film, the menu said "Continue, Palkhed, 13:00", and the battle opened and went on. After closing and starting again it was still there (13:03). **The owner's own folder is unchanged (same checksum before and after) and has not been moved: that happens when the owner first starts 110.**

| Test | Result |
|---|---|
| start, menu, "Version 110, 30 December" | good |
| F11, Alt+Enter, remembered window | good |
| Ctrl+R, Ctrl+W, F5, F12, Ctrl +, Ctrl+P, Alt+Left | good: nothing happens |
| second copy | good: ends after 0.2 s |
| new match | good |
| closing in a battle (the message Windows sends for the cross and Alt+F4) | good: asks; *Back* and *Quit* do what they say |
| *Continue* | good: same game time, same volumes |
| killed 11 s after a save | good: the save is there and opens |
| the 45-minute town of about Version 87 (225 buildings, 144 people, rain) | opens |
| connection to another computer | none at one look |
| errors | none in any run |

Pictures a second, one run each, invisible window: new match 165 (slowest 1 % 15 ms, longest 29); the 45-minute town 92 standing (22 ms, longest 47), 155 moving (21 ms, longest 48). No picture over 50 ms. An invisible window may be faster than a visible one, so do not compare these with the numbers of 107.

**Not tested:** Alt+Tab (away and back), the white flash at the start, real key presses on the keyboard, Ctrl+wheel and the mouse's "back" button (all tested with 107, not possible hidden); the new siege machines, fire and sinking boats inside the program; sound by ear; ten minutes of play; the icon by eye; a second screen; Steam.

**Good to know:** after 110 has been started once, 107 no longer finds the saves, because they lie in the new folder. If 107 is started all the same, it makes an empty old folder; 110 does not look at that one any more. What happens when Windows does not allow the move (the code then goes on with the old folder) was not tried.
