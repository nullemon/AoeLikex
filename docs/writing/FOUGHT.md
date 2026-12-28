# Is every battle fought fully? 69 of 69 checked: **15 too short**, 11 short but right, 43 full (22 of these have a side door)

**The most urgent:** in Udayagiri, Dewair and Umrani the last enemy appears and in the same second the battle is won. All three have the same fault as Kasahrada: the enemies are counted from a list made before the new men were put on the field. Each mend is one line. In Ahmednagar the last two or three of seven storms, and in Gogunda (Amber) the last attack, are left out in all three seeds of the good plan. In Khatoli, Khanwa, Hinduvat and The Uncle one ride straight at the leader wins within 32 to 43 seconds.

**How it was tested:** `4e5652b` with the five patches of the queue (04, 08, 09, 10, 11) in this order; all fit without a clash. Every good plan of the practice players, Medium, seeds 1 to 3, no browser, no saving and loading in between. For every enemy soldier it was noted when he came, whether he struck or was struck, and what became of him. Then the rules of each battle (`judge`) were read. In 19 battles a side door was also tried: after the village the whole army goes straight at the enemy leader (seeds 1 and 2). 27 December 2026.

**What this does not show:** the practice player knows its plan well; a human may be slower or find other ways. **No mend was tried,** they are proposals from reading the code.

"Side door" means: with the good plan the battle was fought fully, but the code allows a victory before everything has come.

**A fault in the practice player, not in the game:** `tools/tests/village_play.mjs:53` shifts the clock by the time of the village, and `village.js:119` shifts it again when the player presses a button. Timers set by a button then lie in the past; the night raid of `narrai2` became a day battle. In a private copy the player was repaired (`g.inBattle = true` around the call), and all affected battles were played again. Only `narrai2` and, a little, `kanchi` came out differently.

## Too short: what is missing, and the smallest mend

**The Road Up the Rock (`udayagiri`)** Won 3 of 3, at 8:26 to 9:14.
- What happens: When the road reaches the gate, Tirumala Rautaraya comes out with 15 to 40 men, and in the same second the battle is won. Nobody of them strikes a blow. This happens whenever the fort still has food (seeds 1 and 2). In seed 3 it was starved and opened without a fight, as the story says.
- The line: krishnadevaraya_sieges.js:114 `const host = all.filter((u) => u.gate && !u.fled)`: `all` is a list from the beginning of the second (line 53), so the men put on the field in line 111 are missing, `host` is empty, and line 115 calls that beaten
- Missing: the whole fight at the gate
- Mend: Line 113: `if (T.out && g.time > T.out) {`. The count then begins one second later, with everybody on the list.

**Dewair (`dewair`)** Won 6 of 6, at 5:27 to 5:32.
- What happens: The fourth and largest troop from the plain (about 12 men) appears, and in the same second the battle is won. It happens whenever the third troop is beaten by then, in every run so far.
- The line: pratap.js:414 `T.wave === 4 && !foes.some((u) => u.at === 4)`: `foes` is a list from the beginning of the second (line 365), without the troop of line 412
- Missing: the last troop of horsemen, about 12 men
- Mend: pratap.js:414: `!soldiers(g, 1).some((u) => u.at === 4)` in place of `!foes.some((u) => u.at === 4)`

**The Lake and the Seven (`umrani`)** Won 5 of 6, at 9:41 to 10:17.
- What happens: The last body, Bahlol Khan himself with about 20 men, appears, and in the same second the battle is won. **Seen in all five victories, with both good plans** (9:41 to 10:17). It happens whenever at most 5 men of the first four bodies are left by then.
- The line: shivaji_umrani.js:148 `T.wave >= ADVANCE.length && (!K || K.fled || alive_ <= 5)`: `alive_` is counted in line 146 from a list made at the beginning of the second (line 115), without the last body
- Missing: the last body: Bahlol Khan himself, his riders in the pass and the riders round the western hill
- Mend: shivaji_umrani.js:148: const now = soldiers(g, 1).filter((u) => u.way).length; if (T.wave >= ADVANCE.length && d > ADVANCE[4].t + 36 && now <= 5 && (!K || K.fled)) victory. It counts the men anew, gives the last body 30 s to arrive, and asks for both: Bahlol Khan beaten AND his men beaten.
- Note: In one run (`sunset`, seed 2) more than 5 of the earlier men were left, so the last body did fight, and the battle was lost. After the mend it may have to be made weaker. Straight at Bahlol Khan was tried twice and lost, because too many got past on the road.

**Kasahrada (`kasahrada`)** Won 6 of 6, at 3:53 to 5:05.
- What happens: The wound of Muhammad of Ghor ends the battle, and the only condition is that the last column has COME. **Seen:** whoever goes straight at him wins at 2:45, in the second in which the last column appears; none of its 19 men has fought, and 24 enemies still stand. With the practice player all three columns are beaten.
- The line: naiki.js:100 `if (T.came === HOST.length && (!G || G.fled || foes.length <= 5)) return done(…)`
- Missing: the last column of 24 men as the battle is written, and the closing of the narrow way, the heart of the story
- Mend: Let his men shield him, as in First Tarain (prithviraj.js, `sultan.hp = sultan.maxHp * 0.5`): his health does not fall below half before 60 seconds have gone by since the last column came and less than 40 of 100 of his men are left.

**Khatoli (`khatoli`)** Won 3 of 3, at 3:33 to 3:38.
- What happens: One wounded man ends the battle at any time. **Seen, both times:** everybody rides at Ibrahim Lodi at once, and the battle is won after 43 seconds with 10 and 6 men left. All four attacks appear together, and all of them run when he does. The good plan fights all four attacks.
- The line: sanga.js:94 (if (I && I.fled || !I) { if (!T.won) { T.won = g.time; ... for (const u of foes) { u.fled = true; } } })
- Missing: On the straight way: nearly the whole army of the Sultan. 91 of 95 left the field alive (seed 1).
- Mend: sanga.js, before line 94: `if (I && (T.wave < 4 || foes.length > 12)) { I.fled = false; I.hp = Math.max(I.hp, I.maxHp * 0.6); }`: the Sultan does not leave before the fourth attack has come and most of his men are beaten

**The Gap in the Wall (`ahmednagar`)** Won 3 of 3, at 4:06 to 4:46.
- What happens: The masons finish the wall before the storms are over, and a finished wall wins six seconds later. **Seen with the good plan in all three seeds:** the seventh storm, announced as "The last storm before the morning!", never came. In seeds 1 and 3 the sixth (27 men) turned back without a blow; in seed 2 the fifth (21 men) did, and the sixth never came either.
- The line: chandbibi.js:104 (if (T.up === T.cells.length) ... if (g.time > T.won + 6 && !T.in) return done('won', 'victory'))
- Missing: the last two or three of seven storms
- Mend: Two places. chandbibi.js:85: replace "if (c) {" by "if (c && (T.wave >= WAVES.length || T.cells.filter((q) => !at(q)).length > 1)) {" (the last hole is begun only when the last storm has come). chandbibi.js:94: replace "t > w.t" by "t > w.t * 0.75" (the last storm at 197 instead of 262, so that time is left before morning, NIGHT + 8 = 308). Not tried.
- Note: With the first change alone little time would be left before the morning, when the battle is lost. That is why there are two.

**Khanwa (`khanwa`)** Won 3 of 3, at 1:28 to 1:56.
- What happens: Babur's wound alone ends the battle, although both wings still stand. **Seen:** straight at him, and it is won after 35 seconds; 92 of 96 enemies run away, the guns still fire, the Maharana has not even been hit (that comes at 72 s), and the message is "The guns are silent!". A second try was lost. With the good plan everybody fights, but this greatest of battles lasts only 1:28 to 1:56.
- The line: sanga.js:477 (if (!T.guns || !Z || Z.fled) { ... if (g.time > T.won + 7) return done('won', 'victory'); })
- Missing: the wings, the guns, the wound of the Maharana
- Mend: sanga.js, before line 477: if (Z && (T.guns || !T.wings.some((w) => w.broken))) { Z.fled = false; Z.hp = Math.max(Z.hp, Z.maxHp * 0.6); }  and in 477: if (!T.guns && T.wings.some((w) => w.broken))

**The Guests (`hinduvat`)** Won 3 of 3, at 3:37 to 3:48.
- What happens: Ulugh Khan's wound ends the battle at any time. **Seen, both times:** straight down to his camp, and it is won after 38 and 39 seconds with 4 and 2 men left, while 84 enemies still stand. The trap shuts, but nobody has to come out of it. The good plan fights everything.
- The line: hammir.js:233 (if (!khan || khan.fled) { ... if (T.won > 5) return done('won', 'victory'); })
- Missing: attacks 2 and 3, and the whole plan of the height
- Mend: hammir.js, after line 177: if (khan && !last) { khan.fled = false; khan.hp = Math.max(khan.hp, khan.maxHp * 0.6); }  (he cannot be driven off before the third attack is beaten; when the fresh army has come, not before it is beaten too)

**The Stone (`stone`)** Won 3 of 3, at 2:54 to 7:28.
- What happens: Ulugh Khan is meant to get all his health back until Nusrat Khan has been hit (line 346). But one stone of your throwers takes so much at once that he flees before the refill. **Seen with the good plan:** in seed 1 the battle was won at 6:57 with 4 men against 443, and Nusrat Khan was unhurt.
- The line: hammir.js:346 `if (U && !U.fled && !mourn && U.hp < U.maxHp * 0.65)`: the word `!U.fled` lets him go
- Missing: the stone for Nusrat Khan, which is the heart of the story, and the ride out
- Mend: hammir.js:346: leave out `!U.fled &&` and write `U.fled = false; U.hp = U.maxHp;`
- Note: That it was a stone follows from the times of loading; the single blow was not recorded.

**Gogunda: The Hungry Winner (`gogunda_amber`)** Won 3 of 3, at 4:12 to 4:15.
- What happens: The last act does not come. The attack on the way out begins only when Man Singh passes within 9 tiles of one point on the northern road. **Seen with the good plan in all three seeds:** the army takes another way to the exit, meets nobody, and wins 20 to 23 seconds after the order. That most raiders only take the sacks and ride off is the story.
- The line: akbar.js:270 `if (!T.rear && M && far(M, spot(...PATHS[0].row.at(-2))) < 9)` and :277 `if (M && far(M, EXIT) < 9 && T.out >= own.length * 0.8)`
- Missing: the Maharana on the ridge and the attack on the way out
- Mend: Line 270: `!home(M)` in place of `far(M, spot(...PATHS[0].row.at(-2))) < 9`: the attack begins as soon as Man Singh has left the town, by any gate. Line 277: add `&& T.rear && g.time > T.rear + 3 && !foes.some((u) => u.tail && !u.fled)` (the 3 seconds, so that the new men are on the list)

**Haldighati (`haldighati`)** Won 6 of 6, at 3:53 to 5:47.
- What happens: The way through the pass opens 148 seconds after the drums, but Man Singh with the whole centre comes only 230 seconds after them. **Seen, always with the plan `pass`:** won at 3:56 and 3:57 without the last column. With the plan `field` everything is fought (5:45). That the Maharana escapes is history; that he leaves before the main enemy has come is not.
- The line: pratap.js:114 (T.fresh > 1 && !T.way && g.time > T.drums + 148) and :118 (T.way && !T.won && far(P, HOME) < 5)
- Missing: the last column: Man Singh and the centre, 19 to 24 men
- Mend: pratap.js:114: replace "T.fresh > 1 && !T.way && g.time > T.drums + 148" by "T.fresh === FRESH.length && !T.way && g.time > T.drums + 260" (the last column has then been there for 30 s). Not tried.

**The Uncle (`uncle`)** Won 3 of 3, at 6:03 to 6:08.
- What happens: Two short ways. (1) The hunger that you bring about takes the whole army away: at the announced last march ("with all he has left") only Mangalesha and two elephants come, and it is over 32 to 38 seconds later. (2) Mangalesha's wound ends it at any time. **Seen:** straight at his tents, and it is won after 32 and 36 seconds.
- The line: pulakeshin_early.js:82 `const u = host.filter((o) => !o.def.hero && o.type !== 'elephant' …).pop(); if (u) { leave(g, u); …`: nothing stops it
- Missing: the fight with the uncle's army: 35 of its 38 men go home without a blow
- Mend: For (1) let at most 20 go home, line 82: `if (T.his < 75 && g.time > T.gone && (T.left || 0) < 20)`. For (2) before line 90: `if (M && !T.march) { M.fled = false; M.hp = Math.max(M.hp, M.maxHp * 0.6); }`
- Note: A player who feeds fewer villages meets more of the army. Whether the story wants the empty camp is for the owner to say.

**The Second Day (`narrai2`)** Won 6 of 6, at 2:52 to 4:47.
- What happens: By day the wound of Asaf Khan ends the battle, however many attacks have come. **Seen, both times:** won after 1:49, after the first of three attacks. The game itself calls for it: "They turn and run. Follow at their heels!" The good plan `heels` also won once after two attacks (2:52). When the night raid stops all three guns, there is no day battle, and that is the story.
- The line: durgavati.js:360 (if (day && (T.gone >= 3 || (A && A.fled))) { T.won = g.time; ... })
- Missing: attacks 2 and 3, the wound of the prince and the rising river
- Mend: durgavati.js:357: if (A && (!led(g) || (T.phase === 'day' && T.rush < 3))) { A.fled = false; A.hp = Math.max(A.hp, A.maxHp * 0.6); }
- Note: If the owner thinks that following at once is the clever plan of this story, this is "short but right".

