# The Windows program

The game in a window of its own, without a browser (Electron 45.8.2). The owner's papers: `TEST-ON-WINDOWS.md` (ten steps on the laptop) and `STEAM.md` (how it gets to Steam).

- `npm ci && node build.mjs` makes `dist/AgeOfIndia-win/AgeOfIndia.exe` on any computer; on Windows a double click on `build.bat` does it. `node build.mjs linux` makes the same for Linux, for tests. `dist/` never goes into the repository.
- **Size (version 88): 1,056 MB**, of it the game 731 MB and Electron 325 MB.
- **Inside:** `index.html`, `css`, `js`, `assets`. **Left out:** `tools`, `docs`, `art`, `alpha`, README, HANDOFF and the films as `.webm` (51 MB; the same films are there as `.mp4`).
- `main.js` the program, `preload.cjs` the few things the page may ask of it (`window.DESKTOP`), `js/desktop.js` the "Quit" in the game. In a browser nothing of it is seen.
- **The sign:** `python3 icon.py <square picture>` makes `icon.ico` and `icon.png`. Today's sign exists only with 180 points, so its largest size is a little soft. A new one should have 256 or more.
- **A new Electron:** change `electronVersion` in `package.json` and both checksums in `build.mjs` (they stand in `checksums.json` of the npm package `electron`).
- **Saved games** lie in `%APPDATA%\Age of India`. The address `game://india/` in `main.js` must never change: the saves belong to it.

## Tested on 28 December 2026 with the Linux build, on a hidden screen
Good: start in full screen; the film begins by itself and its sound is running; main menu; a battle of three minutes with some 200 men; volumes, large text and the saved battle come back after closing, also with a new version number; Alt+F4 in a battle asks first; F11 and Alt+Enter; Ctrl+R, Ctrl+W, F5, F12, Ctrl +, Ctrl+P do nothing; only one copy; no error. After the program is killed at least 10 seconds after a save, that save is there. No connection to the internet is tried (watched at the system's own calls).

**Speed measured** side by side with the browser, 240 men fighting, 1366 x 768, without a graphics card, three times each: program 39, 33, 36 pictures a second, browser 37, 47, 37. Every run had another land, so this says only that they are about equal.

**Not tested:** Windows itself (Wine does not run in this container), a real graphics card, the choice of the strong card, loudspeakers, two screens, the Steam overlay.
