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

## On the village release (6552f60, 27 December)
These are the numbers that count now. The patches for `khatoli` and `hinduvat` are already in the release. The Stone stands there in its old short form (about 3 minutes); for it use `full_stone_village.patch`, not `full_stone.patch`. The other six go on it, each alone or all in this order: `bazbahadur`, `dholpur`, `bayana`, `khanwa`, `udayagiri`, `raichur`. All six together were measured. The first table above is the old measurement without villages.

Length is that of the battle itself, after the time of building (about 6:20 on Medium). "Before" is without my patch; for all but Khanwa it was measured without villages.

| battle | before | after, good plan | good plan, Medium | slow hand, Medium | good plan, Easy / Hard | nothing, all levels | fought |
|---|---|---|---|---|---|---|---|
| bazbahadur | 5:48 to 5:57 | 8:44 to 8:52 | 6 of 6 | 4 of 4 | 3 of 3 / 5 of 6 | lost | 183 of 184 |
| dholpur | 1:38 to 1:48 | 4:24 to 4:51 | 6 of 6 | 4 of 4, 5:30 to 6:32 | 1 of 1 / 4 of 4 (before 1 of 4) | lost | 209 of 219 |
| bayana | 4:55 to 5:05 | 7:52 to 8:02 | 6 of 6 | 4 of 4 | 1 of 1 / 4 of 4 (before 0 of 2) | lost | 93 of 93 |
| khanwa | 1:29 to 1:47 | 7:53 to 10:35 | 6 of 6 | 4 of 4, 8:09 to 10:37 | 3 of 3 / 6 of 6 | lost | 218 of 218 |
| udayagiri | 7:58 to 8:17 (with villages; slow hand 0 of 4) | 8:33 to 9:19 | 6 of 6 | 4 of 4, 9:26 to 9:51 | 1 of 1 / 3 of 4 | lost | 144 of 144 |
| raichur | 3:51 to 6:37 | 5:46 to 10:43 | 6 of 6 | 4 of 4, 6:26 to 7:33 | 2 of 2 / 4 of 4 | lost | 154 of 159 |
| stone | 2:39 to 3:14 (release); full form with village: 0 of 4 | 8:06 to 8:22 | 6 of 6 | 4 of 4, 7:44 to 8:31 | 2 of 2 / 4 of 4 | lost | 306 of 307 |

All patches of this table also go on 32825ed, where The Stone was measured. Once more there, one seed each: `khatoli` 8:11 and slow hand 8:25, `hinduvat` 8:06 and 8:12, all won.

**The Stone with the village (`stone`).** It could not be won because men trained in the fort ran down after the enemy and wounded Ulugh Khan away from his camp; each time 24 riders came to help him. Now these men hold their places like the garrison, Ulugh Khan stays in his camp until the stone has fallen, and help comes only when he is attacked there. The guard stays at 0.95. Two weaker plans win on Medium as well, one seed each: riding out at once (many losses) and never riding out.

**Khanwa (`khanwa`).** Babur's wound alone no longer ends the battle. He sends fresh troops to the wing that gives way, as his memoirs tell: three times to the wing that is attacked first, twice to the other. New men of the princes come up as well. When the guns are silent, his household troops stand before the tents in three lines. The Maharana is hit at the latest after 140 seconds (72 before), and each success gives the army more time. Riding straight at Babur and attacking the front of the wagons both lose (2 of 2 each). The practice player now walks back to the guns when it was driven far away.

**Changed since the first hand-in.** Udayagiri: 42 spearmen and as many swordsmen come up the finished road (20 before), and the guards of the carriers grow more slowly. Baz Bahadur on Hard: the later lines are 45 % smaller. Dholpur on Hard: smaller troops from the tents, more fresh men. Raichur: the numbers of the other thread are kept (guns, fright, crossing), mine are added.

## Tests
On the release with all six patches: `campaign`, `leaders`, `mended`, `texts` all well. `played` shows nine faults (Haldighati, Purandar, Chittor); the release shows the same nine without my patches: these checks do not yet know the time of building. `tools/tests/see.mjs` is new: it shows the panel and where the men stand. Nothing was played in a browser or by a person.

