# Battles fought fully

The rule: every enemy who is promised comes and is really fought before there is a victory. Longer, not harder.
Base: `claude/wizardly-curie-rkbddg` (f0589cb) + `tools/jobs/queue/13_big.patch.gz`. One patch for each battle: `tools/jobs/mends/full_<battle>.patch`; all go on together in the order of the table (`stone` after `hinduvat`: the same files).

**How it was measured.** `node tools/tests/full.mjs <battle> good,slow,idle standard 1 2 3 4`, without a browser. "Good plan": the practice player, seeds 1 to 6. "Slow hand": one order every 6 seconds, carried out 2 seconds later, seeds 1 to 4. "Nothing": no order at all. "Fought": enemies who gave or took a blow, of all who came. A person at the screen was not measured.

| battle | before | after | good plan, Medium | slow hand, Medium | nothing | good plan, Easy / Hard | fought |
|---|---|---|---|---|---|---|---|
| udayagiri | 8:13 to 8:36, won 3 of 6 | 8:53 to 10:01 | 6 of 6 | 4 of 4, 9:39 to 10:00 | lost on all levels, 3:01 to 4:11 | 2 of 2 / 2 of 4 (before 0 of 4) | 154 of 154 |
| khatoli | 3:21 to 3:50, won 3 of 4 | 8:05 to 8:18 | 6 of 6 | 4 of 4, 8:22 to 8:29 (before 2 of 4) | lost on all levels, 7:46 to 9:02 | 3 of 3 / 3 of 3 | 165 of 165 |
| hinduvat | 3:39 to 3:57, won 6 of 6 | 8:05 to 8:10 | 6 of 6 | 4 of 4, 8:18 to 8:49 | lost on all levels, 11:32 to 25:27 | 3 of 3 / 3 of 3 | 158 of 158 |
| stone | 3:01 to 4:26, won 6 of 6 | 7:58 to 8:05 | 6 of 6 | 4 of 4, 8:03 to 8:13 | lost on all levels, 7:32 to 9:55 | 2 of 2 / 2 of 2 | 287 to 301 of 305 |
| bazbahadur | 5:48 to 5:57, won 6 of 6 | 8:46 to 8:57 | 6 of 6 | 3 of 4, 8:48 to 8:58 (before 4 of 4) | lost on all levels, 2:32 to 4:25 | 2 of 2 / 3 of 3 | 181 to 184 of 184 |
| dholpur | 1:38 to 1:48, won 6 of 6 | 4:17 to 4:27 | 6 of 6 | 4 of 4, 5:32 to 5:48 | lost on all levels, 3:04 to 4:43 | 3 of 3 / 3 of 3 | 209 of 219 (the others are Mian Husain's men, who only watch) |
| bayana | 4:55 to 5:05, won 6 of 6 | 7:54 to 7:58 | 6 of 6 | 4 of 4, 7:57 to 7:59 (before 1 of 4) | lost on all levels, 2:20 to 7:30 | 3 of 3 / 3 of 3 | 93 of 93 |
| raichur | 3:51 to 6:37, won 6 of 6 | 5:50 to 10:10 | 6 of 6 | 4 of 4, 6:43 to 8:28 (before 0 of 4) | lost on all levels, 2:48 to 4:00 | 2 of 2 / 4 of 4 | 154 of 159 |

## What was changed
**The Road Up the Rock (`udayagiri`).** The battle is no longer won in the second in which Tirumala Rautaraya steps out. The fight at the gate has two parts: first the men of the gate, then he himself with his last men, and he has to be beaten. If the fort is hungry these are few, but there is always a fight: Nuniz tells of hunger first and of force afterwards. When the road is finished, fresh spearmen, swordsmen and archers come up. Less grain in a sack and fewer guards with it, because the slow hand lost all four games before.

**Khatoli (`khatoli`).** Each of the four attacks comes in two or three lines, with a rest and fresh men of Mewar in between. As long as his army stands round him, Ibrahim Lodi cannot be driven off, so riding straight at him no longer wins (before: won at 0:53). Whoever comes near his camp meets a stronger guard, and the next men come at once, but not all together. One more stage, from the sources (Sarda, page 56): a Lodi prince covers the Sultan's way and is taken prisoner. He is not named, because our sources do not name him.

**The Guests (`hinduvat`).** Each of the three attacks has a second line, half of it over the southern shoulder, and the enemy runs only after that line has fought too. Before, a wound of Ulugh Khan ended the battle at any time; now he cannot be driven off before the men in front of his tents and then his last guard are beaten. New men come up from Ranthambore after each attack.

**The Stone (`stone`).** Before Nusrat Khan is hit, nothing can drive Ulugh Khan off, not even a stone. Nusrat Khan rides out for the first time after 5:40, when five attacks on the gate have been fought. The ride out has three parts: the camp, the riders who have found their horses, and a last stand on the road to Jhain, where Nusrat Khan's men fight too (before, they never did). That Hammir Dev Chauhan drove Ulugh Khan back to Jhain stands in later writers; the last stand is ours. The king's lords ride out with him. If the hour is missed, both armies have to be beaten.

**Baz Bahadur (`bazbahadur`).** The first two attacks have two lines each, the third has three, and the Sultan comes with the very last. His wound alone no longer ends the battle; when his army is beaten he escapes alone, as Ferishta tells. The pauses are longer, so that Rani Durgavati can reach a village in them.

**Dholpur (`dholpur`).** The last camp can no longer ride off and count as broken: on the road to Bayana it turns round and comes back. In each camp two more troops run out of the tents. After the three camps the men who got away stand once more on that road, in three lines (Delhi was chased as far as Bayana). It stays shorter than 8 minutes on purpose: "strike quickly" is the idea of this battle.

**Bayana (`bayana`).** Abdul Aziz can no longer slip into the fort and be counted as beaten: before the gate he turns and fights, and nobody takes his standard while his riders are round him. One more troop of scouts, a second part of his own troop, and new men for the Maharana and Hasan Khan.

**Raichur (`raichur`).** Ismail Adil Shah's own wound no longer sends his army home. When the guns are taken, three lines still stand before his tents, and the emperor's second line comes up. More archers on the wall and one more ride out of the gate. A little rest after each battery.

Not begun: `khanwa` (another thread is easing its wings).

## With the villages (`11_villages.patch`)
That patch does not go on whole on this base (rejected parts in `js/game.js` and in seven files of `docs/writing`); this is so without my patches too. The parts in `js/missions` go on, and on top of them all patches of the table go on without a clash. Not played together: the numbers above are without villages.

## Tests
`played`, `campaign`, `leaders`, `mended`: all well (one check of Baz Bahadur in `mended.mjs` now counts the second line as come; it is in the patch). `texts`: the two faults (hints of diwani and khatoli) are in the base already.
