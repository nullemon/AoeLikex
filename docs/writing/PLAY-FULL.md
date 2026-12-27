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

# Second lot, base fe498c6f

## The Pass (Pavankhind): proved (`full_pavankhind.patch`)

| | Before | Now |
|---|---|---|
| Good plan, Medium | 5:08 | 6 of 6 in 8:08 |
| Mouse, Medium | not measured | **2 of 3**, 8:17 and 8:26 |
| Good plan, Easy and Hard | | 2 of 2 and 3 of 3 |
| No orders | lost | 0 of 6 (1:21 to 2:11) |
| In front of the pass instead of in it | lost | 0 of 4 |

- **Longer, not harder:** the way to Vishalgad takes 8 minutes instead of 5. It is still told as three attacks; the first two have one small rank more, and ranks follow each other after 17 seconds instead of 13. On Easy and Medium each rank has a fifth fewer men.
- **Side door closed:** the third attack waited until the second was nearly beaten, while the clock ran on. So whoever fought slowly could hear the guns without having met it. Now it comes after 30 seconds of waiting at the latest.
- **Two things that misled:** men recovered only inside a circle that nobody could see. Now rings on the land and the small map say "Rest here" and "The pass" (red while it stands open). The circle for resting is a little wider, and rest works faster on Easy and Medium.
- Because it takes longer, more may slip past (Easy 18, Medium 15, Hard 10 as before), and the pass may stand open longer in all (130, 115, 80 seconds).
- The three attacks and the guns are tradition: docs/campaigns.md, chapter 5. The lost game by mouse: 7 men lost, but nobody stood in the pass.

## Mohi: proved (`full_mohi.patch`)

- **Side door closed, and it was real:** before, whoever stormed Mohi at once won 1 of 2 on Medium, though four columns stood near. Now, when Mohi falls while columns are near, they see the fire and turn round, as the story says. Victory comes only when no column is left.
- Storming at once, Medium: 0 of 4. On Easy it still wins (9:57), but the columns have to be beaten too. Hard 0 of 1.
- Good plan: Medium 3 of 3 (about 12:20), Easy 2 of 2, Hard 2 of 2. Mouse **3 of 3** (12:22 to 12:26). No orders 0 of 3.

## Kolhapur: long and full enough; one thing mended (`full_kolhapur.patch`)

- With its camp it takes 10:01 to 12:48, and everyone who is promised comes and fights: both wings twice, the last squadron, the centre. No new stage.
- **Mended:** without orders two of two games on Medium did not end within 25 minutes. Now it gets dark 16 minutes after the battle begins, with a warning three minutes before.
- Good plan, Medium 6 of 6, Easy 2 of 2, Hard 2 of 4. Mouse **2 of 2** (11:24, 11:53). No orders: always lost, at the latest at 22:41 on Medium and 25:04 on Easy.

## A Night in Pune: short but right, left as it is

A raid by night: strike the Khan and be gone before the camp is awake. 3:30 with the good plan (3 of 3), 5:00 by mouse (1 of 3, on the older base). No orders 0 of 2. The sources tell of one more thing, torches on the horns of oxen to lead the pursuit astray. That would harm animals, so it stays out.

# Played by mouse as they are online (fe498c6f, Medium), nothing changed

| | Won | Games |
|---|---|---|
| Dewair | 1 of 3 | won 15:17; lost 9:23 and 9:08, both times Prince Amar Singh at post 4 |
| Pratapgad | 1 of 3 | won 14:32; lost 12:57 (Shivaji Maharaj) and 8:44 (too few men) |

Both are within three tries now; before this release it was 0 of 7 each. No fault on the page.
At Dewair the two defeats look alike. After post 3 the hand goes on to post 4 without a rest, and within a minute both leaders are wounded.

`tools/tests/land.mjs` reports the same faults with and without these patches (Ahmedabad and others).

# Third lot, base 351226df: four battles for the slow hand

All four files together were tested as one state. Mouse: `tools/tests/hand/slow.cjs`, Medium.