## The look in the browser (27 December, on 1359d28)

All nine battles were played by the practice player in the page at 1920x1080 and photographed: the village, the enemy's coming, each new line, the end page (`tools/tests/looks.cjs`). `tools/tests/seen.mjs` lists every group that appears in sight of the player and everybody who stands where nobody can walk. The patch is `tools/jobs/mends/looks.patch`, now renewed for the release 64cf6d4; the seven battles themselves are online already.

Mended:

- **New men came out of nothing** in all seven battles (up to twenty at once, some among the player's own men). Now they step out of tents or houses close by, or start at the nearest place nobody sees and walk in. One file does it, `js/missions/arrive.js`; a battle asks for it with `walkin: true`. Left as they were: Ajja, who takes the Maharana's place at once; the Portuguese at Raichur, who are there "twenty days later"; the men who come out of the mine at The Last Gate.
- **Hammir Dev Chauhan stood inside a building** the player had put on the spot where he waited. While the village is built, men now step aside.
- **Lines that were hard to read**: Dholpur showed bare numbers ("Farmuli thinks: 64"), now "Farmuli may come in 1:04" and "Mian Maruf leaves in 0:28"; at the end "The road to Bayana is free", not "0 men". Khanwa: "1 man", and "The army keeps heart for 3:26" on one line; after the victory "Babur’s household troops are beaten". Baz Bahadur: "Villages visited: 2 of 4" and "Alive: 85 of 148. Keep over half", each on one line. The Stone and The Last Gate count down in minutes and seconds.
- **Long names on the small cards** (three lines, over the edge): Ajja Jhala, Figueiredo, Hammir Dev (the son of King Porus has a short name in the release already). The full names stay everywhere else.

Nothing to mend: no line is cut off, the end pages fit, nobody stands in water. Hydaspes, Kalinga and The Last Gate are clean apart from the names and the countdown. In Hydaspes and Kalinga the enemy's ground is black until somebody has been there; that is meant so.

After the change, Medium: good plan and slow hand won every run of the seven battles on 1359d28 (Khanwa 8:10 to 10:27, Baz Bahadur 8:46 to 8:52, Dholpur 4:38 to 6:11, Bayana 7:57 to 8:00, Udayagiri 9:07 to 9:43, Raichur 7:09 to 7:33, The Stone 8:04 to 8:14). Before that, on 32825ed, one slow hand of four lost Udayagiri. Doing nothing lost every battle. Hard with the good plan, on 32825ed: 4 of 4 everywhere but Baz Bahadur, 2 of 4. Baz Bahadur was measured again on 1359d28: 6 of 8 with the men walking in, 8 of 8 without. Hard has become a little harder there, because the men of the villages and those who close the pass arrive some seconds later.

`played.mjs` had been taught the village online already; one check still looked for "Man Singh" without "Raja" and is mended in the same patch.

## The slow hand of village.mjs (27 December, on 64cf6d4)

Why the numbers differed: `full.mjs` lets the slow hand at Udayagiri press the two buttons of the battle ("Shields to rock", "Stonecutters to rock"); `village.mjs` let it move the shields and the stonecutters by hand, a plan for a quick hand. An order arrives every four to five seconds, so the stonecutters stood under the stones before the shields were there. Baz Bahadur was lost with the older guard of the village; with `guard: 1`, online now, it is won.

`tools/jobs/mends/udayagiri_slow.patch` puts the plan "buttons" into the practice player and into the table SLOW. Nothing in the game is changed. Udayagiri, Medium, slow hand: 8 of 9 (before 1 of 3); Easy 3 of 3; "buttons" with a quick hand on Hard 3 of 3; doing nothing loses on Easy and Medium, and the bad plans still lose. A slow player who does not use the buttons still loses often.

Slow hand, Medium, seeds 1 2 3, `village.mjs`: on the release alone Baz Bahadur, Dholpur, Bayana, Khanwa and Raichur 3 of 3. With both patches Baz Bahadur, Dholpur, Bayana, Raichur, The Stone and Udayagiri 3 of 3, Khanwa 2 of 3 (5 of 6 over seeds 1 to 6).

`played.mjs` has one fault on 64cf6d4 without any of these patches: The Pass on Easy is not lost without an order within 116 seconds.

## How late do helpers come who walk in? (27 December, on b035dfd)

Timed with the slow hand on Medium, seed 1, for the player's own men: the last of those who arrived was there after 0 to 5 seconds, in Khanwa, Bayana, Dholpur, Raichur, Baz Bahadur and The Stone. Some never arrive, because they get another order or meet an enemy on the way. At Udayagiri only the enemy's carriers walk in within sight. Narrai and Kalinga do not use `walkin` at all. Nobody is 15 seconds late, so nothing was changed.

Khanwa: the way was not what cost the victories. On 71ab86b without the later ride of the wings, the slow hand won 12 of 16 with nobody walking in and 4 of 10 with it. Most defeats fell at 11.1 to 12.5 minutes, when the wings of Padshah Babur ride straight at Raj Rana Ajja. The later ride of the wings in the release cures that: 10 of 10 on b035dfd.

Slow hand of `village.mjs`, Medium, on b035dfd: Khanwa 10 of 10; Dholpur, Bayana, Baz Bahadur, Raichur, The Stone 3 of 3 each. Udayagiri with the plan "buttons", on 71ab86b: 10 of 10. The Stone is the tightest of them: one more run with my timing tool was lost.

Tried and not needed: the player's own men walk in with a plain march instead of a march that attacks (Khanwa 9 of 10, no gain).

## Rivers leave the old land in soft bends: seams3 (27 December, on 22f188a and 766b217)

`tools/jobs/mends/seams3.patch.gz`: 35 lands, `tools/geo/bigland.py`, one line in `js/tallgrass.js` (a clump at 103.99999999 was stored as 104 and stood on bare earth), three notes in docs/places. Without index.html: stamp afterwards.

- Checked by numbers for the 39 battles whose land changes: nobody and nothing stands in new water, both sides still reach each other, the way between them is at most one tile different. Some fords far outside the field are gone (Seleucus 8 to 5, Narmada and Diwani 5 to 3, Narrai, Mohi and Kanchi one each); those of the battles stay.
- Looked at on a drawing of every land, before and after: none lost its river. Pavankhind, where the stream is narrower than a tile, also in the page: it flows through.
- Slow hand, Medium, seeds 1 and 2, before and after: 36 of 39 battles win all four runs. Kalinga wins seed 1 and is not over after 30 minutes with seed 2, both before and after. Delhi is lost after 5.7 minutes in all four, so not through the river.
- **Left out: Haldighati** (both battles stand on it). On the side of Amber the slow hand wins 10 of 10 on the old land and 8 of 10 on the new, with more men lost. Whoever runs bigland.py for it again gets the new river.
- `regions.mjs` has one fault with and without this patch: mewar 161, age 3, seed 194: a spearman is shut in.

## Delhi, Kalinga, and the spearman who was shut in (27 December)

Three patches in `tools/jobs/mends/`, cut on 766b217e with `seams3`. They touch different files and go on in any order.

**Delhi (`delhi2.patch`).** The slow hand lost every time because of the test, not the battle: its plan gave each man an order of his own and changed it every moment, which one order in four or five seconds cannot carry. There is now a plan of its own for it (`stages` in `bajirao_play.mjs`): the troop of the Peshwa goes as one and falls back in stages, the wings wait, the sign is given when the battle asks for it. With this plan alone, the battle as it was, Medium was won in 6 of 8 (all of seeds 1 to 6). Changed in the battle:
- Easy lost 2 of 4 with that plan, for its own riders were weaker than on Medium. They now hold out as long, and the turn stuns as it does there.
- The armies come later: after 330 s on Medium and 345 on Easy (285 before, and still on Hard). The time from then until the last road is shut is the same.
- When the second force will not follow, a message now says so: "They do not follow. Ride nearer to them, then fall back slowly."

| Delhi | won |
|---|---|
| Medium, slow, seeds 1 to 10 | 8 of 10 (1 to 6: all six), 4.0 to 5.3 minutes |
| Easy, slow | 6 of 6 |
| Hard, plan `turn` | 4 of 6 |
| Hard, plan `stages`, quick | 2 of 6 |
| doing nothing, each level, 3 seeds | 0 of 9 |
| the bad plans on Medium | 0 of 5 |

In every victory both forces of the city were beaten first. It stays short, under the eight minutes we aim at: the story is a ride of one day that ends by going away.

**Kalinga (`kalinga_end.patch`).** Seed 2 did not end because the plan of the test could not begin. It marched with soldiers worth 44 places; the limit is 60 people, and 17 villagers and the king leave room for 42. The city stood whole, the Royal Hall in its middle with 37 people, and nobody attacked it. A quick hand stood still in the same way. The plan now marches with 40. In the battle only one thing is new: when a sally is beaten off, a message says so, and later ones say to march while the city has few men. The first message already tells where the city lies.

| Kalinga | won |
|---|---|
| Medium, slow, seeds 1 to 6 | 6 of 6, 5.6 to 6.2 minutes |
| Medium, quick | 6 of 6 |
| Easy, slow | 3 of 3 |
| Hard, quick | 5 of 6; seed 3 had no end after 30 minutes, not looked into |
| doing nothing, each level, 2 seeds | never won (measured before the plan was corrected; doing nothing does not use it) |

An army that marches early wins in about six minutes. That is under the eight we aim at, and I have not made it longer.

**Shut in at the start (`shutin.patch`).** The spearman was first placed well. Then `inSight` (`js/levels.js`), which moves people out from behind trees, took the nearest open place without asking whether a way leads out of it. Now it takes only places that can be reached from the hall. Over 378 open matches (every region, three sizes): 3 with somebody shut in before, none now, and nobody hidden. `regions.mjs`, `levels.mjs`, `newstart.mjs`, `saves.mjs`, `campaign.mjs`, `texts.mjs` and `tallgrass.mjs` are well.

## Four battles fought longer: Kalinga, Gujarat, Sixty Men, Pune (27 December)

Patches `kalinga_full`, `full_ahmedabad_akbar`, `full_panhala1673`, `full_pune` in `tools/jobs/mends/`, cut on 1811140e with `shutin`, `kalinga_end` and `delhi2`. Each goes on alone, and in any order.

**Which ones.** Every battle was timed anew on that state, Medium, good plan, two seeds. The shortest: Pune 3.4 minutes, Delhi 4.0 (stays, as decided), Sixty Men 4.2, The Ride to Gujarat 4.2, The Hot Dish 4.5, Sinhagad 5.5, The Last Ride 6.5, The Last Hunt 7.3, Vellore 7.5, Out of Panhala 7.6, The Road from Surat 7.9. All others take 8 or more, with their village where they have one. None of the three taken is in Rudrama's lists.

| Won, and minutes | Medium, slow | Easy, slow | Hard, good plan | Doing nothing |
|---|---|---|---|---|
| Kalinga | 8 of 8, 9 to 14 | 3 of 3, 8 | 6 of 6, 8 to 17 | loses on all three |
| The Ride to Gujarat | 6 of 6, 8.5 (was 4 to 5) | 3 of 3, 7 to 8 | 6 of 6, 7 | loses on all three |
| Sixty Men | 5 of 6, 9.5 to 11 (was 6 to 8) | 6 of 6, 7 to 9 (was 4 of 6) | 4 of 6, 8 to 9 (was 3 of 6) | loses on all three |
| A Night in Pune | 8 of 8, 5 (was 4) | 3 of 3, 5 | 6 of 6, 4.5 | loses on all three |

**Kalinga.** After the gate the people of the city stand three times: in the streets by the wall, in the market, before the Royal Hall. Each time more come out of the side streets when most are down. Between them is a lull in which wounds heal (not on Hard) and fresh men come from the camp. As long as one stand is left nobody can strike the hall, and nobody is shot from it either: at first the hall and the towers shot a whole army down while it could not strike back. It works through the northern and eastern gates, too. The sallies grow after the sixth, so the battle does not hang open any more: doing nothing on Easy had no end after 30 minutes and now loses after 32. Hard, seed 3, which had no end, is won in 14 minutes; the patient plan had waited for an army that it could no longer raise.

**The Ride to Gujarat.** The four bodies came almost at once. Now they come one after the other, with a lull before each, if the surprise succeeded and the city was called. The Mirza's riders come back twice at the end. Whoever wakes the camps too early still has them all at once.

**Sixty Men.** When the fort is taken it grows light, and those who ran out see how few had come. They come back to the gate three times, until Annaji Datto is up. No guns among them: one man with a matchlock outside the shut gate had shot everybody inside, and nobody could get at him. On Easy and Hard the sixty are a little hardier.

**A Night in Pune.** If they came in quietly, the watch outside hears nothing until the Khan is found. Three doors to search, with guards behind two of them; then the son of the Khan with his men; then the Khan. On the way home the last watch stands across the lane. It stays under eight minutes: it was a raid that was over quickly.

**What is told and what is ours.** Told: heavy losses at Kalinga; that the Khan's son was among the first to come to his father's help (a search confirmed it on popular pages; the old book itself could not be opened from here). The son is not shown as a person of his own, and nobody says in the battle what became of him; the afterword does. Ours: the three stands at Kalinga, the order of the bodies in Gujarat and those who come back, the return to the gate of Panhala, the doors in Pune and the watch across the lane. Stories, hints and afterwords are unchanged, so nothing has to be recorded again.

**Checked.** Each battle saved and loaded again and again while it was played: all four still won. `campaign`, `texts` (0 faults), `saves` and `quiet` are well. Kalinga, Sixty Men and Pune were looked at on the screen, Gujarat was not.

**To know.** Some wrong plans win now and then: in Gujarat Padshah Akbar riding ahead alone (1 of 2, as before), at Sixty Men on Easy fighting without trumpets (1 of 1). A Kalinga army that is beaten in the city needs six to eight minutes to be raised again; that is where the long games come from.

### Kalinga once more, on c1f4a63 (27 December)

`kalinga_full.patch` is cut anew on c1f4a63, where `first_kalinga` is online; the other three fit there unchanged. It takes in what the newcomer's games showed (`PLAY-FIRST.md`):
- Room for 80 people (was 60). On Easy the sallies come every 260 s (was 200).
- When 28 soldiers stand ready and none is near the city for a minute, a message says so and shows the place: "35 soldiers stand ready, and that is enough. Leave ten beside Samrat Ashoka and march on the city with all the others." It comes again every three minutes, and between the stands it names the next one.
- **A trap in my first version, found with a player who waits:** in 2 of 24 games the last man of the first stand waited at his old post outside the ring, and the battle was open for 45 minutes. Now the guard of the gate comes to the ring, and the last three always come at the attacker.
- The goal "They come out against the camp in ..." is hidden while there is fighting in the city, for then nobody comes out.

| Won | Medium | Easy | Hard |
|---|---|---|---|
| Slow hand (Hard: quick hand), first plan | 6 of 6, 8 to 16 minutes | 3 of 3, 8 | 6 of 6, 8 to 17 |
| Slow hand who marches only when the message comes | 6 of 6, 9 to 11 | 6 of 6, 9 | 6 of 6, 10 to 17 |
| Slow hand who marches after a minute with too few | 6 of 6, 12 to 16 | 6 of 6, 7 to 12 | 6 of 6, 12 to 18 |
| Doing nothing, one seed | loses, 25 | loses, 35 | loses, 20 |

None of these games stayed open. Not measured: an army with more than 60 people, for the practice player never raises more. A player who uses the new room will find the battle easier than these numbers say.

## Four more battles fought longer: The Hot Dish, Sinhagad, The Last Ride, The Last Hunt (27 December)

Patches `full_hotdish`, `full_sinhagad`, `full_lastride`, `full_lasthunt` in `tools/jobs/mends/`, cut on 3fe2e8d. Each goes on alone and in any order on 4c5b338, too. They also mark in `docs/places/` what is told and what is ours.

| Won, and minutes | Medium, slow | Easy, slow | Hard, good plan | Doing nothing |
|---|---|---|---|---|
| The Hot Dish | 10 of 12, 6 to 6.5 (was 12 of 12, 5) | 3 of 3, 6 | 11 of 12, 6 to 6.5 (was 6 of 12) | loses on all three |
| Sinhagad | 6 of 6, 7 to 8.5 (was 6 to 7) | 3 of 3, 7 | 6 of 6, 7 | loses on all three |
| The Last Ride | 11 of 12, 7 to 11 (was 10 of 12) | 6 of 6, 8 to 10 | 10 of 12, 6 to 8 (was 10 of 12) | loses on all three |
| The Last Hunt | 5 of 6, 8 to 9 (was 7 to 8) | 3 of 3, 6 to 8.5 | 6 of 6, 8 to 9 | loses on all three |

**The Hot Dish.** At first three bodies of the vanguard, one after the other, before the army of the king shows itself. At the end his riders stand across each road into the hills. Only the host with its elephants is still to be fled from. On Easy and Medium 42 percent of those who are alive when the retreat begins must get away, on Hard half of them. (Before: half of all.) The Hard figure was measured before the last change, which touches only Easy and Medium.

**Sinhagad.** When Uday Bhan is beaten men still hold the horse lines, and then the southern gate, each with help from the side and a lull between. Morning comes after 16 minutes (was 14).

**The Last Ride.** On Hard one could win without a single blow (4 of 12 games before). Now the riders stand twice beside Sidhoji Nimbalkar before they ride on, and fight once more before the gate of Patta, with help from the fort. Some of his fresh riders come along, and he holds a little longer.

**The Last Hunt.** When both towns are free the soldiers of the small posts come twice to take Udaipur back. This also closes the side door of `FOUGHT.md`: who took the towns early won in the second in which Jagannath Kachhwaha went home.

**Sixty Men on Easy without trumpets** is no side door: 6 of 6 games of the two wrong plans were won, but 82 or 83 enemies fell in each, and all three returns to the gate were fought. Nothing changed.

**A fault found on a picture.** In my first version of The Hot Dish the riders before the hills came and were counted as beaten in the same second. The numbers above are from after the mend.

**Checked.** Saved and loaded all the time while playing: The Hot Dish 7 of 8 won, The Last Hunt 7 of 8 (the same as before), Sinhagad and The Last Ride 1 of 1. `campaign`, `texts` (0 faults), `saves`, `quiet`, `mended` are well. All four and The Ride to Gujarat were looked at on the screen; the riders before the hills in The Hot Dish were not looked at again after the mend. No story, hint or afterword was changed.

**To know.** On Easy, The Last Ride can be won in 4 minutes by leaving every load at once (before, that lost). The two fights are fought then as well.

## Battles that could stay open, and Sixty Men again (27 December, `still.patch`, cut on 634f2d57)
- Asked: does a last man wait outside a ring anywhere? Gujarat, Sixty Men, Pune: 24 seeds on each of three levels, 216 games, none stayed open. Gujarat and Pune were won every time.
- A second test: a player who stops giving orders half way (10 seeds, Easy and Medium). Gujarat, Sixty Men, Pune, The Hot Dish, Sinhagad and The Last Ride always ended. **The Last Hunt** (13 of 20) and **Kalinga** (9 of 20) did not.
- The Last Hunt: when Jagannath has gone home and nobody attacks the towns, their soldiers march out after 170 seconds and look for the Maharana. Kalinga: an army that only stands in the city is attacked by its people after 80 seconds of quiet, and after nine minutes without a fight in the streets the city raises new men.
- Sixty Men: the earlier "5 of 6" for a slow hand on Medium came from too few seeds. Over 24 seeds it was 14. Now the men of the fort do not all come back in the same second but one after another, and the sixty hold out longer: 20 of 24 on Medium, 19 of 24 on Hard (16 before), 24 of 24 on Easy. Doing nothing loses. On Medium the plan without trumpets still won one of two, by a hard fight.
- On the version of 634f2d57 (slower walking, enemy camp, longer time to build), with a player who stops only after the battle has begun: Kalinga 12 of 12 and The Last Hunt 11 of 12 won, Sixty Men slow on Medium 6 of 8, none open. The larger figures above are from the version before and were not all repeated.

## First Steps (27 December, `first_steps.patch`, cut on 634f2d57)
- A lesson that is played: `js/missions/firststeps.js` (land, eleven tasks, rules), `js/firststeps.js` (button, offer, glow, last page), `css/firststeps.css`, test `tools/tests/first_steps.cjs`. Small lines in `main.js`, `ui.js`, `campaigns.js`, and the unit `robber` in `data.js`.
- It opens from How to Play, and is offered once in the panel of Single Player to whoever has never played; "Later" is remembered. It is built like a battle but stands in no campaign and counts for none.
- The land is a corner of the Godavari country, always the same. Everything there is ours; no history is told.
- Tasks: look round, choose a villager, fruit, a new villager, a house, wood, a barracks, three spearmen, a box round them, send them, drive four robbers from an old camp. What is done ahead counts. "Skip this task" does it for the player, "Show me where" comes when the ring is out of sight, "End the lesson" is always there.
- It cannot be lost: goods never run out, the robbers stay where they are and run away when beaten, wounds heal, a hall that was torn down stands again. Fifteen minutes without an order change nothing.
- The robbers have a figure of their own since the second patch, see below.
- After merging: `python3 tools/stamp.py`, since two scripts and a stylesheet are new.

## First Steps for the finger and for a slow newcomer (27 December, `first_steps_2.patch`, cut on a65a7d3)
- **How it was tried:** the test now has a player who knows nothing but the words, the ring and the light, waits 4 to 6 seconds between two actions and errs at every task: he loses the villager from the choice, puts a house where none can stand, sends for a tree at the far edge, leaves a building half done, orders one spearman and clicks elsewhere, chooses one of three, sends one alone, calls everybody back out of the fight. With the mouse at 1366 x 768, with a finger at 390 x 844 and 844 x 390, every task played, none skipped.
- **What left a player without help, and is mended:**
  - A villager or the spearmen were no longer chosen, but the words still said "tap the fruit". Now the words say to choose first, and the ring goes to the people.
  - Building was told in one long line. Now it comes in steps: press the button, click the ring, on a phone press the hammer, which glows. A wrong place is explained.
  - A tree too far away, a building nobody works on, one or two spearmen instead of three, one man sent alone: each has its own words now. When one spearman has gone ahead, the ring goes to those who stayed behind; and if he already stands in the middle of the ring outside the village, the ring lies beside him, because a finger would choose him instead of sending the others. Both were found by the test player, who really stuck there.
  - With a building in the hand, "Skip this task" and "End the lesson" could not be pressed. In the lesson they can.
  - The edge of the screen cannot always be reached in a small window: the arrow keys are named too.
- **The robber** (`robber`): `assets/sprites/robber.png`, `tools/blender/robber.py`, all sheets, sizes and states as the spearman. Patched cloth that does not match, shaggy hair with a rag round the brow, a knobbed club, a small shield of raw hide with one wooden knob. The first draft had a wound turban and a beard and looked like people who really live; both were taken away. A rag at the waist has the owner's colour. Nothing known, all ours.
- **Result:** at 4 to 6 seconds between two actions the lesson took this player 7.4 minutes with the mouse and 7.5 on both phones; it is still a test player and no real newcomer.
- **To install him:** the picture `assets/sprites/robber.png`, and the entry in `tools/jobs/mends/robber.json` under `units` of `assets/sprites/manifest.json`. No wet lines are needed: `wet.json` holds buildings only. The patch takes the line `art: 'spearman'` away, so picture and entry must go in with it.
