# HANDOVER: the laptop thread takes over (31 December 2026, 09:55 UTC)

The owner, 31 December: "this might run out so lets move all to our other laptop thread", and then: "i have other claude acc i mean, so i can paste this prompt there". Last word, the same day: "Lets not make that one lead it, lets make heroes lead it." **The thread "Heroes, film, and report" (second account) leads everything: game, films, Windows program, Steam.** "Legends of India handover" hands over what it has begun and stops. "Merge and implement game features" goes on with the heroes' three moments on its own branch. The old main thread and the closed laptop thread change nothing more unless the owner asks them. One leads, never two at once.

**First thing for the thread that leads:** the old laptop thread was drawing the spear wall (102 of 120 pictures at 04:52 UTC). Its files lie under `C:\Users\Admin\AgeOfIndiaWork`, its reports on `claude/laptop-reports`. Look there before drawing anything again; do not delete or overwrite its folders, and do not start a second Blender while its drawing still runs. If you run in the cloud and cannot see that folder, say so to the owner at once: then the spear wall and the Windows program cannot be done from there.

Read in this order: this page, `CONTINUE-HERE.md`, the owner's rules in `HANDOFF.md`, `tools/BUILDERS.md`.

## 1. Where things stand
- **Game: Version 119 online** (`c63de0b9`), tested. Goal: Steam. After the open points below the game is frozen; only faults are mended until release.
- **Trailer: finished, the owner approved its cut.** `docs/steam/trailer-45s.mp4` (45 s, 1080p60). The way it is cut: `tools/film/trailer_cut.py` (it needs the four small films in `docs/trailers/small/`, set `OP`, and the full HD ones in a folder named by `HD`; film 5 is cut to the approved frame with crop=1600:900:192:97 and scaled to 1920x1080). **Cut, order and sound are locked.** No shouts. **No warrior queen: the owner said "no dont add it".**
- **Steam package:** the owner has the ZIP (pictures, 12 screenshots, texts, trailer, features, gameplay, rain 75 s) and the 10-minute rain film for YouTube. Steps and texts are also in `docs/steam/`, the shop pictures are made by `tools/shop/`.
- **Windows program:** Version 117 on the laptop, tested, `C:\Users\Admin\AgeOfIndiaWork\order28\src\dist\LegendsOfIndia-win`.

## 2. What is left, in this order
1. Finish the **spear wall** (order 26). Look at every picture. A new scene comes into the trailer only in a new version which the owner sees first; until he says yes, today's trailer stays.
2. **Windows program from Version 119** (or the newest), same folder, short test, `docs/writing/WINDOWS-119.md`. This is the one he uploads.
3. **The heroes' three moments** on `claude/vigilant-bell-0fwbxz` (about 60 figures: netaji, murad, harsha, samrathemu ...). Take them together when that thread writes that the row is done. Way: section 3. Every sheet is looked at before.
4. **Lead the owner through Steam, beside all the rest: `docs/steam/FOR-THE-ASSISTANT.md`.** The owner signs up, pays and signs himself.
5. Volley (order 26) and nearer men in film 4: only if credits allow; Steam lets a trailer be exchanged at any time.

**Small things seen, for after the release:** rock pattern of painted hills a little coarse at the nearest zoom (`raise()` in `js/ground.js`); outlines of many men behind the palace lie over each other like scribbles.
**Only when the owner says so:** achievements, cloud saves, the eight "Coming soon" legends, phone, new weapons, cheat codes.

## 3. How a version goes online (in a clean clone of `claude/wizardly-curie-rkbddg`)
1. `git fetch origin claude/wizardly-curie-rkbddg` (always by name), work on its newest commit. Never force, never a pull request.
2. New sheets: put that branch's `manifest.json` and pictures into a folder, look at them with `docs/continue/tools/sheets/show.py`, take only the wanted keys with `take.py` (paths at the top of both have to be changed). Never copy the other branch's whole manifest.
3. Raise the number: "Version 119, 31 December" in `index.html`; `tools/desktop/package.json` and `package-lock.json` (two places).
4. `python3 tools/stamp.py`, then `python3 tools/stamp.py --check`.
5. Tests: `node tools/tests/<name>.mjs` for `boats bigsiege fortworks saves holes_saved agewaits dock goon losing`; in the browser `newpages.cjs` in parts (`PART=lost|store|pages|again|storypage|young|leave`), one after another; a short run of the battles that are touched (`docs/continue/tools/smoke_now.cjs`, change the port and the folder). Look at a picture of the change in the game.
6. Commit with a plain English message, push, compare the commit here with the one online, write the new number into line 13 of `CONTINUE-HERE.md`. The scripts `rel.sh`, `cand.sh`, `mk83.sh` in `docs/continue/tools/` belong to the old machine's folders; the steps above replace them.

## 4. The owner's rules that count most now
- Plain simple language, short. Nothing sloppy is shown. **Every film and sound is checked for faults first** (`tools/film/check_film.py` and all its sheets); say honestly what could not be tried, for example that sound was only measured.
- **Wait for his own yes** before deleting anything of his or changing any approved look. Locked: trailer cut, opening film, conch, signature tune, Hindi voices, narrator, colours B, soldiers' colours, symbols, faces, story drawings, start screen, name "Legends of India".
- No flags on heroes, people or boats; flags on buildings stay. No dust under walking feet. No cloud shadows. No fire on stone. Cows, oxen, buffalo, dogs, peacocks and wild birds are never harmed. No gods, no holy signs, no holy building as a target. Full respectful names. In battle named people are only wounded; the true story is told afterwards.
- The player loses only when his house has fallen and nobody is left who could rebuild.
- Do not ask for play reports. Do not raise the privacy of the repository again. No upload to gofile.
- **Never ask for or take Steam logins, passwords, bank or tax details; no key or password into the repository.** His email address is private. His voice sample is not in the repository and is not to be put there; never say in public that the narrator is his voice.
- Weekly credits are nearly used (new week about 2 January, 02:00 UTC). Do little at a time, push after every step.

## 5. The other threads
- "Merge and implement game features" (second account, `claude/vigilant-bell-0fwbxz`): the heroes' three moments, going on.
- "Heroes, film, and report" (second account, `claude/modest-sagan-l4ucci`): leads now; its rain films are finished and approved.
- "Legends of India handover" (second account): hands over and stops.
- They cannot be messaged from here. They read orders at the end of `docs/next-work-28-steam-morning.md`; for anything urgent give the owner a text to paste.
