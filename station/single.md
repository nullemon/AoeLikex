# NOT AS WANTED: Medium is far too easy, nothing lies between Medium and Hard, and on Medium the rival never grows beyond 38 people. Everything else tested is as wanted.

27 December 2026. `claude/wizardly-curie-rkbddg` at `a65a7d3` (Version 65) as it is, without a patch. 226 jobs, no crash. The branch has newer settings for Medium since (`js/rivals.js` in 70fc12e and later) and `levels.patch` is announced (entry 28): **these are the numbers BEFORE those changes.**

1. **Medium is too easy.** The slow newcomer wins 57 of 60 (3 open after 60 minutes, none lost), the ordinary player 15 of 15, usually at minute 19 (9 of the 15 before minute 20). Alone against two or three opponents (`against`, "meant to be hard") the newcomer still wins 12 of 12.
2. **Between Medium and Hard there is a cliff.** The same ordinary player wins 15 of 15 on Medium and 0 of 15 on Hard (lost at minute 16 to 37). Wanted: some on Hard.
3. **On Medium the rival stays tiny.** Its most people in a whole match: 28 to 36 against the newcomer, 29 to 38 against the ordinary player; on Hard 62 to 157. Left alone to grow for 80 minutes (`grow`), it stops at 33 (limit 100) and 36 (limits 200 and 300); wanted was about 85 of 100. Cause as I read it, not proved by a change: `follow` in `js/rivals.js` (`part: 0.62, least: 26`) ties its people to those of the player (`js/ai.js`, `people`). In `grow` two computers on Medium therefore wait for each other; but the matches above show the same with a player.
4. **On Medium the rival does not finish somebody who does nothing:** 4 of 5 still open after 60 minutes. On Easy (minute 30 to 38) and Hard (minute 9 to 15) it wins all.

5. **Walls: on 1 land of 12 the rival plans no wall at all** (`tools/tests/walls.mjs`, seed 2, size 219: `FAULT no rampart was planned`). It fails always: in the series, once more alone on `a65a7d3`, and alone on Version 75 (`29ea290`). Before the merge of Single Player (`e7a045e`) the same land is well: planned 545, closed 959. The other 11: closed at 809 to 1394 s, holes closed within 5 s (wanted 60).

**As wanted:** point 1 `quick`, 12 lines ok; point 2 `lands`, no BAD line; first blow on Medium never before minute 8.6; on Easy 60 of 60 won; nobody wins by doing nothing; `blows at friends 0` in all 40 matches with several kingdoms; Hard grows to 100 of 100, 184 to 197 of 200, 270 to 290 of 300.

**Matches with several kingdoms (newcomer; lands Punjab and Tungabhadra on Medium, Kaveri on Hard)**

| Form | Level | Kingdoms | Won | Lost | Open after 60 | Minutes of the win |
|---|---|---|---|---|---|---|
| each for itself (`all`) | Medium | 3 | 6 of 6 | 0 | 0 | 38 to 51 |
| each for itself (`all`) | Medium | 4 | 4 of 6 | 0 | 2 (Punjab, seeds 1 and 3) | 48 to 60 |
| with an ally (`teams`) | Medium | 3 | 6 of 6 | 0 | 0 | 24 to 35 |
| with an ally (`teams`) | Medium | 4 | 6 of 6 | 0 | 0 | 39 to 53 |
| all against the player (`against`) | Medium | 3 | 6 of 6 | 0 | 0 | 39 to 56 |
| all against the player (`against`) | Medium | 4 | 6 of 6 | 0 | 0 | 45 to 57 |
| each for itself | Hard | 3, 4 | 0 of 2 | 2 | 0 | - |
| with an ally | Hard | 3, 4 | 2 of 2 | 0 | 0 | 19, 32 |

On how often matches against two at once stay open: none of 6; with three opponents, each for itself, 2 of 6.

**Two Hard computers left alone:** none reached 80 minutes, every one ended by minute 35 to 47, 8 of 9 by the Wonder.

**Points 8 and 9:** at the end of this page. `idle` with one land and one seed only; `ordinary` only on Narmada.


## The slow newcomer: 120 matches

