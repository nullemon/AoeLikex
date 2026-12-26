# Play the battles by mouse and mend them (cloud builders, 26 December 2026)

The game as it is gets polished first. Every one of the 69 battles is played the way a slow newcomer plays it: real mouse events on the real page, about one click in 1.5 seconds, only what the screen shows and says, Standard.

**Base:** branch `claude/wizardly-curie-rkbddg`, then `tools/jobs/queue/04_mend4_2.patch`, then the seven patches of `tools/jobs/queue/03_wide_final.tar.gz` by number. The lands are then as wide as they will be. Mouse: a left click selects, the left button held drags the map; a right click gives orders, the right button held draws the box; read `js/input.js` first, the older hand scripts know other buttons.

**Goal for each battle:** won within three tries by the slow hand; doing nothing never wins; the first two minutes say plainly what to do; nothing unfair without warning; 8 to 25 minutes; no fault on the page; the land looks right all round (the new country too).

**Share**
- A (thread of Lachit Borphukan's battles): Shivaji (17), Pratap (7).
- B (thread of Rudrama Devi's battles): Akbar (6), Sanga (5), Prithviraj (4), Hammir (4), Krishnadevaraya (4).
- C (thread of the Chola battles): Pulakeshin II (4), Bajirao (4), Samudragupta (3), Chandragupta Maurya (3), Durgavati (3), Chand Bibi (2), Porus, Ashoka, Naiki Devi (1 each).

**In work elsewhere, so only report, do not change:** tarain, chittor, khatoli, narrai2, dewair, gudapura, kasahrada, jaitpur, kondavidu, pataliputra, khanwa, narrai, mahoba, salher, raichur (balance and missing buildings); village starts of all battles; the leader's life and warnings; `js/ui.js`, `js/input.js`, css.

**Hand in:** on your own branch, `docs/writing/PLAY-<A|B|C>.md`: one line for each battle (tries, result, time, what was unclear, what was mended), worst first; the mends as one patch for each battle, `tools/jobs/mends/<battle>.patch`, small, against the base above. Push after every three battles. History stays right; texts plain, third person; named people are wounded and carried away, never told as dying.
