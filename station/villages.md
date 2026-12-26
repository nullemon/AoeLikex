# NOT GOOD yet, for one battle: `uncle` on Easy is won without one order in 2 of 3 games. The other 54 battles with a village are never won by doing nothing. Only part a) was run; b) and c) were dropped by the owner.

Tested: `claude/wizardly-curie-rkbddg` at `8bfa878` with the patches 04, 08, 09, 10 and `11_villages.patch`, in this order, then `python3 tools/stamp.py`. 27 December 2026. This base is older than what is online now, and the villages are not online.

## a) No orders at all, Easy, Medium and Hard, seeds 1 to 3

55 battles have a village, 495 games. Lost: 492. Won: 2. Without an end: 1.

- **`uncle`, Easy: won** with seed 1 after 31:11 and seed 2 after 23:39; seed 3 lost. Medium and Hard lost.
- `narmada`, Easy, seed 2: stopped after 40 minutes of the game, neither won nor lost. This fits "go on without a victory".
- Everything else is lost, on every level.

Not measured: whether the good plans win with a village, a slow hand, and the pictures of the villages.

## For whoever goes on with the villages: the clock in the practice player

`tools/tests/village_play.mjs` (line 53) sets the clock back to the start of the battle before it asks the plan. `under()` in `js/missions/village.js` does the same again when a button of the battle is pressed. So a button pressed by the practice player sees the time shifted twice. Real players are not touched by this, only results of the test for plans that press buttons. The test was not changed.

## All battles: won without orders (shortest and longest game)

