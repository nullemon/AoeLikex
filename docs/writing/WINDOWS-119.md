# The Windows program, Version 119 (thread "Heroes, film, and report", 31 December 2026)

**Built and in order, but not yet on the owner's laptop, and not yet started on Windows.** The thread runs in the cloud and cannot see `C:\Users\Admin\AgeOfIndiaWork`: no computer is joined to it. The folder on the laptop still holds Version 117. **Do not upload 117.**

| | |
|---|---|
| Built from | the game of `c63de0b9` (Version 119; only papers were changed since), `npm ci`, `node build.mjs`, every version mark right |
| Version in the file | 0.119.0, Electron 45.8.2, "Legends of India", "Kang Way Games"; the game says "Version 119, 31 December" |
| Size | 1,111 MB, 5,716 files: the game 786 MB, the program around it 325 MB |
| Compared | every file of the game is the one in the repository; left out are only the films as `.webm` and one line for web pages |

## Tested
The same version built for Linux, on a hidden screen, without a graphics card. The game inside is file for file the same as in the Windows program.

| Test | Result |
|---|---|
| Start, opening film, main menu | good |
| Haldighati, 35 seconds of play | good, 18 pictures a second (without a graphics card this says nothing about the laptop) |
| Save, stop the program, start again, "Continue: Haldighati, 0:34" | good, the battle goes on |
| Errors, missing files | none |
| `saves holes_saved agewaits losing dock boats` | all well |

## Not tested
Windows itself, a long battle, sound, F11 and Alt+F4 by hand, a real graphics card, Steam.

## What is left, on the laptop
Fetch the newest version, double-click `tools\desktop\build.bat`, then the short test of `WINDOWS-117.md`.
