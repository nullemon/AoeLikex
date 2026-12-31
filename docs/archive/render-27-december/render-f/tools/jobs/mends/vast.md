# Practice matches on the big lands: list of render helper F

`node tools/tests/village.mjs <battle> standard slow 1 2 3` and `... idle 1`, with `LIMIT=2700`, on caf9a44 with `large_grid` and `large_1` to `large_8`. "Before" is the big land without a mend, "small land" the same copy without the large patches. Doing nothing lost in all 13. No match lasted 40 minutes on Standard (won ones 10 to 19 minutes, idle ones 22 to 32).

| Battle | Slow hand, Standard | Mend |
|---|---|---|
| salher | before 1 of 3 (small land 3 of 3), now 6 of 6 | `vast_salher.patch`: the town now stands far off, so recruits walk to the army by themselves, and the place was the middle between the two armies, which is the enemy's camp. They came there one by one and began the battle too early. `field` now names a place beside Prataprao Gujar. |
| umrani | before: crash in 3 of 3, **also on the small land and in the game as it is now**; now 5 of 6 | `vast_umrani.patch`: in the second part, at Nesari, the battle wrote a number into `T.foe`, where `foecamp.js` keeps the enemy's camp. The number was read nowhere; the line is out. **This one should go online soon.** |
| ponda | before 1 of 3, over 9 seeds 6 of 9 (small land 7 of 9: chance, not the land), now 8 of 9 | `vast_ponda.patch`: 92 instead of 75 wood at the start on Standard, enough to close the mountain road once. Easy and Hard as before. |
| haldighati_amber | before 0 of 3 (small land 3 of 6), now 5 of 6 | `vast_haldighati_amber.patch`: the land's place for the enemy's camp (`foe`) is meant for the battle from the side of Mewar and lies beside Raja Man Singh's army. `camp.at` now puts it behind the hills of Mewar. |
| palkhed | 3 of 3 | none |
| jaitpur | 3 of 3 | none |
| bhopal | 3 of 3 | none |
| ahmednagar | 3 of 3 | none |
| sonpet | 3 of 3 | none |
| panipat_vanguard | 3 of 3 | none |
| ranthambore_akbar | 3 of 3 | none |
| gogunda_amber | 3 of 3 | none |
| ahmednagar_murad | 3 of 3 | none |

The four mended battles were also played once each on Easy and Hard: idle lost everywhere; the slow hand won all four on Easy and lost all four on Hard (one seed). On the small land it also loses salher, ponda and haldighati_amber on Hard (0 of 2 each), so that is not the work of the larger land.

To look for in other battles: (1) a land with one `foe` place used by battles from both sides; (2) a battle with two armies far apart and no `field`: the place of muster falls between them; (3) `g.task.foe` belongs to `foecamp.js` (umrani was the only battle that wrote to it).

# Second round (base: 3e68cb7 + large_grid + large_1 to 9 + all vast_*.patch of b, c, d, f)

The `vast2_*.patch` files go on top of the `vast_*.patch` files.

**1. The same two faults in other battles.** All 55 battles with a village were laid out and measured. No other land that is played from both sides has the enemy's camp on the wrong side (haldighati is mended; gogunda, ahmednagar and ranthambore are far from both). `bhopal` has the camp beside a part of the player's own army: mended below. No other place of muster lies in the enemy's camp. At bayana and raichur the place itself is a house or rock, with free ground 1 or 2 tiles away: left alone.

**2. My 13 battles, `easy slow 1 2` and `hard good 1 2 3`.** Good without a mend: ahmednagar, ahmednagar_murad, gogunda_amber, haldighati_amber, palkhed, panipat_vanguard, ranthambore_akbar, sonpet, umrani. Mended (Hard over 6 seeds; small land in brackets):

| Battle | Before | Now | Mend |
|---|---|---|---|
| bhopal, Easy | 1 of 2 (2 of 4) | 6 of 6 | `vast2_bajirao.patch`: on Easy the riders were weaker than on Standard; they now hold out as long. |
| bhopal, Hard | 1 of 3 (6 of 6) | 5 of 6 | the same patch: the enemy's camp west of the town, where it stood on the small land; own riders 1.5 instead of 1.2 times as hardy. |
| jaitpur, Hard | 1 of 3 (1 of 6) | 4 of 6 | the same patch: riders 1.2 times as hardy; 20 instead of 14 seconds to drive Qaim Khan out. |
| ponda, Hard | 0 of 3 (0 of 6) | 5 of 6 | `vast2_ponda.patch`: a barrier holds 140 instead of 112 seconds. |
| ponda, Standard | see below | 8 of 9 | the same patch. **It takes back the 92 wood of `vast_ponda.patch`: with it the bad plan "ladders" (nothing for the road) won too.** Instead each barrier is a third laid at the start; "ladders" and "road" lose again. |
| salher, Hard | 1 of 3 (3 of 6) | 5 of 6 | `vast2_salher.patch`: 0.84 instead of 0.95 of the enemy's men. |

After these mends the bad plans still lost on Hard (1 seed each, ponda "ladders" 3).

**3. Crash hunt**, all 55 battles, standard slow, seeds 4 and 5 (110 matches): no crash, no match over 40 minutes (longest 23.0). 108 won; lost: ahmednagar 4, khatoli 5.
- Saves: one difference, palkhed 5, `cleared`: the list of tree crowns taken away before people; it is worked out anew when a game is loaded. Nothing to mend.
- Men who stand still over two minutes with an order:
  - umberkhind: the fourth party stood between chance trees and could be shut in, one step from the enemy, and nobody could strike. `vast2_umberkhind.patch` clears its place. After: 6 of 6, nobody stands still.
  - stone, lastgate: the player's stone throwers were set up after the line that lets everybody hold his place, and walked on the spot towards targets out of reach. `vast2_machines.patch`. After: 5 of 5 each, Hard 3 of 3 each.
  - purandar1665 (seed 4, also on the small land): four or five of the enemy stand before a wall they cannot reach. Rare and harmless: left alone. The way round belongs in js/game.js.
