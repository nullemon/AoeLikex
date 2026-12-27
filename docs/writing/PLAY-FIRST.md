# The first battle of every campaign, by real mouse, from the map on

Base: main line `318731d2`, the mends tried on `d5d45d5f`, and they also apply on `1811140e`. Real mouse events on the real page (`tools/tests/first_hand.cjs`): the board Campaigns, the map, the legend, the level, Begin, the story (on Easy one page is read, on Medium it is skipped), the battle **with its village**, the end page, the true story, Statistics, Next battle, and then the battle that has opened is chosen and must be ready to begin. One click costs 1.7 s of the battle, a new thought in the village 2 s.

**How far to trust it.** The hand is a script. It knows a plan from the practice players, so "won" means "can be won at this pace", not "a newcomer finds the plan". Most numbers are single matches. What a newcomer does not understand was judged from the texts, the pictures, and above all from the places where the hand itself did something wrong that a person would do too.

## Result

16 campaigns, 32 matches as asked, and 30 more to look into what went wrong or to try the mends.

| legend, battle | Easy | Medium |
|---|---|---|
| King Porus, The Hydaspes | won 15:21 | won 14:14 |
| Samrat Chandragupta Maurya, The Hot Dish | **lost 1:28**; with the leader sent along won 6:54 | **lost 1:11, 2:45**; with the leader sent along won 3 of 3, 7:07-7:14 |
| Samrat Ashoka, Kalinga | **open at 45:00**; with an earlier march won 7:16 | won 29:08, 22:39, **open at 45:01**; with an earlier march lost 6:31, **open at 45:00** |
| Samrat Samudragupta, Three Kings | won 13:07 | won 10:26 |
| Pulakeshin II, The Uncle | won 15:16 | won 14:12, 12:37 |
| Rani Naiki Devi, Kasahrada | won 12:33 | won 10:16 |
| Prithviraj Chauhan, The Cousin | won 10:29 | won 10:11 |
| Hammir Dev Chauhan, The First Siege | won 13:13 | won 11:00 |
| Emperor Krishnadevaraya, The First Year | won 16:13, 17:22, 18:28 | **lost 10:14, 10:14** (whole army at one camp after another); men at the roads as well: won 21:01, 16:56, **lost 13:33** |
| Maharana Sanga, Khatoli | won 18:27, 18:36 | won 15:56 |
| Rani Durgavati, Sultan Baz Bahadur | won 17:56 | won 15:41 |
| Maharana Pratap, Chittor | won 11:50 | won 11:26 |
| Chhatrapati Shivaji Maharaj, Purandar | won 16:02 | won 12:50 |
| Peshwa Bajirao, Palkhed | won 14:14 | won 11:22 |
| Sultana Chand Bibi, The Gap in the Wall | won 14:31 | won 12:13 |
| Padshah Akbar, Panipat: The Vanguard | **lost 3:26** (attacked at once); with a village won 13:22 | **lost 3:28** (attacked at once); with a village won 11:03, 11:25 |

The times include the village. No fault on the page in any match.

**Pages and buttons.** All 16 legends can be clicked, every Begin, Next and Skip works, every end page shows its true story or the button The history, every defeat has its "Next time", and after each of the wins the next battle was open, chosen and ready. The map, the panel and the story were also looked at in a window of 1366 x 768: nothing cut off or covered. Not looked at here: phones, the end pages in a small window, Hard.

## What a newcomer does not understand, worst first

