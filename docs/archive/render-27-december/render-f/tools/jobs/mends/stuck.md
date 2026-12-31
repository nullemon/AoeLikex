# Nobody stands still for no reason (stuck.patch: js/game.js, new test tools/tests/stuck.mjs)

Base 6ef61aa6; also fits main at c700f750, tested there too.

**What was wrong**
1. Purandar 1665: `breach` chose walls that the battle has taken out of the fight (`fled`), dropped them in the next step and chose them again, 15 times a second, each time with a search for the way.
2. A place a hair (up to 0.2 tiles) behind the tip of a corner: `lineClear` does not see so small a piece, and the man looked for the same way in every step, for ever.
3. A wall fell just as the last men came up to it: their way was from before the hole, so they stopped there for good.
4. A man whose enemy cannot be reached (Umberkhind, Ranthambore) stood before him to the end.

**The rule** (`unstick`, asked once a second for each soldier with an order): six seconds without coming nearer or striking, and he looks anew; no way: the enemy, gate or wall to which he has the shortest way (`reachable`, one look outward over the ground); none: on with his march, or he lets it be. For 20 seconds he does not think of the one he could not reach. Who waits his turn behind comrades looks for an enemy with room at him, else he waits on.
Left out: villagers, boats, `firm`, `machine`, `keeps`, `fled`. A man of the player who was told to go for one certain enemy stays with that order if nothing else can be reached.
Idle enemies go for the nearest target after 10 seconds only if they had lost their way. Others stand where a battle has posted them (about 190 in the 55 battles); to send those out would change the battles.

**Gate, bridge, ford**: nothing had to be changed. 60 men, 60 with riders and elephants, 4 cannon with 6 elephants, each with move, attack-move and march; two troops meeting; own men or an elephant standing in the way; all sent to the gate or bridge itself: everybody gets through, longest halt 4.8 s, nobody pressed.

**Measured**, all 55 battles, standard slow, seed 4, before and after:
- soldier-seconds of standing with an order (over 10 s): 12023 before, 4964 after; the rest is almost only waiting one's turn at the last leader.
- same winner in 53 of 55 (ahmednagar_murad now won, haldighati_amber now lost); 29 the same to the last man. 16 battles with seeds 1 and 2: 31 of 32 (umrani 1 now won). No save differs.
- haldighati_amber was always close: of 15 seeds 10 were won before and 7 after. The rule acts 1 to 6 times in a match there, mostly for the player. Probably chance, not proven.
- on the newest main with the patch: 20 battles, 18 won; lost haldighati_amber 4 and pataliputra 4 (that one also before).
- Cost with 300 people, ms for one step, before and after: march 1.11 / 1.06, fight 2.68 / 2.87. With all 300 shut out by a river 30 / 28 on average, single steps up to about 200: an old weakness of the search for ways, not touched.
