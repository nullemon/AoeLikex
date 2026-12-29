# Testing the program on the laptop: ten steps

**Before:** install Node.js from https://nodejs.org (the version marked LTS). Open the folder of the game, then `tools`, then `desktop`, and double-click **`build.bat`**. It loads about 160 MB once, and after a minute or two it opens the folder with **`LegendsOfIndia.exe`**. Do not take that file out of its folder: it needs everything beside it.

Please write down for each step: good, or what was wrong.

1. **Start.** Double-click `LegendsOfIndia.exe`. The screen goes black, then the opening film begins, with sound, on the full screen. There must be no white flash, no menu bar and no window frame. If Windows shows a blue page "Windows protected your PC", choose *More info*, then *Run anyway*, and write it down.
2. **Icon.** Look at the taskbar and at the file itself: both show the sign of the game, not a blue atom.
3. **Full screen.** Press F11, then Alt+Enter: window, full screen. Leave it as a window, press Quit in the main menu, start again: it must be a window again. Then go back to full screen.
4. **Keys of a browser.** Press Ctrl+R, Ctrl+W, F5, Ctrl and +, Ctrl and the mouse wheel, and the back button on the side of the mouse, if there is one. Nothing may close, start again or grow. (In a battle the wheel alone brings the land nearer.)
5. **Battle.** Single Player, Medium, Start. Play ten minutes. Is it smooth? Do the sounds and the music fit? On a laptop with two graphics cards: open the Task Manager (Ctrl+Shift+Esc), *Processes*, right-click a heading, switch on *GPU engine*: at Legends of India it should name the strong card.
6. **Away and back.** Press Alt+Tab, look at something else for a minute, come back. The picture and the sound must be there again.
7. **Close in a battle.** Press Alt+F4. The game must ask "Quit Legends of India?". Choose *Back* once, then Alt+F4 again and *Quit*.
8. **Open again.** Start the program. The film must not come again. *Continue* must bring back the battle, and the volumes must be as you left them.
9. **Only one.** While the game runs, press the Windows key and double-click `LegendsOfIndia.exe` once more. No second game may open: the first one comes to the front.
10. **A new version, and a second screen.** Build once more with `build.bat` and start: the saved battle must still be there. If you have a second screen, join it and play five minutes: is it as smooth as before?

The saved games lie in `%APPDATA%\Legends of India` (type this into the address line of a folder window). They are not touched by a new version.