**Baz Bahadur (`bazbahadur`)** Won 3 of 3, at 5:50 to 5:51.
- What happens: The first two attacks are always fought, and the good plan fights the third as well. But the wound of Baz Bahadur alone ends the third and greatest attack. **Seen in one of two tries:** straight at him, and it is over 22 seconds after it came; none of its 70 men has fallen, and 20 have not fought.
- The line: durgavati.js:92 (if (T.s === 'up' && (hp < T.hp * (last ? 0.22 : 0.3) || (last && !sultan) || (sultan && sultan.fled))))
- Missing: On the straight way: the third attack. 70 of 70 left alive, 20 of them had not fought.
- Mend: durgavati.js, before line 92: if (last && T.s === 'up' && sultan && hp > T.hp * 0.5) { sultan.fled = false; sultan.hp = Math.max(sultan.hp, sultan.maxHp * 0.5); }
- Note: The other try was lost.

**Three Kings (`threekings`)** Won 3 of 3, at 3:45 to 3:50.
- What happens: All three kings come and are met. But the third is wounded 16 to 21 seconds after he appears, his army runs with him, and the last riders have only just reached the gate: all 8 are alive and at the city when the victory comes.
- The line: samudragupta.js:104 `if (T.king.every((s) => s === 3)) return done('won', 'victory')`; line 72: a wounded king takes his whole army with him
- Missing: the last attack on the city gate, 8 riders
- Mend: Line 104: `T.king.every((s) => s === 3) && !foes.some((u) => u.band !== undefined)`. If the third army should also fight longer: the shield of First Tarain for each king until half of his men are down.

## All battles, worst first

"Won at" is counted from the beginning of the battle, without the time of the village. "Fought" is the share of the enemy's soldiers who struck somebody or were struck.

