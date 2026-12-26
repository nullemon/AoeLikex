# State of the seven battles (Rudrama Devi, Skandagupta, Yashodharman)

26 December 2026. Branch `claude/build-rudrama`. The work rests here: the new campaigns are "Coming soon" until the game as it is has been polished.

## Where things are

| Legend | Battles | Code | Texts | Practice player |
|---|---|---|---|---|
| Rani Rudrama Devi | `orugallu`, `warangal`, `chandupatla` | `js/missions/rudrama.js` | `docs/writing/rudrama.json` | `tools/tests/rudrama_play.mjs` |
| Samrat Skandagupta | `bareearth`, `granaries` | `js/missions/skandagupta.js` | `docs/writing/skandagupta.json` | `tools/tests/skandagupta_play.mjs` |
| Yashodharman | `risthal`, `sondani` | `js/missions/yashodharman.js` | `docs/writing/yashodharman.json` | `tools/tests/yashodharman_play.mjs` |

Lands are in `js/lands/<battle>.js`, their sources in `tools/geo/places/<battle>.json`, what is known and what is guessed in `docs/places/<battle>.md`.

All seven battles can be played from start to end. On 26 December the main branch did not yet contain this work: all of it is on this branch only. `2defaae` was reported as ready to merge; since then came:

- Warangal: garrison 65 / 62 / 50 (Easy / Standard / Hard), fields sow themselves, a message that there is no gold to mine, `WAIT.easy` 30.
- Bare Earth: `SWELL.standard` 1.06 (was 1.16).
- Orugallu: on Standard the guards also draw a hurt Rani (under 60%) back from a fighting march.
- `tools/tests/mouse_play.cjs`: aims only after the camera has come to rest.

## Village openings

- `warangal`, `orugallu`, `granaries` open with stores, villagers, fields and houses that train (`stockOf`, `rulesOf` from `js/levels.js`).
- `chandupatla`, `bareearth`, `risthal`, `sondani` stay without a village: their stories have no place for one.

## Numbers

Practice player, games won. Runs differ a little from time to time, so six games are a hint and no proof.

| Battle, good plan | Easy | Standard | Hard |
|---|---|---|---|
| `orugallu` halls | 6 of 6 | 6 of 6 | 6 of 9 |
| `warangal` walls | 8 of 8 | 6 of 6 | 3 of 6 |
| `chandupatla` queen | not noted | 8 of 9 | 4 of 6 |
| `bareearth` fires | 6 of 6 | 6 of 6 | 5 of 6 |
| `granaries` carts | 6 of 6 | 5 of 6 | 4 of 6 |
| `risthal` ambush | 6 of 6 | 4 of 6 | 3 to 6 of 6 |
| `sondani` friends | 6 of 6 | 6 of 6 | 5 of 6 |

Easy and Hard of Orugallu, and Hard of Warangal, were measured before the last small changes, which do not touch Hard. Doing nothing loses in all seven on all three levels (one Risthal game on Easy did not end within the test time).

By mouse, Standard, about half speed, village worked by clicks:

- `warangal`: 3 of 3, two of them with the plain ending.
- `granaries`: 1 of 1, with one soldier left at the end: too narrow to call it safe for a slow hand.
- `orugallu`: 0 of 2 finished games with the last change (0 of 3 before it); a third broke off after 9:31 through a fault in the script, all four lords won and no enemy soldier left, but not yet counted as a victory. It was no fault of the battle: seven groups of fresh men come over 180 seconds after the gate opens (`FRESH`), and the last ones were still to come.
- `chandupatla` 1 of 1 and `sondani` 5 of 6, both before the last merges. `bareearth` and `risthal`: no whole game by mouse on record.

## Open points

1. `orugallu` is still too hard for a slow hand on Standard. The guards' help (13dfd3e) was not enough. Not yet tried: fewer rebels (`FORCE.standard` 1.2, before the village it was 1.0), a stronger Rani, or a slower drain in the first row. A grace of some seconds at each warning was tried and thrown out: with it the wrong plan `front` won 5 of 6. Whatever is changed, `front` must go on losing most games (now 1 of 6 won).
   Also unclear there: between two groups no enemy is left in the city, and the goal panel does not say that more men are coming or how many times. A line such as "Men from the palace: 5 of 7" would help.
2. `granaries` by mouse: play three or more. Knobs in `skandagupta.js`: `STOCK`, `HANDS`, `GUARD`, `FIELDS`. Wood and gold cannot be replaced there and nothing says so; Warangal's two mends (fields that sow themselves, a message about the gold) would fit.
3. `risthal` on Standard, 4 of 6, is the weakest good plan.
4. Figures without a sheet of their own (stand-ins): `prakashadharma`, `yashodharman`, `toramana`, `mihirakula`, `alliedking`, `hunarider`; also `hunaelephant` and `jarcart`, which are ordered. The palisade of Warangal's earth wall also stands in for a picture of its own.
5. To be recorded again, because the spoken text changed: the stories of `orugallu`, `warangal`, `granaries`, `sondani`; the hints of `warangal` and `bareearth`, if hints are spoken.
6. The big lands: battle code keeps the old coordinates. The three villages may move to the new `base`.
7. The laptop's report `PLAYED-hand-build-rudrama.md` had not appeared on `claude/laptop-reports`.

## How to go on

1. Merge the main branch into this one. If `assets/sprites/manifest.json` conflicts, keep the entries of both sides.
2. Few quick checks: `node tools/tests/campaign.mjs`, `texts.mjs`, `siege.mjs`, `quiet.mjs`, `skandagupta_carts.mjs`, and `land.mjs <battle>`.
3. One practice game: `node tools/tests/pulakeshin.mjs <battle> <easy|standard|hard> <plan> <seed>`; plan `idle` does nothing.
4. One game by mouse: start `python3 -m http.server 8123`, then `SEED=1 SPEED=1.5 SHOTS=<folder> node tools/tests/mouse_play.cjs <battle> <plan>`; for the other two legends add `ROBOT=skandagupta_play.mjs` or `ROBOT=yashodharman_play.mjs`. Three games side by side take 15 to 20 minutes.

What must stay: no cart and no ox can be struck, villagers of `granaries` are untouchable, Rani Rudrama Devi is never shown being killed, no text says "you" or "your" outside speech, and the texts in the code and in the JSON files are the same word for word.
