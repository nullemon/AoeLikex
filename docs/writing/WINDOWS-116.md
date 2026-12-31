# The Windows program, Version 116 (laptop, 31 December 2026, 01:35 UTC)

**Replaced: the folder below now holds Version 117, see `WINDOWS-117.md`.** The tests on this page were made with 116.

**It works, and it is ready to upload.** The finished folder on the laptop:

`C:\Users\Admin\AgeOfIndiaWork\order28\src\dist\LegendsOfIndia-win`

Start it with `LegendsOfIndia.exe` in that folder. Everything beside it belongs to it. For Steam, the whole folder is the content of the depot.

| | |
|---|---|
| Built from | `ae520e93` (Version 116), new folder, `npm ci`, `node build.mjs`, original line endings, every version mark right |
| Version in the file | 0.116.0.0, "Legends of India", Kang Way Games |
| Size | 1,108 MB, 5,715 files: the game 783 MB, the program around it 325 MB |
| Left out | `tools`, `docs`, the `.webm` films (40 MB) |

If a Version 117 is online at 04:00 UTC, I build and test again and write it here.

## Tested on this laptop (Windows 11, RTX 4060 Laptop, screen 2560 x 1600)
| Test | Result |
|---|---|
| Start | good: the opening film comes by itself, full screen |
| Graphics card | good: the NVIDIA card is used, not the weak one |
| Main menu, Single Player, Begin | good, the match runs after about 4 s |
| Single Player, 2 minutes | 172 to 214 pictures a second |
| **Haldighati, 10 minutes**, 48 to 100 men and women | good: 70 to 182 pictures a second, middle about 113. The longest single wait was 0.09 s. Memory steady, 412 to 494 MB |
| Quit in a battle | good: it asks first and says the game is saved; nothing is left running |
| Start again | good: no film, "Continue: Haldighati, 10:02" |
| Continue | good: the battle goes on |
| Save in place 1, open it again | good: same second (623.9), same 50 units, same stores |
| Program killed 12 s after saving | good: the save is there |
| Window instead of full screen | good, and it is remembered |
| Second start while it runs | good: the second one closes by itself |
| Errors | **none** |

The speed was measured while the card was also drawing a film, for most of the time. Alone it should be faster.

## How it was tested, honestly
- On a hidden desktop and without sound, because the owner sleeps. The orders in the battle were given by a script, the menus were clicked with a mouse.
- The test ran in a copy with **one line changed: where the saved games lie.** The owner's own saves from 29 December (`%APPDATA%\Age of India`) were therefore not touched. The first real start renames that folder to `Legends of India`; this step I have **not** tried.
- **Not tested:** sound from the loudspeakers, F11 and Alt+F4 with a real keyboard, a second screen, Alt+Tab, the blue Windows warning (the program carries no signature), and Steam itself.

## Faults
None found.

## For the owner, two minutes before the upload
Double-click `LegendsOfIndia.exe`, listen to the film and the menu, press F11 twice, then Alt+F4 in a match and choose Back.