| Battle | Verdict | Won | Won at | Fought | Comes later | Why |
|---|---|---|---|---|---|---|
| The Road Up the Rock (`udayagiri`) | **too short** | 3 of 3 | 8:26 to 9:14 | 77 to 87% | Carriers with guards at 72 s and then every 40 s, always one more guard (krishnadevaraya_sieges.js:88-96). Stones from above from 60 s (81-83). At the end Tirumala Rautaraya comes out of the gate with his men (109-111). | When the road reaches the gate, Tirumala Rautaraya comes out with 15 to 40 men, and in the same second the battle is won. Nobody of them strikes a blow. This happens whenever the fort still has food (seeds 1 and 2). In seed 3 it was starved and opened without a fight, as the story says. |
| Dewair (`dewair`) | **too short** | 6 of 6 | 5:27 to 5:32 | 86 to 89% | Post after post; relief when the last beacon burns (pratap.js:444). After the fourth post four troops from the plain at +40, +115, +190, +265 (:410) | The fourth and largest troop from the plain (about 12 men) appears, and in the same second the battle is won. It happens whenever the third troop is beaten by then, in every run so far. |
| The Lake and the Seven (`umrani`) | **too short** | 5 of 6 | 9:41 to 10:17 | 69 to 99% | part 1: ten rushes for the water from 26 to 277 s, evening at 330 s (shivaji_umrani.js:13, :60, :71); part 2: truce, or the fight at sunset (:82-101); part 3, after the seven: five bodies at 12, 56, 102, 150 and 200 s, the last with Bahlol Khan and 5 riders round the western hill (:15, :137-141) | The last body, Bahlol Khan himself with about 20 men, appears, and in the same second the battle is won. **Seen in all five victories, with both good plans** (9:41 to 10:17). It happens whenever at most 5 men of the first four bodies are left by then. |
| Kasahrada (`kasahrada`) | **too short** | 6 of 6 | 3:53 to 5:05 | 95 to 100% | three columns at 45, 105 and 165 s (naiki.js, HOST); from 257 s on up to six bands with water while the narrow way is open | The wound of Muhammad of Ghor ends the battle, and the only condition is that the last column has COME. **Seen:** whoever goes straight at him wins at 2:45, in the second in which the last column appears; none of its 19 men has fought, and 24 enemies still stand. With the practice player all three columns are beaten. |
| Khatoli (`khatoli`) | **too short** | 3 of 3 | 3:33 to 3:38 | 100 to 100% | Attack 1 at 16 s; attacks 2, 3 and 4 each after 85 s, or 14 s after three quarters of the last one are beaten (sanga.js:75-81). In attack 4 the Sultan himself comes with 26 men and an elephant (28, 79). If somebody goes near his camp, all attacks come at once (74). | One wounded man ends the battle at any time. **Seen, both times:** everybody rides at Ibrahim Lodi at once, and the battle is won after 43 seconds with 10 and 6 men left. All four attacks appear together, and all of them run when he does. The good plan fights all four attacks. |
| The Gap in the Wall (`ahmednagar`) | **too short** | 3 of 3 | 4:06 to 4:46 | 79 to 80% | Seven storms at 16, 52, 92, 134, 178, 222, 262 s of the night (chandbibi.js:25, :94) | The masons finish the wall before the storms are over, and a finished wall wins six seconds later. **Seen with the good plan in all three seeds:** the seventh storm, announced as "The last storm before the morning!", never came. In seeds 1 and 3 the sixth (27 men) turned back without a blow; in seed 2 the fifth (21 men) did, and the sixth never came either. |
| Khanwa (`khanwa`) | **too short** | 3 of 3 | 1:28 to 1:56 | 100 to 100% | The Maharana is hit at 72 s at the latest (sanga.js:441). Riders on both flanks at 95 s, or when a wing is attacked (456-459). The reserve of 9 riders 18 s after a wing is attacked (455, 472). The wings ride out at 190 s (460). | Babur's wound alone ends the battle, although both wings still stand. **Seen:** straight at him, and it is won after 35 seconds; 92 of 96 enemies run away, the guns still fire, the Maharana has not even been hit (that comes at 72 s), and the message is "The guns are silent!". A second try was lost. With the good plan everybody fights, but this greatest of battles lasts only 1:28 to 1:56. |
| The Guests (`hinduvat`) | **too short** | 3 of 3 | 3:37 to 3:48 | 100 to 100% | Attack 1 at 24 s, attacks 2 and 3 each about 30 s after the last one ran (hammir.js:163, 182-187, 204). Riders of the trap when more than two men go down too early (206-207). Fresh army 125 s after the third attack, if Ulugh Khan is still there (198-200). | Ulugh Khan's wound ends the battle at any time. **Seen, both times:** straight down to his camp, and it is won after 38 and 39 seconds with 4 and 2 men left, while 84 enemies still stand. The trap shuts, but nobody has to come out of it. The good plan fights everything. |
| The Stone (`stone`) | **too short** | 3 of 3 | 2:54 to 7:28 | 29 to 88% | Attacks on the gate at 48 s and then every 62 s until Nusrat Khan is hit (hammir.js:286, 363). Nusrat Khan rides from 102 s (335). Men who climb over the mound when it is full (358-359). After he is hit: 28 men run out of the tents when more than five men come near (350). 110 s later both armies attack together (348, 363). | Ulugh Khan is meant to get all his health back until Nusrat Khan has been hit (line 346). But one stone of your throwers takes so much at once that he flees before the refill. **Seen with the good plan:** in seed 1 the battle was won at 6:57 with 4 men against 443, and Nusrat Khan was unhurt. |
| Gogunda: The Hungry Winner (`gogunda_amber`) | **too short** | 3 of 3 | 4:12 to 4:15 | 28 to 46% | six carts, each with 20 to 32 raiders from the woods; at 232 s the order to leave; on the way out Maharana Pratap on the ridge and about 24 of his men | The last act does not come. The attack on the way out begins only when Man Singh passes within 9 tiles of one point on the northern road. **Seen with the good plan in all three seeds:** the army takes another way to the exit, meets nobody, and wins 20 to 23 seconds after the order. That most raiders only take the sacks and ride off is the story. |
| Haldighati (`haldighati`) | **too short** | 6 of 6 | 3:53 to 5:47 | 100 to 100% | Front, left and right wing come by themselves at 100, 190, 270 (pratap.js:18-23). After the drums (40 s after the third group breaks, or at 480, :80) three fresh columns at +0, +110, +230 (:28-32, :85); the last is Man Singh with the whole centre | The way through the pass opens 148 seconds after the drums, but Man Singh with the whole centre comes only 230 seconds after them. **Seen, always with the plan `pass`:** won at 3:56 and 3:57 without the last column. With the plan `field` everything is fought (5:45). That the Maharana escapes is history; that he leaves before the main enemy has come is not. |
| The Uncle (`uncle`) | **too short** | 3 of 3 | 6:03 to 6:08 | 37 to 41% | riders every 36 s from 48 s on, up to 16 at a time; the march of the great army at 330 s at the latest, or when somebody comes near the tents | Two short ways. (1) The hunger that you bring about takes the whole army away: at the announced last march ("with all he has left") only Mangalesha and two elephants come, and it is over 32 to 38 seconds later. (2) Mangalesha's wound ends it at any time. **Seen:** straight at his tents, and it is won after 32 and 36 seconds. |
| The Second Day (`narrai2`) | **too short** | 6 of 6 | 2:52 to 4:47 | 52 to 100% | Night: three guns with guards at 12, 70 and 128 s (durgavati.js:250, 291-295), 12 riders after each alarm (325-326). Day: attacks at 28, 95 and 165 s (250, 331), new men at the guns after each lost gun (311), the guns move into the valley at 235 s (338). | By day the wound of Asaf Khan ends the battle, however many attacks have come. **Seen, both times:** won after 1:49, after the first of three attacks. The game itself calls for it: "They turn and run. Follow at their heels!" The good plan `heels` also won once after two attacks (2:52). When the night raid stops all three guns, there is no day battle, and that is the story. |
| Baz Bahadur (`bazbahadur`) | **too short** | 3 of 3 | 5:50 to 5:51 | 87 to 89% | Attack 1 at 90 s, attack 2 at 185 s (13 of 42 men go round the ridge), attack 3 at 340 s with Baz Bahadur and 69 men, 9 of them round the ridge (durgavati.js:28-32, 79-83). If all four villages are visited, attack 3 comes 45 to 60 s after (75, 93). | The first two attacks are always fought, and the good plan fights the third as well. But the wound of Baz Bahadur alone ends the third and greatest attack. **Seen in one of two tries:** straight at him, and it is over 22 seconds after it came; none of its 70 men has fallen, and 20 have not fought. |
| Three Kings (`threekings`) | **too short** | 3 of 3 | 3:45 to 3:50 | 96 to 100% | Achyuta 16 s, Nagasena 110 s, Ganapati 208 s, and 9 s after each a band of riders for a gate of the city | All three kings come and are met. But the third is wounded 16 to 21 seconds after he appears, his army runs with him, and the last riders have only just reached the gate: all 8 are alive and at the city when the victory comes. |
| From the Edge (`pataliputra`) | **full**, side door | 3 of 3 | 13:26 to 16:41 | 94 to 99% | bands for the villages all the time; half of the army when four villages are won; Bhaddasala with everything when all six are won and bread is short | Half of the army and then all of it came out in every run and was met. |
| The Kings of the Forest (`forestkings`) | **full**, side door | 3 of 3 | 3:39 to 3:41 | 94 to 94% | nobody comes from outside; five kings stand in their valleys, and the free ones hurry to the great king when he is attacked | All four smaller kings were met and won, and then the great one. |
| Kanchi (`kanchi`) | **full**, side door | 3 of 3 | 2:37 to 3:04 | 99 to 100% | Vishnugopa opens his gate when all three kings are decided; people who fetch a king who was kept, every 46 s | All three kings were beaten first, then Vishnugopa in the open. It is quick (about 3 minutes), but everybody fights. |
| The First Year (`diwani`) | **full**, side door | 3 of 3 | 7:47 to 8:28 | 79 to 80% | Five camps stand from the start (krishnadevaraya.js:53-57). Riders with letters 5 s after a camp is attacked (93-95); help from the neighbours (100-101). The Sultan rides out when Bidar is attacked (114). When he is wounded all others fall back to Kovilkonda, with 8 new men (123). Fresh men come out of the gate there 90 s later and then every 60 s (126). | Whoever is not beaten in his camp stands at Kovilkonda and must be beaten there. So no army is left out, except the one lord who packs and goes home, as Timmarasu's plan says. |
| Raichur (`raichur`) | **full**, side door | 3 of 3 | 3:23 to 4:30 | 96 to 100% | More men cross the river after the first volley, every 55 s, as long as guns stand (krishnadevaraya_sieges.js:392). The whole line comes forward at 130 s if nobody attacks (390-393). Second act: the fort, 20 s after the rout (404). Horsemen ride out of the gate 30 s later, up to three times (408). | The field battle must be won with all ten guns, then the fort must be won as well. |
| Bayana (`bayana`) | **full**, side door | 3 of 3 | 4:50 to 4:53 | 100 to 100% | Dust at 14, 58, 66, 168, 174 and 232 s; riders 17 s after each, two of the six are only wind (sanga.js:302, 339-346). The garrison comes out at 106 s and 246 s (302, 350). Last relief: Abdul Aziz with 21 riders at about 249 s. | Every relief and both sallies must have come before the victory, and the second sally must be beaten. |
| Mohi (`mohi`) | **full**, side door | 3 of 3 | 6:06 to 6:07 | 45 to 50% | No new enemy comes. Four columns stand on the plain and leave at 78, 156, 234, 312 (pratap.js:287); the stockade is closed later (:299). Three patrols | The story is to wait until the columns have gone and then to take the post. The post must be beaten completely. |
| The Last Hunt (`lasthunt`) | **full**, side door | 3 of 3 | 6:31 to 6:40 | 53 to 53% | Three columns search the hills; a beaten one is replaced after 70 s (pratap_sieges.js:343-344). When Jagannath goes home the second act begins: Udaipur and Gogunda (:359-362) | Both acts must be done. To avoid the columns is the plan of the story. |
| Palkhed (`palkhed`) | **full**, side door | 3 of 3 | 5:27 | 91 to 96% | Parties for water every 26 s from 24 s after the camp (bajirao.js:80), one great last party when 72% of the thirst is reached (:81) | The ride and the ring must both be done. But the last great party leaves at most 50 s before the end, and the clock does not wait for it. |
| The Ring Around the Ring (`jaitpur`) | **full**, side door | 3 of 3 | 3:42 to 4:09 | 86 to 87% | Grain carts every 38 s from 70 (bajirao.js:201), sorties every 54 s from 88 (:205), Qaim Khan with fresh troops at 180 (:190) | The victory asks for the fort, the son and the hunger, so no part can be left out. |
| Bhopal (`bhopal`) | **full**, side door | 3 of 3 | 4:08 to 4:09 | 78 to 85% | Grain trains every 27 s from 16 (bajirao.js:413), sortie at 92 (:426), the Nizam marches out at 175 or when the food is below 20% (:427), riders from the square every 38 s (:441) | Both acts come, and the march lasts at least about 90 s. Beating the guns by leaving them alone is the story. |
| Sonpet (`sonpet`) | **full**, side door | 3 of 3 | 4:58 to 5:02 | 100 to 100% | Three attacks by day at 14, 50, 84 (chandbibi.js:169), five bands in the night at 122 (:178), Rahim with fresh men at first light, about 250 (:196) | Day and night cannot be left out, and Rahim comes back with at least 80% health in the morning. |
| Panipat: The Vanguard (`panipat_vanguard`) | **full**, side door | 3 of 3 | 4:04 to 4:14 | 96 to 96% | Two wings with elephants at +46 and +112 after the guns (akbar.js:582), then the centre with Hemu (:605), who marches round the ravine 62 s later (:613) | Hemu cannot be hurt below 70% before both wings are beaten (:603), so all acts come. The arrow is the story. |
| Ranthambore: The Guns of Ran (`ranthambore_akbar`) | **full**, side door | 3 of 3 | 4:37 to 4:56 | 87 to 87% | Seven sallies at 26, 58, 92, 126, 160, 194, 228 (akbar.js:488) | The way, the guns and the long fire take most of the time of the sallies. The peace is the story. |
| Ahmadnagar: Prince Murad (`ahmednagar_murad`) | **full**, side door | 3 of 3 | 3:47 to 4:14 | 97 to 99% | Riders against the diggers at 20, 48, 78, 108, 138, but only while they dig (akbar.js:353), new guards when a storm is too long (:367), the three kingdoms 215 s after the breach (:381) | Several storms are needed before she offers terms, and the peace before the three kingdoms come is the story. |
| The Pass (`pavankhind`) | **full**, side door | 3 of 3 | 5:08 | 91 to 91% | three attacks at 18, 112 and 205 s, their ranks 13 s apart (shivaji_rain.js:107-111, :137-139); each waits until fewer than 6 enemies are left; 40 s after the last rank nine more men, again and again (:142) | The guns of Vishalgad end the fight; that is the story. |
| Purandar Again (`purandar1665`) | **full**, side door | 3 of 3 | 9:00 | 86 to 90% | storms from 34 s, every 34 s against the small fort, every 58 s against the great one, the last before 512 s (shivaji_storm.js:86-94); guns and Diler Khan only after Vajragad is lost (:49-53, :73); Kirat Singh 26 s after the great attack (:75) | The task is to hold until there is peace, and the storms go on almost to the end. |
| Sinhagad (`sinhagad`) | **full**, side door | 3 of 3 | 2:56 to 3:01 | 100 to 100% | the garrison wakes one by one within 30 s of the alarm (shivaji_sinha.js:76); the last stand at the hall 30 s after the gate is open or below 62 percent (:80); the last guards of Uday Bhan when he is below 55 percent (:108) | The gate, the leader and most of the garrison must all be dealt with. |
| The Hot Dish (`hotdish`) | **short but right** | 3 of 3 | 4:54 to 5:10 | 12 to 15% | the host out of three gates from 38 s on, without end; chariots at the latest at 125 s; trackers once in every hunt | The story says that this battle cannot be won, only survived. So most of the enemy never strikes a blow. The chariots and both troops of trackers did come and fight. |
| Five Hundred Elephants (`seleucus`) | **short but right** | 3 of 3 | 10:06 to 10:35 | 0 to 4% | seven tries at three crossings, one after another; the last at all three | All seven tries came. That hardly anybody strikes is the story: he has to see that the Samrat is too strong, and every dead man makes peace harder. |
| Dholpur (`dholpur`) | **short but right**, side door | 3 of 3 | 1:58 to 2:04 | 89 to 89% | The three camps stand from the start (sanga.js:136-141). The next general marches 50 s after the first camp is attacked, the third after 85 s (166, 169). All together at 150 s without a broken camp (175). The last camp packs for 70 s and then rides off (161, 170). Mian Husain fights only when somebody comes too near (177). | The story is to beat three camps one after another before they agree. All three must be broken. |
| Gagron (`gagron`) | **short but right**, side door | 3 of 3 | 1:27 to 1:40 | 100 to 100% | The second line of 19 men gets up at the tents when the first is beaten to 30% (sanga.js:243-247). Then the last ten riders of the guard (248). Asaf Khan with 7 riders of Gujarat comes 30 s after each new step (275). | The first line, the second line and the guard must be beaten before he can yield. To take him alive is the story itself. |
| Kumbhalgarh (`kumbhalgarh`) | **short but right**, side door | 6 of 6 | 6:43 to 8:34 | 51 to 55% | Storming parties each day (pratap_sieges.js:244), horsemen in the forest once the enemy knows (:250). Four guard posts stand in the forest; one is called away each morning (:236) | The plan of the story is to get away, not to beat the army. The siege need not be fought to its end. |
| Out of Panhala (`panhala`) | **short but right** | 3 of 3 | 1:59 to 2:03 | 33 to 33% | no waves; the riders of the ring (from the start) go to the palanquin that is found first (shivaji_rain.js:47-62), and look for the Maharaj when they see the trick (:54) | The story is an escape by night with a false palanquin; to get out without a great fight is the plan itself. |
| Umberkhind (`umberkhind`) | **short but right**, side door | 3 of 3 | 2:39 to 7:23 | 79 to 100% | no waves: five parts of one column walk into the gorge one after the other until the drums (shivaji_umber.js:52-56); then pushes every 42 s (:81) | The story says that the Maharaj need not kill this army, only make it understand where it is. Holding three places is the plan. |
| A Night in Pune (`pune`) | **short but right** | 3 of 3 | 3:10 to 3:35 | 50 to 60% | Shaista Khan with 4 guards 16 s after the house wakes on Medium (shivaji_pune.js:112); up to 9 bands from the camp, the first 12 s after the alarm, then every 22 s (:126); horsemen who close the road after Shaista Khan is struck (:131) | A night raid: strike the Khan and be gone before the camp is awake. That is the story. |
| Sixty Men (`panhala1673`) | **short but right** | 3 of 3 | 5:15 | 16 to 18% | the houses wake after the first trumpets (shivaji_sixty.js:54) or a cry of the watch (:80); the commander and his guard 14 s after the trumpets or 45 s after a cry (:55, :80); the frightened come back 75 s after the last trumpet (:92) | Sixty men frighten a whole fort with trumpets: that most of the enemy runs without a blow is the story. The commander must still be beaten. |
| Ponda (`ponda`) | **short but right** | 6 of 6 | 9:54 to 10:05 | 54 to 55% | two sallies when the miners are half done with the bank and the ditch (shivaji_ponda.js:113); raids from the gate at 235, 330 and 425 s, only until the first man is on the wall (:121); the army of Bahlol Khan at 272 s on Medium (:128), held up by trees on the road | The story is a race: take the fort before Bahlol Khan is over the mountains. That his army does not fight is the plan, and if it arrives the battle is lost (:138). |
| The Last Ride (`lastride`) | **short but right** | 2 of 3 | 6:15 to 7:19 | 9 to 23% | Ranmast Khan with 15 riders when Sidhoji can hold no longer, 170 s on Medium (shivaji_last.js:69-70), new riders after that; the ring closes with 14 more riders 120 s after the Maharaj reaches the second rest or the second search begins (:83) | The story is an escape. To be at Patta before the ring closes is the plan. |
| The Hydaspes (`hydaspes`) | **full** | 3 of 3 | 10:58 to 11:05 | 100 to 100% | five landings at 95, 170, 330, 480 and 640 s | All five landings were fought to the end. The last one lasted only 18 to 25 seconds, because your whole army is waiting there. |
| Kalinga (`kalinga`) | **full** | 3 of 3 | 22:42 to 23:09 | 86 to 91% | new men for the garrison every 30 s; a sally against the camp every 200 s from 230 s on | A siege of 23 minutes with six sallies. |
| Puri of the Western Sea (`puri`) | **full** | 3 of 3 | 2:51 to 3:02 | 100 to 100% | everybody comes out when the water rises behind you; boats with 7 men every 48 s until the harbour is taken | Every enemy group was met and beaten, and the great sally came. |
| The Narmada (`narmada`) | **full** | 3 of 3 | 6:38 to 6:41 | 72 to 73% | four days with nine columns, four of them tricks with a few riders | All real columns were met. Those never met are the tricksters, who ride back by plan. |
| Vatapi (`vatapi`) | **full** | 0 of 3 | never won | 100 to 100% | four blows by day (40, 112, 190, 268 s); by night Paranjothi, the fires and, if you are seen, 33 more | All four blows and the night came. The night raid is the story. |
| The Cousin (`gudapura`) | **full** | 3 of 3 | 5:43 to 9:10 | 100 to 100% | sorties from the gates from 34 s on; hired riders only for those who need more than 660 s | Every man of the enemy fought. The hired riders are the price of being slow, not a promised fight. |
| Mahoba (`mahoba`) | **full** | 3 of 3 | 5:48 to 9:29 | 77 to 83% | a foray, Udal a second time, Alha's foot, his guard, and riders after you on the way home | All acts came and were fought. The first riders of the pursuit reached somebody in one of three runs only: the way home takes less than a minute. |
| First Tarain (`tarain`) | **full** | 3 of 3 | 2:37 to 2:42 | 100 to 100% | the wings and Muhammad of Ghor one after another; a second line of Ghurid riders when nearly half of the first has fallen; your own late clans | Everybody fought, the second line too. It is quick (about 2:40), and the clans come to your help only in the last seconds. |
| Second Tarain (`tarain2`) | **full** | 3 of 3 | 7:40 to 8:15 | 100 to 100% | archers from four sides at 12, 128 and 242 s; Muhammad of Ghor with his best riders at 356 s, the last at 430 s | All waves came, and every man fought. |
| The First Siege (`ranthambore`) | **full** | 3 of 3 | 4:32 to 4:42 | 67 to 75% | Machine 1 at 10 s, machine 2 at 98 s, machine 3 at 186 s, each with its own men (hammir.js:42, 73-75). Riders from the valley 13 s after somebody stands at a machine (108), again and again (109). New men to push a machine that stands still (89). | The third machine must have come and must be burnt, so no victory is possible before 186 s. At each machine the men around it must first be driven off. |
| The Last Gate (`lastgate`) | **full** | 3 of 3 | 5:38 | 64 to 70% | Attacks on the gate at 72 s and then every 74 s (hammir.js:418, 490). Tunnel at 140 s, then again 125 s after it is dealt with (485-487). Climbers when the ramp is full (460-461). Men who changed sides 45 s after the grain is gone, at about 300 s (474-482). | The rain is tied to three burnt ramps and to the clock, so everything has had time to come. The battle is to hold out until the rain. |
| The Eastern Gate (`kondavidu`) | **full** | 6 of 6 | 7:02 to 7:15 | 91 to 91% | Sorties from the western gate at 66 s and then every 48 s (krishnadevaraya_sieges.js:169, 213-217). Pay chests at 38 s and then every 48 s, from the second on with riders against them (196-197). More guards in the east when the party is seen (251) or when nobody is loud at the ditch (254). | Gold, night, the way round the hill and the fight at the hall must all come first. That a few men win through the small door is the story itself. |
| Narrai (`narrai`) | **full** | 3 of 3 | 3:45 to 3:58 | 95 to 98% | Five troops ride in one after another (durgavati.js:177). Those who did not follow come 24 s after the sign (183). 29 men on foot 9 s after the rout (203-206). Two more attacks 20 s and 76 s after the mouth is taken back (138, 213-217). | The riders, the men on foot and both last attacks must have come. The end is the evening, as the story says. |
| Chittor (`chittor`) | **full** | 6 of 6 | 10:20 | 75 to 98% | Storming parties twice a day for five days (pratap_sieges.js:105, at second 17 and 44 of each day; the last at about second 540); horsemen against those who go out by day (:114); trenches and gunpowder (:87-89) | Victory needs the full five days and nights, and the last storm comes about 80 seconds before it. It cannot come earlier. |
| Gogunda (`gogunda`) | **full** | 3 of 3 | 8:32 | 72 to 74% | A cart convoy every 43 to 54 s, from second 28 (pratap.js:189-196); from the fifth on sometimes two carts | The blockade is the battle, and it lasts at least 500 s. No act of the player makes it shorter, and eight carts that come through lose it. |
| Before Delhi (`delhi`) | **full** | 2 of 3 | 4:05 to 4:10 | 64 to 68% | First force when the banner was shown or at 145 (bajirao.js:308), Mir Hasan Khan 48 s after the first is beaten (:313), riders of the Wazir on the road as soon as he is beaten (:331), three armies 12 s later or at 285 (:326) | Both forces of the city must be beaten to about a third. To ride away from the three armies is the story. |
| The Ride to Gujarat (`ahmedabad_akbar`) | **full** | 3 of 3 | 3:59 to 4:02 | 96 to 99% | Four bodies from the start. The prince rides 20 s after the alarm (akbar.js:716), the Afghans at +40 or +74 (:718), Ikhtiyar-ul-Mulk at +46 or +156 (:720) | No victory before the last body has set out, and nearly all the enemy must be beaten. |
| Haldighati: Man Singh (`haldighati_amber`) | **full** | 3 of 3 | 4:30 to 4:42 | 100 to 100% | Scouts at 22 and again from 76 (akbar.js:73, :78), the charge at 170 at the latest (:80), Maharana Pratap 46 s later (:82), the last stand of the Jhala chief (:123) | Every act must come and must be beaten. That the Maharana gets away is history. |
| Purandar (`purandar`) | **full** | 3 of 3 | 3:55 to 3:58 | 62 to 64% | 3 attacks: the first 45 s after the start, then 32 s and 38 s after the one before is beaten (shivaji_hills.js:46); horsemen only if more than 2 of your men stand at the camp too early (:58) | The camp cannot be burnt before all three attacks have come and each has been brought down to 30 percent. |
| Pratapgad (`pratapgad`) | **full** | 3 of 3 | 3:15 to 3:16 | 90 to 94% | the escort of Afzal Khan stands from the start; the reserve from Wai 145 s after the signal gun (shivaji.js:88) | The reserve is one of the six parts, and a part that has not come yet does not count as beaten (:93). |
| Kolhapur (`kolhapur`) | **full** | 3 of 3 | 3:46 to 3:52 | 100 to 100% | each of the two wings comes back 62 s after it first falls back (shivaji_hills.js:152); the last squadron 28 s after the first wing is broken for good (:139) | Both wings must be beaten twice and the last squadron once before the centre can break. |
| Chakan (`chakan`) | **full** | 3 of 3 | 8:01 | 96 to 100% | storming parties from 50 s, every 62 s, after the mine every 48 s, the last before 455 s (shivaji_rain.js:232-236); the mine under the tower (:211-221), it always goes off, because only two tunnels can be stopped (:215); horsemen only if you go out (:229) | The task is to hold the fort for 53 days, and the last party has at least 25 s to reach the wall. |
| The Road from Surat (`dindori`) | **full** | 3 of 3 | 8:17 to 8:40 | 81 to 86% | 7 bands at 34, 88, 134, 184, 226, 270 and 318 s (shivaji_road.js:21-24), then one every 50 s (:95); guns and Daud Khan at 62 s (:87); Daud Khan attacks when 13 loads are safe (:89); then a band about every 70 s (:97) | Daud Khan attacks when 17 loads are still on the road, and they need about 160 s through the narrow pass. |
| Salher (`salher`) | **full** | 3 of 3 | 7:07 to 7:33 | 92 to 93% | three bodies of riders come back to the camp (shivaji_salher.js:82-86); after the camp is taken six bands at 18, 70, 122, 172, 216 and 217 s (:12, :103); then the post on the path (:43-44, :109) | The second act and the third are both locked behind the one before. |
| Vellore (`vellore`) | **full** | 3 of 3 | 7:29 to 7:31 | 71 to 71% | every night (70 s, then every 102 s) men come out against fields, towers or storehouse (shivaji_vellore.js:76-79); grain with archers every second night (:80, :82) | A siege by hunger and guns; without guns on the hills it cannot be won before the king calls the men away at 900 s (:53). |

