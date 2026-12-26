# Played by hand: the battles mended today

Played on 26 December 2026 with `claude/wizardly-curie-rkbddg` at commit `f17c58e`. Each battle ran in its own
visible Chromium window on the NVIDIA RTX 4060 (ANGLE, Direct3D 11). The game was served on port 8105, and all play was
by mouse and the on-screen buttons only. No game file was changed and no game code was called to give orders. The
clock was run faster only while nothing needed deciding. Before each decision the clock was held, a picture taken and
looked at, and then the order given. Every chapter was opened in the browser's storage first; that was set-up, not play.

**The owner stopped play part-way, because the battle maps are being made much bigger.** So 5 of the 11 battles were
played, each once, and the Hard tries were not played at all.

| Battle | Level | Result | Try | Game time | Pace |
| --- | --- | --- | --- | --- | --- |
| First Tarain | Standard | **Won** | 1 | 1:28 | nearly right (see "How far the results count") |
| Panipat: The Vanguard | Standard | **Lost** | 1 | 4:51 | right after 1:17, too quick before |
| Sinhagad | Standard | **Won** | 1 | 3:54 | too quick in game time |
| Khanwa | Standard | **Won** | 1 | 2:22 | too quick in game time |
| Udayagiri (The Road Up the Rock) | Standard | **Won** | 1 | 9:43 | too quick until 4:26, right after |
| Kondavidu, Raichur, Ponda, Vellore, The Last Ride, Sixty Men | Standard | not played | | | |
| Kondavidu, Raichur | Hard | not played: **no evidence either way on whether they can be won** | | | |

**Page errors: none** in any battle. The only missing file was `/favicon.ico` (404), on loading and on going back to the menu.

How bad: **stops play** · **confusing** · **looks wrong** · **small**. Pictures are in
[`played-hand-main/`](played-hand-main/), made smaller.

## How far the results count

The four windows were minimised while I was playing; I did not do that myself. Minimised, and sharing a processor that was at 91 %, each game ran at
about 1.5 frames a second, so its clock went at about a seventh of real time. The "slow person" pause was then counted
in real seconds, so in game time it was much shorter than the owner's 2 s to react and 2.5 s between orders. That
helped the player. Sinhagad and Khanwa were played wholly like that, and Udayagiri until 4:26. They show the battles
*can* be won, not that a slow newcomer *will* win them. First Tarain was played mostly before the other windows
opened, at a normal frame rate.

After the owner's answer, two windows ran at a time, restored, and the pause was counted in game seconds. Panipat after
1:17 and Udayagiri after 4:26 were played at the right pace. Twice a window was found minimised again; the tool now
restores it before every call.

The window size also changed in mid-battle twice (1536×864 to 1463×780). At Sinhagad that made the tester's clicks
miss: they pressed "hold ground" and dropped the chosen men for about 15 s. That fault is in my test set-up, not in the game.

## The worst faults

1. **Udayagiri: the stonecutter count, which decides defeat, disappears from the panel after rock 1. Stops play.**
   "Least 6" stonecutters is the losing line. After the first rock the count, and also "Food in the fort" and "Shields
   beside them", are gone from the task panel (`udayagiri-1-046` still has them, `udayagiri-1-049` does not). The tester
   found the stonecutters at exactly 6 only by choosing the whole army and reading the small number on their picture
   (`udayagiri-1-081`, 8:41, the closest the battle came to being lost). A newcomer would lose without knowing why.
2. **Panipat: Hemu is not marked, and "ride round and take him from behind" cannot be followed. Stops play.**
   After both wings are beaten (3:08), the notice says Hemu comes on his elephant Hawai and to take him from behind. The
   panel counts "At the back of Samrat Hemu: 0 riders". Nothing on the field or the small map shows where he is or which
   way he faces. I lost him and was beaten at 4:51 with 42 of 59 men alive, Ali Quli Khan untouched, and the
   count still at 0 (`panipat-1-030`, `-036`, `-041`).
3. **Panipat: the houses of Panipat town show on the small map as blue squares, like enemy soldiers. Confusing.**
   I took them for Hemu's army and sent the horsemen round the ravine to "behind" them, to the wrong side of the field
   (`panipat-1-033`). This decided the loss.
