# Is every battle fought fully? 15 of 69 checked: **3 too short**, 2 short but right, 10 full (3 of these have a side door)

**The work goes on;** the other battles follow in this file.

How it was tested: `4e5652b` with the five patches of the queue (04, 08, 09, 10, 11) in this order; all fit without a clash. `tools/stamp.py` was not run, it only changes the marks for the browser. Every good plan of the practice players, Medium, seeds 1 to 3, no browser. For every enemy soldier it was noted when he came, whether he struck or was struck, and what became of him. Then the rules of each battle (`judge`) were read. 27 December 2026.

"Side door" means: in our runs the battle was fought fully, but the code allows a victory before everything has come. The practice player knows its plan well; a human may be slower or find other ways.

## Too short: what is missing, and the smallest mend

**Kasahrada (`kasahrada`)** Won 6 of 6, at 3:53 to 5:05.
- What happens: The wound of Muhammad of Ghor ends the battle, and the only condition is that the last column has COME. Whoever has wounded him by then wins in the very second in which it appears.
- The line: naiki.js:100 `if (T.came === HOST.length && (!G || G.fled || foes.length <= 5)) return done(…)`
- Missing: the last column of 24 men as the battle is written, and the closing of the narrow way, the heart of the story
- Mend: Let his men shield him, as in First Tarain (prithviraj.js, `sultan.hp = sultan.maxHp * 0.5`): his health does not fall below half before 60 seconds have gone by since the last column came and less than 40 of 100 of his men are left.
- Not checked: The victory at 2:45 is the known case of the job. The practice player does not walk into it: it closes the way and beats all three columns.

**The Uncle (`uncle`)** Won 3 of 3, at 6:03 to 6:08.
- What happens: The hunger that you bring about is the story, but it takes the whole army away. At the announced last march ("with all he has left") only Mangalesha and two elephants come, and the battle is over 32 to 38 seconds later.
- The line: pulakeshin_early.js:82 `const u = host.filter((o) => !o.def.hero && o.type !== 'elephant' …).pop(); if (u) { leave(g, u); …`: nothing stops it
- Missing: the fight with the uncle's army: 35 of its 38 men go home without a blow
- Mend: In line 82 let at most 20 go home: `if (T.his < 75 && g.time > T.gone && (T.left || 0) < 20)`. About 15 men then march with him, and hungry they are weak.
- Not checked: A player who feeds fewer villages meets more of the army. Whether the story wants the empty camp is for the owner to say.

**Three Kings (`threekings`)** Won 3 of 3, at 3:45 to 3:50.
- What happens: All three kings come and are met. But the third is wounded 16 to 21 seconds after he appears, his army runs with him, and the last riders have only just reached the gate: all 8 are alive and at the city when the victory comes.
- The line: samudragupta.js:104 `if (T.king.every((s) => s === 3)) return done('won', 'victory')`; line 72: a wounded king takes his whole army with him
- Missing: the last attack on the city gate, 8 riders
- Mend: Line 104: `T.king.every((s) => s === 3) && !foes.some((u) => u.band !== undefined)`. If the third army should also fight longer: the shield of First Tarain for each king until half of his men are down.

## All battles, worst first

"Won at" is counted from the beginning of the battle, without the time of the village. "Fought" is the share of the enemy's soldiers who struck somebody or were struck.