| Rival | Level | won | lost | open | usual minute of the win (from, to) | first blow, earliest |
|---|---|---|---|---|---|---|
| even | Easy | 12 of 12 | 0 | 0 | 34.5 (29.2, 36.8) | 14.2 |
| raider | Easy | 12 of 12 | 0 | 0 | 34.2 (28.1, 39.5) | 11.7 |
| builder | Easy | 12 of 12 | 0 | 0 | 36.8 (30.7, 39.3) | 15.6 |
| horse | Easy | 12 of 12 | 0 | 0 | 33.6 (24.4, 37) | 14.2 |
| elephant | Easy | 12 of 12 | 0 | 0 | 33.4 (28.1, 50.5) | 15.6 |
| **all** | Easy | 60 of 60 | 0 | 0 | 34.2 (24.4, 50.5) | 11.7 |
| even | Medium | 11 of 12 | 0 | 1 | 29.6 (25, 44.6) | 10 |
| raider | Medium | 12 of 12 | 0 | 0 | 33.5 (24.7, 51) | 8.7 |
| builder | Medium | 11 of 12 | 0 | 1 | 38.9 (29.6, 47.9) | 15.4 |
| horse | Medium | 11 of 12 | 0 | 1 | 31.8 (26.5, 48) | 9.8 |
| elephant | Medium | 12 of 12 | 0 | 0 | 30.9 (24.7, 57.8) | 11 |
| **all** | Medium | 57 of 60 | 0 | 3 | 33.5 (24.7, 57.8) | 8.7 |

Won of three seeds, by land:

| Easy | mewar | punjab | godavari | kaveri |
|---|---|---|---|---|
| even | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| raider | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| builder | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| horse | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| elephant | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |

| Medium | mewar | punjab | godavari | kaveri |
|---|---|---|---|---|
| even | 3 of 3 | 3 of 3 | 3 of 3 | 2 of 3 |
| raider | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| builder | 2 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| horse | 3 of 3 | 3 of 3 | 3 of 3 | 2 of 3 |
| elephant | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |

