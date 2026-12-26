# Job: is every battle fought fully?

The owner's rule: **"All battles must be fought FULLY!"** A battle must not be over before it has really happened: no victory while an enemy column, a second act or a promised fight has not yet come, and no victory through a side door that nobody would call winning. (Known case: Kasahrada was won at 2:45, in the second in which the last enemy column appeared.) An early victory by a clever plan is right only when the story of the battle is that plan (Gagron, Dholpur, a night raid).

Read only this file and `HANDOFF.md`; change nothing on `claude/wizardly-curie-rkbddg`. Work in your own copy, push to `claude/laptop-reports` only.

1. Base: the newest `claude/wizardly-curie-rkbddg`, then the patches of `tools/jobs/queue/` in the order that `QUEUE.md` gives for `villages` (04, 08, 09, 10, 11). If one does not fit the newest base, take the base named in `QUEUE.md` and say so.
2. For all 69 battles, Medium, seeds 1 to 3, the good plan of the practice player and, where there are two, both. The runs may go side by side, as many as the laptop carries, below normal priority; the test station has first claim.
3. For every run write down: time of victory; every enemy group that the battle's file (`js/missions/*.js`) brings later (waves, columns, reserves, second act) and whether it came, fought and was beaten before the end; how many of the enemy had fought at all; soldiers of both sides at the end.
4. Then read `judge` of each battle and look for the side doors: a goal that is met by standing still, by one unit, by the enemy running away, by a wave that is late.
5. Report `FOUGHT.md`: a table, worst first, with verdict **full**, **short but right** (say why the story says so) or **too short**; for every "too short" the line in the code, what is missing and the smallest mend you would make (for instance: the victory counts only after the last column has been met). No mends themselves; they are made on the main line.
6. Push early: after the first 15 battles, then every 20 minutes.
