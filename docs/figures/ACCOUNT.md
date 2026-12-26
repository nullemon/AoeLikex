# The account of a battle: art of the statistics page

Source: `tools/blender/account_frame.py` (people and beasts from `frieze.py`, bench from `carve.py`). Pictures: `assets/account/`.
`name.webp` has 2 picture pixels for one px of a 1920 x 1080 page, `name_1x.webp` has one. Overview: `account-draft.png`.

| piece | size in px | use |
|---|---|---|
| `frame_victory`, `frame_defeat` | 1920 x 1080 | lies over everything; clear outside and in the opening, x 144 to 1776, y 129 to 991 |
| `shadow` (one size) | 1920 x 1080 | shadow the frame throws; between book and frame |
| `book`, `book_dusk` | 1660 x 884 | under the frame, at x 130, y 110; `book_dusk` for a defeat |
| `leaf1`..`leaf3` | 1602 x 128 | single leaves with clear ground, if the page lays its own rows |
| `relief_<footman, archer, horseman, elephant, gun>_<red, blue>` | about 100 to 180 wide | comparison of strength; red looks right, blue looks left |
| `sign_<wood, stone, gold, food, soldiers, buildings, improvements, ages>` | 136 x 136 | reads well from 44 px up |

The files of this first table were taken out again on 26 December 2026, when the page had changed to the second set; `account_frame.py` can make them at any time.

## Second set (in use)
Here `name.webp` is page size and `name_2x.webp` double. Seen together at 1366 x 768: `account-pages.png` (above victory, below defeat).

| piece | size in px | use |
|---|---|---|
| `frame_won`, `frame_lost` | 1920 x 1080 | frame and book in one, leaves blank; an empty tablet in the beam |
| `title_won`, `title_lost`, `title_quiet` | 620 x 86 | "Victory", "Defeat", "The battle is over", placed at x 650, y 28; letters of `glyphs_title.py` |
| `man archer horse elephant gun sword musket chariot`, each `_a`, `_b` | 142 to 206 high | `_a` red ochre, looks right; `_b` lapis, looks left; the lower edge is the foot line |
| `niche1`..`niche5` (now slimmer) | 164 x 236 | ground of the niche x 31 to 133, y 31 to 205 |

The matchlock man and the gun are of the Shahi age, the chariot of the oldest times; they share one manner of carving here.

The book: seven leaves, one every 120 px. Leaf middles on the page: y 188, 308, 428, 548, 668, 788, 908. Free of holes and red lines: x 350 to 1560.
Ink that suits the leaf: `#2e1c10` (lampblack), red `#8c2a18`. In the defeat version the leaf is darker: keep the ink dark.
Order from below: book, small pieces, `shadow`, frame. On a defeat dim the small pieces a little: `filter: brightness(.75) saturate(.9)`.

Make again: render at 2 picture pixels per px (`PX=2`, `K=4` frame, `K=3` book, `K=6` small pieces, `SAMPLES=64`), then `account_frame.py <outdir> pack`, then `draft` for the overview.

## Known
- Bharhut and Sanchi (about 150 BCE to the 1st century): low and deep relief in sandstone; lotus rounds in the middle of a railing post and half rounds at its ends; wavy lotus creeper with things in its bows; processions with elephants, horsemen, foot soldiers on the coping and the gateway beams.
- Palm-leaf books: long strips, one or two holes, a cord, lines pressed in, writing scratched with a stylus and rubbed with lampblack; ends darken and fray; wrapped in cloth.
- Ajanta: earth colours on plaster (red and yellow ochre, green earth, lime white, lampblack, lapis), dark red-brown outlines, small flowers strewn on the ground.

## Guessed
- Traces of red paint on the stone, and how much of it.
- The flower print on the red cotton; the cord of two colours; the red ruled lines beside the holes (known from later books, here simplified).
- Garlands cut in stone along the beam (victory only). The two armies are nobody in particular.
- The gun is of the Shahi age, far later than the manner it is carved in; it is there because the game has it.
- Leaves this broad do not exist: real ones are 3 to 6 cm high. Ours are widened so that figures can stand on them.

No photograph could be looked at from here (the picture sites refused), so all this follows written descriptions and general knowledge.
No god, no sign of worship, no lettering. The only wheels are those of the gun and the chariot.