4. **First Tarain: the first notice reads as "go", and the next punishes going. Confusing.**
   At 0:14 the notice says "Their horse archers are coming. They will not wait for our swords." I took it as a call to
   ride out. At 0:30: "The line went forward too early! The other clans are not here yet, and the enemy comes from both
   sides." The Ghurids on the field went from 16 to 30. Neither the opening hint nor these notices say "hold until the
   other clans come", or show where those clans are (`tarain-1-007`, `tarain-1-013`). It was still won.
5. **Sinhagad: "They give up at 21" never happens. Confusing.**
   The panel says "Enemies in the fort: 15. They give up at 21" and later "4 … give up at 21". They fight on until Uday
   Bhan falls (`sinhagad-1-058`).
6. **Udayagiri: the shield notices go against what is on the screen. Confusing.**
   "Stones from above! Bring shields" came with 26 shield-men there when 6 were needed (`udayagiri-1-029`). "They need
   more shields!" came with 10 to 15 spearmen beside the stonecutters (`udayagiri-1-068`). No button or kind of man is
   called "shields", so the player must guess which men count. Falling stones kept killing stonecutters at rocks 4 to 6
   all the same.
7. **Khanwa: "They hold without the Maharana: 4:58" does not say what it means. Confusing.**
   Nothing says whether to hold out that long or to win before it runs out. The panel lists both wings, but one wing and
   the guns were enough; the battle ended with 3:48 still on it (`khanwa-1-034`).
8. **Khanwa: "The Maharana is hit!" with no enemy near him. Confusing.** He had been sent behind the army and stood at
   100 %. Keeping him safe seemed to change nothing (`khanwa-1-034`).
9. **Sinhagad: the rope and its foot cannot be seen. Confusing.** The hint says "Stand at its foot"; nothing shows
   where. The climb slowed from 14 men up at 0:43 to 18 at 1:37 with no reason shown. It was quick again once the
   rest stood closer to the rock (`sinhagad-1-015`).
10. **Sinhagad: "He will wait there. Draw breath" and then he attacks. Confusing.** After that notice Uday Bhan's men,
    and it seems he himself with his flag, came at the gate (`sinhagad-1-053`).
11. **Notices last only a few seconds and are easy to miss. Confusing.** At Tarain the "too early" notice was gone
    before my picture; at Sinhagad no alarm notice was seen at all, only the panel lines changing. A newcomer looking
    elsewhere, or running the clock fast, misses the one line that explains the battle.
12. **First Tarain: Muhammad of Ghor is not marked. Confusing.** The goal is to wound him; the panel gives only his
    %. When it stuck at 30 % ("His guard closes around Muhammad of Ghor"), nothing showed which rider he was.
13. **Khanwa: ten horsemen are not in the Army button. Confusing.** It chose 73 of 83 soldiers, with no reason given.
    A later notice about "Silhadi's men on the right" probably means them, but they stand at the lower left
    (`khanwa-1-011`).
14. **The Army button also takes the leader who must live** (Khanwa, Panipat). Every order to the whole army sends him
    into the fight, too. Confusing.
15. **Panipat: "elephants fresh" stays as the text while the bar is nearly empty** (`panipat-1-029`). Looks wrong.
16. **Udayagiri: the notice says "northern slope" while the panel says "Gully"**, at the same moment, and the small map
    names neither (`udayagiri-1-034`). Confusing.
17. **Udayagiri: "Stonecutters to rock 2" did not seem to take on the first press**, and nothing said why
    (`udayagiri-1-049`). Confusing.
18. **Sinhagad: the guard who saw us was a dot behind a small house in the dark** (`sinhagad-1-042`). The hint warns only
    of lamps, so the dark edge looked safe. Confusing.
19. **Khanwa: the village is drawn on the small map in the player's red**, so it looks like our men behind the enemy
    (`khanwa-1-013`). Looks wrong.
20. **Khanwa: "Guns still firing: 0 of 4" stays in warning red** after all are silent (`khanwa-1-063`). Looks wrong.
21. **Grammar:** "1 men are up on the rock" (Sinhagad, `sinhagad-1-013`); "1 sacks" (Udayagiri). Small.
22. **Start view very close.** At Tarain the enemy cannot be seen until they hit; one wheel step out showed the lit
    patch tiny. Small.
23. **Panipat: the guns cannot be seen until you are near**; a ring with two carts is the only sign of where they
    are. Small.
