# By hand (queue entry 25, `by-hand`)

**Game:** `claude/wizardly-curie-rkbddg` at **a65a7d3** (27 December), as it is. The big lands are in it ("Version 65"; QUEUE.md line 186: do not apply the large patches again).
- **`inside.patch`** from `claude/build-lachit` was applied with `git apply --3way`. It applied with one conflict in `js/missions/kit.js`: the patch adds `export const outside = ...`, and the branch already has exactly that line. The branch's version was kept, so `inside.patch` adds nothing there. Nothing else was changed.
- **Tests:** `tools/tests/inside.mjs` "all right"; `tools/tests/campaign.mjs` "all well".

**How it was played.**
- **Browser:** one headless (hidden), muted Chrome at a time, 1280 x 720, held to two logical processors (20 and 21).
- **Hands only:** mouse and keys through the browser's input, nothing else. Nothing of the game was called or changed. The tool reads only the picture and the clock on the screen.
- **Speed:** normal; the game's speed button was not used. The clock runs while the player thinks, as for a real player, so reactions are slower than a quick hand's.
- **Players:** each game was played by its own player, who had not seen the game's files. Levels: Medium for the battles, Easy for the open match.
- **Pictures:** one at least every 30 game seconds. The small copies are in `station/by-hand/`.

Sections are added after each battle. The worst things stand first in each.

## 1. Khatoli (Maharana Sanga), Medium

**Lost** at game minute 34:47: "Maharana Sanga is badly wounded and carried away". About 55 to 60 real minutes, 4 of them loading.

**Steps.**
- **Village:** barracks at 0:30, houses at 0:57 and 1:24, training from 1:47, stable at 7:43.
- **Scout:** none at the start, so the player trained one, about 10:30; Auto pressed at 11:36.
- **Enemy:** the enemy's base was found at 10:44. The army was sent at 12:52, and the enemy's main house fell at 14:07.
- **King in and out:** into a house at 4:22, out at 4:33.
- **The loss:** attacks 2 to 4 burnt the village. The Sultan's army destroyed the player's army by about 24:30.

**Complaints, worst first.**
1. **The end shows "Maharana Sanga won" before "Defeat".**
   - After the loss the game goes straight to the story page: "What happened at Khatoli: Maharana Sanga won. After about five hours ... the army of Delhi fled". Only after it comes the Defeat sheet.
   - That page is the historical account, but nothing says so. A player reads it as his own result, then is told the opposite.
   - Pictures: `khatoli_0138.jpg` (checked by me), then `khatoli_0141.jpg`.
2. **The Maharana cannot be kept safe, and the game contradicts itself about him.**
   - He marches with the Army group into the melee at the enemy's hall (14:01, `khatoli_0073.jpg`). Later the game says "Maharana Sanga does not go with the army, to stay out of danger", while he stands alone at the old camp and is chased (16:41, `khatoli_0084.jpg`).
   - Hiding him costs morale: "The men look round for the Maharana and do not see him". The warning "Nobody sees the Maharana" stays while he is safe in the hall.
   - The Royal Hall he hid in (2,480 health) fell in about a minute and threw him out among the enemy (18:50, `khatoli_0091.jpg`).
   - A house that looks like any other answers "This house belongs to the story of the battle. Nobody goes in here" (22:37, `khatoli_0106.jpg`).
   - A right click on his own camp tent did nothing visible.
3. **About 4 real minutes of loading with nothing moving but a lamp on a map, no progress shown** (`khatoli_0016.jpg` is the first page after it). The player thought the game had hung.
4. **The last enemy camp is not on the small map.** From 14:22 the goal says "(3 still there)", but the blue tents in the east never show on the small map; the player found them only by clicking about, at 29:56.
5. **Soldiers stand on an enemy tent and do not hit it.** About 20 spearmen and swordsmen were sent at a blue tent at 32:28. At 34:46 they still stood on it, the tent was unharmed, and the goal still said "3 still there" (`khatoli_0137.jpg`).
6. **Most of the army stands while a few fight.** After the enemy's hall fell, enemy riders cut into one corner and the block stood still (14:22 to 14:47); a right click on the enemy moved only some.
7. **"Army" pressed again does not take the others:** with 63 soldiers it chose "60 of 63" again, not the 3 left (12:52 to 13:11).
8. **Gathering points send new people far away.**
   - The hall's new villagers walked to a distant hamlet and stood there (7:09).
   - The barracks' gathering point led to the east edge, the same for a rebuilt barracks (8:09, 28:11).
   - Setting it gives a puzzling text: "No soldiers are chosen, but the Barracks. New people would walk to the enemy and gather there. Right click again if you want that." (22:24, `khatoli_0105.jpg`)
9. **"Come out" turns into "Demolish" on the same place** right after it is pressed (4:33, 19:42), so a double click tears the house down.
10. **Tab** ("next place that trains") cycles through many camp tents that train nothing, and does not reach the stable (9:37 to 9:47).
11. **The scout.**
    - There is none at the start.
    - About 20 seconds after Auto it said "The scout has seen the whole land and is back", while the small map was still mostly dark (11:57).
    - It was dead by 15:20.
12. **Texts.**
    - "Keep the army at home: the battle begins as soon as it attacks", while the enemy's base waits to be attacked.
    - "They are coming from the east" while their base was north (13:48).
    - "Select every Maharana Sanga" for one leader.
    - "Patti" in the spearman's tooltip is unexplained.
    - The chapter's text is cut at the right edge on the campaign map, and the Begin button jumps down when the narration starts.
13. **About 7 minutes with nothing to do** (25:00 to 32:00): the army was gone, and the Sultan's army stood beside the Maharana without attacking.
14. **Small things.**
    - Burnt halls vanish within seconds instead of leaving ruins.
    - The Maharana's picture in the list was blank at the start.
    - He changes between elephant and horse.

**What went well.**
- The art (menu, campaign map, village, camps, story drawings).
- Tooltips name each key and say what beats what.
- The goals box is live ("Attack 1 of 4", "Your men are furious: 52").
- The News log with its eye buttons; the Idle button.
- Clear building ghosts.
- The defeat sheet's "Next time" advice and the statistics.
- Pause really stops the clock.

![](by-hand/khatoli_0138.jpg) ![](by-hand/khatoli_0141.jpg)
![](by-hand/khatoli_0084.jpg) ![](by-hand/khatoli_0106.jpg)
![](by-hand/khatoli_0137.jpg) ![](by-hand/khatoli_0016.jpg)

