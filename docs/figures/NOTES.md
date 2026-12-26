# Figures: notes for the builders

One line per finished figure: what its entry in `js/data.js` and the rest need. The figure artist changes no `js/` file.
A unit shows its own figure as soon as `assets/sprites/manifest.json` has an entry under its key; the `art` stand-in in `js/data.js` may stay (it still gives the pace of the walk, see PACE).
After a merge run `python3 tools/stamp.py` (the figure branch does not run it, so that `index.html` stays untouched here).
Pictures at the bottom of the screen (busts, `BUSTS` in `js/sprites.js`, `tools/blender/busts.py`) are not made here; until one exists the game shows what it shows for any unit without a bust.

Make one again: `python3 tools/blender/heroes.py <out> <key>:<0..7>` for each direction (foot: `footheroes.py`), then `... <out> sheet:<key>`, then `python3 tools/figure_sheet.py <key>`.

## Rani Rudrama Devi's first battle (Warangal, about 1262). Dress: `tools/blender/kakatiya.py`

| key | who | sheet | size in the sheet | PACE | needs |
|---|---|---|---|---|---|
| `rudrama` | Rani Rudrama Devi, mounted, a man with the white royal umbrella running at her horse's left flank | `rudrama.png`, `rudrama_2.png` | rider .78 (as other heroes); the whole picture is about 105 px wide and 200 px high in the sheet because of the umbrella (drawn at half of that) | 3.9 (that of `rajput`; `art: 'rajput'` gives it) | nothing new. Animations as `rajput`: idle, walk (gallop), attack, attack2, guard, hurt; `die` shows `hurt` (she is led away, never struck down). `radius`/`space` may stay .36/.62: the bearer stands outside the circle, about .6 tile to her left and a little behind. |

Known: she ruled under a king's name and in a man's dress; a carved stone at Bollikunta shows her on a horse, reins in the left hand, sword in the right, the royal umbrella over her (Wikipedia, "Rudrama Devi").
Guessed (ours): the white coat with gold, the crimson waist cloth, the gold band round her hair in place of a crown (no crown of hers is known), her face, the dark horse and its trappings, that the umbrella is white and carried by a man on foot, his dress.
Not liked by the artist: in two pictures of the blow the sword passes close under the rim of the umbrella; from straight behind her head is half hidden by the pole's shadow side; the bearer runs as fast as a galloping horse (one long stride for each of the horse's), which is quick for a man.
