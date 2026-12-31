# Practice matches on the vast lands (standard)

Base: 429ffeab + large_grid and large_1..8 (claude/render-a). Seeds 1 2 3 by the slow hand, seed 1 idle, LIMIT 2700 s. No crash, no match over 40 minutes, no battle won by doing nothing or lost 2 of 3: no mends, no vast_*.patch.

- bazbahadur: slow 3 of 3 won (15.2, 15.2, 15.1 min); idle defeat at 25.3 min. Not mended.
- narrai: slow 3 of 3 won (10.4, 10.4, 10.5 min); idle defeat at 24.3 min. Not mended.
- narrai2: slow 3 of 3 won (12.0, 13.1, 12.4 min); idle defeat at 27.2 min. Not mended.
- chittor: slow 3 of 3 won (16.5, 16.5, 16.5 min); idle defeat at 26.2 min. Not mended.
- haldighati: slow 3 of 3 won (14.2, 14.2, 14.6 min); idle defeat at 34.8 min. Not mended.
- gogunda: slow 3 of 3 won (14.7, 14.7, 14.7 min); idle defeat at 27.5 min. Not mended.
- mohi: slow 3 of 3 won (12.7, 12.7, 12.7 min); idle defeat at 33.0 min. Not mended.
- dewair: slow 2 of 3 won (14.7, 23.3, 14.9 min); idle defeat at 35.4 min. Not mended.
- purandar: slow 3 of 3 won (13.3, 13.3, 13.3 min); idle defeat at 24.6 min. Not mended.
- pratapgad: slow 3 of 3 won (13.0, 13.0, 13.3 min); idle defeat at 25.9 min. Not mended.
- kolhapur: slow 3 of 3 won (10.9, 11.1, 11.4 min); idle defeat at 23.6 min. Not mended.
- chakan: slow 3 of 3 won (14.2, 14.2, 14.2 min); idle defeat at 26.1 min. Not mended.
- umberkhind: slow 3 of 3 won (13.0, 9.4, 9.4 min); idle defeat at 31.9 min. Not mended.
- purandar1665: slow 2 of 3 won (15.2, 13.4, 15.2 min); idle defeat at 27.4 min. Not mended.

## Hard (good plan, seeds 1 2 3) and Easy (slow hand, seeds 1 2)

Base: 634f2d57 + large_grid and large_1..9. One mend: vast_dewair.patch (dewair lost 2 of 3 on Hard; the Hard health cut of its men, 0.8, is taken away). Over 8 seeds on Hard: 2 wins before, 6 after.

- bazbahadur: hard 3 of 3 (13.6, 13.5, 13.7 min); easy 2 of 2 (17.2, 17.2 min).
- narrai: hard 3 of 3 (9.0, 9.1, 9.1 min); easy 2 of 2 (12.6, 12.5 min).
- narrai2: hard 3 of 3 (8.6, 10.5, 10.4 min); easy 2 of 2 (12.2, 13.9 min).
- chittor: hard 3 of 3 (15.0, 15.0, 15.0 min); easy 2 of 2 (18.7, 18.7 min).
- haldighati: hard 3 of 3 (12.4, 13.1, 12.6 min); easy 2 of 2 (16.0, 15.9 min).
- gogunda: hard 3 of 3 (13.4, 13.4, 13.4 min); easy 2 of 2 (15.8, 15.8 min).
- mohi: hard 3 of 3 (11.3, 11.3, 11.0 min); easy 2 of 2 (14.7, 15.0 min).
- dewair: hard 1 of 3 (8.5, 8.1, 12.9 min); easy 2 of 2 (16.3, 16.6 min). Mended: hard now 2 of 3 (7.8 lost, 12.8, 12.9 min).
- purandar: hard 3 of 3 (12.2, 12.4, 12.1 min); easy 2 of 2 (15.4, 16.2 min).
- pratapgad: hard 2 of 3 (5.7, 11.8, 11.9 min); easy 2 of 2 (15.2, 15.1 min).
- kolhapur: hard 3 of 3 (8.8, 8.7, 8.8 min); easy 2 of 2 (12.5, 12.8 min).
- chakan: hard 3 of 3 (12.7, 12.7, 12.7 min); easy 2 of 2 (16.3, 16.3 min).
- umberkhind: hard 3 of 3 (14.9, 15.0, 14.9 min); easy 2 of 2 (11.6, 14.5 min).
- purandar1665: hard 2 of 3 (13.7, 13.7, 13.4 min); easy 2 of 2 (17.3, 17.3 min).

## The 14 battles without a village (base 634f2d57 + large_grid and large_1..9)

village.mjs for all. Mends: vast_sinhagad, vast_vellore, vast_kumbhalgarh (the last applies after vast_dewair: same line of pratap.js). The three failures were as frequent without the large patches. Lengths are game time of won matches by the slow hand on Standard (seed 1) unless said otherwise. No battle was won by doing nothing.

