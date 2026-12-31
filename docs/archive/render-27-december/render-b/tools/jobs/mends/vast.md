# Practice matches on the big lands (standard; slow hand seeds 1 2 3, idle seed 1)

- hydaspes: slow 3 of 3 won (17.2 to 17.3 min), idle lost. No change.
- pataliputra: slow 3 of 3 won (21.3 to 24.9 min), idle lost. No change.
- seleucus: slow 3 of 3 won (19.5 to 20.4 min), idle lost. No change.
- threekings: slow 1 of 3 won (10.5 to 11.0 min), idle lost. Mended (vast_threekings.patch): riders got into the city and it fell after 14 s with no defender; grace now 30 s on easy and standard. After: seeds 1-9 all won, idle/wait/late lost. Ways are not longer here; the loss is close (7 of 9 unmended). Note: the "bare" strategy (watch taken along) wins seed 1 on the big land both with and without the mend (it lost on the old land).
- forestkings: slow 3 of 3 won (12.8 to 13.4 min), idle lost. No change.
- kanchi: slow 3 of 3 won (12.0 to 14.0 min), idle lost. No change.
- uncle: slow 3 of 3 won (12.7 to 12.8 min), idle lost. No change.
- puri: slow 3 of 3 won (9.7 to 10.1 min), idle lost. No change.
- narmada: slow 3 of 3 won (13.1 to 13.6 min), idle lost. No change.
- vatapi: slow 2 of 3 won (14.0 to 16.7 min), idle lost. No change.
- kasahrada: slow 3 of 3 won (10.1 to 10.5 min), idle lost. No change.
- gudapura: slow 3 of 3 won (9.0 to 19.3 min), idle lost. No change.
- mahoba: slow 3 of 3 won (13.2 to 16.5 min), idle lost. No change.
- tarain: slow 3 of 3 won (9.4 to 9.6 min), idle lost. No change.

## Hard (practice player, seeds 1 2 3) and Easy (slow hand, seeds 1 2), with large_9

Easy: all fourteen won both seeds, no change.
Hard, passing unchanged: hydaspes 3, pataliputra 3, seleucus 3, threekings 3 (with vast_threekings), uncle 3, narmada 3, kasahrada 3, gudapura 3, mahoba 2, tarain 3 (of 3).
Hard, mended (hard only; idle still loses):
- forestkings: 0 of 3 (the king falls), also without the big lands. The camp rule gave each king 2.4 times the life. Now `camp: { king: [] }` on Hard: no extra life and no end by a king's fall. After: 3 of 3.
- kanchi: 1 of 3 on the big land (rain); passes without it. Now 0.8 of the army is there at the start (was 0.6). After: 3 of 3.
- puri: 0 of 3 on the big land (king, sail); 2 of 3 without it. Now 0.8 of the army at the start. After: 3 of 3.
- vatapi: 1 of 3 (the king falls in the night), 0 of 3 without the big lands. The fire sentries see 6 tiles (was 8). After: 2 of 3 (seeds 1-6: 4 of 6).
