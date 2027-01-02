# Report 32: the game before its release

2 January 2027. Everything is joined on the branch **`claude/festive-fermat-utoqjp`**. Nothing was published, nothing was deleted, and the version number is still 124.

**This is an interim report.** The long tests still run (see "Tests"). It is brought up to date when they end.

## In short

- **Nothing was found so far that stops the release.**
- Four checks were made, each in its own session: play like a newcomer, code and saved games, balance and speed, all tests. The first three are finished and joined.
- All saved games made with old versions (90 to 124) open and can be played on.
- No person has played this state. All matches were played by programs. No real graphics card, phone or Windows computer was used.

## What changed

### Medium is a real rival now
- Before, it was "tired" from minute 38 on and raised nobody. Now it keeps an army. At minute 50 it had 38 to 53 soldiers; before, 25 to 44.
- The balance check found it too tough in very long matches, so it was made a little softer. The same 19 matches were played before and after: 9 better, none worse.
- Easy and Hard were not changed.

| Practice player | Easy | Medium (now) | Hard |
|---|---|---|---|
| Newcomer | 4 of 4 won, 37 to 42 minutes | 6 of 6 won, 50 to 88 minutes | 0 of 4 |
| Ordinary | 4 of 4, 24 to 29 | 4 of 5, one still open at minute 90 | 1 of 4 |
| Able | 4 of 4, 22 to 30 | 5 of 5, 29 to 73 | 4 of 4, 32 to 39 |

### Memory, speed, loading
- After 50 minutes the game used 2.16 GB instead of 2.64 GB in the same match. In minutes 50 to 90 of another match it stayed below 2.3 GB and did not grow without end.
- In a large town our own code needs 10.2 ms for a picture, before 15.1 ms. Nothing looks different.
- Before a match 46 MB are loaded, before 57 MB: 39 seconds instead of 47 on a slow line of 10 Mbit/s.

### Figures with true steps
- All 22 riders have a true walk, trot and gallop.
- Chariots, gun camel, carts, pack ox, hunter, trader and stone thrower have true steps and turning wheels.
- Feet slide by less than 5 % in the game, for most of them by less than 3 %. Where the meter showed more, it was the rounding to whole film pictures.
- The holes in the turbans of Aziz Koka, Jalaluddin and Shahbaz Khan are closed.

### Faults mended
- **Saved games:** the same match open in two windows could lose an hour of play. A damaged save could be lost when the store was full. A map painted with the large brush could never be opened again. All three are mended.
- **An error in a battle** no longer freezes the picture. The player is told what to do.
- **Tablet:** the campaign page ran off the screen, with half of the button Begin. Names on the map of India lay over each other. Mended.
- **Lesson:** the task is large and comes first, the ring marks villagers without work, and Easy is chosen at the end.
- **Touch:** the texts say "tap", no longer "right click".
- **Screen:** map names can be read at 1280 x 720, and puddles look like water.

## Tests

| What | Result |
|---|---|
| All short tests without a browser, before the last joining | Well, but for two known ones that are wrong themselves (`broken`, `land`) |
| `freedom`: all 69 battles | Well in every battle, before the last joining |
| Old saved games: 54, made with nine old versions | All open, all can be played on for 15 minutes |
| All 69 battles, played on Medium | All can be won (table of 1 January). None wins itself |
| 28 battles on Hard | All won |
| After the last joining: `stuck`, `healing`, `boats`, `levels`, `older`, `saves`, `wits`, `single`, `inside`, version marks | All well |

**Not finished:**
- `alarm`, `alive`, `first_steps`, `hands` failed once while the computer was very busy. They run again alone. It is not yet known whether the game is at fault.
- `broken_play clicks`: with wild clicks everywhere the page was loaded anew once. The match is saved before that. The click that did it is being looked for.
- The longest tests wait in a row: `slowhand`, `village`, `third_hour`, `to_zero`, `village_life`, `longmemory`, `leaders`, `leader_home` and several campaigns.
- After the last joining `freedom` and the other tests must run once more.

## What is open

### Before the sale (only the owner can do these)
1. **Try a new Windows program on a real Windows computer.** The present one is older than this state. Ten steps are in `docs/threads/check-release.md`.
2. **Open the pages of 83 recordings from Freesound once** and see that they are free (CC0). The list is in `docs/sound-sources.md`. The site cannot be reached from here.
3. **The name:** an older Android game is also called "Legends of India". No legal check has been made.
4. **Steam's statement about AI:** it is written; read and confirm it. Computer voices in a trailer belong in it too.
5. **Steam takes time:** sign-up and payment early; the "coming soon" page must stand two weeks before the sale.
6. **Let two or three people play** who do not know the game.

### Worth mending soon (none of it stops the release)
- "The army is ready" reads like news, not like a button. A newcomer waits.
- Many battles begin with a view of the village. The army stands outside the picture.
- Four battles are very long: Vellore (89 to 107 minutes), Purandar 1665, Chakan, the last hunt.
- Battles hardly get harder inside a campaign.
- An able player still needs up to 73 minutes on Medium on the largest land, longer than on Hard.
- Without a graphics card and with a slow processor the largest land cannot be played.

### Small
- A brown man stands for one to three seconds where a figure's picture is still loading.
- On a phone one line about the Royal Hall is cut. On a tablet two long names are wider than their button. Rings cover some names on the small map.
- "Further" and "farther", "Aybak" and "Aibak" are both used.
- Three places in the history texts are doubtful (Hammir, the painter Nasiruddin, "a hundred and thirty years later"); see `docs/threads/check-release.md`.
- 33 MB of stories for legends that are not in the game are sent along. Anyone who looks sees what is planned.
- About 70 earlier riders have trot and gallop but no slow walk.
- Still without true steps: chhatrasal, the cannons, ram, siege gun, mahashila, rathamusala, master smith, Abdullah Khan, Narahari, litter, grain bearer, rope climber.
- Stone throwers that are pushed aside by others slide a little. One that was sent north-east once did not start.
- The turban holes are closed in the pictures only; the 3D model (`busts.py`) still has them.

### To look at
- The weakest portraits: `docs/threads/loi-game/weak_portraits.jpg` and `weak_portraits_persons.jpg`. None was changed.

## The single reports
In `docs/threads/`: `loi-game.md`, `loi-riders-1.md`, `loi-riders-2.md`, `loi-wheels.md`, `check-play.md`, `check-release.md`, `check-balance.md`. The report of the tests follows when they end.
