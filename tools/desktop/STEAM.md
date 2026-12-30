# Bringing Legends of India to Steam: what the owner does

Read on Valve's own pages on 28 December 2026; the page is named at each step. What could **not** be checked are the pages behind the Steamworks login, so a button may have a slightly different name. **Never put a password, a login or a key into this repository.**

## Once: the account and the game
1. **Become a partner** at https://partner.steamgames.com. There is some digital paperwork, and a fee of 100 US dollars for each game. It comes back with the payment after the game has earned 1,000 dollars. ([Steam Direct Fee](https://partner.steamgames.com/doc/gettingstarted/appfee))
2. After that the game has a number, the **App ID**. You see it on your Steamworks home page.
3. **An account for uploading.** Valve advises a second Steam account only for this, with the rights "Edit App Metadata" and "Publish App Changes To Steam". ([Uploading to Steam](https://partner.steamgames.com/doc/sdk/uploading))

## Once: tell Steam what to start
4. Steamworks, your game, **Edit Steamworks Settings**, **Installation**, **General Installation**. Add one **launch option**: ([Uploading to Steam](https://partner.steamgames.com/doc/sdk/uploading), "Initial Setup")
   - Executable: `LegendsOfIndia.exe` (no folder, no slash or dot before it)
   - Arguments: leave empty
   - Operating system: Windows, 64 bit
5. **Depots** page. A depot is the box in which the files lie. One is there already: call it "Windows Content", language *All languages*. Write its number down, usually the App ID plus one. ([Depots](https://partner.steamgames.com/doc/store/application/depots))
6. **Publish** page: publish these changes. Without this, Steam does not know them.
7. **Associated Packages & DLC** page: the depot must be in the *Developer Comp* package (so that you can play it yourself) and in the store package (so that buyers get it). If it is missing in one, Steam loads nothing and the game does not start. ([Review process](https://partner.steamgames.com/doc/store/review_process))
8. Redistributables (Visual C++, DirectX and so on): **none is needed**, as far as we know. Step 14 shows whether that is true.

## Each time: upload a version
9. Raise `version` in `tools/desktop/package.json`, double-click `tools/desktop/build.bat` and play for a few minutes (`TEST-ON-WINDOWS.md`).
10. Load the **Steamworks SDK** from https://partner.steamgames.com/downloads/list and unpack it. In its folder `tools` lies the zip file of **SteamPipeGUI**, the uploader with a window. Unpack that too and start it. (Named in [Uploading to Steam](https://partner.steamgames.com/doc/sdk/uploading), "SteamPipe GUI Tool"; its own instructions lie in the zip.)
11. Fill in: the App ID, a description (for example "0.88.0"), the depot number, as content folder the **whole** folder `dist\LegendsOfIndia-win`, and the folder `tools\ContentBuilder` of the SDK. Log in with the account from step 3. Let it make the scripts, then upload. The first time takes long (about 1 GB). Later Steam sends only what has changed.
12. Steamworks, your game, **SteamPipe**, **Builds**: the new version stands there. Choose the branch **default** and set it live. Before the release only you and your team see it. After the release every player gets it, and Steam asks you once more on your phone. ([Builds](https://partner.steamgames.com/doc/store/application/builds))
13. For careful trying after the release: make a **beta branch** on the same page and set the version live there first.
14. **Install it through Steam** on a computer that never had the game, press *Play* and play for at least five minutes. Valve asks for this before the review, and their testers also begin with a clean computer. ([Review process](https://partner.steamgames.com/doc/store/review_process))

## Before the release
- The store page and the game are both looked at by Valve. The store page takes about 3 to 5 working days: send it at least 7 working days early. It must then stand as "coming soon" for at least two weeks before the game can be released. ([Release process](https://partner.steamgames.com/doc/store/releasing))
- **The questions about AI must be answered truthfully.** The content survey asks whether artwork, sound, story or translation that players see or hear was made with the help of AI tools, and Valve wants it described. This is likely to concern this game: please go through pictures, voices, music and texts one by one with that page beside you. ([Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), part 3)

## Good to know
- **Steam overlay (Shift+Tab):** Valve says it hooks into any game by itself. With programs of this kind (Electron) that often does not work, because the picture is drawn by a helper process. We have not tested it. The game does not need it.
- **Steam Cloud:** leave it off. The saved games lie in a small database in `%APPDATA%\Legends of India`, not in single files, and Steam could mix up old and new. If you want saved games to travel between computers, the game first needs saves as files: a separate, small piece of work.
- **Achievements** and the like need Valve's program library in the game. Nothing of it is in there yet.
- **Tick only Windows** as platform. Linux is built only for our tests, there is no Mac version.
- **Signing:** `LegendsOfIndia.exe` has no paid signature. Through Steam that is usual. Whoever gets the folder in another way may see a warning from Windows.
- The program itself never goes to the internet. The licence texts of Electron and Chromium lie beside it and must stay there.