- hotdish: standard 5.9 min; hard 2 of 3; easy 2 of 2.
- kalinga: standard 9.7 min; hard 3 of 3; easy 2 of 2.
- kumbhalgarh: standard LOST at 10.0 min (easy wins at 8.9, 9.2 min); hard 1 of 3; easy 2 of 2. Mended: hard 2 of 3 (7 of 8); hard health of our men 0.82 to 0.95.
- lasthunt: standard 7.7 min; hard 3 of 3; easy 2 of 2.
- panhala: standard LOST at 4.6 min (easy wins at 8.9, 9.9 min); hard 2 of 3; easy 2 of 2.
- pavankhind: standard 8.2 min; hard 3 of 3; easy 2 of 2.
- pune: standard 5.9 min; hard 3 of 3; easy 2 of 2.
- sinhagad: standard LOST at 2.8 min (easy wins at 7.3, 6.8 min); hard 1 of 3; easy 2 of 2. Mended: hard 2 of 3 (5 of 8); the enemy gets to his weapons more slowly and is no tougher than on Standard.
- dindori: standard 8.2 min; hard 3 of 3; easy 2 of 2.
- panhala1673: standard 12.1 min; hard 2 of 3; easy 2 of 2.
- vellore: standard 9.7 min; hard 3 of 3; easy 1 of 2. Mended: easy 2 of 2 (7 of 8); on Easy the twenty months are longer (20 min instead of 15).
- lastride: standard 7.9 min; hard 3 of 3; easy 2 of 2.
- delhi: standard 4.5 min; hard 3 of 3; easy 2 of 2.
- ahmedabad_akbar: standard 9.3 min; hard 3 of 3; easy 2 of 2.

Standard by the slow hand over 8 seeds, not mended (the wish named Hard and Easy): panhala 0 of 8 (caught; the same without the large patches), kumbhalgarh 3 of 8, sinhagad 6 of 8.

## Villages for kalinga, dindori, vellore, panhala1673 (base 6ef61aa6 + vast_sinhagad, vast_vellore, vast_kumbhalgarh)

Patches village_<battle>.patch; dindori, panhala1673, vellore share tools/tests/shivaji_play.mjs: apply in this order. Minutes are whole matches with about 6 min of village (the practice player calls the battle at 370 s on Standard; a real player may build for 20).

- kalinga: village at the old camp (hall 'own'), longer lulls between the stands. Standard 15.0-17.1, Easy 16.4-16.8, Hard 3 of 3 (35-39 min). Idle ends late (about 45 min on Easy and Standard), never wins.
- dindori: village, the train walks slower (0.36), evening later. Standard 14.8-15.1, Easy 16.9-17.1, Hard 2 of 3.
- panhala1673: village, trumpeters kept; on Easy the night is 300 s longer. Standard 15.9-19.8, Easy 15.4-26.3, Hard 3 of 3.
- vellore: village beside the siege camp (barracks and range allowed); on Hard longer months and more grain. Standard 17.6-18.6, Easy 17.6, Hard 4 of 4 (18.5-23.2).

## Items 1 and 3 (base 6ef61aa6 + the three mends)

- vast_panhala.patch: on Standard the riders are fooled longer (200 s, was 145). Slow Standard 8 of 8 (was 0 of 8), 9.4-9.9 min, idle loses. sinhagad was 6 of 8 as it was.
- raids_sinhagad.patch: two more places to take (eastern bastion, western barracks), morning later. Slow Standard 6 of 8, Easy 4 of 4, Hard 2 of 3, idle loses; 8.5-10.8 min.
- raids_pavankhind.patch (after vast_panhala): two more attacks, guns after 660 s. Slow Standard 7 of 8, Easy 4 of 4, Hard 3 of 3, idle loses; 11.1-11.7 min.

## Battles that ended within 4 minutes (base c700f750, Version 73): long_*.patch, one battle each

Minutes of fighting after the village, Medium slow 4 games. Every do-nothing game tried is lost.

| Battle | Why it ended early | Mend | Medium slow | Easy slow | Hard good |
|---|---|---|---|---|---|
| tarain | the host is small and the ruler falls as soon as his guard does | three more bodies; the ruler waits across the stream until the last | 4 of 4, 7.6-8.0 (was 3.2-3.6) | 4 of 4, 7.7-8.1 | 4 of 4 |
| kasahrada | three columns, all in by 3 minutes | the reserve and the camp guard follow | 4 of 4, 8.2 (was 3.9-4.1) | 4 of 4, 8.3 | 4 of 4 |
| narrai2 | three attacks chained; taking all guns by night won outright | five attacks with a gap; after a clean night the army still comes | 4 of 4, 8.2-8.6 (was 3.7-5.9) | 4 of 4, 8.0-8.3 | 4 of 4 |
| puri | the lord falls with the garrison | three bodies come to him; longer wind; garrison a little weaker, own men a little stronger on Medium | 4 of 4, 6.7-8.1 (was 3.6-3.9) | 4 of 4, 5.6-5.8 (short of 8) | 3 of 4 (was 3 of 4) |
