# Check of all tests (second report, 2 January 17:15 UTC, not finished)

State looked at: `claude/festive-fermat-utoqjp`, 77580e8. Four processors, several tests at the same time.

## The result so far
- **No fault of the game has been found that stops the release.** 201 test runs passed. Nothing in the game was changed.
- **Old saved games work.** I made 54 saved games with the real old versions 90, 100, 104, 107, 111, 117, 121, 123 and 124: open matches and five battles. All 54 open in the new game and can be played on for 15 minutes without a fault.
- **All short Node tests have run.** They pass, but for the two known ones (below).
- **`freedom` is well in every battle.** So are `land` (but for the known places) and `goon`, five of six parts.

## Being looked at now
- `alarm`, `alive`, `first_steps`, `hands` ended with an error while the computer was very busy. They are running again alone just now. I cannot say yet that they are well.
- `broken_play clicks` (wild clicks everywhere): the page was loaded anew in the middle. The game is saved before that, so nothing is lost. I am looking for the click that did it.

## Faults of tests, not of the game
- `broken`, 3 faults, known: it compares `volley`, a count of arrows. The game makes this count new at every step. Nothing is lost in a saved game.
- `land`, 3 BAD, known: two lands (Itakhuli, Kayamkulam) are in no battle yet. At Kasahrada the way to the camp is 101 tiles, and the test wants less than 100. It harms nobody.
- Six picture tests (`bajirao`, `durgavati`, `naiki`, `pratap`, `prithviraj`, `pulakeshin` `_screens`): they waited for the battle while the story page was still open. They now pass over the story, as `looks` does. They are not yet run again.

## Not run to the end yet
`slowhand`, `village`, `third_hour`, `to_zero`, `village_life`, `pratap`, `prithviraj`, `pulakeshin`, `shivaji`, `naiki`, `leaders`, `leader_home` (half done), one part of `mended` (`idle`), `memory`, `longmemory`, and some others. They wait in a row and run one after the other.
