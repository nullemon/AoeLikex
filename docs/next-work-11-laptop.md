# Part 11, for the laptop (29 December 2026): every symbol and every face in HD

The owner, looking at the game: "Make the symbols easier. Redraw each of these symbols in a simple way that if someone just looks at the symbol, they can easily understand. There should be no text. Like our symbols are really complicated right now. The face is cut off, even for the king. It looks blurred and bad. Not ultra HD, but good quality."

Read first: "The owner's rules" in `HANDOFF.md`, `tools/BUILDERS.md`. Copy nothing from Age of Empires. No gods, temples, sacred signs, crosses. This is urgent: do it before anything else.

## For both
- The first account makes the buttons smaller: **about 44 pixels on the screen, three rows, without words.** Every picture is judged at 44 pixels, not large. If somebody who has never seen the game cannot say what it is within a second, draw it anew.
- 192 x 192 PNG, transparent ground, light from the upper left, in Blender. **Smooth and sharp: no pixel look here**, no turning into few colours. The thing fills 85 to 92 percent of the square, one dark outline (about 5 pixels of the 192) round the whole shape.
- One thing in each picture, two at most. Three or four strong colours: ivory, gold, red, steel blue. No ground, no grass, no stones, no small ornament.
- FIRST one sheet with six pictures at 192 and beside them at 44 on the brown of the panel: `new/hd/look_symbols.jpg` and `new/hd/look_faces.jpg` on `claude/laptop-reports`. Go on while the first account looks.
- Same file names as now in `assets/ui`, pushed to `new/hd/ui/` and `new/hd/faces/` in batches. Push only to `claude/laptop-reports`.

## Thread "City houses": the symbols
Orders first, in this order:

| File | What one sees |
|---|---|
| `i_amove` (Attack) | two crossed swords |
| `i_guard` (Guard) | a crown above a shield: protect him |
| `i_hold` (Hold) | one big shield, standing upright and square to us |
| `i_stop` (Stop) | an open raised hand, palm to us, red cuff |
| `i_patrol` (Patrol) | two thick arrows that go round in a loop |
| `i_wait` (Wait in hiding) | two eyes in a dark bush |
| `i_together` (Together) | three men's heads close side by side, one arrow above them |
| `i_front` (Front) | one row of dots with a thick arrow pointing ahead from its middle |
| `i_f_free`, `i_f_line`, `i_f_column`, `i_f_wedge`, `i_f_ring`, `i_f_loose` | only big round gold dots in that order, all alike, at most nine: scattered; two rows; two files; a triangle; a circle; few dots wide apart |
| `i_inside` (Go inside), `i_out` (Come out) | an open door with a thick green arrow into it; the same with the arrow out of it |
| `i_demolish` | a broken house wall, or a hammer over a cracked brick |
| `i_dismiss` (Delete: now `g_dismiss`) | a plain red cross mark made of two brush strokes (slanting, like a sign for "no") |
| `i_cancel` | the same mark in ivory |
| `i_gather` (Gather point) | one red flag on a pole |
| `i_bell`, `i_build`, `i_gateopen`, `i_gateshut` | a bell; a hammer; a gate open; a gate shut with a bar |
| `i_pursue`, `i_eye`, `i_next`, `i_muster` | a running man with an arrow; an eye; an arrow to the right; a drum |

Then the top bar, at 96 x 96 as well as 192: `g_food_l` (a full sheaf), `g_wood_l` (three logs), `g_stone_l` (one squared stone), `g_iron_l` (gold: three coins), `g_people` (one turbaned head), and the four short cuts as pictures of their own: `s_idle` (a villager sitting, "z" is not allowed: a sitting man with his hands on his knees), `s_army` (a helmet with a spear), `s_box` (a dashed square with a hand arrow), `s_home` (the Royal Hall).
Last all other `i_*.png`, the improvements: each one thing, as big as possible.

## Thread "City market": the faces
Head and shoulders, turned a little to the side, **the whole head with everything on it (turban, crown, helmet) inside the picture, with 6 percent of air above it**. The eyes lie at 45 percent of the height. Nothing is cut off but the body. No weapon signs in the corner any more: he holds his own weapon upright beside his face, large enough to be seen at 44 pixels (spear, sword, bow, matchlock). For horsemen the head of the horse is in the picture, for elephant riders the head of the elephant with the rider above it.
1. The kinds everybody trains: `villager` (man), `spearman`, `swordsman`, `archer`, `guardsman`, `horseman`, `scout`, `chariot`, `elephant`, `warelephant`, `matchlockman`, `cannon`, `javelin`, `vaidya`, `caravan`, `ram`, `rathamusala`, `mahashila`, `siegegun`, `stonethrower`. His dress and arms as his figure in the game has them.
2. All 135 leaders: `tools/blender/busts.py` has them already; it only makes them 43 x 52 pixels. Render them at 192 x 192 without `W, H, SS` and without the pixel step, with the crown whole. **The faces themselves are approved and stay exactly as they are.**
3. All other kinds in `js/data.js` (UNITS) that a player can lead.
File names: `faces/<type>.png`.
