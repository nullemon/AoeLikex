# Matches that never end, and the top task line (no_end.patch, base 5d76406f, Version 66)

## 1. Twins of one-of-a-kind men (js/missions/village.js, swell)
No copy of a man whose number the battle has noted in g.task (not the village's own notes), who has a name, is a lord or a machine, carries a letter (rider object) or is a gun. His share goes to the next ordinary man.
Test: `node tools/tests/swell.mjs`. Hard, every battle, seed 1 against the base, and 6 seeds where the result differed: same, except chittor 5 -> 6 of 6 (its siege guns are not doubled any more).

## 2. Stuck players, every battle, standard (`node tools/tests/no_end.mjs <battle>`)
stop25: no order after minute 25. defend: builds and trains, then no order. bare: a minute in, only villagers and leaders are left.
Every match ended but three:
- ranthambore defend: the hall fell unnoticed (owner check). Already cured by vast_owner.patch (Version 67); not in this patch.
- gagron defend: the horsemen of Gujarat stood beside the Sultan for ever. Now after 150 s they ride at the Maharana (hard still 2/3, as the base; easy, standard all won; idle defeat). Also marked on the small map.
- lasthunt bare: not stuck, the task is clear (take back Udaipur and Gogunda), but the posts were not marked. Marked now.
stop25 changes nothing: the practice player has finished long before minute 25.

## 3. The top task line: mended
- kalinga: the Royal Hall marked. khatoli: the prince marked. chittor: the open places in the wall marked. narrai: the riders marked. kanchi: the kings to be taken marked.
- khanwa: a first line that says what to do (break a wing; then the guns from behind), and marks for wings, guns, tents.
- dewair: "Take post N. Send riders to its beacon first", the beacon and the warning rider marked.
- gagron: the men whom the line names are marked (first/second line, column, Gujarat, last guard).

## 3b. Unclear, not mended (the line reports a number or a state; what to do stands lower or only in the spoken words)
forestkings ("Grain on the carts"), kanchi ("The rains come in"), ponda ("Wood, men cutting"), raichur ("West guns: loaded"), seleucus ("Upper: empty"), salher ("Enemies at the camp"), narmada ("Watch the passes", no mark until dust), bayana ("Dust: the northern road"), haldighati_amber ("The strength of their charge"; the order is the second line).
These were judged from one practice match each, standard.
