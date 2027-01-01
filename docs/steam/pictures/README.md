# Steam pictures

Chosen by the owner on 1 January 2027 in place of the old set, which is kept in `docs/steam/pictures-old`. Nothing has been put on Steam yet. `all.jpg` shows everything on one page, at the bottom also as small as Steam shows it in lists.
Sizes and rules were read on partner.steamgames.com/doc/store/assets (overview, standard, library, rules) on 31 December 2026: only the name on the capsules, no words at all on the hero, the logo see-through.

| file | size | where it goes |
|---|---|---|
| `header_capsule_920x430.png` | 920 x 430 | Shop: header capsule |
| `small_capsule_462x174.png` | 462 x 174 | Shop: small capsule (lists, search; Steam makes 184 x 69 and 120 x 45 from it) |
| `main_capsule_1232x706.png` | 1232 x 706 | Shop: main capsule (front page) |
| `vertical_capsule_748x896.png` | 748 x 896 | Shop: vertical capsule (sales pages) |
| `page_background_1438x810.png` | 1438 x 810 | Shop: page background, dark and calm (may be left out) |
| `library_capsule_600x900.png` | 600 x 900 | Library capsule |
| `library_header_920x430.png` | 920 x 430 | Library header (same picture as the header capsule) |
| `library_hero_3840x1240.png` | 3840 x 1240 | Library hero, no words; the elephant stands in Steam's safe middle, the left is quiet for the logo |
| `library_logo_1280x566.png` | 1280 x 566 | Library logo, see-through; choose "left bottom corner" as its place |
| `news_cover_800x450.png` | 800 x 450 | Cover of news and events |
| `wallpaper_3840x2160.jpg` | 3840 x 2160 | Gift for players, website |
| `wallpaper_phone_1440x3200.jpg` | 1440 x 3200 | Gift for players, telephone |

App icon and shortcut icon (`app_icon_184x184.jpg`, `shortcut_icon.ico`) are still those of the old set. `work/` holds the first layouts and drafts; it is not for Steam.

How they are made: `tools/steam/` (`keyart.py make`, `all.sh`, `name.py`, `cut.py`; each file says at its top what it needs). Layout of every picture: `layouts.py`.

## 1 January 2027, later: the elephant's head
The owner's word: the two round domes with the cleft between them looked wrong. Changed:
- The set: one broad forehead, laid into the hide before the steel (`tools/blender/opening_head.py`, the cure of the opening film). The plates lie on it without a notch from any side, the dark slit under the brow is closed, the boss sits flush in the middle of the brow, its spike a fifth shorter and pointing forward. Layouts, light, name and riders are the same. Old beside new: `work/head-old-new.jpg`.
- Small portraits in the game: `elephant`, `warelephant`, `ledelephant` drawn anew in the same framing (`BROAD` in `tools/blender/elephant.py`; off for the walking sheets, which are unchanged). `valleyking`, `hastivarman`, `vishnugopa`, who stand beside an elephant, showed the same notch: there only the notch was closed in the finished picture (`tools/steam/mend_notch.py`).
- Story pictures: 40 show elephants, all from the side; none shows a cleft, none was changed (`work/story-elephants.jpg`).

## Still weak
- In the upright pictures only the driver's face looks over the brow, and the elephant's eye is hardly seen.
- On the small capsule no letter touches the elephant any more; at 120 pixels only the name and the elephant's head remain.
- Some breast plates hang a little loosely; the soldiers are good only from afar.
