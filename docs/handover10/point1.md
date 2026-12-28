# Point 1: every sentence that speaks of losing

**Done**
- The rule read out of the code, and a table for each of the 69 battles made by a script: `docs/writing/LOSING-V94.md`. All 69 battles have a village now; none is a raid.
- All texts of the game were taken out by a script (6154 of them in `js/` and `js/missions/`) and read: goals, hints, messages, dangers, last pages, "Next time", the lesson, How to Play, the tidings, the levels. Stories and true parts were searched for the words of losing.
- 40 descriptions of leaders said "If he is carried from the field, all is lost" or the like. They say now that he gets well at home while the Royal Hall stands.
- The warning before a wound, the plate of the leader, the last page and "Next time" now say the same as the rule, also for the battles that begin with a tent, and at Sinhagad, where the battle truly ends when both brothers are wounded.
- How to Play tells the rule in one sentence.
- New test `tools/tests/losing.mjs` (about one minute): it reads every text again and loses 26 battles on purpose.

**Not done, on purpose**
- Recorded lines were not touched. Three that fit less well are listed at the end of `LOSING-V94.md`.
- `js/tidings.js` tells in an open match that "the match is won" when the last houses fall; before minute 48 a prince founds a new town. This speaks of winning and was only noted.

**Not sure**
- "At least 6 must live" stays as a goal. Falling below it ends the plan of the battle, not the war.

**Tests**: losing, nexttime, texts, campaign, giveup, ends: all well. leader_home: all six parts, all well (1 and 2 by the helper; 3 to 6, 43 battles, afterwards). Seen in the browser at 1280x720 (Kanchi, Kalinga, Narrai): the panel shows the new words without a cut line.