| Battle | Easy | Medium | Hard |
|---|---|---|---|
| uncle | 2 of 3 (17:26 to 31:11) | 0 of 3 (13:05 to 14:47) | 0 of 3 (11:13 to 11:16) |
| narmada | 0 of 3, 1 without an end (15:25 to 40:00) | 0 of 3 (9:48 to 11:27) | 0 of 3 (8:15 to 9:54) |
| ahmednagar | 0 of 3 (12:34 to 13:15) | 0 of 3 (8:53 to 10:09) | 0 of 3 (7:23 to 7:32) |
| ahmednagar_murad | 0 of 3 (10:30 to 10:42) | 0 of 3 (7:38 to 7:53) | 0 of 3 (6:03 to 6:06) |
| bayana | 0 of 3 (13:34 to 13:35) | 0 of 3 (8:15 to 9:57) | 0 of 3 (5:54 to 6:45) |
| bazbahadur | 0 of 3 (11:04 to 12:27) | 0 of 3 (8:34 to 8:38) | 0 of 3 (7:04 to 7:06) |
| bhopal | 0 of 3 (13:12 to 13:12) | 0 of 3 (10:47 to 10:47) | 0 of 3 (8:57 to 9:05) |
| chakan | 0 of 3 (13:21 to 13:59) | 0 of 3 (9:44 to 10:27) | 0 of 3 (7:48 to 7:54) |
| chittor | 0 of 3 (7:10 to 11:52) | 0 of 3 (6:48 to 11:27) | 0 of 3 (5:00 to 10:55) |
| dewair | 0 of 3 (23:37 to 23:38) | 0 of 3 (21:14 to 21:15) | 0 of 3 (19:44 to 19:45) |
| dholpur | 0 of 3 (13:04 to 13:23) | 0 of 3 (9:57 to 10:30) | 0 of 3 (7:56 to 8:06) |
| diwani | 0 of 3 (12:57 to 12:57) | 0 of 3 (10:02 to 10:02) | 0 of 3 (8:22 to 8:22) |
| forestkings | 0 of 3 (13:23 to 13:23) | 0 of 3 (10:35 to 10:35) | 0 of 3 (7:10 to 7:10) |
| gagron | 0 of 3 (12:25 to 13:56) | 0 of 3 (9:36 to 9:43) | 0 of 3 (7:47 to 7:53) |
| gogunda | 0 of 3 (15:19 to 15:23) | 0 of 3 (12:57 to 12:57) | 0 of 3 (12:17 to 12:27) |
| gogunda_amber | 0 of 3 (11:15 to 11:15) | 0 of 3 (8:51 to 8:51) | 0 of 3 (7:21 to 7:21) |
| gudapura | 0 of 3 (23:51 to 26:59) | 0 of 3 (18:55 to 22:05) | 0 of 3 (12:21 to 15:13) |
| haldighati | 0 of 3 (15:58 to 18:44) | 0 of 3 (12:10 to 13:47) | 0 of 3 (13:30 to 13:41) |
| haldighati_amber | 0 of 3 (12:49 to 13:04) | 0 of 3 (10:11 to 10:20) | 0 of 3 (8:25 to 8:34) |
| hinduvat | 0 of 3 (15:38 to 20:08) | 0 of 3 (12:39 to 12:46) | 0 of 3 (8:46 to 11:22) |
| hydaspes | 0 of 3 (12:47 to 19:02) | 0 of 3 (10:43 to 12:06) | 0 of 3 (8:06 to 13:19) |
| jaitpur | 0 of 3 (11:26 to 11:26) | 0 of 3 (9:02 to 9:02) | 0 of 3 (7:32 to 7:32) |
| kanchi | 0 of 3 (15:42 to 15:42) | 0 of 3 (12:59 to 12:59) | 0 of 3 (11:13 to 11:13) |
| kasahrada | 0 of 3 (13:36 to 13:44) | 0 of 3 (11:06 to 11:15) | 0 of 3 (9:41 to 9:45) |
| khanwa | 0 of 3 (12:54 to 15:01) | 0 of 3 (10:22 to 10:33) | 0 of 3 (8:42 to 8:51) |
| khatoli | 0 of 3 (14:05 to 15:34) | 0 of 3 (11:18 to 13:16) | 0 of 3 (9:15 to 9:57) |
| kolhapur | 0 of 3 (10:34 to 10:39) | 0 of 3 (8:06 to 8:08) | 0 of 3 (6:34 to 6:35) |
| kondavidu | 0 of 3 (14:39 to 14:39) | 0 of 3 (10:39 to 11:11) | 0 of 3 (8:25 to 8:25) |
| lastgate | 0 of 3 (14:25 to 16:27) | 0 of 3 (10:52 to 12:30) | 0 of 3 (8:01 to 9:02) |
| mahoba | 0 of 3 (26:21 to 29:20) | 0 of 3 (20:34 to 21:01) | 0 of 3 (19:52 to 19:55) |
| mohi | 0 of 3 (21:12 to 21:18) | 0 of 3 (18:47 to 18:49) | 0 of 3 (17:18 to 17:19) |
| narrai | 0 of 3 (12:26 to 14:48) | 0 of 3 (9:49 to 10:23) | 0 of 3 (8:00 to 8:13) |
| narrai2 | 0 of 3 (12:58 to 14:40) | 0 of 3 (10:31 to 10:33) | 0 of 3 (8:01 to 8:06) |
| palkhed | 0 of 3 (10:34 to 10:35) | 0 of 3 (7:53 to 7:55) | 0 of 3 (6:01 to 6:02) |
| panipat_vanguard | 0 of 3 (11:43 to 11:56) | 0 of 3 (9:35 to 9:48) | 0 of 3 (7:53 to 7:57) |
| pataliputra | 0 of 3 (15:10 to 15:13) | 0 of 3 (11:22 to 11:24) | 0 of 3 (9:18 to 9:21) |
| ponda | 0 of 3 (14:42 to 14:46) | 0 of 3 (11:40 to 11:43) | 0 of 3 (10:09 to 10:12) |
| pratapgad | 0 of 3 (13:57 to 14:13) | 0 of 3 (11:23 to 11:32) | 0 of 3 (9:50 to 10:00) |
| purandar | 0 of 3 (11:56 to 13:42) | 0 of 3 (7:56 to 10:17) | 0 of 3 (6:13 to 7:02) |
| purandar1665 | 0 of 3 (11:40 to 15:27) | 0 of 3 (10:09 to 12:54) | 0 of 3 (7:21 to 7:33) |
| puri | 0 of 3 (15:58 to 15:58) | 0 of 3 (13:09 to 13:09) | 0 of 3 (11:24 to 11:24) |
| raichur | 0 of 3 (12:14 to 12:25) | 0 of 3 (9:13 to 9:17) | 0 of 3 (7:25 to 7:30) |
| ranthambore | 0 of 3 (14:30 to 14:40) | 0 of 3 (11:02 to 12:51) | 0 of 3 (10:02 to 10:16) |
| ranthambore_akbar | 0 of 3 (12:56 to 16:19) | 0 of 3 (9:04 to 9:28) | 0 of 3 (6:48 to 6:56) |
| salher | 0 of 3 (26:39 to 26:39) | 0 of 3 (21:15 to 21:15) | 0 of 3 (18:30 to 18:46) |
| seleucus | 0 of 3 (11:57 to 12:08) | 0 of 3 (9:32 to 9:43) | 0 of 3 (8:02 to 8:13) |
| sonpet | 0 of 3 (14:00 to 14:03) | 0 of 3 (11:28 to 11:32) | 0 of 3 (9:52 to 9:54) |
| stone | 0 of 3 (14:54 to 21:03) | 0 of 3 (12:23 to 13:23) | 0 of 3 (10:04 to 11:44) |
| tarain | 0 of 3 (10:52 to 14:17) | 0 of 3 (7:51 to 8:07) | 0 of 3 (6:14 to 8:42) |
| tarain2 | 0 of 3 (16:11 to 16:41) | 0 of 3 (12:37 to 13:13) | 0 of 3 (9:06 to 9:33) |
| threekings | 0 of 3 (14:14 to 15:48) | 0 of 3 (11:11 to 11:57) | 0 of 3 (5:52 to 6:16) |
| udayagiri | 0 of 3 (12:57 to 12:57) | 0 of 3 (10:08 to 10:08) | 0 of 3 (7:54 to 7:55) |
| umberkhind | 0 of 3 (19:34 to 19:34) | 0 of 3 (17:11 to 17:49) | 0 of 3 (6:42 to 9:27) |
| umrani | 0 of 3 (12:14 to 13:31) | 0 of 3 (9:24 to 10:35) | 0 of 3 (7:38 to 7:41) |
| vatapi | 0 of 3 (12:58 to 14:05) | 0 of 3 (10:28 to 10:31) | 0 of 3 (8:49 to 9:02) |
