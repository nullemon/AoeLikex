# Next work, part 10 (29 December 2026): for the other account

Read `HANDOFF.md`, `tools/BUILDERS.md` and this page. Work on your own branch `claude/vigilant-bell-0fwbxz`, push after every finished point, and never push to another branch.

## Begin here

Version 94 is nearly done, but not online. All your work of parts 8 and 9 is in it. Build on it, not on Version 93, or our changes collide:

1. First push everything of yours. Then take our state over whole, keeping your history, so that no force is needed:

```bash
git fetch -q origin claude/wizardly-curie-rkbddg && B=$(git rev-parse FETCH_HEAD) && git merge --no-commit --no-ff -s ours $B; git read-tree -u --reset $B && git commit -qm "Take over the state of the other branch"
```

2. Then `git apply docs/unfinished/v94.patch`, `git add -A` and commit it alone, with the message "Base: Version 94 in the making". Everything after it is yours; I take only that.
3. The pictures of the smithy, the caravan, the great machines and so on are not in it. `?standins` shows those things with borrowed pictures.

## Do not touch: others are at it

- `js/ai.js`, `js/rivals.js`, `js/levels.js`: the balance of open matches
- the match of three hours and `tools/tests/broken.mjs`
- the fort, all drawing, the narrator, the sounds, the opening film
- approved looks: nothing changes there without the owner's own yes

## New rules since you last worked

- **A leader who is badly wounded no longer loses the battle.** He or she is carried home, lies in the Royal Hall for about a minute and comes out again. The battle is lost only when the hall has fallen **and** the leader is down, or when nobody is left (`js/missions/goon.js`, `carried`, `fallen`; `tools/tests/leader_home.mjs`). Raids without a village are as before.
- An army sent with "Attack" into a walled town breaks through the gate together (`js/orders.js`, `barrier`; `tools/tests/storm_gate.mjs`).
- Idle soldiers help villagers within 46 steps of the hall.

## The jobs, most important first

1. **Every sentence that speaks of losing.** Read all that the player sees in the 69 battles and in open matches: goals, hints, warnings, last pages, "next time", the lesson, the pages of help. Wherever it still says or lets one think that a wounded leader ends a battle with a village, put it right, in plain words. In raids it stays. Give a list of old and new.
2. **Three battles that did not end.** The practice players at Ranthambore, Chittor and Haldighati ended with "NO END". Find out whether the battle or the practice player is at fault, and mend it. The round must last 50 to 60 minutes for an ordinary player, and it must end.
3. **Every battle with a slow hand, Medium.** The rule about the leader and the storm on the gate change the battles. Play each of the 69 once with the practice player that is slow. A newcomer must win within three tries. List every battle that is lost, or won in less than 40 minutes, and mend the worst ones by their own `village: { standard: { war: {...} } }`. Doing nothing must never win.
4. **Soldiers in front of their house.** Trained men gather before the barracks and cover it, so a click meant for the barracks picks a spearman. Let new men gather a little farther off, beside the house and not in front of it, and never in a gate, on a field or in the way of the carts. If the player has set a gathering point, that counts.
5. **Hydaspes.** The camp fills up with new men while one fights for it. A camp that is under attack must get weaker, and one must see that.
6. **Old tests.** `regions` (13 faults), `newplay` (2), `goldword` (never finished), `single_mouse.cjs` (not run), `newpages` at 1920 (not run). Say for each whether the game or the test is wrong, and mend it.
7. **Cloths in the player's colour.** The laptop draws them as a layer of its own: `new/cloths/<building>.png` with an entry like that of the building itself, the same foot point, with magenta where the player's colour goes. Write the code that lays it over the building in every age, wet and dry, hurt and whole, and hides it on ruins and building sites. Try it with a layer that you make for the test alone. As long as a layer is missing, nothing may change.
8. **Five great machines in one battle.** A Stone Thrower needs about 155 MB unpacked, a Mahashila about 115. Take the sheets from the branch `claude/laptop-reports` (`new/stonethrower`, `new/mahashila`), put them in for the test, and measure: memory, time of a picture, the first moment one appears. Nothing may stutter. If it is too much, load the sheets of a machine only when it is trained or seen, and let go of what has not been seen for some minutes.
9. **The history in the book of buildings.** Check every sentence in `docs/writing/ALMANAC.md` against two sources, beginning with Wikipedia. Mark what is not certain, correct what is wrong, and note the sources there.

## How to hand over

One commit for each point, tests with it, and at the end `docs/next-work-10-handover.md`: what is done, what is not, what you were not sure of. If your limit is near its end, push at once and write down where you stopped. Say it plainly when a test did not run or did not finish.
