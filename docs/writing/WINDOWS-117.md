# The Windows program, Version 117 (laptop, 31 December 2026, 03:25 UTC)

**It works, and this is the one to upload.** The finished folder on the laptop:

`C:\Users\Admin\AgeOfIndiaWork\order28\src\dist\LegendsOfIndia-win`

Start it with `LegendsOfIndia.exe`. For Steam, the whole folder is the content of the depot. Version 116 lay in the same place before and is gone.

| | |
|---|---|
| Built from | `b6dd5035` (Version 117), `npm ci`, `node build.mjs`, every version mark right |
| Version in the file | 0.117.0, Electron 45.8.2; the game says "Version 117, 31 December" |
| Size | 1,110 MB, 5,716 files: the game 786 MB, the program around it 325 MB |

## Tested
| Test | Result |
|---|---|
| Start, menu, Single Player, Begin | good, the match runs after 3.7 s, 189 to 234 pictures a second |
| **Haldighati, five minutes**, 49 to 98 men and women | good: **156 to 234 pictures a second**, the longest single wait 0.04 s, memory steady |
| Quit in the battle | good: it asks first and says the game is saved; nothing is left running |
| Start again, "Continue: Haldighati, 3:50" | good, the battle goes on |
| Save in place 1 | good |
| Window instead of full screen, second start while it runs | good, the second one closes by itself |
| Errors | **none** |

**One thing seen, and explained:** in a first run the battle fell to between 4 and 12 pictures a second after three minutes. At that time two film programs of mine were filling the graphics card's memory. I stopped them and played the same battle again: the numbers above. They were measured in a window (1272 x 690), not full screen; Version 116 ran at 70 to 182 in full screen beside a film being drawn.

## Not tested, honestly
Everything ran hidden, without sound, orders given by a script, and with its own folder for saved games, so that the owner's saves of 29 December stay as they are. Therefore **not** tried: the first real start, which renames `%APPDATA%\Age of India` to `Legends of India`; sound from the loudspeakers; F11 and Alt+F4 by hand; a second screen; the blue Windows warning (the program is not signed); Steam itself. In 117 I did not open place 1 again or kill the program; both were good in 116 (`WINDOWS-116.md`).

## For the owner, two minutes before the upload
Double-click `LegendsOfIndia.exe`, listen to the film and the menu, press F11 twice, then Alt+F4 in a match and choose Back.
