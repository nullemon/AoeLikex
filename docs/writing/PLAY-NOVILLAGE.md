# Battles without a village, played by newcomers

27 December 2026. Question: does somebody who has never played a battle find the way to win it from what the screen says?

**How it was played.** On Medium, by real mouse, two tries each. Every player was new and knew only the sheet, the goal box, the messages, the marks and the small map; no file, no test. The players are programs, not people: the clock stood still while they thought, and most skipped the story. A person has less time than they had, and may see less, or more.

## Result

| Battle | Before the mends | After | Mended in |
|---|---|---|---|
| Sinhagad | won, try 1 (7:15) | words only, not played again | `quiet_others` |
| The Hot Dish | won, try 1 (6:03) | nothing changed | |
| Out of Panhala | won, try 1 (8:33) | small, not played again | `quiet_others` |
| The Last Hunt | won, try 1 (9:10) | one word, not played again | `quiet_kumbhalgarh` |
| Vellore | won, try 1 (11:49) | small, not played again | `quiet_others` |
| The Pass | lost 6:17, won 8:18 | not played again | |
| Road from Surat | lost 11:28, won 9:31 | small, not played again | `quiet_others` |
| The Ride to Gujarat | lost 2:28, won 5:26 | new longer version: won, try 1 (8:21) | `quiet_others` |
| Kumbhalgarh | lost 5:06, 6:45 | lost 4:58; mended again; new player won, try 1 (7:05) | `quiet_kumbhalgarh` |
| Delhi | lost 5:47, 5:42 | won, try 1 (5:46) | `quiet_delhi` |
| The Last Ride | lost 4:43, 2:48 | lost 3:28, won 5:18 | `quiet_lastride` |
| A Night in Pune | lost 2:07, 2:38 | lost 2:41, won 4:54; **new longer version: lost 3:15, 4:55**; mended: lost 3:23, won 6:08; mended: won, try 1 (6:22) | `quiet_pune` |
| Sixty Men | lost 3:08, 5:26 | won, try 1 (5:42); **new longer version: lost 4:58, 2:57**; mended: lost 2:49, 2:58; mended: won, try 1 (13:02) | `quiet_sixty` |

Before: 8 of 13 found within two tries. Now: 13 of 13. One player for each state is little: it shows that the way can be found, not how often.

Pune, Sixty Men and The Ride to Gujarat became longer on the main branch after the first round. The patches here are cut against that newer state (296eef8f); all other tries above were on the older one. After the last win in Pune one sentence was added to the first message, and after the one in Sixty Men two small helps ("Not heard here" already from the first trumpeter, "keep the trumpeters back"). Nobody has played these yet.

**Kumbhalgarh: not made easier.** Earlier it stood here as perhaps too hard, because a test hand lost it 3 of 3. That hand attacked, but the battle is about holding the wall and leaving by night. The two right plans ("soon" and "wait") win 6 of 6. What was wrong were the words; one message of my own first mend even sent the player out too early.

**Nobody wins without orders.** With all patches on 4c5b3387, two seeds each on Easy and Medium: the idle player loses all 13.

## What was not understood, and what was done

- **Kumbhalgarh.** That men must be *seen* in the east and south, that this draws the guard posts away one a day, and that one leaves only when the forest is free. Said now, step by step; the places carry names.
- **Delhi.** Players rode at the guns. Now: wait at the ring, let them follow.
- **The Last Ride.** Loads were dropped too far from the guards, and nothing said so. The button now refuses and says why. The clock "ring closes" was wrong.
- **Pune.** "Let them go" was asked for, but its button vanished when the servants ran. It stays now, and this goal stands first. The watch has a ring as wide as it sees. Men who fight are no longer called away to follow the Maharaj; they had been struck down from behind. **An error of the main branch:** the message that the house has woken had slipped into a comment and never appeared.
- **Sixty Men.** Guards and sleepers could not be seen: they are marked near our men. The commander comes first, then the gate; it is said now. If a trumpeter fell far from all others, nobody could ever take up a trumpet again. More time between "a guard is looking" and the alarm (Medium 16 s for 10).
- **Gujarat.** North is on the right in this land, and "from the north" sent the player the wrong way. Every new body has a mark "They come from here".
- **All battles** (`quiet_signs`). A message with a place has the eye more often; the button in the goal box no longer jumps; "At least N must live".

## Still unclear, not touched