| Battle | Verdict | Won | Won at | Fought | Comes later | Why |
|---|---|---|---|---|---|---|
| Kasahrada (`kasahrada`) | **too short** | 6 of 6 | 3:53 to 5:05 | 95 to 100% | three columns at 45, 105 and 165 s (naiki.js, HOST); from 257 s on up to six bands with water while the narrow way is open | The wound of Muhammad of Ghor ends the battle, and the only condition is that the last column has COME. Whoever has wounded him by then wins in the very second in which it appears. |
| The Uncle (`uncle`) | **too short** | 3 of 3 | 6:03 to 6:08 | 37 to 41% | riders every 36 s from 48 s on, up to 16 at a time; the march of the great army at 330 s at the latest, or when somebody comes near the tents | The hunger that you bring about is the story, but it takes the whole army away. At the announced last march ("with all he has left") only Mangalesha and two elephants come, and the battle is over 32 to 38 seconds later. |
| Three Kings (`threekings`) | **too short** | 3 of 3 | 3:45 to 3:50 | 96 to 100% | Achyuta 16 s, Nagasena 110 s, Ganapati 208 s, and 9 s after each a band of riders for a gate of the city | All three kings come and are met. But the third is wounded 16 to 21 seconds after he appears, his army runs with him, and the last riders have only just reached the gate: all 8 are alive and at the city when the victory comes. |
| From the Edge (`pataliputra`) | **full**, side door | 3 of 3 | 13:26 to 16:41 | 94 to 99% | bands for the villages all the time; half of the army when four villages are won; Bhaddasala with everything when all six are won and bread is short | Half of the army and then all of it came out in every run and was met. |
| The Kings of the Forest (`forestkings`) | **full**, side door | 3 of 3 | 3:39 to 3:41 | 94 to 94% | nobody comes from outside; five kings stand in their valleys, and the free ones hurry to the great king when he is attacked | All four smaller kings were met and won, and then the great one. |
| Kanchi (`kanchi`) | **full**, side door | 3 of 3 | 2:35 to 2:58 | 98 to 100% | Vishnugopa opens his gate when all three kings are decided; people who fetch a king who was kept, every 46 s | All three kings were beaten first, then Vishnugopa in the open. It is quick (about 3 minutes), but everybody fights. |
| The Hot Dish (`hotdish`) | **short but right** | 3 of 3 | 4:54 to 5:10 | 12 to 15% | the host out of three gates from 38 s on, without end; chariots at the latest at 125 s; trackers once in every hunt | The story says that this battle cannot be won, only survived. So most of the enemy never strikes a blow. The chariots and both troops of trackers did come and fight. |
| Five Hundred Elephants (`seleucus`) | **short but right** | 3 of 3 | 10:06 to 10:35 | 0 to 4% | seven tries at three crossings, one after another; the last at all three | All seven tries came. That hardly anybody strikes is the story: he has to see that the Samrat is too strong, and every dead man makes peace harder. |
| The Hydaspes (`hydaspes`) | **full** | 3 of 3 | 10:58 to 11:05 | 100 to 100% | five landings at 95, 170, 330, 480 and 640 s | All five landings were fought to the end. The last one lasted only 18 to 25 seconds, because your whole army is waiting there. |
| Kalinga (`kalinga`) | **full** | 3 of 3 | 22:42 to 23:09 | 86 to 91% | new men for the garrison every 30 s; a sally against the camp every 200 s from 230 s on | A siege of 23 minutes with six to seven sallies. |
| Puri of the Western Sea (`puri`) | **full** | 3 of 3 | 2:51 to 3:02 | 100 to 100% | everybody comes out when the water rises behind you; boats with 7 men every 48 s until the harbour is taken | Every enemy group was met and beaten, and the great sally came. |
| The Narmada (`narmada`) | **full** | 3 of 3 | 6:38 to 6:41 | 72 to 73% | four days with nine columns, four of them tricks with a few riders | All real columns were met. Those never met are the tricksters, who ride back by plan. |
| Vatapi (`vatapi`) | **full** | 0 of 3 | never won | 100 to 100% | four blows by day (40, 112, 190, 268 s); by night Paranjothi, the fires and, if you are seen, 33 more | All four blows and the night came. The night raid is the story. |
| The Cousin (`gudapura`) | **full** | 3 of 3 | 5:43 to 9:10 | 100 to 100% | sorties from the gates from 34 s on; hired riders only for those who need more than 660 s | Every man of the enemy fought. The hired riders are the price of being slow, not a promised fight. |
| Mahoba (`mahoba`) | **full** | 3 of 3 | 5:48 to 9:29 | 77 to 83% | a foray, Udal a second time, Alha's foot, his guard, and riders after you on the way home | All acts came and were fought. The first riders of the pursuit reached somebody in one of three runs only: the way home takes less than a minute. |

## Side doors in battles that were fought fully

