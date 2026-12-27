# Thirteen battles with the mouse, Medium

Base: claude/wizardly-curie-rkbddg 4b19db6. The player: `tools/tests/slow_hand.cjs` on the real page, seeds 1 to 3, each battle with its village, whole troops, one order every few seconds. `TRACE=<type>` now writes where one unit stands, its life and who is near. Page faults: none.

| Battle | Before | Won at | After the mends | Won at |
|---|---|---|---|---|
| Gagron | 3 of 3 | 10:36-11:12 | 3 of 3 | 10:52-11:02 |
| Khatoli | 3 of 3 | 15:31-16:15 | 3 of 3 | 15:31-15:44 |
| The Second Day (hinduvat) | 3 of 3 | 14:47-14:54 | 3 of 3 | 14:45-14:55 |
| Mahoba | **1 of 3** | 13:11 | 3 of 3 | 14:44-18:15 |
| First Tarain | 3 of 3 | 9:22-9:35 | 3 of 3 | 9:18-9:25 |
| Second Tarain | 3 of 3 | 13:42-14:20 | not touched | |
| Palkhed | 2 of 3 | 11:16-11:53 | 6 of 6 | 11:12-12:31 |
| Bhopal | 3 of 3 | 10:47-12:17 | 5 of 6 | 10:33-11:45 |
| Vatapi | 3 of 3 | 14:09-14:55 | nothing changed | |
| Diwani | **1 of 3** | 17:00 | 3 of 3 | 15:41-18:14 |
| Kasahrada | 3 of 3 | 10:14-11:15 | nothing changed | |
| From the Edge | 3 of 3 | 14:20-16:08 | 3 of 3 | 14:38-23:01 |
| Narrai 2 | 3 of 3 | 10:23-12:37 | nothing changed | |

Three games are few: Palkhed won 2 of 3 and then lost 3 of 3 with only words changed, before its fault was found. Bhopal's one loss and the long games of From the Edge came after changes of words only.

What a person did not understand, and what was mended (`tools/jobs/mends/mouse_<battle>.patch`):

- **palkhed**: a fault. When the water carriers turned back, a guard who was striking kept his order to attack, although he counted as fled: he struck Peshwa Bajirao for ever, and nobody could strike him. Now he goes home. When the ride ends, the Peshwa stands beside the tents; on Easy and Medium the Nizam's men pitch them for 25 s before they attack. A message says to bring him away from there and keep him behind his men. The four water places carry their names.
- **mahoba**: on the way home nothing said which road was open. Now a goal names it, its villages and home are marked, and there is a warning when riders are close behind the king. The riders come later (Medium: first after 36 s instead of 18, then every 52 instead of 40; Easy: 40 instead of 24, 52 instead of 44).
- **diwani**: a letter that arrived took 40 s off the clock, and nobody said so. The message says it now, and on Medium it is 25 s. The lords argue 165 s instead of 135.
- **bhopal**: "Stay nearer to him!" and "Come away from there!" came within 5 s of each other. Both now speak of the two rings and no longer contradict each other. "He is out in 47 steps" is now "He escapes in 47 steps".
- **gagron**: "They are getting their breath back" did not say what to do: "Attack before they are rested". "Hold back your lances" and "His guard: 10 riders" are now "Beat them, but spare Sultan Mahmud himself" and "Beat his last guard".
- **khatoli**: "They are coming" now says from where: the east.
- **tarain**: the first goal said "Wound Muhammad of Ghor" while the messages said to hold the line. Until he charges it now says "Hold the ground".
- **pataliputra**: "Five more men have come to the camp" came about thirty times and hid the warnings; now at most every 90 s. The goal names the next village.
- **hinduvat**: clear, but whoever never went down to the camp never lost: fresh riders came again and again, for more than 25 minutes. Now the battle is lost when they come for the second time (Medium 21:49, Easy 24:00), and the first time a message warns of it. Its new last page is not spoken.
- **vatapi, kasahrada, narrai2**: clear as they are.
- **tarain2** (only reported): the button "Let them eat now" comes and goes many times in one game, and nothing says how long eating helps.

Still open: Diwani on Hard is won only 1 of 6 by the good practice player, and `crowd` wins on Medium (2 of 3); both were so before these mends. No orders loses in all thirteen on Medium.

The simple Palkhed plan was changed too: the Peshwa waits between two water places, as the message says, not at the ford.