- Names on the small map cover each other, and are cut at its edge.
- "Army" leaves the leader out. It is said, but only once.
- The buttons of a battle and the compass have no slip that explains them.
- The goal box covers land and men.
- After a defeat the history pages come first; two players did not notice that they had lost.
- An eye that has just faded is still clicked: the click falls on the land and the men are no longer chosen.
- Out of Panhala: "0 of 4 troops" leaves out the first. Road from Surat: they attack after "turning back". Pune: "rooms" and "doors" are rings in the court.

## The three technical questions

**The ship that sailed on the spot** (`ships.patch`). Three causes: a boat pinned between others waited for a clear turn that never came; a comrade lay on its goal; an idle warship of its own did not give way. Now it swings through after 2.5 s if there is room and after 4 s in any case, takes the place beside as good enough, and idle comrades are pushed aside.

**The step of 116 ms** (`ways.patch`). Up to twelve men searched the whole land in one step for the same place that nobody can reach. Now each tile is looked at once a search, and a failed search is shared among comrades for 3 s. Longest step with a search in it: 116 ms before, about 40 to 60 ms after. Other work of the computer players still takes 40 to 114 ms in a few steps, on a busy machine; that was not touched.

**Men on the spot for more than 5 s**, 200 people, Medium, 40 minutes (seed 5: 45):

| Seed | Before | per 10 min | Longest | After | per 10 min | Longest |
|---|---|---|---|---|---|---|
| 5 | 15 | 3.3 | 27 s | 12 | 2.7 | 11 s |
| 8 | 29 | 7 | 33 s | 14 | 3.5 | 10 s |
| 11 | 34 | 8.5 | 24 s | about 7 | 1.8 | about 7 s |

What is left are boats in a narrow water. On land the worst was a whole troop that ran on the spot at the bank because it wanted a fishing boat (up to 40 s): it goes on with its march now. The first counts also took villagers inside a house for walkers (the last ones do not), so a few of the cases "before" are false. In seed 5 the number hardly fell, only the length.

## All 69 battles

With all nine patches on main 296eef8f, the good plan, Medium, one seed each: **68 of 69 won**. Kalinga is among them and also wins its own test. The nine patches also apply to 4c5b3387, and the tests texts, nexttime, quiet and orders are well there.

**Pataliputra** is lost by the good plan with seeds 1 and 2 (795 and 752 s) and won with seed 3. The main branch without these patches does exactly the same, to the second. The cause lies there; it was not looked for.

## To record again

The narrator speaks these lines. "GONE" is no longer said.


### js/missions/bajirao.js

- **NEW** Keep them in sight behind you, and ride for the ring. Too far ahead, and they turn back to their guns.
- **NEW** The gate is opening. Young riders in scarlet and gold. Beside their guns they are strong: do not ride at them. Wait at the ring in the fields until they follow.
- **NEW** The road to the south will soon be shut. Beat the riders of the city quickly: before that they would follow the Peshwa on the road.
- **NEW** The gate opens again. Mir Hasan Khan himself, with old soldiers. Draw him to the same ring. He follows only while he sees the riders close before him.
- **GONE** The gate opens again. Mir Hasan Khan himself, with old soldiers. They will not follow if the riders are far ahead.
- **GONE** Stay close before them, or they turn back to their guns.
- **GONE** The gate is opening. Young riders in scarlet and gold.

### js/missions/pratap_sieges.js

- **NEW** It will soon be dark. ${n === 2 ? 'Two' : 'Three'} guard posts still watch the forest. There is water left: one more day on the walls is safer.
- **NEW** Night. One guard post is left on each path. With luck and good men you could break through; tomorrow it is safer.
- **NEW** Night. The path along the foot of the hills is open now.
- **NEW** They have seen men on the western side, and they begin to wonder. Hurry, or go back behind the wall!
- **NEW** Show men in the east and south, but keep them some steps behind the wall: the guns shoot at whoever stands on it. If Shahbaz Khan thinks that the Maharana will fight, his guards leave the forest, one post each day.
- **NEW** They see few men in the east and south, and they begin to wonder. Show yourselves!
- **NEW** It will soon be dark. Gather the Maharana and more than ten men at the western gate, close together, and leave as soon as the night comes.
- **GONE** Show men on the east and south walls. If Shahbaz Khan thinks that the Maharana will fight, his guards leave the forest.
- **GONE** They see few men on the wall, and they begin to wonder. Show yourselves!
- **GONE** Night. The lower path through the forest is open now.
- **GONE** Night. One guard post is left on each path. With luck and good men you could break through.

### js/missions/shivaji_last.js