1. **The Hot Dish: the leader stays behind at the gate, and nobody says so.** Chandragupta Maurya is not in the button Army, and a frame around the soldiers easily misses him. The others run into the woods, he stands before the elephants with Chanakya, and the battle is lost after 1:28. The page then said "Chanakya walks slowly. Send one rider to fetch him as soon as he falls behind", but he had not fallen behind. In our matches this alone decided it: sent along, 4 of 4 won. *Mended*: at 0:34 a message names him and says what to click, a click on it leads there; "Next time" now tells the two cases apart.
2. **Every battle with a village: whoever attacks early loses the time for building, without a warning.** When blows fall, the battle begins at once. At Panipat the hand rode at the guns after half a minute: 8 minutes of building were gone, the page said "Samrat Hemu is here", and even Easy was lost at 3:26. *Mended* for all of them: the first message ends with "Keep the army at home: the battle begins as soon as it attacks", and when it happens the message begins with "The first blows have fallen."
3. **Kalinga can stand still for ever.** In 3 of 7 matches nothing was decided after 45 minutes: either the army waits for more men than the limit of 60 people allows, while food piles up to 7000, or one failed attack is never made good. The goals do not change in all that time. *Partly mended*: the goals say when the men of Kalinga come out against the camp next, and "Next time" says to leave ten soldiers beside Samrat Ashoka there (he was struck down in the camp while the army was away). The rest is strength, see below.
4. **The First Year on Medium: the letters.** The message about the white rings on the roads comes 27 seconds after the battle begins, together with others, and whoever goes from camp to camp with everybody loses at 10:14, before even one camp has fallen. "Next time" says the right thing. No mend, a proposal below.
5. **The statistics said something untrue.** After the won Hot Dish: "Chandragupta Maurya. Badly wounded and carried away", although he had reached the hills unhurt. *Mended* for every battle in which a leader leaves the field in safety. Chanakya was counted as "Villagers at most: 1". *Mended.*
6. **A name was cut off in the statistics**: "King Mangalesh". *Mended*: it stands in two lines.
7. **After the last battle of a campaign the map led nowhere**: the same battle again, with Begin (King Porus, Samrat Ashoka, Rani Naiki Devi: already after the first). *Mended*: when all battles of a legend are won, the map of all legends opens, with "All won" at this one.
8. **Goals that name a state and not what to do.** The Hot Dish: "22 men, 22 open" is now "22 in sight", and "Go to the first woods" stands there from the first second and not after 24. Panipat: "elephants fresh" is now "elephants fresh, keep away", then "losing their breath, wait", then "tired, ride at them". The Uncle: "Villages fed: 0 of 7" is now "Carts to the villages: 0 of 7". *Mended.*
9. **What cannot be done in time.** Except for the points above nothing was too fast. Chittor gives the least time before the enemy comes (1:26 on Easy, 1:06 on Medium), but the village goes on beside the fight, and that was enough.

## Mends

In `tools/jobs/mends/`, independent of each other, in any order: `first_village.patch` (point 2), `first_hotdish.patch` (1, 8), `first_kalinga.patch` (3), `first_uncle.patch`, `first_panipat_vanguard.patch` (8), `first_pages.patch` (5, 6, 7).

No strength is changed. For The Hot Dish that was measured: 24 matches of the practice player, three levels, four plans, before and after: the same end to the second. Seen on the page after the mend: the message and the new "Next time" of The Hot Dish, the right line in the statistics, the whole name, the map of all legends after Kasahrada, the new goals of Panipat, the new first message. The Uncle was looked at with a longer wording that needed two lines; the shorter one is not seen on the page. Tests: texts, nexttime, tally, played, campmap, names all well; panipat_vanguard, khatoli, uncle and chittor on Hard still won by the practice player.

## Proposals for strength, nothing changed

- **Kalinga, room for people: 60 to 80.** All the other first battles with a village have between 75 and 100 in our matches. With 16 villagers only 43 soldiers fit in, among them the elephants. On Easy also `SALLY` 200 to 260 seconds, so that a beaten army can come back.
- **The First Year, Medium: the first quarrel lasts longer.** The lords agreed 3:57 after the battle had begun. One minute more would be time to finish the first camp; or the message about the white rings already while the village is built.
- **The level at the first visit.** Medium is chosen before the player has done anything. Easy, until the first battle is won, would suit who comes new; "Good to begin with" at two legends points the same way.

## To repeat

`SHOTS=<folder> PORT=<port> LEVEL=easy SEED=1 node tools/tests/first_hand.cjs <legend> <practice file> <plan>`, for example `sanga sanga_play.mjs line`, `chandragupta hand_plans_c.mjs leader`, `ashoka ashoka_play.mjs size=38`. `SCREEN=1` looks at the pages only.
