# Works, but MEDIUM IS TOO EASY: the slow newcomer wins 57 of 60 matches on Medium and never loses one (3 still open after 60 minutes). That is 95%, more than the 9 of 10 the queue names as the limit. Everything else asked in points 1, 3 and 4 is as wanted.

First part (points 1, 3 and 4), 27 December 2026. `claude/wizardly-curie-rkbddg` at `a65a7d3` as it is, without a patch (the three are merged). 136 jobs, no crash. Running now: points 2, 5, 6, 7 and the walls; then 8 and 9.

- **Medium is hardly harder than Easy for the newcomer.** Usual minute of the win 33.5 on Medium and 34.2 on Easy. On Easy 60 of 60 are won. The settings are `CALM` and `follow` in `js/rivals.js`.
- **Wanted and kept:** on Medium at least one win in three seeds for every character and land (it is always two or three); on Easy at least two in three (always three); first blow on Medium never before minute 8.7 (wanted: not before 7).
- **Doing nothing never wins,** on any level (15 matches, Ganges, seed 1).
- **Not asked, but odd:** on Medium the rival does not finish somebody who does nothing: 4 of 5 such matches were still open after 60 minutes, though the rival had 26 to 32 people. On Easy he won all five, by minute 30 to 38; on Hard by minute 9 to 15. So Medium looks weaker than Easy there.
- Point 1 `quick`: all 12 lines begin with `ok`.

Not tested so far: other limits than 200, other lands than Mewar, Punjab, Godavari and Kaveri (idle: Ganges), more than one opponent, and a real person's hand: the newcomer is the slow practice player of `tools/tests/single.mjs`.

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

Not won: even Medium kaveri 1: open at 60 (rival's people 14); horse Medium kaveri 1: open at 60 (rival's people 23); builder Medium mewar 2: open at 60 (rival's people 8)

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
Not won: even Medium ganges 1: open at 60 (rival's people 27); builder Medium ganges 1: open at 60 (rival's people 27); horse Medium ganges 1: open at 60 (rival's people 26); elephant Medium ganges 1: open at 60 (rival's people 32)