- **NEW** Riders watch the way out. Halt the riders, bring a load near to them, and leave it: they will carry it off, and the way is free.
- **NEW** Bahirji Naik has found the second path. There are guards where it comes out: keep a load ready for them.
- **NEW** The loads are slowing us down. When the pursuers are close, leave the last one, and they will stop for it. Keep some in front: guards ahead can be bought off too.
- **NEW** From so far away the guards do not see a load. Bring the first load nearer to them.
- **GONE** The loads are slowing us down. Drop one, and they will stop for it.
- **GONE** Riders watch the way out. Leave them a load: they will carry it off.
- **GONE** Bahirji Naik has found the second path. It comes out behind their guards.

### js/missions/shivaji_pune.js

- **NEW** The old window is open. Behind it is the kitchen, and people are asleep there. Wait for all three bands, also the Maharaj’s own. Inside, press “Let them go” first.
- **NEW** Brick by brick, and no noise. The watch comes past here again and again. When it comes, step back north, away from the wall, and go on when it has gone by.
- **NEW** Your first men walk with the wedding by themselves. Lead the two other bands to the back of the house: they wait at the ring until midnight. Keep out of the red rings: so far the watch can see.
- **NEW** Blades in the dark, and unarmed people between them! Press “Let them go”!
- **NEW** A watchman is looking at these men. Out of his light, quickly!
- **NEW** The old window is open, and it stays open. But the watch is here: step back first, and go in when it has gone by.
- **NEW** Midnight. The wedding is over, and the Maharaj’s own band waits for your word. Bring it behind the house too, out of the light. Then go to the old window with all three.
- **NEW** Women and servants start up from their sleep. Nobody here has a weapon. Press “Let them go” before the guards come!
- **NEW** The watch of the last houses stands across the lane. Strike them down, all together, and then go on!
- **GONE** Women and servants start up from their sleep. Nobody here has a weapon. Let them out before the guards come!
- **GONE** Your first men walk with the wedding by themselves. Lead the two other bands to the back of the house.
- **GONE** Midnight. The wedding is over. Keep out of the light and go to the kitchen wall behind the house.
- **GONE** A watchman is looking this way. Out of his light, quickly!
- **GONE** The watch of the last houses stands across the lane. Through them, all together!
- **GONE** Blades in the dark, and unarmed people between them! Let them out!
- **GONE** Brick by brick, and no noise. If a watchman comes by, step back into the lane.
- **GONE** The old window is open. Behind it is the kitchen, and people are asleep there. Wait for all three bands before you go in.

### js/missions/shivaji_rain.js

- **NEW** They fall back. Send the wounded back to drink and rest, and bring rested men forward. If the men behind did not strike, release “Hold”.

### js/missions/shivaji_sinha.js

- **NEW** Uday Bhan stands before the hall with his last men, and now he can be struck. All together!
- **NEW** They fall back to the hall. Uday Bhan stands there with his last men, and now he can be struck. Draw breath first, away from the hall, and then go together.
- **NEW** Quietly. Two men are up already and have let down a rope. It hangs at the ring. Whoever stands in the ring climbs up, one man after the other. Keep away from every guard, not only from the lamps.
- **NEW** A guard is looking at these men. Away from him, and out of the light!
- **NEW** His guards stand close round Uday Bhan and lead him to the hall. Nobody can strike him now. First beat the men who come from the rest of the fort.
- **GONE** His guards lead Uday Bhan back to the door of the hall. He will come out again.
- **GONE** Quietly. Two men are up already and have let down a rope. It hangs at the white ring. Whoever stands in the ring climbs up, one man after the other. Keep away from every guard, not only from the lamps.
- **GONE** They fall back to the hall. Uday Bhan stands there with his last men and does not think of flight. Stay away from the hall and draw breath, wait for the men at the rope, and then go together.
- **GONE** A guard is looking this way. Out of the light!

### js/missions/shivaji_sixty.js

- **NEW** A guard cries out. The nearest houses are waking up! Three trumpeters apart, wherever they are, and sound the trumpets before they can count us!
- **NEW** We are inside. Not a word. Spread the trumpeters, and keep away from the marked guards and from the soldiers asleep before their houses. It is enough if the large rings reach them.
- **NEW** A guard is looking at this man. Away from him, and out of the light!
- **GONE** A guard cries out. The nearest houses are waking up! Sound the trumpets before they can count us.
- **GONE** We are inside. Not a word. Spread out.
- **GONE** A guard is looking this way. Out of the light!

### js/missions/shivaji_vellore.js

- **NEW** Sajra has its first gun. It fires at their storehouses by itself: leave it on the hill.
- **GONE** Sajra has its first gun. Fire at their storehouses!
