# Help texts for three new things

Plain English, for the help pages and the “i” cards. Written on 26 December 2026. The numbers are the owner’s; the branch this was written on does not have the new rules yet.

## Houses and people

Every house gives room for more people. Each age also has a limit: 100 people in the Gram Age, 125 in the Nagar Age, 150 in the Kila Age and 200 in the Shahi Age. The last improvement at the Royal Hall raises it to 250.

## Watchtower

The Watchtower sees far and warns you early, but it never shoots. It is cheap and quickly built, so put one where the enemy may come from. If you want a tower that shoots arrows, build an Archer Tower.

## Building faster

More workers on one building make it faster. Two workers need half the time, and four workers are four times as fast. Send help when a wall or a tower is needed quickly.

---

**For whoever builds this in:**

- `js/data.js` still calls the shooting tower “Watchtower”. Every text about it must say Archer Tower: its name, its short name in `js/ui.js`, and the list in `docs/hindi.md`.
- The card of the house gives room for 5, 7, 9 and 10 people by age. That is not the limit of the age. If both numbers stand close together, say “room” for the house and “limit” for the age.
- “Two workers need half the time” follows from “four workers four times as fast”. Change it if the game counts in another way.
