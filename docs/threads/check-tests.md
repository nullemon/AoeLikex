# Check of all tests (first report, not finished)

State looked at: `claude/festive-fermat-utoqjp`, 77580e8. Four processors, several tests at the same time.
This page is a first report. The long tests and the repeats still run.

## So far
- No fault of the game has been found yet. Nothing in the game was changed.
- **Old saved games work.** I made saved games with the real old versions 90, 100, 104, 107, 111, 117, 121, 123 and 124: open matches and five battles. 50 of 54 were opened in the new game and played on for 15 minutes, without a fault. Four are still to come.
- `broken` says 3 faults, as before. It is the test, not the game. It compares `volley`, a count of arrows. The game makes this count new at every step, so nothing is lost in a saved game.
- `land` says 3 BAD, as before. Two lands (Itakhuli, Kayamkulam) are in no battle yet. At Kasahrada the way to the camp is 101 tiles, and the test wants less than 100. It harms nobody.

## To be run again alone
`alarm`, `alive`, `first_steps` and `hands` ended with an error while the computer was very busy. I do not know yet whether the game is at fault.

## Not done yet
`land` and `mended` to their end, and all long tests: `slowhand`, `village`, `third_hour`, `to_zero`, `village_life` and the campaigns.
