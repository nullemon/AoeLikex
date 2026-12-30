# Order 17: one brighter soldier, and the great siege gun

30 December 2026, from the laptop. Everything was made silent and hidden. Nothing is in the game: it waits for the owner's yes.

## B. One soldier in brighter, clearer colours

`docs/moments/brighter.png`. **1** is today's swordsman, **2** a little brighter, **3** clearly brighter. The two upper rows show the real size in the game (the usual zoom on a 1920 wide screen) on grass and on sand, the two lower rows the same four times as large. All of it is drawn by the game itself, in the land of Kanchi. Script: `tools/blender/brighter.py`.

**The comparison is fair.** Rendered again without any change, the 20 pictures checked have today's outline (at most 0.01% differs) and today's mean colours to within one step of 255. So what differs between 1, 2 and 3 comes from light and colour only; model and poses are the same.

What was changed: more and whiter light from the sun's side, warm instead of grey light in the shadows, lighter hollows, a lit edge towards the sun; steel is kept cool, gold yellow, skin and leather brown. The dark lines between the parts stay.

**Good:** the blade, the rim of the shield and the lit arm stand out sooner, also at real size and most of all on grass. It is still our pixelated look.

**Weak:**
- At real size the step from 1 to 2 is small; 3 is the one that is seen at once.
- In 3 the lit shoulder and the back come close to pale yellow, and scale armour and skin lie nearer together than in 1.
- The game adds contrast to every figure by itself, so all three look stronger there than in the sheets.

**Not tested:** only four poses of one unit in one owner's colour (red); no falling or dead men, no riders, no elephants, no night or rain, no crowd. If the owner likes 2 or 3, every unit would have to be rendered again, or bright and old men would stand side by side.

## A. The great siege gun: anticipation, shot, recovery

Film: `docs/moments/greatgun.mp4` (27 seconds, no sound): today, new, new three times slower, all in the running game at Version 109. Sheets and entry: `docs/handover/greatgun/`. Scripts: `tools/blender/siege_siegegun.py` (`moments`), `siege_moments.py` (packs the sheets), scene of the film `moments/greatgun.js`.

| Moment | Pictures | Key pose |
|---|---|---|
| Before | last of `wind`, first two of `attack` | the gunner lifts the burning match and brings it to the vent; the others step aside, turn away, crouch, hands over their ears |
| Shot | `attack` 3 to 6 (it leaves with the third picture, at 0.32 s, as today) | the gun is thrown back, the muzzle dips and comes up again; the crew is pressed back and down |
| After | `attack` 7 and 8, `wind` 1 to 7 | two men stand up, a hand over their eyes, and look after the ball; sponge, ball, ramrod; then all six push the gun home |

The gun now rolls back 0.88 tiles in the model, before it was 0.49. It stays back while it is loaded and comes forward only when the men push it.

**Checked**
- All 72 pictures of `idle` and `walk` are the same to the pixel as today, read again from the finished files.
- Names, number and order of the rows, times, directions, pixel size and point on the ground are unchanged. The new pictures use only the 72 colours of today's sheets (and the owner's colour).
- Three sheets, 2048 wide, at most 4015 high. Unpacked they take about 90 MB, before 81.
- No fire, smoke or light in the pictures. Today's sheets still had a flame painted in; the game's own now stands alone.
- All 8 directions were looked at as still pictures; 4 of them (1, 3, 5, 7) also in the running game, without a page error. No oxen.

**Good:** the three moments can be told apart, from the front, the back and the side. The recoil is plain to see, and the loading tells a story.

**Weak**
- Before the very first shot there are only 0.32 seconds, because times and shot had to stay. From the second shot on, the last picture of `wind` adds about half a second.
- If the gun is ordered away or stops shooting while it is being loaded, it jumps forward 0.8 tiles, because `idle` and `walk` stand in the old place. Today it jumps less.
- A side that loads faster than 7 seconds cuts off the last pictures: first the making ready, then the pushing.
- From directions 6 and 7 the gunner is half hidden behind the barrel; one sees his head, his arm and the match.
- The ramrod lies far out on the grass during the shot and may lie over a stump or a bush.
- The game plays the sound of ramming 1.9 seconds after the shot; the ramrod is now in the barrel about 3.2 to 4.7 seconds after it. I changed nothing. Suggestion: `ram: 3.4` for `siegegun` in `GUNS` (`js/bits.js`).

**Not tested:** a whole battle with several guns, the speed with the larger sheets, night and rain, phones, the other owners' colours, directions 0, 2, 4 and 6 in motion, sound.

To put it in after the owner's yes: copy the three sheets over those in `assets/sprites/` and put `entry` of `manifest-entry.json` in the place of `units.siegegun` in `manifest.json`.
