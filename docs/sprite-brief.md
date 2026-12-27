# Sprite brief: Age 1 (Rival Kingdoms, c. 600–320 BCE)

Everything the playable build needs: 7 units, 9 buildings, 7 pieces of scenery. Generate one image per item, save it under the file name given, and drop it in `art/reference/`.

## Style for every image

Paste this in front of each prompt:

> Classic 1990s isometric real-time-strategy game sprite, pre-rendered 3D look, slightly chunky proportions with a large head and hands so it reads at small size, strong clear silhouette, saturated colours, soft light from the upper left, ancient India around 500 BCE, original design, plain flat light-grey background, no text, no border, no ground, no shadow.

Rules that keep the set consistent:

- **Team colour is pure magenta (#FF00FF).** Turbans, sashes, shield faces, banners and saddle cloths are magenta; the game recolours them per player. Use magenta nowhere else.
- **No other game's art.** Describe the unit; do not ask for a named game's style or characters.
- Same style line, same lighting, same background in every image, generated in one chat so the look stays the same.
- Period: cotton dhotis, bare chests or quilted cotton armour, bamboo bows, iron-tipped spears, hide shields, timber and thatch buildings. No stirrups, no plate armour, no stone forts, no domes.
- No religious figures or symbols on units.

## Units: turnaround sheets

Units move in 8 directions with walk, attack and death animations, about 80 frames each. An image generator cannot draw those consistently, so each unit is modelled and animated in Blender from a turnaround sheet.

For each unit ask for: **"character turnaround sheet: front view, side view, back view and three-quarter view, standing straight with arms slightly away from the body, same character in all four views, full body visible"**.

| File | Unit | What to show |
|---|---|---|
| `villager.png` | Villager | Farmer in a short white dhoti, bare chest, magenta head cloth and waist sash, barefoot. Add small drawings of his tools: axe, pick, basket, hammer. |
| `spearman.png` | Patti Spearman | Foot soldier, knee-length dhoti, bare chest with a cross-belt, magenta turban, long iron-tipped spear, tall hide shield with a magenta boss. |
| `swordsman.png` | Swordsman | Bearded veteran, quilted cotton vest, white dhoti, magenta turban, broad straight sword, round shield with a magenta face and brass rim. |
| `archer.png` | Longbowman | Tall bamboo longbow as long as the man, green dhoti, magenta sash across the chest, back quiver, hair tied in a topknot with a magenta band. |
| `horseman.png` | Horseman | Light cavalry on a small brown horse, magenta saddle cloth, no stirrups, rider with turban and javelin. Side, front and back views of horse and rider together. |
| `chariot.png` | War Chariot | Two-horse, two-wheeled timber chariot with a driver and an archer, magenta panels on the car, spoked wheels. |
| `elephant.png` | War Elephant | Indian elephant with a magenta cloth over its back, brass-banded tusks, a mahout at the neck and a spearman on the back (no tower). |

## Buildings: one isometric view each

Buildings do not animate, so one view is enough. Ask for: **"isometric view from above at a 30 degree angle, the building sitting on a diamond-shaped plot, front corner pointing toward the viewer, whole building visible"**.

| File | Building | Plot | What to show |
|---|---|---|---|
| `town.png` | Royal Hall | 4×4 | Large timber hall with a barrel-vaulted thatch roof and horseshoe-arch gable, brick plinth, timber gateway, palisade fence, magenta banners. |
| `house.png` | House | 2×2 | Round or oblong wattle-and-daub hut, thatch roof, clay pots by the door. |
| `storehouse.png` | Storehouse | 2×2 | Raised timber granary on posts, thatch roof, sacks, baskets and stacked logs. |
| `farm.png` | Farm | 3×3 | Flat field of rice or millet in rows with a low earth bank. Nothing tall. |
| `barracks.png` | Barracks | 3×3 | Long timber hall, open drill yard, weapon racks with spears and shields, magenta banner. |
| `range.png` | Archery Yard | 3×3 | Open yard with straw targets, bow racks, small thatched shelter, magenta banner. |
| `stable.png` | Stable | 3×3 | Open-fronted timber stalls with thatch roof, hay, water trough, fence rail. |
| `elephantpen.png` | Elephant Stockade | 4×4 | Heavy log stockade with a tall gate, thatched shelter, fodder pile. |
| `siegeyard.png` | Siege Yard | 4×4 | Carpenters' and smiths' yard: a half-built stone thrower, timber, ropes, stone balls. |
| `lookout.png` | Watchtower | 1×1 | Slim and tall, only sees: bamboo machan with a ladder, thatch cone, magenta pennant (`tools/blender/lookout.py`, four ages). |
| `tower.png` | Archer Tower | 2×2 | Tall timber lookout platform on a low brick base, thatch cap, ladder, magenta flag. |

## Scenery: one isometric view each

Same view as buildings, no plot.

| File | Item |
|---|---|
| `tree_sal.png` | Sal tree: tall straight trunk, dense rounded crown |
| `tree_banyan.png` | Banyan: wide crown, hanging aerial roots |
| `tree_palm.png` | Palmyra palm |
| `tree_mango.png` | Mango tree, low and broad |
| `berry.png` | Fruit grove: low bushes with orange fruit |
| `stone.png` | Outcrop of grey quarry stone |
| `iron.png` | Dark rock outcrop with rust-red ore streaks |
