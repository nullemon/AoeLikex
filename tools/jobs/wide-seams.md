# Job: the seams of the wide lands (for the laptop thread that made WIDE-laptop.md part 4)

The report of part 4 is excellent. The one who found the seams knows them best: please mend them too. The big release waits for this, so work from the worst downwards and hand in often.

**Base:** `claude/wizardly-curie-rkbddg` at the newest commit, then from `tools/jobs/queue`: `04_mend4_2.patch`, `08_wide_joined.patch.gz` (unpack first), `09_wide_mend.patch`, then `python3 tools/stamp.py`.

**Where the lands are made:** `js/bigland.js` and `js/lands/regions_wide.js` (the new country round the old field), `tools/geo/bigland.py`, `tools/geo/core.mjs`, `docs/places/bigland.md` (read this first). Mend the rule that causes a fault, not the single land, wherever that is possible; a land gets its own line only if the rule cannot do it.

**To mend, in this order**
1. Straight seams, where ground or wood of the old field stops on its edge: dewair, udayagiri, kaushambi, delhi, umrani, and the rectangular lake of bhopal. The ground or wood goes on into the country and ends in an uneven, natural edge.
2. Rivers and streams that end in nothing or hook at the edge: pune, kanchi, mohi, kolhapur, chakan, dindori, hotdish. They run on to the edge of the land or into the country's river, in soft bends.
3. Ruler-straight water: the sandbanks of pataliputra, the coast of hotdish; the straight cliff of vatapi; panipat1556's blunt channel.
4. Repeats: the invented villages (more than one pattern, turned and mixed, sizes from three to nine huts, some with a well, a threshing floor or a hedge), and tarain's emptiness (dry stream beds, thorn hedges, fields, a few low rises).

**Never change**
- The old field itself: the ground where the battle is fought, its walls, houses, roads and places. The plans of the battles depend on it. The two rows of trees of lastride lie on it: leave them.
- Trees: no tree picture and no new mix; more land gets more of the same woods. Rain and weather.
- Real geography: a real river keeps its real course (docs/places/<land>.md). No temple, mosque or church is added anywhere.

**Check**
- The same pictures as in part 4 of every land you touched, the edge marked, before and after side by side.
- `land`, `campaign`, `regions`, `levels` without a fault; the battles of the lands you touched with the good plan and with no orders, Standard, seeds 1 to 3, no worse than before.
- `map.core` stays the same in every land; a saved game opens and goes on the same.

**Hand in** on `claude/laptop-reports`: `tools/jobs/mends/wide_seams.patch` (against the base above, small, one after the other: `wide_seams_1`, `_2` ... after each of the four points) and `WIDE-laptop.md`, part 5, with the pictures in `lands/mended/`. First line: what is ready to go in.
