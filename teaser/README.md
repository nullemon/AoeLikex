# Teaser shots

Sixteen clips from the real game page (branch `claude/wizardly-curie-rkbddg`, commit `f17c58e`): eight shots, two takes each.
Each is 6 seconds, 1920x1080, 60 pictures a second (360 pictures), no sound, no mouse pointer, interface visible.
**These are smaller copies**: H.264 at 20 Mbit a second, made with the graphics card's encoder (NVENC), faststart. Good for choosing and for a rough cut.
The originals (QP 12, every picture a full key frame, 9.05 GB together) stay on the laptop in `film/shots` and are not committed.
`contact_sheet.jpg` shows the middle picture of every take.

| Clip | What it shows |
|---|---|
| `1_ages_a` | One village through Gram, Nagar, Kila and Shahi, 1.5 s each, same view: the whole village |
| `1_ages_b` | The same, nearer: hall, houses and gate |
| `2_wall_a` | Shahi town, slow glide along the Red Fort wall past the gate, near |
| `2_wall_b` | The same town from further out, round the corner and up the east wall |
| `3_march_a` | 60 mixed soldiers march out through the gate, near |
| `3_march_b` | The same march with town and road in one picture |
| `4_battle_a` | Spearmen, archers and cavalry of two kingdoms meet in the open: the whole field |
| `4_battle_b` | The same battle near, closing in slowly |
| `5_elephants_a` | Eleven war elephants charge into a line of foot: both sides in the picture |
| `5_elephants_b` | The same charge near, the view goes with the elephants |
| `6_siege_a` | Elephants, cannon and foot at the wall; the wall is on fire, the stable burns: near |
| `6_siege_b` | The same siege with the town behind it |
| `7_rain_a` | Heavy rain, soldiers and riders standing in the field: near, still |
| `7_rain_b` | The same field wide, drifting slowly |
| `8_zoom_a` | Slow zoom from the furthest view down to the Royal Hall |
| `8_zoom_b` | The same down to the Elephant Yard |

## Filmed again on 27 December 2026 (commit `3415fb8`, the same way of filming)

The sixteen clips above are unchanged. In these five there is no loose animal anywhere on the land: deer, sheep, cattle, dogs and birds were taken out by the scene.

| Clip | What it shows |
|---|---|
| `6_siege_a2` | The siege again, same near view of the struck wall: foot, archers and matchlocks only. No cannon, no animal at all |
| `6_siege_a3` | The same with the four war elephants of `6_siege_a` at the wall, for comparison. No cannon |
| `7_rain_a2` | Heavy rain: 33 riders and 7 war elephants cross the wet field from left to right, near, the view stands still |
| `5_elephants_b2` | `5_elephants_b` without loose animals |
| `4_battle_a2` | `4_battle_a` without loose animals |

- **Chosen by the owner for the teaser: `6_siege_a3`, with the war elephants.** `6_siege_a2` stays as a spare.
- `7_rain_a2`: the game draws dry yellow dust behind hooves also on soaked ground in heavy rain. The scene leaves this dust out.
- `6_siege_a2`, `6_siege_a3`: as before, the damage to the wall and the houses is set by the scene, and the soldiers are kept alive.

## How the copies were checked
- One picture of each clip (at 3.55 s) was looked at in full size, the middle part: no blocks in grass or rain. The two rain clips were also laid beside their originals. The clips were not watched from beginning to end.
- Likeness to the original (SSIM, first two seconds, 1 = the same), measured for eight clips: `1_ages_a` 0.993, `7_rain_a` 0.991, `7_rain_b` 0.989, `2_wall_a` 0.979, `6_siege_a` 0.956, `8_zoom_b` 0.929, `8_zoom_a` 0.929, `4_battle_b` 0.905. The other eight: not measured. Where the view zooms, fine grass is a little softer than in the original.

## What was arranged for the camera
- The scenes are set up with the game's own functions; no game file was changed. The rival's computer player is off and the whole map is uncovered.
- Trees were cleared where they hid the wall, the road or the fight.
- Shot 1: the ages are switched on the beat, and new buildings appear with each one. In a match this takes many minutes.
- Shots 4 and 5: the soldiers start hurt, so that some fall within six seconds.
- Shot 6: the damage to the wall and the stable is set by the scene, and the soldiers are kept alive.
- Pop-up messages are hidden, because they would flash.
- Shot 1: the name of the age in the bottom panel changes a moment after the buildings do.

## Filming again
Any single take can be filmed again on the laptop (recorder and scenes in `film/rec`). Name the take and what should be different.