Not won: even standard kaveri 1: open at 60 (rival's people 14); horse standard kaveri 1: open at 60 (rival's people 23); builder standard mewar 2: open at 60 (rival's people 8)

## The ordinary player (Narmada): 30 matches

| Rival | Level | won | lost | open | usual minute of the win (from, to) | first blow, earliest |
|---|---|---|---|---|---|---|
| even | Medium | 3 of 3 | 0 | 0 | 17.4 (15.6, 18.9) | 9.9 |
| raider | Medium | 3 of 3 | 0 | 0 | 27.6 (27.4, 29.4) | 8.6 |
| builder | Medium | 3 of 3 | 0 | 0 | 18.5 (17.7, 22.9) | 11.3 |
| horse | Medium | 3 of 3 | 0 | 0 | 19.7 (18.5, 28.2) | 9.7 |
| elephant | Medium | 3 of 3 | 0 | 0 | 17.2 (17, 22.9) | 10.9 |
| **all** | Medium | 15 of 15 | 0 | 0 | 18.9 (15.6, 29.4) | 8.6 |
| even | Hard | 0 of 3 | 3 | 0 | - | 7.5 |
| raider | Hard | 0 of 3 | 3 | 0 | - | 5.6 |
| builder | Hard | 0 of 3 | 3 | 0 | - | 11.3 |
| horse | Hard | 0 of 3 | 3 | 0 | - | 7.5 |
| elephant | Hard | 0 of 3 | 3 | 0 | - | 9.7 |
| **all** | Hard | 0 of 15 | 15 | 0 | - | 5.6 |
Not won: even hard narmada 2: lost at 26.5 (rival's people 126); even hard narmada 1: lost at 28.8 (rival's people 134); even hard narmada 3: lost at 29.4 (rival's people 130); raider hard narmada 3: lost at 15.8 (rival's people 59); raider hard narmada 1: lost at 35.3 (rival's people 138); raider hard narmada 2: lost at 36.5 (rival's people 157); builder hard narmada 1: lost at 25 (rival's people 150); horse hard narmada 1: lost at 25.9 (rival's people 140); builder hard narmada 3: lost at 28.1 (rival's people 127); builder hard narmada 2: lost at 30.8 (rival's people 130); elephant hard narmada 1: lost at 26.7 (rival's people 140); horse hard narmada 2: lost at 29.7 (rival's people 135); horse hard narmada 3: lost at 31.7 (rival's people 121); elephant hard narmada 3: lost at 27.2 (rival's people 118); elephant hard narmada 2: lost at 27.6 (rival's people 134)

## Nobody gives an order: 15 matches

| Rival | Level | won | lost | open | usual minute of the win (from, to) | first blow, earliest |
|---|---|---|---|---|---|---|
| even | Easy | 0 of 1 | 1 | 0 | - | 14.5 |
| raider | Easy | 0 of 1 | 1 | 0 | - | 12 |
| builder | Easy | 0 of 1 | 1 | 0 | - | 21 |
| horse | Easy | 0 of 1 | 1 | 0 | - | 14.5 |
| elephant | Easy | 0 of 1 | 1 | 0 | - | 18 |
| **all** | Easy | 0 of 5 | 5 | 0 | - | 12 |
| even | Medium | 0 of 1 | 0 | 1 | - | 10.3 |
| raider | Medium | 0 of 1 | 1 | 0 | - | 8.9 |
| builder | Medium | 0 of 1 | 0 | 1 | - | 16 |
| horse | Medium | 0 of 1 | 0 | 1 | - | 10 |
| elephant | Medium | 0 of 1 | 0 | 1 | - | 11.3 |
| **all** | Medium | 0 of 5 | 1 | 4 | - | 8.9 |
| even | Hard | 0 of 1 | 1 | 0 | - | 7.8 |
| raider | Hard | 0 of 1 | 1 | 0 | - | 6.5 |
| builder | Hard | 0 of 1 | 1 | 0 | - | 13.3 |
| horse | Hard | 0 of 1 | 1 | 0 | - | 7.8 |
| elephant | Hard | 0 of 1 | 1 | 0 | - | 10 |
| **all** | Hard | 0 of 5 | 5 | 0 | - | 6.5 |
Not won: even standard ganges 1: open at 60 (rival's people 27); builder standard ganges 1: open at 60 (rival's people 27); horse standard ganges 1: open at 60 (rival's people 26); elephant standard ganges 1: open at 60 (rival's people 32)

## Points 8 and 9, added on 28 December

**Point 8 `speed`: good.** 300 people a side, land 219, nothing else computing, three runs of each version in turn; milliseconds for one step, middle / 95 of 100 (range of the three runs):

| | Version 65 (`a65a7d3`) | Version 76 (`6e9edd8`) |
|---|---|---|
| all at work | 2.2 to 2.6 / 4.5 to 7.1 | 2.5 to 2.7 / 4.9 to 5.6 |
| one group of 60 of each side on the way | 2.4 to 2.9 / 3.7 to 4.3 | 2.5 to 2.8 / 4.1 to 5.1 |
| all groups to one place | 3.0 to 3.3 / 4.7 to 5.3 | 3.0 to 3.2 / 5.0 to 5.6 |
| all in one fight | 6.7 to 7.4 / 12.5 to 13.5 | 7.2 to 7.6 / 13.3 to 14.1 |

The longest single step was 53 to 58 ms, on both versions and in each run, while all were at work. Version 76 is at most a few tenths of a millisecond slower, about as much as the runs differ among themselves.

**Point 9 `same`: the battles are the same, 5 of 18 open matches are not; one line is the cause.** Compared: the commit that brought Single Player in (`0eccc5b`) with the one before it (`6fcecef`).

- `single_course.mjs`, 240 seconds: all 69 battles the same, line by line.
- `single_open.mjs`, 900 seconds: 13 of 18 matches the same. Different: Ganges, Kaveri and Narmada on Medium, Mewar and the old land on Hard. It repeats exactly.
- Cause: `gap` in `js/ai.js` ("a hole in the rampart: stone before anything else", from `ai_wall`). It works in open matches without the new rules, too. With this line switched off in a copy, all five are the same as before again.
- It matters only for matches saved before Single Player came, and there the computer closes a hole in its wall sooner. If that is meant, nothing is to be done.