None of these was seen in a run; they follow from the code.

- **From the Edge (`pataliputra`):** chandragupta.js:245 `(!B && held >= 3)`: if Bhaddasala is wounded at his post before the city, three villages are enough, and neither the half nor the whole army ever comes out. Possible, not seen. Mend: his health stays at half or more until `T.out`. Not checked: Whether an ordinary army can get at him at his post was not played.
- **The Kings of the Forest (`forestkings`):** samudragupta_far.js:67: the great king alone decides. Whoever goes straight to him can win with "0 of 4" kings, while the others are still on the way. Possible, not seen. Mend: he cannot be wounded below half while a free king is still on the way to him. Not checked: The straight way was not played.
- **Kanchi (`kanchi`):** samudragupta_far.js:144 `if (V && T.out && V.fled)`: with the gate broken down early the city can be won while kings still sit in their camps; they do come to help. Possible, not seen. Mend: add `&& T.k.every((s) => s > 1)`. Not checked: The way with prisoners (keep) and the storm on the gate were not played.

## Not checked

- **Kalinga (`kalinga`):** Played with the practice player of `kalinga.mjs`, way `smart`.
- **Vatapi (`vatapi`):** The practice player lost all three runs in the night, so no victory was seen; the verdict is from the code.

## Every run

Each group of the enemy: second in which it came (0: there from the start), men who fought of all men, and what became of them at the end (k killed, f fled or yielded, h went home or was taken off the field, a still there). Soldiers at the end: ours / theirs.