## Side doors in the other battles

These follow from the code. Where it says "tried", the whole army went straight at the leader; the good plan never used the door.

- **From the Edge (`pataliputra`):** chandragupta.js:245 `(!B && held >= 3)`: if Bhaddasala is wounded at his post before the city, three villages are enough, and neither the half nor the whole army ever comes out. Possible, not seen. Mend: his health stays at half or more until `T.out`. Tried twice: straight at Bhaddasala, lost after 31 and 32 seconds.
- **The Kings of the Forest (`forestkings`):** samudragupta_far.js:67: the great king alone decides. Whoever goes straight to him can win with "0 of 4" kings, while the others are still on the way. Possible, not seen. Mend: he cannot be wounded below half while a free king is still on the way to him. Tried twice: straight at the great king, lost after 59 and 68 seconds.
- **Kanchi (`kanchi`):** samudragupta_far.js:144 `if (V && T.out && V.fled)`: with the gate broken down early the city can be won while kings still sit in their camps; they do come to help. Possible, not seen. Mend: add `&& T.k.every((s) => s > 1)`. Tried twice: straight at Vishnugopa, lost in the rain both times.
- **The First Year (`diwani`):** Not a door in play: one lord of five goes home without a fight, as the story wants. The Sultan's camp can be attacked first, but the others then stand at Kovilkonda and must be fought there. The plan "Sultan's camp first" was not played.
- **Raichur (`raichur`):** Small: Ismail Adil Shah flees at half his health; if all guns are taken too, his line runs even when most of it still stands (394). The fort still has to be won after that. Tried twice: straight at Ismail Adil Shah, lost after 62 and 73 seconds.
- **Bayana (`bayana`):** A mistake in the code: when Abdul Aziz himself gets INTO the fort he is taken off the field (367) and !A is true at line 376. The game says "Their standard is taken" and all his riders run away. His success counts as his defeat. The second sally must still be beaten. Tried twice: all at Abdul Aziz. Lost once, because the relief got into the fort. The other time the battle had no end: one man was left, and after 18 minutes there was neither victory nor defeat. That is a fault of its own.
- **Mohi (`mohi`):** A strong army from the village can strike at once, while columns still stand there. It loses only if the alarm fire has burnt 60 s (:310). If the post falls within that minute, the battle is won although the columns were never met or gone. Whether a post of this size can be beaten in one minute was not tried.
- **The Last Hunt (`lasthunt`):** If both towns are taken before Jagannath goes home, the battle ends in the second in which he goes (Bhamashah comes for nothing). The towns were fought for then, so this is small.
- **Palkhed (`palkhed`):** The last great party leaves at most about 50 s before the end, and the clock does not wait for it. Its way to the water, the filling and the way back take about as long, so a player who does not stop it is hardly punished.
- **The Ring Around the Ring (`jaitpur`):** Qaim Khan flees at 25% health, and then his whole troop goes back at once, also when it has not fought (:196). Tried twice: straight at Qaim Khan, won after 3:29 and 3:33, and 132 of 135 had fought.
- **Bhopal (`bhopal`):** The Nizam flees at 25% health. A large army that rides into the square and strikes only at him can end the march at once. Tried twice: straight at the Nizam, lost.
- **Sonpet (`sonpet`):** Rahim flees at 35% health, and then all his men run, also those who have not fought (:201). Tried twice: straight at Rahim, won after 4:24 and 4:26, and nearly everybody had fought.
- **Panipat: The Vanguard (`panipat_vanguard`):** The centre need not be beaten: 8 men within 9 steps of Hemu are enough, and bowmen can stand there without a fight. If a whole wing were killed in the 18 s before it sets out, w.n would be 0 and it could never count as beaten (:584, :599). Not tried.
- **Ranthambore: The Guns of Ran (`ranthambore_akbar`):** If the guns stand early, the last sallies do not come any more (:488, !T.offer).
- **Ahmadnagar: Prince Murad (`ahmednagar_murad`):** Quick digging spares the player the later riders: they come only while the men dig (:353). The game does not announce their number, so nothing promised is missing.
- **The Pass (`pavankhind`):** POSSIBLE: the third attack waits while 6 or more enemies live (:137, T.rank || foes.length < 6), but the 300 s go on. Whoever fights slowly can hear the guns before the third attack has come. the late third attack was not seen in a run, only read in the code
- **Purandar Again (`purandar1665`):** POSSIBLE, for a very strong player: if Vajragad is held to the end, the guns, Diler Khan and the fight at the great wall never come. Its storms grow each time (:88), so this is hard. whether the small fort can really be held for 540 s
- **Sinhagad (`sinhagad`):** POSSIBLE, small: if Uday Bhan falls before the last stand begins, his 3 last guards never come (:108 asks for T.stand).
- **Dholpur (`dholpur`):** After two broken camps the player can stand still: after 70 s the last camp rides off, its men leave the field (184), and this counts as the third broken camp (158). The game calls: "After them!", but nobody has to go. Standing still after two camps was not played.
- **Gagron (`gagron`):** The clock of the riders from Gujarat starts again with every step (T.t0 at lines 244, 248), so a quick player may never meet them. Their general "wants to wait", so the story allows it.
- **Kumbhalgarh (`kumbhalgarh`):** There is no earliest time: a player who rides west at once, by day, can win before the first storm if ten men come through between the guard posts. Whether a ride at once comes through was not tried.
- **Umberkhind (`umberkhind`):** POSSIBLE: courage falls while 5 men stand at each of the three places, also without a fight, at most about 1 point a second (:72); so peace can come about 75 s after the drums. a peace almost without a fight was not seen in a run, only worked out from the code

## Notes

