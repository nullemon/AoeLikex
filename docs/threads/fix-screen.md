# Open points of the screen, mended before the release

Branch `claude/loi-fix-screen`, from `claude/festive-fermat-utoqjp`. One commit for each point. The pictures are in `docs/threads/fix-screen/` (before, then after). `tools/stamp.py` was not run: whoever joins the branches runs it.

## What was mended, and how it was proved

1. **"The army is ready"** now has a line under it: "Press to start the battle." When the button asks a second time: "Press again to start it." Picture `1-army-is-ready.jpg` (taken with an earlier, longer wording).
2. **The army is shown first.** When a battle opens on the village and the army stands outside the picture, the army is shown for about two seconds, then the village. A key, a click or a touch ends it at once. All 69 battles were started: 56 show the army first, 13 do not need it. Not for opened saved games, and not in the lesson. With "less movement" the view jumps, it does not glide. Picture `2-army-first.jpg`.
3. **Buildings that are not open yet** are grey and can be recognised. Picture `3-not-open-yet.jpg`.
4. **The signs for the work of the villagers** have small words: Food, Wood, Stone, Gold, Building, On the way. Picture `4-signs.jpg`.
5. **While a figure's picture loads**, a fitting kind stands there (chariot, elephant, spearman for a man on foot), or only a shadow (carts, guns, litter). Picture `5-stand-in.jpg`.
6. **Phone, tablet, small map.** The figures of a hall or tower fit on the phone. Long names fit their buttons at four sizes; "Mahashila-kantaka" and "Ratha-musala" stand in two lines there. Names on the small map stand above the marks and aside from the rings. Pictures `6-phone.jpg`, `6-long-names.jpg`, `6-small-map.jpg`.
7. **One word for one thing.** "Farther" for distance (17 places). "Main house" is now called what it is: Royal Hall, Royal Tent or great tent. All 69 battles were built and the names read.
8. **Hammir**: "the last Chauhan to rule there". It is not spoken in any recording.
9. **A damaged saved game** now says that it cannot be opened. Only a really older one is called older. Tried with a damaged, a cut, an older and a good save.
10. **Three faults that were real**, each seen first in the old version:
    - a match on a map named "@ents@" could not be saved (new test `odd_name.mjs`);
    - the music stayed away after a short network fault; it now asks again after 8 seconds, then more seldom (new test `sound_returns.cjs`);
    - the sound stayed off when it was taken away in the middle of a game; the next touch brings it back (same test). It was tried in Chromium with the sound stopped by hand, **not on a real iPhone**.

## What was left as it is, and why

- **Aybak and Aibak**: both spellings stand in texts that are spoken: "Aybak" in `assets/story/kasahrada.json` (and its recording, and `js/missions/naiki.js`), "Aibak" in the story of `tarain2`.
- **The other two doubtful places of history** are spoken: Nasiruddin (`assets/story/lasthunt.json`, `js/missions/pratap_sieges.js`) and "a hundred and thirty years later" (`assets/story/forestkings.json`, `js/missions/samudragupta_far.js`).
- **Dates**: nothing to change. `js/campaigns.js` already writes "summer 1576" like the others. Only the plate with the date begins with a capital letter, and it does so for every date.
- **Small map, in three battles** there is no free place: a ring still touches one name in The Hot Dish ("Wood"), The First Year ("Camp of Bidar") and The Road from Surat ("The middle of the train"), and a few names are left out as before.
- A map named "@ents@" that could not be saved earlier was never written down; nothing of it can be brought back.

## Tests

Passed: saves, older, holes_saved, texts, campaign, losing, two_windows, second_match, odd_name, ring_names, panels, goes_on, worn_camp, village_points, given_up, giveup, foe_village, mapmaker; in the browser: open_points, press_again, sound_returns, two_lines, opening.

`worn_camp` looked for the old words "main house"; it now looks for the new names.

Still running when this was written: first_steps, task_buttons, names, clicks, chapter, sound, story, pulakeshin.
