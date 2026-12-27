# Single Player as a newcomer, with the mouse only

What a newcomer does not understand, cannot find or cannot do in time. Worst first.

**How it was played.** The player is a modelled hand (`tools/tests/open_hand.cjs`), not a person: real mouse events on the real page, 1.7 seconds for a click, 4 seconds to think, houses only after "No room", a Barracks after 4:00, marching with 25 soldiers. It uses what How to Play and the screen say. The page was left at its defaults apart from the level, the opponents and, for Narmada, the land.

**How far to trust it.** One match for each line, so a time is an example and not an average. The first round was played on 30acec9a with the gathering mend, the second on the same with `open_words.patch`. Between the rounds the hand changed too: it reads the new line in the goal box, clicks rocks where they are seen, and uses Attack (Q) once told to. The two rounds therefore show the mend and the better hand together. Neither round was played on the newest version (22f188a7), where fruit, stone and gold are kept near the hall; there only the tests below were run.

## The matches

| Level | Land, rival | First round | Second round | Marches of the rival (second round) |
|---|---|---|---|---|
| Easy | Mewar, raider | won 23:35 | won 22:15 | 11:04 3 men, 13:57 4, 18:07 5 |
| Easy | Punjab, builder | won 43:37 | won 23:03 | none before the end |
| Easy | Narmada (broad river), builder | hand left the match by mistake at 20:58, see 3 | won 16:08 | none |
| Medium | Mewar, raider | won 23:05 | **not decided at 45:01** | 8:06 3, 10:51 4, 13:46 5, 34:12 5, 37:11 5, 40:34 9 |
| Medium | Punjab, builder | won 42:07 | won 30:55 | 27:19 11 |
| Medium | Narmada (broad river), builder | won 15:56 | won 16:26 | none |
| Medium | Odisha, two opponents (builder, elephant) | stopped by me | won 29:55 | 10:24 6, 15:07 7, 17:38 7, 22:44 14 |
| Medium | Ganges, one opponent and one friend | stopped by me | won 18:43 | 10:21 6 |

No match was lost. Easy with two opponents was started and stopped before its end, so there is no result for it.

## What goes wrong, worst first

1. **Nothing could be gathered by mouse.** A right click on fruit, trees, stone or gold gave no order. Mended and online. `tools/tests/clicks.cjs` now guards it, with all other common orders.

2. **The other town is not found.** After setting out (about 12:00) the army marched 5:04, 5:29, 5:53, 6:11 and 6:39 before it struck a building in five matches of the first round; once only 2:04. In the second round it took 1:57 to 3:34 in all seven matches that had to search. *Mended:* until a building of the rival is seen, the goal says "Nagda lies north of the Royal Hall."

3. **A won match is thrown away by a click.** The page with the numbers opens under the pointer, and "leave" lies where the soldiers are trained. A click already on its way leaves at once, and the victory page is gone. Shown with a real click: before the mend the page is left, with it the click does nothing and a later one works. That is very likely what ended Narmada Easy in the first round. *Mended:* the buttons sleep for 1.2 seconds.

4. **A right click on a building makes soldiers defenceless.** They strike the wall and do not answer whoever strikes them. Tried with 24 men on Mewar Medium, four seeds, on an older build: right click left 1, 0, 10 and 22 alive, Attack (Q) beside the house left 5, 11, 18 and 19. *Mended in words only:* said once in a match. Better would be that soldiers struck by an enemy turn on him and then go back to the building. That changes the strength of both sides, so I left it alone.

5. **Winning drags on after the hall has fallen.** Mewar Medium, second round: the hall fell at 19:04 and again at 27:38. At 20:02 Nagda had 6 villagers, no soldier and 10 buildings; at 35:03 it had 19 villagers and 15 buildings. Much of this is the hand's own fault: it waited with 31 soldiers from about 20:00 to 31:34, then sent 16 and 11 men who all fell. But nothing on the screen says "now, before they build again".

6. **Goods lie unused, and gold is missing.** At 10:00 there were 1100 to 2500 food in every match, and gold seldom above 250. At the end of the 45 minutes there were 9953 food and 26 gold. *Mended in part:* when the gold is dug out, the message names the Market.

7. **Houses always come too late.** "No room for more people" came 4 to 14 times a match in the second round. The message is clear, it only comes when it is too late. I would say it once at three places left: "Soon no room for more people. Build a house."

8. **"No more room inside" without saying where.** A click meant for a rock behind a house sends villagers into the house. This looked like a fault of the game, but the hand had clicked the edge that the roof covers. *Mended:* the message now names the house.

9. **The friend is hard to find on the page.** "Ally" only appears after pressing 2 and then "Two teams", all under the word "Opponents". I would write "Other kingdoms" there and show Foe and Ally as soon as 2 is pressed.

## Is the rival unfair?

Mostly no. On Medium the raider came first at about 8:05 with 3 men, then 4, then 5, and the march is announced about half a minute before. The builder and the two-opponent match came at 10:24 or later. *Mended:* the warning now names the side they come from.

Two numbers I would change (not changed, the strength is measured by another session):

- **Easy, builder:** `wave: 7, waveGrow: 2` to `wave: 5, waveGrow: 1`. In the first round Punjab Easy sent 7, 9, 11 and 12 men, more than the raider sends on Medium in its first four marches (3 to 6).
- **Easy and Medium, after the hall has fallen:** at most 8 villagers until a new hall stands, so that a won match ends (point 5).

## Words for How to Play

`index.html` was not touched. The last line of Your first match says only "right click the enemy", which leads straight into point 4. Proposed:

> **Attack.** Choose your army with a box. Press Attack (Q) and click the ground in the enemy's town: they fight whoever comes. Right click a building only when no enemy soldier is near. The goal at the top left says on which side the town lies.

## What was checked

- `tools/jobs/mends/open_words.patch` applies to 22f188a7. On that version with the patch: texts, newplay, leaders, mended, nexttime, quiet and clicks are all well. `newplay.mjs` had to learn the longer message about a beaten army; that change is in the patch.
- `PORT=8123 node tools/tests/clicks.cjs` gives 28 orders and checks by real mouse on Narmada: gather four kinds, hunt, build, help, repair, fields, train, gathering point, walk, attack, Q, patrol, guard, go in and out, box, Army, small map, Idle, fish. Fishing is checked only up to the order, not to the catch.

## Second round of mends: `open_words2.patch` and `open_index.patch`

Cut on 22f188a7 with `open_words.patch`. They answer points 5, 7 and 9 and the line for How to Play.

- **Houses.** "Soon no room for more people. Build a house." is said at three places left, those in training counted, and again only when houses have made more room. It is silent while a house is being built.
- **After the hall has fallen.** "The Royal Hall of Nagda is destroyed. Strike now, before its villagers build it again: its other buildings stand mostly east of the hall. When they fall too, the match is won." This replaces the earlier message, and stays out of campaign battles as before. The eye beside it leads to the middle of those buildings.
- **The page.** "Other kingdoms" instead of "Opponents". Foe and Ally stand there as soon as 2 is pressed; pressing Ally chooses "Two teams" by itself.
- **How to Play.** The line about the attack. It is in `open_index.patch`, which needs `git apply --unidiff-zero`.

Tested: texts, newplay (with two new checks), newstart, tally, quiet, newpages, names and clicks are all well; pictures at 1920, 1366, 1024 and 390 wide. Easy with two opponents and Mewar Medium wait for the new balance.