| Battle | Plan, seed | End | At | Soldiers left | Groups |
|---|---|---|---|---|---|
| `hydaspes` | smart 1 | victory | 10:59 | 52 / 2 | 95: 3/3 3k; 170: 9/9 1f 8k; 331: 12/12 11k 1f; 480: 10/10 9k 1f; 641: 17/17 14k 2a 1f |
| `hydaspes` | smart 2 | victory | 10:58 | 46 / 2 | 95: 3/3 3k; 170: 9/9 1f 8k; 331: 12/12 11k 1f; 480: 10/10 9k 1f; 641: 17/17 14k 2a 1f |
| `hydaspes` | smart 3 | victory | 11:05 | 51 / 2 | 95: 3/3 3k; 170: 9/9 1f 8k; 331: 12/12 11k 1f; 480: 10/10 9k 1f; 641: 17/17 14k 2a 1f |
| `hotdish` | three 1 | victory, won | 5:10 | 20 / 191 | 38: 0/57 57a; 61: 0/21 21a; 62: 8/20 19a 1k; 83: 10/10 10k; 84: 0/18 18a; 106: 0/18 18a; 129: 0/18 18a; 152: 0/18 18a; 175: 0/21 21a; 190: 10/10 10k; 200: 0/1 1a |
| `hotdish` | three 2 | victory, won | 4:54 | 19 / 187 | 38: 0/57 57a; 61: 0/21 21a; 62: 12/20 20a; 83: 10/10 10k; 84: 0/18 18a; 106: 0/17 17a; 129: 0/17 17a; 152: 0/17 17a; 175: 0/20 20a; 190: 10/10 10k |
| `hotdish` | three 3 | victory, won | 4:55 | 18 / 187 | 38: 0/57 57a; 61: 0/21 21a; 62: 6/20 18a 2k; 83: 10/10 10k; 84: 0/18 18a; 106: 0/17 17a; 129: 0/17 17a; 152: 0/17 17a; 175: 0/20 20a; 190: 10/10 10k; 247: 0/1 1a; 264: 0/1 1a |
| `pataliputra` | edge 1 | victory, won | 13:26 | 106 / 0 | 0: 10/10 10k; 0: 11/11 11k; 0: 16/16 16k; 0: 20/20 20k; 0: 18/18 18k; 0: 22/22 22k; 0: 81/82 8h 74k; (54 more); 648: 1/1 1k; 657: 0/1 1h; 702: 1/1 1h; 711: 1/1 1h; 720: 1/1 1k; 738: 1/1 1h; 747: 1/1 1h |
| `pataliputra` | edge 2 | victory, won | 16:41 | 103 / 0 | 0: 10/10 10k; 0: 11/11 11k; 0: 16/16 16k; 0: 20/20 20k; 0: 18/18 18k; 0: 22/22 22k; 0: 82/82 7h 75k; (61 more); 882: 1/1 1k; 891: 1/1 1k; 900: 1/1 1k; 909: 1/1 1k; 918: 1/1 1h; 945: 1/1 1h; 954: 1/1 1h |
| `pataliputra` | edge 3 | victory, won | 14:55 | 109 / 0 | 0: 10/10 10k; 0: 11/11 11k; 0: 16/16 16k; 0: 20/20 20k; 0: 18/18 18k; 0: 22/22 22k; 0: 82/82 8h 74k; (62 more); 774: 1/1 1k; 783: 1/1 1k; 791: 1/1 1h; 801: 1/1 1h; 810: 0/1 1h; 819: 1/1 1k; 828: 1/1 1k |
| `seleucus` | show 1 | victory, won | 10:34 | 65 / 0 | 0: 0/5 5f; 78: 0/27 27f; 152: 0/27 27f; 212: 0/54 54f; 285: 0/27 27f; 364: 0/54 54f; 442: 0/54 54f; 546: 13/81 81f |
| `seleucus` | show 2 | victory, won | 10:06 | 63 / 0 | 0: 0/5 5f; 78: 0/27 27f; 141: 0/27 27f; 211: 0/54 54f; 281: 0/27 27f; 344: 0/54 54f; 422: 0/54 54f; 521: 0/81 81f |
| `seleucus` | show 3 | victory, won | 10:35 | 65 / 0 | 0: 0/5 5f; 78: 0/27 27f; 152: 0/27 27f; 211: 0/54 54f; 285: 0/27 27f; 365: 0/54 54f; 442: 0/54 54f; 545: 0/81 81f |
| `kalinga` | smart 1 | victory | 22:48 | 35 / 0 | 0: 28/40 13f 27k; 480: 1/1 1k; 480: 1/1 1k; 511: 1/1 1k; 511: 1/1 1k; 542: 1/1 1k; 542: 1/1 1k; (34 more); 1254: 1/1 1k; 1254: 1/1 1k; 1285: 1/1 1k; 1285: 1/1 1k; 1316: 1/1 1k; 1316: 1/1 1k; 1347: 1/1 1f |
| `kalinga` | smart 2 | victory | 23:09 | 32 / 0 | 0: 34/40 7f 33k; 480: 1/1 1k; 480: 1/1 1k; 511: 1/1 1k; 511: 1/1 1k; 542: 1/1 1k; 542: 1/1 1k; (36 more); 1285: 1/1 1k; 1285: 1/1 1k; 1316: 1/1 1k; 1316: 1/1 1k; 1347: 1/1 1f; 1378: 0/1 1f; 1378: 0/1 1f |
| `kalinga` | smart 3 | victory | 22:42 | 33 / 0 | 0: 31/40 10f 30k; 480: 1/1 1k; 480: 1/1 1k; 511: 1/1 1k; 511: 1/1 1k; 542: 1/1 1k; 542: 1/1 1k; (34 more); 1254: 1/1 1k; 1254: 1/1 1k; 1285: 1/1 1k; 1285: 1/1 1k; 1316: 1/1 1k; 1316: 1/1 1k; 1347: 0/1 1f |
| `threekings` | meet 1 | victory, won | 3:45 | 65 / 8 | 17: 27/27 1f 26k; 26: 6/6 6k; 111: 29/29 1f 28k; 120: 7/7 7k; 209: 29/29 21f 8k; 218: 4/8 8a |
| `threekings` | meet 2 | victory, won | 3:50 | 70 / 8 | 17: 27/27 2f 25k; 26: 6/6 6k; 111: 29/29 1f 28k; 120: 7/7 7k; 209: 29/29 4f 25k; 218: 8/8 8a |
| `threekings` | meet 3 | victory, won | 3:49 | 66 / 8 | 17: 27/27 1f 26k; 26: 6/6 6k; 111: 29/29 15f 14k; 120: 7/7 7k; 209: 29/29 11f 18k; 218: 8/8 8a |
| `forestkings` | paths 1 | victory, won | 3:41 | 43 / 41 | 0: 17/17 9a 8k; 0: 17/17 1f 11a 5k; 0: 14/15 12a 3k; 0: 18/18 9a 9k; 0: 48/54 28f 26k |
| `forestkings` | paths 2 | victory, won | 3:40 | 36 / 47 | 0: 17/17 13a 4k; 0: 17/17 1f 10a 6k; 0: 13/15 13a 2k; 0: 18/18 11a 7k; 0: 49/54 27f 27k |
| `forestkings` | paths 3 | victory, won | 3:39 | 32 / 41 | 0: 17/17 7a 10k; 0: 17/17 11a 6k; 0: 14/15 10a 5k; 0: 18/18 13a 5k; 0: 48/54 34f 20k |
| `kanchi` | mercy 1 | victory, won | 2:51 | 51 / 0 | 0: 23/23 9f 14k; 0: 25/25 3f 22k; 0: 17/19 15f 4k; 0: 41/41 19f 22k |
| `kanchi` | mercy 2 | victory, won | 2:58 | 63 / 0 | 0: 23/23 1f 22k; 0: 25/25 1f 24k; 0: 19/19 8f 11k; 0: 41/41 1f 40k |
| `kanchi` | mercy 3 | victory, won | 2:35 | 62 / 0 | 0: 23/23 11f 12k; 0: 25/25 1f 24k; 0: 18/19 16f 3k; 0: 41/41 38f 3k |
| `uncle` | feed 1 | victory, won | 6:06 | 87 / 2 | 0: 3/38 1f 35h 2a; 49: 4/4 4k; 85: 5/5 5k; 121: 5/5 5k; 157: 6/12 6h 6k; 193: 7/7 7k; 229: 8/16 8h 8k; 266: 3/8 8h; 302: 0/16 16h |
| `uncle` | feed 2 | victory, won | 6:03 | 88 / 2 | 0: 3/38 1f 35h 2a; 49: 4/4 4k; 85: 5/5 5k; 121: 5/5 5k; 157: 6/12 6h 6k; 193: 7/7 7k; 229: 8/16 8h 8k; 266: 8/8 8k; 302: 0/16 16h |
| `uncle` | feed 3 | victory, won | 6:08 | 86 / 1 | 0: 3/38 1f 35h 1a 1k; 49: 4/4 4k; 85: 5/5 5k; 121: 5/5 5k; 157: 6/12 6h 6k; 193: 7/7 7k; 229: 8/16 8h 8k; 266: 8/8 8k; 302: 0/16 16h |
| `puri` | ebb 1 | victory, won | 3:02 | 64 / 0 | 0: 15/15 15k; 0: 84/84 83k 1f; 70: 7/7 7k; 119: 7/7 7k |
| `puri` | ebb 2 | victory, won | 2:55 | 65 / 0 | 0: 15/15 15k; 0: 84/84 83k 1f; 70: 7/7 7k |
| `puri` | ebb 3 | victory, won | 2:51 | 74 / 0 | 0: 15/15 15k; 0: 84/84 83k 1f; 70: 7/7 7k; 119: 7/7 7k |
| `narmada` | watch 1 | victory, turned | 6:41 | 64 / 0 | 54: 0/4 4h; 67: 13/13 13k; 142: 10/10 10k; 153: 0/4 4h; 238: 0/4 4h; 245: 8/8 8k; 264: 12/12 8k 4h; 359: 0/4 4h; 367: 10/11 1f 9k 1h; 382: 0/4 4h |
| `narmada` | watch 2 | victory, turned | 6:38 | 64 / 0 | 54: 0/4 4h; 67: 13/13 13k; 142: 10/10 10k; 153: 0/4 4h; 238: 0/4 4h; 245: 8/8 8k; 264: 12/12 12k; 359: 0/4 4h; 367: 11/11 1f 10k; 382: 0/4 4h |
| `narmada` | watch 3 | victory, turned | 6:41 | 62 / 0 | 54: 0/4 4h; 67: 13/13 13k; 142: 10/10 10k; 153: 0/4 4h; 238: 0/4 4h; 245: 8/8 8k; 264: 12/12 6h 6k; 359: 0/4 4h; 367: 11/11 1f 10k; 382: 0/4 4h |
| `vatapi` | hold 1 | defeat, king | 7:26 | 3 / 41 | 0: 20/20 9k 11a; 40: 15/15 15k; 113: 13/13 13k; 113: 4/4 4k; 190: 14/14 14k; 190: 5/5 5k; 269: 8/8 8k; 269: 10/10 10k; 269: 8/8 8k; 350: 13/13 2a 11k; 368: 33/33 28a 5k |
| `vatapi` | hold 2 | defeat, king | 7:19 | 2 / 37 | 0: 20/20 14k 6a; 40: 15/15 15k; 113: 13/13 13k; 113: 4/4 4k; 190: 14/14 14k; 190: 5/5 5k; 269: 8/8 8k; 269: 10/10 10k; 269: 8/8 8k; 350: 13/13 3a 10k; 367: 33/33 28a 5k |
| `vatapi` | hold 3 | defeat, king | 7:42 | 5 / 19 | 0: 20/20 17k 3a; 40: 15/15 15k; 113: 13/13 13k; 113: 4/4 4k; 190: 14/14 14k; 190: 5/5 5k; 269: 8/8 8k; 269: 10/10 10k; 269: 8/8 8k; 350: 13/13 3a 10k; 368: 33/33 20k 13a |
| `kasahrada` | late 1 | victory, broken | 5:05 | 39 / 5 | 45: 14/14 14k; 105: 26/27 3a 24k; 165: 19/19 17k 2a |
| `kasahrada` | late 2 | victory, broken | 4:41 | 73 / 5 | 45: 14/14 14k; 105: 27/27 3a 24k; 165: 19/19 17k 2a |
| `kasahrada` | late 3 | victory, broken | 4:47 | 59 / 5 | 45: 14/14 14k; 105: 27/27 4a 23k; 165: 19/19 18k 1a |
| `kasahrada` | river 1 | victory, broken | 4:49 | 51 / 4 | 45: 12/14 12k 2a; 105: 26/27 2a 25k; 165: 19/19 19k |
| `kasahrada` | river 2 | victory, broken | 3:53 | 69 / 4 | 45: 14/14 14k; 105: 27/27 2a 25k; 165: 19/19 17k 2a |
| `kasahrada` | river 3 | victory, broken | 3:56 | 67 / 5 | 45: 14/14 14k; 105: 27/27 3a 24k; 165: 19/19 2a 17k |
| `gudapura` | trust 1 | victory | 5:43 | 31 / 0 | 0: 9/9 9k; 0: 8/8 8k; 0: 37/37 35k 2f |
| `gudapura` | trust 2 | victory | 9:10 | 9 / 0 | 0: 9/9 9k; 0: 8/8 5k 3f; 0: 37/37 34k 3f |
| `gudapura` | trust 3 | victory | 6:26 | 24 / 0 | 0: 9/9 9k; 0: 8/8 8k; 0: 37/37 35k 2f |
| `mahoba` | plan 1 | victory | 8:23 | 9 / 6 | 0: 14/14 14k; 0: 0/8 8f; 0: 48/48 3f 45k; 165: 11/11 11k; 245: 15/15 1f 14k; 423: 14/14 14k; 449: 6/16 16f; 491: 2/6 6a |
| `mahoba` | plan 2 | victory | 9:29 | 7 / 6 | 0: 14/14 14k; 0: 0/8 8f; 0: 48/48 6f 42k; 164: 11/11 11k; 314: 15/15 1f 14k; 492: 14/14 14k; 515: 0/16 16f; 557: 0/6 6a |
| `mahoba` | plan 3 | victory | 5:48 | 6 / 6 | 0: 14/14 14k; 0: 0/8 8f; 0: 48/48 2f 46k; 166: 11/11 11k; 246: 14/14 14k; 257: 10/10 1f 9k; 295: 4/16 16f; 337: 0/6 6a |
