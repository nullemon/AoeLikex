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
