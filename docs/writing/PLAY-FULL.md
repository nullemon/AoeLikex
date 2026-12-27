# Battles fought fully

Base: `claude/wizardly-curie-rkbddg` at 32825ed3 (villages online). One patch for each battle: `tools/jobs/mends/full_<battle>.patch`.
Medium, unless something else is said. "Mouse" is `tools/tests/hand/slow.cjs`: the real page, one click in 1.5 seconds. Its plan is that of the practice player.

## Out of Panhala: proved

| | Before | Now |
|---|---|---|
| Good plan | 6 of 6 in 1:51 to 2:03 | 6 of 6 in 7:24 to 7:34 |
| One click for each palanquin, nothing else | not tried | 3 of 3 in about 6:55 |
| Mouse | 3:16, won once | **4 of 4**, 7:04 to 8:28 |
| Easy, good plan | | 4 of 4 in about 7:20 |
| Hard, good plan | | 4 of 4 in about 7:30 |
| Hard, one click for each palanquin | | 0 of 2 |
| No orders, four seeds on each level | | 0 of 12 won (morning, 9:00) |

- **New stage:** at the road the bearers change, and the pursuers catch up: the 20 riders who were fooled, then four troops of Siddi Masud, riders and foot soldiers in turn. Only when the last have come and are beaten does the Maharaj go on. 18 more Mavalas wait there on Medium (Easy 20, Hard 17), and men who are left alone beside the palanquin recover.
- **Source:** docs/campaigns.md, chapter 4 ("The pursuit was already on the road"; about 600 men went with him by the usual account) and chapter 5 (Siddi Masud and Fazl Khan as leaders of the pursuit). **Ours:** the number of troops, the place where they catch up, and that fresh bearers wait there.
- **B1:** a ring "Road to Vishalgad" on the land and on the small map. The distance is measured on foot. It says "by the shortest way", because it grows for whoever takes the longer valley.
- **B2:** while they are fooled, the riders bring Shiva Kashid to the tents in the south (guessed to be Siddi Jauhar's) and stay there, far from both ways. When the lie is found out all of them come back.
- **B5:** the bearers walk on by themselves when the enemies near them are beaten and a soldier is there. The panel says why they stand.
- **B6:** the escort guards its palanquin from the beginning and goes back to it when it has nothing to do. A palanquin without men is lost after 8 seconds (Easy 12, Hard 4; before: 3).
- **B7:** the cards and the names on the land say "Shivaji Maharaj" and "Shiva Kashid". The button that changes the palanquins changes the names too.
- **D3:** palanquins no longer count as villagers (js/tally.js, one word).
- Looked at in the browser: ring, small map, cards. No fault on the page. Saved and loaded in the middle: the same.
- Small thing left: the little picture in the army bar says only "Kashid", because js/ui.js shortens long names.

`tools/tests/played.mjs` shows 9 faults on this base with and without the patch: it does not know yet that Haldighati and Purandar open with a village.

## Salher: proved (`salher.patch`, not a new stage but a cured fault)

**The battle was to blame, not the hand.** A chase only ended 36 tiles from the camp. Whoever fled in a curve had the same riders behind him for minutes (seen from 10:08 to 14:47), and the rice ran out. Now every chase ends: 30 tiles from the camp (Easy 27, Hard 36), or after 55 seconds of galloping (Easy 45, Hard 110). Pursuers who never came far go back to their tents. The panel says how long: "Riders following Prataprao Gujar: 1 of 3. Their horses tire in 0:26".

| | Before | Now |
|---|---|---|
| Mouse, Medium | 0 of 5 (older base); 1 of 3 with a first try of this cure | **3 of 3**, 15:10 to 16:03 |
| Slow hand (village.mjs), Medium | not measured | 3 of 3 |
| Good plan, Medium | | 6 of 6, 14:03 to 14:25 |
| Good plan, Easy | | 2 of 2 |
| Good plan, Hard | 1 of 4 | 1 of 4, the same ends |
| No orders, all levels | | 0 of 7 (hunger) |
| Everybody at once, Medium | | 0 of 2 |

Not touched: on Hard the good plan is beaten twice already at 3:55 and 4:32. On Easy everybody at once wins (14:04 to 14:20). Both are the same without the patch.

**Afterwards, base fe498c6f: `salher_village.patch`, one line.** The early defeats on Hard had one cause. The ground meant for the town is too far away for the village kit, so a place was looked for, and on four of five seeds that was three steps from the enemy's tents (town 64, 69; guards 66, 67). The town shot at the guards, and that began the battle at 1:59, while the panel still promised 2:30 of peace. Now the village has a fixed place, the one it had by luck on Easy and Medium. Hard, good plan: 5 of 6 (12:22 to 13:18; before 1 of 4). Medium 2 of 2, Easy 1 of 1, no orders on Hard lost. I looked at all battles with a village: in no other does the town stand within 14 steps of an enemy.