24. **After winning Udayagiri, the panel behind the victory box still read "Beat the men at the gate".** The text on
    its chapter card is cut off and must be scrolled. Small.

## The battles

### First Tarain (Prithviraj Chauhan), Standard: won on try 1, 1:28

47 men: spears, archers, elephants, horsemen on both wings. I took the 0:14 notice as "go" and marched everyone north,
and was told the line went too early; a second Ghurid line came down from the north and rode into our back. I turned
the whole army on their red flag. A long, even fight followed: 47 to 17 of ours, 30 to 1 of theirs. Muhammad of Ghor
went to 30 % and stuck ("His guard closes around him. Thin out his army first."). A last march-and-fight to the north
brought "Muhammad of Ghor is wounded in the arm! … The Ghurids are running!" Victory at 1:28; 30 of ours and 36 of
theirs dead.
**Turning point:** `tarain-1-022` (1:05, 22 of ours against 11, Muhammad at 31 %). Victory: `tarain-1-029`.

### Panipat: The Vanguard (Padshah Akbar), Standard: lost on try 1, 4:51

59 horsemen and Ali Quli Khan. The guns were taken by 0:38: a ring with carts west of the town, four guns with crews.
Then everyone went to the white ring on the small map, behind the ravine. Ramya's wing with elephants crossed and was
beaten by 2:15; I had taken Ali Quli Khan out behind the men. Shadi Khan Kakar came round the eastern end and was
beaten by 3:08, leaving 42 men. Then Hemu came himself, and I could not find him (faults 2 and 3). At 4:14: "He leads the centre
round the ravine. If he gets through here, nothing stands between him and the young Padshah!" The view was not on
"here". I attacked one enemy elephant at the east end of the ravine; at 4:51 "He is through".
**What beat me:** not finding Hemu, after reading the town on the small map as his army.
**Turning point:** `panipat-1-033` (3:51, my horsemen behind the town while Hemu was elsewhere). Defeat: `panipat-1-041`.
Taking the guns, the ring behind the ravine and the two wing fights read clearly and felt fair.

### Sinhagad (Shivaji Maharaj), Standard: won on try 1, 3:54 (pace too quick)

30 men up the rope by 2:14, then along the top edge behind the hall. A guard saw them at about 2:20, and the alarm came
at about 2:25. All the men ran for the gate; it opened at 2:37. The whole army then marched and fought to the houses and
the hall until Uday Bhan fell. 32 of 68 left.
**Turning point:** `sinhagad-1-049` (gate open). Victory: `sinhagad-1-064`.

### Khanwa (Maharana Sanga), Standard: won on try 1, 2:22 (pace too quick)

The whole army went round the top of the wagon line, broke Babur's right wing at 1:21, then went down behind the wagons
gun by gun. All four guns were silent at 2:16: 86 enemies beaten, 40 of ours lost. In the fight the tester sometimes ran
up to five short spans in a row and looked only at the last picture, giving no orders between them.
**Turning point:** `khanwa-1-041`.

### Udayagiri (Krishnadevaraya), Standard: won on try 1, 9:43 (pace too quick until 4:26)

Spearmen, and later swordsmen, kept beside the stonecutters as shields and moved up with each rock. Horsemen,
elephants and later archers held the gully (the lower ring on the small map) against the food carriers. After rock 6,
the whole army went to the gate. All 7 horsemen died after being sent alone to the ridge (the upper ring), in a fight
the tester did not see. 122 enemies beaten, 29 of ours lost.
**Turning point:** `udayagiri-1-081` (8:41: rock 6 at 84 %, stonecutters at exactly the losing 6; swordsmen sent in as
more shields, and it held). Victory: `udayagiri-1-088`.

## Not played

Kondavidu, Raichur, Ponda, Vellore, The Last Ride and Sixty Men on Standard, and Kondavidu and Raichur on Hard. No
second or third try of Panipat. Nothing here says whether Kondavidu or Raichur can be won on Hard.

## For the next round

- Play one battle at a time, or two at most, with the windows visible. Four at once on this laptop took the processor
  to 91 % and each game to 1.5 frames a second when minimised.
- Count the slow player's pause in game seconds, not real seconds.
- Sinhagad, Khanwa and the first half of Udayagiri should be played again at the right pace before they are counted as
  winnable by a slow newcomer.
