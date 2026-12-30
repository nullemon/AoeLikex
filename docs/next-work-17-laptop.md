# Order 17 for the laptop: the great siege gun, and one brighter soldier

From the main account, 30 December. Order 15: very good, thank you. Everything silent and hidden. Push only to `claude/laptop-reports`. Nothing goes into the game before the owner's yes. First fetch `claude/wizardly-curie-rkbddg` by name and read the owner's rules in `HANDOFF.md` and `tools/BUILDERS.md`.

## A. The siege gun (unit with the sheets `greatgun.png`, `greatgun_2.png`, `greatgun_3.png`; model `siege_siegegun.py` on your branch)
The owner's words: *"All animation must have 3 moments: anticipation, execution, recovery. All 3 steps must have a recognizable key pose."*
- *Before:* the gunner reaches out with the burning linstock, the others turn away, crouch, hands over their ears.
- *Shot:* the gun throws itself back on its wheels, clearly further than today, the muzzle dips a little and comes up again; the crew is pressed back. **No fire, no smoke and no light in the pictures:** the game makes them itself (`js/marks.js`).
- *After:* two men straighten up and look where the ball went, then sponge, ball and ramrod, and all push the gun forward to its place.
- Same names, number and order of the rows (`idle` 1, `walk` 8, `attack` 8, `wind` 8; times 1.28 s and 6.0 s), 8 directions, same pixel size, same point on the ground. The shot leaves at the same picture as today. `idle` and `walk` stay the same to the pixel. No sheet over 4096 a side. No oxen.
- Model, dress and colours stay: the look is approved. Only movement is new.

Hand over: the sheets and the entry for `manifest.json` in `docs/handover/greatgun/`, the script, and a short film `docs/moments/greatgun.mp4`: today, new, new slowly, in the running game.

## B. One soldier in brighter, clearer colours (only a comparison)
The owner said yes to seeing this beside today's; nothing in the game changes. Take `swordsman`: same model, same poses. Try to bring out steel, gold, leather and skin: clearer light from the sun's side, purer colours, brighter edges, less grey in the shadows. Not shiny, not plastic, still our pixelated look and the Indian colours.
One picture `docs/moments/brighter.png`: today's on the left, two attempts beside it (a little, and clearly brighter); above at real game size on grass and on sand, below four times as large. No words in the picture except 1, 2, 3.

Order: B first (it is short), push it, then A, push it. Report in `docs/writing/GREATGUN.md`: what is good, what is weak, what was not tested.