| Battle | Mouse before | Mouse now | Slow hand without a page | Good plan on Hard | No orders |
|---|---|---|---|---|---|
| Dewair (`mouse_dewair.patch`) | 1 of 3 | **4 of 4**, 14:46 to 15:22 | 4 of 4 | 3 of 6 (before 0 of 6) | lost on every level |
| Pratapgad (`mouse_pratapgad.patch`) | 2 of 3 on this base, 1 of 3 before | **3 of 4**, 13:42 to 14:49 | 3 of 3 | 3 of 3 | lost on every level |
| A Night in Pune (`mouse_pune.patch`) | 0 of 3 | **4 of 5** on 6fcecef2, 3:43 to 4:13 | not played | 3 of 3 | lost |
| Mohi on Easy (`full_mohi_easy.patch`) | | not played | waiting 3 of 3 (14:40); storming **0 of 8** (before 1 of 1) | | |

## Dewair: the town stood on the wrong side of the hills
- **Cause:** the wide country put the town behind a ridge. Every soldier trained there walked 200 tiles round the hills, alone, past the last and strongest post. They died there one by one, woke post 4 and called the riders from the plain before post 2 was taken.
- **Mend:** a hill path over the lowest place of the ridge (`tools/geo/places/dewair.json`, land made anew with `land.py` and `bigland.py`; without the path they give exactly the old file). The way is 41 tiles now. The tool also finds a level place for the town, which it had not found before. The path is ours, and docs/places/dewair.md says so.
- **The Prince:** on horseback he was there before the men on foot and met 31 enemies alone. New in `kit.js`: `among()`. A leader sent forward waits (25 seconds at the most) until some of his men are in front of him. When badly hurt he stays behind if the whole army is sent. An order for him alone is obeyed. Not on Hard.
- I looked at all 69 battles for the same flaw. No other way from town to army is long. At Pataliputra the straight way passes 3 to 5 tiles from an enemy (not looked into).

## Pratapgad
- At the gun all five bands run down to the nearest part of the camp. Before, each lay still until it was ordered.
- When the reserve comes, the gate of the fort is marked, ten men of the garrison stand there, and the Maharaj goes there himself if fewer than six men are near him. "Take him back to the fort" used to lead to an empty place.
- Because the bands run by themselves, the gun alone would have won on Easy. So the reserve on Easy is 0.9 instead of 0.7. The gun and nothing else: lost 9 of 9.
- The one defeat (12:24): 44 men stood in the empty camp while the reserve went for the Maharaj.
- "The Maharaj attacks alone" still wins on Easy and Medium, as before this patch: the army from the village joins in by itself.
- Uses `among()`: apply `mouse_dewair.patch` first.

## A Night in Pune
- All three games were lost on the way home, when every man had to be sent by hand through five lanes in the dark. Now whoever is near the Maharaj goes with him, the next lane is marked, and when he is out the others follow.
- Still short (3:30 to 4:30), as the story is. The practice player was changed to lead only the Maharaj home. Going home down the main street wins too, as before.
- Uses `among()`: apply `mouse_dewair.patch` first.
- **Since 71ab86ba** the practice player of Pune lost everywhere, the battle did not: it kept its own counter in `u.step`, which `js/room.js` now uses for stepping aside. The counter has its own name now; good plan 10 of 10 on all levels on 71ab86ba. Practice players and missions must not write to `step`, `place`, `veer`, `ease`, `since`, `calm`, `bend` or `slack` of a unit.

## Mohi on Easy
- Only the head of each column stands on the field, and an army of 66 men could beat that. On Easy the rest of the column now comes too when it turns round (8 riders and 5 Rajputs each).

## Played again after "own people make room"
Since 71ab86ba people of one side walk round each other. On that version, Medium, by mouse: Dewair **3 of 3** (14:20 to 15:07), Pratapgad **3 of 3** (13:20 to 15:12). Pune fell to 1 of 3 and was mended again:
- The panel went on saying "Open the old window" when it was open. In one game the men stood before it until morning. Now it says that the window is open and that all three bands are to go in.
- The practice player sent the bands back again and again, because in a crowd nobody stands exactly on the spot any more. It is less strict now.
- After that 4 of 5 on 6fcecef2. The one defeat (1:40): a watchman saw a hidden band before midnight.