- **Kalinga (`kalinga`):** Played with the practice player of `kalinga.mjs`, way `smart`.
- **Vatapi (`vatapi`):** The practice player lost all three runs in the night, so no victory was seen; the verdict is from the code.
- **First Tarain (`tarain`):** Tried twice: straight at Muhammad of Ghor, lost after 64 and 71 seconds. His shield works; it is the model for the mends above.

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
| `kanchi` | mercy 1 | victory, won | 2:46 | 45 / 0 | 0: 23/23 9f 14k; 0: 25/25 4f 21k; 0: 18/19 3f 16k; 0: 41/41 30f 11k |
| `kanchi` | mercy 2 | victory, won | 3:04 | 62 / 0 | 0: 23/23 1f 22k; 0: 25/25 1f 24k; 0: 19/19 15f 4k; 0: 41/41 12f 29k |
| `kanchi` | mercy 3 | victory, won | 2:37 | 63 / 0 | 0: 23/23 11f 12k; 0: 25/25 2f 23k; 0: 18/19 9f 10k; 0: 41/41 41f |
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
| `tarain` | hold 1 | victory | 2:37 | 53 / 0 | 0: 22/22 12k 9h 1f; 99: 10/10 8k 2h |
| `tarain` | hold 2 | victory | 2:42 | 56 / 0 | 0: 22/22 21k 1f; 98: 10/10 10k |
| `tarain` | hold 3 | victory | 2:40 | 57 / 0 | 0: 22/22 15k 6h 1f; 98: 10/10 9k 1h |
| `tarain2` | hold 1 | victory | 7:40 | 64 / 0 | 12: 4/4 4k; 12: 4/4 4k; 12: 4/4 4k; 12: 4/4 4k; 128: 4/4 4k; 128: 3/3 3k; 128: 2/2 2k; (3 more); 243: 2/2 2k; 243: 4/4 4k; 357: 8/8 1f 7k; 357: 1/1 1f; 357: 1/1 1k; 431: 2/2 2f; 431: 2/2 2k |
| `tarain2` | hold 2 | victory | 7:50 | 55 / 0 | 12: 4/4 4k; 12: 4/4 4k; 12: 4/4 4k; 12: 4/4 4k; 128: 3/3 3k; 128: 2/2 1f 1k; 128: 3/3 3k; 128: 4/4 4k; 243: 3/3 3k; 243: 3/3 2k 1f; 243: 3/3 3k; 243: 2/2 2k; 357: 8/8 1f 7k; 431: 2/2 2f; 431: 2/2 2k |
| `tarain2` | hold 3 | victory | 8:15 | 45 / 0 | 12: 4/4 4k; 12: 4/4 4k; 12: 4/4 4k; 12: 4/4 4k; 128: 2/2 2k; 128: 3/3 3k; 128: 3/3 3k; (3 more); 243: 2/2 2k; 243: 4/4 4k; 357: 9/9 1f 8k; 357: 1/1 1f; 357: 1/1 1k; 431: 2/2 2f; 431: 2/2 2k |
| `ranthambore` | sally 1 | victory, won | 4:42 | 53 / 38 | 0: 0/28 28a; 10: 17/17 1f 16k; 98: 20/20 1f 19k; 186: 24/24 1f 21k 2a; 189: 8/8 8k; 227: 8/8 8k; 263: 8/8 8a |
| `ranthambore` | sally 2 | victory, won | 4:32 | 49 / 36 | 0: 0/28 28a; 10: 17/17 1f 16k; 98: 20/20 1f 19k; 186: 24/24 1f 23k; 189: 8/8 8k; 227: 8/8 8k; 258: 3/8 8a |
| `ranthambore` | sally 3 | victory, won | 4:36 | 47 / 36 | 0: 0/28 28a; 10: 17/17 1f 16k; 98: 20/20 1f 19k; 186: 24/24 1f 23k; 189: 8/8 8k; 265: 1/8 8a |
| `hinduvat` | height 1 | victory, won | 3:43 | 72 / 0 | 0: 27/27 1f 26k; 25: 30/30 30k; 74: 19/19 19k; 128: 20/20 20k |
| `hinduvat` | height 2 | victory, won | 3:37 | 73 / 2 | 0: 27/27 1f 24k 2a; 25: 30/30 30k; 75: 19/19 19k; 128: 20/20 20k |
| `hinduvat` | height 3 | victory, won | 3:48 | 65 / 0 | 0: 27/27 1f 26k; 25: 30/30 30k; 75: 19/19 19k; 132: 20/20 20k |
| `stone` | lead 1 | victory, won | 6:57 | 4 / 443 | 0: 49/49 1f 48k; 0: 10/24 24a; 27: 5/5 5a; 49: 19/19 19k; 54: 1/1 1a; 111: 24/24 24k; 112: 1/24 23a 1k; (11 more); 315: 0/24 24a; 339: 0/24 24a; 351: 5/9 8a 1k; 361: 0/24 24a; 367: 4/9 8a 1k; 372: 1/39 39a; 379: 0/24 24a |
| `stone` | lead 2 | victory, won | 2:54 | 68 / 31 | 0: 49/49 1f 48k; 0: 8/24 1f 20a 2h 1k; 27: 3/5 5a; 49: 19/19 19k; 54: 1/1 1a; 111: 24/24 24k; 129: 5/5 5a; 136: 28/28 28k |
| `stone` | lead 3 | victory, won | 7:28 | 5 / 494 | 0: 48/49 1f 47k 1a; 0: 10/24 1f 14a 7k 2h; 27: 5/5 5a; 49: 19/19 19k; 54: 5/5 5a; 81: 2/2 2a; 111: 24/24 23k 1a; (13 more); 337: 0/24 24a; 355: 3/39 39a; 364: 0/24 24a; 391: 0/24 24a; 417: 0/24 24a; 433: 0/5 5a; 433: 0/52 52a |
| `lastgate` | hold 1 | victory, won | 5:38 | 52 / 50 | 0: 14/47 37a 10h; 0: 0/13 13a; 18: 4/4 4h; 72: 15/15 15k; 147: 19/19 19k; 221: 20/20 20k; 296: 24/24 24k; 302: 10/10 10k |
| `lastgate` | hold 2 | victory, won | 5:38 | 40 / 50 | 0: 2/47 37a 10h; 0: 0/13 13a; 18: 0/4 4h; 72: 15/15 15k; 147: 19/19 19k; 221: 20/20 20k; 296: 24/24 23k 1h; 302: 30/30 26k 4h |
| `lastgate` | hold 3 | victory, won | 5:38 | 62 / 50 | 0: 13/47 37a 10h; 0: 0/13 13a; 18: 3/4 4h; 72: 15/15 15k; 147: 19/19 19k; 221: 20/20 20k; 296: 24/24 24k; 302: 12/12 12k |
| `diwani` | posts 1 | victory, home | 7:47 | 78 / 0 | 0: 27/27 20k 7f; 0: 27/27 15f 12k; 0: 26/26 24k 2f; 0: 0/27 27f; 0: 29/29 8f 21k; 74: 0/2 2f; 187: 0/2 2f; 311: 1/1 1f; 439: 8/8 2f 6k |
| `diwani` | posts 2 | victory, home | 8:28 | 80 / 0 | 0: 27/27 21k 6f; 0: 27/27 13k 14f; 0: 26/26 22k 4f; 0: 0/27 27f; 0: 29/29 8f 21k; 74: 0/2 2f; 190: 1/2 2f; 317: 1/1 1f; 439: 8/8 3f 5k |
| `diwani` | posts 3 | victory, home | 7:50 | 76 / 0 | 0: 27/27 9f 18k; 0: 27/27 18k 9f; 0: 26/26 24k 2f; 0: 0/27 27f; 0: 29/29 7f 22k; 73: 1/2 2f; 187: 0/2 2f; 314: 0/1 1f; 442: 8/8 3f 5k |
| `udayagiri` | road 1 | victory, gate | 8:35 | 53 / 24 | 0: 0/5 5a; 72: 4/4 4k; 113: 5/5 5k; 153: 6/6 6k; 193: 7/7 7k; 193: 7/7 7k; 234: 8/8 8k; 274: 9/9 9k; 314: 9/9 9k; 354: 10/10 10k; 354: 3/10 9h 1k; 395: 11/11 8k 3h; 435: 12/12 12k; 475: 13/13 13k; 515: 0/19 19a |
| `udayagiri` | road 2 | victory, gate | 9:14 | 51 / 45 | 0: 5/5 5a; 72: 4/4 4k; 113: 5/5 5k; 153: 6/6 6h; 193: 7/7 7k; 193: 7/7 7k; 234: 8/8 8k; (3 more); 354: 10/10 10k; 395: 11/11 5k 3h 3f; 435: 12/12 12k; 475: 12/13 10h 3k; 516: 14/14 14k; 516: 12/14 14h; 554: 0/40 40a |
| `udayagiri` | road 3 | victory, hunger | 8:26 | 53 / 5 | 0: 0/5 5a; 72: 4/4 4k; 113: 1/5 4f 1k; 153: 6/6 6k; 193: 7/7 7k; 193: 4/7 4k 3h; 234: 5/8 5k 3h; 274: 9/9 9k; 314: 9/9 9k; 354: 10/10 10k; 354: 10/10 10k; 395: 11/11 11k; 435: 12/12 11k 1f; 475: 13/13 9f 4k |
| `kondavidu` | buttons 1 | victory, prince | 7:05 | 76 / 0 | 0: 11/22 14f 8k; 66: 7/7 7k; 87: 5/5 5k; 115: 8/8 8k; 135: 6/6 6k; 163: 9/9 9k; 184: 8/8 8k; 212: 11/11 11k; 232: 9/9 9k; 260: 13/13 13k; 309: 14/14 14k; 357: 14/14 14k |
| `kondavidu` | buttons 2 | victory, prince | 7:11 | 74 / 0 | 0: 11/22 14f 8k; 66: 7/7 7k; 87: 5/5 5k; 115: 8/8 8k; 135: 6/6 6k; 163: 9/9 9k; 184: 8/8 8k; 212: 11/11 11k; 232: 9/9 9k; 260: 13/13 13k; 309: 14/14 14k; 357: 14/14 14k |
| `kondavidu` | buttons 3 | victory, prince | 7:02 | 75 / 0 | 0: 11/22 14f 8k; 66: 7/7 7k; 87: 5/5 5k; 115: 8/8 8k; 135: 6/6 6k; 163: 9/9 9k; 184: 8/8 8k; 212: 11/11 11k; 232: 9/9 9k; 260: 13/13 13k; 309: 14/14 14k; 357: 14/14 14k |
| `kondavidu` | door 1 | victory, prince | 7:10 | 76 / 0 | 0: 11/22 14f 8k; 66: 7/7 7k; 87: 5/5 5k; 115: 8/8 8k; 135: 6/6 6k; 163: 9/9 9k; 184: 8/8 8k; 212: 11/11 11k; 232: 9/9 9k; 260: 13/13 13k; 309: 14/14 14k; 357: 14/14 4f 10k |
| `kondavidu` | door 2 | victory, prince | 7:13 | 76 / 0 | 0: 11/22 14f 8k; 66: 7/7 7k; 87: 5/5 5k; 115: 8/8 8k; 135: 6/6 6k; 163: 9/9 9k; 184: 8/8 8k; 212: 11/11 11k; 232: 9/9 9k; 260: 13/13 13k; 309: 14/14 14k; 357: 14/14 14k |
| `kondavidu` | door 3 | victory, prince | 7:15 | 76 / 0 | 0: 11/22 14f 8k; 66: 7/7 7k; 87: 5/5 5k; 115: 8/8 8k; 135: 6/6 6k; 163: 9/9 9k; 184: 8/8 5k 3f; 212: 11/11 11k; 232: 9/9 9k; 260: 13/13 13k; 309: 14/14 14k; 357: 14/14 14k |
| `raichur` | bait 1 | victory, flag | 4:21 | 67 / 0 | 0: 47/47 45k 2f; 0: 22/22 17k 5f; 84: 5/5 5k; 168: 4/4 4k; 207: 4/4 4k; 245: 4/4 4f |
| `raichur` | bait 2 | victory, flag | 4:30 | 80 / 0 | 0: 47/47 46k 1f; 0: 22/22 17k 5f; 84: 5/5 5k; 175: 4/4 4k; 213: 4/4 4k; 251: 4/4 4f |
| `raichur` | bait 3 | victory, flag | 3:23 | 86 / 0 | 0: 47/47 46k 1f; 0: 22/22 17k 5f; 84: 2/5 5f; 140: 4/4 4k; 178: 4/4 4k |
| `khatoli` | line 1 | victory, won | 3:33 | 48 / 0 | 0: 7/7 1f 6k; 17: 12/12 12k; 62: 20/20 20k; 111: 30/30 30k; 162: 26/26 25k 1f |
| `khatoli` | line 2 | victory, won | 3:36 | 31 / 0 | 0: 7/7 1f 6k; 17: 12/12 12k; 62: 20/20 20k; 108: 30/30 30k; 160: 26/26 26k |
| `khatoli` | line 3 | victory, won | 3:38 | 39 / 0 | 0: 7/7 1f 6k; 17: 12/12 12k; 62: 20/20 20k; 113: 30/30 30k; 164: 26/26 26k |
| `dholpur` | quick 1 | victory, won | 2:04 | 52 / 10 | 0: 28/28 5f 23k; 0: 29/29 7f 22k; 0: 26/26 4f 22k; 0: 0/10 10a |
| `dholpur` | quick 2 | victory, won | 1:58 | 54 / 10 | 0: 28/28 6f 22k; 0: 29/29 5f 24k; 0: 26/26 5f 21k; 0: 0/10 10a |
| `dholpur` | quick 3 | victory, won | 2:03 | 64 / 10 | 0: 28/28 7f 21k; 0: 29/29 7f 22k; 0: 26/26 4f 22k; 0: 0/10 10a |
| `gagron` | yield 1 | victory, won | 1:40 | 42 / 1 | 0: 44/44 1a 36k 7f; 41: 19/19 16k 3f; 76: 10/10 10k |
| `gagron` | yield 2 | victory, won | 1:27 | 52 / 1 | 0: 44/44 1a 36k 7f; 39: 19/19 18k 1f; 63: 10/10 10k |
| `gagron` | yield 3 | victory, won | 1:39 | 42 / 1 | 0: 44/44 1a 37k 6f; 39: 19/19 15k 4f; 75: 10/10 10k |
| `bayana` | roads 1 | victory, won | 4:52 | 52 / 0 | 0: 28/28 28k; 32: 7/7 7k; 84: 9/9 9k; 186: 11/11 11k; 250: 22/22 12f 10k |
| `bayana` | roads 2 | victory, won | 4:53 | 70 / 0 | 0: 28/28 28k; 32: 7/7 7k; 84: 9/9 9k; 186: 11/11 11k; 250: 22/22 1f 21k |
| `bayana` | roads 3 | victory, won | 4:50 | 58 / 0 | 0: 28/28 28k; 32: 7/7 7k; 84: 9/9 9k; 186: 11/11 11k; 250: 22/22 3f 19k |
| `khanwa` | wing 1 | victory, won | 1:56 | 33 / 0 | 0: 96/96 81k 15f; 19: 5/5 5k; 19: 5/5 3k 2f |
| `khanwa` | wing 2 | victory, won | 1:28 | 48 / 1 | 0: 96/96 60k 1a 35f; 19: 5/5 5k; 19: 5/5 5k |
| `khanwa` | wing 3 | victory, won | 1:35 | 56 / 0 | 0: 96/96 80k 16f; 19: 5/5 5k; 19: 5/5 2k 3f |
| `bazbahadur` | tour 1 | victory, won | 5:51 | 123 / 0 | 91: 26/28 16k 12f; 186: 36/42 29k 13f; 315: 60/70 34f 36k |
| `bazbahadur` | tour 2 | victory, won | 5:50 | 122 / 0 | 91: 27/28 16k 12f; 186: 34/42 31k 11f; 313: 61/70 29f 41k |
| `bazbahadur` | tour 3 | victory, won | 5:50 | 126 / 0 | 91: 27/28 11f 17k; 186: 37/42 31k 11f; 314: 60/70 31f 39k |
| `narrai` | lead 1 | victory, won | 3:45 | 74 / 0 | 0: 75/75 58k 17f; 0: 0/3 3f; 71: 29/29 29k; 111: 27/27 27k; 166: 34/34 34k |
| `narrai` | lead 2 | victory, won | 3:50 | 65 / 0 | 0: 75/75 58k 17f; 0: 0/3 3f; 78: 29/29 26k 3f; 116: 27/27 27k; 172: 34/34 34k |
| `narrai` | lead 3 | victory, won | 3:58 | 68 / 0 | 0: 70/75 59k 16f; 0: 0/3 3f; 83: 29/29 28k 1f; 123: 27/27 27k; 179: 34/34 34k |
| `narrai2` | heels 1 | victory, day | 2:52 | 87 / 0 | 24: 31/31 10f 21k; 53: 17/17 5f 12k; 88: 12/12 12k; 119: 22/22 15k 7f; 163: 0/12 12f |
| `narrai2` | heels 2 | victory, day | 4:04 | 70 / 0 | 24: 31/31 4f 27k; 53: 17/17 10k 7f; 88: 12/12 12k; 119: 22/22 9f 13k; 156: 12/12 12k; 189: 25/25 17k 8f |
| `narrai2` | heels 3 | victory, day | 4:04 | 62 / 0 | 24: 31/31 4f 27k; 53: 17/17 5f 12k; 90: 12/12 12k; 119: 22/22 13k 9f; 160: 12/12 12k; 189: 25/25 15k 10f |
| `narrai2` | night 1 | victory, night | 3:39 | 66 / 12 | 22: 8/9 1f 8k; 76: 5/12 7h 5k; 80: 10/11 1f 10k; 137: 12/13 1f 12k; 143: 1/12 11h 1k; 213: 0/12 12a |
| `narrai2` | night 2 | victory, night | 3:27 | 66 / 0 | 22: 8/9 1f 8k; 72: 0/12 12h; 80: 10/11 1f 10k; 137: 12/13 1f 12k; 143: 0/12 12h |
| `narrai2` | night 3 | victory, day | 4:47 | 97 / 0 | 22: 8/9 1f 8k; 80: 10/11 1f 10k; 94: 8/12 4h 8k; 137: 0/13 1f 12h; 160: 0/12 12h; 218: 8/15 8f 7k; 247: 17/17 10k 7f |
| `chittor` | hold 1 | victory | 10:20 | 2 / 10 | 0: 10/10 2a 8k; 0: 2/5 5a; 18: 4/4 4h; 44: 5/5 5k; 125: 5/5 3a 2k; 142: 7/7 7h; 168: 8/8 8k; 185: 15/15 15h; 266: 10/10 7k 3h; 292: 12/12 11k 1h; 304: 15/15 12h 3k; 390: 14/14 11k 3h; 416: 14/14 14h; 514: 17/17 7k 10h; 540: 18/18 16h 2k |
| `chittor` | hold 2 | victory | 10:20 | 2 / 11 | 0: 10/10 7k 3a; 0: 5/5 2a 3k; 18: 4/4 4h; 44: 5/5 5k; 142: 7/7 7h; 168: 8/8 8k; 266: 10/10 5k 5h; 292: 12/12 11k 1h; 298: 15/15 9h 6k; 372: 5/5 4k 1a; 390: 14/14 14k; 416: 14/14 14h; 496: 1/5 5a; 514: 17/17 16k 1h; 540: 18/18 18h |
| `chittor` | hold 3 | victory | 10:20 | 32 / 10 | 0: 10/10 10k; 0: 5/5 1a 4k; 18: 4/4 4h; 44: 5/5 5k; 68: 0/15 15h; 125: 5/5 5k; 142: 7/7 7h; (5 more); 317: 0/15 15h; 390: 14/14 14k; 416: 14/14 13h 1k; 443: 0/15 15h; 514: 17/17 17k; 540: 18/18 18h; 620: 0/5 5a |
| `chittor` | sally 1 | victory | 10:20 | 16 / 10 | 0: 10/10 9k 1a; 0: 5/5 2a 3k; 18: 4/4 4h; 44: 5/5 5k; 125: 5/5 2a 3k; 142: 7/7 7h; 168: 8/8 8k; 185: 15/15 15h; 266: 10/10 8k 2h; 292: 12/12 10k 2h; 372: 1/5 5a; 390: 14/14 14k; 416: 14/14 13h 1k; 514: 17/17 17k; 540: 18/18 17h 1k |
| `chittor` | sally 2 | victory | 10:20 | 2 / 15 | 0: 10/10 4a 6k; 0: 5/5 5k; 18: 4/4 4h; 44: 5/5 5k; 142: 7/7 7h; 168: 8/8 8k; 248: 5/5 4k 1a; (3 more); 372: 1/5 5a; 390: 14/14 14k; 408: 15/15 13k 2h; 416: 14/14 14h; 496: 1/5 5a; 514: 17/17 16k 1h; 540: 18/18 18h |
| `chittor` | sally 3 | victory | 10:20 | 9 / 14 | 0: 10/10 10k; 0: 5/5 5a; 18: 4/4 4h; 44: 5/5 5k; 68: 0/15 15h; 125: 5/5 5k; 142: 7/7 7h; (3 more); 266: 10/10 8k 2h; 292: 12/12 11k 1h; 390: 14/14 12h 2k; 416: 14/14 14k; 496: 5/5 2a 3k; 514: 17/17 17k; 540: 18/18 5a 13h |
| `haldighati` | field 1 | victory, field | 5:45 | 70 / 1 | 0: 59/59 58k 1a; 79: 17/17 17k; 189: 19/19 19k; 309: 24/24 24k |
| `haldighati` | field 2 | victory, field | 5:47 | 70 / 1 | 0: 59/59 58k 1a; 81: 17/17 17k; 191: 19/19 19k; 311: 24/24 24k |
| `haldighati` | field 3 | victory, field | 5:40 | 70 / 1 | 0: 59/59 58k 1a; 75: 17/17 17k; 186: 19/19 19k; 306: 24/24 24k |
| `haldighati` | pass 1 | victory, pass | 3:56 | 71 / 0 | 0: 59/59 58k 1f; 79: 17/17 17k; 189: 19/19 19k |
| `haldighati` | pass 2 | victory, pass | 3:57 | 72 / 0 | 0: 59/59 58k 1f; 81: 17/17 17k; 191: 19/19 19k |
| `haldighati` | pass 3 | victory, pass | 3:53 | 73 / 0 | 0: 59/59 58k 1f; 75: 17/17 17k; 186: 19/19 19k |
| `gogunda` | roads 1 | victory | 8:32 | 66 / 0 | 0: 13/24 13k 11f; 29: 3/3 3k; 84: 3/3 3k; 137: 3/3 3k; 190: 4/4 4k; 242: 4/4 4k; 292: 5/5 5k; 342: 5/5 5k; 391: 6/6 6k; 438: 5/5 5k; 485: 0/7 7f |
| `gogunda` | roads 2 | victory | 8:32 | 57 / 0 | 0: 13/24 12k 12f; 29: 3/3 3k; 84: 3/3 3k; 137: 3/3 3k; 190: 4/4 4k; 242: 4/4 4k; 292: 5/5 5k; 342: 5/5 5k; 391: 6/6 6k; 438: 5/5 5k; 485: 0/7 7f |
| `gogunda` | roads 3 | victory | 8:32 | 67 / 0 | 0: 12/24 11k 13f; 29: 3/3 3k; 84: 3/3 3k; 137: 3/3 3k; 190: 4/4 4k; 242: 4/4 4k; 292: 5/5 5k; 342: 5/5 5k; 391: 6/6 6k; 438: 5/5 5k; 485: 0/7 7f |
| `mohi` | wait 1 | victory | 6:07 | 55 / 4 | 0: 36/76 36k 40h; 0: 0/4 4a |
| `mohi` | wait 2 | victory | 6:06 | 59 / 4 | 0: 36/76 34k 2f 40h; 0: 0/4 4a |
| `mohi` | wait 3 | victory | 6:06 | 52 / 0 | 0: 36/76 36k 40h; 0: 4/4 4k |
| `kumbhalgarh` | soon 1 | victory | 6:45 | 9 / 16 | 0: 7/7 6a 1k; 0: 7/7 6k 1a; 0: 0/27 27f; 0: 1/9 9a; 19: 4/4 4k; 124: 5/5 5k; 230: 6/6 6k; 337: 6/6 6k |
| `kumbhalgarh` | soon 2 | victory | 6:45 | 11 / 15 | 0: 7/7 5a 2k; 0: 7/7 6k 1a; 0: 0/27 27f; 0: 1/9 9a; 19: 4/4 4k; 124: 5/5 5k; 230: 6/6 6k; 337: 6/6 6k |
| `kumbhalgarh` | soon 3 | victory | 6:43 | 10 / 14 | 0: 7/7 5a 2k; 0: 7/7 7k; 0: 0/27 27f; 0: 1/9 9a; 19: 4/4 4k; 124: 5/5 5k; 230: 6/6 6k; 337: 6/6 6k |
| `kumbhalgarh` | wait 1 | victory | 8:33 | 7 / 5 | 0: 7/7 4a 3k; 0: 7/7 6k 1a; 0: 0/27 27f; 0: 0/9 9f; 19: 4/4 4k; 124: 5/5 5k; 230: 6/6 6k; 337: 6/6 6k; 442: 9/9 9k |
| `kumbhalgarh` | wait 2 | victory | 8:34 | 5 / 3 | 0: 7/7 2a 5k; 0: 7/7 6k 1a; 0: 0/27 27f; 0: 0/9 9f; 19: 4/4 4k; 124: 5/5 5k; 230: 6/6 6k; 337: 6/6 6k; 442: 9/9 9k |
| `kumbhalgarh` | wait 3 | victory | 8:33 | 6 / 5 | 0: 7/7 5a 2k; 0: 7/7 7k; 0: 0/27 27f; 0: 0/9 9f; 19: 4/4 4k; 124: 5/5 5k; 230: 6/6 6k; 337: 6/6 6k; 442: 9/9 9k |
| `dewair` | crowd 1 | victory | 5:29 | 68 / 12 | 0: 11/11 3f 8k; 0: 15/15 10k 5f; 0: 20/20 10k 10f; 0: 19/21 8f 13k; 40: 9/9 9k; 103: 6/6 6k; 179: 8/8 8k; 253: 10/10 10k; 329: 0/12 12a |
| `dewair` | crowd 2 | victory | 5:27 | 68 / 12 | 0: 11/11 3f 8k; 0: 15/15 10k 5f; 0: 20/20 10k 10f; 0: 20/21 12k 9f; 45: 9/9 9k; 101: 6/6 6k; 177: 8/8 8k; 251: 10/10 10k; 327: 0/12 12a |
| `dewair` | crowd 3 | victory | 5:27 | 70 / 12 | 0: 11/11 8k 3f; 0: 15/15 10k 5f; 0: 19/20 11k 9f; 0: 21/21 13k 8f; 43: 9/9 9k; 101: 6/6 6k; 177: 8/8 8k; 251: 10/10 10k; 327: 0/12 12a |
| `dewair` | fires 1 | victory | 5:32 | 68 / 12 | 0: 11/11 2f 9k; 0: 15/15 11k 4f; 0: 20/20 10f 10k; 0: 19/21 12k 9f; 44: 9/9 9k; 106: 6/6 6k; 182: 8/8 8k; 256: 10/10 10k; 332: 0/12 12a |
| `dewair` | fires 2 | victory | 5:28 | 68 / 11 | 0: 11/11 8k 3f; 0: 15/15 12k 3f; 0: 20/20 10k 10f; 0: 20/21 12k 9f; 46: 9/9 9k; 102: 5/5 5k; 178: 7/7 7k; 252: 9/9 9k; 328: 0/11 11a |
| `dewair` | fires 3 | victory | 5:29 | 70 / 11 | 0: 11/11 2f 9k; 0: 15/15 11k 4f; 0: 20/20 10f 10k; 0: 17/21 13k 8f; 42: 9/9 9k; 103: 5/5 5k; 179: 7/7 7k; 253: 9/9 9k; 329: 0/11 11a |
| `lasthunt` | move 1 | victory | 6:40 | 32 / 0 | 0: 10/27 19f 8k; 0: 7/7 1f 6k; 0: 6/6 6k; 0: 10/21 12f 9k; 143: 0/6 6f; 258: 6/6 6k |
| `lasthunt` | move 2 | victory | 6:31 | 30 / 0 | 0: 10/27 17f 10k; 0: 7/7 1f 6k; 0: 6/6 6k; 0: 10/21 13f 8k; 267: 0/6 6f; 302: 6/6 6k |
| `lasthunt` | move 3 | victory | 6:38 | 32 / 0 | 0: 10/27 19f 8k; 0: 7/7 1f 6k; 0: 6/6 6k; 0: 10/21 12f 9k; 152: 6/6 6k; 264: 0/6 6f |
| `purandar` | stones 1 | victory, burnt | 3:58 | 58 / 0 | 0: 8/8 8k; 46: 0/27 7f 20k; 88: 25/41 11f 30k; 157: 43/43 35k 8f |
| `purandar` | stones 2 | victory, burnt | 3:55 | 66 / 0 | 0: 8/8 8k; 46: 0/27 7f 20k; 88: 24/41 9f 32k; 157: 43/43 11f 32k |
| `purandar` | stones 3 | victory, burnt | 3:58 | 32 / 0 | 0: 8/8 8k; 46: 0/27 7f 20k; 88: 23/41 12f 29k; 157: 43/43 10f 33k |
| `pratapgad` | sides 1 | victory, broken | 3:15 | 70 / 0 | 0: 68/75 29f 46k; 0: 12/12 8k 4f; 165: 27/27 17k 10f |
| `pratapgad` | sides 2 | victory, broken | 3:15 | 72 / 0 | 0: 64/75 47k 28f; 0: 12/12 3f 9k; 165: 27/27 18k 9f |
| `pratapgad` | sides 3 | victory, broken | 3:16 | 66 / 0 | 0: 66/75 43k 32f; 0: 12/12 9k 3f; 165: 26/27 9f 18k |
| `kolhapur` | wings 1 | victory, broken | 3:46 | 67 / 0 | 0: 60/60 21f 39k; 128: 8/8 6k 2f |
| `kolhapur` | wings 2 | victory, broken | 3:52 | 58 / 0 | 0: 60/60 43k 17f; 133: 8/8 6k 2f |
| `kolhapur` | wings 3 | victory, broken | 3:46 | 68 / 0 | 0: 60/60 38k 22f; 125: 8/8 6k 2f |
| `panhala` | two 1 | victory, out | 1:59 | 25 / 36 | 0: 0/10 10a; 0: 6/6 6k; 0: 6/6 6k; 0: 6/6 6k; 0: 0/6 6a; 0: 0/20 20a |
| `panhala` | two 2 | victory, out | 2:01 | 25 / 36 | 0: 0/10 10a; 0: 6/6 6k; 0: 6/6 6k; 0: 6/6 6k; 0: 0/6 6a; 0: 0/20 20a |
| `panhala` | two 3 | victory, out | 2:03 | 26 / 36 | 0: 0/10 10a; 0: 6/6 6k; 0: 6/6 6k; 0: 6/6 6k; 0: 0/6 6a; 0: 0/20 20a |
| `pavankhind` | turns 1 | victory, guns | 5:08 | 42 / 9 | 19: 9/9 9k; 32: 12/12 12k; 113: 13/13 13k; 126: 10/10 10k; 140: 10/10 10k; 206: 10/10 10k; 219: 14/14 14k; 233: 7/7 7k; 246: 10/10 10k; 300: 0/9 9a |
| `pavankhind` | turns 2 | victory, guns | 5:08 | 40 / 9 | 19: 9/9 9k; 32: 12/12 12k; 113: 13/13 13k; 126: 10/10 10k; 140: 10/10 10k; 206: 10/10 10k; 219: 14/14 14k; 233: 7/7 7k; 246: 10/10 10k; 300: 0/9 9a |
| `pavankhind` | turns 3 | victory, guns | 5:08 | 39 / 9 | 19: 9/9 9k; 32: 12/12 12k; 113: 13/13 13k; 126: 10/10 10k; 140: 10/10 10k; 206: 10/10 10k; 219: 14/14 14k; 233: 7/7 7k; 246: 10/10 10k; 300: 0/9 9a |
| `chakan` | ears 1 | victory, held | 8:01 | 26 / 14 | 0: 14/18 14a 4k; 51: 6/6 6k; 73: 14/14 14k; 113: 6/6 6k; 175: 6/6 6k; 238: 8/8 8k; 301: 9/9 9k; 364: 10/10 10k; 380: 13/13 13k; 429: 15/15 15k |
| `chakan` | ears 2 | victory, held | 8:01 | 44 / 8 | 0: 14/18 8a 10k; 51: 6/6 6k; 113: 6/6 6k; 175: 6/6 6k; 238: 8/8 8k; 301: 9/9 9k; 364: 10/10 10k; 380: 13/13 13k; 429: 15/15 15k |
| `chakan` | ears 3 | victory, held | 8:01 | 41 / 7 | 0: 18/18 7a 11k; 51: 6/6 6k; 73: 14/14 14k; 113: 6/6 6k; 175: 6/6 6k; 238: 8/8 8k; 301: 9/9 9k; 364: 10/10 10k; 377: 13/13 13k; 426: 15/15 15k |
| `umberkhind` | trap 1 | victory, terms | 7:23 | 76 / 25 | 0: 49/62 37k 25a |
| `umberkhind` | trap 2 | victory, terms | 2:39 | 50 / 14 | 0: 62/62 48k 14a |
| `umberkhind` | trap 3 | victory, terms | 7:11 | 76 / 23 | 0: 49/62 39k 23a |
| `pune` | quiet 1 | victory, home | 3:12 | 0 / 48 | 0: 26/27 20a 7k; 0: 2/2 2a; 151: 5/5 1f 4a; 158: 0/7 7a; 161: 0/9 9a; 180: 0/6 6a |
| `pune` | quiet 2 | victory, home | 3:35 | 0 / 51 | 0: 27/27 13k 14a; 0: 2/2 2a; 151: 5/5 1f 4a; 158: 5/7 7a; 164: 0/9 9a; 180: 0/6 6a; 203: 0/9 9a |
| `pune` | quiet 3 | victory, home | 3:10 | 0 / 47 | 0: 23/27 20a 7k; 0: 0/2 2a; 153: 5/5 1f 3a 1k; 160: 0/7 7a; 160: 0/9 9a; 182: 0/6 6a |
| `purandar1665` | once 1 | victory, terms | 9:00 | 45 / 7 | 0: 15/15 3f 11k 1a; 34: 6/6 6k; 68: 9/9 9k; 142: 5/5 5k; 148: 2/4 4a; 190: 0/9 9h; 257: 7/9 7k 2a; 316: 7/7 7k; 434: 16/16 16k; 493: 16/16 16k |
| `purandar1665` | once 2 | victory, terms | 9:00 | 47 / 7 | 0: 15/15 3f 12k; 34: 6/6 6k; 68: 9/9 9k; 124: 5/5 5k; 131: 1/4 4a; 173: 0/9 9h; 240: 7/9 7k 2a; 299: 7/7 7k; 416: 18/18 18k; 475: 20/20 19k 1a |
| `purandar1665` | once 3 | victory, terms | 9:00 | 44 / 9 | 0: 15/15 3f 9k 3a; 34: 6/6 6k; 68: 9/9 9k; 102: 10/10 10k; 153: 5/5 5k; 161: 3/4 4a; 201: 0/9 9h; 269: 9/9 9k; 386: 9/9 9k; 445: 18/18 18k; 504: 19/20 18k 2a |
| `sinhagad` | gate 1 | victory, won | 3:01 | 38 / 0 | 0: 73/73 73k; 158: 3/3 3k |
| `sinhagad` | gate 2 | victory, won | 2:58 | 52 / 0 | 0: 73/73 73k; 157: 3/3 3k |
| `sinhagad` | gate 3 | victory, won | 2:56 | 42 / 0 | 0: 73/73 73k; 158: 3/3 3k |
| `dindori` | three 1 | victory | 8:17 | 37 / 25 | 34: 9/9 1f 8k; 62: 1/18 17a 1h; 89: 9/9 9k; 134: 10/10 10k; 185: 12/12 12k; 226: 10/10 10k; 271: 12/12 12k; 318: 11/11 11k; 327: 24/24 19k 5h; 402: 8/8 8k; 472: 0/8 8a |
| `dindori` | three 2 | victory | 8:40 | 21 / 25 | 34: 9/9 1f 8k; 62: 1/18 17a 1h; 89: 9/9 9k; 134: 10/10 10k; 185: 12/12 12k; 226: 10/10 10k; 271: 12/12 12k; 318: 11/11 11k; 341: 24/24 19k 5h; 416: 8/8 8k; 487: 0/8 8a |
| `dindori` | three 3 | victory | 8:35 | 28 / 25 | 34: 9/9 1f 8k; 62: 1/18 17a 1h; 89: 9/9 9k; 134: 10/10 10k; 185: 12/12 12k; 226: 10/10 10k; 271: 12/12 12k; 318: 11/11 11k; 333: 24/24 19k 5h; 408: 8/8 8k; 478: 7/8 8a |
| `salher` | lure 1 | victory | 7:24 | 75 / 0 | 0: 52/63 1f 46k 16h; 0: 22/22 22k; 157: 13/13 13k; 209: 10/10 10k; 261: 11/11 11k; 311: 12/12 12k; 355: 8/8 8k; 356: 8/8 8k |
| `salher` | lure 2 | victory | 7:33 | 76 / 0 | 0: 51/63 1f 44k 18h; 0: 22/22 22k; 162: 13/13 13k; 214: 10/10 10k; 267: 11/11 11k; 316: 12/12 12k; 361: 8/8 8k; 362: 8/8 8k |
| `salher` | lure 3 | victory | 7:07 | 73 / 0 | 0: 53/63 1f 42k 20h; 0: 22/22 22k; 142: 13/13 13k; 193: 10/10 10k; 246: 11/11 11k; 296: 12/12 12k; 340: 8/8 8k; 341: 8/8 8k |
| `panhala1673` | sound 1 | victory | 5:15 | 27 / 0 | 0: 17/93 80f 13k |
| `panhala1673` | sound 2 | victory | 5:15 | 26 / 0 | 0: 16/93 82f 11k |
| `panhala1673` | sound 3 | victory | 5:15 | 30 / 0 | 0: 15/93 78f 15k |
| `umrani` | sunset 1 | victory | 10:17 | 30 / 16 | 0: 31/31 1f 30k; 27: 6/6 6k; 62: 6/6 6k; 98: 6/6 6k; 134: 7/7 7k; 166: 7/7 7k; 200: 6/6 6k; (7 more); 473: 8/8 8k; 519: 7/7 7k; 519: 4/4 4k; 567: 7/7 7k; 567: 4/4 4k; 617: 0/12 12a; 617: 0/4 4a |
| `umrani` | sunset 2 | defeat, broken | 10:42 | 7 / 13 | 0: 31/31 1f 30k; 27: 6/6 6k; 62: 6/6 6k; 98: 6/6 6k; 134: 7/7 7k; 166: 7/7 7k; 200: 6/6 6k; (7 more); 468: 8/8 7k 1a; 514: 7/7 5k 2a; 514: 4/4 4k; 562: 7/7 6k 1a; 562: 4/4 4k; 612: 12/12 6k 6a; 612: 4/4 1k 3a |
| `umrani` | sunset 3 | victory | 10:14 | 30 / 16 | 0: 31/31 1f 30k; 27: 6/6 6k; 62: 6/6 6k; 98: 6/6 6k; 134: 7/7 7k; 166: 7/7 7k; 200: 6/6 6k; (7 more); 470: 8/8 8k; 516: 7/7 7k; 516: 4/4 4k; 564: 7/7 7k; 564: 4/4 1k 3h; 614: 0/12 12a; 614: 0/4 4a |
| `umrani` | truce 1 | victory | 9:41 | 24 / 21 | 0: 0/31 31h; 27: 6/6 6k; 62: 6/6 6k; 98: 6/6 6k; 134: 7/7 7k; 166: 7/7 7k; 200: 6/6 6k; (7 more); 437: 12/12 12k; 483: 8/8 8k; 483: 6/6 6k; 531: 11/11 11k; 531: 0/6 6h; 581: 0/16 16a; 581: 0/5 5a |
| `umrani` | truce 2 | victory | 9:41 | 24 / 21 | 0: 3/31 31h; 27: 6/6 6k; 62: 6/6 6k; 98: 6/6 6k; 134: 7/7 7k; 166: 7/7 7k; 200: 6/6 6k; (7 more); 437: 12/12 12k; 483: 8/8 8k; 483: 6/6 6k; 531: 11/11 11k; 531: 6/6 6h; 581: 0/16 16a; 581: 0/5 5a |
| `umrani` | truce 3 | victory | 9:42 | 23 / 24 | 0: 0/31 31h; 27: 6/6 6k; 62: 6/6 6k; 98: 6/6 6k; 134: 7/7 7k; 166: 7/7 7k; 200: 6/6 6k; (7 more); 438: 12/12 12k; 484: 8/8 8k; 484: 6/6 6k; 532: 11/11 8k 3a; 532: 3/6 6h; 582: 0/16 16a; 582: 0/5 5a |
| `ponda` | both 1 | victory | 9:56 | 56 / 43 | 0: 34/34 10f 24k; 236: 5/5 5k; 273: 0/43 43a; 331: 6/6 6k; 426: 7/7 7k |
| `ponda` | both 2 | victory | 10:02 | 47 / 43 | 0: 33/34 10f 24k; 236: 5/5 5k; 273: 0/43 43a; 331: 6/6 6k; 426: 7/7 7k |
| `ponda` | both 3 | victory | 9:54 | 56 / 43 | 0: 33/34 9f 25k; 236: 5/5 5k; 273: 0/43 43a; 331: 6/6 6k; 426: 7/7 7k |
| `ponda` | north 1 | victory | 10:05 | 46 / 43 | 0: 34/34 10f 24k; 236: 5/5 5k; 273: 0/43 43a; 331: 6/6 6k; 426: 7/7 7k |
| `ponda` | north 2 | victory | 10:01 | 57 / 43 | 0: 34/34 10f 24k; 236: 5/5 5k; 273: 0/43 43a; 331: 6/6 6k; 426: 7/7 7k |
| `ponda` | north 3 | victory | 10:02 | 53 / 43 | 0: 34/34 10f 24k; 236: 5/5 5k; 273: 0/43 43a; 331: 6/6 6k; 426: 7/7 7k |
| `vellore` | two 1 | victory | 7:31 | 57 / 0 | 0: 0/13 13f; 70: 5/5 5k; 76: 3/3 3k; 173: 7/7 7k; 275: 7/7 7k; 281: 3/3 3k; 376: 7/7 7k |
| `vellore` | two 2 | victory | 7:29 | 58 / 0 | 0: 0/13 13f; 70: 5/5 5k; 76: 3/3 3k; 173: 7/7 7k; 275: 7/7 7k; 281: 3/3 3k; 376: 7/7 7k |
| `vellore` | two 3 | victory | 7:29 | 56 / 0 | 0: 0/13 13f; 70: 5/5 5k; 76: 3/3 3k; 173: 7/7 7k; 275: 7/7 7k; 281: 3/3 3k; 376: 7/7 7k |
| `lastride` | lure 1 | defeat, few | 4:32 | 10 / 53 | 0: 0/14 14a; 0: 0/18 18f; 0: 0/32 32a; 171: 16/16 7a 9k |
| `lastride` | lure 2 | victory | 6:15 | 28 / 28 | 0: 0/14 14a; 0: 0/18 18f; 0: 0/32 14a 18f; 171: 8/16 16f; 300: 0/14 14f |
| `lastride` | lure 3 | victory | 7:19 | 14 / 27 | 0: 0/14 14a; 0: 0/18 18f; 0: 14/32 14k 18f; 171: 8/16 13a 3k; 308: 0/14 14f |
| `palkhed` | ring 1 | victory, won | 5:27 | 33 / 38 | 0: 42/47 38a 5k 4f; 143: 8/8 8k; 169: 8/8 8k; 196: 8/8 8k; 223: 9/9 9k; 250: 18/18 18k; 277: 31/31 30k 1f |
| `palkhed` | ring 2 | victory, won | 5:27 | 38 / 34 | 0: 42/47 34a 9k 4f; 143: 8/8 8k; 169: 8/8 8k; 196: 7/8 7k 1f; 223: 9/9 9k; 250: 18/18 18k; 277: 31/31 12k 19f |
| `palkhed` | ring 3 | victory, won | 5:27 | 45 / 38 | 0: 37/47 38a 5k 4f; 143: 8/8 8k; 169: 8/8 8k; 196: 8/8 8k; 223: 9/9 9k; 250: 17/18 17k 1f; 277: 31/31 20k 11f |
| `jaitpur` | choose 1 | victory, won | 3:59 | 68 / 33 | 0: 33/49 30a 19k; 0: 6/6 6k; 0: 32/32 32k; 0: 6/6 6k; 0: 6/6 6k; 70: 3/3 3k; 108: 3/3 3k; 147: 3/3 3k; 181: 24/24 12f 12k; 185: 3/3 3k; 223: 0/3 3a |
| `jaitpur` | choose 2 | victory, won | 3:42 | 70 / 34 | 0: 33/49 29a 20k; 0: 6/6 6k; 0: 32/32 32k; 0: 6/6 6k; 0: 6/6 6k; 70: 3/3 3k; 108: 0/3 3a; 147: 3/3 3k; 181: 24/24 12f 12k; 185: 3/3 2a 1k |
| `jaitpur` | choose 3 | victory, won | 4:09 | 73 / 31 | 0: 32/49 29a 20k; 0: 6/6 6k; 0: 32/32 32k; 0: 6/6 6k; 0: 6/6 6k; 70: 3/3 3k; 108: 2/3 1a 2k; 147: 3/3 3k; 181: 24/24 11f 13k; 185: 3/3 3k; 223: 3/3 1a 2k |
| `delhi` | turn 1 | defeat, men | 4:08 | 7 / 72 | 0: 7/16 4f 12a; 71: 26/26 19k 7f; 151: 36/36 11f 25k; 227: 22/22 4k 18a; 240: 0/42 42a |
| `delhi` | turn 2 | victory, won | 4:05 | 18 / 57 | 0: 12/16 4f 12a; 70: 26/26 9f 17k; 151: 36/36 11f 25k; 219: 22/22 19k 3a; 231: 0/42 42a |
| `delhi` | turn 3 | victory, won | 4:10 | 15 / 59 | 0: 7/16 4f 12a; 70: 26/26 8f 18k; 150: 36/36 12f 24k; 220: 22/22 17k 5a; 233: 0/42 42a |
| `bhopal` | starve 1 | victory, won | 4:08 | 73 / 45 | 0: 5/8 2f 6h; 0: 11/16 4f 3k 9a; 17: 6/6 6k; 44: 6/6 6k; 72: 6/6 6k; 93: 14/14 14k; 100: 6/6 6k; 122: 18/39 35a 4f; 145: 7/7 7k; 149: 6/6 6k; 187: 6/6 6k; 193: 7/7 7k; 225: 6/6 5k 1a |
| `bhopal` | starve 2 | victory, won | 4:09 | 60 / 43 | 0: 5/8 2f 5h 1k; 0: 11/16 4f 3k 9a; 17: 6/6 6k; 44: 6/6 6k; 72: 6/6 6k; 93: 14/14 14k; 100: 6/6 6k; 122: 27/39 33a 2k 4f; 145: 7/7 7k; 149: 6/6 6k; 187: 6/6 6k; 193: 7/7 7k; 225: 6/6 5k 1a |
| `bhopal` | starve 3 | victory, won | 4:08 | 68 / 44 | 0: 5/8 2f 6h; 0: 11/16 4f 3k 9a; 17: 6/6 6k; 44: 6/6 6k; 72: 6/6 6k; 93: 14/14 14k; 100: 6/6 6k; 122: 22/39 33a 2k 4f; 145: 7/7 7k; 149: 6/6 6k; 187: 6/6 6k; 193: 7/7 7k; 225: 6/6 4k 2a |
| `ahmednagar` | gap 1 | victory, won | 4:46 | 46 / 1 | 0: 19/19 1f 17k 1a; 75: 13/13 13k; 112: 13/13 13k; 152: 19/19 19k; 193: 18/18 18k; 238: 21/21 21k; 281: 0/27 27f |
| `ahmednagar` | gap 2 | victory, won | 4:06 | 64 / 0 | 0: 19/19 1f 18k; 77: 13/13 13k; 114: 13/13 13k; 154: 19/19 19k; 195: 18/18 18k; 240: 0/21 21f |
| `ahmednagar` | gap 3 | victory, won | 4:42 | 72 / 0 | 0: 19/19 1f 18k; 75: 13/13 13k; 112: 13/13 13k; 152: 19/19 19k; 193: 18/18 18k; 238: 21/21 21k; 281: 0/27 27f |
| `sonpet` | gather 1 | victory, won | 4:58 | 64 / 0 | 0: 15/15 1f 14k; 15: 12/12 12k; 51: 13/13 5k 8f; 85: 19/19 19k; 123: 9/9 9k; 123: 3/3 3k; 123: 3/3 3k; 250: 8/8 8k |
| `sonpet` | gather 2 | victory, won | 5:01 | 56 / 0 | 0: 15/15 1f 14k; 15: 12/12 12k; 51: 13/13 6k 7f; 85: 19/19 19k; 123: 9/9 9k; 123: 3/3 3k; 123: 3/3 3k; 250: 8/8 8k |
| `sonpet` | gather 3 | victory, won | 5:02 | 69 / 0 | 0: 15/15 1f 14k; 15: 12/12 12k; 51: 13/13 9f 4k; 85: 19/19 19k; 123: 9/9 9k; 123: 3/3 3k; 123: 3/3 3k; 250: 8/8 8k |
| `panipat_vanguard` | round 1 | victory, arrow | 4:04 | 70 / 0 | 0: 10/14 4f 10k; 0: 45/45 21f 24k; 61: 25/25 12f 13k; 126: 25/25 10f 15k |
| `panipat_vanguard` | round 2 | victory, arrow | 4:12 | 66 / 0 | 0: 10/14 4f 10k; 0: 45/45 7f 38k; 61: 25/25 12f 13k; 126: 25/25 11f 14k |
| `panipat_vanguard` | round 3 | victory, arrow | 4:14 | 70 / 0 | 0: 10/14 4f 10k; 0: 45/45 8f 37k; 61: 25/25 12f 13k; 126: 25/25 11f 14k |
| `ranthambore_akbar` | road 1 | victory, peace | 4:56 | 1 / 0 | 0: 0/25 25f; 27: 17/17 4f 13k; 59: 20/20 15k 5f; 93: 21/21 15k 6f; 126: 24/24 18k 6f; 160: 25/25 3f 22k; 194: 28/28 21k 7f; 228: 30/30 10f 20k |
| `ranthambore_akbar` | road 2 | victory, peace | 4:50 | 1 / 0 | 0: 0/25 25f; 27: 17/17 13k 4f; 59: 20/20 14k 6f; 93: 21/21 6f 15k; 126: 24/24 18k 6f; 160: 25/25 6f 19k; 194: 28/28 20k 8f; 228: 30/30 21k 9f |
| `ranthambore_akbar` | road 3 | victory, peace | 4:37 | 0 / 0 | 0: 0/25 25f; 27: 17/17 12k 5f; 59: 20/20 15k 5f; 93: 21/21 7f 14k; 126: 24/24 18k 6f; 160: 25/25 8f 17k; 194: 28/28 7f 21k; 228: 30/30 16k 14f |
| `ahmedabad_akbar` | sweep 1 | victory, field | 4:02 | 70 / 0 | 0: 68/68 67k 1f; 0: 68/70 41f 29k |
| `ahmedabad_akbar` | sweep 2 | victory, field | 4:00 | 69 / 0 | 0: 68/68 66k 2f; 0: 65/70 40f 30k |
| `ahmedabad_akbar` | sweep 3 | victory, field | 3:59 | 65 / 0 | 0: 68/68 62k 6f; 0: 65/70 41f 29k |
| `haldighati_amber` | plain 1 | victory, field | 4:38 | 89 / 0 | 0: 62/62 58k 4f |
| `haldighati_amber` | plain 2 | victory, field | 4:42 | 71 / 0 | 0: 62/62 48k 14f |
| `haldighati_amber` | plain 3 | victory, field | 4:30 | 72 / 0 | 0: 62/62 53k 9f |
| `gogunda_amber` | guard 1 | victory, out | 4:12 | 72 / 0 | 44: 20/20 13k 7f; 85: 22/22 13k 9f; 98: 0/25 25f; 147: 0/27 27f; 181: 2/30 29f 1k; 186: 0/32 32f |
| `gogunda_amber` | guard 2 | victory, out | 4:12 | 72 / 0 | 44: 20/20 7f 13k; 85: 22/22 17k 5f; 98: 0/25 25f; 147: 0/27 27f; 181: 2/30 29f 1k; 186: 0/32 32f |
| `gogunda_amber` | guard 3 | victory, out | 4:15 | 68 / 0 | 44: 20/20 8f 12k; 85: 22/22 6f 16k; 98: 0/25 25f; 147: 0/27 27f; 181: 30/30 17k 13f; 186: 0/32 32f |
| `ahmednagar_murad` | strike 1 | victory, peace | 3:47 | 1 / 0 | 0: 47/48 6f 42k; 21: 16/16 16k; 49: 17/17 17k; 102: 8/8 7k 1f; 117: 24/24 7f 17k; 145: 8/8 2f 6k; 160: 19/19 5f 14k; 188: 8/8 7f 1k; 196: 8/8 6f 2k; 206: 7/8 7f 1k |
| `ahmednagar_murad` | strike 2 | victory, peace | 3:55 | 0 / 0 | 0: 47/48 4f 44k; 21: 16/16 16k; 49: 17/17 17k; 79: 18/18 15f 3k; 107: 8/8 1f 7k; 121: 11/11 2f 9k; 149: 8/8 4f 4k; 157: 8/8 4f 4k; 166: 13/13 8k 5f; 194: 8/8 8f; 203: 8/8 6f 2k; 212: 7/9 7f 2k |
| `ahmednagar_murad` | strike 3 | victory, peace | 4:14 | 0 / 0 | 0: 47/48 5f 43k; 21: 16/16 16k; 49: 17/17 17k; 79: 18/18 15f 3k; 97: 1/1 1k; 126: 8/8 8k; 134: 8/8 7k 1f; 146: 17/17 4f 13k; 173: 8/8 1f 7k; 181: 8/8 7k 1f; 190: 14/14 5f 9k; 218: 7/8 8f; 234: 17/21 17f 4k |
